// @include films/doomscrolling/film.js
// SHORT #1 — "It was holding him." 9:16, ~33 s, hook-first (see CLAUDE.md hook rules).
// Reuses the film's scenes (SCENES from film.js), framed into a 1080-wide window.

FILM.width = 1080; FILM.height = 1920; FILM.duration = 33;

const SW = 1080, SH = 1920, WIN_Y = 430, Z = 1.25, WH = 1080 * Z; // world shown at 1.25x inside y 430..1780 (864 world px wide)
const sceneAt = a => SCENES.find(s => s.a === a);

// clips: short time [a,b) -> film scene (by start time), local time l0 + (t-a)*speed, world crop left x
const CLIPS = [
  { a: 0,    b: 5.5,  scene: 14,    l0: 1.4, cropX: 170 },  // the Feed grabs the phone
  { a: 5.5,  b: 9.5,  scene: 8,     l0: 0.4, cropX: 528 },  // swipe swipe swipe
  { a: 9.5,  b: 16,   scene: 103,   l0: 4.5, cropX: 528 },  // black screen reflection
  { a: 16,   b: 23.5, scene: 116,   l0: 3.0, cropX: 860 },  // he puts the phone out, cable snaps
  { a: 23.5, b: 29.5, scene: 172.2, l0: 0.0, cropX: 800 },  // "not tonight." — shatter
];

const SHORT_CAPS = [
  { a: 0.15, b: 2.8, text: 'He thought he was holding the phone.' },
  { a: 2.9, b: 5.4, text: 'It was holding him.' },
  { a: 5.7, b: 9.3, text: 'Swipe. Laugh. Swipe. Forget.' },
  { a: 10.0, b: 12.8, text: "The feed wasn't showing him the world." },
  { a: 13.0, b: 15.8, text: 'It was taking his.' },
  { a: 20.2, b: 23.3, text: 'Night one was the hardest.' },
  { a: 24.0, b: 26.6, text: '"not tonight."', color: PAL.amber },
];
const SHORT_WHISPERS = [
  { a: 1.4, b: 5.3, text: "you're not tired yet." },
  { a: 16.4, b: 19.8, text: "you'll miss everything." },
];

// Huge white words with a fat black outline (thumbnail style).
function bigWord(ctx, str, x, y, size, color = '#ffffff', alpha = 1) {
  withAlpha(ctx, alpha, () => {
    ctx.save(); ctx.font = font(size, 'Heavy'); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
    const w = ctx.measureText(str).width; ctx.translate(x, y); if (w > 1000) ctx.scale(1000 / w, 1000 / w);
    ctx.strokeStyle = '#000'; ctx.lineWidth = size * 0.2; ctx.strokeText(str, 0, 0);
    ctx.fillStyle = color; ctx.fillText(str, 0, 0); ctx.restore();
  });
}

// Wrapped subtitle, centred in the 1080 frame.
function shortSub(ctx, str, y, alpha, color = PAL.text) {
  ctx.font = font(64); const words = str.split(' '), lines = [];
  let cur = '';
  for (const w of words) { const nx = cur ? cur + ' ' + w : w; if (ctx.measureText(nx).width > 940 && cur) { lines.push(cur); cur = w; } else cur = nx; }
  lines.push(cur);
  lines.forEach((l, i) => text(ctx, l, SW / 2, y + (i - (lines.length - 1) / 2) * 74, { size: 64, alpha, color }));
}

FILM.render = function (ctx, t) {
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, SW, SH);

  // the world window
  for (const c of CLIPS) {
    if (t < c.a || t >= c.b) continue;
    const dip = 0.15;
    const a = Math.min(c.a === 0 ? 1 : prog(t, c.a, c.a + dip), 1 - prog(t, c.b - dip, c.b));
    withAlpha(ctx, a, () => {
      ctx.save(); ctx.beginPath(); ctx.rect(0, WIN_Y, SW, WH); ctx.clip();
      ctx.translate(0, WIN_Y); ctx.scale(Z, Z); ctx.translate(-c.cropX, 0);
      ctx.fillStyle = PAL.bg; ctx.fillRect(c.cropX, 0, SW, 1080);
      sceneAt(c.scene).draw(ctx, c.l0 + (t - c.a), t);
      ctx.restore();
    });
  }
  // soft fade of the window edges into the black bands
  for (const [y0, y1] of [[WIN_Y, WIN_Y + 140], [WIN_Y + WH, WIN_Y + WH - 140]]) {
    const g = ctx.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, 'rgba(0,0,0,1)'); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.fillRect(0, Math.min(y0, y1), SW, 140);
  }

  // top hook text (stays the whole short, changes at the turn)
  if (t < 16) {
    bigWord(ctx, 'YOUR PHONE IS', SW / 2, 230, 96);
    bigWord(ctx, 'HOLDING YOU.', SW / 2, 345, 120, '#ff4d4d');
  } else if (t < 29.5) {
    bigWord(ctx, 'HOW HE', SW / 2, 230, 96, '#ffffff', prog(t, 16, 16.3));
    bigWord(ctx, 'FOUGHT BACK.', SW / 2, 345, 120, PAL.amber, prog(t, 16, 16.3));
  }

  // whispers (cyan, typing) inside the window top
  for (const w of SHORT_WHISPERS) {
    const al = fade(t, w.a, w.b, 0.2, 0.3); if (al <= 0) continue;
    const n = Math.floor(w.text.length * prog(t, w.a, w.a + 0.8));
    text(ctx, w.text.slice(0, n), SW / 2, WIN_Y + 110, { size: 56, color: PAL.feed, glow: PAL.feed, alpha: al });
  }
  // subtitles just under the picture
  for (const c of SHORT_CAPS) {
    const al = fade(t, c.a, c.b, 0.2, 0.25); if (al > 0) shortSub(ctx, c.text, 1480, al, c.color);
  }

  // end card
  if (t >= 29.5) {
    const lt = t - 29.5;
    bigWord(ctx, 'EVERY NIGHT IS', SW / 2, 760, 96, '#ffffff', prog(lt, 0.1, 0.4));
    bigWord(ctx, 'A TINY WAR.', SW / 2, 880, 120, PAL.amber, prog(lt, 0.3, 0.6));
    hourglass(ctx, SW / 2, 1080, 80, 1, t);
    text(ctx, 'full film on the channel', SW / 2, 1250, { size: 56, alpha: prog(lt, 1.0, 1.4) });
    text(ctx, 'TINY WARS', SW / 2, 1340, { size: 44, family: 'Heavy', color: '#9aa1ad', alpha: prog(lt, 1.2, 1.6), spacing: 6 });
  }
};

// ---- sound: hit at 0, cuts on every turn
const sw = FEED_SWIPES.filter(s => s >= 0.4 && s < 4.4).map(s => ({ t: 5.5 + s - 0.4, kind: 'swipe' }));
FILM.audio = {
  bpm: 84, seed: 21,
  music: [
    { a: 0, b: 5.5, mode: 'muffled' },
    { a: 5.5, b: 9.5, mode: 'full' },
    { a: 9.5, b: 16, mode: 'silent', stop: 'tape' },
    { a: 16, b: 22.4, mode: 'muffled' },
    { a: 22.4, b: 23.5, mode: 'calm' },
    { a: 23.5, b: 26.3, mode: 'silent', stop: 'hard' },
    { a: 26.3, b: 33, mode: 'full' },
  ],
  sfx: [
    { t: 0.0, kind: 'impact' }, { t: 0.0, kind: 'drone', dur: 5.4 }, { t: 0.4, kind: 'heartbeat', dur: 4.8 },
    ...sw,
    { t: 9.6, kind: 'heartbeat', dur: 6.2 }, { t: 9.6, kind: 'drone', dur: 6.4, gain: 0.4 },
    { t: 11.8, kind: 'riser', dur: 1.2 }, { t: 13.0, kind: 'impact', gain: 0.7 }, { t: 13.0, kind: 'ring', dur: 3 },
    { t: 16.0, kind: 'drone', dur: 6.4 }, { t: 17.5, kind: 'door', gain: 0.4 },
    { t: 21.6, kind: 'riser', dur: 0.8 }, { t: 22.4, kind: 'door' }, { t: 22.4, kind: 'snap' }, { t: 22.4, kind: 'impact', gain: 0.7 },
    { t: 23.6, kind: 'heartbeat', dur: 2.6 }, { t: 25.1, kind: 'riser', dur: 1.2 }, { t: 26.3, kind: 'impact' }, { t: 26.3, kind: 'shatter' },
    { t: 29.6, kind: 'bell', gain: 0.6 },
  ],
};
