/* Playgama build only: the Bridge first, then the game's files, then the game itself. */
(async () => {
  const VERSION = '__VERSION__';
  const FILES = ['config', 'engine', 'sound', 'portal', 'perf', 'art', 'view'];
  const add = (tag, props) => new Promise((ok, fail) => {
    const el = Object.assign(document.createElement(tag), props);
    el.onload = ok; el.onerror = () => fail(new Error('Could not load ' + (props.src || props.href)));
    document.head.append(el);
  });
  const script = n => add('script', { src: `js/${n}.js` });
  bridge.gameVersion = VERSION;
  let up = true;
  try { await bridge.initialize(); } catch (e) { up = false; console.warn('Bridge did not start; playing without it.', e); }
  const progress = v => { try { if (up) bridge.setGameLoadingProgress(Math.round(v)); } catch { /* only informative */ } };
  progress(0);
  if (document.readyState === 'loading') await new Promise(ok => addEventListener('DOMContentLoaded', ok, { once: true }));
  await add('link', { rel: 'stylesheet', href: 'style.css' });
  progress(10);
  for (const [i, n] of FILES.entries()) { await script(n); progress(10 + 30 * (i + 1) / FILES.length); }
  await Sound.load(k => progress(40 + 55 * k));
  await Promise.all(['500', '700'].map(w => document.fonts.load(w + ' 16px Chakra').catch(() => {})));
  progress(100);
  await script('game');
})();
