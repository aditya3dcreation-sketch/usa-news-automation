// @include films/doomscrolling/film.js
// @include engine/short.js
// SHORT #2 — "The empty frame." 9:16, 35 s. Hook: his empty frame on contest day, then
// "14 days earlier" — where did the days go?

makeShort({
  duration: 35,
  clips: [
    { a: 0,    b: 4.2,  scene: 84,  l0: 4.5, cropX: 548 },  // contest day: his frame is empty (shock, zoom)
    { a: 5.4,  b: 10,   scene: 28,  l0: 0.3, cropX: 528 },  // classroom: ART CONTEST in 14 days
    { a: 10,   b: 15,   scene: 50,  l0: 0.3, cropX: 280 },  // he sits to draw — the phone buzzes
    { a: 15,   b: 21,   scene: 58,  l0: 0.5, cropX: 528 },  // everyone else's art
    { a: 21,   b: 23,   scene: 70,  l0: 0.5, cropX: 170 },  // DAY 3
    { a: 23,   b: 25,   scene: 74.6, l0: 0.5, cropX: 170 }, // DAY 7
    { a: 25,   b: 27,   scene: 79.2, l0: 0.5, cropX: 170 }, // DAY 12
    { a: 27,   b: 31,   scene: 84,  l0: 8.5, cropX: 548 },  // back to the empty frame
  ],
  cards: [
    { a: 4.2, b: 5.4, draw: bridgeCard('14 DAYS EARLIER') },
    { a: 31, b: 35, draw: endCard('SEE HOW HE', 'WON THEM BACK.') },
  ],
  says: [{ a: 0.1, b: 2.4, text: "where's yours?" }],
  caps: [
    { a: 1.2, b: 4.0, text: 'He had nothing to show.' },
    { a: 5.6, b: 7.8, text: 'Art contest. 14 days.' },
    { a: 7.9, b: 9.9, text: 'He used to draw every day.' },
    { a: 10.2, b: 12.6, text: 'He sat down to draw.' },
    { a: 15.3, b: 18.0, text: 'Everyone was better than him.' },
    { a: 21.1, b: 24.9, text: 'Every night: "just one more video."' },
    { a: 25.1, b: 26.9, text: 'The sketchbook stayed empty.' },
    { a: 27.2, b: 29.0, text: "It didn't take an hour." },
    { a: 29.1, b: 30.9, text: 'It took 14 days.' },
  ],
  whispers: [
    { a: 11.4, b: 14.8, text: 'just check once.' },
    { a: 18.2, b: 20.8, text: 'why even try?' },
  ],
  top: t => {
    if (t < 4.2 || (t >= 27 && t < 31)) return [['HE HAD 14 DAYS.'], ['HE DREW NOTHING.', '#ff4d4d']];
    if (t >= 21 && t < 27) return [['WHERE DID THEY GO?'], [t < 23 ? 'DAY 3' : t < 25 ? 'DAY 7' : 'DAY 12', '#ff4d4d', 140]];
    if (t >= 5.4 && t < 21) return [['HE HAD 14 DAYS.'], ['WHERE DID THEY GO?', PAL.amber]];
    return null;
  },
});

const sw2 = ART_SWIPES.filter(s => s >= 0.5 && s < 6.5).map(s => ({ t: 15 + s - 0.5, kind: 'swipe' }));
FILM.audio = {
  bpm: 84, seed: 22,
  music: [
    { a: 0, b: 4.2, mode: 'muffled' },
    { a: 4.2, b: 5.4, mode: 'silent', stop: 'tape' },
    { a: 5.4, b: 15, mode: 'calm' },
    { a: 15, b: 21, mode: 'muffled' },
    { a: 21, b: 27, mode: 'full' },
    { a: 27, b: 31, mode: 'silent', stop: 'hard' },
    { a: 31, b: 35, mode: 'calm' },
  ],
  sfx: [
    { t: 0.0, kind: 'impact' }, { t: 0.0, kind: 'crowd', dur: 4, gain: 0.5 }, { t: 1.0, kind: 'heartbeat', dur: 3 },
    { t: 4.2, kind: 'whoosh', dur: 0.5 },
    { t: 5.5, kind: 'bell' },
    { t: 10.7, kind: 'buzz' }, { t: 12.5, kind: 'buzz' }, { t: 14.3, kind: 'buzz' },
    ...sw2,
    { t: 21, kind: 'drone', dur: 6 }, { t: 21.05, kind: 'ping' }, { t: 23.05, kind: 'ping' }, { t: 25.05, kind: 'ping' },
    { t: 27, kind: 'impact', gain: 0.7 }, { t: 27, kind: 'ring', dur: 3.8 }, { t: 27.3, kind: 'heartbeat', dur: 3.6 },
    { t: 31.1, kind: 'bell', gain: 0.6 },
  ],
};
