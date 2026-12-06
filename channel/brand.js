// Channel branding: profile picture, banner, watermark, first thumbnail.
// Render with:  NODE_PATH=$(npm root -g) node engine/brand.js   -> channel/assets/*.png
// Change the name here and re-render to rebrand everything.

const BRAND = {
  name: 'TINY WARS',
  title: 'TINY WARS.',
  slogan: 'win tonight.',
  tagline: 'Short animated films about the small wars you fight every night — and how to win them.',
  schedule: 'NEW FILM EVERY WEEK',
};

// ---------- poster building blocks ----------
// Warm (hero) vs cold (Feed) split along a diagonal.
function splitBackdrop(ctx, w, h, { tilt = 0.18 } = {}) {
  ctx.fillStyle = '#07080b'; ctx.fillRect(0, 0, w, h);
  ctx.save();
  ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(w * (0.5 + tilt), 0); ctx.lineTo(w * (0.5 - tilt), h); ctx.lineTo(0, h); ctx.closePath(); ctx.clip();
  let g = ctx.createRadialGradient(w * 0.2, h * 0.6, 0, w * 0.2, h * 0.6, w * 0.6);
  g.addColorStop(0, '#5a2a08'); g.addColorStop(0.5, '#2a1406'); g.addColorStop(1, '#0c0805');
  ctx.fillStyle = g; ctx.fillRect(0, 0, w, h); ctx.restore();
  ctx.save();
  ctx.beginPath(); ctx.moveTo(w * (0.5 + tilt), 0); ctx.lineTo(w, 0); ctx.lineTo(w, h); ctx.lineTo(w * (0.5 - tilt), h); ctx.closePath(); ctx.clip();
  g = ctx.createRadialGradient(w * 0.8, h * 0.4, 0, w * 0.8, h * 0.4, w * 0.6);
  g.addColorStop(0, '#2a1a6e'); g.addColorStop(0.5, '#0c1a38'); g.addColorStop(1, '#05070d');
  ctx.fillStyle = g; ctx.fillRect(0, 0, w, h); ctx.restore();
}

// Clash flash: spiky starburst + ring.
function clash(ctx, x, y, r, seed = 1) {
  lightPool(ctx, x, y, r * 3, 'rgba(255,240,210,A)', 0.35);
  for (const [col, k] of [[PAL.feed, 1.0], [PAL.amber, 0.8], ['#ffffff', 0.5]]) {
    ctx.beginPath();
    const n = 18;
    for (let i = 0; i <= n * 2; i++) {
      const a = (i / (n * 2)) * Math.PI * 2;
      const rr_ = (i % 2 ? r * 0.35 : r * (0.7 + 0.6 * rand(i * 7 + seed))) * k;
      const px = x + Math.cos(a) * rr_, py = y + Math.sin(a) * rr_;
      i ? ctx.lineTo(px, py) : ctx.moveTo(px, py);
    }
    ctx.closePath();
    withGlow(ctx, col, 40, () => fill(ctx, col), 2);
  }
}

// Particles flying from one side to the centre: amber sand (hero) / cyan pixels (Feed).
function particles(ctx, x0, x1, y, spread, n, color, square, seed) {
  for (let i = 0; i < n; i++) {
    const u = rand(i * 3.1 + seed), v = rand(i * 7.7 + seed);
    const px = lerp(x0, x1, Math.pow(u, 0.7)), py = y + (v - 0.5) * spread * (1 - u * 0.8);
    const s = 3 + 9 * rand(i * 1.3 + seed) * u;
    withAlpha(ctx, 0.35 + 0.65 * u, () => withGlow(ctx, color, 12, () => {
      if (square) { ctx.beginPath(); ctx.rect(px - s / 2, py - s / 2, s, s); } else circle(ctx, px, py, s / 2);
      fill(ctx, color);
    }, 1));
  }
}

function speedLines(ctx, x0, x1, y, spread, n, color, seed) {
  for (let i = 0; i < n; i++) {
    const py = y + (rand(i + seed) - 0.5) * spread;
    const len = 120 + 380 * rand(i * 2 + seed), px = lerp(x0, x1, rand(i * 5 + seed));
    withAlpha(ctx, 0.15 + 0.25 * rand(i * 9 + seed), () => { line(ctx, [[px, py], [px + len * Math.sign(x1 - x0), py]]); stroke(ctx, color, 3); });
  }
}

// Glitchy title: red/cyan offset copies + slight tilt.
function glitchTitle(ctx, str, x, y, size, rot = -0.04) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  text(ctx, str, -8, 4, { size, color: 'rgba(255,60,90,.85)', spacing: 14 });
  text(ctx, str, 8, -4, { size, color: 'rgba(56,225,255,.85)', spacing: 14 });
  text(ctx, str, 0, 0, { size, color: '#fff6e8', glow: PAL.amber, spacing: 14 });
  // glitch slices
  ctx.font = font(size); ctx.letterSpacing = '14px'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  for (let i = 0; i < 2; i++) {
    const sy = -size * 0.25 + i * size * 0.35, sh = 14;
    ctx.save(); ctx.beginPath(); ctx.rect(-2000, sy, 4000, sh); ctx.clip();
    ctx.fillStyle = i % 2 ? PAL.feed : '#ffffff';
    ctx.fillText(str, i ? 22 : -18, 0); ctx.restore();
  }
  ctx.letterSpacing = '0px';
  ctx.restore();
}

// Glowing amber blade held by the hero.
function blade(ctx, x0, y0, x1, y1) {
  line(ctx, [[x0, y0], [x1, y1]]);
  withGlow(ctx, PAL.amber, 40, () => stroke(ctx, '#ffe2a8', 14), 3);
  line(ctx, [[x0, y0], [x1, y1]]); stroke(ctx, '#fffaf0', 6);
}

function feedTentacles(ctx, from, targets, seed = 1) {
  targets.forEach(([tx, ty], i) => {
    const mx = (from[0] + tx) / 2, my = (from[1] + ty) / 2 + (rand(i + seed) - 0.5) * 300;
    ctx.beginPath(); ctx.moveTo(from[0], from[1]); ctx.quadraticCurveTo(mx, my, tx, ty);
    withGlow(ctx, PAL.feed, 30, () => stroke(ctx, '#05060a', 16), 2);
    ctx.beginPath(); ctx.moveTo(from[0], from[1]); ctx.quadraticCurveTo(mx, my, tx, ty);
    stroke(ctx, PAL.feed, 2.5);
  });
}

function edgeVignette(ctx, w, h, k = 0.8) {
  const g = ctx.createRadialGradient(w / 2, h / 2, Math.min(w, h) * 0.3, w / 2, h / 2, Math.max(w, h) * 0.75);
  g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${k})`);
  ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
}

function grain(ctx, w, h, n = 4000) {
  for (let i = 0; i < n; i++) {
    ctx.fillStyle = `rgba(255,255,255,${0.03 + 0.04 * rand(i * 1.7)})`;
    ctx.fillRect(rand(i * 3.3) * w, rand(i * 5.9) * h, 2, 2);
  }
}

// ---------- assets ----------
const ASSETS = {
  // Alternative 'war poster' look. 800x800.
  profile_poster: { w: 800, h: 800, draw(ctx) {
    splitBackdrop(ctx, 800, 800, { tilt: 0.25 });
    speedLines(ctx, 0, 380, 520, 500, 14, PAL.amber, 3);
    speedLines(ctx, 800, 420, 300, 500, 14, PAL.feed, 9);
    // Feed head, top right, cracked
    ctx.save(); ctx.translate(560, -170); ctx.rotate(-0.12); ctx.scale(1.25, 1.25);
    feedVillain(ctx, 0, 820, 0.8, { appear: 1, reach: 0, cracked: 1.3 });
    ctx.restore();
    particles(ctx, 40, 400, 430, 360, 40, PAL.amber, false, 2);
    particles(ctx, 760, 410, 400, 360, 40, PAL.feed, true, 5);
    clash(ctx, 410, 410, 95, 3);
    // hero head, bottom left, furious
    heroHead(ctx, 250, 560, { face: 'determined', s: 2.15, look: 1.2, rot: 0.1 });
    // band-aid on the hero's cheek (battle damage)
    ctx.save(); ctx.translate(170, 610); ctx.rotate(-0.5); rr(ctx, -30, -11, 60, 22, 8); fill(ctx, '#e9b98a');
    line(ctx, [[-6, -6], [-6, 6]]); stroke(ctx, '#c48a5c', 2); line(ctx, [[6, -6], [6, 6]]); stroke(ctx, '#c48a5c', 2); ctx.restore();
    grain(ctx, 800, 800, 1500);
    edgeVignette(ctx, 800, 800, 0.45);
  } },

  // Alternative 'war poster' banner. 2560x1440.
  banner_poster: { w: 2560, h: 1440, draw(ctx) {
    splitBackdrop(ctx, 2560, 1440, { tilt: 0.12 });
    speedLines(ctx, 0, 1200, 820, 900, 40, PAL.amber, 1);
    speedLines(ctx, 2560, 1360, 620, 900, 40, PAL.feed, 4);
    // the Feed: giant, right side, cracked, tentacles reaching for the hero
    ctx.save(); ctx.translate(2180, 1440); ctx.scale(1.55, 1.55);
    const v = feedVillain(ctx, 0, 0, 0.8, { appear: 1, reach: 1, cracked: 1 });
    ctx.restore();
    feedTentacles(ctx, [2180 + v.hand[0] * 1.55, 1440 + v.hand[1] * 1.55], [[1340, 1150], [1380, 1230], [1420, 1080], [1470, 1290]], 2);
    particles(ctx, 0, 1260, 1100, 700, 140, PAL.amber, false, 11);
    particles(ctx, 2560, 1300, 1100, 700, 140, PAL.feed, true, 17);
    clash(ctx, 1290, 1150, 200, 5);
    // hero: charging in from the left, leaning forward, blade out
    ctx.save(); ctx.translate(470, 1330); ctx.rotate(0.16);
    heroStanding(ctx, 0, 0, { face: 'determined', s: 1.35, look: 1, walk: 0.2 });
    blade(ctx, 95, -150, 740, -300);
    ctx.restore();
    hourglass(ctx, 470, 735, 90, 0.7, 0);
    // title (inside the safe area)
    glitchTitle(ctx, BRAND.name, 1280, 650, 220);
    text(ctx, BRAND.tagline, 1280, 790, { size: 44, color: '#ffffff' });
    rr(ctx, 1280 - 230, 832, 460, 56, 28); fill(ctx, 'rgba(0,0,0,.55)'); stroke(ctx, PAL.amber, 3);
    text(ctx, '⚔  ' + BRAND.schedule + '  ⚔', 1280, 861, { size: 32, color: PAL.amber, spacing: 4 });
    grain(ctx, 2560, 1440, 9000);
    edgeVignette(ctx, 2560, 1440, 0.55);
  } },

  // 150x150 video watermark (transparent background).
  watermark: { w: 150, h: 150, transparent: true, draw(ctx) {
    circle(ctx, 75, 75, 70); fill(ctx, 'rgba(10,12,16,.85)'); stroke(ctx, PAL.amber, 4);
    hourglass(ctx, 75, 75, 72, 0.55, 0);
  } },

  // 1280x720 thumbnail for the first film.
  thumb_doomscrolling: { w: 1280, h: 720, draw(ctx) {
    ctx.fillStyle = '#0b0d12'; ctx.fillRect(0, 0, 1280, 720);
    ctx.save(); ctx.scale(1280 / 1920, 720 / 1080); ctx.translate(-120, 40);
    const floorY = 900;
    feedVillain(ctx, 470, floorY, 1.0, { appear: 1, reach: 1 });
    heroInBed(ctx, 760, floorY, 900, { face: 'tired', lit: 1, t: 0.3 });
    ctx.restore();
    hourglass(ctx, 1080, 170, 120, 0.05, 0.25);
    text(ctx, '3H GONE', 860, 330, { size: 120, color: '#ffffff', glow: PAL.danger, spacing: 4 });
    edgeVignette(ctx, 1280, 720, 0.55);
  } },
  // Option B: close-up, bigger shapes for small screens.
  thumb_doomscrolling_b: { w: 1280, h: 720, draw(ctx) {
    ctx.fillStyle = '#0b0d12'; ctx.fillRect(0, 0, 1280, 720);
    lightPool(ctx, 620, 560, 420, 'rgba(56,225,255,A)', 0.22);
    ctx.save(); ctx.translate(250, 760); ctx.scale(1.15, 1.15);
    const v = feedVillain(ctx, 0, 0, 0.3, { appear: 1, reach: 1, grin: 1.3 });
    ctx.restore();
    // hero: hoodie + big lit head, phone in hands
    rr(ctx, 470, 500, 300, 300, 110); fill(ctx, PAL.hoodie);
    line(ctx, [[600, 520], [604, 580]]); stroke(ctx, PAL.hoodieDark, 7);
    line(ctx, [[640, 520], [636, 580]]); stroke(ctx, PAL.hoodieDark, 7);
    heroHead(ctx, 620, 400, { face: 'tired', lit: 1, lookY: 1, s: 2.0 });
    rr(ctx, 575, 560, 90, 140, 14); fill(ctx, '#0a0b0e');
    withGlow(ctx, PAL.feed, 40, () => { rr(ctx, 583, 570, 74, 118, 9); fill(ctx, PAL.feed); }, 2);
    circle(ctx, 572, 640, 22); fill(ctx, PAL.skin); circle(ctx, 668, 640, 22); fill(ctx, PAL.skin);
    stealCable(ctx, [250 + v.hand[0] * 1.15, 760 + v.hand[1] * 1.15], [600, 590], 0.3, { appear: 1, speed: 0.45 });
    text(ctx, "IT'S", 1040, 190, { size: 96, family: 'Heavy', color: '#ffffff', glow: 'rgba(0,0,0,.9)' });
    text(ctx, 'HOLDING', 1040, 320, { size: 96, family: 'Heavy', color: '#ffffff', glow: 'rgba(0,0,0,.9)' });
    text(ctx, 'YOU.', 1040, 460, { size: 130, family: 'Heavy', color: PAL.danger, glow: PAL.danger });
    edgeVignette(ctx, 1280, 720, 0.5);
  } },
};

// ---------- minimal cinematic look (main) ----------
function hoodieBust(ctx, cx, top, s = 1) {
  ctx.save(); ctx.translate(cx, top); ctx.scale(s, s);
  rr(ctx, -230, 0, 460, 420, 160); fill(ctx, PAL.hoodie);
  line(ctx, [[-40, 20], [-30, 90]]); stroke(ctx, PAL.hoodieDark, 8);           // drawstrings
  line(ctx, [[40, 20], [30, 90]]); stroke(ctx, PAL.hoodieDark, 8);
  // crossed arms
  for (const [a, b] of [[[-200, 120], [150, 210]], [[200, 120], [-150, 210]]]) {
    line(ctx, [a, b]); stroke(ctx, PAL.hoodieDark, 84);
    line(ctx, [a, b]); stroke(ctx, PAL.hoodie, 72);
  }
  circle(ctx, 165, 214, 30); fill(ctx, PAL.skin);
  circle(ctx, -165, 214, 30); fill(ctx, PAL.skin);
  ctx.restore();
}

function spotlight(ctx, x, topY, floorY, halfW, alpha = 0.18) {
  const g = ctx.createLinearGradient(0, topY, 0, floorY);
  g.addColorStop(0, `rgba(255,236,200,${alpha * 0.2})`); g.addColorStop(1, `rgba(255,236,200,${alpha})`);
  ctx.beginPath(); ctx.moveTo(x - 40, topY); ctx.lineTo(x + 40, topY); ctx.lineTo(x + halfW, floorY); ctx.lineTo(x - halfW, floorY); ctx.closePath();
  ctx.fillStyle = g; ctx.fill();
  ctx.beginPath(); ctx.ellipse(x, floorY, halfW * 1.05, halfW * 0.16, 0, 0, Math.PI * 2);
  ctx.fillStyle = `rgba(255,236,200,${alpha * 0.9})`; ctx.fill();
}

Object.assign(ASSETS, {
  // 800x800: close-up, arms crossed, amber ring.
  profile: { w: 800, h: 800, draw(ctx) {
    ctx.fillStyle = '#08090c'; ctx.fillRect(0, 0, 800, 800);
    lightPool(ctx, 400, 300, 480, 'rgba(255,190,110,A)', 0.14);
    ctx.save(); circle(ctx, 400, 400, 330); ctx.clip();
    rr(ctx, 272, 212, 256, 250, 112); fill(ctx, PAL.hoodieDark);                // hood behind head
    hoodieBust(ctx, 400, 470, 0.85);
    heroHead(ctx, 400, 360, { face: 'determined', s: 1.95, look: 0 });
    ctx.restore();
    circle(ctx, 400, 400, 336);
    withGlow(ctx, PAL.amber, 30, () => stroke(ctx, PAL.amber, 9), 2);
    edgeVignette(ctx, 800, 800, 0.5);
  } },

  // 2560x1440. Safe area for all devices: centre 1546x423 (x 507-2053, y 508-931).
  banner: { w: 2560, h: 1440, draw(ctx) {
    ctx.fillStyle = '#07080a'; ctx.fillRect(0, 0, 2560, 1440);
    // corridor floor in perspective, vanishing toward a far doorway
    const vp = [2230, 760], floorY = 895;
    const fg = ctx.createLinearGradient(0, vp[1], 0, 1440);
    fg.addColorStop(0, '#0d0f14'); fg.addColorStop(1, '#16181f');
    ctx.fillStyle = fg; ctx.fillRect(0, vp[1], 2560, 1440 - vp[1]);
    for (let i = -14; i <= 14; i++) {
      line(ctx, [vp, [vp[0] + i * 420, 1440]]); stroke(ctx, 'rgba(120,130,150,.08)', 2);
    }
    line(ctx, [[0, vp[1]], [2560, vp[1]]]); stroke(ctx, 'rgba(120,130,150,.12)', 2);
    // the far doorway: the Feed is waiting in the cyan light
    lightPool(ctx, vp[0], vp[1] - 90, 380, 'rgba(56,225,255,A)', 0.18);
    rr(ctx, vp[0] - 70, vp[1] - 230, 140, 230, 6);
    withGlow(ctx, PAL.feed, 40, () => fill(ctx, 'rgba(56,225,255,.16)'), 1);
    stroke(ctx, 'rgba(56,225,255,.55)', 3);
    ctx.save(); ctx.translate(vp[0], vp[1]); ctx.scale(0.3, 0.3);
    feedVillain(ctx, 0, 0, 0.8, { appear: 0.9, reach: 0 });
    ctx.restore();
    // our hero alone under one light
    spotlight(ctx, 1850, 0, floorY, 210, 0.16);
    ctx.beginPath(); ctx.ellipse(1850, floorY, 80, 12, 0, 0, Math.PI * 2); fill(ctx, 'rgba(0,0,0,.6)');
    heroStanding(ctx, 1850, floorY, { face: 'determined', s: 0.88, look: 1 });
    // type
    text(ctx, BRAND.title, 600, 655, { size: 168, align: 'left', family: 'Heavy', color: '#ffffff', spacing: 2 });
    ctx.save(); ctx.translate(980, 790); ctx.rotate(-0.035);
    text(ctx, BRAND.slogan, 0, 0, { size: 150, align: 'left', family: 'Brush', color: '#ff9a3c', glow: 'rgba(255,120,40,.6)' });
    ctx.restore();
    edgeVignette(ctx, 2560, 1440, 0.6);
  } },
});

// ---------- "big word + big face" thumbnail style ----------
// Huge white word with a fat black outline, slightly tilted, top of frame.
function thumbWord(ctx, str, x, y, size, { rot = -0.03, color = '#ffffff', maxW = 1220 } = {}) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot);
  ctx.font = font(size, 'Heavy'); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  const w = ctx.measureText(str).width; if (w > maxW) ctx.scale(maxW / w, maxW / w);
  ctx.lineJoin = 'round';
  ctx.shadowColor = 'rgba(0,0,0,.8)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 10;
  ctx.strokeStyle = '#000'; ctx.lineWidth = size * 0.2; ctx.strokeText(str, 0, 0);
  ctx.shadowColor = 'transparent';
  ctx.fillStyle = color; ctx.fillText(str, 0, 0);
  ctx.restore();
}

// Generic glowing app/notification icons (no real logos).
function appIcon(ctx, kind, x, y, s, color) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  withGlow(ctx, color, 30, () => { rr(ctx, -40, -40, 80, 80, 22); fill(ctx, color); }, 1);
  ctx.fillStyle = '#fff'; ctx.strokeStyle = '#fff'; ctx.lineWidth = 7; ctx.lineCap = 'round';
  if (kind === 'play') { ctx.beginPath(); ctx.moveTo(-12, -18); ctx.lineTo(20, 0); ctx.lineTo(-12, 18); ctx.closePath(); ctx.fill(); }
  if (kind === 'heart') { ctx.beginPath(); ctx.moveTo(0, 20); ctx.bezierCurveTo(-40, -8, -16, -34, 0, -12); ctx.bezierCurveTo(16, -34, 40, -8, 0, 20); ctx.fill(); }
  if (kind === 'bell') { ctx.beginPath(); ctx.moveTo(-18, 12); ctx.quadraticCurveTo(-16, -24, 0, -24); ctx.quadraticCurveTo(16, -24, 18, 12); ctx.closePath(); ctx.fill(); circle(ctx, 0, 20, 6); ctx.fill(); }
  if (kind === 'chat') { rr(ctx, -22, -18, 44, 30, 10); ctx.fill(); ctx.beginPath(); ctx.moveTo(-8, 10); ctx.lineTo(-16, 24); ctx.lineTo(6, 10); ctx.fill(); }
  if (kind === 'note') { line(ctx, [[-10, 16], [-10, -20], [16, -26], [16, 10]]); ctx.stroke(); circle(ctx, -16, 16, 8); ctx.fill(); circle(ctx, 10, 10, 8); ctx.fill(); }
  ctx.restore();
}

// Big emotional close-up of our hero (rounded-square head), lit by a phone from below.
//   mood: 'rotting' (bags, red eyes, slack) | 'angry' | 'shock' | 'cry'
function bigFace(ctx, cx, cy, s, { mood = 'rotting', light = PAL.feed, phone = true, hoodie = true, skin = ['#e6dfd3', '#ece6dc', '#bfe9f2'], edgeC = '#9c9384', bags = 'rgba(90,60,110,.55)', shade = 0.25 } = {}) {
  ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s);
  if (hoodie) { rr(ctx, -230, 170, 460, 400, 170); fill(ctx, PAL.hoodieDark); rr(ctx, -215, 180, 430, 380, 160); fill(ctx, PAL.hoodie);
    const g0 = ctx.createLinearGradient(0, 180, 0, 500); g0.addColorStop(0, 'rgba(0,0,0,.0)'); g0.addColorStop(1, 'rgba(0,0,0,.55)'); ctx.fillStyle = g0; ctx.fill(); }
  if (mood === 'anxious') for (const sd of [-1, 1]) { line(ctx, [[sd * 190, 330], [sd * 250, 120], [sd * 215, -30]]); stroke(ctx, PAL.hoodieDark, 96); line(ctx, [[sd * 190, 330], [sd * 250, 120], [sd * 215, -30]]); stroke(ctx, PAL.hoodie, 80); }
  // hair
  for (const [a, b, c, d] of [[-50, -170, -80, -250], [0, -178, 8, -270], [46, -170, 84, -240]]) { line(ctx, [[a, b], [c, d]]); stroke(ctx, PAL.hair, 22); }
  // head
  rr(ctx, -200, -185, 400, 360, 140);
  const g = ctx.createLinearGradient(0, -185, 0, 175);
  g.addColorStop(0, skin[0]); g.addColorStop(0.55, skin[1]); g.addColorStop(1, skin[2]);
  ctx.fillStyle = g; ctx.fill(); stroke(ctx, edgeC, 8);
  // light from below
  ctx.save(); rr(ctx, -200, -185, 400, 360, 140); ctx.clip();
  const lc = light === PAL.feed ? '56,225,255' : '255,170,80';
  const lg = ctx.createRadialGradient(0, 260, 20, 0, 200, 380); lg.addColorStop(0, `rgba(${lc},.4)`); lg.addColorStop(1, `rgba(${lc},0)`);
  ctx.fillStyle = lg;
  ctx.fillRect(-220, -200, 440, 400);
  const top = ctx.createLinearGradient(0, -185, 0, 0); top.addColorStop(0, `rgba(20,14,30,${shade})`); top.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = top; ctx.fillRect(-220, -200, 440, 210);
  ctx.restore();
  const eyeY = -10;
  for (const sd of [-1, 1]) {
    const ex = sd * 80;
    if (mood === 'rotting' || mood === 'cry' || mood === 'anxious') { // dark bags
      ctx.beginPath(); ctx.ellipse(ex, eyeY + 42, 58, 24, 0, 0, Math.PI * 2); fill(ctx, bags);
    }
    // eye white
    ctx.beginPath(); ctx.ellipse(ex, eyeY, 52, mood === 'shock' ? 50 : mood === 'anxious' ? 46 : 40, 0, 0, Math.PI * 2); fill(ctx, mood === 'rotting' || mood === 'anxious' ? '#f6dede' : '#ffffff'); stroke(ctx, '#3a2f2a', 5);
    if (mood === 'rotting' || mood === 'anxious') for (let i = 0; i < 4; i++) { const a = (i / 4) * Math.PI + 0.3; line(ctx, [[ex + Math.cos(a) * 50 * sd, eyeY + Math.sin(a) * 16], [ex + Math.cos(a) * 30 * sd, eyeY + Math.sin(a) * 10]]); stroke(ctx, '#e0485a', 2.5); }
    // pupil (looking down at phone)
    const py = mood === 'shock' ? eyeY : mood === 'anxious' ? eyeY - 12 : eyeY + 14;
    const pxo = mood === 'angry' ? 0 : mood === 'anxious' ? -22 : sd * -6;
    circle(ctx, ex + pxo, py, mood === 'shock' || mood === 'anxious' ? 13 : 17); fill(ctx, '#15110f');
    circle(ctx, ex + pxo + (mood === 'angry' ? 6 : 0), py - 5, 4.5); fill(ctx, '#bff6ff');
    // eyelid
    ctx.save(); ctx.beginPath(); ctx.ellipse(ex, eyeY, 54, mood === 'shock' ? 52 : 42, 0, 0, Math.PI * 2); ctx.clip();
    const lid = mood === 'rotting' ? 0.55 : mood === 'angry' ? 0.45 : mood === 'cry' ? 0.3 : 0;
    if (lid) { ctx.fillStyle = '#cfc6b8'; if (mood === 'angry') { ctx.beginPath(); ctx.moveTo(ex - 60 * sd, eyeY + 2); ctx.lineTo(ex + 60 * sd, eyeY - 34); ctx.lineTo(ex + 60 * sd, eyeY - 60); ctx.lineTo(ex - 60 * sd, eyeY - 60); ctx.closePath(); ctx.fill(); line(ctx, [[ex - 60 * sd, eyeY + 2], [ex + 60 * sd, eyeY - 34]]); stroke(ctx, '#3a2f2a', 6); }
      else ctx.fillRect(ex - 60, eyeY - 50, 120, lid * 84); }
    ctx.restore();
    if (lid && mood !== 'angry') { line(ctx, [[ex - 52, eyeY - 50 + lid * 84], [ex + 52, eyeY - 50 + lid * 84]]); stroke(ctx, '#3a2f2a', 6); }
    // brows
    if (mood === 'angry') { line(ctx, [[ex - 52 * sd, eyeY - 36], [ex + 50 * sd, eyeY - 76]]); stroke(ctx, '#2b2320', 18); }
    else if (mood === 'shock') { line(ctx, [[ex - 40, eyeY - 82], [ex + 40, eyeY - 88]]); stroke(ctx, '#2b2320', 12); }
    else if (mood === 'anxious') { ctx.beginPath(); ctx.moveTo(ex + 50 * sd, eyeY - 62); ctx.quadraticCurveTo(ex, eyeY - 74, ex - 46 * sd, eyeY - 100); stroke(ctx, '#2b2320', 13); }
    else { line(ctx, [[ex - 44 * sd, eyeY - 76], [ex + 44 * sd, eyeY - 56]]); stroke(ctx, '#2b2320', 12); }
  }
  // mouth
  if (mood === 'rotting') { ctx.beginPath(); ctx.ellipse(10, 105, 34, 16, -0.08, 0, Math.PI * 2); fill(ctx, '#3a1f22'); }
  if (mood === 'angry') { rr(ctx, -50, 92, 100, 34, 12); fill(ctx, '#fff'); stroke(ctx, '#2b2320', 6); line(ctx, [[-50, 109], [50, 109]]); stroke(ctx, '#2b2320', 4); }
  if (mood === 'shock') { ctx.beginPath(); ctx.ellipse(0, 112, 36, 46, 0, 0, Math.PI * 2); fill(ctx, '#3a1f22'); }
  if (mood === 'anxious') { ctx.beginPath(); ctx.moveTo(-58, 112); for (let i = 1; i <= 8; i++) ctx.lineTo(-58 + i * 14.5, 112 + (i % 2 ? -11 : 9)); stroke(ctx, '#2b2320', 8);
    for (const [x, y, k] of [[-118, -112, 0.8], [132, -120, 0.65]]) { ctx.beginPath(); ctx.moveTo(x, y - 54 * k); ctx.quadraticCurveTo(x + 26 * k, y - 10 * k, x, y); ctx.quadraticCurveTo(x - 26 * k, y - 10 * k, x, y - 54 * k); fill(ctx, 'rgba(160,230,255,.9)'); } }
  if (mood === 'cry') { ctx.beginPath(); ctx.moveTo(-46, 122); ctx.quadraticCurveTo(0, 82, 46, 122); stroke(ctx, '#2b2320', 9);
    for (const sd of [-1, 1]) { ctx.beginPath(); ctx.moveTo(sd * 96, 20); ctx.quadraticCurveTo(sd * 110, 80, sd * 98, 140); stroke(ctx, 'rgba(140,220,255,.9)', 12); } }
  // sweat drop
  if (mood === 'rotting' || mood === 'shock') { ctx.beginPath(); ctx.moveTo(170, -110); ctx.quadraticCurveTo(196, -66, 170, -56); ctx.quadraticCurveTo(144, -66, 170, -110); fill(ctx, 'rgba(160,230,255,.9)'); }
  if (mood === 'anxious') for (const sd of [-1, 1]) {
    ctx.beginPath(); ctx.ellipse(sd * 205, -30, 52, 70, sd * 0.2, 0, Math.PI * 2); fill(ctx, skin[1]); stroke(ctx, edgeC, 6);
    for (let f = 0; f < 3; f++) { line(ctx, [[sd * (180 - 6 * f), -78 + f * 30], [sd * 150, -70 + f * 30]]); stroke(ctx, edgeC, 5); }
  }
  // phone + hands
  if (phone) {
    ctx.save(); ctx.translate(150, 290); ctx.rotate(-0.25);
    rr(ctx, -70, -110, 140, 230, 22); fill(ctx, '#0a0b0e');
    withGlow(ctx, PAL.feed, 50, () => { rr(ctx, -60, -98, 120, 206, 14); fill(ctx, '#7be9ff'); }, 2);
    ctx.restore();
    circle(ctx, 60, 330, 42); fill(ctx, PAL.skin); stroke(ctx, PAL.skinEdge, 4);
    circle(ctx, 245, 290, 42); fill(ctx, PAL.skin); stroke(ctx, PAL.skinEdge, 4);
  }
  ctx.restore();
}

// Shared thumbnail backdrop: dark room, coloured glow behind the face.
function thumbBackdrop(ctx, glow = 'rgba(123,92,255,A)', glow2 = 'rgba(56,225,255,A)') {
  ctx.fillStyle = '#07080c'; ctx.fillRect(0, 0, 1280, 720);
  lightPool(ctx, 640, 520, 620, glow, 0.35);
  lightPool(ctx, 760, 700, 420, glow2, 0.3);
}

Object.assign(ASSETS, {
  thumb_doomscrolling_hooked: { w: 1280, h: 720, draw(ctx) {
    thumbBackdrop(ctx);
    appIcon(ctx, 'play', 220, 470, 0.95, '#ff3b3b'); appIcon(ctx, 'heart', 1060, 410, 0.9, '#ff3f8e');
    appIcon(ctx, 'bell', 300, 650, 0.75, '#f4b400'); appIcon(ctx, 'note', 1150, 560, 0.8, '#111'); appIcon(ctx, 'chat', 1000, 650, 0.7, '#3d7bff');
    bigFace(ctx, 610, 475, 1.12, { mood: 'rotting' });
    // clock
    rr(ctx, 1040, 250, 150, 66, 14); fill(ctx, 'rgba(0,0,0,.7)'); text(ctx, '3:00', 1115, 284, { size: 44, color: '#ff4d4d', glow: '#ff4d4d', family: 'Heavy' });
    thumbWord(ctx, 'HOOKED.', 640, 130, 190);
    edgeVignette(ctx, 1280, 720, 0.45);
  } },
  thumb_doomscrolling_owned: { w: 1280, h: 720, draw(ctx) {
    thumbBackdrop(ctx, 'rgba(255,60,60,A)', 'rgba(56,225,255,A)');
    ctx.save(); ctx.translate(1050, 860); ctx.scale(1.25, 1.25); feedVillain(ctx, 0, 0, 0.3, { appear: 0.9, reach: 0, grin: 1.4 }); ctx.restore();
    bigFace(ctx, 560, 475, 1.12, { mood: 'shock' });
    thumbWord(ctx, "IT OWNS YOU.", 640, 125, 170);
    edgeVignette(ctx, 1280, 720, 0.45);
  } },
  thumb_doomscrolling_win: { w: 1280, h: 720, draw(ctx) {
    thumbBackdrop(ctx, 'rgba(255,150,60,A)', 'rgba(255,190,90,A)');
    bigFace(ctx, 560, 475, 1.12, { mood: 'angry', phone: false });
    // hand smashing the phone
    ctx.save(); ctx.translate(980, 560); ctx.rotate(0.5); rr(ctx, -60, -100, 120, 200, 18); fill(ctx, '#0a0b0e');
    rr(ctx, -50, -88, 100, 176, 12); fill(ctx, '#1d2a35'); line(ctx, [[-40, -70], [10, -10], [-20, 30], [30, 80]]); stroke(ctx, '#bfefff', 5);
    line(ctx, [[10, -10], [45, -40]]); stroke(ctx, '#bfefff', 4); ctx.restore();
    for (let i = 0; i < 14; i++) { const a = i / 14 * 6.28; line(ctx, [[980 + Math.cos(a) * 140, 560 + Math.sin(a) * 140], [980 + Math.cos(a) * 190, 560 + Math.sin(a) * 190]]); stroke(ctx, 'rgba(255,220,150,.8)', 6); }
    thumbWord(ctx, 'NOT TONIGHT.', 640, 125, 160);
    edgeVignette(ctx, 1280, 720, 0.45);
  } },
});

// v2: warmer skin, stronger colour and contrast so it pops at small size in "suggested".
Object.assign(ASSETS, {
  thumb_doomscrolling_hooked2: { w: 1280, h: 720, draw(ctx) {
    const bg = ctx.createLinearGradient(0, 0, 1280, 720);
    bg.addColorStop(0, '#2a0b3d'); bg.addColorStop(0.55, '#12061f'); bg.addColorStop(1, '#03161f');
    ctx.fillStyle = bg; ctx.fillRect(0, 0, 1280, 720);
    lightPool(ctx, 640, 470, 520, 'rgba(255,60,120,A)', 0.35);
    lightPool(ctx, 720, 720, 420, 'rgba(56,225,255,A)', 0.55);
    appIcon(ctx, 'play', 190, 450, 1.15, '#ff2d2d'); appIcon(ctx, 'heart', 1090, 400, 1.1, '#ff2f86');
    appIcon(ctx, 'bell', 250, 640, 0.95, '#ffb400'); appIcon(ctx, 'chat', 1060, 630, 0.95, '#2f7bff');
    bigFace(ctx, 620, 490, 1.2, { mood: 'rotting', skin: ['#ffe2c4', '#f7cfaa', '#8fe9ff'], edgeC: '#3a1f12', bags: 'rgba(110,30,90,.75)', shade: 0.05 });
    rr(ctx, 1020, 250, 170, 74, 16); fill(ctx, 'rgba(0,0,0,.85)'); stroke(ctx, '#ff3b3b', 4);
    text(ctx, '3:00', 1105, 288, { size: 50, color: '#ff3b3b', glow: '#ff3b3b', family: 'Heavy' });
    thumbWord(ctx, 'HOOKED.', 640, 125, 200);
    edgeVignette(ctx, 1280, 720, 0.35);
  } },
});

// ---------- Shorts covers (1080x1920, keep key art in the centre 1080x1080) ----------
Object.assign(ASSETS, {
  short2_cover: { w: 1080, h: 1920, draw(ctx) {
    const bg = ctx.createLinearGradient(0, 0, 0, 1920);
    bg.addColorStop(0, '#1a0614'); bg.addColorStop(0.5, '#2b0a1f'); bg.addColorStop(1, '#04131c');
    ctx.fillStyle = bg; ctx.fillRect(0, 0, 1080, 1920);
    lightPool(ctx, 540, 1000, 600, 'rgba(255,70,90,A)', 0.3);
    // empty hourglass up top: the 14 days are gone
    lightPool(ctx, 540, 300, 220, 'rgba(255,77,77,A)', 0.35);
    hourglass(ctx, 540, 300, 150, 0.0, 0.2);
    // his empty contest frame, tilted, behind his shoulder
    ctx.save(); ctx.translate(205, 1060); ctx.rotate(-0.1);
    wallFrame(ctx, -150, -190, 300, 380, 'empty', {});
    ctx.restore();
    lightPool(ctx, 620, 1750, 520, 'rgba(56,225,255,A)', 0.5);
    bigFace(ctx, 560, 1330, 1.3, { mood: 'cry', skin: ['#ffe2c4', '#f7cfaa', '#8fe9ff'], edgeC: '#3a1f12', bags: 'rgba(110,30,90,.75)', shade: 0.05 });
    thumbWord(ctx, '14 DAYS.', 540, 600, 200, { maxW: 980 });
    thumbWord(ctx, 'ZERO DRAWINGS.', 540, 770, 120, { maxW: 980, color: '#ff4d4d', rot: -0.02 });
    edgeVignette(ctx, 1080, 1920, 0.35);
  } },
});

// ---------- film 2: January Won't Save You ----------
Object.assign(ASSETS, {
  thumb_january: { w: 1280, h: 720, draw(ctx) {
    const bg = ctx.createLinearGradient(0, 0, 1280, 720);
    bg.addColorStop(0, '#2a0b3d'); bg.addColorStop(0.6, '#140a26'); bg.addColorStop(1, '#0b1630');
    ctx.fillStyle = bg; ctx.fillRect(0, 0, 1280, 720);
    lightPool(ctx, 560, 470, 520, 'rgba(255,170,90,A)', 0.3);
    // the same crossed-out list, three years, fanned behind him
    [['2024', 60, 250, -0.22], ['2025', 120, 290, -0.08], ['2026', 190, 330, 0.06]].forEach(([y, x, yy, r]) =>
      listPage(ctx, x, yy, 250, 320, { year: y, items: ['Gym every day', 'Read 20 pages', 'Wake up at 6', 'Less phone'], marks: ['cross', 'cross', 'cross', 'cross'], bigX: 1, rot: r }));
    // Tomorrow, smug, on the right
    ctx.save(); ctx.translate(1110, 760); ctx.scale(0.95, 0.95); tomorrowMonster(ctx, 0, 0, 0.4, { appear: 1, mood: 'smug' }); ctx.restore();
    bigFace(ctx, 640, 500, 1.05, { mood: 'shock', phone: false, light: '#ffb347', skin: ['#ffe2c4', '#f9d3ae', '#f6c08f'], edgeC: '#3a1f12', shade: 0.05 });
    thumbWord(ctx, 'SAME LIST.', 640, 120, 190);
    edgeVignette(ctx, 1280, 720, 0.35);
  } },
});

// ---------- Short #3: 3 AM (overthinking) ----------
Object.assign(ASSETS, {
  short3_cover: { w: 1080, h: 1920, draw(ctx) {
    const bg = ctx.createLinearGradient(0, 0, 0, 1920);
    bg.addColorStop(0, '#2a0820'); bg.addColorStop(0.45, '#3a0a2a'); bg.addColorStop(1, '#0d0a24');
    ctx.fillStyle = bg; ctx.fillRect(0, 0, 1080, 1920);
    lightPool(ctx, 540, 760, 700, 'rgba(255,60,110,A)', 0.35);
    // THE NOISE looming over him, staring down at his face
    noiseCloud(ctx, 540, 590, 420, 0.6, { eyes: 12, look: [540, 1350], bigEye: 2.8 });
    // red alarm clock, top
    rr(ctx, 380, 70, 320, 120, 36); fill(ctx, '#0e1015'); stroke(ctx, '#ff4d4d', 5);
    text(ctx, '3:47', 540, 134, { size: 96, family: 'Heavy', color: '#ff4d4d', glow: '#ff4d4d' });
    lightPool(ctx, 560, 1700, 560, 'rgba(255,170,90,A)', 0.35);
    bigFace(ctx, 540, 1380, 1.35, { mood: 'shock', phone: false, light: 'rgba(255,90,120,1)', skin: ['#ffe2c4', '#f9d3ae', '#f6c08f'], edgeC: '#3a1f12', bags: 'rgba(110,30,90,.75)', shade: 0.05 });
    thumbWord(ctx, "CAN'T", 540, 860, 190, { maxW: 980 });
    thumbWord(ctx, 'SLEEP.', 540, 1040, 210, { maxW: 980, color: '#ff4d4d', rot: -0.02 });
    edgeVignette(ctx, 1080, 1920, 0.35);
  } },
});

// ---------- film 3: Thoughts Aren't Facts (overthinking) ----------
Object.assign(ASSETS, {
  thumb_overthinking: { w: 1280, h: 720, draw(ctx) {
    const bg = ctx.createLinearGradient(0, 0, 1280, 720);
    bg.addColorStop(0, '#3a0a2a'); bg.addColorStop(0.55, '#24082a'); bg.addColorStop(1, '#0d0a24');
    ctx.fillStyle = bg; ctx.fillRect(0, 0, 1280, 720);
    lightPool(ctx, 380, 380, 600, 'rgba(255,60,110,A)', 0.4);
    noiseCloud(ctx, 360, 400, 330, 0.6, { eyes: 12, look: [900, 500], bigEye: 2.8 });
    lightPool(ctx, 920, 560, 460, 'rgba(255,170,90,A)', 0.3);
    bigFace(ctx, 930, 500, 1.05, { mood: 'shock', phone: false, light: 'rgba(255,90,120,1)', skin: ['#ffe2c4', '#f9d3ae', '#f6c08f'], edgeC: '#3a1f12', bags: 'rgba(110,30,90,.75)', shade: 0.05 });
    thumbWord(ctx, '3:47 AM.', 640, 115, 170, { color: '#ffffff' });
    edgeVignette(ctx, 1280, 720, 0.35);
  } },
});

// film 3, version B: the topic word itself
Object.assign(ASSETS, {
  thumb_overthinking2: { w: 1280, h: 720, draw(ctx) {
    const bg = ctx.createLinearGradient(0, 0, 1280, 720);
    bg.addColorStop(0, '#4a0b30'); bg.addColorStop(0.55, '#2a0a34'); bg.addColorStop(1, '#0d0a24');
    ctx.fillStyle = bg; ctx.fillRect(0, 0, 1280, 720);
    lightPool(ctx, 380, 450, 600, 'rgba(255,60,110,A)', 0.4);
    noiseCloud(ctx, 370, 470, 300, 0.6, { eyes: 12, look: [900, 520], bigEye: 2.8 });
    lightPool(ctx, 930, 600, 460, 'rgba(255,170,90,A)', 0.3);
    bigFace(ctx, 950, 545, 0.95, { mood: 'anxious', phone: false, light: 'rgba(255,90,120,1)', skin: ['#ffe2c4', '#f9d3ae', '#f6c08f'], edgeC: '#3a1f12', bags: 'rgba(110,30,90,.75)', shade: 0.05 });
    thumbWord(ctx, 'OVERTHINKING.', 640, 110, 160, { color: '#ffffff', maxW: 1200 });
    edgeVignette(ctx, 1280, 720, 0.35);
  } },
});
