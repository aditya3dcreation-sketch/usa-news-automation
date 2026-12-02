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
