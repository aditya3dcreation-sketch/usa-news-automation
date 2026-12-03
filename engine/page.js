// Shared headless-Chromium setup: canvas + hand-drawn font + engine scripts.
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');

async function setupPage(scriptPath, { width = 1920, height = 1080 } = {}) {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width, height } });
  page.on('pageerror', e => { console.error('page error:', e.message); process.exit(1); });
  await page.setContent(`<html><body style="margin:0;background:#000"><canvas id="c" width="${width}" height="${height}"></canvas></body></html>`);
  // 'Hand' = subtitles/body, 'Heavy' = big titles, 'Brush' = taglines
  for (const [family, file] of [['Hand', 'PatrickHand-Regular.woff'], ['Heavy', 'TitanOne-Regular.woff'], ['Brush', 'CaveatBrush-Regular.woff']]) {
    const b64 = fs.readFileSync(path.join(ROOT, 'assets/fonts', file)).toString('base64');
    await page.evaluate(async ([family, b64]) => {
      const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
      const f = new FontFace(family, bin.buffer); await f.load(); document.fonts.add(f);
    }, [family, b64]);
  }
  for (const f of ['engine/core.js', 'engine/props.js', 'engine/characters.js']) await page.addScriptTag({ path: path.join(ROOT, f) });
  // A film script can pull in another one first: `// @include films/x/film.js` (reuse its scenes).
  for (const m of fs.readFileSync(scriptPath, 'utf8').matchAll(/^\/\/ @include (\S+)/gm)) await page.addScriptTag({ path: path.join(ROOT, m[1]) });
  await page.addScriptTag({ path: scriptPath });
  // Vertical / custom size: FILM.width, FILM.height (default 1920x1080).
  await page.evaluate(() => { if (typeof FILM !== 'undefined' && FILM.width) { const c = document.getElementById('c'); c.width = FILM.width; c.height = FILM.height; } });
  return { browser, page };
}

module.exports = { ROOT, setupPage };
