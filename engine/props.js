// Reusable props: room furniture, clock, phone, hourglass meter, feed cards.

function floor(ctx, y) { line(ctx, [[-50, y], [W + 50, y]]); stroke(ctx, PAL.lineSoft, 3); }

function windowFrame(ctx, x, y, w, h, { moon = true } = {}) {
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
function phoneCloseUp(ctx, t, swipeTimes, clockStr = '3:31') {
  const pw = 520, ph = 1040, px = W / 2 - pw / 2, py = 150;
  lightPool(ctx, W / 2, py + 300, 900, 'rgba(56,225,255,A)', 0.12);
  // which card + scroll offset
  let pos = 0;
  for (const s of swipeTimes) pos += easeInOut(prog(t, s, s + 0.45));
  const sx = px + 22, sy = py + 22, sw = pw - 44, sh = ph - 44;
  rr(ctx, px, py, pw, ph, 64); fill(ctx, '#08090c'); stroke(ctx, '#7a8290', 4);
  ctx.save(); rr(ctx, sx, sy, sw, sh, 46); ctx.clip();
  const base = Math.floor(pos), frac = pos - base;
  for (let j = 0; j < 2; j++) feedCard(ctx, base + j + 3, sx, sy + (j - frac) * sh, sw, sh, t);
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
