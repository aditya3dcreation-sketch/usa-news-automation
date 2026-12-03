// JANUARY WON'T SAVE YOU — Tiny Wars film #2 (3:00).
// Villain: "Tomorrow" — a soft pillow-monster that always says "start Monday".
// Hook-first (see CLAUDE.md): 0:00 the same resolution list from 3 years flies past fireworks.

const FILM = { fps: 30, duration: 180 };

const LIST = ['Gym every day', 'Read 20 pages', 'Wake up at 6', 'Less phone'];
const CROSSED = LIST.map(() => 'cross');
const TICKED = LIST.map(() => 'tick');
const SAY_C = '#c8b4ff'; // Tomorrow's whisper colour (lavender)

function clock12(min) { // minutes since midnight -> "11:58"
  const h = Math.floor(min / 60) % 12 || 12, m = Math.floor(min % 60);
  return `${h}:${String(m).padStart(2, '0')}`;
}

// ------------------------------------------------------------------ sets
// Night sky + skyline (used for the hook and in the window).
function skyline(ctx, x, y, w, h, t, fw = 1) {
  const g = ctx.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, '#070a1a'); g.addColorStop(1, '#1d1636');
  ctx.fillStyle = g; ctx.fillRect(x, y, w, h);
  for (let i = 0; i < 40; i++) { circle(ctx, x + rand(i * 4.1) * w, y + rand(i * 2.9) * h * 0.6, 1.5 + rand(i) * 1.5); fill(ctx, 'rgba(255,255,255,.5)'); }
  if (fw > 0) fireworks(ctx, t, { x, y, w, h: h * 0.75, period: 0.75, scale: w / 1920 * 1.6, intensity: fw });
  // buildings
  let bx = x;
  for (let i = 0; bx < x + w; i++) {
    const bw = w * (0.05 + 0.06 * rand(i * 1.3)), bh = h * (0.12 + 0.22 * rand(i * 2.7));
    ctx.fillStyle = '#05060c'; ctx.fillRect(bx, y + h - bh, bw + 1, bh);
    for (let k = 0; k < 6; k++) if (rand(i * 10 + k) > 0.55) { ctx.fillStyle = 'rgba(255,200,120,.55)'; ctx.fillRect(bx + bw * (0.2 + 0.6 * rand(k + i)), y + h - bh + bh * (0.15 + 0.7 * rand(k * 3 + i)), bw * 0.1, bh * 0.05); }
    bx += bw;
  }
}

// His room: window (left) with the city, desk (centre), wall calendar (right).
const ROOM = { floorY: 900, deskX: 880, top: 690, win: [230, 150, 400, 300], cal: [1500, 190, 230, 280] };
function room(ctx, t, o = {}) {
  const { floorY, deskX, top, win, cal } = ROOM;
  floor(ctx, floorY);
  ctx.save(); rr(ctx, ...win, 18); ctx.clip();
  if (o.sky === 'dawn' || o.sky === 'rain') { const g = ctx.createLinearGradient(0, win[1], 0, win[1] + win[3]); g.addColorStop(0, o.sky === 'dawn' ? '#2b3a63' : '#0a0f1a'); g.addColorStop(1, o.sky === 'dawn' ? '#f2b36d' : '#1a2233'); ctx.fillStyle = g; ctx.fillRect(...win); }
  else skyline(ctx, win[0], win[1], win[2], win[3], t, o.fw === undefined ? 0.6 : o.fw);
  if (o.sky === 'rain') for (let i = 0; i < 40; i++) { const rx = win[0] + rand(i) * win[2], ry = win[1] + ((rand(i * 3) * win[3] + t * 700) % win[3]); line(ctx, [[rx, ry], [rx - 6, ry + 26]]); stroke(ctx, 'rgba(160,190,230,.45)', 2); }
  ctx.restore();
  windowFrame(ctx, ...win, { moon: false });
  if (o.fw > 0.8) lightPool(ctx, win[0] + win[2] / 2, win[1] + win[3] / 2, 520, 'rgba(255,190,140,A)', 0.12 * o.fw);
  if (o.calendar !== false) wallCalendar(ctx, ...cal, { month: 'DEC', day: '31', ...(o.cal || {}) });
  lightPool(ctx, 1110, 640, 420, 'rgba(255,200,130,A)', o.lamp === undefined ? 0.2 : o.lamp);
  if (o.hero !== false) personAtDesk(ctx, deskX, top, { pose: o.pose || 'idle', face: o.face || 'neutral', look: o.look || 0, lookY: o.lookY || 0, t });
  desk(ctx, deskX, top, 620, floorY);
  // lamp
  line(ctx, [[1130, top], [1130, 560], [1080, 520]]); stroke(ctx, '#7a8290', 6);
  ctx.beginPath(); ctx.moveTo(1040, 500); ctx.lineTo(1120, 500); ctx.lineTo(1100, 540); ctx.lineTo(1060, 540); ctx.closePath(); fill(ctx, '#c9a36a');
  // desk things
  if (o.diary !== false) { rr(ctx, 860, top - 10, 150, 12, 3); fill(ctx, '#efe8da'); rr(ctx, 860, top - 4, 150, 6, 2); fill(ctx, '#8a3b3b'); }
  if (o.dumbbell) dumbbell(ctx, 690, top - 30, 0.9, o.dust || 0);
  if (o.book) book(ctx, 1000, top - 4, 0.9, '#3d6bd6', o.book === 'open');
  if (o.clock) digitalClock(ctx, 560, top - 58, o.clock);
  if (o.hg !== undefined) { hourglass(ctx, deskX, top - 420, 80, o.hg, t); if (o.hgGold) lightPool(ctx, deskX, top - 420, 260, 'rgba(255,190,90,A)', 0.35); }
  if (o.tomo) { const m = o.tomo; tomorrowMonster(ctx, m.x || 1330, floorY, t, m); }
}

// Bedroom with the alarm on the nightstand.
function bedroomAlarm(ctx, t, o = {}) {
  const fy = 880, bx = 640, bw = 1060;
  floor(ctx, fy);
  windowFrame(ctx, 1240, 150, 330, 270, { sky: o.sky || null, moon: !o.sky });
  nightstand(ctx, 420, fy);
  const ring = o.ring && Math.floor(t * 6) % 2;
  digitalClock(ctx, 435, fy - 232, o.clock || '6:00', { color: ring ? '#ff5a5a' : PAL.amber });
  if (ring) for (const sd of [-1, 1]) { line(ctx, [[510 + sd * 95, fy - 250], [510 + sd * 115, fy - 270]]); stroke(ctx, '#ff5a5a', 4); }
  if (o.tomo) tomorrowMonster(ctx, o.tomo.x || 190, fy, t, o.tomo);
  if (o.inBed !== false) {
    bedBack(ctx, bx, fy, bw);
    heroHead(ctx, bx + 140, fy - 175, { face: o.face || 'sleep', rot: -0.12, look: 0.6 });
    blanket(ctx, bx, fy, bw);
  } else {
    bedBack(ctx, bx, fy, bw); blanket(ctx, bx, fy, bw);
    person(ctx, 1000, fy, { face: o.face || 'smile', armOut: o.armOut || 0, s: 0.95 });
  }
}

// Big calendar wall for the January montage.
function calendarWall(ctx, lt, sched, heroFace, tomo) {
  floor(ctx, 900);
  // which page is on top
  let i = 0; while (i < sched.length - 1 && lt >= sched[i].tearAt + 0.4) i++;
  const cur = sched[i], nxt = sched[i + 1];
  const tear = cur.tearAt ? prog(lt, cur.tearAt, cur.tearAt + 0.4) : 0;
  const pg = d => ({ month: 'JAN', day: String(d.day), mark: d.mark, markP: d.markAt === undefined ? 0 : prog(lt, d.markAt, d.markAt + 0.35) });
  const c = pg(cur);
  wallCalendar(ctx, 740, 170, 440, 540, { ...c, tear, under: nxt && tear > 0 ? pg(nxt) : null });
  if (tomo) tomorrowMonster(ctx, 420, 900, lt, tomo);
  person(ctx, 1420, 900, { face: heroFace, look: -1, lookY: -0.5, armOut: heroFace === 'determined' ? 0.9 : 0, s: 1.0 });
}

// Diary close-up: one big page.
function diaryClose(ctx, lt, pages, flips, o = {}) {
  ctx.fillStyle = '#1c1612'; ctx.fillRect(0, 0, W, H);
  lightPool(ctx, W / 2, H / 2, 900, 'rgba(255,200,130,A)', 0.22);
  let k = 0; while (k < flips.length && lt >= flips[k]) k++;
  const since = k ? lt - flips[k - 1] : 9, sq = since < 0.3 ? Math.abs(Math.cos(since / 0.3 * Math.PI)) : 1;
  const pgOpt = pages[Math.min(k, pages.length - 1)];
  ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(Math.max(0.03, sq), 1); ctx.translate(-W / 2, -H / 2);
  listPage(ctx, W / 2 - 330, 90, 660, 840, pgOpt);
  ctx.restore();
  if (o.pencil) {
    const px = W / 2 + 120 + Math.sin(lt * 9) * 40, py = 380 + (lt * 40) % 300;
    line(ctx, [[px, py], [px + 160, py - 260]]); stroke(ctx, '#e0a040', 18); line(ctx, [[px, py], [px + 14, py - 22]]); stroke(ctx, '#333', 6);
  }
}

// ------------------------------------------------------------------ captions
const CAPS = [
  // hook
  { kind: 'sub', a: 0.2, b: 2.9, text: 'He wrote the same list.' },
  { kind: 'sub', a: 3.1, b: 5.8, text: 'Every. Single. Year.' },
  // present: Dec 31
  { kind: 'label', a: 6.0, b: 14, text: 'DEC 31 · 11:58 PM' },
  { kind: 'sub', a: 6.4, b: 9.4, text: 'This year would be different.' },
  { kind: 'whisper', a: 10.4, b: 13.8, text: 'start on the 1st.', x: 1260, y: 230, color: SAY_C },
  { kind: 'sub', a: 15.6, b: 18.3, text: 'He had written it before.' },
  { kind: 'sub', a: 18.5, b: 20.9, text: 'Three times.' },
  // the cycle
  { kind: 'label', a: 22.0, b: 40, text: 'JANUARY 2024' },
  { kind: 'sub', a: 22.4, b: 26.4, text: 'Every January started strong.' },
  { kind: 'whisper', a: 29.6, b: 32.6, text: 'you earned a break.', x: 420, y: 230, color: SAY_C },
  { kind: 'sub', a: 35.4, b: 39.6, text: 'By the 9th, it was over.' },
  { kind: 'whisper', a: 42.0, b: 45.6, text: 'five more minutes.', x: 330, y: 300, color: SAY_C },
  { kind: 'sub', a: 46.2, b: 49.8, text: 'Tomorrow never looked like an enemy.' },
  { kind: 'sub', a: 50.2, b: 54.6, text: 'It looked like rest.' },
  { kind: 'sub', a: 57.0, b: 60.6, text: 'Mondays became months.' },
  { kind: 'sub', a: 61.0, b: 64.6, text: 'Months became years.' },
  { kind: 'label', a: 56.0, b: 70, text: '2024 → 2026' },
  // present again
  { kind: 'label', a: 70.2, b: 86, text: 'DEC 31 · 11:59 PM' },
  { kind: 'whisper', a: 71.0, b: 74.8, text: "one more year won't hurt.", x: 1300, y: 170, color: SAY_C },
  { kind: 'sub', a: 75.6, b: 78.4, text: 'Same list.' },
  { kind: 'sub', a: 78.6, b: 81.4, text: 'Same man.' },
  { kind: 'sub', a: 81.8, b: 85.6, text: "January wasn't coming to save him." },
  // the fight
  { kind: 'whisper', a: 87.0, b: 90.4, text: 'wait for midnight!', x: 1260, y: 230, color: SAY_C },
  { kind: 'sub', a: 91.0, b: 95.0, text: "He didn't wait for midnight." },
  { kind: 'sub', a: 100.6, b: 104.0, text: 'Ten push-ups. That was all.' },
  { kind: 'sub', a: 104.3, b: 107.8, text: 'It was enough to start.' },
  { kind: 'label', a: 108.0, b: 114.4, text: 'JAN 2 · 6:00 AM' },
  { kind: 'sub', a: 108.8, b: 113.6, text: 'Not big. Just daily.' },
  { kind: 'label', a: 114.4, b: 120.8, text: 'JAN 9' },
  { kind: 'whisper', a: 115.4, b: 118.6, text: 'skip today?', x: 1300, y: 420, color: SAY_C },
  { kind: 'sub', a: 117.0, b: 120.6, text: 'Tomorrow kept asking.' },
  { kind: 'label', a: 120.8, b: 127.2, text: 'FEB 3' },
  { kind: 'sub', a: 121.4, b: 124.4, text: 'He kept answering:' },
  { kind: 'sub', a: 124.6, b: 127.0, text: '"today."', },
  { kind: 'label', a: 127.2, b: 133.6, text: 'MAR 12' },
  { kind: 'sub', a: 128.0, b: 133.2, text: 'Every small win made Tomorrow smaller.' },
  { kind: 'label', a: 140.0, b: 156, text: 'DAY 71' },
  { kind: 'sub', a: 140.4, b: 143.6, text: 'Then came the hardest night.' },
  { kind: 'whisper', a: 144.2, b: 147.8, text: 'just skip today.', x: 1300, y: 140, color: SAY_C },
  { kind: 'say', a: 148.6, b: 151.6, text: 'not today.', x: 700, y: 330 },
  // ending
  { kind: 'sub', a: 157.0, b: 160.6, text: 'Next December...' },
  { kind: 'sub', a: 160.8, b: 164.6, text: "he didn't need a new list." },
  { kind: 'label', a: 163.6, b: 172, text: 'DEC 31 · ONE YEAR LATER' },
  { kind: 'sub', a: 166.0, b: 171.4, text: 'Every night is a tiny war.' },
];

// ------------------------------------------------------------------ scenes
const JAN_SCHED = [
  { day: 1, mark: 'tick', markAt: 0.6, tearAt: 1.4 },
  { day: 2, mark: 'tick', markAt: 2.4, tearAt: 3.2 },
  { day: 3, mark: 'tick', markAt: 4.2, tearAt: 5.0 },
  { day: 4, mark: 'tick', markAt: 6.0, tearAt: 6.8 },
  { day: 5, mark: 'cross', markAt: 9.0, tearAt: 9.8 },
  { day: 6, mark: 'cross', markAt: 10.4, tearAt: 10.7 },
  { day: 7, mark: 'cross', markAt: 11.3, tearAt: 11.6 },
  { day: 8, mark: 'cross', markAt: 12.2, tearAt: 12.5 },
  { day: 9, mark: 'cross', markAt: 13.1 },
];
const MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];
const REPS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map(i => 90.6 + i * 0.95); // push-up bottoms (absolute t)

const SCENES = [
  // ---------- HOOK: three years of the same list fly past the fireworks
  { a: 0, b: 6, noFadeIn: true, draw: (ctx, lt) => camera(ctx, lerp(1.0, 1.06, lt / 6), W / 2, H / 2, () => {
      skyline(ctx, 0, 0, W, H, lt + 2.0, 1);
      [['2024', 1150, 620, -0.18, 0.9], ['2025', 1750, 300, 0.12, 1.05], ['2026', 2350, 560, -0.06, 1.25]].forEach(([yr, x0, y, rot, sc]) => {
        const p = lt / 6, x = lerp(x0, x0 - 2700, p);
        ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc);
        listPage(ctx, 0, -240, 380, 480, { year: yr, items: LIST, marks: CROSSED, bigX: 1, rot: rot + p * 0.3 });
        ctx.restore();
      });
    }) },

  // ---------- Dec 31, 11:58 — he writes the list again; Tomorrow rises
  { a: 6, b: 14, draw: (ctx, lt) => camera(ctx, lerp(1.0, 1.07, lt / 8), 1000, 560, () =>
      room(ctx, lt, { pose: 'draw', face: lt < 5 ? 'determined' : 'neutral', look: lt > 5 ? 1 : 0, clock: clock12(1438), fw: 0.7,
        tomo: { appear: easeOut(prog(lt, 3.6, 5.4)), s: 0.95, mood: 'smug' } })) },

  // ---------- diary: the 2027 list... then 2026, 2025, 2024 — the same
  { a: 14, b: 21, draw: (ctx, lt) => diaryClose(ctx, lt, [
      { year: '2027', items: LIST, marks: [], reveal: 0.55 + 0.45 * prog(lt, 0, 1.4) },
      { year: '2026', items: LIST, marks: CROSSED, ticksReveal: prog(lt, 1.8, 2.8) },
      { year: '2025', items: LIST, marks: CROSSED, ticksReveal: prog(lt, 3.6, 4.4) },
      { year: '2024', items: LIST, marks: CROSSED, bigX: prog(lt, 5.4, 6.4) },
    ], [1.6, 3.3, 4.9], { pencil: lt < 1.5 }) },

  // ---------- title burned over the 2024 page (1 s)
  { a: 21, b: 22, noFadeIn: true, draw: (ctx, lt) => {
      withAlpha(ctx, 0.35, () => diaryClose(ctx, 9, [{ year: '2024', items: LIST, marks: CROSSED, bigX: 1 }], []));
      text(ctx, "JANUARY WON'T SAVE YOU.", W / 2, H / 2, { size: 120, family: 'Heavy', color: '#ffffff', glow: 'rgba(255,90,90,.6)' });
    } },

  // ---------- January: ticks, then Tomorrow, then crosses
  { a: 22, b: 40, draw: (ctx, lt) => {
      const face = lt < 7 ? 'determined' : lt < 9 ? 'neutral' : lt < 13 ? 'tired' : 'sad';
      calendarWall(ctx, lt, JAN_SCHED, face, lt > 7 ? { appear: easeOut(prog(lt, 7.0, 8.4)), s: lerp(0.8, 1.05, prog(lt, 7, 14)), mood: 'smug', reach: easeInOut(prog(lt, 8.4, 9.2)) * 0.5 } : null);
    } },

  // ---------- 6:00 AM: the alarm, and Tomorrow hits snooze
  { a: 40, b: 56, draw: (ctx, lt) => camera(ctx, lerp(1.0, 1.06, lt / 16), 700, 600, () => {
      const snoozes = [2.4, 6.0, 9.6], ns = snoozes.filter(s => lt >= s).length;
      const ring = lt < 13 && snoozes.some(s => lt >= s - 1.6 && lt < s) ;
      const clocks = ['6:00', '6:09', '6:18', '7:42'];
      bedroomAlarm(ctx, lt, { clock: clocks[ns], ring, face: lt > 13 ? 'shock' : 'sleep', sky: 'dawn',
        tomo: { x: 190, appear: easeOut(prog(lt, 0.3, 1.6)), s: 0.8, flip: true, mood: lt > 13 ? 'smug' : 'sleepy',
          reach: snoozes.some(s => lt >= s - 0.5 && lt < s + 0.4) ? 1 : 0.2 } });
    }) },

  // ---------- Mondays became months: dust, calendar months flying
  { a: 56, b: 70, draw: (ctx, lt) => {
      const mi = Math.min(35, Math.floor(lt * 2.6)), yr = 2024 + Math.floor(mi / 12);
      room(ctx, lt, { pose: 'phone', face: 'tired', clock: clock12(60 + mi * 7), fw: 0, dumbbell: true, dust: prog(lt, 1, 8), book: true, calendar: false,
        tomo: { appear: 1, s: lerp(1.0, 1.35, lt / 14), mood: 'sleepy', x: 1300 }, hg: lerp(0.8, 0.15, lt / 14) });
      wallCalendar(ctx, 1500, 190, 230, 280, { month: MONTHS[mi % 12], day: `'${yr % 100}`, tear: (lt * 2.6) % 1 > 0.7 ? ((lt * 2.6) % 1 - 0.7) / 0.3 : 0,
        under: { month: MONTHS[(mi + 1) % 12], day: `'${(2024 + Math.floor((mi + 1) / 12)) % 100}` } });
    } },

  // ---------- back to Dec 31, 11:59 — Tomorrow is huge
  { a: 70, b: 86, draw: (ctx, lt) => camera(ctx, lerp(1.0, 1.14, easeInOut(prog(lt, 0, 15))), 950, 520, () =>
      room(ctx, lt, { pose: 'idle', face: lt < 11 ? 'sad' : 'determined', lookY: lt > 4 && lt < 11 ? 1 : 0, clock: clock12(1439), fw: 0.7,
        tomo: { appear: 1, s: 1.45, mood: 'smug', x: 1330, reach: easeInOut(prog(lt, 0.5, 2.0)) * 0.6 } })) },

  // ---------- he stands up and does push-ups before midnight
  { a: 86, b: 108, draw: (ctx, lt, t) => {
      const midnight = t >= 100;
      room(ctx, lt, { hero: false, clock: midnight ? '12:00' : clock12(1439), fw: midnight ? 1.4 : 0.7,
        tomo: { appear: 1, x: 1330, s: lerp(1.45, 1.05, prog(t, 90, 104)), mood: t < 91 ? 'shock' : t < 100 ? 'shock' : 'sad', cracked: prog(t, 100, 104) * 0.7 } });
      if (t < 89.6) person(ctx, lerp(880, 600, easeInOut(prog(t, 87.5, 89.4))), ROOM.floorY, { face: 'determined', look: -1, walk: t > 87.5 && t < 89.4 ? t * 1.3 : null });
      else {
        // rep phase: bottom at each REPS time
        let ph = 1; for (const r of REPS) { const d = t - r; if (d > -0.45 && d < 0.45) ph = Math.abs(d) / 0.45; }
        if (t < 90.15) ph = 1;
        pushupHero(ctx, 470, ROOM.floorY, ph, { face: t > 100 ? 'smile' : 'determined' });
        const n = REPS.filter(r => t >= r).length;
        if (n > 0) text(ctx, String(n), 640, 560, { size: 110, family: 'Heavy', color: n === 10 ? PAL.amber : '#ffffff', glow: n === 10 ? PAL.amber : null, alpha: 1 - prog(t, REPS[n - 1] + 0.7, REPS[n - 1] + 0.9) * (n === 10 ? 0 : 0.6) });
      }
    } },

  // ---------- montage: small daily wins, Tomorrow shrinks
  { a: 108, b: 114.4, draw: (ctx, lt) => bedroomAlarm(ctx, lt, { inBed: false, clock: '6:00', face: 'smile', armOut: 0.5 + 0.5 * Math.sin(lt * 2), sky: 'dawn',
      tomo: { x: 1500, appear: 1, s: 0.6, mood: 'sad' } }) },
  { a: 114.4, b: 120.8, draw: (ctx, lt) => room(ctx, lt, { pose: 'idle', face: 'smile', lookY: 1, book: 'open', clock: '9:10', fw: 0, sky: 'dawn',
      cal: { month: 'JAN', day: '9', mark: 'tick', markP: prog(lt, 1, 1.4) }, tomo: { appear: 1, s: 0.55, mood: 'smug', x: 1290 }, hg: 0.35 }) },
  { a: 120.8, b: 127.2, draw: (ctx, lt) => {
      room(ctx, lt, { hero: false, clock: '7:30', fw: 0, sky: 'dawn', dumbbell: true, cal: { month: 'FEB', day: '3', mark: 'tick', markP: prog(lt, 4.5, 4.9) }, tomo: { appear: 1, s: 0.45, mood: 'sad', x: 1300 }, hg: 0.5 });
      const reps = 25, n = Math.min(reps, Math.floor(lt * 4.2));
      pushupHero(ctx, 470, ROOM.floorY, 0.5 + 0.5 * Math.cos(lt * 4.2 * Math.PI * 2), { face: 'determined' });
      text(ctx, String(n), 640, 560, { size: 110, family: 'Heavy', color: n >= reps ? PAL.amber : '#ffffff' });
    } },
  { a: 127.2, b: 133.6, draw: (ctx, lt) => room(ctx, lt, { pose: 'draw', face: 'determined', clock: '9:45', fw: 0, sky: 'dawn',
      cal: { month: 'MAR', day: '12', mark: 'tick', markP: prog(lt, 1, 1.4) }, tomo: { appear: 1, s: 0.38, mood: 'sad', x: 1300 }, hg: lerp(0.55, 0.8, lt / 6.4), hgGold: lt > 3 }) },
  { a: 133.6, b: 140, draw: (ctx, lt) => {
      floor(ctx, 900);
      const k = Math.floor(lt * 1.4), f = (lt * 1.4) % 1;
      const mo = m => ({ month: MONTHS[(3 + m) % 12], day: String(1 + (m * 7) % 27), mark: 'tick', markP: clamp((f - 0.1) / 0.3) });
      wallCalendar(ctx, 740, 170, 440, 540, { ...mo(k), tear: f > 0.7 ? (f - 0.7) / 0.3 : 0, under: { ...mo(k + 1), markP: 0 } });
      hourglass(ctx, 1460, 420, 110, lerp(0.8, 1, lt / 6.4), lt); lightPool(ctx, 1460, 420, 260, 'rgba(255,190,90,A)', 0.3);
    } },

  // ---------- climax: the hardest night
  { a: 140, b: 156, draw: (ctx, lt, t) => camera(ctx, lerp(1.0, 1.1, prog(lt, 0, 11)), 1000, 520, () => {
      const burst = prog(t, 151.4, 155.4);
      room(ctx, lt, { hero: lt < 7.4, pose: 'idle', face: lt < 4 ? 'tired' : 'sad', look: 1, clock: '11:40', fw: 0, sky: 'rain', dumbbell: true,
        cal: { month: 'MAR', day: '12', mark: 'tick' }, hg: 0.85, hgGold: true,
        tomo: t < 151.4 ? { appear: 1, s: lerp(0.38, 1.6, easeInOut(prog(lt, 1.5, 6.5))), mood: t > 149.4 ? 'shock' : 'smug', x: 1330, cracked: prog(t, 149.6, 151.4), reach: easeInOut(prog(lt, 5, 6.5)) * 0.7 } : null });
      if (lt >= 7.4) person(ctx, 700, ROOM.floorY, { face: 'determined', look: 1, armOut: lt > 11 ? 0.4 : 0 });
      if (burst > 0) featherBurst(ctx, 1330, ROOM.floorY - 360, burst, 1.3);
    }) },

  // ---------- one year later: the list, all ticked
  { a: 156, b: 163, draw: (ctx, lt) => diaryClose(ctx, lt, [{ year: '2027', items: LIST, marks: TICKED, ticksReveal: prog(lt, 0.8, 4.5) }], []) },
  { a: 163, b: 172, draw: (ctx, lt) => camera(ctx, lerp(1.0, 1.08, lt / 9), 700, 500, () => {
      room(ctx, lt, { hero: false, clock: '11:59', fw: 1.3, cal: { month: 'DEC', day: '31', mark: 'tick', markP: prog(lt, 0.5, 1) }, hg: 1, hgGold: true, dumbbell: true, book: true });
      person(ctx, 430, ROOM.floorY, { face: 'smile', look: -0.4, lookY: -1 });
      // a tiny pillow on the floor. Just a pillow now.
      tomorrowMonster(ctx, 1380, ROOM.floorY, lt, { appear: 1, s: 0.22, mood: 'sleepy' });
    }) },

  // ---------- end card
  { a: 172, b: 180, draw: (ctx, lt) => {
      text(ctx, "JANUARY WON'T SAVE YOU.", W / 2, 300, { size: 96, family: 'Heavy', alpha: prog(lt, 0.1, 0.6) });
      text(ctx, 'tonight will.', W / 2, 430, { size: 130, family: 'Brush', color: '#ff9a3c', glow: 'rgba(255,120,40,.6)', alpha: prog(lt, 0.9, 1.5) });
      hourglass(ctx, W / 2, 600, 80, 1, lt);
      text(ctx, 'If this hit you, start tonight.', W / 2, 760, { size: 54, alpha: fade(lt, 2.0, 7.8, 0.4, 0.6) });
      text(ctx, 'Then subscribe.', W / 2, 840, { size: 54, color: PAL.amber, alpha: fade(lt, 3.4, 7.8, 0.4, 0.6) });
    } },
];

FILM.render = function (ctx, t) {
  ctx.fillStyle = PAL.bg; ctx.fillRect(0, 0, W, H);
  playScenes(ctx, t, SCENES, 0.25);
  captions(ctx, t, CAPS);
  vignette(ctx, 0.7);
};

// ------------------------------------------------------------------ sound design
const fwAt = (a, b, step, gain = 0.8) => { const out = []; for (let x = a; x < b; x += step) out.push({ t: x + rand(x) * 0.3, kind: 'firework', gain }); return out; };
FILM.audio = {
  bpm: 88, seed: 27,
  music: [
    { a: 0, b: 6, mode: 'full' },
    { a: 6, b: 14, mode: 'calm' },
    { a: 14, b: 21, mode: 'muffled' },
    { a: 21, b: 22, mode: 'silent', stop: 'hard' },
    { a: 22, b: 29.2, mode: 'full' },
    { a: 29.2, b: 40, mode: 'muffled' },
    { a: 40, b: 56, mode: 'calm', fade: 1.0 },
    { a: 56, b: 70, mode: 'muffled' },
    { a: 70, b: 86, mode: 'silent', stop: 'tape' },
    { a: 86, b: 100, mode: 'muffled', fade: 1.0 },
    { a: 100, b: 140, mode: 'full' },
    { a: 140, b: 151.4, mode: 'silent', stop: 'tape' },
    { a: 151.4, b: 172, mode: 'full' },
    { a: 172, b: 180, mode: 'calm' },
  ],
  sfx: [
    // hook
    { t: 0.0, kind: 'impact' }, ...fwAt(0.1, 6, 0.75, 1),
    { t: 0.3, kind: 'whoosh', dur: 0.8 }, { t: 1.0, kind: 'whoosh', dur: 0.8 }, { t: 1.7, kind: 'whoosh', dur: 0.8 },
    // dec 31
    ...fwAt(6.2, 14, 1.6, 0.4), { t: 6.3, kind: 'scribble', dur: 4.5 }, { t: 9.6, kind: 'drone', dur: 4.4, gain: 0.6 },
    { t: 14.1, kind: 'scribble', dur: 1.4 }, { t: 15.6, kind: 'swipe' }, { t: 15.6, kind: 'impact', gain: 0.4 },
    { t: 17.3, kind: 'swipe' }, { t: 17.3, kind: 'impact', gain: 0.5 }, { t: 18.9, kind: 'swipe' }, { t: 18.9, kind: 'impact', gain: 0.6 },
    { t: 19.4, kind: 'riser', dur: 1.6 }, { t: 21.0, kind: 'impact' }, { t: 21.0, kind: 'ring', dur: 1.2 },
    // january
    ...JAN_SCHED.flatMap(d => [...(d.markAt !== undefined ? [{ t: 22 + d.markAt, kind: 'tick' }] : []), ...(d.tearAt ? [{ t: 22 + d.tearAt, kind: 'tear' }] : [])]),
    { t: 29.2, kind: 'whoosh', dur: 0.6 }, { t: 35.1, kind: 'impact', gain: 0.5 },
    // alarm
    { t: 40.8, kind: 'alarm', dur: 1.5 }, { t: 44.4, kind: 'alarm', dur: 1.5 }, { t: 48.0, kind: 'alarm', dur: 1.5 },
    { t: 42.3, kind: 'tick' }, { t: 45.9, kind: 'tick' }, { t: 49.5, kind: 'tick' }, { t: 53.0, kind: 'impact', gain: 0.5 },
    // months
    ...Array.from({ length: 30 }, (_, i) => ({ t: 56.3 + i * 0.385, kind: 'tear', gain: 0.5 })), { t: 56, kind: 'drone', dur: 14, gain: 0.5 },
    // present
    { t: 70.2, kind: 'heartbeat', dur: 15 }, { t: 70.2, kind: 'drone', dur: 15.5 }, ...fwAt(70.5, 86, 2.4, 0.3),
    { t: 84.4, kind: 'riser', dur: 1.6 }, { t: 86.0, kind: 'impact', gain: 0.7 },
    // push-ups + midnight
    ...REPS.map(r => ({ t: r, kind: 'thud' })), { t: 96, kind: 'crowd', dur: 6, gain: 0.8 },
    { t: 98.6, kind: 'riser', dur: 1.4 }, { t: 100, kind: 'impact' }, ...fwAt(100, 108, 0.6, 1),
    // montage
    { t: 108.3, kind: 'alarm', dur: 0.8 }, { t: 115.4, kind: 'tick' }, { t: 125.3, kind: 'tick' }, { t: 128.2, kind: 'tick' },
    ...Array.from({ length: 8 }, (_, i) => ({ t: 133.6 + i / 1.4 + 0.15, kind: 'tick' })),
    // climax
    { t: 140.2, kind: 'heartbeat', dur: 11 }, { t: 141.5, kind: 'drone', dur: 10 },
    { t: 150.0, kind: 'riser', dur: 1.4 }, { t: 151.4, kind: 'impact' }, { t: 151.4, kind: 'poof' },
    // ending
    ...Array.from({ length: 4 }, (_, i) => ({ t: 156.8 + i * 0.93, kind: 'tick' })), ...fwAt(163, 172, 0.9, 0.7),
    { t: 172.2, kind: 'bell', gain: 0.6 },
  ],
};
