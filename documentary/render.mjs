// Render scene.html frame-by-frame with headless Chromium, then mux with voiceover + music via ffmpeg.
// Usage: node render.mjs                 -> full video at output/us-elections-hindi-3d.mp4
//        node render.mjs --mux-only      -> reuse rendered frames, redo audio + mp4
//        node render.mjs --stills 2,15,25 -> PNG stills to build/stills (quick preview)
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const HERE = path.dirname(fileURLToPath(import.meta.url));
const BUILD = path.join(HERE, "build");
const OUT = path.join(HERE, "..", "output", "us-elections-hindi-3d.mp4");
const FPS = 30, WORKERS = 3;
const TL = JSON.parse(fs.readFileSync(path.join(BUILD, "timeline.json"), "utf8"));

const MIME = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".woff2": "font/woff2" };
const server = http.createServer((req, res) => {
  const p = path.join(HERE, decodeURIComponent(req.url.split("?")[0]));
  if (!p.startsWith(HERE) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "Content-Type": MIME[path.extname(p)] || "application/octet-stream" });
  fs.createReadStream(p).pipe(res);
}).listen(0, "127.0.0.1");
await new Promise(r => server.once("listening", r));
const URL_ = `http://127.0.0.1:${server.address().port}/scene.html`;

const browser = await chromium.launch({ args: ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
async function openPage() {
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  page.on("pageerror", e => console.error("PAGE ERROR:", e.message));
  await page.goto(URL_);
  await page.waitForFunction(() => window.SCENE_READY === true, null, { timeout: 60000 });
  return page;
}

const stillsArg = process.argv.indexOf("--stills");
if (stillsArg > 0) {
  const dir = path.join(BUILD, "stills"); fs.mkdirSync(dir, { recursive: true });
  const page = await openPage();
  for (const t of process.argv[stillsArg + 1].split(",").map(Number)) {
    await page.evaluate(t => window.renderAt(t), t);
    await page.screenshot({ path: path.join(dir, `t${String(t).padStart(5, "0")}.png`) });
    console.log("still", t);
  }
} else {
  const frames = path.join(BUILD, "frames");
  const N = Math.ceil(TL.total * FPS); let done = 0; const t0 = Date.now();
  if (!process.argv.includes("--mux-only")) { fs.rmSync(frames, { recursive: true, force: true }); fs.mkdirSync(frames, { recursive: true });
  await Promise.all(Array.from({ length: WORKERS }, async (_, w) => {
    const page = await openPage();
    for (let f = w; f < N; f += WORKERS) {
      await page.evaluate(t => window.renderAt(t), f / FPS);
      await page.screenshot({ path: path.join(frames, `f${String(f).padStart(5, "0")}.jpg`), type: "jpeg", quality: 92 });
      if (++done % 150 === 0) console.log(`${done}/${N} frames, ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
  }));
  console.log("frames done"); }

  // ---- audio: voiceover placed on timeline + soft synthesized music bed ----
  const T = TL.total.toFixed(3), inputs = [], filters = [];
  TL.scenes.forEach((s, i) => { inputs.push("-i", s.wav); const ms = Math.round(s.voStart * 1000);
    filters.push(`[${i}:a]aresample=48000,adelay=${ms}|${ms},volume=1.3[v${i}]`); });
  const m = TL.scenes.length;
  // music: A-minor pad with slow swell + soft pulse, generated (no copyrighted audio)
  const pad = "0.10*sin(2*PI*110*t)+0.07*sin(2*PI*164.81*t)+0.06*sin(2*PI*220*t)+0.05*sin(2*PI*261.63*t)+0.03*sin(2*PI*329.63*t)";
  const pulse = "0.06*sin(2*PI*55*t)*exp(-6*mod(t,0.75))";
  inputs.push("-f", "lavfi", "-i", `aevalsrc='(${pad})*(0.75+0.25*sin(2*PI*t/8))+${pulse}':s=48000:d=${T}`);
  filters.push(`[${m}:a]lowpass=f=1800,afade=t=in:d=1.5,afade=t=out:st=${(TL.total - 2.5).toFixed(2)}:d=2.5,volume=0.35[mus]`);
  filters.push(`${TL.scenes.map((_, i) => `[v${i}]`).join("")}amix=inputs=${m}:normalize=0,asplit=2[vo][vosc]`);
  filters.push(`[mus][vosc]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=400[duck]`);
  filters.push(`[duck][vo]amix=inputs=2:normalize=0,alimiter=limit=0.8:level=false,apad,atrim=0:${T}[aout]`);
  const audio = path.join(BUILD, "mix.m4a");
  execFileSync("ffmpeg", ["-y", "-loglevel", "error", ...inputs, "-filter_complex", filters.join(";"), "-map", "[aout]", "-c:a", "aac", "-b:a", "192k", audio], { stdio: "inherit" });

  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  execFileSync("ffmpeg", ["-y", "-loglevel", "error", "-framerate", String(FPS), "-i", path.join(frames, "f%05d.jpg"), "-i", audio,
    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", "-movflags", "+faststart", OUT], { stdio: "inherit" });
  console.log("wrote", OUT);
}
await browser.close(); server.close();
