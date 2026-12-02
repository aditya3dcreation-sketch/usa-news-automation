// Channel branding: profile picture, banner, watermark, first thumbnail.
// Render with:  NODE_PATH=$(npm root -g) node engine/brand.js   -> channel/assets/*.png
// Change the name here and re-render to rebrand everything.

const BRAND = {
  name: 'TINY WARS',
  tagline: 'Short animated films about the small wars you fight every night — and how to win them.',
  schedule: 'NEW FILM EVERY WEEK',
};

// a big glowing hourglass, used as the logo mark
function logoMark(ctx, x, y, s, frac, t = 0) {
  lightPool(ctx, x, y, s * 1.6, 'rgba(255,179,71,A)', 0.22);
  hourglass(ctx, x, y, s, frac, t);
}

function roomBackdrop(ctx, w, h) {
  const g = ctx.createLinearGradient(0, 0, 0, h);
  g.addColorStop(0, '#0d1017'); g.addColorStop(1, '#07080b');
  ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
}

function edgeVignette(ctx, w, h, k = 0.8) {
  const g = ctx.createRadialGradient(w / 2, h / 2, Math.min(w, h) * 0.3, w / 2, h / 2, Math.max(w, h) * 0.75);
  g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${k})`);
  ctx.fillStyle = g; ctx.fillRect(0, 0, w, h);
}

const ASSETS = {
  // 800x800, shown as a circle. The face-off: hero vs the Feed.
  profile: { w: 800, h: 800, draw(ctx) {
    roomBackdrop(ctx, 800, 800);
    lightPool(ctx, 250, 470, 420, 'rgba(255,179,71,A)', 0.16);
    ctx.save(); ctx.translate(560, 0); ctx.scale(0.95, 0.95);
    feedVillain(ctx, 0, 1080, 0.8, { appear: 1, reach: 0 });
    ctx.restore();
    heroHead(ctx, 260, 470, { face: 'determined', s: 2.0, look: 1 });
    hourglass(ctx, 260, 215, 120, 0.6, 0);
    edgeVignette(ctx, 800, 800, 0.55);
  } },

  // 2560x1440. Safe area for all devices: centre 1546x423.
  banner: { w: 2560, h: 1440, draw(ctx) {
    roomBackdrop(ctx, 2560, 1440);
    const floorY = 900;
    line(ctx, [[0, floorY], [2560, floorY]]); stroke(ctx, PAL.lineSoft, 3);
    // the Feed on the left, our hero facing it on the right side of the safe area
    feedVillain(ctx, 380, floorY, 0.8, { appear: 0.95, reach: 0 });
    heroStanding(ctx, 2190, floorY, { face: 'determined', s: 0.9, look: -1 });
    hourglass(ctx, 2190, 470, 90, 0.6, 0);
    // title block (inside safe area)
    text(ctx, BRAND.name, 1280, 650, { size: 150, color: '#fff4e2', glow: PAL.amber, spacing: 18 });
    text(ctx, BRAND.tagline, 1280, 760, { size: 42, color: '#c9ced8' });
    text(ctx, BRAND.schedule, 1280, 840, { size: 34, color: PAL.amber, spacing: 6 });
    edgeVignette(ctx, 2560, 1440, 0.7);
  } },

  // 150x150 video watermark (transparent background).
  watermark: { w: 150, h: 150, transparent: true, draw(ctx) {
    circle(ctx, 75, 75, 70); fill(ctx, 'rgba(10,12,16,.85)'); stroke(ctx, PAL.amber, 4);
    hourglass(ctx, 75, 75, 72, 0.55, 0);
  } },

  // 1280x720 thumbnail for the first film.
  thumb_doomscrolling: { w: 1280, h: 720, draw(ctx) {
    roomBackdrop(ctx, 1280, 720);
    ctx.save(); ctx.scale(1280 / 1920, 720 / 1080); ctx.translate(-120, 40);
    const floorY = 900;
    feedVillain(ctx, 470, floorY, 1.0, { appear: 1, reach: 1 });
    heroInBed(ctx, 760, floorY, 900, { face: 'tired', lit: 1, t: 0.3 });
    ctx.restore();
    hourglass(ctx, 1080, 170, 120, 0.05, 0.25);
    text(ctx, '3H GONE', 860, 330, { size: 120, color: '#ffffff', glow: PAL.danger, spacing: 4 });
    edgeVignette(ctx, 1280, 720, 0.55);
  } },
};
