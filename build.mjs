#!/usr/bin/env node
// Builds one episode: narration (Piper TTS) -> animated frames (Chromium) -> MP4,
// plus thumbnail and upload metadata.
//   node build.mjs episodes/chai-tapri            full video
//   node build.mjs episodes/chai-tapri --preview  stills only (one frame per scene)
import { createRequire } from 'node:module';
import { spawn, execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
// playwright may be installed globally (require resolves NODE_PATH; ESM import does not)
const { chromium } = createRequire(import.meta.url)('playwright');
const epDir = path.resolve(process.argv[2] || 'episodes/chai-tapri');
const PREVIEW = process.argv.includes('--preview');
const ONLY = (process.argv.find(a => a.startsWith('--scenes=')) || '').split('=')[1];

const channel = JSON.parse(fs.readFileSync(path.join(ROOT, 'channel.json'), 'utf8'));
const ep = JSON.parse(fs.readFileSync(path.join(epDir, 'script.json'), 'utf8'));
const out = path.join(epDir, 'out');
const tmp = path.join(out, 'tmp');
fs.mkdirSync(tmp, { recursive: true });
const FPS = channel.fps || 25;
const W = 1920, H = 1080;

let scenes = ep.scenes.map((s, i) => ({ ...s, idx: i }));
if (ONLY) { const [a, b] = ONLY.split('-').map(Number); scenes = scenes.filter(s => s.idx >= a && s.idx <= (b ?? a)); }

const run = (cmd, args, input) => execFileSync(cmd, args, { input, stdio: [input ? 'pipe' : 'ignore', 'pipe', 'pipe'] }).toString();
const probe = f => parseFloat(run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]));
const ts = s => { const m = Math.floor(s / 60), x = Math.floor(s % 60); return `${String(m).padStart(2, '0')}:${String(x).padStart(2, '0')}`; };

// ---------- 1. narration ----------
function tts() {
  console.log('▶ TTS');
  for (const s of scenes) {
    const wav = path.join(tmp, `n${s.idx}.wav`);
    const padded = path.join(tmp, `a${s.idx}.wav`);
    if (!fs.existsSync(padded) || process.argv.includes('--fresh')) {
      // Piper reads Devanagari; strip emoji / symbols it cannot speak
      const text = s.narration.replace(/[^\p{L}\p{M}\p{N}\s।,.?!-]/gu, ' ');
      run('python3', ['-m', 'piper', '-m', path.join(ROOT, channel.voice), '-f', wav,
        '--length-scale', String(channel.voiceSpeed || 1), '--sentence-silence', '0.3'], text);
      // 0.25s lead-in, 0.45s tail so scenes breathe
      run('ffmpeg', ['-y', '-v', 'error', '-i', wav, '-af', 'adelay=250|250,apad=pad_dur=0.45', '-ar', '44100', '-ac', '1', padded]);
    }
    s.dur = probe(padded);
    console.log(`  scene ${s.idx} ${s.type.padEnd(10)} ${s.dur.toFixed(1)}s`);
  }
}

// ---------- 2. audio mix ----------
function audio() {
  console.log('▶ audio mix');
  const list = path.join(tmp, 'list.txt');
  fs.writeFileSync(list, scenes.map(s => `file '${path.join(tmp, `a${s.idx}.wav`)}'`).join('\n'));
  const voice = path.join(tmp, 'voice.wav');
  run('ffmpeg', ['-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', voice]);
  const total = probe(voice);
  const mixed = path.join(tmp, 'mix.m4a');
  if (channel.music) {
    // soft original ambient bed: slow minor-ish chord pad with gentle pulse
    const pad = 'aevalsrc=' +
      "'0.05*(sin(2*PI*110*t)+0.7*sin(2*PI*130.81*t)+0.6*sin(2*PI*164.81*t)+0.4*sin(2*PI*220*t))*(0.6+0.4*sin(2*PI*0.25*t))" +
      "+0.03*sin(2*PI*55*t)*(0.5+0.5*sin(2*PI*1.0*t))':s=44100:d=" + (total + 1).toFixed(2);
    run('ffmpeg', ['-y', '-v', 'error', '-i', voice, '-f', 'lavfi', '-i', pad, '-filter_complex',
      '[1]lowpass=f=900,volume=0.35,afade=t=in:d=2,afade=t=out:st=' + (total - 2).toFixed(2) + ':d=2[m];' +
      '[0]highpass=f=70,acompressor=threshold=-18dB:ratio=3[v];[v][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5[a]',
      '-map', '[a]', '-c:a', 'aac', '-b:a', '192k', mixed]);
  } else {
    run('ffmpeg', ['-y', '-v', 'error', '-i', voice, '-af', 'loudnorm=I=-15:TP=-1.5', '-c:a', 'aac', '-b:a', '192k', mixed]);
  }
  return mixed;
}

// ---------- 3. frames ----------
async function openPage() {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: W / 1280 });
  await page.goto('file://' + path.join(ROOT, 'renderer', 'index.html'));
  await page.evaluate(m => window.initEpisode(m), { channel: channel.channel, tagline: channel.tagline, characters: ep.characters });
  return { browser, page };
}

async function renderVideo() {
  console.log('▶ render frames');
  const { browser, page } = await openPage();
  const silent = path.join(tmp, 'video.mp4');
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', String(FPS), silent], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise((res, rej) => ff.on('close', c => (c === 0 ? res() : rej(new Error('ffmpeg ' + c)))));
  const cdp = await page.context().newCDPSession(page);
  let T = 0, frameNo = 0;
  const t0 = Date.now();
  for (const s of scenes) {
    await page.evaluate(([sc, d]) => window.setupScene(sc, d), [s, s.dur]);
    const n = Math.round(s.dur * FPS);
    for (let f = 0; f < n; f++) {
      const t = f / FPS;
      await page.evaluate(([a, b, c]) => window.renderFrame(a, b, c), [t, s.dur, T + t]);
      const { data } = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 92, clip: { x: 0, y: 0, width: 1280, height: 720, scale: W / 1280 } });
      if (!ff.stdin.write(Buffer.from(data, 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
      frameNo++;
    }
    T += n / FPS;
    process.stdout.write(`  scene ${s.idx} done · ${frameNo} frames · ${((Date.now() - t0) / 1000).toFixed(0)}s\n`);
  }
  ff.stdin.end();
  await done;
  await browser.close();
  return silent;
}

async function stills() {
  const { browser, page } = await openPage();
  const dir = path.join(out, 'preview');
  fs.mkdirSync(dir, { recursive: true });
  for (const s of scenes) {
    const d = s.dur || 8;
    await page.evaluate(([sc, dd]) => window.setupScene(sc, dd), [s, d]);
    await page.evaluate(([a, b]) => window.renderFrame(a, b, a), [d * 0.92, d]);
    await page.screenshot({ path: path.join(dir, `scene${String(s.idx).padStart(2, '0')}-${s.type}.jpg`), quality: 85, type: 'jpeg' });
  }
  await thumbnail(page);
  await browser.close();
  console.log('▶ previews in', dir);
}

async function thumbnail(page) {
  await page.evaluate(([sc]) => window.setupScene(sc, 1), [ep.thumbnail]);
  await page.evaluate(() => window.renderFrame(1, 1, 0));
  await page.evaluate(() => { document.querySelector('#scene').style.transform = 'none'; document.querySelector('#scene').style.opacity = 1; });
  await page.screenshot({ path: path.join(out, 'thumbnail.jpg'), type: 'jpeg', quality: 92 });
}

function metadata() {
  let T = 0;
  const chapters = [];
  for (const s of scenes) {
    if (s.idx === 0) chapters.push(`00:00 Intro`);
    else if (s.chapter) chapters.push(`${ts(T)} ${s.chapter}`);
    T += Math.round(s.dur * FPS) / FPS;
  }
  const txt = `TITLE:\n${ep.title}\n\nDESCRIPTION:\n${ep.description}\n\n⏱️ Chapters\n${chapters.join('\n')}\n\nTAGS:\n${ep.tags.join(', ')}\n`;
  fs.writeFileSync(path.join(out, 'upload.txt'), txt);
  return T;
}

// ---------- main ----------
tts();
if (PREVIEW) { await stills(); process.exit(0); }
const mixed = audio();
const silent = await renderVideo();
const final = path.join(out, `${path.basename(epDir)}.mp4`);
run('ffmpeg', ['-y', '-v', 'error', '-i', silent, '-i', mixed, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'copy', '-shortest', '-movflags', '+faststart', final]);
const len = metadata();
const { browser, page } = await openPage();
await thumbnail(page);
await browser.close();
console.log(`✅ ${final}  (${ts(len)})\n   thumbnail.jpg + upload.txt in ${out}`);
