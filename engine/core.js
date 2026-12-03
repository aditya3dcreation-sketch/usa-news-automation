// Core helpers for the 2D doodle animation engine.
// Runs inside Chromium (see engine/render.js). Everything draws on a 1920x1080 canvas.

const W = 1920, H = 1080;

// Channel palette: dark room, soft grey outlines, cyan/violet = the Feed (bad habit),
// amber = time / willpower, orange hoodie = our hero.
const PAL = {
  bg: '#0b0d12',
  line: '#5d6473',
  lineSoft: '#30353f',
  furniture: '#12151b',
  skin: '#ece6dc',
  skinEdge: '#c9bfae',
  hair: '#3b2f2a',
  hoodie: '#d9824a',
  hoodieDark: '#a85f31',
  blanket: '#253049',
  blanketLine: '#56627d',
  text: '#f2f2f2',
  feed: '#38e1ff',
  feedDeep: '#7b5cff',
  amber: '#ffb347',
  danger: '#ff5a5a',
  moon: '#dfe3ea',
};

// ---------- math / timing ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const prog = (t, a, b) => clamp((t - a) / (b - a));
const easeInOut = t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const easeOut = t => 1 - Math.pow(1 - t, 3);
// 0 -> 1 -> 0 envelope for something visible between a and b.
const fade = (t, a, b, fin = 0.35, fout = 0.35) =>
  Math.min(prog(t, a, a + fin), 1 - prog(t, b - fout, b));
// Deterministic pseudo-random in [0,1) so every render is identical.
const rand = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const pulse = (t, speed = 2) => 0.5 + 0.5 * Math.sin(t * speed * Math.PI * 2);

// ---------- drawing primitives ----------
function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
function circle(ctx, x, y, r) { ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); }
function line(ctx, pts) {
  ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
}
function stroke(ctx, color = PAL.line, w = 4) {
  ctx.strokeStyle = color; ctx.lineWidth = w; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke();
}
function fill(ctx, color) { ctx.fillStyle = color; ctx.fill(); }
function withGlow(ctx, color, blur, fn, passes = 2) {
  ctx.save(); ctx.shadowColor = color; ctx.shadowBlur = blur;
  for (let i = 0; i < passes; i++) fn();
  ctx.restore();
}
function withAlpha(ctx, a, fn) {
  if (a <= 0.001) return;
  ctx.save(); ctx.globalAlpha *= a; fn(); ctx.restore();
}
// Zoom the whole scene around (cx, cy).
function camera(ctx, scale, cx, cy, fn) {
  ctx.save(); ctx.translate(cx, cy); ctx.scale(scale, scale); ctx.translate(-cx, -cy); fn(); ctx.restore();
}

// ---------- text ----------
function font(size, family = 'Hand') { return `${size}px ${family}, sans-serif`; }
function text(ctx, str, x, y, { size = 44, color = PAL.text, align = 'center', alpha = 1, glow = null, spacing = 0, family = 'Hand' } = {}) {
  withAlpha(ctx, alpha, () => {
    ctx.font = font(size, family); ctx.textAlign = align; ctx.textBaseline = 'middle';
    ctx.letterSpacing = `${spacing}px`;
    ctx.fillStyle = color;
    if (!glow && size >= 44) { ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.95)'; ctx.shadowBlur = 18; ctx.fillText(str, x, y); ctx.fillText(str, x, y); ctx.restore(); }
    if (glow) withGlow(ctx, glow, 24, () => ctx.fillText(str, x, y), 2);
    ctx.fillText(str, x, y);
    ctx.letterSpacing = '0px';
  });
}

// Captions: one list per film.
//   kind 'sub'     -> narrator line, bottom centre (white)
//   kind 'whisper' -> the Feed talking (cyan, glowing) at x,y
//   kind 'say'     -> a character speaking, small bubble at x,y
//   kind 'label'   -> corner chapter label ("SCHOOL NIGHT")
function captions(ctx, t, list) {
  for (const c of list) {
    const a = fade(t, c.a, c.b, 0.3, 0.3);
    if (a <= 0) continue;
    if (c.kind === 'sub') text(ctx, c.text, W / 2, H - 120, { size: 50, alpha: a });
    else if (c.kind === 'whisper') {
      // letters appear one by one, like it is typing to him
      const n = Math.floor(c.text.length * prog(t, c.a, c.a + 0.8));
      text(ctx, c.text.slice(0, n), c.x, c.y, { size: 42, color: c.color || PAL.feed, glow: c.color || PAL.feed, alpha: a });
    } else if (c.kind === 'say') {
      withAlpha(ctx, a, () => {
        ctx.font = font(34);
        const w = ctx.measureText(c.text).width + 36;
        rr(ctx, c.x - w / 2, c.y - 28, w, 56, 18); fill(ctx, 'rgba(10,12,16,.85)'); stroke(ctx, PAL.line, 2);
        text(ctx, c.text, c.x, c.y + 1, { size: 34 });
      });
    } else if (c.kind === 'label') {
      text(ctx, c.text, W - 70, H - 60, { size: 30, align: 'right', color: '#9aa1ad', alpha: a, spacing: 3 });
    }
  }
}

// ---------- finishing ----------
function vignette(ctx, strength = 0.75) {
  const g = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 1.0);
  g.addColorStop(0, 'rgba(0,0,0,0)');
  g.addColorStop(1, `rgba(0,0,0,${strength})`);
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}
// Soft coloured light pool (phone glow on the face, moonlight...).
function lightPool(ctx, x, y, r, color, alpha) {
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, color.replace('A', alpha)); g.addColorStop(1, color.replace('A', 0));
  ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2);
}

// Scene sequencer: [{a, b, draw(ctx, localT, t)}]; dips to black between scenes.
function playScenes(ctx, t, scenes, dip = 0.35) {
  for (const s of scenes) {
    if (t < s.a || t >= s.b) continue;
    const a = Math.min(prog(t, s.a, s.a + dip), 1 - prog(t, s.b - dip, s.b));
    withAlpha(ctx, s.noFadeIn && t < s.a + dip ? 1 : a, () => s.draw(ctx, t - s.a, t));
  }
}
