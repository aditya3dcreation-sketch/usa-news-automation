/* Music and effects from audio/*.mp3 (sources in audio/CREDITS.txt), played through Web Audio. */
const Sound = (() => {
  const NAMES = ['tap', 'lift', 'place', 'refuse', 'clear', 'charge', 'spend', 'over', 'win', 'revive', 'blast', 'music'];
  const raw = {}, buffers = {}, blocked = new Set();
  let ctx = null, fx = null, bed = null, track = null, effects = true, music = true;

  /** Downloads the files; one that is missing only stays silent. */
  function load(step = () => {}) {
    let done = 0;
    return Promise.all(NAMES.map(async n => {
      try { const r = await fetch(`audio/${n}.mp3`); if (r.ok) raw[n] = await r.arrayBuffer(); } catch { /* opened from disk, or offline */ }
      step(++done / NAMES.length);
      if (ctx) decode(n);
    }));
  }
  async function decode(n) {
    if (!raw[n] || buffers[n]) return;
    const data = raw[n]; delete raw[n];
    try { buffers[n] = await ctx.decodeAudioData(data); } catch { return; }
    if (n === 'music') score();
  }
  /** Browsers only allow sound after a tap or a key press. */
  function wake() {
    try {
      if (!ctx) {
        ctx = new (window.AudioContext || window.webkitAudioContext)();
        fx = ctx.createGain(); fx.connect(ctx.destination);
        bed = ctx.createGain(); bed.gain.value = 0.45; bed.connect(ctx.destination);
        NAMES.forEach(decode);
      }
      sync();
    } catch { ctx = null; }
  }
  function sync() {
    if (!ctx) return;
    if (blocked.size) ctx.suspend(); else if (ctx.state !== 'running') ctx.resume();
  }
  function score() {
    if (!ctx || !buffers.music) return;
    if (music && !track) { track = ctx.createBufferSource(); track.buffer = buffers.music; track.loop = true; track.connect(bed); track.start(); }
    if (!music && track) { track.stop(); track = null; }
  }
  function hit(n, rate = 1, vol = 1, at = 0) {
    if (!effects || !ctx || blocked.size || !buffers[n]) return;
    const s = ctx.createBufferSource(), v = ctx.createGain();
    s.buffer = buffers[n]; s.playbackRate.value = rate; v.gain.value = vol;
    s.connect(v).connect(fx); s.start(ctx.currentTime + at);
  }
  const STEPS = [0, 2, 4, 7, 9, 12, 14, 16];
  return {
    load, wake,
    effects(v) { effects = v; },
    music(v) { music = v; score(); },
    /** Everything is silent while at least one reason (hidden tab, ad, portal) is active. */
    block(why, v) { if (v) blocked.add(why); else blocked.delete(why); sync(); },
    tap: () => hit('tap', 1, 0.7),
    lift: () => hit('lift', 1.3, 0.6),
    place: () => hit('place', 0.95 + Math.random() * 0.1),
    refuse: () => hit('refuse', 1, 0.7),
    clear(lines, combo) {
      const base = Math.min(STEPS.length - 1, combo - 1);
      hit('blast', 1, 0.5 + lines * 0.12);
      for (let i = 0; i < Math.min(3, lines); i++) hit('clear', 2 ** (STEPS[Math.min(STEPS.length - 1, base + i)] / 12), 0.9, i * 0.08);
    },
    charge: () => hit('charge', 1, 0.8, 0.12),
    spend: () => hit('spend'),
    revive: () => hit('revive'),
    over: () => hit('over'),
    win: () => hit('win'),
  };
})();
