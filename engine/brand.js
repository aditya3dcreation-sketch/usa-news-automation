#!/usr/bin/env node
// Render channel branding images defined in channel/brand.js -> channel/assets/<name>.png
//   NODE_PATH=$(npm root -g) node engine/brand.js [assetName ...]
const path = require('path');
const fs = require('fs');
const { ROOT, setupPage } = require('./page');

(async () => {
  const { browser, page } = await setupPage(path.join(ROOT, 'channel/brand.js'), { width: 2560, height: 1440 });
  const names = process.argv.slice(2).length ? process.argv.slice(2) : await page.evaluate(() => Object.keys(ASSETS));
  const outDir = path.join(ROOT, 'channel/assets'); fs.mkdirSync(outDir, { recursive: true });
  for (const n of names) {
    const b64 = await page.evaluate(n => {
      const a = ASSETS[n]; if (!a) throw new Error('unknown asset ' + n);
      const c = document.getElementById('c'); c.width = a.w; c.height = a.h;
      const ctx = c.getContext('2d'); ctx.clearRect(0, 0, a.w, a.h);
      if (!a.transparent) { ctx.fillStyle = '#000'; ctx.fillRect(0, 0, a.w, a.h); }
      a.draw(ctx);
      return c.toDataURL('image/png').split(',')[1];
    }, n);
    const file = path.join(outDir, `${n}.png`);
    fs.writeFileSync(file, Buffer.from(b64, 'base64')); console.log('wrote', file);
  }
  await browser.close();
})();
