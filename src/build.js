#!/usr/bin/env node
/*
 * Reel Series Maker
 * Script JSON  ->  1080x1920 MP4 (motion graphics + voiceover + music + pop SFX)
 *
 *   node src/build.js series/claude-15-days/day01.json
 *   node src/build.js series/claude-15-days            (sari reels)
 *   node src/build.js series/claude-15-days/day01.json --tts --music assets/music.mp3
 *   node src/build.js series/claude-15-days/day01.json --preview   (sirf still images)
 */
const fs = require('fs');
const path = require('path');
const { spawn, spawnSync } = require('child_process');

const ROOT = path.resolve(__dirname, '..');
const args = process.argv.slice(2);
const flag = (n) => args.includes('--' + n);
const opt = (n, d) => { const i = args.indexOf('--' + n); return i >= 0 && args[i + 1] && !args[i + 1].startsWith('--') ? args[i + 1] : d; };
const OPT_VALUES = new Set(['music', 'fps', 'scale', 'voice', 'out', 'tts-engine', 'piper-voice', 'espeak-voice', 'eleven-voice', 'rate', 'pitch']);
const targets = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--') && OPT_VALUES.has(args[i - 1].slice(2))));

const FPS = +opt('fps', 30);
const SCALE = +opt('scale', 2); // 540x960 * 2 = 1080x1920
const OUT_DIR = path.resolve(opt('out', path.join(ROOT, 'output')));

function run(cmd, a, o = {}) {
  const r = spawnSync(cmd, a, { encoding: 'utf8', ...o });
  if (r.status !== 0) throw new Error(`${cmd} failed:\n${(r.stderr || '').slice(-2000)}`);
  return r.stdout;
}
const probeDur = (f) => parseFloat(run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]));

// ---------------- load script ----------------
function loadScript(file) {
  const dir = path.dirname(file);
  const seriesFile = path.join(dir, 'series.json');
  const base = fs.existsSync(seriesFile) ? JSON.parse(fs.readFileSync(seriesFile, 'utf8')) : {};
  const s = JSON.parse(fs.readFileSync(file, 'utf8'));
  const reel = { ...base, ...s, name: path.basename(file, '.json'), dir, series: path.basename(dir) };
  if (reel.dayTag === undefined && reel.day) reel.dayTag = (base.dayTagFormat || 'DAY {day}').replace('{day}', reel.day);
  return reel;
}

const estimate = (txt) => (txt ? Math.max(1.6, txt.split(/\s+/).length * 0.36 + 0.5) : 2.5);

// ---------------- voiceover ----------------
function voiceFor(reel, i, sc) {
  const vdir = path.join(ROOT, 'voice', reel.series, reel.name);
  const nn = String(i + 1).padStart(2, '0');
  for (const ext of ['mp3', 'wav', 'm4a', 'aac', 'ogg']) {
    const f = path.join(vdir, `${nn}.${ext}`); if (fs.existsSync(f)) return f; // khud ki recording
  }
  if (!flag('tts') || !sc.voice) return null;
  const tdir = path.join(vdir, '_tts'); fs.mkdirSync(tdir, { recursive: true });
  const text = sc.voice.replace(/\*/g, '');
  const engines = opt('tts-engine', 'auto') === 'auto' ? (TTS_STATE.engines ||= [...(process.env.ELEVENLABS_API_KEY ? ['eleven'] : []), 'edge', 'piper', 'espeak']) : [opt('tts-engine')];
  for (const eng of [...engines]) {
    const f = TTS[eng](reel, text, tdir, nn);
    if (f) { if (!TTS_STATE.used) { TTS_STATE.used = eng; console.log(`  🎙  voiceover engine: ${eng}`); } return f; }
    // engine kaam nahi kar raha -> is run me dobara try mat karo
    if (opt('tts-engine', 'auto') === 'auto') TTS_STATE.engines = TTS_STATE.engines.filter((e) => e !== eng);
  }
  console.warn(`  ! TTS fail (scene ${nn}). Bina voice ke aage badh rahe hain.`);
  return null;
}
const TTS_STATE = {};
const ok = (f) => fs.existsSync(f) && fs.statSync(f).size > 1000;
const TTS = {
  // ElevenLabs (internet + API key) — sabse realistic; apni khud ki cloned awaaz bhi
  //   ELEVENLABS_API_KEY=... node src/build.js ... --tts --eleven-voice <voice_id>
  eleven(reel, text, tdir, nn) {
    const key = process.env.ELEVENLABS_API_KEY, vid = opt('eleven-voice', reel.elevenVoiceId);
    if (!key || !vid) { if (key) console.warn('  ! ElevenLabs: voice id do (--eleven-voice ya series.json me "elevenVoiceId")'); return null; }
    const st = { stability: 0.35, similarity_boost: 0.8, style: 0.45, use_speaker_boost: true, ...(reel.elevenSettings || {}) };
    const model = reel.elevenModel || 'eleven_multilingual_v2';
    const f = path.join(tdir, `${nn}-eleven-${hash(vid + model + JSON.stringify(st) + text)}.mp3`);
    if (ok(f)) return f;
    const body = JSON.stringify({ text, model_id: model, voice_settings: st });
    const r = spawnSync('curl', ['-sS', '-f', '-X', 'POST', `https://api.elevenlabs.io/v1/text-to-speech/${encodeURIComponent(vid)}?output_format=mp3_44100_128`,
      '-H', '@-', '-H', 'Content-Type: application/json', '--data-binary', body, '-o', f], { input: `xi-api-key: ${key}\n`, encoding: 'utf8', timeout: 120000 });
    if (!r.error && r.status === 0 && ok(f)) return f;
    console.warn(`  ! ElevenLabs fail: ${(r.stderr || '').trim().slice(0, 200)}`);
    try { fs.unlinkSync(f); } catch {}
    return null;
  },
  // Microsoft Edge neural voice (internet chahiye) — free, natural Hindi
  edge(reel, text, tdir, nn) {
    const voice = opt('voice', reel.ttsVoice || 'hi-IN-MadhurNeural');
    const rate = opt('rate', reel.ttsRate), pitch = opt('pitch', reel.ttsPitch);
    const f = path.join(tdir, `${nn}-edge-${hash(voice + text + (rate || '') + (pitch || ''))}.mp3`);
    if (ok(f)) return f;
    const a = ['--voice', voice, '--text', text, '--write-media', f];
    if (rate) a.push(`--rate=${rate}`);
    if (pitch) a.push(`--pitch=${pitch}`);
    const r = spawnSync('edge-tts', a, { encoding: 'utf8', timeout: 60000 });
    if (!r.error && r.status === 0 && ok(f)) return f;
    try { fs.unlinkSync(f); } catch {}
    return null;
  },
  // Piper (offline) — model: .voices/hi_IN-pratham-medium.onnx (+ .onnx.json)
  piper(reel, text, tdir, nn) {
    const model = path.join(ROOT, '.voices', `${opt('piper-voice', reel.piperVoice || 'hi_IN-pratham-medium')}.onnx`);
    if (!fs.existsSync(model)) return null;
    const f = path.join(tdir, `${nn}-piper-${hash(model + text)}.wav`);
    if (ok(f)) return f;
    const r = spawnSync('piper', ['--model', model, '--output_file', f, '--length_scale', String(reel.piperLength || 0.95)], { input: text, encoding: 'utf8', timeout: 120000 });
    return !r.error && r.status === 0 && ok(f) ? f : null;
  },
  // espeak-ng (offline, robotic) — aakhri fallback
  espeak(reel, text, tdir, nn) {
    const f = path.join(tdir, `${nn}-espeak-${hash(text)}.wav`);
    if (ok(f)) return f;
    const r = spawnSync('espeak-ng', ['-v', opt('espeak-voice', 'hi'), '-s', String(reel.espeakSpeed || 165), '-p', '42', '-w', f, text], { encoding: 'utf8', timeout: 60000 });
    return !r.error && r.status === 0 && ok(f) ? f : null;
  },
};
function hash(s) { let h = 2166136261; for (const c of s) h = Math.imul(h ^ c.codePointAt(0), 16777619); return (h >>> 0).toString(36); }

// ---------------- timing ----------------
const TIME_KEYS = ['at', 'out', 'strike', 'sendAt', 'timerAt', 'gap'];
function layoutTimeline(reel) {
  let t = 0;
  for (const [i, sc] of reel.scenes.entries()) {
    const authored = sc.dur || estimate(sc.voice);
    sc.audio = voiceFor(reel, i, sc);
    let dur = authored;
    if (sc.audio) {
      dur = probeDur(sc.audio) + (sc.pad ?? 0.3);
      const f = dur / authored;
      for (const it of sc.items || []) {
        for (const k of TIME_KEYS) if (typeof it[k] === 'number') it[k] = +(it[k] * f).toFixed(3);
        if (Array.isArray(it.times)) it.times = it.times.map((x) => x * f);
      }
    }
    sc.start = +t.toFixed(3); sc.dur = +dur.toFixed(3); t += dur;
  }
  reel.total = t;
}

function inlineImages(reel) {
  for (const sc of reel.scenes) for (const it of sc.items || []) for (const p of it.phones || []) {
    if (p.img && !p.img.startsWith('data:')) {
      const f = path.resolve(reel.dir, p.img);
      if (!fs.existsSync(f)) { console.warn(`  ! image nahi mili: ${f}`); delete p.img; continue; }
      const ext = path.extname(f).slice(1).toLowerCase().replace('jpg', 'jpeg');
      p.img = `data:image/${ext};base64,${fs.readFileSync(f).toString('base64')}`;
    }
  }
}

// ---------------- html ----------------
function pageHTML() {
  const fdir = path.join(ROOT, 'node_modules/@fontsource/baloo-2/files');
  const faces = [];
  for (const w of [500, 600, 700, 800]) for (const sub of ['devanagari', 'latin']) {
    const f = path.join(fdir, `baloo-2-${sub}-${w}-normal.woff2`);
    if (fs.existsSync(f)) faces.push(`@font-face{font-family:'Baloo 2';font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(f).toString('base64')}) format('woff2');${sub === 'devanagari' ? 'unicode-range:U+0900-097F,U+1CD0-1CF9,U+200C-200D,U+20A8,U+20B9,U+25CC,U+A830-A839,U+A8E0-A8FF;' : ''}}`);
  }
  return fs.readFileSync(path.join(__dirname, 'template.html'), 'utf8').replace('/*__FONTS__*/', faces.join('\n'));
}

// ---------------- audio mix ----------------
function buildAudio(reel, outWav) {
  const inputs = [], filters = [], labels = [];
  let nIn = 0; const addIn = (...a) => { inputs.push(...a); return nIn++; };
  const T = reel.total.toFixed(3);
  // voice
  reel.scenes.forEach((sc) => {
    if (!sc.audio) return;
    const k = addIn('-i', sc.audio);
    filters.push(`[${k}:a]aresample=44100,aformat=channel_layouts=stereo,adelay=${Math.round(sc.start * 1000)}|${Math.round(sc.start * 1000)},volume=${reel.voiceVolume ?? 1.3}[v${k}]`);
    labels.push(`[v${k}]`);
  });
  const hasVoice = labels.length > 0;
  // sfx: pop on every item, whoosh on every scene change
  if (!flag('no-sfx') && reel.sfx !== false) {
    const pops = [], wh = [];
    reel.scenes.forEach((sc, i) => {
      if (i > 0) wh.push(sc.start);
      for (const it of sc.items || []) if (!['space'].includes(it.t) && it.sfx !== false) pops.push(sc.start + (it.at || 0));
    });
    const popIdx = addIn('-f', 'lavfi', '-i', "aevalsrc='0.55*sin(2*PI*(500+2200*t)*t)*exp(-38*t)':s=44100:d=0.14");
    const whIdx = addIn('-f', 'lavfi', '-i', 'anoisesrc=d=0.35:c=pink:a=0.5:r=44100');
    const sv = reel.sfxVolume ?? (hasVoice ? 0.18 : 0.3);
    if (pops.length) {
      filters.push(`[${popIdx}:a]aformat=channel_layouts=stereo,volume=${sv},asplit=${pops.length}${pops.map((_, j) => `[p${j}]`).join('')}`);
      pops.forEach((t, j) => { filters.push(`[p${j}]adelay=${Math.round(t * 1000)}|${Math.round(t * 1000)}[pd${j}]`); labels.push(`[pd${j}]`); });
    }
    if (wh.length) {
      filters.push(`[${whIdx}:a]aformat=channel_layouts=stereo,highpass=f=900,lowpass=f=6000,afade=t=in:d=0.15,afade=t=out:st=0.15:d=0.2,volume=${sv * 0.8},asplit=${wh.length}${wh.map((_, j) => `[w${j}]`).join('')}`);
      wh.forEach((t, j) => { const d = Math.max(0, Math.round((t - 0.15) * 1000)); filters.push(`[w${j}]adelay=${d}|${d}[wd${j}]`); labels.push(`[wd${j}]`); });
    }
  }
  // music (looped, ducked under voice)
  const music = opt('music', reel.music ? path.resolve(reel.dir, reel.music) : null);
  if (music && fs.existsSync(music)) {
    const k = addIn('-stream_loop', '-1', '-i', music);
    filters.push(`[${k}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:${T},volume=${reel.musicVolume ?? (hasVoice ? 0.12 : 0.35)},afade=t=out:st=${Math.max(0, reel.total - 1.5).toFixed(2)}:d=1.5[m]`);
    labels.push('[m]');
  } else if (music) console.warn(`  ! music file nahi mili: ${music}`);

  if (!labels.length) { run('ffmpeg', ['-y', '-v', 'error', '-f', 'lavfi', '-i', `anullsrc=r=44100:cl=stereo`, '-t', T, outWav]); return; }
  filters.push(`${labels.join('')}amix=inputs=${labels.length}:normalize=0:duration=longest,alimiter=limit=0.95,apad[out]`);
  const fc = path.join(path.dirname(outWav), 'mix.txt'); fs.writeFileSync(fc, filters.join(';\n'));
  run('ffmpeg', ['-y', '-v', 'error', ...inputs, '-filter_complex_script', fc, '-map', '[out]', '-t', T, '-ar', '44100', outWav]);
}

// ---------------- render ----------------
async function renderReel(file, browser) {
  const reel = loadScript(file);
  console.log(`\n▶ ${reel.series}/${reel.name}  —  ${reel.title || ''}`);
  layoutTimeline(reel); inlineImages(reel);
  const total = reel.total, frames = Math.ceil(total * FPS);
  console.log(`  ${reel.scenes.length} scenes, ${total.toFixed(1)}s, ${frames} frames`);

  const page = await browser.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: SCALE });
  await page.setContent(pageHTML(), { waitUntil: 'load' });
  await page.evaluate((r) => window.setup(r), { scenes: reel.scenes, handle: reel.handle, dayTag: reel.dayTag });

  const outBase = path.join(OUT_DIR, reel.series);
  fs.mkdirSync(outBase, { recursive: true });

  if (flag('preview')) {
    const pdir = path.join(outBase, 'preview', reel.name); fs.mkdirSync(pdir, { recursive: true });
    for (const [i, sc] of reel.scenes.entries()) {
      await page.evaluate((t) => window.renderFrame(t), sc.start + sc.dur - 0.05);
      await page.screenshot({ path: path.join(pdir, `${String(i + 1).padStart(2, '0')}.jpg`), type: 'jpeg', quality: 85 });
    }
    run('ffmpeg', ['-y', '-v', 'error', '-pattern_type', 'glob', '-i', path.join(pdir, '[0-9]*.jpg'), '-vf', `scale=270:-1,tile=${Math.min(8, reel.scenes.length)}x${Math.ceil(reel.scenes.length / 8)}:padding=6:color=black`, '-frames:v', '1', path.join(outBase, 'preview', `${reel.name}-sheet.jpg`)]);
    console.log(`  ✓ preview: ${path.join(outBase, 'preview', reel.name + '-sheet.jpg')}`);
    await page.close(); return;
  }

  const tmp = fs.mkdtempSync(path.join(require('os').tmpdir(), 'reel-'));
  const vid = path.join(tmp, 'v.mp4'), wav = path.join(tmp, 'a.wav');
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-r', String(FPS), vid], { stdio: ['pipe', 'inherit', 'inherit'] });
  const ffDone = new Promise((res, rej) => ff.on('close', (c) => (c === 0 ? res() : rej(new Error('ffmpeg encode failed')))));
  const t0 = Date.now();
  for (let f = 0; f < frames; f++) {
    await page.evaluate((t) => window.renderFrame(t), f / FPS);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if (f % 150 === 0) process.stdout.write(`  frame ${f}/${frames} (${((Date.now() - t0) / 1000).toFixed(0)}s)\r`);
  }
  ff.stdin.end(); await ffDone; await page.close();
  buildAudio(reel, wav);
  const out = path.join(outBase, `${reel.name}.mp4`);
  run('ffmpeg', ['-y', '-v', 'error', '-i', vid, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]);
  fs.rmSync(tmp, { recursive: true, force: true });
  writeNotes(reel, path.join(outBase, `${reel.name}.txt`));
  console.log(`  ✓ ${out}  (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
}

// caption + recording script
function writeNotes(reel, f) {
  const fmt = (t) => `${Math.floor(t / 60)}:${(t % 60).toFixed(1).padStart(4, '0')}`;
  const L = [];
  L.push(`# ${reel.title || reel.name}`, '', '## Instagram caption', reel.caption || '', '', (reel.hashtags || []).map((h) => '#' + h.replace(/^#/, '')).join(' '), '');
  L.push('## Voiceover script (khud record karna ho toh har line alag file me: voice/' + `${reel.series}/${reel.name}/01.mp3, 02.mp3 ...)`, '');
  reel.scenes.forEach((sc, i) => L.push(`${String(i + 1).padStart(2, '0')}  [${fmt(sc.start)}]  ${(sc.voice || '(silent)').replace(/\*/g, '')}`));
  fs.writeFileSync(f, L.join('\n') + '\n');
}

(async () => {
  if (!targets.length) { console.log('Usage: node src/build.js <script.json | series-folder> [--tts] [--music file] [--preview] [--no-sfx] [--fps 30] [--scale 2]'); process.exit(1); }
  const files = [];
  for (const t of targets) {
    const p = path.resolve(t);
    if (fs.statSync(p).isDirectory()) fs.readdirSync(p).filter((x) => x.endsWith('.json') && x !== 'series.json').sort().forEach((x) => files.push(path.join(p, x)));
    else files.push(p);
  }
  const { chromium } = require('playwright');
  const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
  try { for (const f of files) await renderReel(f, browser); } finally { await browser.close(); }
})().catch((e) => { console.error(e); process.exit(1); });
