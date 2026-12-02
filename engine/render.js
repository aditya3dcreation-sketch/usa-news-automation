#!/usr/bin/env node
// Render a film script to MP4 (or a few still PNGs for quick checks).
//
//   node engine/render.js films/doomscrolling/test.js                 -> out/test.mp4
//   node engine/render.js films/doomscrolling/test.js --still 2,8,14  -> out/test_2.png ...
//   node engine/render.js films/doomscrolling/test.js --out my.mp4 --no-music
//
// Needs: Playwright + Chromium, ffmpeg, python3 + numpy (for the soundtrack).

const path = require('path');
const fs = require('fs');
const { spawn, spawnSync } = require('child_process');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');

function parseArgs(argv) {
  const a = { film: null, out: null, stills: null, music: true };
  for (let i = 0; i < argv.length; i++) {
    const v = argv[i];
    if (v === '--out') a.out = argv[++i];
    else if (v === '--still') a.stills = argv[++i].split(',').map(Number);
    else if (v === '--no-music' || v === '--no-audio') a.music = false;
    else a.film = v;
  }
  if (!a.film) { console.error('usage: node engine/render.js <film.js> [--out file.mp4] [--still t1,t2] [--no-music]'); process.exit(1); }
  return a;
}

async function setupPage(filmPath) {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('pageerror', e => { console.error('page error:', e.message); process.exit(1); });
  await page.setContent('<html><body style="margin:0;background:#000"><canvas id="c" width="1920" height="1080"></canvas></body></html>');
  const fontB64 = fs.readFileSync(path.join(ROOT, 'assets/fonts/PatrickHand-Regular.woff')).toString('base64');
  await page.evaluate(async b64 => {
    const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
    const f = new FontFace('Hand', bin.buffer); await f.load(); document.fonts.add(f);
  }, fontB64);
  for (const f of ['engine/core.js', 'engine/props.js', 'engine/characters.js']) await page.addScriptTag({ path: path.join(ROOT, f) });
  await page.addScriptTag({ path: filmPath });
  return { browser, page };
}

const grab = (page, t) => page.evaluate(t => {
  const c = document.getElementById('c'); const ctx = c.getContext('2d');
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.shadowBlur = 0;
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, 1920, 1080);
  FILM.render(ctx, t);
  return c.toDataURL('image/png').slice('data:image/png;base64,'.length);
}, t).then(b => Buffer.from(b, 'base64'));

(async () => {
  const args = parseArgs(process.argv.slice(2));
  const filmPath = path.resolve(args.film);
  const name = path.basename(filmPath, '.js');
  const outDir = path.join(ROOT, 'out'); fs.mkdirSync(outDir, { recursive: true });
  const { browser, page } = await setupPage(filmPath);
  const meta = await page.evaluate(() => ({ fps: FILM.fps, duration: FILM.duration, audio: FILM.audio || null }));

  if (args.stills) {
    for (const t of args.stills) {
      const file = path.join(outDir, `${name}_${t}.png`);
      fs.writeFileSync(file, await grab(page, t)); console.log('wrote', file);
    }
    await browser.close(); return;
  }

  // soundtrack: music with cuts + sound effects, described by FILM.audio
  let wav = null;
  if (args.music && meta.audio) {
    wav = path.join(outDir, `${name}_audio.wav`);
    const spec = path.join(outDir, `${name}_audio.json`);
    fs.writeFileSync(spec, JSON.stringify({ duration: meta.duration, ...meta.audio }, null, 2));
    const r = spawnSync('python3', [path.join(ROOT, 'tools/sound.py'), '--spec', spec, '--out', wav], { stdio: 'inherit' });
    if (r.status !== 0) { console.error('soundtrack generation failed'); process.exit(1); }
  }

  const out = path.resolve(args.out || path.join(outDir, `${name}.mp4`));
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(meta.fps), '-c:v', 'png', '-i', '-',
    ...(wav ? ['-i', wav] : []),
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
    ...(wav ? ['-c:a', 'aac', '-b:a', '192k', '-shortest'] : []), out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise(res => ff.on('close', res));

  const total = Math.round(meta.duration * meta.fps);
  const t0 = Date.now();
  for (let f = 0; f < total; f++) {
    const buf = await grab(page, f / meta.fps);
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % meta.fps === 0) process.stdout.write(`\rframe ${f}/${total}  (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
  }
  ff.stdin.end();
  const code = await done;
  await browser.close();
  console.log(code === 0 ? `\nwrote ${out}` : `\nffmpeg failed (${code})`);
  process.exit(code);
})();
