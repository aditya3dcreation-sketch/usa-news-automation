// Renders slide frames: node render.js <frames.json> <outdir>
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const [, , framesFile, outDir] = process.argv;
  const { scenes, frames } = JSON.parse(fs.readFileSync(framesFile, 'utf8'));
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  await page.goto('file://' + path.resolve(__dirname, 'template.html'));
  await page.evaluate(() => document.fonts.ready);
  for (const f of frames) {
    await page.evaluate(([s, st]) => window.render(s, st), [scenes[f.scene], f.state]);
    await page.evaluate(() => document.fonts.ready);
    const out = path.join(outDir, f.name);
    const clip = f.state.thumb ? undefined : undefined;
    await page.screenshot({ path: out, clip });
  }
  await browser.close();
  console.log('rendered', frames.length);
})();
