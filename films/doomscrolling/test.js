// DOOMSCROLLING - 20 second style test (opening of the film).
// Scene 1: 1 AM in bed, scrolling.  Scene 2: phone close-up, endless feed.
// Scene 3: the Feed appears and drains his hours.  Scene 4: title card.

const FILM = {
  fps: 30,
  duration: 20,
};

// Sound design (see tools/sound.py). Silence is a tool: the music dies when the Feed shows up.
const SWIPES = [0.5, 1.3, 2.0, 2.6, 3.1, 3.5, 3.85];
FILM.audio = {
  bpm: 84, seed: 7,
  music: [
    { a: 0, b: 6.2, mode: 'calm' },
    { a: 6.2, b: 10.5, mode: 'full' },                    // beat kicks in with the scrolling
    { a: 10.5, b: 12.6, mode: 'silent', stop: 'tape' },   // music dies -> only his heartbeat
    { a: 12.6, b: 17.2, mode: 'muffled' },                // cable connects: world goes under water
    { a: 17.2, b: 20, mode: 'silent', stop: 'hard' },     // hard cut to the title
  ],
  sfx: [
    { t: 0.4, kind: 'ping' }, { t: 2.3, kind: 'ping', pan: 0.6 }, { t: 4.6, kind: 'ping', pan: 0.4 },
    ...SWIPES.map(s => ({ t: 6.2 + s, kind: 'swipe' })),
    { t: 10.8, kind: 'heartbeat', dur: 1.7 },
    { t: 11.6, kind: 'riser', dur: 1.0 },
    { t: 12.6, kind: 'impact' },
    { t: 12.6, kind: 'drone', dur: 4.6 },
    { t: 16.6, kind: 'riser', dur: 0.6 },
    { t: 17.2, kind: 'impact', gain: 0.8 },
    { t: 17.2, kind: 'ring', dur: 2.7 },
  ],
};

const ROOM = { floorY: 880, bedX: 640, bedW: 1060 };

const CAPS = [
  { kind: 'sub', a: 0.6, b: 3.2, text: '1 AM. "Just one more video."' },
  { kind: 'sub', a: 3.4, b: 6.0, text: 'That was two hours ago.' },
  { kind: 'sub', a: 6.5, b: 10.3, text: 'Swipe. Laugh. Swipe. Forget.' },
  { kind: 'label', a: 0.0, b: 6.0, text: 'SCHOOL NIGHT' },
  { kind: 'sub', a: 12.6, b: 15.0, text: 'He thought he was holding the phone.' },
  { kind: 'whisper', a: 14.3, b: 17.0, text: "you're not tired yet.", x: 470, y: 230 },
  { kind: 'sub', a: 15.2, b: 17.0, text: 'It was holding him.' },
];

function clockAt(min) {
  const h = Math.floor(min / 60) % 12 || 12, m = Math.floor(min % 60);
  return `${h}:${String(m).padStart(2, '0')}`;
}

// Shared bedroom. opts: minutes (clock), hg (hourglass 0..1), villain (0..1), cable (0..1)
function bedroom(ctx, t, { minutes, hg, villain = 0, cable = 0, face = 'tired' }) {
  const { floorY, bedX, bedW } = ROOM;
  floor(ctx, floorY);
  windowFrame(ctx, 1240, 150, 330, 270);
  nightstand(ctx, 420, floorY);
  digitalClock(ctx, 435, floorY - 232, clockAt(minutes));
  const blink = (t % 3.7) > 3.55;
  const hero = heroInBed(ctx, bedX, floorY, bedW, { face, blink, lit: 0.85 + 0.15 * Math.sin(t * 7), t });
  // the hourglass meter + hours lost
  const [hx, hy] = hero.head;
  hourglass(ctx, hx + 10, hy - 270, 80, hg, t);
  const lost = Math.max(0, minutes - 60);
  text(ctx, `${Math.floor(lost / 60)}h ${String(Math.floor(lost % 60)).padStart(2, '0')}m gone`, hx + 70, hy - 270,
    { size: 34, align: 'left', color: hg < 0.25 ? PAL.danger : PAL.amber });
  const v = feedVillain(ctx, 250, floorY, t, { appear: villain, reach: cable });
  if (v && cable > 0) stealCable(ctx, v.hand, hero.phone, t, { appear: cable, speed: 0.45 });
  return hero;
}

FILM.render = function (ctx, t) {
  ctx.fillStyle = PAL.bg; ctx.fillRect(0, 0, W, H);

  playScenes(ctx, t, [
    { a: 0, b: 6.2, noFadeIn: false, draw: (ctx, lt) => camera(ctx, lerp(1.0, 1.05, lt / 6.2), 1000, 650, () =>
        bedroom(ctx, lt, { minutes: lerp(60, 167, easeInOut(prog(lt, 0, 6))), hg: lerp(0.8, 0.5, lt / 6) })) },

    { a: 6.2, b: 10.6, draw: (ctx, lt) => camera(ctx, lerp(1.0, 1.06, lt / 4.4), W / 2, 500, () =>
        phoneCloseUp(ctx, lt, [0.5, 1.3, 2.0, 2.6, 3.1, 3.5, 3.85], clockAt(211 + lt * 4))) },

    { a: 10.6, b: 17.2, draw: (ctx, lt) => camera(ctx, lerp(1.05, 1.0, easeOut(prog(lt, 0, 6.6))), 900, 650, () =>
        bedroom(ctx, lt, {
          minutes: lerp(225, 290, lt / 6.6),
          hg: lerp(0.45, 0.06, easeInOut(prog(lt, 1.8, 6.4))),
          villain: easeOut(prog(lt, 0.4, 2.2)),
          cable: easeInOut(prog(lt, 1.8, 2.8)),
        })) },

    { a: 17.2, b: 20.0, draw: (ctx, lt) => {
        const on = prog(lt, 0.2, 1.0), flick = lt < 1.0 && rand(Math.floor(lt * 30)) < 0.35 ? 0.3 : 1;
        text(ctx, 'DOOMSCROLLING', W / 2, H / 2 - 20, { size: 130, color: '#e9fbff', glow: PAL.feed, alpha: on * flick, spacing: 10 });
        text(ctx, 'a short film', W / 2, H / 2 + 80, { size: 40, color: '#9aa1ad', alpha: prog(lt, 1.0, 1.6) });
      } },
  ]);

  captions(ctx, t, CAPS);
  vignette(ctx, 0.7);
};
