// @include engine/short.js
// SHORT #3 — "3 AM." (Overthinking). Native 9:16, 35 s, original villain: THE NOISE —
// a scribble storm-cloud full of eyes that grows with every thought. Hook-first (CLAUDE.md).
const FILM = { fps: 30, duration: 35, width: 1080, height: 1920 };

const FLOOR = 1330, BX = 90, BW = 640;
const INK = '#ff8fa8';                       // the Noise's voice colour

// ---------------------------------------------------------------- THE NOISE
// r = size, mood: 'grin' | 'sad', eyes = number of extra eyes, look = [x, y] it stares at
function noiseCloud(ctx, cx, cy, r, t, { mood = 'grin', eyes = 8, look = [BX + 140, FLOOR - 175], appear = 1 } = {}) {
  if (appear <= 0 || r <= 2) return;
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
    const list = [[-0.3, -0.18, 1.6], [0.3, -0.18, 1.6]];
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
    withAlpha(ctx, 1 - p, () => { circle(ctx, cx + Math.cos(a) * d, cy + Math.sin(a) * d - 80 * p, 10 * (1 - p) + 3); fill(ctx, i % 3 ? '#3a2850' : INK); });
  }
}

// ---------------------------------------------------------------- set
function lamp(ctx, x, floorY, on) {
  const top = floorY - 170;
  if (on > 0) lightPool(ctx, x, top - 120, 900, 'rgba(255,170,80,A)', 0.32 * on);
  rr(ctx, x - 34, top - 14, 68, 14, 6); fill(ctx, '#2a2f3a');
  line(ctx, [[x, top - 14], [x, top - 110]]); stroke(ctx, PAL.line, 6);
  ctx.beginPath(); ctx.moveTo(x - 36, top - 110); ctx.lineTo(x + 36, top - 110); ctx.lineTo(x + 22, top - 170); ctx.lineTo(x - 22, top - 170); ctx.closePath();
  fill(ctx, on > 0 ? `rgba(255,${180 + 40 * on},${110 + 60 * on},1)` : '#3a3f4a'); stroke(ctx, PAL.line, 3);
}
function room(ctx, t, { clock = '3:00', lampOn = 0 } = {}) {
  ctx.fillStyle = PAL.bg; ctx.fillRect(0, 380, SW, 1100);
  windowFrame(ctx, 110, 470, 300, 260);
  floor(ctx, FLOOR);
  nightstand(ctx, 780, FLOOR, 260, 170);
  digitalClock(ctx, 795, FLOOR - 226, clock, { color: lampOn > 0 ? PAL.amber : '#ff6a6a' });
  lamp(ctx, 990, FLOOR, lampOn);
}
function lyingHero(ctx, face, { blink = false, dy = 0 } = {}) {
  bedBack(ctx, BX, FLOOR, BW);
  heroHead(ctx, BX + 140, FLOOR - 175 + dy, { face, blink, rot: -0.12, look: 0.5, lookY: -0.6 });
  blanket(ctx, BX, FLOOR, BW);
}
// Sitting up in bed, writing on a sheet in his lap. lines = how many lines are written.
function sittingHero(ctx, t, { face = 'determined', write = true, lines = 0 } = {}) {
  bedBack(ctx, BX, FLOOR, BW);
  const cx = BX + 170;
  rr(ctx, cx - 58, FLOOR - 300, 116, 190, 46); fill(ctx, PAL.hoodie);
  heroHead(ctx, cx, FLOOR - 352, { face, lookY: write ? 1 : 0, look: write ? 0.7 : 0 });
  blanket(ctx, BX, FLOOR, BW);
  const px = BX + 330, py = FLOOR - 185;
  ctx.save(); ctx.translate(px, py); ctx.rotate(-0.12);
  rr(ctx, -80, -52, 160, 104, 6); fill(ctx, '#f3eee2');
  for (let i = 0; i < Math.min(lines, 7); i++) { line(ctx, [[-64, -38 + i * 13], [-64 + 70 + 50 * rand(i * 3.3), -38 + i * 13]]); stroke(ctx, '#38404f', 3); }
  ctx.restore();
  line(ctx, [[cx - 40, FLOOR - 270], [px - 80, py + 20]]); stroke(ctx, PAL.hoodie, 28);
  circle(ctx, px - 76, py + 20, 14); fill(ctx, PAL.skin);
  const hx = px + 10 + (write ? Math.sin(t * 9) * 26 : 0), hy = py - 6 + (write ? Math.cos(t * 13) * 6 : 0);
  line(ctx, [[cx + 40, FLOOR - 270], [hx, hy]]); stroke(ctx, PAL.hoodie, 28);
  circle(ctx, hx, hy, 14); fill(ctx, PAL.skin);
  line(ctx, [[hx, hy], [hx - 8, hy + 28]]); stroke(ctx, PAL.amber, 6);
  return [px, py];
}

// The thoughts: shown near the cloud, later sucked into the paper.
const THOUGHTS = [
  { a: 4.2,  x: 330, y: 560,  text: 'what if they hate you?' },
  { a: 5.4,  x: 680, y: 1000, text: 'remember what you said in 2019?' },
  { a: 6.6,  x: 760, y: 560,  text: "you're behind." },
  { a: 7.8,  x: 330, y: 930,  text: 'what if you fail?' },
  { a: 9.6,  x: 560, y: 470,  text: 'everyone else has it figured out.' },
  { a: 11.0, x: 300, y: 760,  text: 'too late now.' },
  { a: 12.4, x: 780, y: 800,  text: 'think about it again.' },
];
const SUCK0 = 17.0, SUCK_GAP = 0.6;
function drawThoughts(ctx, t, paper, map = p => p) {
  THOUGHTS.forEach((th, i) => {
    if (t < th.a) return;
    const n = Math.floor(th.text.length * prog(t, th.a, th.a + 0.5));
    let x = th.x + Math.sin(t * 2 + i) * 6, y = th.y + Math.cos(t * 1.6 + i) * 5, s = 44, al = 1;
    ctx.save(); ctx.font = font(44); const w0 = ctx.measureText(th.text).width; ctx.restore();
    x = clamp(x, w0 / 2 + 30, SW - w0 / 2 - 30);
    if (paper) {
      const s0 = SUCK0 + i * SUCK_GAP, p = easeInOut(prog(t, s0, s0 + 0.7));
      if (p >= 1) return;
      const pp = map(paper); x = lerp(x, pp[0], p); y = lerp(y, pp[1], p); s = lerp(44, 10, p); al = 1 - p * 0.6;
    }
    ctx.save(); ctx.font = font(s); const w = ctx.measureText(th.text).width; ctx.restore();
    withAlpha(ctx, al, () => { rr(ctx, x - w / 2 - 16, y - s * 0.75, w + 32, s * 1.5, s * 0.5); fill(ctx, 'rgba(12,8,16,.78)'); });
    text(ctx, th.text.slice(0, n), x, y, { size: s, color: INK, glow: 'rgba(255,60,110,.8)', alpha: al });
  });
}

// ---------------------------------------------------------------- scenes (all inside the 9:16 frame)
const CLOCKS = [[0, '3:00'], [9.0, '3:12'], [10.6, '3:48'], [12.2, '4:26']];
const clockAt = t => CLOCKS.filter(c => t >= c[0]).pop()[1];
const shake = (t, a, b, amt) => (t >= a && t < b ? (rand(Math.floor(t * 30)) - 0.5) * amt : 0);

const SCENES3 = [
  // 0-4 HOOK: the Noise already fills the room, pressing down on him
  { a: 0, b: 4, noFadeIn: true, draw: (ctx, lt, t) => camera(ctx, 1.0 + 0.06 * lt / 4, 540, 950, () => {
    room(ctx, t, { clock: '3:00' });
    noiseCloud(ctx, 540 + shake(t, 0, 0.5, 30), 790 + 20 * Math.sin(t * 2), 330, t, { eyes: 10 });
    lyingHero(ctx, 'shock');
  }) },
  // 4-9 thoughts pour out
  { a: 4, b: 9, draw: (ctx, lt, t) => camera(ctx, 1.08 - 0.05 * lt / 5, 540, 900, () => {
    room(ctx, t, { clock: '3:00' });
    noiseCloud(ctx, 540, 790, 330 + lt * 6, t, { eyes: 10 + Math.floor(lt * 2) });
    lyingHero(ctx, 'sad', { blink: (t % 3) < 0.12 });
  }) || drawThoughts(ctx, t) },
  // 9-14 hours pass: clock cuts (zoom on clock / wide), the cloud keeps growing
  { a: 9, b: 14, draw: (ctx, lt, t) => {
    const close = Math.floor(lt / 0.8) % 2 === 1;
    camera(ctx, close ? 1.35 : 1.0, close ? 870 : 540, close ? 1120 : 900, () => {
      room(ctx, t, { clock: clockAt(t) });
      noiseCloud(ctx, 540, 780 + lt * 8, 370 + lt * 10, t, { eyes: 20 + Math.floor(lt * 3) });
      lyingHero(ctx, 'tired', { dy: 6 });
    });
    drawThoughts(ctx, t);
  } },
  // 14-16.5 it lunges down... click — the lamp comes on
  { a: 14, b: 16.5, draw: (ctx, lt, t) => {
    const on = prog(t, 15.6, 15.75);
    camera(ctx, 1.0 + 0.12 * easeInOut(prog(lt, 0, 1.6)), 300, 1150, () => {
      room(ctx, t, { clock: '4:31', lampOn: on });
      if (on < 1) noiseCloud(ctx, 540 + shake(t, 14, 15.6, 22), lerp(830, 960, easeInOut(prog(lt, 0, 1.6))), 440, t, { eyes: 36 });
      else noiseCloud(ctx, 560, 760, 330, t, { eyes: 30, mood: 'grin' });
      if (on < 1) lyingHero(ctx, 'shock', { dy: 8 }); else sittingHero(ctx, t, { face: 'determined', write: false });
    });
    if (on > 0 && on < 1) { ctx.fillStyle = `rgba(255,220,170,${0.5 * (1 - on)})`; ctx.fillRect(0, 380, SW, 1100); }
  } },
  // 16.5-22 he writes every thought down — they fly into the paper, the Noise shrinks
  { a: 16.5, b: 22, draw: (ctx, lt, t) => { let paper; const z = 1.12 - 0.08 * lt / 5.5; camera(ctx, z, 420, 1050, () => {
    room(ctx, t, { clock: '4:33', lampOn: 1 });
    const done = THOUGHTS.filter((th, i) => t > SUCK0 + i * SUCK_GAP + 0.7).length;
    const r = lerp(330, 120, easeInOut(prog(t, 17, 21.5)));
    noiseCloud(ctx, 600, lerp(760, 820, prog(t, 17, 21.5)), r, t, { eyes: Math.max(2, 30 - done * 4), mood: done >= 5 ? 'sad' : 'grin', look: [BX + 330, FLOOR - 185] });
    paper = sittingHero(ctx, t, { face: 'determined', write: true, lines: done });
  }); drawThoughts(ctx, t, paper, p => [420 + (p[0] - 420) * z, 1050 + (p[1] - 1050) * z]); } },
  // 22-26 close-up: on paper they look small. Each gets crossed out with a reply.
  { a: 22, b: 26, draw: (ctx, lt, t) => {
    ctx.fillStyle = '#17130f'; ctx.fillRect(0, 380, SW, 1100);
    lightPool(ctx, 540, 900, 800, 'rgba(255,170,80,A)', 0.25);
    camera(ctx, 1.0 + 0.04 * lt / 4, 540, 920, () => {
      ctx.save(); ctx.translate(540, 920); ctx.rotate(-0.03);
      ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 40; rr(ctx, -440, -400, 880, 800, 10); fill(ctx, '#f3eee2'); ctx.restore();
      for (let i = 0; i < 10; i++) { line(ctx, [[-400, -330 + i * 74], [400, -330 + i * 74]]); stroke(ctx, 'rgba(110,140,200,.25)', 2); }
      const rows = [["what if they hate me?", 'no proof.'], ['what I said in 2019', 'nobody remembers.'], ["I'm behind.", 'behind who?'], ['what if I fail?', 'then I learn.']];
      rows.forEach(([q, a], i) => {
        const y = -300 + i * 160;
        const ink = (str, x, yy, size, col, al = 1) => withAlpha(ctx, al, () => { ctx.font = font(size); ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillStyle = col; ctx.fillText(str, x, yy); });
        ink(q, -380, y, 58, '#26303f');
        const p = prog(t, 22.6 + i * 0.75, 22.95 + i * 0.75);
        if (p > 0) {
          ctx.save(); ctx.font = font(58); const w = ctx.measureText(q).width; ctx.restore();
          line(ctx, [[-390, y + 2], [-390 + (w + 20) * p, y - 4]]); stroke(ctx, '#d23b3b', 6);
          ink(a, -300, y + 66, 54, '#c25400', prog(t, 22.9 + i * 0.75, 23.2 + i * 0.75));
        }
      });
      ctx.restore();
    });
  } },
  // 26-29 the Noise is tiny now. He flicks it. Poof.
  { a: 26, b: 29, draw: (ctx, lt, t) => camera(ctx, 1.25, 380, 1050, () => {
    room(ctx, t, { clock: '4:39', lampOn: 1 });
    const pf = prog(t, 27.3, 28.5);
    if (t < 27.3) noiseCloud(ctx, 400, 880 + Math.sin(t * 3) * 8, 60, t, { eyes: 0, mood: 'sad', look: [BX + 170, FLOOR - 352] });
    noisePoof(ctx, 400, 880, pf);
    sittingHero(ctx, t, { face: t < 27.3 ? 'neutral' : 'smile', write: false, lines: 7 });
    if (t > 27.0 && t < 27.5) { line(ctx, [[BX + 210, FLOOR - 270], [380, 900]]); stroke(ctx, PAL.hoodie, 28); circle(ctx, 380, 900, 14); fill(ctx, PAL.skin); }
  }) },
  // 29-31 lamp off, he sleeps
  { a: 29, b: 31, draw: (ctx, lt, t) => camera(ctx, 1.0 + 0.05 * lt / 2, 400, 1100, () => {
    room(ctx, t, { clock: '4:41', lampOn: 0 });
    lyingHero(ctx, 'sleep');
    const zt = (t * 0.6) % 1;
    text(ctx, 'z', 330 + zt * 40, 1080 - zt * 80, { size: 50, alpha: Math.sin(zt * Math.PI), color: '#cfd5df' });
  }) },
];

function endCard3(ctx, lt) {
  bigWord(ctx, 'THOUGHTS', SW / 2, 720, 110, '#ffffff', prog(lt, 0.1, 0.4));
  bigWord(ctx, "AREN'T FACTS.", SW / 2, 850, 120, PAL.amber, prog(lt, 0.3, 0.6));
  text(ctx, 'Tonight: write them down.', SW / 2, 1040, { size: 62, alpha: prog(lt, 0.9, 1.3) });
  text(ctx, 'Follow for more tiny wars.', SW / 2, 1130, { size: 52, color: PAL.amber, alpha: prog(lt, 1.6, 2.0) });
  text(ctx, 'TINY WARS', SW / 2, 1260, { size: 44, family: 'Heavy', color: '#9aa1ad', alpha: prog(lt, 1.8, 2.2), spacing: 6 });
}

const CAPS3 = [
  { a: 0.15, b: 3.9, text: "It's 3 AM. Your brain is still talking." },
  { a: 4.3, b: 6.8, text: 'Every thought brought a friend.' },
  { a: 7.0, b: 8.9, text: 'And every friend got louder.' },
  { a: 9.2, b: 11.4, text: "He wasn't solving anything." },
  { a: 11.6, b: 13.9, text: 'He was just losing sleep.' },
  { a: 14.2, b: 16.3, text: 'Then he tried something simple.' },
  { a: 16.8, b: 19.2, text: 'He wrote every thought down.' },
  { a: 19.4, b: 21.9, text: 'Out of his head. Onto paper.' },
  { a: 22.2, b: 24.4, text: 'On paper, they looked... small.' },
  { a: 24.6, b: 25.9, text: 'None of them were happening.' },
  { a: 26.2, b: 28.8, text: "Thoughts aren't facts.", color: PAL.amber },
  { a: 29.2, b: 30.9, text: 'He slept.' },
];
const TOP3 = t => t < 9 ? [["IT'S 3 AM."], ["YOUR BRAIN WON'T STOP.", '#ff4d4d']]
  : t < 16.5 ? [['IT FEELS LIKE THINKING.'], ["IT'S NOT.", '#ff4d4d']]
  : t < 29 ? [['TRY THIS'], ['TONIGHT.', PAL.amber]] : null;

FILM.render = function (ctx, t) {
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, SW, SH);
  ctx.save(); ctx.beginPath(); ctx.rect(0, 380, SW, 1100); ctx.clip();
  playScenes(ctx, t, SCENES3, 0.15);
  ctx.restore();
  for (const [y0, y1] of [[380, 500], [1480, 1360]]) {
    const g = ctx.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, 'rgba(0,0,0,1)'); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.fillRect(0, Math.min(y0, y1), SW, 120);
  }
  if (t >= 31) endCard3(ctx, t - 31);
  const top = TOP3(t);
  if (top) top.forEach(([s, col, size], i) => bigWord(ctx, s, SW / 2, 200 + i * 115, size || (i ? 110 : 96), col || '#ffffff'));
  for (const c of CAPS3) { const al = fade(t, c.a, c.b, 0.2, 0.25); if (al > 0) shortSub(ctx, c.text, 1580, al, c.color); }
};

// ---------------------------------------------------------------- sound
FILM.audio = {
  bpm: 80, seed: 31,
  music: [
    { a: 0, b: 9, mode: 'muffled' },
    { a: 9, b: 14.8, mode: 'full' },
    { a: 14.8, b: 16.5, mode: 'silent', stop: 'hard' },
    { a: 16.5, b: 26, mode: 'calm' },
    { a: 26, b: 29, mode: 'full' },
    { a: 29, b: 35, mode: 'calm' },
  ],
  sfx: [
    { t: 0.0, kind: 'impact' }, { t: 0.0, kind: 'drone', dur: 9 }, { t: 0.3, kind: 'heartbeat', dur: 3.6 },
    ...THOUGHTS.map(th => ({ t: th.a, kind: 'whoosh', dur: 0.4, gain: 0.6 })),
    { t: 9.0, kind: 'tick' }, { t: 10.6, kind: 'tick' }, { t: 12.2, kind: 'tick' },
    { t: 13.4, kind: 'riser', dur: 1.4 }, { t: 14.0, kind: 'drone', dur: 1.7, gain: 0.8 }, { t: 14.4, kind: 'heartbeat', dur: 1.2 },
    { t: 15.6, kind: 'tick', gain: 1.0 }, { t: 15.6, kind: 'impact', gain: 0.5 },
    { t: 16.6, kind: 'scribble', dur: 5.2 },
    ...THOUGHTS.map((th, i) => ({ t: SUCK0 + i * SUCK_GAP + 0.6, kind: 'poof', gain: 0.35 })),
    { t: 22.0, kind: 'whoosh', dur: 0.4 },
    { t: 22.6, kind: 'scribble', dur: 0.4 }, { t: 23.35, kind: 'scribble', dur: 0.4 }, { t: 24.1, kind: 'scribble', dur: 0.4 }, { t: 24.85, kind: 'scribble', dur: 0.4 },
    { t: 27.3, kind: 'poof' }, { t: 27.3, kind: 'impact', gain: 0.4 },
    { t: 29.0, kind: 'tick', gain: 0.6 },
    { t: 31.1, kind: 'bell', gain: 0.6 },
  ],
};
