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

// ================================================================= film 2: "Tomorrow"
// A soft lavender pillow-monster in a nightcap. Not scary — comfortable. That's the trap.
//   mood: 'smug' | 'sleepy' | 'shock' | 'sad'; reach 0..1 (left arm toward -x); cracked 0..1 (seams split, feathers)
function tomorrowMonster(ctx, x, floorY, t, { appear = 1, s = 1, mood = 'smug', reach = 0, cracked = 0, flip = false } = {}) {
  if (appear <= 0) return null;
  const bw = 300, bh = 360, breathe = 1 + 0.025 * Math.sin(t * 1.6);
  const rise = (1 - easeOut(appear)) * 60;
  let hand = null;
  withAlpha(ctx, Math.min(1, appear * 1.3), () => {
    ctx.save(); ctx.translate(x, floorY + rise * s); ctx.scale(s * (flip ? -1 : 1), s);
    lightPool(ctx, 0, -bh * 0.5, 360, 'rgba(180,156,255,A)', 0.16);
    ctx.save(); ctx.scale(1 / breathe * 1.0 + 0.02, breathe);
    // puffy pillow body
    const body = () => {
      ctx.beginPath();
      ctx.moveTo(-bw / 2 + 20, -bh); ctx.quadraticCurveTo(0, -bh - 26, bw / 2 - 20, -bh);
      ctx.quadraticCurveTo(bw / 2 + 26, -bh / 2, bw / 2 - 10, -6);
      ctx.quadraticCurveTo(0, 14, -bw / 2 + 10, -6);
      ctx.quadraticCurveTo(-bw / 2 - 26, -bh / 2, -bw / 2 + 20, -bh); ctx.closePath();
    };
    const g = ctx.createLinearGradient(0, -bh, 0, 0); g.addColorStop(0, TOMO.body); g.addColorStop(1, TOMO.bodyDark);
    withGlow(ctx, TOMO.glow, 30, () => { body(); fill(ctx, g); }, 1);
    body(); stroke(ctx, TOMO.seam, 4);
    // stitched seam
    ctx.save(); ctx.setLineDash([10, 9]);
    ctx.beginPath(); ctx.moveTo(-bw / 2 + 34, -bh + 18); ctx.quadraticCurveTo(0, -bh - 6, bw / 2 - 34, -bh + 18);
    ctx.quadraticCurveTo(bw / 2 + 4, -bh / 2, bw / 2 - 26, -22); ctx.quadraticCurveTo(0, -6, -bw / 2 + 26, -22);
    ctx.quadraticCurveTo(-bw / 2 - 4, -bh / 2, -bw / 2 + 34, -bh + 18);
    stroke(ctx, 'rgba(90,70,150,.55)', 3); ctx.restore();
    // corner tassels
    for (const [cx, cy] of [[-bw / 2 + 16, -bh + 2], [bw / 2 - 16, -bh + 2], [-bw / 2 + 12, -8], [bw / 2 - 12, -8]]) { circle(ctx, cx, cy, 10); fill(ctx, TOMO.seam); }
    // face
    const fy = -bh * 0.62;
    circle(ctx, -78, fy + 34, 20); fill(ctx, 'rgba(255,140,170,.35)'); circle(ctx, 78, fy + 34, 20); fill(ctx, 'rgba(255,140,170,.35)');
    for (const sd of [-1, 1]) {
      const ex = sd * 52;
      if (mood === 'shock') { circle(ctx, ex, fy, 20); fill(ctx, '#fff'); stroke(ctx, '#3b2f5c', 4); circle(ctx, ex, fy, 8); fill(ctx, '#2a2140'); }
      else if (mood === 'sad') { ctx.beginPath(); ctx.arc(ex, fy + 4, 18, Math.PI * 1.1, Math.PI * 1.9); stroke(ctx, '#3b2f5c', 6); }
      else { // smug / sleepy: half-closed lids
        ctx.beginPath(); ctx.arc(ex, fy, 20, 0, Math.PI); fill(ctx, '#fff'); stroke(ctx, '#3b2f5c', 4);
        circle(ctx, ex + 4, fy + 9, 7); fill(ctx, '#2a2140');
        line(ctx, [[ex - 24, fy], [ex + 24, fy]]); stroke(ctx, '#3b2f5c', 6);
        if (mood === 'smug') { line(ctx, [[ex - 22 * sd, fy - 26], [ex + 18 * sd, fy - 34]]); stroke(ctx, '#3b2f5c', 5); }
      }
    }
    if (mood === 'shock') { ctx.beginPath(); ctx.ellipse(0, fy + 58, 18, 24, 0, 0, Math.PI * 2); fill(ctx, '#3b2f5c'); }
    else if (mood === 'sad') { ctx.beginPath(); ctx.arc(0, fy + 70, 26, Math.PI * 1.15, Math.PI * 1.85); stroke(ctx, '#3b2f5c', 6); }
    else { ctx.beginPath(); ctx.arc(6, fy + 38, 30, 0.15 * Math.PI, 0.8 * Math.PI); stroke(ctx, '#3b2f5c', 6); }
    if (mood === 'sleepy') text(ctx, 'z', 120, -bh - 20 - (t * 20) % 40, { size: 40, color: '#d9ccff', alpha: 0.8 });
    // cracks + feathers poking out
    if (cracked > 0) {
      for (const [ax, ay, bx2, by2] of [[-90, -300, -40, -230], [60, -120, 110, -60], [-20, -90, 30, -40]].slice(0, Math.ceil(cracked * 3))) {
        line(ctx, [[ax, ay], [(ax + bx2) / 2 + 10, (ay + by2) / 2 - 8], [bx2, by2]]); stroke(ctx, '#3b2f5c', 5);
        ctx.save(); ctx.translate((ax + bx2) / 2, (ay + by2) / 2); ctx.rotate(-0.6); ctx.beginPath(); ctx.ellipse(0, -14, 6, 16, 0, 0, Math.PI * 2); fill(ctx, '#fbf8ff'); ctx.restore();
      }
    }
    ctx.restore();
    // nightcap
    ctx.save(); ctx.translate(40, -bh - 4); ctx.rotate(0.35);
    ctx.beginPath(); ctx.moveTo(-90, 0); ctx.quadraticCurveTo(-10, -150, 120, -110); ctx.quadraticCurveTo(40, -60, 70, 0); ctx.closePath(); fill(ctx, TOMO.cap);
    rr(ctx, -100, -14, 180, 30, 15); fill(ctx, '#efe8ff'); circle(ctx, 124, -112, 20); fill(ctx, '#efe8ff');
    ctx.restore();
    // stubby arms
    const ry = -bh * 0.38;
    const lh = [-bw / 2 - 40 - 140 * reach, ry + 40 - 50 * reach];
    line(ctx, [[-bw / 2 + 10, ry], [lh[0], lh[1]]]); stroke(ctx, TOMO.bodyDark, 44); line(ctx, [[-bw / 2 + 10, ry], [lh[0], lh[1]]]); stroke(ctx, TOMO.body, 34);
    line(ctx, [[bw / 2 - 10, ry], [bw / 2 + 44, ry + 70]]); stroke(ctx, TOMO.bodyDark, 44); line(ctx, [[bw / 2 - 10, ry], [bw / 2 + 44, ry + 70]]); stroke(ctx, TOMO.body, 34);
    ctx.restore();
    hand = [x + lh[0] * s * (flip ? -1 : 1), floorY + rise * s + lh[1] * s];
  });
  return { hand, head: [x, floorY - bh * 0.62 * s] };
}

// Pillow bursting into feathers (p 0..1).
function featherBurst(ctx, x, cy, p, scale = 1) {
  if (p < 0.12) lightPool(ctx, x, cy, 520 * scale, 'rgba(200,180,255,A)', 0.5 * (1 - p / 0.12));
  for (let i = 0; i < 90; i++) {
    const a = rand(i * 1.7) * Math.PI * 2, sp = (180 + 520 * rand(i * 3.1)) * scale;
    const px = x + Math.cos(a) * sp * easeOut(Math.min(1, p * 1.5)) + Math.sin(p * 6 + i) * 30 * p * scale;
    const py = cy + Math.sin(a) * sp * easeOut(Math.min(1, p * 1.5)) + 380 * p * p * scale;
    withAlpha(ctx, 1 - p * 0.85, () => {
      ctx.save(); ctx.translate(px, py); ctx.rotate(a + p * 4 * (i % 2 ? 1 : -1)); ctx.scale(scale, scale);
      ctx.beginPath(); ctx.ellipse(0, 0, 7, 20, 0, 0, Math.PI * 2); fill(ctx, i % 4 ? '#fbf8ff' : TOMO.body);
      line(ctx, [[0, -20], [0, 22]]); stroke(ctx, 'rgba(140,120,200,.6)', 1.5);
      ctx.restore();
    });
  }
}

// Push-up, side view. phase 0 = down, 1 = up. Facing left.
function pushupHero(ctx, x, floorY, phase, { face = 'determined', s = 1 } = {}) {
  ctx.save(); ctx.translate(x, floorY); ctx.scale(s, s);
  const up = easeInOut(phase), sh = [0, -70 - 90 * up], hip = [190, -50 - 55 * up], ft = [380, -14];
  line(ctx, [hip, ft]); stroke(ctx, '#2b2f3a', 30);
  line(ctx, [sh, hip]); stroke(ctx, PAL.hoodieDark, 64); line(ctx, [sh, hip]); stroke(ctx, PAL.hoodie, 56);
  line(ctx, [[sh[0] + 6, sh[1]], [-4, -12]]); stroke(ctx, PAL.hoodie, 28);
  circle(ctx, -6, -10, 14); fill(ctx, PAL.skin);
  rr(ctx, ft[0] - 8, -22, 34, 22, 8); fill(ctx, '#1d2028');
  ctx.restore();
  heroHead(ctx, x + (sh[0] - 70) * s, floorY + (sh[1] - 30) * s, { face, s: 0.85 * s, rot: -0.25, look: -1 });
}

// ================================================================= Short #3 villain
// THE NOISE (overthinking): scribble storm-cloud full of eyes.
// r = size, mood: 'grin' | 'sad', eyes = number of extra eyes, look = [x, y] it stares at
function noiseCloud(ctx, cx, cy, r, t, { mood = 'grin', eyes = 8, look = null, appear = 1, bigEye = 1.6 } = {}) {
  if (appear <= 0 || r <= 2) return;
  look = look || [cx - r * 0.95, cy + r * 1.1];
  const k = r / 300, step = Math.floor(t * 12);   // scribbles "boil" at 12 fps, hand-drawn feel
  withAlpha(ctx, appear, () => {
    lightPool(ctx, cx, cy, r * 1.9, 'rgba(255,50,100,A)', 0.16);
    const puffs = [[0, 0, 0.72]];
    for (let i = 0; i < 9; i++) {
      const a = i / 9 * Math.PI * 2 + 0.3, d = r * (0.55 + 0.08 * Math.sin(t * 1.7 + i));
      puffs.push([Math.cos(a) * d, Math.sin(a) * d * 0.82, 0.42 + 0.12 * rand(i * 4.1)]);
    }
    const blob = (pad) => { ctx.beginPath(); for (const [x, y, s] of puffs) { ctx.moveTo(cx + x + r * s + pad, cy + y); ctx.arc(cx + x, cy + y, r * s + pad, 0, Math.PI * 2); } };
    withGlow(ctx, 'rgba(255,60,110,.55)', 40 * k + 10, () => { blob(5 * k + 3); fill(ctx, '#6a4b86'); }, 1);
    blob(0); fill(ctx, '#1a1322');
    // boiling scribbles inside
    ctx.save(); ctx.beginPath(); for (const [x, y, s] of puffs) { ctx.moveTo(cx + x + r * s, cy + y); ctx.arc(cx + x, cy + y, r * s, 0, Math.PI * 2); } ctx.clip();
    for (let j = 0; j < 7; j++) {
      const sx = cx + (rand(step * 3.1 + j) - 0.5) * r * 1.4, sy = cy + (rand(step * 7.7 + j) - 0.5) * r * 1.1;
      ctx.beginPath(); ctx.moveTo(sx, sy);
      for (let q = 1; q < 10; q++) ctx.lineTo(sx + Math.cos(q * 2.2 + j) * 40 * k * q * 0.4, sy + Math.sin(q * 2.9 + j * 2) * 30 * k * q * 0.35);
      stroke(ctx, 'rgba(150,100,190,.45)', 3 * k + 1);
    }
    ctx.restore();
    // eyes: two big ones + many small, all staring at `look`
    const list = [[-0.3, -0.18, bigEye], [0.3, -0.18, bigEye]];
    for (let i = 0; i < eyes; i++) {
      const a = rand(i * 5.3) * Math.PI * 2, d = 0.35 + 0.42 * rand(i * 2.9);
      list.push([Math.cos(a) * d, Math.sin(a) * d * 0.8, 0.7 + 0.5 * rand(i * 8.3)]);
    }
    list.forEach(([ex, ey, es], i) => {
      const x = cx + ex * r, y = cy + ey * r, rx = 17 * k * es, ry = 12 * k * es;
      if (i >= 2 && Math.abs(ey) < 0.12 && Math.abs(ex) < 0.25) return;   // keep the mouth clear
      const blink = ((t * 0.55 + rand(i * 1.3)) % 1) < 0.04;
      if (blink) { line(ctx, [[x - rx, y], [x + rx, y]]); stroke(ctx, '#f6efe4', 3 * k + 1); return; }
      ctx.beginPath(); ctx.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); fill(ctx, '#f6efe4');
      const dx = look[0] - x, dy = look[1] - y, dl = Math.hypot(dx, dy) || 1;
      circle(ctx, x + dx / dl * rx * 0.45, y + dy / dl * ry * 0.45, ry * 0.62); fill(ctx, mood === 'sad' ? '#2a2140' : '#ff3b5c');
    });
    // mouth
    const my = cy + r * 0.2;
    if (mood === 'grin') {
      ctx.beginPath(); const mw = r * 0.42;
      for (let i = 0; i <= 10; i++) { const x = cx - mw + i * mw / 5, y = my + Math.sin(i / 10 * Math.PI) * r * 0.13 + (i % 2 ? 12 * k : 0); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
      stroke(ctx, '#f6efe4', 5 * k + 1);
    } else { ctx.beginPath(); ctx.arc(cx, my + r * 0.2, r * 0.16, Math.PI * 1.15, Math.PI * 1.85); stroke(ctx, '#f6efe4', 5 * k + 1.5); }
  });
}

function noisePoof(ctx, cx, cy, p) {
  if (p <= 0 || p >= 1) return;
  if (p < 0.15) lightPool(ctx, cx, cy, 260, 'rgba(255,90,140,A)', 0.5 * (1 - p / 0.15));
  for (let i = 0; i < 28; i++) {
    const a = rand(i * 2.3) * Math.PI * 2, d = (60 + 220 * rand(i * 4.7)) * easeOut(p);
    withAlpha(ctx, 1 - p, () => { circle(ctx, cx + Math.cos(a) * d, cy + Math.sin(a) * d - 80 * p, 10 * (1 - p) + 3); fill(ctx, i % 3 ? '#3a2850' : '#ff8fa8'); });
  }
}

