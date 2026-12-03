// Reusable props: room furniture, clock, phone, hourglass meter, feed cards.

function floor(ctx, y) { line(ctx, [[-50, y], [W + 50, y]]); stroke(ctx, PAL.lineSoft, 3); }

function windowFrame(ctx, x, y, w, h, { moon = true, sky = null } = {}) {
  if (sky) { // 'sunset' | 'dawn' | 'day'
    const c = { sunset: ['#3a2a5a', '#e07a4a'], dawn: ['#2b3a63', '#f2b36d'], day: ['#5d8fc4', '#b9d6ef'] }[sky];
    const g = ctx.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, c[0]); g.addColorStop(1, c[1]);
    rr(ctx, x, y, w, h, 18); ctx.fillStyle = g; ctx.fill();
    lightPool(ctx, x + w / 2, y + h, w * 1.2, sky === 'day' ? 'rgba(200,225,255,A)' : 'rgba(255,170,100,A)', 0.12);
    moon = false;
  }
  if (moon) {
    lightPool(ctx, x + w * 0.68, y + h * 0.3, h * 0.9, 'rgba(223,227,234,A)', 0.07);
    withGlow(ctx, 'rgba(223,227,234,.7)', 40, () => { circle(ctx, x + w * 0.68, y + h * 0.3, h * 0.13); fill(ctx, PAL.moon); }, 1);
  }
  rr(ctx, x, y, w, h, 18); stroke(ctx);
  line(ctx, [[x + w / 2, y], [x + w / 2, y + h]]); stroke(ctx);
  line(ctx, [[x, y + h / 2], [x + w, y + h / 2]]); stroke(ctx);
}

function nightstand(ctx, x, floorY, w = 180, h = 170) {
  rr(ctx, x, floorY - h, w, h, 16); fill(ctx, PAL.furniture); stroke(ctx);
  line(ctx, [[x + 14, floorY - h * 0.55], [x + w - 14, floorY - h * 0.55]]); stroke(ctx, PAL.line, 3);
  circle(ctx, x + w / 2, floorY - h * 0.75, 6); fill(ctx, PAL.line);
}

function digitalClock(ctx, x, y, str, { color = PAL.amber } = {}) {
  rr(ctx, x, y, 150, 56, 20); fill(ctx, '#0e1015'); stroke(ctx, PAL.line, 3);
  text(ctx, str, x + 75, y + 30, { size: 40, color, glow: color });
}

// Bed in two layers so the hero can be drawn between them.
function bedBack(ctx, x, floorY, w) {
  rr(ctx, x, floorY - 230, 44, 230, 20); fill(ctx, PAL.furniture); stroke(ctx);          // headboard
  rr(ctx, x + 20, floorY - 110, w, 70, 22); fill(ctx, '#161a22'); stroke(ctx);           // mattress
  line(ctx, [[x + 40, floorY - 40], [x + 40, floorY]]); stroke(ctx);                        // legs
  line(ctx, [[x + w, floorY - 40], [x + w, floorY]]); stroke(ctx);
  ctx.beginPath(); ctx.ellipse(x + 130, floorY - 122, 85, 30, -0.05, 0, Math.PI * 2);     // pillow
  fill(ctx, '#2b303b'); stroke(ctx, PAL.line, 3);
}
function blanket(ctx, x, floorY, w) {
  ctx.beginPath();
  ctx.moveTo(x + 200, floorY - 70);
  ctx.bezierCurveTo(x + 210, floorY - 150, x + 330, floorY - 160, x + 420, floorY - 150);
  ctx.bezierCurveTo(x + 600, floorY - 140, x + w - 60, floorY - 145, x + w + 20, floorY - 110);
  ctx.lineTo(x + w + 25, floorY - 55); ctx.lineTo(x + 200, floorY - 55); ctx.closePath();
  fill(ctx, PAL.blanket); stroke(ctx, PAL.blanketLine, 4);
  ctx.beginPath(); ctx.moveTo(x + 470, floorY - 120); ctx.quadraticCurveTo(x + 600, floorY - 105, x + 700, floorY - 118);
  stroke(ctx, PAL.blanketLine, 3);
}

// Small phone held in a hand. Returns the screen centre (for light / cables).
function handPhone(ctx, x, y, rot, glow = 1, t = 0) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  rr(ctx, -16, -30, 32, 60, 7); fill(ctx, '#0a0b0e'); stroke(ctx, '#7a8290', 2.5);
  withGlow(ctx, PAL.feed, 30 * glow, () => { rr(ctx, -12, -25, 24, 50, 4); fill(ctx, `rgba(140,235,255,${0.55 + 0.35 * glow})`); }, 1);
  // tiny feed stripes moving on the screen
  ctx.save(); rr(ctx, -12, -25, 24, 50, 4); ctx.clip();
  const off = (t * 70) % 20;
  for (let i = -1; i < 4; i++) { ctx.fillStyle = 'rgba(30,40,80,.35)'; ctx.fillRect(-12, -25 + i * 20 - off, 24, 8); }
  ctx.restore();
  ctx.restore();
}

// The meter that sits above the hero: an hourglass of today's time.
// frac = sand left on top (1 full, 0 empty).
function hourglass(ctx, x, y, s, frac, t = 0) {
  const danger = frac < 0.25;
  const sand = danger ? `rgb(255,${Math.round(120 + 60 * pulse(t, 2))},90)` : PAL.amber;
  const glass = danger ? PAL.danger : '#aab2c0';
  ctx.save(); ctx.translate(x, y);
  const hw = s * 0.45, hh = s * 0.5, neck = s * 0.05;
  // sand top: triangle shrinking toward the neck
  const top = frac;
  if (top > 0.01) {
    const yy = -hh * 0.92 * top;
    ctx.beginPath(); ctx.moveTo(-neck - (hw - neck) * top, yy); ctx.lineTo(neck + (hw - neck) * top, yy);
    ctx.lineTo(neck, -2); ctx.lineTo(-neck, -2); ctx.closePath();
    withGlow(ctx, sand, 14, () => fill(ctx, sand), 1);
    // falling stream
    line(ctx, [[0, 0], [0, hh * 0.9]]); stroke(ctx, sand, 2.5);
  }
  // sand bottom: mound growing
  const bot = 1 - frac;
  if (bot > 0.01) {
    const peak = hh * 0.92 - hh * 0.8 * bot;
    ctx.beginPath(); ctx.moveTo(-hw * 0.92, hh * 0.92); ctx.quadraticCurveTo(0, peak - 10, hw * 0.92, hh * 0.92); ctx.closePath();
    withGlow(ctx, sand, 14, () => fill(ctx, sand), 1);
  }
  // glass outline
  ctx.beginPath();
  ctx.moveTo(-hw, -hh); ctx.lineTo(hw, -hh); ctx.lineTo(neck, 0); ctx.lineTo(hw, hh); ctx.lineTo(-hw, hh); ctx.lineTo(-neck, 0); ctx.closePath();
  withGlow(ctx, danger ? PAL.danger : 'rgba(0,0,0,0)', danger ? 18 : 0, () => stroke(ctx, glass, 3.5), 1);
  line(ctx, [[-hw - 8, -hh], [hw + 8, -hh]]); stroke(ctx, glass, 6);
  line(ctx, [[-hw - 8, hh], [hw + 8, hh]]); stroke(ctx, glass, 6);
  ctx.restore();
}

// One full-screen short-video "card" inside the phone close-up. Pure doodles, no real content.
function feedCard(ctx, i, x, y, w, h, t) {
  const hue = Math.floor(rand(i) * 360);
  const g = ctx.createLinearGradient(x, y, x, y + h);
  g.addColorStop(0, `hsl(${hue},55%,32%)`); g.addColorStop(1, `hsl(${(hue + 40) % 360},60%,16%)`);
  ctx.fillStyle = g; ctx.fillRect(x, y, w, h);
  const cx = x + w / 2, cy = y + h * 0.45, k = i % 4;
  ctx.save();
  if (k === 0) { // dancing stick figure
    const sw = Math.sin(t * 8) * 0.5;
    circle(ctx, cx, cy - 120, 34); fill(ctx, '#fff');
    line(ctx, [[cx, cy - 86], [cx, cy + 20]]); stroke(ctx, '#fff', 10);
    line(ctx, [[cx - 80, cy - 60 + sw * 60], [cx, cy - 50], [cx + 80, cy - 60 - sw * 60]]); stroke(ctx, '#fff', 10);
    line(ctx, [[cx - 50, cy + 110], [cx, cy + 20], [cx + 50, cy + 110]]); stroke(ctx, '#fff', 10);
  } else if (k === 1) { // laughing face
    circle(ctx, cx, cy, 120); fill(ctx, '#ffd34d');
    line(ctx, [[cx - 60, cy - 30], [cx - 30, cy - 45], [cx - 10, cy - 30]]); stroke(ctx, '#3a2a00', 8);
    line(ctx, [[cx + 10, cy - 30], [cx + 30, cy - 45], [cx + 60, cy - 30]]); stroke(ctx, '#3a2a00', 8);
    ctx.beginPath(); ctx.arc(cx, cy + 15, 60, 0, Math.PI); fill(ctx, '#3a2a00');
  } else if (k === 2) { // cat
    ctx.beginPath(); ctx.moveTo(cx - 110, cy - 40); ctx.lineTo(cx - 90, cy - 140); ctx.lineTo(cx - 30, cy - 90);
    ctx.lineTo(cx + 30, cy - 90); ctx.lineTo(cx + 90, cy - 140); ctx.lineTo(cx + 110, cy - 40);
    ctx.quadraticCurveTo(cx, cy + 120, cx - 110, cy - 40); fill(ctx, '#2a2a2e');
    circle(ctx, cx - 40, cy - 30, 20); fill(ctx, '#c8ff5a'); circle(ctx, cx + 40, cy - 30, 20); fill(ctx, '#c8ff5a');
  } else { // "rich life" car + money
    rr(ctx, cx - 150, cy - 10, 300, 80, 30); fill(ctx, '#e84a5f');
    rr(ctx, cx - 90, cy - 70, 180, 70, 30); fill(ctx, '#e84a5f');
    circle(ctx, cx - 90, cy + 75, 28); fill(ctx, '#111'); circle(ctx, cx + 90, cy + 75, 28); fill(ctx, '#111');
    for (let j = 0; j < 5; j++) { rr(ctx, cx - 160 + j * 70, cy - 200 + ((t * 120 + j * 40) % 120), 50, 26, 4); fill(ctx, '#7ddc7a'); }
  }
  ctx.restore();
  // caption bars + side buttons
  rr(ctx, x + 30, y + h - 190, w * 0.55, 22, 11); fill(ctx, 'rgba(255,255,255,.85)');
  rr(ctx, x + 30, y + h - 155, w * 0.38, 18, 9); fill(ctx, 'rgba(255,255,255,.5)');
  for (let j = 0; j < 3; j++) { circle(ctx, x + w - 50, y + h - 360 + j * 90, 26); fill(ctx, 'rgba(255,255,255,.8)'); }
  ctx.font = font(30); ctx.fillStyle = '#ff5a8a'; ctx.textAlign = 'center'; ctx.fillText('♥', x + w - 50, y + h - 358);
}

// Big phone held in two hands, scrolling an endless feed.
// swipeTimes: times (local seconds) at which the thumb swipes to the next card.
function phoneCloseUp(ctx, t, swipeTimes, clockStr = '3:31', cardFn = feedCard) {
  const pw = 520, ph = 1040, px = W / 2 - pw / 2, py = 150;
  lightPool(ctx, W / 2, py + 300, 900, 'rgba(56,225,255,A)', 0.12);
  // which card + scroll offset
  let pos = 0;
  for (const s of swipeTimes) pos += easeInOut(prog(t, s, s + 0.45));
  const sx = px + 22, sy = py + 22, sw = pw - 44, sh = ph - 44;
  rr(ctx, px, py, pw, ph, 64); fill(ctx, '#08090c'); stroke(ctx, '#7a8290', 4);
  ctx.save(); rr(ctx, sx, sy, sw, sh, 46); ctx.clip();
  const base = Math.floor(pos), frac = pos - base;
  for (let j = 0; j < 2; j++) cardFn(ctx, base + j + 3, sx, sy + (j - frac) * sh, sw, sh, t);
  text(ctx, clockStr, sx + 60, sy + 34, { size: 30 });
  ctx.restore();
  // thumb: rests low, slides up during each swipe
  let lift = 0;
  for (const s of swipeTimes) { const p = prog(t, s - 0.1, s + 0.45); lift = Math.max(lift, Math.sin(p * Math.PI)); }
  const thumbY = 900 - lift * 260;
  // sleeves + hands
  for (const side of [-1, 1]) {
    ctx.beginPath(); ctx.moveTo(W / 2 + side * 520, H + 40); ctx.lineTo(W / 2 + side * 300, 870);
    stroke(ctx, PAL.hoodie, 120);
  }
  line(ctx, [[W / 2 + 310, 880], [W / 2 + 130, thumbY]]); stroke(ctx, PAL.skin, 58);
  line(ctx, [[W / 2 - 330, 860], [W / 2 - 270, 760]]); stroke(ctx, PAL.skin, 58);
}

// Glowing cable from the Feed's hand to the phone. Amber beads (his hours) travel to the Feed.
function stealCable(ctx, from, to, t, { appear = 1, beads = 7, speed = 0.35 } = {}) {
  const cx = (from[0] + to[0]) / 2, cy = Math.min(from[1], to[1]) - 40;
  const pt = u => [
    (1 - u) * (1 - u) * to[0] + 2 * (1 - u) * u * cx + u * u * from[0],
    (1 - u) * (1 - u) * to[1] + 2 * (1 - u) * u * cy + u * u * from[1],
  ];
  // draw only `appear` of the cable, growing from the Feed's hand
  ctx.beginPath();
  const steps = 60;
  for (let i = 0; i <= steps; i++) {
    const u = 1 - (i / steps) * appear; const p = pt(u);
    i === 0 ? ctx.moveTo(p[0], p[1]) : ctx.lineTo(p[0], p[1]);
  }
  withGlow(ctx, PAL.feed, 22, () => stroke(ctx, PAL.feed, 3), 2);
  if (appear < 1) return;
  for (let i = 0; i < beads; i++) {
    const u = ((t * speed + i / beads) % 1);
    const p = pt(u);
    const c = u < 0.5 ? PAL.amber : PAL.feed;
    withGlow(ctx, c, 16, () => { circle(ctx, p[0], p[1], 7 - 3 * u); fill(ctx, c); }, 1);
  }
}


// ---------------------------------------------------------------- school / desk / art props

function desk(ctx, x, topY, w, floorY) {
  rr(ctx, x - w / 2, topY, w, 26, 8); fill(ctx, '#2a2420'); stroke(ctx, PAL.line, 3);
  line(ctx, [[x - w / 2 + 20, topY + 26], [x - w / 2 + 20, floorY]]); stroke(ctx, PAL.line, 6);
  line(ctx, [[x + w / 2 - 20, topY + 26], [x + w / 2 - 20, floorY]]); stroke(ctx, PAL.line, 6);
}

function chalkboard(ctx, x, y, w, h, lines = [], reveal = 1) {
  rr(ctx, x - 10, y - 10, w + 20, h + 20, 10); fill(ctx, '#4a3a2c');
  rr(ctx, x, y, w, h, 6); fill(ctx, '#1f3a2e');
  lines.forEach((l, i) => {
    const n = Math.floor(l.length * clamp(reveal * lines.length - i));
    text(ctx, l.slice(0, n), x + w / 2, y + 70 + i * 70, { size: i === 0 ? 64 : 48, color: i === 0 ? '#ffffff' : '#ffd36b' });
  });
}

// Door: open 0..1, leak = light under the door (colour 'rgba(r,g,b,A)').
function door(ctx, x, floorY, { w = 210, h = 440, open = 0, leak = 0, leakColor = 'rgba(56,225,255,A)', outside = '#05060a' } = {}) {
  rr(ctx, x - 10, floorY - h - 10, w + 20, h + 10, 6); fill(ctx, '#15181f'); stroke(ctx, PAL.line, 4);
  ctx.fillStyle = outside; ctx.fillRect(x, floorY - h, w, h);
  const pw = w * (1 - open * 0.85);
  rr(ctx, x, floorY - h, pw, h, 4); fill(ctx, '#2a2f3a'); stroke(ctx, PAL.line, 3);
  if (open < 0.5) { rr(ctx, x + 24, floorY - h + 30, pw - 48, h * 0.35, 6); stroke(ctx, '#3a4050', 3); circle(ctx, x + pw - 30, floorY - h * 0.48, 9); fill(ctx, '#9aa1ad'); }
  if (leak > 0) {
    lightPool(ctx, x + w / 2, floorY, w * 1.1, leakColor, 0.35 * leak);
    line(ctx, [[x + 6, floorY - 2], [x + w - 6, floorY - 2]]); withGlow(ctx, leakColor.replace('A', 1), 20, () => stroke(ctx, leakColor.replace('A', leak), 5), 1);
  }
}

// The hero's drawing at a skill level 0..5 inside a box. reveal 0..1 draws it left to right.
function heroArt(ctx, x, y, w, h, level, { reveal = 1, t = 0, paper = '#f4efe4' } = {}) {
  rr(ctx, x, y, w, h, 6); fill(ctx, paper);
  if (level <= 0) return;
  ctx.save(); ctx.beginPath(); ctx.rect(x, y, w * reveal, h); ctx.clip();
  const jit = Math.max(0, 4 - level) * 2.5;
  const J = (i) => (rand(i + level * 31) - 0.5) * jit * (w / 300);
  const k = w / 300, ink = '#2a2a2a', lw = (1.5 + level * 0.6) * k;
  if (level >= 4) { // coloured background, split warm vs cold
    ctx.fillStyle = 'rgba(255,170,80,.35)'; ctx.fillRect(x, y, w / 2, h);
    ctx.fillStyle = 'rgba(80,120,255,.3)'; ctx.fillRect(x + w / 2, y, w / 2, h);
  }
  // hero (left)
  const hx = x + w * 0.28, gy = y + h * 0.85;
  const hs = level <= 1 ? 0.7 : 1;
  ctx.beginPath(); ctx.roundRect(hx - 22 * k * hs + J(1), gy - 150 * k * hs + J(2), 44 * k * hs, 40 * k * hs, level >= 3 ? 14 * k : 2);
  if (level >= 4) fill(ctx, '#ece6dc'); stroke(ctx, ink, lw);
  line(ctx, [[hx + J(3), gy - 110 * k * hs], [hx + J(4), gy - 50 * k * hs]]); stroke(ctx, level >= 4 ? PAL.hoodie : ink, level >= 4 ? 18 * k : lw);
  line(ctx, [[hx - 18 * k + J(5), gy], [hx + J(6), gy - 50 * k * hs], [hx + 18 * k + J(7), gy]]); stroke(ctx, ink, lw);
  if (level >= 2) { // sword
    line(ctx, [[hx + 10 * k, gy - 90 * k], [hx + 80 * k + J(8), gy - 140 * k + J(9)]]);
    if (level >= 4) withGlow(ctx, PAL.amber, 14, () => stroke(ctx, '#ffcf7a', 6 * k), 1); else stroke(ctx, ink, lw);
  }
  if (level >= 3) { // the phone monster (right)
    const mx = x + w * 0.72;
    ctx.beginPath(); ctx.roundRect(mx - 30 * k + J(10), gy - 200 * k, 60 * k, 80 * k, 10 * k);
    if (level >= 4) { fill(ctx, '#5b4bd6'); } stroke(ctx, ink, lw);
    line(ctx, [[mx, gy - 120 * k], [mx + J(11), gy]]); stroke(ctx, level >= 4 ? '#111' : ink, level >= 4 ? 24 * k : lw);
    if (level >= 4) { ctx.beginPath(); ctx.arc(mx, gy - 165 * k, 14 * k, 0.3, Math.PI - 0.3); stroke(ctx, '#fff', 3 * k); }
  }
  if (level >= 5) { // clash star between them
    const cx = x + w * 0.5, cy = gy - 140 * k;
    ctx.beginPath();
    for (let i = 0; i <= 16; i++) { const a = i / 16 * Math.PI * 2, r = (i % 2 ? 8 : 26) * k; i ? ctx.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r) : ctx.moveTo(cx + r, cy); }
    withGlow(ctx, '#fff2c0', 16, () => fill(ctx, '#fff2c0'), 1);
  }
  ctx.restore();
}

// Close-up of the sketchbook on the desk, pencil drawing in.
function sketchbookCloseUp(ctx, level, reveal, t, { pencil = true } = {}) {
  ctx.fillStyle = '#1a1612'; ctx.fillRect(0, 0, W, H);                               // desk surface
  lightPool(ctx, W / 2, H / 2, 900, 'rgba(255,200,130,A)', 0.18);
  rr(ctx, W / 2 - 640, 120, 1280, 840, 14); fill(ctx, '#d9d2c4');                      // open book
  line(ctx, [[W / 2, 130], [W / 2, 950]]); stroke(ctx, '#b8ae9c', 4);
  heroArt(ctx, W / 2 - 610, 150, 580, 780, level >= 1 ? Math.max(1, level - 1) : 0, { paper: '#efe8da' });   // previous attempt (left page)
  heroArt(ctx, W / 2 + 30, 150, 580, 780, level, { reveal, t, paper: '#f6f1e6' });
  if (pencil && reveal < 1) {
    const px = W / 2 + 30 + 580 * reveal, py = 400 + Math.sin(t * 14) * 120;
    line(ctx, [[px, py], [px + 120, py - 260]]); stroke(ctx, PAL.amber, 22);
    line(ctx, [[px, py], [px + 16, py - 34]]); stroke(ctx, '#3a2a1a', 10);
    circle(ctx, px + 140, py - 300, 40); fill(ctx, PAL.skin);
  }
}

// Framed art on a wall. art: number (generic doodle), 'empty', or {level}
function wallFrame(ctx, x, y, w, h, art, { label = null, gold = false } = {}) {
  rr(ctx, x - 12, y - 12, w + 24, h + 24, 6); fill(ctx, gold ? '#c99a3a' : '#3a3026');
  if (gold) withGlow(ctx, PAL.amber, 40, () => { rr(ctx, x - 12, y - 12, w + 24, h + 24, 6); stroke(ctx, PAL.amber, 4); }, 1);
  if (art === 'empty') {
    rr(ctx, x, y, w, h, 2); fill(ctx, '#e9e4d8');
    text(ctx, '?', x + w / 2, y + h / 2, { size: h * 0.5, color: '#b9b2a2' });
  } else if (typeof art === 'object') heroArt(ctx, x, y, w, h, art.level);
  else {
    const hue = Math.floor(rand(art * 5) * 360);
    rr(ctx, x, y, w, h, 2); fill(ctx, `hsl(${hue},40%,85%)`);
    for (let i = 0; i < 5; i++) {
      circle(ctx, x + w * rand(art * 11 + i), y + h * rand(art * 13 + i), w * (0.06 + 0.12 * rand(art * 17 + i)));
      fill(ctx, `hsl(${(hue + i * 50) % 360},55%,${45 + 10 * (i % 3)}%)`);
    }
  }
  if (label) text(ctx, label, x + w / 2, y + h + 50, { size: 30, color: '#c9ced8' });
}

// Art-feed card: other people's amazing art, with a like counter.
function artCard(ctx, i, x, y, w, h, t) {
  const hue = Math.floor(rand(i * 2.3) * 360), k = i % 3;
  const g = ctx.createLinearGradient(x, y, x, y + h);
  g.addColorStop(0, `hsl(${hue},60%,45%)`); g.addColorStop(1, `hsl(${(hue + 60) % 360},65%,25%)`);
  ctx.fillStyle = g; ctx.fillRect(x, y, w, h);
  const cx = x + w / 2, cy = y + h * 0.42;
  if (k === 0) { // landscape
    circle(ctx, cx + 80, cy - 120, 60); fill(ctx, '#ffe6a0');
    ctx.beginPath(); ctx.moveTo(x, cy + 120); ctx.lineTo(cx - 120, cy - 40); ctx.lineTo(cx, cy + 60); ctx.lineTo(cx + 140, cy - 80); ctx.lineTo(x + w, cy + 100); ctx.lineTo(x + w, y + h); ctx.lineTo(x, y + h); ctx.closePath();
    fill(ctx, `hsl(${(hue + 180) % 360},35%,20%)`);
  } else if (k === 1) { // portrait
    ctx.beginPath(); ctx.ellipse(cx, cy, 110, 140, 0, 0, Math.PI * 2); fill(ctx, '#f2c9a0');
    ctx.beginPath(); ctx.ellipse(cx, cy - 90, 130, 80, 0, Math.PI, 0); fill(ctx, '#3a1f12');
    circle(ctx, cx - 40, cy, 10); fill(ctx, '#222'); circle(ctx, cx + 40, cy, 10); fill(ctx, '#222');
    ctx.beginPath(); ctx.arc(cx, cy + 50, 30, 0.2, Math.PI - 0.2); stroke(ctx, '#a04a3a', 6);
  } else { // abstract
    for (let j = 0; j < 7; j++) { circle(ctx, x + w * rand(i * 7 + j), y + h * 0.7 * rand(i * 9 + j), 40 + 80 * rand(i + j)); fill(ctx, `hsla(${(hue + j * 40) % 360},70%,60%,.75)`); }
  }
  text(ctx, `♥ ${(10 + rand(i) * 900).toFixed(1)}K`, x + w - 110, y + 110, { size: 34, color: '#ffffff' });
  rr(ctx, x + 30, y + h - 160, w * 0.5, 20, 10); fill(ctx, 'rgba(255,255,255,.85)');
}

// Big dead phone: black screen reflecting the hero, and (feed > 0) the Feed standing behind him.
function deadPhoneReflection(ctx, t, feed = 0) {
  const pw = 640, ph = 1180, px = W / 2 - pw / 2, py = 60;
  rr(ctx, px, py, pw, ph, 70); fill(ctx, '#050607'); stroke(ctx, '#7a8290', 4);
  ctx.save(); rr(ctx, px + 24, py + 24, pw - 48, ph - 48, 50); ctx.clip();
  ctx.fillStyle = '#0b0d10'; ctx.fillRect(px, py, pw, ph);
  if (feed > 0) withAlpha(ctx, feed * 0.8, () => { ctx.save(); ctx.translate(W / 2 + 150, py + 1250); ctx.scale(1.4, 1.4); feedVillain(ctx, 0, 0, t, { appear: 1, reach: 0 }); ctx.restore(); });
  withAlpha(ctx, 0.55, () => heroHead(ctx, W / 2 - 60, py + 640, { face: feed > 0.5 ? 'shock' : 'sad', s: 2.2, look: 0 }));
  // glass sheen
  const g = ctx.createLinearGradient(px, py, px + pw, py + ph);
  g.addColorStop(0, 'rgba(255,255,255,.06)'); g.addColorStop(0.5, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(255,255,255,.03)');
  ctx.fillStyle = g; ctx.fillRect(px, py, pw, ph);
  ctx.restore();
}

// Small low-battery icon (for the phone dying).
function lowBattery(ctx, x, y, pct, alpha = 1) {
  withAlpha(ctx, alpha, () => {
    rr(ctx, x - 50, y - 24, 100, 48, 10); stroke(ctx, PAL.danger, 5);
    rr(ctx, x + 52, y - 10, 10, 20, 3); fill(ctx, PAL.danger);
    rr(ctx, x - 42, y - 16, 84 * pct, 32, 6); fill(ctx, PAL.danger);
  });
}

// ================================================================= film 2 props (January)
const TOMO = { body: '#c3b1ee', bodyDark: '#8c78c8', seam: '#6d5aa8', cap: '#4e3f86', glow: '#b49cff' };

// Fireworks inside a rectangle (sky). Deterministic bursts every `period` s.
function fireworks(ctx, t, { x = 0, y = 0, w = W, h = H * 0.6, period = 0.9, seed = 1, scale = 1, intensity = 1 } = {}) {
  const cols = ['#ffb347', '#ff5a8a', '#38e1ff', '#b49cff', '#ffe36e', '#7dffb0'];
  const n0 = Math.floor(t / period) - 3;
  for (let k = n0; k <= Math.floor(t / period); k++) {
    if (k < -10) continue;
    const st = k * period + rand(k * 7.1 + seed) * period * 0.6;
    const age = t - st; if (age < 0 || age > 2.6) continue;
    const bx = x + w * (0.1 + 0.8 * rand(k * 3.3 + seed)), by = y + h * (0.15 + 0.5 * rand(k * 5.7 + seed));
    const col = cols[Math.floor(rand(k * 9.9 + seed) * cols.length)];
    const r = (90 + 90 * rand(k * 2.2 + seed)) * scale;
    if (age < 0.55) { // rocket trail
      const p = age / 0.55, ry = y + h + 40 - (y + h + 40 - by) * easeOut(p);
      withAlpha(ctx, intensity, () => { line(ctx, [[bx, ry], [bx, ry + 60 * scale]]); withGlow(ctx, col, 12, () => stroke(ctx, col, 3 * scale), 1); });
      continue;
    }
    const p = (age - 0.55) / 2.0, a = (1 - p) * intensity;
    if (p < 0.12) lightPool(ctx, bx, by, r * 3, 'rgba(255,220,160,A)', 0.25 * (1 - p / 0.12) * intensity);
    for (let i = 0; i < 28; i++) {
      const ang = i / 28 * Math.PI * 2 + rand(k + i) * 0.2;
      const d = r * easeOut(Math.min(1, p * 1.6));
      const px = bx + Math.cos(ang) * d, py = by + Math.sin(ang) * d + 60 * p * p * scale;
      withAlpha(ctx, a, () => { withGlow(ctx, col, 10, () => { circle(ctx, px, py, 4 * scale * (1 - p * 0.5)); fill(ctx, col); }, 1); });
    }
  }
}

// A resolution list on paper. items: strings; marks: per item 'tick' | 'cross' | null; reveal 0..1 (written so far)
function listPage(ctx, x, y, w, h, { year = '2027', items = [], marks = [], reveal = 1, bigX = 0, rot = 0, paper = '#f3eee2', ticksReveal = 1 } = {}) {
  ctx.save(); ctx.translate(x + w / 2, y + h / 2); ctx.rotate(rot); ctx.translate(-w / 2, -h / 2);
  ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.5)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 10; rr(ctx, 0, 0, w, h, 10); fill(ctx, paper); ctx.restore();
  for (let i = 1; i < 9; i++) { line(ctx, [[w * 0.08, h * (0.18 + i * 0.09)], [w * 0.92, h * (0.18 + i * 0.09)]]); stroke(ctx, 'rgba(110,140,200,.25)', 2); }
  line(ctx, [[w * 0.14, 0], [w * 0.14, h]]); stroke(ctx, 'rgba(220,90,90,.35)', 2);
  ctx.save(); ctx.fillStyle = '#26303f'; ctx.font = font(h * 0.11); ctx.textAlign = 'left'; ctx.textBaseline = 'middle';
  ctx.fillText(`${year}:`, w * 0.2, h * 0.14);
  const total = items.reduce((s, it) => s + it.length, 0); let budget = Math.floor(total * reveal);
  ctx.font = font(h * 0.075);
  items.forEach((it, i) => {
    const yy = h * (0.3 + i * 0.13), shown = it.slice(0, Math.max(0, budget)); budget -= it.length;
    ctx.fillStyle = '#26303f'; ctx.fillText(shown, w * 0.27, yy);
    rr(ctx, w * 0.18, yy - h * 0.03, h * 0.06, h * 0.06, 4); stroke(ctx, '#26303f', 2.5);
    const m = marks[i], mp = clamp(ticksReveal * marks.length - i);
    if (m === 'cross' && shown.length === it.length && mp > 0) {
      const tw = ctx.measureText(it).width;
      line(ctx, [[w * 0.25, yy], [w * 0.25 + (tw + w * 0.05) * mp, yy - 4]]); stroke(ctx, '#d23b3b', h * 0.012);
    }
    if (m === 'tick' && mp > 0) {
      const bx = w * 0.18, by = yy - h * 0.03, s = h * 0.06;
      line(ctx, [[bx + s * 0.1, by + s * 0.5], [bx + s * 0.4, by + s * 0.85], [bx + s * 0.4 + (s * 0.9) * mp, by - s * 0.2 * mp]]); stroke(ctx, '#2e9e55', h * 0.016);
    }
  });
  ctx.restore();
  if (bigX > 0) {
    const p1 = clamp(bigX * 2), p2 = clamp(bigX * 2 - 1);
    line(ctx, [[w * 0.1, h * 0.1], [w * 0.1 + w * 0.8 * p1, h * 0.1 + h * 0.8 * p1]]); stroke(ctx, 'rgba(210,40,40,.85)', w * 0.035);
    if (p2 > 0) { line(ctx, [[w * 0.9, h * 0.1], [w * 0.9 - w * 0.8 * p2, h * 0.1 + h * 0.8 * p2]]); stroke(ctx, 'rgba(210,40,40,.85)', w * 0.035); }
  }
  ctx.restore();
}

// Tear-off wall calendar. mark: 'tick' | 'cross' | null (0..1 via markP). tear 0..1 = top page flying off.
function wallCalendar(ctx, x, y, w, h, { month = 'JAN', day = '1', mark = null, markP = 1, tear = 0, under = null } = {}) {
  const page = (mo, dy, mk, mkp) => {
    rr(ctx, 0, 0, w, h, 12); fill(ctx, '#f4f0e6'); stroke(ctx, '#b9b2a2', 3);
    ctx.save(); rr(ctx, 0, 0, w, h, 12); ctx.clip(); ctx.fillStyle = '#d64545'; ctx.fillRect(0, 0, w, h * 0.24); ctx.restore();
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.font = font(h * 0.13, 'Heavy'); ctx.fillStyle = '#fff6ee'; ctx.fillText(mo, w / 2, h * 0.125);
    ctx.font = font(h * 0.42, 'Heavy'); ctx.fillStyle = '#2a2f3a';
    const dw = ctx.measureText(dy).width; ctx.save(); ctx.translate(w / 2, h * 0.61); if (dw > w * 0.8) ctx.scale(w * 0.8 / dw, w * 0.8 / dw); ctx.fillText(dy, 0, 0); ctx.restore();
    if (mk === 'tick' && mkp > 0) { line(ctx, [[w * 0.2, h * 0.6], [w * 0.42, h * 0.82], [w * 0.42 + w * 0.45 * mkp, h * 0.82 - h * 0.55 * mkp]]); withGlow(ctx, 'rgba(40,180,90,.6)', 10, () => stroke(ctx, '#2eb35f', w * 0.07), 1); }
    if (mk === 'cross' && mkp > 0) {
      const p1 = clamp(mkp * 2), p2 = clamp(mkp * 2 - 1);
      line(ctx, [[w * 0.15, h * 0.32], [w * 0.15 + w * 0.7 * p1, h * 0.32 + h * 0.6 * p1]]); stroke(ctx, '#e03b3b', w * 0.06);
      if (p2 > 0) { line(ctx, [[w * 0.85, h * 0.32], [w * 0.85 - w * 0.7 * p2, h * 0.32 + h * 0.6 * p2]]); stroke(ctx, '#e03b3b', w * 0.06); }
    }
  };
  ctx.save(); ctx.translate(x, y);
  if (under) page(under.month, under.day, under.mark || null, under.markP === undefined ? 1 : under.markP);
  if (tear < 1) {
    ctx.save();
    if (tear > 0) { const e = easeInOut(tear); ctx.translate(w * 0.5 + e * w * 0.9, e * h * 0.9); ctx.rotate(e * 0.9); ctx.translate(-w * 0.5, 0); ctx.globalAlpha *= 1 - tear * 0.6; }
    page(month, day, mark, markP);
    ctx.restore();
  }
  for (const rx of [0.25, 0.75]) { rr(ctx, w * rx - 8, -18, 16, 36, 8); fill(ctx, '#7a8290'); }
  ctx.restore();
}

function dumbbell(ctx, x, y, s = 1, dust = 0) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  line(ctx, [[-50, 0], [50, 0]]); stroke(ctx, '#9aa1ad', 12);
  for (const sd of [-1, 1]) { rr(ctx, sd * 50 - 16, -30, 32, 60, 8); fill(ctx, '#3b414d'); }
  if (dust > 0) { ctx.globalAlpha *= dust; rr(ctx, -66, -32, 132, 14, 6); fill(ctx, 'rgba(190,180,160,.6)'); }
  ctx.restore();
}
function book(ctx, x, y, s = 1, color = '#3d6bd6', open = false) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  if (open) {
    ctx.beginPath(); ctx.moveTo(-80, 0); ctx.quadraticCurveTo(-40, -16, 0, -6); ctx.quadraticCurveTo(40, -16, 80, 0); ctx.lineTo(80, 10); ctx.lineTo(-80, 10); ctx.closePath(); fill(ctx, '#f3eee2'); stroke(ctx, '#b9b2a2', 2);
  } else { rr(ctx, -60, -18, 120, 22, 4); fill(ctx, color); rr(ctx, -56, -6, 112, 8, 2); fill(ctx, '#efe8da'); }
  ctx.restore();
}
