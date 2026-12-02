// Characters.
//   Hero  - square-ish head, hair tuft, orange hoodie. Expressions: tired | neutral | shock | determined | smile
//   Feed  - the villain: a tall shadow whose head is a glowing phone screen (cyan/violet).

function heroHead(ctx, x, y, { face = 'neutral', look = 0, blink = false, lit = 0, rot = 0, s = 1 } = {}) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  // hair tuft
  for (const [a, b, c, d] of [[-18, -50, -30, -78], [0, -54, 4, -84], [16, -50, 30, -74]]) {
    line(ctx, [[a, b], [c, d]]); stroke(ctx, PAL.hair, 8);
  }
  rr(ctx, -64, -56, 128, 112, 42); fill(ctx, PAL.skin); stroke(ctx, PAL.skinEdge, 3);
  if (lit > 0) { rr(ctx, -64, -56, 128, 112, 42); fill(ctx, `rgba(56,225,255,${0.09 * lit})`); }
  const ex = look * 8, ink = '#1d1d1f';
  for (const side of [-1, 1]) {
    const px = side * 24 + ex, py = -4;
    if (blink) { line(ctx, [[px - 10, py], [px + 10, py]]); stroke(ctx, ink, 4); continue; }
    if (face === 'shock') { circle(ctx, px, py, 10); fill(ctx, ink); }
    else { circle(ctx, px, py + (face === 'tired' ? 3 : 0), 6.5); fill(ctx, ink); }
    if (face === 'tired') { line(ctx, [[px - 13, py - 4], [px + 13, py - 4]]); stroke(ctx, ink, 4); }
    if (face === 'determined') { line(ctx, [[px - 12 * side, py - 15], [px + 14 * side, py - 25]]); stroke(ctx, ink, 4.5); }
    if (face === 'shock') { line(ctx, [[px - 10, py - 26], [px + 10, py - 28]]); stroke(ctx, ink, 4); }
  }
  // mouth
  if (face === 'shock') { ctx.beginPath(); ctx.ellipse(ex, 30, 8, 11, 0, 0, Math.PI * 2); fill(ctx, ink); }
  else if (face === 'smile') { ctx.beginPath(); ctx.arc(ex, 18, 16, 0.2, Math.PI - 0.2); stroke(ctx, ink, 4); }
  else if (face === 'tired') { line(ctx, [[ex - 10, 30], [ex + 10, 28]]); stroke(ctx, ink, 4); }
  else { line(ctx, [[ex - 12, 28], [ex + 12, 28]]); stroke(ctx, ink, 4); }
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

// Hero standing (or walking with `walk` phase). x = centre, floorY = feet.
function heroStanding(ctx, x, floorY, { face = 'neutral', s = 1, look = 0, walk = null, blink = false } = {}) {
  ctx.save(); ctx.translate(x, floorY); ctx.scale(s, s);
  const sw = walk === null ? 0 : Math.sin(walk * Math.PI * 2) * 22;
  // legs
  line(ctx, [[-22, -100], [-22 + sw, 0]]); stroke(ctx, '#2b2f3a', 26);
  line(ctx, [[22, -100], [22 - sw, 0]]); stroke(ctx, '#2b2f3a', 26);
  // hoodie body
  rr(ctx, -58, -260, 116, 175, 46); fill(ctx, PAL.hoodie);
  line(ctx, [[-20, -235], [-14, -200]]); stroke(ctx, PAL.hoodieDark, 4);   // drawstrings
  line(ctx, [[20, -235], [14, -200]]); stroke(ctx, PAL.hoodieDark, 4);
  rr(ctx, -34, -160, 68, 34, 12); stroke(ctx, PAL.hoodieDark, 4);         // pocket
  // arms
  line(ctx, [[-50, -230], [-66 - sw * 0.5, -120]]); stroke(ctx, PAL.hoodie, 30);
  line(ctx, [[50, -230], [66 + sw * 0.5, -120]]); stroke(ctx, PAL.hoodie, 30);
  circle(ctx, -66 - sw * 0.5, -112, 15); fill(ctx, PAL.skin);
  circle(ctx, 66 + sw * 0.5, -112, 15); fill(ctx, PAL.skin);
  ctx.restore();
  heroHead(ctx, x, floorY - (260 + 50) * s, { face, look, blink, s });
}
