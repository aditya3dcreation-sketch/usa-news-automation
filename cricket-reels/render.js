#!/usr/bin/env node
/* Render a cricket explainer reel (1080x1920 MP4) from an episode JSON.

   node render.js episodes/impact-player.json            -> out/impact-player.mp4
   node render.js episodes/x.json --preview              -> half resolution, quick check
   node render.js episodes/x.json --still 12.5           -> PNG of the frame at 12.5s
   node render.js episodes/x.json --no-voice             -> skip voiceover generation
*/
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");
const { spawnSync, spawn } = require("child_process");
const { pathToFileURL } = require("url");
const { chromium } = require("playwright");

const ROOT = __dirname;
const args = process.argv.slice(2);
const flag = (n) => args.includes(n);
const opt = (n, d) => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : d; };
const epPath = args.find((a) => a.endsWith(".json"));
if (!epPath) { console.error("usage: node render.js <episode.json> [--preview] [--still <sec>] [--no-voice] [--out file.mp4]"); process.exit(1); }

const EP = JSON.parse(fs.readFileSync(epPath, "utf8"));
const epDir = path.dirname(path.resolve(epPath));
const name = path.basename(epPath, ".json");
const FPS = +opt("--fps", EP.fps || 30);
const PREVIEW = flag("--preview");
const OUT = path.resolve(opt("--out", path.join(ROOT, "out", name + (PREVIEW ? "-preview" : "") + ".mp4")));
const CACHE = path.join(ROOT, ".cache");
fs.mkdirSync(CACHE, { recursive: true });
fs.mkdirSync(path.dirname(OUT), { recursive: true });

const run = (cmd, a, input) => {
  const r = spawnSync(cmd, a, { input, encoding: "utf8", maxBuffer: 1 << 26 });
  if (r.status !== 0) throw new Error(`${cmd} failed:\n${r.stderr || r.error}`);
  return r.stdout;
};
const duration = (f) => parseFloat(run("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]));
const resolveAsset = (p) => (path.isAbsolute(p) ? p : path.join(epDir, p));

// ---------- 1. voiceover ----------
const voice = EP.voice || "hi-IN-MadhurNeural";
const rate = EP.rate || "+8%";
const useVoice = !flag("--no-voice");
let t = 0;
const vo = [];
const starts = [];
const words = [];
EP.scenes.forEach((s, i) => {
  starts.push(t);
  let voDur = 0;
  if (useVoice && s.vo) {
    const key = crypto.createHash("sha1").update([voice, rate, s.vo].join("|")).digest("hex").slice(0, 16);
    const mp3 = path.join(CACHE, key + ".mp3"), wj = path.join(CACHE, key + ".json");
    if (!fs.existsSync(mp3) || !fs.existsSync(wj)) {
      process.stdout.write(`  voice ${i + 1}/${EP.scenes.length}…\n`);
      run(process.env.PYTHON || "python3", [path.join(ROOT, "tts.py"), voice, rate, mp3, wj], s.vo);
    }
    voDur = duration(mp3);
    const delay = s.voDelay ?? 0.2;
    vo.push({ file: mp3, at: t + delay });
    JSON.parse(fs.readFileSync(wj, "utf8")).forEach((w) => words.push({ ...w, t: w.t + t + delay }));
    voDur += delay;
  }
  s.dur = Math.max(s.dur || 0, voDur ? voDur + (s.pad ?? 0.45) : 3);
  if (i === EP.scenes.length - 1) s.dur += EP.endHold ?? 1.2;
  t += s.dur;
});
const TOTAL = t;
console.log(`Total ${TOTAL.toFixed(1)}s, ${EP.scenes.length} scenes`);

// captions: chunks of up to N words, broken at punctuation
const captions = [];
if (EP.captions && words.length) {
  const N = EP.captionWords || 4;
  let cur = [];
  const flush = () => { if (!cur.length) return; const a = cur[0], b = cur[cur.length - 1];
    captions.push({ t: a.t, d: b.t + b.d - a.t + 0.15, text: cur.map((w) => w.w).join(" ") }); cur = []; };
  words.forEach((w, i) => {
    const gap = cur.length && w.t - (cur[cur.length - 1].t + cur[cur.length - 1].d) > 0.35;
    if (gap) flush();
    cur.push(w);
    if (cur.length >= N || /[.,!?।]$/.test(w.w)) flush();
  });
  flush();
  // fill tiny gaps so text doesn't flicker
  for (let i = 0; i < captions.length - 1; i++) { const g = captions[i + 1].t - (captions[i].t + captions[i].d); if (g > 0 && g < 0.3) captions[i].d += g; }
}

// ---------- 2. audio mix ----------
function buildAudio() {
  const out = path.join(CACHE, name + "-mix.m4a");
  const a = ["-y", "-v", "error"];
  const filters = [];
  const mix = [];
  a.push("-f", "lavfi", "-t", String(TOTAL), "-i", "anullsrc=r=44100:cl=stereo");
  mix.push("[0:a]");
  vo.forEach((v, i) => {
    a.push("-i", v.file);
    const ms = Math.round(v.at * 1000);
    filters.push(`[${i + 1}:a]aresample=44100,aformat=channel_layouts=stereo,adelay=${ms}|${ms},volume=${EP.voiceVolume ?? 1.0}[v${i}]`);
    mix.push(`[v${i}]`);
  });
  if (EP.sfx !== false) {
    const wh = path.join(CACHE, "whoosh.wav");
    if (!fs.existsSync(wh)) run("ffmpeg", ["-y", "-v", "error", "-f", "lavfi", "-i", "anoisesrc=d=0.7:c=pink:a=0.8:r=44100",
      "-af", "highpass=f=400,lowpass=f=5000,afade=t=in:d=0.4:curve=exp,afade=t=out:st=0.4:d=0.3,volume=0.35", "-ac", "2", wh]);
    starts.slice(1).forEach((st, k) => {
      const idx = a.filter((x) => x === "-i").length;
      a.push("-i", wh);
      const ms = Math.max(0, Math.round((st - 0.35) * 1000));
      filters.push(`[${idx}:a]adelay=${ms}|${ms},volume=${EP.sfxVolume ?? 1}[w${k}]`);
      mix.push(`[w${k}]`);
    });
  }
  if (EP.music) {
    const mi = a.filter((x) => x === "-i").length;
    a.push("-stream_loop", "-1", "-i", resolveAsset(EP.music));
    filters.push(`[${mi}:a]aresample=44100,aformat=channel_layouts=stereo,volume=${EP.musicVolume ?? 0.14},atrim=0:${TOTAL},afade=t=out:st=${Math.max(0, TOTAL - 1.5)}:d=1.5[m]`);
    mix.push("[m]");
  }
  filters.push(`${mix.join("")}amix=inputs=${mix.length}:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.95[out]`);
  a.push("-filter_complex", filters.join(";"), "-map", "[out]", "-t", String(TOTAL), "-c:a", "aac", "-b:a", "192k", out);
  run("ffmpeg", a);
  return out;
}

// ---------- 3. frames ----------
(async () => {
  const episode = { ...EP, __base: pathToFileURL(epDir).href + "/", __captions: captions };
  const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: PREVIEW ? 0.5 : 1 });
  page.on("pageerror", (e) => console.error("page error:", e.message));
  await page.addInitScript((ep) => { window.EPISODE = ep; }, episode);
  await page.goto(pathToFileURL(path.join(ROOT, "engine", "index.html")).href);
  await page.evaluate(() => window.ready);

  const still = opt("--still");
  if (still !== undefined) {
    const png = OUT.replace(/\.mp4$/, `-${still}s.png`);
    await page.evaluate((x) => window.seek(x), +still);
    await page.screenshot({ path: png });
    console.log("wrote", png);
    await browser.close();
    return;
  }

  const audio = buildAudio();
  const ff = spawn("ffmpeg", ["-y", "-v", "error", "-f", "image2pipe", "-framerate", String(FPS), "-c:v", "mjpeg", "-i", "-",
    "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", PREVIEW ? "veryfast" : "medium", "-crf", PREVIEW ? "26" : "18",
    "-pix_fmt", "yuv420p", "-r", String(FPS), "-c:a", "copy", "-shortest", "-movflags", "+faststart", OUT], { stdio: ["pipe", "inherit", "inherit"] });
  const done = new Promise((r, j) => ff.on("close", (c) => (c === 0 ? r() : j(new Error("ffmpeg exit " + c)))));

  const frames = Math.ceil(TOTAL * FPS);
  const started = Date.now();
  for (let f = 0; f < frames; f++) {
    await page.evaluate((x) => window.seek(x), f / FPS);
    const buf = await page.screenshot({ type: "jpeg", quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
    if (f % FPS === 0) process.stdout.write(`\r  frame ${f}/${frames}  (${((Date.now() - started) / 1000).toFixed(0)}s)`);
  }
  ff.stdin.end();
  await done;
  await browser.close();
  console.log(`\nDone → ${OUT}`);
})().catch((e) => { console.error(e); process.exit(1); });
