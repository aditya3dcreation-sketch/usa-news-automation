// DOOMSCROLLING — full film (4:00). Tiny Wars.
// Act 1 (0:00-0:58) the habit · Act 2 (0:58-1:56) losing · Act 3 (1:56-4:00) the fight.
// See SHOTLIST.md for the beat sheet.

const FILM = { fps: 30, duration: 240 };

// ------------------------------------------------------------------ shared sets
const ROOM = { floorY: 880, bedX: 640, bedW: 1060 };

function clockAt(min) {
  const h = Math.floor(min / 60) % 12 || 12, m = Math.floor(min % 60);
  return `${h}:${String(m).padStart(2, '0')}`;
}

// Bedroom with the hero in bed. o: minutes, hg, villain, cable, lit, face, vScale, showLost
function bedroom(ctx, t, o) {
  const { floorY, bedX, bedW } = ROOM;
  floor(ctx, floorY);
  windowFrame(ctx, 1240, 150, 330, 270);
  nightstand(ctx, 420, floorY);
  digitalClock(ctx, 435, floorY - 232, clockAt(o.minutes));
  const blink = (t % 3.7) > 3.55;
  const lit = o.lit === undefined ? 0.85 + 0.15 * Math.sin(t * 7) : o.lit;
  const hero = heroInBed(ctx, bedX, floorY, bedW, { face: o.face || 'tired', blink, lit, t });
  const [hx, hy] = hero.head;
  if (o.hg !== undefined) {
    hourglass(ctx, hx + 10, hy - 270, 80, o.hg, t);
    if (o.showLost !== false) {
      const lost = Math.max(0, o.minutes - 60);
      text(ctx, `${Math.floor(lost / 60)}h ${String(Math.floor(lost % 60)).padStart(2, '0')}m gone`, hx + 70, hy - 270,
        { size: 34, align: 'left', color: o.hg < 0.25 ? PAL.danger : PAL.amber });
    }
  }
  if (o.villain > 0) {
    const sc = o.vScale || 1;
    ctx.save(); ctx.translate(250, floorY); ctx.scale(sc, sc);
    const v = feedVillain(ctx, 0, 0, t, { appear: o.villain, reach: o.cable || 0 });
    ctx.restore();
    if (v && o.cable > 0) stealCable(ctx, [250 + v.hand[0] * sc, floorY + v.hand[1] * sc], hero.phone, t, { appear: o.cable, speed: 0.45 });
  }
  return hero;
}

// Desk corner of his room. Layout: window left, desk centre, door right.
const DESK = { floorY: 900, x: 900, top: 690, doorX: 1480 };
function deskRoom(ctx, t, o = {}) {
  const { floorY, x, top, doorX } = DESK;
  floor(ctx, floorY);
  windowFrame(ctx, 300, 170, 330, 260, { sky: o.sky || null, moon: !o.sky });
  if (o.windowFeed > 0) { // the Feed watching through the window
    ctx.save(); rr(ctx, 300, 170, 330, 260, 18); ctx.clip();
    const fl = o.flicker ? (rand(Math.floor(t * 12)) < 0.3 ? 0.2 : 1) : 1;
    ctx.translate(465, 470); ctx.scale(0.38, 0.38);
    feedVillain(ctx, 0, 0, t, { appear: o.windowFeed * fl, reach: 0 });
    ctx.restore();
  }
  door(ctx, doorX, floorY, { open: o.doorOpen || 0, leak: o.leak || 0 });
  if (o.feed > 0) { // the Feed standing inside the room, by the door
    ctx.save(); ctx.translate(o.feedX || 1380, floorY); const sc = o.feedScale || 1; ctx.scale(sc, sc);
    feedVillain(ctx, 0, 0, t, { appear: o.feed, reach: 0, grin: 1.2 });
    ctx.restore();
  }
  // lamp light
  lightPool(ctx, 1080, 640, 420, 'rgba(255,200,130,A)', o.lamp === undefined ? 0.2 : o.lamp);
  if (o.hero !== false) personAtDesk(ctx, x, top, { pose: o.pose || 'idle', face: o.face || 'neutral', look: o.look || 0, t });
  desk(ctx, x, top, 660, floorY);
  // lamp
  line(ctx, [[1160, top], [1160, 560], [1110, 520]]); stroke(ctx, '#7a8290', 6);
  ctx.beginPath(); ctx.moveTo(1070, 500); ctx.lineTo(1150, 500); ctx.lineTo(1130, 540); ctx.lineTo(1090, 540); ctx.closePath(); fill(ctx, '#c9a36a');
  // sketchbook + clock + phone on the desk
  rr(ctx, 940, top - 12, 170, 14, 4); fill(ctx, '#efe8da'); stroke(ctx, '#b8ae9c', 2);
  if (o.clock) digitalClock(ctx, 600, top - 58, o.clock);
  if (o.phone === 'desk' || o.phone === 'buzz') {
    const jx = o.phone === 'buzz' ? Math.sin(t * 90) * 3 : 0;
    rr(ctx, 770 + jx, top - 12, 80, 14, 5); fill(ctx, '#0a0b0e');
    if (o.phone === 'buzz') {
      withGlow(ctx, PAL.feed, 30, () => { rr(ctx, 774 + jx, top - 10, 72, 6, 3); fill(ctx, PAL.feed); }, 1);
      lightPool(ctx, 810, top - 20, 200, 'rgba(56,225,255,A)', 0.25);
      for (const sd of [-1, 1]) { line(ctx, [[810 + sd * 56, top - 26], [810 + sd * 64, top - 12]]); stroke(ctx, PAL.feed, 3); }
    }
  } else if (o.phone === 'facedown') { rr(ctx, 770, top - 12, 80, 14, 5); fill(ctx, '#1a1c22'); }
  if (o.hg !== undefined && o.hero !== false) {
    hourglass(ctx, x, top - 420, 80, o.hg, t);
    if (o.hgGold) lightPool(ctx, x, top - 420, 260, 'rgba(255,190,90,A)', 0.35);
  }
}

// School hallway with framed art. frames: [{x,y,w,h,art,label,gold}]
function hallway(ctx, frames) {
  ctx.fillStyle = '#121620'; ctx.fillRect(0, 0, W, 880);
  ctx.fillStyle = '#0d0f14'; ctx.fillRect(0, 880, W, 200);
  line(ctx, [[0, 880], [W, 880]]); stroke(ctx, PAL.lineSoft, 3);
  line(ctx, [[0, 760], [W, 760]]); stroke(ctx, '#1b2030', 3);
  for (const f of frames) wallFrame(ctx, f.x, f.y, f.w, f.h, f.art, { label: f.label, gold: f.gold });
}

const KIDS = {
  friend: { shirt: '#3d8b6e', shirtDark: '#2b6650', hair: 'cap', hairColor: '#c0392b', skin: '#e3c6a6', edge: '#c4a684' },
  maya: { shirt: '#8e5bb5', shirtDark: '#6a4188', hair: 'long', hairColor: '#2a1a10', skin: '#f0d9c0', edge: '#d2b99d' },
  sam: { shirt: '#c9a227', shirtDark: '#9a7b1b', hair: 'spiky', hairColor: '#111', skin: '#8d5a3b', edge: '#6e4429' },
  teacher: { shirt: '#4a6fa5', shirtDark: '#365380', hair: 'bun', hairColor: '#5a3a2a', skin: '#f0d9c0', edge: '#d2b99d' },
  kid: { shirt: '#3d6bd6', shirtDark: '#2c4fa0', hair: 'spiky', hairColor: '#6b3e1e', skin: '#e9c8a5', edge: '#caa684' },
};

// ------------------------------------------------------------------ captions
const CAPS = [
  // act 1
  { kind: 'sub', a: 0.8, b: 3.8, text: '1 AM. "Just one more video."' },
  { kind: 'sub', a: 4.2, b: 7.6, text: 'That was two hours ago.' },
  { kind: 'label', a: 0.0, b: 8.0, text: 'SCHOOL NIGHT' },
  { kind: 'sub', a: 8.6, b: 13.6, text: 'Swipe. Laugh. Swipe. Forget.' },
  { kind: 'sub', a: 17.8, b: 20.6, text: 'He thought he was holding the phone.' },
  { kind: 'whisper', a: 19.6, b: 23.6, text: "you're not tired yet.", x: 470, y: 230 },
  { kind: 'sub', a: 21.0, b: 23.6, text: 'It was holding him.' },
  { kind: 'label', a: 28.2, b: 40, text: 'DAY 1' },
  { kind: 'say', a: 29.8, b: 33.8, text: 'Art contest. Two weeks.', x: 380, y: 470 },
  { kind: 'sub', a: 35.5, b: 39.6, text: 'He used to draw every day.' },
  { kind: 'label', a: 40.2, b: 58, text: 'DAY 1 · 7 PM' },
  { kind: 'sub', a: 41.0, b: 45.5, text: 'Fourteen days. One drawing.' },
  { kind: 'whisper', a: 51.5, b: 55.5, text: 'just check once.', x: 470, y: 120 },
  // act 2
  { kind: 'sub', a: 59.5, b: 63.5, text: 'Everyone was better than him.' },
  { kind: 'whisper', a: 64.0, b: 69.5, text: 'why even try?', x: 1400, y: 300 },
  { kind: 'label', a: 70.2, b: 74.6, text: 'DAY 3' },
  { kind: 'label', a: 74.8, b: 79.2, text: 'DAY 7' },
  { kind: 'label', a: 79.4, b: 84, text: 'DAY 12' },
  { kind: 'sub', a: 79.8, b: 83.6, text: 'The sketchbook stayed empty.' },
  { kind: 'label', a: 84.2, b: 98, text: 'DAY 14 · CONTEST' },
  { kind: 'say', a: 86.8, b: 90.6, text: "where's yours?", x: 1290, y: 400 },
  { kind: 'sub', a: 92.5, b: 97.2, text: 'He had nothing to show.' },
  { kind: 'sub', a: 106.5, b: 110.5, text: "The feed wasn't showing him the world." },
  { kind: 'sub', a: 111.0, b: 115.5, text: 'It was taking his.' },
  // act 3
  { kind: 'label', a: 116.2, b: 132, text: 'NIGHT 1' },
  { kind: 'whisper', a: 120.5, b: 124.5, text: "you'll miss everything.", x: 330, y: 230 },
  { kind: 'sub', a: 126.5, b: 131.5, text: 'Night one was the hardest.' },
  { kind: 'label', a: 132.2, b: 138, text: 'NIGHT 2' },
  { kind: 'sub', a: 133.0, b: 137.5, text: 'Bad drawings.' },
  { kind: 'label', a: 138.2, b: 142, text: 'NIGHT 4' },
  { kind: 'label', a: 142.2, b: 148, text: 'NIGHT 6' },
  { kind: 'sub', a: 143.0, b: 147.5, text: 'Then less bad ones.' },
  { kind: 'label', a: 148.2, b: 152, text: 'NIGHT 8' },
  { kind: 'sub', a: 148.6, b: 151.8, text: 'He stopped counting the hours he lost.' },
  { kind: 'label', a: 152.2, b: 156, text: 'NIGHT 9' },
  { kind: 'sub', a: 152.4, b: 155.8, text: 'He started counting the ones he won.' },
  { kind: 'label', a: 156.2, b: 180, text: 'NIGHT 13' },
  { kind: 'whisper', a: 162.5, b: 168.5, text: 'just one more.', x: 1380, y: 220 },
  { kind: 'say', a: 172.3, b: 175.2, text: 'not tonight.', x: 900, y: 200 },
  { kind: 'label', a: 180.2, b: 200, text: 'DAY 14 · NEXT CONTEST' },
  { kind: 'sub', a: 183.0, b: 187.6, text: 'He finally made something' },
  { kind: 'sub', a: 188.0, b: 193.5, text: 'people stopped scrolling for.' },
  { kind: 'sub', a: 207.5, b: 211.5, text: "You're not bored." },
  { kind: 'sub', a: 212.0, b: 217.4, text: "You're starving for something real." },
  { kind: 'sub', a: 220.0, b: 224.6, text: 'Every night is a tiny war.' },
];

// ------------------------------------------------------------------ scenes
const ART_SWIPES = [0.8, 2.4, 3.9, 5.2, 6.4, 7.5, 8.5, 9.4, 10.2, 10.9];
const FEED_SWIPES = [0.5, 1.3, 2.0, 2.6, 3.1, 3.5, 3.85, 4.2, 4.5, 4.8, 5.1, 5.4];

const SCENES = [
  // ---------- ACT 1
  { a: 0, b: 8, draw: (ctx, lt) => camera(ctx, lerp(1.0, 1.05, lt / 8), 1000, 650, () =>
      bedroom(ctx, lt, { minutes: lerp(60, 180, easeInOut(prog(lt, 0, 7.8))), hg: lerp(0.8, 0.5, lt / 8) })) },

  { a: 8, b: 14, draw: (ctx, lt) => camera(ctx, lerp(1.0, 1.08, lt / 6), W / 2, 500, () =>
      phoneCloseUp(ctx, lt, FEED_SWIPES, clockAt(190 + lt * 3))) },

  { a: 14, b: 24, draw: (ctx, lt) => camera(ctx, lerp(1.05, 1.0, easeOut(prog(lt, 0, 10))), 900, 650, () =>
      bedroom(ctx, lt, {
        minutes: lerp(205, 270, lt / 10), hg: lerp(0.45, 0.06, easeInOut(prog(lt, 2.1, 9.5))),
        villain: easeOut(prog(lt, 0.4, 2.0)), cable: easeInOut(prog(lt, 1.9, 2.8)),
      })) },

  { a: 24, b: 28, draw: (ctx, lt) => {
      const on = prog(lt, 0.2, 1.0), flick = lt < 1.0 && rand(Math.floor(lt * 30)) < 0.35 ? 0.3 : 1;
      text(ctx, 'DOOMSCROLLING', W / 2, H / 2 - 20, { size: 130, color: '#e9fbff', glow: PAL.feed, alpha: on * flick, spacing: 10, family: 'Heavy' });
      text(ctx, 'a tiny wars film', W / 2, H / 2 + 90, { size: 44, color: PAL.amber, alpha: prog(lt, 1.0, 1.6), family: 'Brush' });
    } },

  // classroom, next morning
  { a: 28, b: 40, draw: (ctx, lt) => {
      ctx.fillStyle = '#121620'; ctx.fillRect(0, 0, W, 900);
      floor(ctx, 900);
      chalkboard(ctx, 560, 100, 800, 300, ['ART CONTEST', 'in 14 days', 'theme: what you fight'], prog(lt, 0.3, 2.5));
      person(ctx, 250, 900, { ...KIDS.teacher, face: lt < 6 ? 'smile' : 'neutral', look: 1, armOut: lt > 1 && lt < 5 ? 0.6 : 0 });
      const awake = lt > 4.5;
      const heroFace = !awake ? 'sleep' : lt < 7 ? 'shock' : 'smile';
      personAtDesk(ctx, 560, 760, { ...KIDS.maya, face: 'neutral', look: 0.5, lookY: -1, s: 0.85 });
      personAtDesk(ctx, 960, 760, { pose: awake ? 'idle' : 'sleep', face: heroFace, lookY: awake ? -1 : 0, t: lt, s: 0.85 });
      personAtDesk(ctx, 1360, 760, { ...KIDS.friend, face: 'neutral', look: -0.5, lookY: -1, s: 0.85 });
      personAtDesk(ctx, 1720, 760, { ...KIDS.sam, face: 'tired', look: -1, lookY: -1, s: 0.85 });
      for (const dx of [560, 960, 1360, 1720]) desk(ctx, dx, 760, 300, 900);
      if (awake) withAlpha(ctx, prog(lt, 7, 8), () => hourglass(ctx, 960, 470, 60, 0.15, lt));
    } },

  // desk, evening: he starts drawing
  { a: 40, b: 50, draw: (ctx, lt) => camera(ctx, lerp(1.0, 1.06, lt / 10), 900, 520, () =>
      deskRoom(ctx, lt, { sky: 'sunset', pose: lt < 2 ? 'idle' : 'draw', face: lt < 2 ? 'smile' : 'determined', clock: clockAt(1140 + lt * 2), phone: 'desk', hg: lerp(0.6, 0.65, lt / 10) })) },

  // the phone buzzes
  { a: 50, b: 58, draw: (ctx, lt) => camera(ctx, lerp(1.06, 1.12, lt / 8), 800, 600, () =>
      deskRoom(ctx, lt, {
        sky: 'sunset', pose: lt < 5.5 ? (lt < 0.6 ? 'draw' : 'idle') : 'phone',
        face: lt < 5.5 ? 'neutral' : 'tired', look: lt > 0.8 && lt < 5.5 ? -1 : 0,
        clock: clockAt(1180), phone: lt < 5.5 ? (lt > 0.4 && lt < 4.5 ? 'buzz' : 'desk') : 'none',
        windowFeed: easeOut(prog(lt, 1.2, 3.0)) * 0.8, hg: 0.62,
      })) },

  // ---------- ACT 2
  { a: 58, b: 70, draw: (ctx, lt) => camera(ctx, lerp(1.0, 1.1, lt / 12), W / 2, 500, () =>
      phoneCloseUp(ctx, lt, ART_SWIPES, clockAt(1230 + lt * 6), artCard)) },

  // montage: the same night, again and again; the Feed keeps growing
  ...[[70, 74.6, 0.75, 0.4, 100], [74.6, 79.2, 0.95, 0.25, 175], [79.2, 84, 1.15, 0.1, 250]].map(([a, b, sc, hg, mins]) => ({
    a, b, draw: (ctx, lt) => camera(ctx, 1.0 + 0.03 * lt, 1000, 650, () =>
      bedroom(ctx, lt, { minutes: mins + lt * 5, hg, villain: 1, cable: 1, vScale: sc, showLost: true })),
  })),

  // contest day: his frame is empty
  { a: 84, b: 98, draw: (ctx, lt) => camera(ctx, 1 + 0.32 * easeInOut(prog(lt, 6.5, 8.5)), 980, 380, () => {
      hallway(ctx, [
        { x: 180, y: 230, w: 240, h: 300, art: 3, label: 'Maya' }, { x: 520, y: 230, w: 240, h: 300, art: 7, label: 'Leo' },
        { x: 860, y: 230, w: 240, h: 300, art: 'empty', label: '—' },
        { x: 1200, y: 230, w: 240, h: 300, art: 11, label: 'Sam' }, { x: 1540, y: 230, w: 240, h: 300, art: 5, label: 'Ria' },
      ]);
      person(ctx, 330, 880, { ...KIDS.maya, face: 'smile', look: 0, lookY: -1, s: 0.9 });
      person(ctx, 1620, 880, { ...KIDS.sam, face: 'neutral', lookY: -1, s: 0.9 });
      person(ctx, 1290, 880, { ...KIDS.friend, face: lt < 2.5 ? 'smile' : 'neutral', look: -1, s: 0.95 });
      person(ctx, 980, 880, { face: lt < 3 ? 'neutral' : lt < 7 ? 'shock' : 'sad', look: lt < 3 ? 0 : 1, lookY: lt > 6.5 ? -1 : 0, s: 0.95 });
    }) },

  // that night: battery dies
  { a: 98, b: 103, draw: (ctx, lt) => {
      const lit = lt < 3 ? 0.8 : Math.max(0, 0.8 - (lt - 3) * 2);
      bedroom(ctx, lt, { minutes: 150, lit, face: 'sad', showLost: false });
      lowBattery(ctx, 980, 500, 0.06, fade(lt, 0.8, 3.4, 0.2, 0.3) * (Math.floor(lt * 4) % 2 ? 1 : 0.4));
      withAlpha(ctx, prog(lt, 3.2, 4.6), () => { ctx.fillStyle = 'rgba(0,0,0,.7)'; ctx.fillRect(0, 0, W, H); });
    } },

  // the black screen reflects him... and the Feed behind him
  { a: 103, b: 116, draw: (ctx, lt) => camera(ctx, lerp(1.0, 1.1, lt / 13), W / 2, 540, () =>
      deadPhoneReflection(ctx, lt, easeInOut(prog(lt, 5.5, 8.0)))) },

  // ---------- ACT 3
  // he walks the phone out of the room; the cable snaps when the door shuts
  { a: 116, b: 132, draw: (ctx, lt) => {
      const walkP = prog(lt, 0.6, 4.2);
      const hx = lerp(1000, 1390, easeInOut(walkP));
      const open = lt < 4.5 ? 0 : lt < 9 ? easeInOut(prog(lt, 4.5, 5.6)) : 1 - easeInOut(prog(lt, 9, 9.4));
      const phoneOut = prog(lt, 6.0, 7.6);
      deskRoom(ctx, lt, { hero: false, doorOpen: Math.max(0, open), clock: clockAt(1320), phone: 'none' });
      // the phone: in his hands, then out through the door
      const holding = phoneOut <= 0;
      if (!holding) {
        const px = lerp(hx + 40, 1600, easeOut(phoneOut)), py = lerp(680, 872, easeInOut(phoneOut));
        if (lt < 9.4) { rr(ctx, px - 20, py - 8, 40, 16, 5); withGlow(ctx, PAL.feed, 24, () => fill(ctx, PAL.feed), 1); }
      }
      // Feed by the window, connected to the phone
      const snapped = lt > 9.4;
      ctx.save(); ctx.translate(250, DESK.floorY);
      const v = feedVillain(ctx, 0, 0, lt, { appear: snapped ? lerp(1, 0.35, prog(lt, 9.4, 11)) : 1, reach: 1, cracked: snapped ? 0.6 : 0 });
      ctx.restore();
      const target = holding ? [hx, 690] : [lerp(hx + 40, 1600, easeOut(phoneOut)), lerp(680, 872, easeInOut(phoneOut))];
      if (!snapped) stealCable(ctx, [250 + v.hand[0], DESK.floorY + v.hand[1]], target, lt, { appear: 1, speed: 0.4 });
      else { // the broken cable falls
        const f = prog(lt, 9.4, 10.6);
        withAlpha(ctx, 1 - f, () => { line(ctx, [[250 + v.hand[0], DESK.floorY + v.hand[1]], [lerp(900, 700, f), lerp(780, 880, f)]]); withGlow(ctx, PAL.feed, 20, () => stroke(ctx, PAL.feed, 3), 1); });
        if (f < 0.5) withAlpha(ctx, 1 - f * 2, () => clashSpark(ctx, 1450, 700, 60));
      }
      person(ctx, hx, DESK.floorY, {
        face: lt < 9.4 ? 'tired' : lt < 11 ? 'shock' : 'determined', look: lt < 4.2 ? 1 : 1,
        walk: lt > 0.6 && lt < 4.2 ? lt * 1.1 : null, phone: holding, armOut: !holding && lt < 9 ? 0.8 : 0, s: 0.95,
      });
    } },

  // the nights: drawing gets better, the Feed gets weaker
  { a: 132, b: 138, draw: (ctx, lt) => sketchbookCloseUp(ctx, 1, prog(lt, 0.3, 5.0), lt) },
  { a: 138, b: 142, draw: (ctx, lt) => deskRoom(ctx, lt, { pose: 'draw', face: 'determined', clock: clockAt(1310 + lt * 4), hg: lerp(0.3, 0.42, lt / 4), windowFeed: 0.5, flicker: true, phone: 'none' }) },
  { a: 142, b: 148, draw: (ctx, lt) => sketchbookCloseUp(ctx, 3, prog(lt, 0.3, 5.0), lt) },
  { a: 148, b: 152, draw: (ctx, lt) => deskRoom(ctx, lt, { pose: 'draw', face: 'determined', clock: clockAt(1290 + lt * 4), hg: lerp(0.55, 0.65, lt / 4), windowFeed: 0.25, flicker: true, phone: 'none' }) },
  { a: 152, b: 156, draw: (ctx, lt) => sketchbookCloseUp(ctx, 4, prog(lt, 0.2, 3.6), lt) },

  // the night before: the phone lights up behind the door, the Feed comes back
  { a: 156, b: 172.2, draw: (ctx, lt) => camera(ctx, lerp(1.0, 1.12, lt / 16), 1100, 520, () => {
      const leak = lt > 2 ? 0.5 + 0.5 * pulse(lt, 0.8) : 0;
      deskRoom(ctx, lt, {
        pose: lt < 2 ? 'draw' : 'idle', face: lt < 2 ? 'determined' : lt < 9 ? 'tired' : 'sad', look: lt > 2.5 ? 1 : 0,
        clock: clockAt(1380 + lt), hg: 0.72, leak, feed: easeOut(prog(lt, 3.5, 6)), feedX: 1380, feedScale: 1.05, phone: 'none',
      });
    }) },

  // "not tonight." — the Feed shatters, the hourglass turns gold
  { a: 172.2, b: 180, noFadeIn: true, draw: (ctx, lt) => camera(ctx, 1.12 - 0.12 * easeOut(prog(lt, 3, 6)), 1100, 520, () => {
      const p = prog(lt, 2.8, 5.3);
      deskRoom(ctx, lt, { pose: lt < 5.5 ? 'idle' : 'draw', face: lt < 5.5 ? 'determined' : 'smile', look: lt < 3 ? 1 : 0,
        clock: clockAt(1396), hg: lt < 3 ? 0.72 : lerp(0.72, 1, prog(lt, 3, 5)), hgGold: lt > 3.5, leak: lt < 2.8 ? 0.8 : 0, phone: 'none' });
      if (lt < 2.8) { ctx.save(); ctx.translate(1380, DESK.floorY); ctx.scale(1.05, 1.05); feedVillain(ctx, 0, 0, lt, { appear: 1, reach: 0, cracked: prog(lt, 1.5, 2.8) * 1.5 }); ctx.restore(); }
      else feedShatter(ctx, 1380, DESK.floorY, p, lt, 1.05);
    }) },

  // the next contest: his drawing in the gold frame
  { a: 180, b: 200, draw: (ctx, lt) => camera(ctx, lerp(1.0, 1.08, lt / 20), 960, 400, () => {
      hallway(ctx, [
        { x: 160, y: 240, w: 200, h: 250, art: 4, label: 'Maya' }, { x: 430, y: 240, w: 200, h: 250, art: 9, label: 'Leo' },
        { x: 780, y: 150, w: 360, h: 460, art: { level: 5 }, label: 'TINY WARS', gold: true },
        { x: 1290, y: 240, w: 200, h: 250, art: 13, label: 'Sam' }, { x: 1560, y: 240, w: 200, h: 250, art: 6, label: 'Ria' },
      ]);
      const crowd = [[520, KIDS.maya, 'shock'], [760, KIDS.teacher, 'smile'], [1180, KIDS.friend, 'smile'], [1400, KIDS.sam, 'shock']];
      crowd.forEach(([cx, k, f], i) => withAlpha(ctx, prog(lt, 1 + i * 0.8, 2 + i * 0.8), () =>
        person(ctx, cx, 880, { ...k, face: f, lookY: -1, look: cx < 960 ? 1 : -1, s: 0.9 })));
      person(ctx, 1720, 880, { face: lt > 6 ? 'smile' : 'neutral', look: -1, s: 0.95 });
      withAlpha(ctx, prog(lt, 7, 9), () => hourglass(ctx, 1720, 140, 70, 1, lt));
    }) },

  // everyone scrolling — one kid looks up
  { a: 200, b: 218, draw: (ctx, lt) => {
      hallway(ctx, [{ x: 1160, y: 170, w: 300, h: 380, art: { level: 5 }, gold: true }]);
      for (let i = 0; i < 6; i++) { // walkers crossing right -> left, heads in phones
        const sp = 120 + 60 * rand(i), x = ((2300 + i * 380 - lt * sp) % 2400) - 200;
        const palette = [KIDS.maya, KIDS.friend, KIDS.sam, KIDS.teacher][i % 4];
        person(ctx, x, 880 + (i % 2) * 20, { ...palette, phone: true, walk: lt * 1.2 + i * 0.3, s: 0.8 + 0.1 * (i % 2) });
      }
      const kx = lerp(1900, 1310, easeOut(prog(lt, 0, 5.5)));
      const looking = lt > 6.5;
      person(ctx, kx, 900, { ...KIDS.kid, phone: !looking, walk: lt < 5.5 ? lt * 1.4 : null, s: 0.62,
        face: !looking ? 'neutral' : lt < 8.5 ? 'shock' : 'smile', lookY: looking ? -1.6 : 0, look: -0.6 });
      person(ctx, 300, 880, { face: lt > 9 ? 'smile' : 'neutral', look: 1, s: 0.95 });
    } },

  // dawn: he keeps drawing; phone face-down
  { a: 218, b: 232, draw: (ctx, lt) => camera(ctx, lerp(1.0, 1.05, lt / 14), 900, 520, () => {
      deskRoom(ctx, lt, { sky: 'dawn', pose: 'draw', face: 'smile', clock: clockAt(370 + lt), hg: 1, hgGold: true, phone: 'facedown', lamp: 0.1 });
      withAlpha(ctx, prog(lt, 7, 8.2) * (1 - prog(lt, 13.2, 14)), () => {
        ctx.save(); ctx.translate(W / 2, 250); ctx.rotate(-0.03);
        text(ctx, 'win tonight.', 0, 0, { size: 150, family: 'Brush', color: '#ff9a3c', glow: 'rgba(255,120,40,.6)' });
        ctx.restore();
      });
    }) },

  // end card
  { a: 232, b: 240, draw: (ctx, lt) => {
      text(ctx, 'TINY WARS.', W / 2, 330, { size: 120, family: 'Heavy', alpha: prog(lt, 0.2, 1.0) });
      hourglass(ctx, W / 2, 520, 90, 1, lt);
      text(ctx, 'If this hit you, put your phone down.', W / 2, 700, { size: 56, alpha: fade(lt, 0.8, 7.8, 0.4, 0.6) });
      text(ctx, 'Then subscribe.', W / 2, 790, { size: 56, color: PAL.amber, alpha: fade(lt, 3.6, 7.8, 0.4, 0.6) });
    } },
];

function clashSpark(ctx, x, y, r) {
  ctx.beginPath();
  for (let i = 0; i <= 20; i++) { const a = i / 20 * Math.PI * 2, rr_ = i % 2 ? r * 0.35 : r; i ? ctx.lineTo(x + Math.cos(a) * rr_, y + Math.sin(a) * rr_) : ctx.moveTo(x + rr_, y); }
  withGlow(ctx, PAL.feed, 30, () => fill(ctx, '#e9fbff'), 2);
}

FILM.render = function (ctx, t) {
  ctx.fillStyle = PAL.bg; ctx.fillRect(0, 0, W, H);
  playScenes(ctx, t, SCENES);
  captions(ctx, t, CAPS);
  vignette(ctx, 0.7);
};

// ------------------------------------------------------------------ sound design
const at = (base, list, kind, extra = {}) => list.map(s => ({ t: base + s, kind, ...extra }));
FILM.audio = {
  bpm: 84, seed: 11,
  music: [
    { a: 0, b: 8, mode: 'calm' },
    { a: 8, b: 14, mode: 'full' },
    { a: 14, b: 16.1, mode: 'silent', stop: 'tape' },
    { a: 16.1, b: 24, mode: 'muffled' },
    { a: 24, b: 28, mode: 'silent', stop: 'hard' },
    { a: 28, b: 58, mode: 'calm', fade: 1.5 },
    { a: 58, b: 70, mode: 'muffled' },
    { a: 70, b: 84, mode: 'full' },
    { a: 84, b: 91.2, mode: 'calm' },
    { a: 91.2, b: 116, mode: 'silent', stop: 'tape' },
    { a: 116, b: 125.4, mode: 'muffled', fade: 1.0 },
    { a: 125.4, b: 132, mode: 'calm', fade: 2.0 },
    { a: 132, b: 156, mode: 'full' },
    { a: 156, b: 175, mode: 'silent', stop: 'tape' },
    { a: 175, b: 200, mode: 'full' },
    { a: 200, b: 218, mode: 'calm' },
    { a: 218, b: 232, mode: 'full', fade: 1.0 },
    { a: 232, b: 240, mode: 'calm' },
  ],
  sfx: [
    // act 1
    { t: 0.5, kind: 'ping' }, { t: 2.6, kind: 'ping', pan: 0.6 }, { t: 5.1, kind: 'ping', pan: 0.4 },
    ...at(8, FEED_SWIPES, 'swipe'),
    { t: 14.3, kind: 'heartbeat', dur: 1.7 }, { t: 15.1, kind: 'riser', dur: 1.0 }, { t: 16.1, kind: 'impact' },
    { t: 16.1, kind: 'drone', dur: 7.9 },
    { t: 23.4, kind: 'riser', dur: 0.6 }, { t: 24, kind: 'impact', gain: 0.8 }, { t: 24, kind: 'ring', dur: 3.6 },
    { t: 28.3, kind: 'bell' }, { t: 32.6, kind: 'whoosh', dur: 0.4 },
    { t: 42, kind: 'scribble', dur: 6.5 },
    { t: 50.4, kind: 'buzz' }, { t: 52.2, kind: 'buzz' }, { t: 54.0, kind: 'buzz' },
    // act 2
    ...at(58, ART_SWIPES, 'swipe'),
    { t: 70, kind: 'drone', dur: 14 }, { t: 70.2, kind: 'ping' }, { t: 74.8, kind: 'ping' }, { t: 79.4, kind: 'ping' },
    { t: 86, kind: 'crowd', dur: 5, gain: 0.6 },
    { t: 91.4, kind: 'drone', dur: 11.6, gain: 0.25 }, { t: 94.5, kind: 'heartbeat', dur: 7, gain: 0.6 },
    { t: 101.0, kind: 'powerdown' },
    { t: 103.6, kind: 'heartbeat', dur: 11.5 }, { t: 108.4, kind: 'riser', dur: 1.2 }, { t: 109.6, kind: 'impact', gain: 0.6 },
    { t: 110.6, kind: 'ring', dur: 5.4 },
    // act 3
    { t: 116, kind: 'drone', dur: 9.4 },
    { t: 120.6, kind: 'door', gain: 0.4 },
    { t: 125.4, kind: 'door' }, { t: 125.4, kind: 'snap' }, { t: 125.4, kind: 'impact', gain: 0.7 },
    { t: 132.4, kind: 'scribble', dur: 5 }, { t: 138, kind: 'scribble', dur: 3.8 }, { t: 142.4, kind: 'scribble', dur: 5 },
    { t: 148, kind: 'scribble', dur: 3.8 }, { t: 152.3, kind: 'scribble', dur: 3.4 },
    { t: 158.2, kind: 'buzz' }, { t: 160.6, kind: 'buzz' }, { t: 163.0, kind: 'buzz' }, { t: 166.0, kind: 'buzz' },
    { t: 159.5, kind: 'heartbeat', dur: 13 }, { t: 159.5, kind: 'drone', dur: 15 },
    { t: 173.8, kind: 'riser', dur: 1.2 }, { t: 175, kind: 'impact' }, { t: 175, kind: 'shatter' },
    { t: 181, kind: 'crowd', dur: 11 },
    { t: 218.5, kind: 'scribble', dur: 9 },
    { t: 232.2, kind: 'bell', gain: 0.6 },
  ],
};
