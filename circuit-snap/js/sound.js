/* Short synthwave cues made on the fly, so there are no audio files to load. */
const Sound = (() => {
  let ctx = null, out = null, noise = null, enabled = true, paused = false;
  function wake() {
    if (!enabled) return;
    try {
      if (!ctx) {
        ctx = new (window.AudioContext || window.webkitAudioContext)();
        out = ctx.createGain(); out.gain.value = 0.35;
        const squash = ctx.createDynamicsCompressor(); out.connect(squash).connect(ctx.destination);
        noise = ctx.createBuffer(1, ctx.sampleRate / 2, ctx.sampleRate);
        const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      }
      if (ctx.state === 'suspended' && !paused) ctx.resume();
    } catch { enabled = false; }
  }
  const on = () => enabled && !paused && ctx;
  function tone(freq, at, len, { type = 'sawtooth', vol = 0.3, to = freq, cut = 2400 } = {}) {
    const t = ctx.currentTime + at, o = ctx.createOscillator(), g = ctx.createGain(), f = ctx.createBiquadFilter();
    o.type = type; o.frequency.setValueAtTime(freq, t); o.frequency.exponentialRampToValueAtTime(to, t + len);
    f.type = 'lowpass'; f.frequency.setValueAtTime(cut, t); f.frequency.exponentialRampToValueAtTime(300, t + len);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.008); g.gain.exponentialRampToValueAtTime(0.0001, t + len);
    o.connect(f).connect(g).connect(out); o.start(t); o.stop(t + len + 0.02);
  }
  function zap(at, len, vol) {
    const t = ctx.currentTime + at, s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
    s.buffer = noise; f.type = 'bandpass'; f.Q.value = 5;
    f.frequency.setValueAtTime(5200, t); f.frequency.exponentialRampToValueAtTime(700, t + len);
    g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + len);
    s.connect(f).connect(g).connect(out); s.start(t); s.stop(t + len);
  }
  const SCALE = [0, 3, 5, 7, 10], note = n => 220 * 2 ** ((SCALE[n % 5] + 12 * Math.floor(n / 5)) / 12);
  const play = fn => (...a) => { if (on()) fn(...a); };
  return {
    wake,
    set(v) { enabled = v; if (v) wake(); },
    pause(v) { paused = v; if (ctx) { if (v) ctx.suspend(); else ctx.resume(); } },
    lift: play(() => tone(520, 0, 0.06, { type: 'triangle', vol: 0.18, to: 700 })),
    place: play(() => { tone(150, 0, 0.1, { type: 'square', vol: 0.25, to: 80, cut: 900 }); tone(900, 0, 0.03, { type: 'triangle', vol: 0.12 }); }),
    refuse: play(() => tone(130, 0, 0.14, { type: 'square', vol: 0.12, to: 95, cut: 600 })),
    clear: play((lines, combo) => {
      const base = Math.min(12, combo - 1);
      zap(0, 0.28 + lines * 0.06, 0.5);
      for (let i = 0; i < 2 + lines; i++) tone(note(base + i), i * 0.06, 0.26, { vol: 0.24, cut: 3200 });
      tone(55, 0, 0.4, { vol: 0.3, cut: 500 });
    }),
    charge: play(() => { tone(660, 0.12, 0.12, { type: 'triangle', vol: 0.25 }); tone(990, 0.2, 0.25, { type: 'triangle', vol: 0.25 }); }),
    spend: play(() => tone(300, 0, 0.18, { type: 'triangle', vol: 0.28, to: 900 })),
    over: play(() => { [7, 5, 3, 0].forEach((n, i) => tone(note(n) / 2, i * 0.16, 0.34, { vol: 0.22, cut: 1200 })); }),
    win: play(() => { [0, 2, 3, 5, 7].forEach((n, i) => tone(note(n + 2), i * 0.09, 0.4, { vol: 0.22, cut: 3000 })); }),
  };
})();
