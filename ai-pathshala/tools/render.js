// Render reel frames with headless Chromium and encode with ffmpeg.
// usage: node render.js <episode_dir> [--preview t1,t2,...]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');

(async () => {
  const ep = path.resolve(process.argv[2]);
  const build = path.join(ep, 'build');
  const tl = JSON.parse(fs.readFileSync(path.join(build, 'timeline.json'), 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(__dirname, 'reel.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(tl => window.init(tl), tl);
  const canvas = await page.$('canvas');

  const pi = process.argv.indexOf('--preview');
  if (pi > 0) {
    const ts = process.argv[pi + 1].split(',').map(Number);
    for (const t of ts) {
      await page.evaluate(t => window.draw(t), t);
      await canvas.screenshot({ path: path.join(build, `preview_${t}.jpg`), type: 'jpeg', quality: 80 });
    }
    await browser.close(); return;
  }

  const fps = tl.fps, n = Math.ceil(tl.duration * fps);
  const out = path.join(ep, 'reel.mp4');
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-i', path.join(build, 'mix.wav'), '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = 0; f < n; f++) {
    await page.evaluate(t => window.draw(t), f / fps);
    const buf = await canvas.screenshot({ type: 'jpeg', quality: 93 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % 150 === 0) console.log(`frame ${f}/${n}`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log('wrote', out);
})();
