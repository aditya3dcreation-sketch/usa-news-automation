// THOUGHTS AREN'T FACTS — Tiny Wars film #3 (3:02). Topic: overthinking.
// Villain: THE NOISE (engine/characters.js) — a scribble storm-cloud full of eyes that grows with every thought.
// Story: the night before the biggest interview of his life. Hook-first (CLAUDE.md): 0:00 = 3:47 AM, the Noise fills the room.

const FILM = { fps: 30, duration: 182 };

const FY = 900;                       // floor
const BED = { x: 600, w: 860 };       // head at (740, 725)
const HEAD = [BED.x + 140, FY - 175];
const INK = '#ff8fa8';                // the Noise's voice

// ------------------------------------------------------------------ set pieces
function lamp2(ctx, x, on) {
  const top = FY - 170;
  if (on > 0) lightPool(ctx, x, top - 120, 1100, 'rgba(255,170,80,A)', 0.3 * on);
  rr(ctx, x - 34, top - 14, 68, 14, 6); fill(ctx, '#2a2f3a');
  line(ctx, [[x, top - 14], [x, top - 110]]); stroke(ctx, PAL.line, 6);
  ctx.beginPath(); ctx.moveTo(x - 36, top - 110); ctx.lineTo(x + 36, top - 110); ctx.lineTo(x + 22, top - 170); ctx.lineTo(x - 22, top - 170); ctx.closePath();
  fill(ctx, on > 0 ? `rgb(255,${180 + 40 * on},${110 + 60 * on})` : '#3a3f4a'); stroke(ctx, PAL.line, 3);
}
function stickyNote(ctx, x, y, glow = 0) {
  if (glow > 0) lightPool(ctx, x + 90, y + 65, 260, 'rgba(255,190,90,A)', 0.35 * glow);
  ctx.save(); ctx.translate(x + 90, y + 65); ctx.rotate(-0.05);
  rr(ctx, -90, -65, 180, 130, 6); fill(ctx, '#ffd36b'); stroke(ctx, '#b8902e', 3);
  ctx.fillStyle = '#3a2a10'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.font = font(34, 'Heavy'); ctx.fillText('INTERVIEW', 0, -18);
  ctx.font = font(40); ctx.fillText('9:00 AM', 0, 26);
  ctx.restore();
}
// shirt on a hanger, ready for tomorrow
function hangerShirt(ctx, x, y) {
  line(ctx, [[x, y - 30], [x, y - 10]]); stroke(ctx, '#9aa1ad', 3);
  line(ctx, [[x - 70, y + 20], [x, y - 10], [x + 70, y + 20]]); stroke(ctx, '#9aa1ad', 4);
  ctx.beginPath(); ctx.moveTo(x - 72, y + 18); ctx.lineTo(x - 100, y + 70); ctx.lineTo(x - 70, y + 82); ctx.lineTo(x - 60, y + 190); ctx.lineTo(x + 60, y + 190);
  ctx.lineTo(x + 70, y + 82); ctx.lineTo(x + 100, y + 70); ctx.lineTo(x + 72, y + 18); ctx.lineTo(x + 20, y + 10); ctx.lineTo(x, y + 40); ctx.lineTo(x - 20, y + 10); ctx.closePath();
  fill(ctx, '#dfe7f2'); stroke(ctx, '#8b97a8', 3);
  line(ctx, [[x, y + 40], [x, y + 185]]); stroke(ctx, '#8b97a8', 2);
}

// The bedroom. o: clock, lamp 0..1, dark 0..1, noise {x,y,r,mood,eyes}, hero 'lying'|'sitting'|'none',
// face, write, lines (on his sheet), note (sticky-note glow), sky ('dawn' for morning), doorOpen
function bedroom(ctx, t, o = {}) {
  const lampOn = o.lamp || 0;
  floor(ctx, FY);
  windowFrame(ctx, 1250, 140, 330, 270, { sky: o.sky || null, moon: !o.sky });
  door(ctx, 60, FY, { open: o.doorOpen || 0 });
  hangerShirt(ctx, 1700, 300);
  stickyNote(ctx, 360, 300, o.note || 0);
  nightstand(ctx, 330, FY, 230, 170);
  const ring = o.ring && Math.floor(t * 6) % 2;
  digitalClock(ctx, 340, FY - 226, o.clock || '3:47', { color: ring || (!lampOn && !o.sky) ? '#ff6a6a' : PAL.amber });
  if (ring) for (const sd of [-1, 1]) { line(ctx, [[415 + sd * 95, FY - 245], [415 + sd * 115, FY - 265]]); stroke(ctx, '#ff5a5a', 4); }
  lamp2(ctx, 525, lampOn);
  if (o.dark) { ctx.fillStyle = `rgba(4,6,16,${0.45 * o.dark})`; ctx.fillRect(0, 0, W, H); }
  if (o.noise) noiseCloud(ctx, o.noise.x || 1040, o.noise.y || 380, o.noise.r, t, { mood: o.noise.mood || 'grin', eyes: o.noise.eyes === undefined ? 10 : o.noise.eyes, look: o.noise.look || HEAD, bigEye: o.noise.bigEye || 1.6 });
  let paper = null;
  if (o.hero === 'sitting') paper = sittingInBed(ctx, t, o);
  else if (o.hero !== 'none') {
    bedBack(ctx, BED.x, FY, BED.w);
    heroHead(ctx, HEAD[0], HEAD[1] + (o.dy || 0), { face: o.face || 'neutral', blink: o.blink, rot: -0.12, look: o.look === undefined ? 0.5 : o.look, lookY: o.lookY === undefined ? -0.5 : o.lookY });
    blanket(ctx, BED.x, FY, BED.w);
  } else { bedBack(ctx, BED.x, FY, BED.w); blanket(ctx, BED.x, FY, BED.w); }
  return paper;
}
// Sitting up in bed with a sheet in his lap. Returns the sheet position.
function sittingInBed(ctx, t, { face = 'determined', write = false, lines = 0, flick = 0 } = {}) {
  bedBack(ctx, BED.x, FY, BED.w);
  const cx = BED.x + 170;
  rr(ctx, cx - 58, FY - 300, 116, 190, 46); fill(ctx, PAL.hoodie);
  heroHead(ctx, cx, FY - 352, { face, lookY: write ? 1 : 0, look: write ? 0.7 : 0.3 });
  blanket(ctx, BED.x, FY, BED.w);
  const px = BED.x + 330, py = FY - 185;
  ctx.save(); ctx.translate(px, py); ctx.rotate(-0.12);
  rr(ctx, -80, -52, 160, 104, 6); fill(ctx, '#f3eee2');
  for (let i = 0; i < Math.min(lines, 7); i++) { line(ctx, [[-64, -38 + i * 13], [-64 + 70 + 50 * rand(i * 3.3), -38 + i * 13]]); stroke(ctx, '#38404f', 3); }
  ctx.restore();
  line(ctx, [[cx - 40, FY - 270], [px - 80, py + 20]]); stroke(ctx, PAL.hoodie, 28);
  circle(ctx, px - 76, py + 20, 14); fill(ctx, PAL.skin);
  let hx = px + 10 + (write ? Math.sin(t * 9) * 26 : 0), hy = py - 6 + (write ? Math.cos(t * 13) * 6 : 0);
  if (flick > 0) { hx = lerp(hx, cx + 230, flick); hy = lerp(hy, FY - 430, flick); }
  line(ctx, [[cx + 40, FY - 270], [hx, hy]]); stroke(ctx, PAL.hoodie, 28);
  circle(ctx, hx, hy, 14); fill(ctx, PAL.skin);
  if (!flick) { line(ctx, [[hx, hy], [hx - 8, hy + 28]]); stroke(ctx, PAL.amber, 6); }
  return [px, py];
}

// ------------------------------------------------------------------ thought bubbles (memories / imagined futures)
// mini scenes are drawn in a 960x600 box, floor at 520
const GUEST = { shirt: '#5c6f8a', shirtDark: '#435369', hair: 'bun', hairColor: '#2a2320' };
const MINI = {
  wave(ctx, lt) {
    floor2(ctx);
    person(ctx, 300, 520, { face: lt < 2.4 ? 'smile' : 'shock', armOut: lt < 2.4 ? 1 : 0.2, s: 0.95 });
    person(ctx, 880 - lt * 110, 520, { face: 'neutral', look: -1, walk: lt * 1.4, shirt: '#5c8a6a', shirtDark: '#446a51', hair: 'long', hairColor: '#4a2f22', s: 0.95 });
    person(ctx, 520 + lt * 40, 520, { face: 'smile', look: 1, shirt: '#8a5c7a', shirtDark: '#6a4460', hair: 'cap', hairColor: '#203040', armOut: lt < 2.4 ? 0.8 : 0.3, s: 0.9 });
    text(ctx, '2019', 860, 60, { size: 44, color: '#9aa1ad', family: 'Heavy' });
  },
  class(ctx, lt) {
    chalkboard(ctx, 230, 60, 500, 200, ['MY PRESENTATION'], 1);
    person(ctx, 480, 520, { face: 'shock', s: 0.9 });
    const sh = Math.sin(lt * 20) * 3;
    for (let i = 0; i < 5; i++) heroHead(ctx, 120 + i * 180 + sh, 560, { face: 'smile', s: 0.9, hair: ['tuft', 'long', 'cap', 'bun', 'spiky'][i], hairColor: ['#3b2f2a', '#5a3a22', '#203040', '#222', '#4a3020'][i] });
    text(ctx, 'uh... um...', 640, 300, { size: 46, color: '#ffffff' });
    text(ctx, 'haha', 160 + sh, 450, { size: 40, color: '#ffd36b', alpha: pulse(lt, 2) });
    text(ctx, 'haha', 800 - sh, 440, { size: 40, color: '#ffd36b', alpha: 1 - pulse(lt, 2) });
  },
  interview(ctx, lt, v = 0) {
    floor2(ctx);
    desk(ctx, 640, 400, 380, 520);
    personAtDesk(ctx, 640, 400, { face: v === 2 ? 'smile' : v === 1 ? 'sad' : 'neutral', s: 0.85, ...GUEST });
    person(ctx, 230, 520, { face: lt > 1.2 ? 'shock' : 'neutral', s: 0.85, look: 1 });
    const q = ['so... why should we hire you?', 'is that all?', 'haha. next.'][v];
    text(ctx, q, 520, 70, { size: 58, color: '#ffffff' });
    if (lt > 1.2) text(ctx, '...', 230, 150, { size: 60, color: '#ffffff' });
  },
  rejected(ctx, lt) {
    floor2(ctx);
    person(ctx, 330, 520, { face: 'sad', s: 0.9, lookY: 0.6 });
    ctx.save(); ctx.translate(600, 300); ctx.rotate(0.08);
    rr(ctx, -120, -150, 240, 300, 8); fill(ctx, '#f3eee2');
    for (let i = 0; i < 6; i++) { line(ctx, [[-90, -100 + i * 30], [80, -100 + i * 30]]); stroke(ctx, '#9aa1ad', 3); }
    ctx.rotate(-0.25); const p = easeOut(prog(lt, 0.4, 0.8));
    withAlpha(ctx, p, () => { ctx.save(); ctx.scale(2 - p, 2 - p); rr(ctx, -110, 50, 220, 70, 8); stroke(ctx, '#d23b3b', 7); ctx.font = font(48, 'Heavy'); ctx.fillStyle = '#d23b3b'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('REJECTED', 0, 86); ctx.restore(); });
    ctx.restore();
  },
  parents(ctx, lt) {
    floor2(ctx);
    person(ctx, 250, 520, { face: 'sad', shirt: '#7a6a9a', shirtDark: '#5d4f7a', hair: 'bun', hairColor: '#555', s: 0.95, look: 1 });
    person(ctx, 430, 520, { face: 'sad', shirt: '#4a6a8a', shirtDark: '#38526b', hair: 'none', s: 1.0, look: 1 });
    person(ctx, 760, 520, { face: 'sad', s: 0.8, look: -1, lookY: 0.6 });
    text(ctx, '"we expected more."', 340, 60, { size: 44, color: '#ffffff', alpha: prog(lt, 0.8, 1.2) });
  },
  alone(ctx, lt) {
    ctx.fillStyle = '#05070d'; ctx.fillRect(0, 0, 960, 600);
    lightPool(ctx, 480, 180, 300, 'rgba(255,200,120,A)', 0.25);
    line(ctx, [[600, 520], [600, 140], [500, 140]]); stroke(ctx, '#3a4050', 8); circle(ctx, 500, 150, 14); fill(ctx, '#ffd9a0');
    for (let i = 0; i < 60; i++) { const rx = rand(i) * 960, ry = (rand(i * 3) * 600 + lt * 500) % 600; line(ctx, [[rx, ry], [rx - 5, ry + 22]]); stroke(ctx, 'rgba(160,190,230,.4)', 2); }
    floor2(ctx);
    person(ctx, 480, 520, { face: 'sad', s: 0.6, lookY: 0.6 });
  },
};
function floor2(ctx) { line(ctx, [[0, 520], [960, 520]]); stroke(ctx, PAL.lineSoft, 3); }
// bubble: rounded "thought" frame + trailing puffs toward (tx, ty)
function thoughtBubble(ctx, x, y, w, h, appear, tx, ty, fn) {
  if (appear <= 0) return;
  const s = 0.6 + 0.4 * easeOut(appear);
  withAlpha(ctx, Math.min(1, appear * 1.5), () => {
    for (let i = 1; i <= 3; i++) { const p = i / 4; circle(ctx, lerp(x + w / 2, tx, p), lerp(y + h, ty, p), 22 - i * 5); fill(ctx, '#2a1d38'); stroke(ctx, INK, 3); }
    ctx.save(); ctx.translate(x + w / 2, y + h / 2); ctx.scale(s, s); ctx.translate(-w / 2, -h / 2);
    withGlow(ctx, 'rgba(255,60,110,.6)', 30, () => { rr(ctx, 0, 0, w, h, 60); fill(ctx, '#120e1a'); }, 1);
    ctx.save(); rr(ctx, 0, 0, w, h, 60); ctx.clip();
    ctx.fillStyle = '#16121f'; ctx.fillRect(0, 0, w, h);
    ctx.scale(w / 960, h / 600); fn(ctx);
    ctx.restore();
    rr(ctx, 0, 0, w, h, 60); stroke(ctx, INK, 5);
    ctx.restore();
  });
}

// ------------------------------------------------------------------ paper close-up
const ROWS = [
  ["they'll see I'm not good enough.", 'no proof.'],
  ['the wave in 2019.', 'nobody remembers.'],
  ["I'll freeze.", "then I'll pause. and breathe."],
  ['no job. no future.', "one interview isn't my whole life."],
  ['can I fix any of this right now?', 'no. so sleep.'],
];
function paperClose(ctx, lt) {
  ctx.fillStyle = '#17130f'; ctx.fillRect(0, 0, W, H);
  lightPool(ctx, W / 2, H / 2, 1100, 'rgba(255,170,80,A)', 0.25);
  camera(ctx, 1.0 + 0.05 * lt / 16, W / 2, H / 2, () => {
    ctx.save(); ctx.translate(W / 2, 455); ctx.rotate(-0.02);
    ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 40; rr(ctx, -620, -415, 1240, 830, 10); fill(ctx, '#f3eee2'); ctx.restore();
    for (let i = 0; i < 11; i++) { line(ctx, [[-580, -360 + i * 74], [580, -360 + i * 74]]); stroke(ctx, 'rgba(110,140,200,.25)', 2); }
    const ink = (str, x, y, size, col, al = 1) => withAlpha(ctx, al, () => { ctx.font = font(size); ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillStyle = col; ctx.fillText(str, x, y); });
    ROWS.forEach(([q, a], i) => {
      const y = -345 + i * 152, s0 = 1.2 + i * 2.6 + (i === 4 ? 1.6 : 0);
      ink(q, -540, y, 54, '#26303f');
      const p = prog(lt, s0, s0 + 0.45);
      if (p > 0) {
        ctx.save(); ctx.font = font(54); const w = ctx.measureText(q).width; ctx.restore();
        if (i < 4) { line(ctx, [[-550, y + 2], [-550 + (w + 20) * p, y - 4]]); stroke(ctx, '#d23b3b', 6); }
        ink(a, -460, y + 62, i === 4 ? 58 : 50, i === 4 ? '#d26a00' : '#c25400', prog(lt, s0 + 0.4, s0 + 0.8));
      }
    });
    ctx.restore();
  });
}

// ------------------------------------------------------------------ office (next morning)
function office(ctx, t, o = {}) {
  floor(ctx, FY);
  windowFrame(ctx, 1450, 150, 360, 290, { sky: 'day' });
  rr(ctx, 160, 200, 260, 180, 8); fill(ctx, '#1c2330'); stroke(ctx, PAL.line, 3);           // framed picture
  line(ctx, [[180, 360], [250, 260], [300, 320], [340, 280], [400, 360]]); stroke(ctx, '#5d8fc4', 5);
  ctx.beginPath(); ctx.moveTo(1830, FY); ctx.lineTo(1800, FY - 120); ctx.lineTo(1870, FY - 120); ctx.closePath(); fill(ctx, '#7a5a3a'); // plant
  for (let i = 0; i < 6; i++) { ctx.save(); ctx.translate(1835, FY - 120); ctx.rotate(-1.2 + i * 0.45); ctx.beginPath(); ctx.ellipse(0, -60, 16, 60, 0, 0, Math.PI * 2); fill(ctx, '#3f7a4f'); ctx.restore(); }
  lightPool(ctx, 1500, 350, 1400, 'rgba(200,225,255,A)', 0.22);
  personAtDesk(ctx, 1150, 700, { face: o.boss || 'neutral', look: -1, ...GUEST });
  desk(ctx, 1150, 700, 560, FY);
  rr(ctx, 1000, 676, 120, 24, 4); fill(ctx, '#efe8da');
  person(ctx, 640, FY, { face: o.face || 'neutral', look: 1, armOut: o.arm || 0 });
}

// ------------------------------------------------------------------ timeline helpers
// zoom so that (px, py) lands in the centre of the frame
function focus(ctx, z, px, py, fn) { ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(z, z); ctx.translate(-px, -py); fn(); ctx.restore(); }
const shake = (t, a, b, amt) => (t >= a && t < b ? (rand(Math.floor(t * 30)) - 0.5) * amt : 0);
const pick = (t, list) => list.filter(c => t >= c[0]).pop()[1];

// thoughts that fly from the Noise into his sheet (scene 9)
const FLY = [
  { x: 640, y: 230, text: "you'll freeze." }, { x: 1450, y: 260, text: 'remember 2019?' }, { x: 760, y: 470, text: 'no job. no future.' },
  { x: 1400, y: 520, text: "they'll be ashamed." }, { x: 1040, y: 160, text: "you're not good enough." }, { x: 1300, y: 690, text: 'think about it again.' },
  { x: 620, y: 650, text: 'alone. forever.' },
];
const FLY0 = 113.5, FLY_GAP = 1.6;

// ------------------------------------------------------------------ scenes
const SCENES = [
  // 0-6 HOOK — 3:47 AM, the Noise fills the room
  { a: 0, b: 6, noFadeIn: true, draw: (ctx, lt, t) => camera(ctx, 1.05 + 0.08 * lt / 6, 900, 560, () => {
    bedroom(ctx, t, { clock: '3:47', dark: 1, face: 'shock', noise: { x: 1040 + shake(t, 0, 0.6, 40), y: 420 + 14 * Math.sin(t * 2), r: 340, eyes: 18, bigEye: 2.6 } });
  }) },
  // 6-14 the stakes: the sticky note
  { a: 6, b: 14, draw: (ctx, lt, t) => {
    const z = lt < 3 ? 1.0 : 1.9 + 0.06 * (lt - 3) / 5, px = lt < 3 ? 960 : 470, py = lt < 3 ? 540 : 420;
    focus(ctx, z, px, py, () => bedroom(ctx, t, { clock: '3:47', dark: 1, face: 'tired', note: lt > 3 ? 1 : 0.4, noise: { y: 420, r: 340, eyes: 22, bigEye: 2.2 } }));
  } },
  // 14-21 five hours earlier: calm, lamp on, he's ready
  { a: 14, b: 22, draw: (ctx, lt, t) => camera(ctx, 1.0 + 0.04 * lt / 8, 900, 600, () => {
    const off = prog(t, 19.4, 19.5);
    bedroom(ctx, t, { clock: '11:00', lamp: 1 - off, dark: off, face: off ? 'neutral' : 'smile', note: 0.5 - 0.5 * off, lookY: 0 });
  }) },
  // 22-34 one small thought: the door
  { a: 22, b: 34, draw: (ctx, lt, t) => {
    if (lt < 4) camera(ctx, 1.3, 760, 600, () => {
      bedroom(ctx, t, { clock: '11:04', dark: 1, face: lt > 1.5 ? 'neutral' : 'sleep', lookY: -1, look: 0.4 });
      noiseCloud(ctx, 780, lerp(700, 560, easeOut(prog(lt, 0.5, 2))), lerp(4, 40, easeOut(prog(lt, 0.5, 2))), t, { eyes: 0, look: HEAD });
    });
    else if (lt < 8) camera(ctx, 1.35, 300, 600, () => {
      bedroom(ctx, t, { clock: '11:06', dark: 1, hero: 'none' });
      person(ctx, 360, FY, { face: 'tired', look: -1, armOut: lt > 5.2 && lt < 6.4 ? 0.35 : 0 });
      noiseCloud(ctx, 560, 470, 46, t, { eyes: 1, look: [360, 590] });
    });
    else camera(ctx, 1.15, 860, 560, () => {
      bedroom(ctx, t, { clock: '11:09', dark: 1, face: 'tired', look: 0.6 });
      noiseCloud(ctx, 900, 480, lerp(46, 90, easeOut(prog(lt, 8.5, 10))), t, { eyes: 3 });
    });
  } },
  // 34-50 rehearsing the interview, again and again
  { a: 34, b: 50, draw: (ctx, lt, t) => camera(ctx, 1.0 + 0.03 * Math.sin(lt * 0.4), 960, 540, () => {
    const r = lerp(100, 170, prog(lt, 0, 16)), v = lt < 6 ? 0 : lt < 11 ? 1 : 2, s0 = [0, 6, 11][v];
    bedroom(ctx, t, { clock: pick(t, [[34, '11:21'], [40, '11:58'], [45, '12:40']]), dark: 1, face: v === 2 ? 'sad' : 'tired', noise: { x: 1300, y: 360, r, eyes: 6 + v * 4 } });
    thoughtBubble(ctx, 560, 70, 620, 390, prog(lt, s0 + 0.2, s0 + 0.6) * (1 - prog(lt, s0 + 4.6, s0 + 5)), 1300, 360, c => MINI.interview(c, lt - s0, v));
  }) },
  // 50-64 it goes looking for old proof
  { a: 50, b: 64, draw: (ctx, lt, t) => camera(ctx, 1.04 - 0.04 * lt / 14, 960, 540, () => {
    bedroom(ctx, t, { clock: pick(t, [[50, '1:12'], [57, '1:47']]), dark: 1, face: 'sad', noise: { x: 1240, y: 360, r: lerp(200, 250, lt / 14), eyes: 16 } });
    thoughtBubble(ctx, 470, 60, 620, 390, prog(lt, 0.3, 0.7) * (1 - prog(lt, 6.3, 6.8)), 1240, 360, c => MINI.wave(c, lt));
    thoughtBubble(ctx, 470, 60, 620, 390, prog(lt, 7.0, 7.4) * (1 - prog(lt, 13.4, 13.9)), 1240, 360, c => MINI.class(c, lt - 7));
  }) },
  // 64-86 then it writes the future — faster and faster
  { a: 64, b: 86, draw: (ctx, lt, t) => {
    const k = lt < 4.5 ? 0 : lt < 9 ? 1 : lt < 13.5 ? 2 : lt < 18 ? 3 : 4;
    const zoom = 1.0 + 0.05 * k + 0.02 * (lt % 4.5);
    camera(ctx, zoom, 960, 500, () => {
      bedroom(ctx, t, { clock: pick(t, [[64, '2:05'], [72, '2:31'], [78, '2:58'], [82, '3:12'], [83.3, '3:24'], [84.6, '3:39']]), dark: 1, face: 'shock', noise: { x: 1180, y: 380, r: lerp(260, 360, lt / 22), eyes: 20 + k * 4 } });
      const s0 = [0, 4.5, 9, 13.5][Math.min(k, 3)];
      const fn = [c => MINI.interview(c, lt - s0 + 1.3, 1), c => MINI.rejected(c, lt - s0), c => MINI.parents(c, lt - s0), c => MINI.alone(c, lt - s0)][Math.min(k, 3)];
      if (k < 4) thoughtBubble(ctx, 430, 50, 640, 400, prog(lt, s0 + 0.1, s0 + 0.45) * (1 - prog(lt, s0 + 4.0, s0 + 4.4)), 1180, 380, fn);
    });
  } },
  // 86-104 back to 3:47 — the Noise at its biggest
  { a: 86, b: 104, draw: (ctx, lt, t) => {
    const lunge = easeInOut(prog(t, 100.5, 102));
    camera(ctx, 1.0 + 0.1 * lt / 18 + 0.15 * lunge, 760, 700, () => {
      bedroom(ctx, t, { clock: '3:47', dark: 1, face: lt > 14 ? 'shock' : 'tired', dy: 10, noise: { x: 1040 + shake(t, 100.5, 103, 34), y: lerp(380, 520, lunge), r: lerp(420, 470, lt / 18), eyes: 40 } });
    });
    if (t > 103.2) { ctx.fillStyle = `rgba(0,0,0,${prog(t, 103.2, 103.9)})`; ctx.fillRect(0, 0, W, H); }
  } },
  // 104-112 one simple thing: the light, the notebook
  { a: 104, b: 112, draw: (ctx, lt, t) => {
    const on = prog(t, 106, 106.15);
    camera(ctx, lerp(1.6, 1.0, easeInOut(prog(lt, 2.5, 7))), 520, 640, () => {
      bedroom(ctx, t, { clock: '3:48', lamp: on, dark: 1 - on, hero: t < 107.5 ? 'lying' : 'sitting', face: t < 107.5 ? 'tired' : 'determined', noise: { x: 1260, y: 360, r: 380, eyes: 30, mood: 'grin', look: [BED.x + 170, FY - 352] } });
    });
    if (on > 0 && on < 1) { ctx.fillStyle = `rgba(255,220,170,${0.45 * (1 - on)})`; ctx.fillRect(0, 0, W, H); }
  } },
  // 112-130 he writes every thought down; they fly into the sheet; the Noise shrinks
  { a: 112, b: 130, draw: (ctx, lt, t) => {
    const z = 1.08 - 0.06 * lt / 18; let paper;
    const done = FLY.filter((f, i) => t > FLY0 + i * FLY_GAP + 0.8).length;
    camera(ctx, z, 900, 560, () => {
      paper = bedroom(ctx, t, { clock: pick(t, [[112, '3:51'], [121, '4:02']]), lamp: 1, hero: 'sitting', write: true, lines: done, face: 'determined',
        noise: { x: 1240, y: lerp(360, 480, prog(t, 114, 127)), r: lerp(400, 110, easeInOut(prog(t, 114, 127))), eyes: Math.max(0, 30 - done * 5), mood: done >= 5 ? 'sad' : 'grin', look: [BED.x + 330, FY - 185] } });
    });
    const map = p => [900 + (p[0] - 900) * z, 560 + (p[1] - 560) * z];
    FLY.forEach((f, i) => {
      const s0 = FLY0 + i * FLY_GAP, p = easeInOut(prog(t, s0, s0 + 0.8)); if (t < 112.3 || p >= 1) return;
      const pp = map(paper), x = lerp(f.x + Math.sin(t * 2 + i) * 6, pp[0], p), y = lerp(f.y, pp[1], p), s = lerp(46, 10, p);
      const n = Math.floor(f.text.length * prog(t, 112.3 + i * 0.15, 112.8 + i * 0.15));
      ctx.save(); ctx.font = font(s); const w = ctx.measureText(f.text).width; ctx.restore();
      withAlpha(ctx, 1 - p * 0.6, () => { rr(ctx, x - w / 2 - 16, y - s * 0.75, w + 32, s * 1.5, s * 0.5); fill(ctx, 'rgba(12,8,16,.78)'); });
      text(ctx, f.text.slice(0, n), x, y, { size: s, color: INK, glow: 'rgba(255,60,110,.8)', alpha: 1 - p * 0.6 });
    });
  } },
  // 130-146 on paper, they look small
  { a: 130, b: 146, draw: (ctx, lt) => paperClose(ctx, lt) },
  // 146-156 tiny Noise, flick, poof, lamp off, sleep
  { a: 146, b: 156, draw: (ctx, lt, t) => {
    const pf = prog(t, 149.2, 150.4), off = prog(t, 152, 152.1);
    camera(ctx, lt < 6 ? 1.3 : 1.05, lt < 6 ? 760 : 900, lt < 6 ? 560 : 600, () => {
      bedroom(ctx, t, { clock: lt < 6 ? '4:09' : '4:12', lamp: 1 - off, dark: off, hero: lt < 6 ? 'sitting' : 'lying', face: lt < 6 ? (t < 149.2 ? 'neutral' : 'smile') : 'sleep', lines: 7, flick: t > 148.8 && t < 149.6 ? 1 : 0 });
      if (t < 149.2) noiseCloud(ctx, 1000, 430 + Math.sin(t * 3) * 8, 60, t, { eyes: 0, mood: 'sad', look: [BED.x + 170, FY - 352] });
      noisePoof(ctx, 1000, 430, pf);
      if (lt > 6.5) { const zt = (t * 0.6) % 1; text(ctx, 'z', 820 + zt * 40, 560 - zt * 80, { size: 54, alpha: Math.sin(zt * Math.PI), color: '#cfd5df' }); }
    });
  } },
  // 156-162 next morning: alarm, dawn
  { a: 156, b: 162, draw: (ctx, lt, t) => camera(ctx, 1.0 + 0.05 * lt / 6, 900, 560, () => {
    bedroom(ctx, t, { clock: '7:00', ring: lt < 2.2, sky: 'dawn', hero: lt < 2.2 ? 'lying' : 'sitting', face: lt < 2.2 ? 'sleep' : 'smile', lines: 7, note: 0.6 });
    lightPool(ctx, 1415, 280, 900, 'rgba(255,190,120,A)', 0.18);
  }) },
  // 162-174 the interview — the Noise shows up again; he flicks it
  { a: 162, b: 174, draw: (ctx, lt, t) => camera(ctx, lt < 6 ? 1.25 : 1.0, lt < 6 ? 760 : 960, lt < 6 ? 480 : 540, () => {
    const flick = t > 165.6 && t < 166.3;
    office(ctx, t, { face: t < 165.6 ? 'neutral' : 'smile', arm: flick ? 0.9 : 0, boss: t > 170.5 ? 'smile' : 'neutral' });
    if (t > 162.8 && t < 166.1) noiseCloud(ctx, 760, 330 + Math.sin(t * 3) * 6, lerp(4, 38, easeOut(prog(t, 162.8, 163.6))), t, { eyes: 0, look: [640, 590] });
    noisePoof(ctx, 760, 330, prog(t, 166.1, 167.2));
  }) },
  // 174-182 end card
  { a: 174, b: 182, draw: (ctx, lt) => {
    ctx.fillStyle = '#07080c'; ctx.fillRect(0, 0, W, H);
    lightPool(ctx, W / 2, 420, 700, 'rgba(255,170,80,A)', 0.18);
    text(ctx, "THOUGHTS AREN'T FACTS.", W / 2, 330, { size: 110, family: 'Heavy', alpha: prog(lt, 0.1, 0.6) });
    text(ctx, 'write them down.', W / 2, 480, { size: 120, family: 'Brush', color: '#ff9a3c', glow: 'rgba(255,120,40,.6)', alpha: prog(lt, 0.9, 1.5) });
    text(ctx, 'If this was you at 3 AM, subscribe.', W / 2, 700, { size: 54, alpha: fade(lt, 2.0, 8, 0.4, 0.6) });
    text(ctx, "You're not alone in the noise.", W / 2, 780, { size: 54, color: PAL.amber, alpha: fade(lt, 3.2, 8, 0.4, 0.6) });
  } },
];

// ------------------------------------------------------------------ captions
const W_ = (a, b, text, x, y) => ({ kind: 'whisper', a, b, text, x, y, color: INK });
const CAPS = [
  // hook
  { kind: 'label', a: 0.1, b: 6, text: '3:47 AM' },
  { kind: 'sub', a: 0.15, b: 2.9, text: "It's 3:47 AM. He's still thinking." },
  W_(1.2, 5.8, "you're going to ruin tomorrow.", 1040, 70),
  { kind: 'sub', a: 3.1, b: 5.9, text: 'He has been "thinking" for 5 hours.' },
  { kind: 'sub', a: 6.3, b: 8.9, text: 'In 5 hours: the biggest interview of his life.' },
  { kind: 'sub', a: 9.2, b: 11.6, text: 'And he still hasn\'t slept.' },
  { kind: 'sub', a: 11.8, b: 13.9, text: 'How did one night get this loud?' },
  // 11 PM
  { kind: 'label', a: 14.1, b: 22, text: '11:00 PM · FIVE HOURS EARLIER' },
  { kind: 'sub', a: 14.4, b: 17.2, text: 'Five hours earlier, he felt ready.' },
  { kind: 'sub', a: 17.4, b: 19.3, text: 'Shirt ironed. Alarm set.' },
  // the door
  { kind: 'sub', a: 22.6, b: 25.6, text: 'It started with one small thought.' },
  W_(23.6, 26.0, 'did you lock the door?', 780, 470),
  { kind: 'sub', a: 26.4, b: 29.8, text: 'He checked. It was locked.' },
  W_(30.4, 33.8, 'check again?', 900, 330),
  { kind: 'sub', a: 30.8, b: 33.8, text: 'The thought didn\'t care.' },
  // rehearsal
  { kind: 'sub', a: 34.5, b: 38.8, text: 'He started rehearsing the interview.' },
  { kind: 'sub', a: 40.4, b: 43.8, text: 'Again.' },
  W_(41.0, 44.6, 'what if they ask something you don\'t know?', 1300, 600),
  { kind: 'sub', a: 45.4, b: 49.6, text: 'And again. Each time, it went worse.' },
  // old proof
  { kind: 'label', a: 50.0, b: 64, text: '1:12 AM' },
  { kind: 'sub', a: 50.4, b: 53.6, text: 'Then it went looking for old proof.' },
  W_(51.0, 56.0, 'remember this?', 1240, 660),
  { kind: 'sub', a: 53.9, b: 56.6, text: 'A wave nobody waved back to. In 2019.' },
  { kind: 'sub', a: 57.4, b: 60.4, text: 'A presentation from school.' },
  W_(58.2, 63.0, 'you always choke.', 1240, 660),
  { kind: 'sub', a: 60.8, b: 63.6, text: 'Things nobody else remembered.' },
  // the future
  { kind: 'label', a: 64.0, b: 86, text: '2:05 AM' },
  { kind: 'sub', a: 64.4, b: 68.2, text: 'Then it started writing the future.' },
  W_(65.0, 68.4, "you'll freeze.", 1690, 560),
  W_(69.0, 72.8, 'no job.', 1690, 560),
  { kind: 'sub', a: 69.2, b: 72.8, text: 'Each thought felt more real than the last.' },
  W_(73.4, 77.2, "they'll be ashamed of you.", 1690, 560),
  { kind: 'sub', a: 73.6, b: 77.2, text: 'None of it had happened.' },
  W_(77.8, 81.6, 'alone. forever.', 1690, 560),
  { kind: 'sub', a: 78.0, b: 81.6, text: 'But his body believed all of it.' },
  { kind: 'sub', a: 82.0, b: 85.8, text: '5 hours left to sleep. Then 4. Then...' },
  // 3:47 again
  { kind: 'label', a: 86.0, b: 104, text: '3:47 AM' },
  { kind: 'sub', a: 86.4, b: 89.6, text: 'Back to 3:47.' },
  { kind: 'sub', a: 89.9, b: 93.8, text: 'Exhausted from a day that hadn\'t even happened.' },
  W_(94.2, 99.0, "just keep thinking. you'll figure it out.", 1040, 70),
  { kind: 'sub', a: 94.4, b: 97.2, text: 'It felt like solving.' },
  { kind: 'sub', a: 97.5, b: 100.3, text: 'It was just spinning.' },
  // the light
  { kind: 'sub', a: 104.4, b: 107.4, text: 'Then he did one simple thing.' },
  { kind: 'sub', a: 107.8, b: 111.6, text: 'He turned on the light. And picked up a pen.' },
  // writing
  { kind: 'sub', a: 112.4, b: 116.6, text: 'He wrote every thought down. Exactly as it sounded.' },
  { kind: 'sub', a: 117.6, b: 121.4, text: 'Out of his head. Onto paper.' },
  { kind: 'sub', a: 122.6, b: 126.4, text: 'And something strange happened.' },
  { kind: 'sub', a: 126.8, b: 129.8, text: 'The Noise got quieter.' },
  // paper
  { kind: 'sub', a: 130.4, b: 133.6, text: 'On paper, they looked... small.' },
  { kind: 'sub', a: 134.2, b: 137.0, text: 'Some weren\'t even true.' },
  { kind: 'sub', a: 137.2, b: 140.0, text: 'Some he couldn\'t fix tonight anyway.' },
  { kind: 'sub', a: 140.3, b: 143.0, text: 'So he asked one last question.' },
  // flick + sleep
  { kind: 'sub', a: 146.4, b: 149.0, text: "Thoughts aren't facts." },
  { kind: 'sub', a: 152.6, b: 155.8, text: 'He slept 3 hours. It was enough.' },
  // morning
  { kind: 'label', a: 156.0, b: 162, text: 'NEXT MORNING · 7:00 AM' },
  { kind: 'sub', a: 156.3, b: 158.8, text: 'Next morning.' },
  { kind: 'sub', a: 159.0, b: 161.8, text: "He wasn't fearless. He was rested." },
  // interview
  { kind: 'label', a: 162.0, b: 174, text: '9:00 AM' },
  { kind: 'sub', a: 162.4, b: 165.4, text: 'The Noise showed up again.' },
  W_(163.2, 165.8, 'what if...', 760, 230),
  { kind: 'sub', a: 166.4, b: 168.4, text: 'It always will.' },
  { kind: 'sub', a: 168.6, b: 173.6, text: 'But now he knew what it was.' },
  { kind: 'say', a: 170.6, b: 173.8, text: 'Welcome to the team.', x: 1150, y: 320 },
];

// title burned over the dark room at 0:21 (≤ 1 s, CLAUDE.md rule 4)
function titleBurn(ctx, t) {
  const a = fade(t, 20.9, 22.0, 0.1, 0.25); if (a <= 0) return;
  text(ctx, "THOUGHTS AREN'T FACTS.", W / 2, H / 2 - 40, { size: 120, family: 'Heavy', alpha: a });
}

FILM.render = function (ctx, t) {
  ctx.fillStyle = PAL.bg; ctx.fillRect(0, 0, W, H);
  playScenes(ctx, t, SCENES, 0.2);
  titleBurn(ctx, t);
  captions(ctx, t, CAPS);
  vignette(ctx, 0.7);
};

// ------------------------------------------------------------------ sound design
FILM.audio = {
  bpm: 78, seed: 33,
  music: [
    { a: 0, b: 14, mode: 'muffled' },
    { a: 14, b: 20.9, mode: 'calm' },
    { a: 20.9, b: 22, mode: 'silent', stop: 'hard' },
    { a: 22, b: 50, mode: 'muffled' },
    { a: 50, b: 86, mode: 'full' },
    { a: 86, b: 103.2, mode: 'muffled' },
    { a: 103.2, b: 106, mode: 'silent', stop: 'tape' },
    { a: 106, b: 156, mode: 'calm' },
    { a: 156, b: 174, mode: 'full' },
    { a: 174, b: 182, mode: 'calm' },
  ],
  sfx: [
    // hook
    { t: 0.0, kind: 'impact' }, { t: 0.0, kind: 'drone', dur: 14 }, { t: 0.3, kind: 'heartbeat', dur: 5.6 }, { t: 1.2, kind: 'whoosh', dur: 0.5 },
    { t: 9.0, kind: 'impact', gain: 0.4 }, { t: 12.6, kind: 'riser', dur: 1.4 }, { t: 14.0, kind: 'whoosh', dur: 0.6 },
    // 11 PM
    { t: 19.4, kind: 'tick' }, { t: 20.9, kind: 'impact' }, { t: 20.9, kind: 'ring', dur: 1.1 },
    // door
    { t: 22.6, kind: 'drone', dur: 11.4, gain: 0.5 }, { t: 23.6, kind: 'whoosh', dur: 0.4, gain: 0.6 }, { t: 26.0, kind: 'whoosh', dur: 0.5 },
    { t: 27.3, kind: 'door', gain: 0.6 }, { t: 28.4, kind: 'tick' }, { t: 30.0, kind: 'whoosh', dur: 0.5 }, { t: 30.4, kind: 'whoosh', dur: 0.4, gain: 0.6 },
    // rehearsal
    { t: 34.2, kind: 'whoosh', dur: 0.5 }, { t: 40.2, kind: 'whoosh', dur: 0.5 }, { t: 45.2, kind: 'whoosh', dur: 0.5 },
    { t: 40.0, kind: 'tick' }, { t: 45.0, kind: 'tick' }, { t: 47.0, kind: 'crowd', dur: 2.6, gain: 0.4 }, { t: 48.6, kind: 'riser', dur: 1.4 },
    // old proof
    { t: 50.0, kind: 'impact', gain: 0.7 }, { t: 50.3, kind: 'whoosh', dur: 0.5 }, { t: 57.0, kind: 'whoosh', dur: 0.5 }, { t: 57.0, kind: 'tick' },
    { t: 57.6, kind: 'crowd', dur: 5.8, gain: 0.45 },
    // future
    { t: 64.0, kind: 'impact', gain: 0.8 }, { t: 64.1, kind: 'whoosh', dur: 0.5 }, { t: 68.6, kind: 'whoosh', dur: 0.5 }, { t: 68.9, kind: 'impact', gain: 0.5 },
    { t: 73.1, kind: 'whoosh', dur: 0.5 }, { t: 77.6, kind: 'whoosh', dur: 0.5 }, { t: 72, kind: 'heartbeat', dur: 14 },
    { t: 82.0, kind: 'tick' }, { t: 83.3, kind: 'tick' }, { t: 84.6, kind: 'tick' }, { t: 84.4, kind: 'riser', dur: 1.6 },
    // 3:47 again
    { t: 86.0, kind: 'impact' }, { t: 86.0, kind: 'drone', dur: 17.2 }, { t: 88, kind: 'heartbeat', dur: 18 },
    { t: 99.0, kind: 'riser', dur: 1.5 }, { t: 100.5, kind: 'impact' }, { t: 100.5, kind: 'ring', dur: 2.7 },
    // light
    { t: 106.0, kind: 'tick', gain: 1.0 }, { t: 106.0, kind: 'impact', gain: 0.4 }, { t: 109.5, kind: 'scribble', dur: 1.2 },
    // writing
    { t: 112.4, kind: 'scribble', dur: 16.5, gain: 0.6 }, ...FLY.map((f, i) => ({ t: FLY0 + i * FLY_GAP + 0.75, kind: 'poof', gain: 0.35 })),
    // paper
    { t: 130.0, kind: 'whoosh', dur: 0.5 }, ...ROWS.map((r, i) => ({ t: 131.2 + i * 2.6 + (i === 4 ? 1.6 : 0), kind: 'scribble', dur: 0.45 })),
    // flick
    { t: 149.2, kind: 'poof' }, { t: 149.2, kind: 'impact', gain: 0.4 }, { t: 152.0, kind: 'tick', gain: 0.6 },
    // morning + interview
    { t: 156.2, kind: 'alarm', dur: 2.0 }, { t: 158.2, kind: 'tick' }, { t: 162.0, kind: 'door', gain: 0.4 },
    { t: 163.2, kind: 'whoosh', dur: 0.4, gain: 0.6 }, { t: 166.1, kind: 'poof' }, { t: 170.6, kind: 'bell', gain: 0.4 },
    { t: 174.1, kind: 'bell', gain: 0.6 },
  ],
};
