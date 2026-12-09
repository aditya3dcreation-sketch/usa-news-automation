// Frame-accurate driver. The build script calls setupScene() once per scene,
// then renderFrame(t) for every frame, and screenshots the page.
(() => {
  const bg = document.getElementById('bg');
  const sceneEl = document.getElementById('scene');
  const brandEl = document.getElementById('brand');
  const capEl = document.querySelector('#caption span');
  let current = null, cues = [], ctx = null;

  function buildBg() {
    bg.innerHTML = '<div class="grid"></div>' +
      Array.from({ length: 18 }, (_, i) => `<div class="dot" style="width:${6 + (i % 4) * 5}px;height:${6 + (i % 4) * 5}px"></div>`).join('');
  }

  function animateBg(T) {
    const g = bg.querySelector('.grid');
    if (g) g.style.transform = `translate(${(T * 12) % 64}px, ${(T * 6) % 64}px)`;
    bg.querySelectorAll('.dot').forEach((d, i) => {
      const x = (i * 211 + T * (8 + i % 5) * 3) % 1320 - 20;
      const y = (i * 137 + Math.sin(T * 0.5 + i) * 40 + 720) % 760 - 20;
      d.style.transform = `translate(${x}px, ${y}px)`;
    });
  }

  // Split narration into caption cues timed by character count.
  function makeCues(text, dur) {
    if (!text) return [];
    const words = text.split(/\s+/).filter(Boolean);
    const chunks = [];
    let cur = [];
    for (const w of words) {
      cur.push(w);
      const len = cur.join(' ').length;
      if (len > 38 || /[।,?!.]$/.test(w) && len > 14) { chunks.push(cur.join(' ')); cur = []; }
    }
    if (cur.length) chunks.push(cur.join(' '));
    const total = chunks.reduce((a, c) => a + c.length, 0);
    let acc = 0;
    const speech = Math.max(0.5, dur - 0.4);
    return chunks.map(c => { const s = acc / total * speech; acc += c.length; return { s, e: acc / total * speech, text: c }; });
  }

  window.initEpisode = (meta) => {
    ctx = {
      channel: meta.channel,
      tagline: meta.tagline,
      char: (name) => (meta.characters && meta.characters[name]) || {},
    };
    brandEl.textContent = meta.channel.toUpperCase();
    buildBg();
    if (document.fonts) return document.fonts.ready.then(() => true);
    return true;
  };

  window.setupScene = (scene, dur) => {
    sceneEl.innerHTML = '';
    bg.style.background = '';
    current = SCENES[scene.type](sceneEl, scene, ctx);
    cues = scene.captions === false ? [] : makeCues(scene.narration, dur);
    brandEl.style.display = scene.type === 'thumbnail' ? 'none' : '';
    return true;
  };

  // t: seconds into scene; T: seconds into episode
  window.renderFrame = (t, dur, T) => {
    animateBg(T);
    current.update(t, dur);
    // scene transition: quick fade/zoom in, fade out
    const pin = Math.min(1, t / 0.3), pout = Math.min(1, Math.max(0, (dur - t) / 0.2));
    sceneEl.style.opacity = Math.min(pin, pout);
    sceneEl.style.transform = `scale(${1.03 - 0.03 * pin})`;
    const cue = cues.find(c => t >= c.s && t < c.e + 0.15);
    capEl.textContent = cue ? cue.text : '';
    return true;
  };
})();
