// Characters.
//   Hero  - square-ish head, hair tuft, orange hoodie. Expressions: tired | neutral | shock | determined | smile
//   Feed  - the villain: a tall shadow whose head is a glowing phone screen (cyan/violet).

// Any doodle head (hero by default). face: neutral | tired | shock | determined | smile | sad | sleep
// hair: tuft | none | bun | cap | long | spiky
function heroHead(ctx, x, y, { face = 'neutral', look = 0, lookY = 0, blink = false, lit = 0, rot = 0, s = 1,
  skin = PAL.skin, edge = PAL.skinEdge, hair = 'tuft', hairColor = PAL.hair } = {}) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  // hair behind the head
  if (hair === 'tuft') for (const [a, b, c, d] of [[-18, -50, -30, -78], [0, -54, 4, -84], [16, -50, 30, -74]]) {
    line(ctx, [[a, b], [c, d]]); stroke(ctx, hairColor, 8);
  }
  if (hair === 'spiky') for (let i = -2; i <= 2; i++) { line(ctx, [[i * 20, -50], [i * 26, -80 - (i % 2 ? 0 : 8)]]); stroke(ctx, hairColor, 9); }
  if (hair === 'bun') { circle(ctx, 0, -66, 24); fill(ctx, hairColor); }
  if (hair === 'long') { rr(ctx, -74, -50, 148, 130, 40); fill(ctx, hairColor); }
  rr(ctx, -64, -56, 128, 112, 42); fill(ctx, skin); stroke(ctx, edge, 3);
  if (hair === 'cap') {
    ctx.save(); rr(ctx, -64, -56, 128, 112, 42); ctx.clip(); ctx.fillStyle = hairColor; ctx.fillRect(-70, -60, 140, 34); ctx.restore();
    rr(ctx, -10, -34, 88, 12, 6); fill(ctx, hairColor);
  }
  if (hair === 'long' || hair === 'bun') { ctx.save(); rr(ctx, -64, -56, 128, 112, 42); ctx.clip(); ctx.fillStyle = hairColor; ctx.fillRect(-70, -60, 140, 20); ctx.restore(); }
  if (lit > 0) { rr(ctx, -64, -56, 128, 112, 42); fill(ctx, `rgba(56,225,255,${0.12 * lit})`); }
  const ex = look * 8, ey = lookY * 8, ink = '#1d1d1f';
  for (const side of [-1, 1]) {
    const px = side * 24 + ex, py = -4 + ey;
    if (blink || face === 'sleep') {
      if (face === 'sleep') { ctx.beginPath(); ctx.arc(px, py - 2, 9, 0.15, Math.PI - 0.15); stroke(ctx, ink, 4); }
      else { line(ctx, [[px - 10, py], [px + 10, py]]); stroke(ctx, ink, 4); }
      continue;
    }
    if (face === 'shock') { circle(ctx, px, py, 10); fill(ctx, ink); }
    else { circle(ctx, px, py + (face === 'tired' ? 3 : 0), 6.5); fill(ctx, ink); }
    if (face === 'tired') { line(ctx, [[px - 13, py - 4], [px + 13, py - 4]]); stroke(ctx, ink, 4); }
    if (face === 'determined') { line(ctx, [[px - 12 * side, py - 15], [px + 14 * side, py - 25]]); stroke(ctx, ink, 4.5); }
    if (face === 'sad') { line(ctx, [[px - 12 * side, py - 24], [px + 12 * side, py - 15]]); stroke(ctx, ink, 4); }
    if (face === 'shock') { line(ctx, [[px - 10, py - 26], [px + 10, py - 28]]); stroke(ctx, ink, 4); }
  }
  // mouth
  const my = ey;
  if (face === 'shock') { ctx.beginPath(); ctx.ellipse(ex, 30 + my, 8, 11, 0, 0, Math.PI * 2); fill(ctx, ink); }
  else if (face === 'smile') { ctx.beginPath(); ctx.arc(ex, 18 + my, 16, 0.2, Math.PI - 0.2); stroke(ctx, ink, 4); }
  else if (face === 'sad') { ctx.beginPath(); ctx.arc(ex, 40 + my, 13, Math.PI + 0.4, -0.4); stroke(ctx, ink, 4); }
  else if (face === 'sleep') { circle(ctx, ex + 4, 28 + my, 5); stroke(ctx, ink, 3); }
  else if (face === 'tired') { line(ctx, [[ex - 10, 30 + my], [ex + 10, 28 + my]]); stroke(ctx, ink, 4); }
  else { line(ctx, [[ex - 12, 28 + my], [ex + 12, 28 + my]]); stroke(ctx, ink, 4); }
  ctx.restore();
}

// Hero lying in bed, scrolling. (x, floorY, w) must match the bed.
// Returns the phone screen position.
function heroInBed(ctx, bx, floorY, bw, { face = 'tired', blink = false, lit = 1, t = 0 } = {}) {
  bedBack(ctx, bx, floorY, bw);
  const hx = bx + 140, hy = floorY - 175;
  heroHead(ctx, hx, hy, { face, blink, lit, rot: -0.12, look: 0.6 });
  blanket(ctx, bx, floorY, bw);
  // arm out of the blanket holding the phone
  const ph = [hx + 175, hy - 10 + Math.sin(t * 1.3) * 3];
  line(ctx, [[bx + 330, floorY - 140], [ph[0] + 8, ph[1] + 30]]); stroke(ctx, PAL.hoodie, 30);
  circle(ctx, ph[0] + 6, ph[1] + 26, 17); fill(ctx, PAL.skin);
  handPhone(ctx, ph[0], ph[1], -0.5, lit, t);
  lightPool(ctx, ph[0] - 40, ph[1], 260, 'rgba(56,225,255,A)', 0.16 * lit);
  // little notification bubbles rising from the phone
  for (let i = 0; i < 4; i++) {
    const u = (t * 0.45 + i / 4) % 1;
    const bxp = ph[0] + 110 + Math.sin((u + i) * 6) * 18, byp = ph[1] - 30 - u * 170;
    withAlpha(ctx, Math.sin(u * Math.PI) * lit, () => {
      const c = ['#ff5a8a', '#38e1ff', '#ffb347', '#9b7bff'][i];
      withGlow(ctx, c, 10, () => { circle(ctx, bxp, byp, 11); fill(ctx, c); }, 1);
    });
  }
  return { phone: ph, head: [hx, hy] };
}

// The Feed. x = centre, floorY = feet. appear 0..1 (fades in out of the dark).
function feedVillain(ctx, x, floorY, t, { appear = 1, grin = 1, reach = 1, cracked = 0 } = {}) {
  if (appear <= 0) return null;
  const hgt = 600, headW = 170, headH = 230;
  const top = floorY - hgt;
  const hand = [x + 90 + 70 * reach, floorY - 280 - 40 * reach];
  withAlpha(ctx, appear, () => {
    // aura
    lightPool(ctx, x, floorY - hgt * 0.55, 420, 'rgba(123,92,255,A)', 0.18 * appear);
    const body = () => {
      ctx.beginPath();
      ctx.moveTo(x - 60, floorY); ctx.lineTo(x - 50, floorY - 230);
      ctx.quadraticCurveTo(x - 85, top + headH + 40, x - 40, top + headH - 10);
      ctx.lineTo(x + 40, top + headH - 10);
      ctx.quadraticCurveTo(x + 85, top + headH + 40, x + 50, floorY - 230);
      ctx.lineTo(x + 60, floorY); ctx.lineTo(x + 18, floorY); ctx.lineTo(x, floorY - 200); ctx.lineTo(x - 18, floorY); ctx.closePath();
      fill(ctx, '#040508');
    };
    withGlow(ctx, PAL.feed, 40, body, 2); body();
    // reaching arm
    line(ctx, [[x + 40, top + headH + 60], [x + 110, floorY - 330], hand]);
    withGlow(ctx, PAL.feed, 30, () => stroke(ctx, '#040508', 26), 1); stroke(ctx, '#040508', 26);
    line(ctx, [[x - 40, top + headH + 60], [x - 75, floorY - 250]]);
    withGlow(ctx, PAL.feed, 30, () => stroke(ctx, '#040508', 26), 1); stroke(ctx, '#040508', 26);
    // phone-screen head
    const hx = x - headW / 2, hy = top + Math.sin(t * 1.6) * 6;
    withGlow(ctx, PAL.feed, 50, () => { rr(ctx, hx, hy, headW, headH, 34); fill(ctx, '#05060a'); }, 2);
    ctx.save(); rr(ctx, hx + 12, hy + 12, headW - 24, headH - 24, 24); ctx.clip();
    const g = ctx.createLinearGradient(hx, hy, hx, hy + headH);
    g.addColorStop(0, PAL.feedDeep); g.addColorStop(1, '#0c6f86');
    ctx.fillStyle = g; ctx.fillRect(hx, hy, headW, headH);
    for (let i = 0; i < 8; i++) { // endless scroll lines
      const yy = hy + ((i * 40 - t * 90) % (headH + 40) + headH + 40) % (headH + 40) - 20;
      ctx.fillStyle = 'rgba(255,255,255,.08)'; ctx.fillRect(hx, yy, headW, 14);
    }
    // eyes + grin
    const ey = hy + headH * 0.42;
    for (const side of [-1, 1]) {
      ctx.save(); ctx.translate(x + side * 36, ey); ctx.rotate(side * 0.25);
      rr(ctx, -22, -7, 44, 14, 7); fill(ctx, '#ffffff'); ctx.restore();
    }
    ctx.beginPath(); ctx.arc(x, hy + headH * 0.55, 44 * grin, 0.25, Math.PI - 0.25);
    withGlow(ctx, '#fff', 12, () => stroke(ctx, '#ffffff', 6), 1);
    if (cracked > 0) { // jagged cracks spreading from a hit point
      const cx = hx + headW * 0.3, cy = hy + headH * 0.25;
      for (let k = 0; k < 7; k++) {
        let px = cx, py = cy; const ang = k * 0.9 + 0.3;
        ctx.beginPath(); ctx.moveTo(px, py);
        for (let j = 0; j < 5; j++) {
          const a = ang + (rand(k * 13 + j) - 0.5) * 0.9, len = 30 * cracked;
          px += Math.cos(a) * len; py += Math.sin(a) * len; ctx.lineTo(px, py);
        }
        withGlow(ctx, '#fff', 8, () => stroke(ctx, 'rgba(255,255,255,.85)', 2.5), 1);
      }
    }
    ctx.restore();
  });
  return { hand, head: [x, top] };
}

// Any standing / walking doodle person. Hero colours by default.
//   phone: true -> holding a phone at the chest, head down, face lit cyan
function person(ctx, x, floorY, { face = 'neutral', s = 1, look = 0, lookY = 0, walk = null, blink = false, phone = false, t = 0,
  skin = PAL.skin, edge = PAL.skinEdge, shirt = PAL.hoodie, shirtDark = PAL.hoodieDark, pants = '#2b2f3a',
  hair = 'tuft', hairColor = PAL.hair, armOut = 0 } = {}) {
  ctx.save(); ctx.translate(x, floorY); ctx.scale(s, s);
  const sw = walk === null ? 0 : Math.sin(walk * Math.PI * 2) * 22;
  const bob = walk === null ? 0 : Math.abs(Math.sin(walk * Math.PI * 2)) * 5;
  ctx.translate(0, -bob);
  line(ctx, [[-22, -100], [-22 + sw, 0]]); stroke(ctx, pants, 26);
  line(ctx, [[22, -100], [22 - sw, 0]]); stroke(ctx, pants, 26);
  rr(ctx, -58, -260, 116, 175, 46); fill(ctx, shirt);
  line(ctx, [[-20, -235], [-14, -200]]); stroke(ctx, shirtDark, 4);
  line(ctx, [[20, -235], [14, -200]]); stroke(ctx, shirtDark, 4);
  rr(ctx, -34, -160, 68, 34, 12); stroke(ctx, shirtDark, 4);
  if (phone) {
    line(ctx, [[-50, -230], [-40, -160], [-12, -190]]); stroke(ctx, shirt, 30);
    line(ctx, [[50, -230], [40, -160], [12, -190]]); stroke(ctx, shirt, 30);
    ctx.save(); ctx.translate(0, -205); rr(ctx, -20, -26, 40, 52, 8); fill(ctx, '#0a0b0e');
    withGlow(ctx, PAL.feed, 24, () => { rr(ctx, -16, -22, 32, 44, 5); fill(ctx, 'rgba(140,235,255,.9)'); }, 1); ctx.restore();
    circle(ctx, -14, -188, 14); fill(ctx, skin); circle(ctx, 14, -188, 14); fill(ctx, skin);
    lightPool(ctx, 0, -260, 120, 'rgba(56,225,255,A)', 0.25);
  } else {
    const ao = armOut * 60;
    line(ctx, [[-50, -230], [-66 - sw * 0.5 - ao, -120 - ao * 0.6]]); stroke(ctx, shirt, 30);
    line(ctx, [[50, -230], [66 + sw * 0.5 + ao, -120 - ao * 0.6]]); stroke(ctx, shirt, 30);
    circle(ctx, -66 - sw * 0.5 - ao, -112 - ao * 0.6, 15); fill(ctx, skin);
    circle(ctx, 66 + sw * 0.5 + ao, -112 - ao * 0.6, 15); fill(ctx, skin);
  }
  ctx.restore();
  heroHead(ctx, x, floorY - (310 + bob) * s + (phone ? 8 * s : 0), { face, look, lookY: phone ? 1 : lookY, blink, s, skin, edge, hair, hairColor, lit: phone ? 1 : 0 });
}

// Hero standing (or walking with `walk` phase). x = centre, floorY = feet.
function heroStanding(ctx, x, floorY, opts = {}) { person(ctx, x, floorY, opts); }

// Seated behind a desk, seen from the front. deskTopY = top of the desk.
//   pose: 'draw' (pencil moving) | 'idle' | 'sleep' (head on the desk) | 'phone'
function personAtDesk(ctx, x, deskTopY, { pose = 'idle', face = 'neutral', look = 0, lookY = 0, t = 0, s = 1,
  skin = PAL.skin, edge = PAL.skinEdge, shirt = PAL.hoodie, hair = 'tuft', hairColor = PAL.hair, blink = false } = {}) {
  ctx.save(); ctx.translate(x, deskTopY); ctx.scale(s, s);
  if (pose === 'sleep') {
    rr(ctx, -70, -120, 140, 130, 50); fill(ctx, shirt);
    line(ctx, [[-90, -10], [90, -10]]); stroke(ctx, shirt, 40);
    ctx.restore();
    heroHead(ctx, x + 10 * s, deskTopY - 60 * s, { face: 'sleep', rot: 1.35, s, skin, edge, hair, hairColor });
    const zt = (t * 0.6) % 1;
    text(ctx, 'z', x + 80 * s + zt * 30, deskTopY - 120 * s - zt * 60, { size: 40 * s, alpha: Math.sin(zt * Math.PI), color: '#cfd5df' });
    return;
  }
  rr(ctx, -70, -170, 140, 180, 50); fill(ctx, shirt);
  if (pose === 'draw') {
    const hx = 40 + Math.sin(t * 9) * 14, hy = -14 + Math.cos(t * 13) * 5;
    line(ctx, [[-50, -140], [-60, -10]]); stroke(ctx, shirt, 30);
    line(ctx, [[50, -140], [hx, hy]]); stroke(ctx, shirt, 30);
    circle(ctx, -60, -6, 15); fill(ctx, skin); circle(ctx, hx, hy, 15); fill(ctx, skin);
    line(ctx, [[hx, hy], [hx - 10, hy + 26]]); stroke(ctx, PAL.amber, 6);
  } else if (pose === 'phone') {
    line(ctx, [[-50, -140], [-24, -60]]); stroke(ctx, shirt, 30);
    line(ctx, [[50, -140], [24, -60]]); stroke(ctx, shirt, 30);
    rr(ctx, -20, -100, 40, 52, 8); fill(ctx, '#0a0b0e');
    withGlow(ctx, PAL.feed, 24, () => { rr(ctx, -16, -96, 32, 44, 5); fill(ctx, 'rgba(140,235,255,.9)'); }, 1);
    circle(ctx, -18, -56, 14); fill(ctx, skin); circle(ctx, 18, -56, 14); fill(ctx, skin);
  } else {
    line(ctx, [[-50, -140], [-60, -10]]); stroke(ctx, shirt, 30);
    line(ctx, [[50, -140], [60, -10]]); stroke(ctx, shirt, 30);
    circle(ctx, -60, -6, 15); fill(ctx, skin); circle(ctx, 60, -6, 15); fill(ctx, skin);
  }
  ctx.restore();
  heroHead(ctx, x, deskTopY - 215 * s, { face, look, lookY: pose === 'draw' || pose === 'phone' ? 1 : lookY, s, skin, edge, hair, hairColor, blink, lit: pose === 'phone' ? 1 : 0 });
}

// The Feed bursting into cyan pixels. p = 0..1 progress of the explosion.
function feedShatter(ctx, x, floorY, p, t, scale = 1) {
  if (p < 0.15) { ctx.save(); ctx.translate(x, floorY); ctx.scale(scale, scale); feedVillain(ctx, 0, 0, t, { appear: 1 - p * 4, cracked: 2, reach: 0 }); ctx.restore(); }
  const cy = floorY - 400 * scale;
  for (let i = 0; i < 160; i++) {
    const a = rand(i) * Math.PI * 2, sp = (200 + 700 * rand(i * 3)) * scale;
    const px = x + Math.cos(a) * sp * p + (rand(i * 5) - 0.5) * 140 * scale, py = cy + Math.sin(a) * sp * p + 500 * p * p * scale + (rand(i * 7) - 0.5) * 400 * scale;
    const sz = (6 + 14 * rand(i * 9)) * scale * (1 - p * 0.6);
    withAlpha(ctx, 1 - p, () => withGlow(ctx, PAL.feed, 14, () => { ctx.beginPath(); ctx.rect(px, py, sz, sz); fill(ctx, i % 3 ? PAL.feed : PAL.feedDeep); }, 1));
  }
  if (p < 0.3) lightPool(ctx, x, cy, 600 * scale, 'rgba(56,225,255,A)', 0.5 * (1 - p / 0.3));
}
