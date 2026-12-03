// @include films/doomscrolling/film.js
// @include engine/short.js
// SHORT #1 — "Your phone is holding you." 9:16, 33 s, hook-first (see CLAUDE.md hook rules).

makeShort({
  duration: 33,
  clips: [
    { a: 0,    b: 5.5,  scene: 14,    l0: 1.4, cropX: 170 },  // the Feed grabs the phone
    { a: 5.5,  b: 9.5,  scene: 8,     l0: 0.4, cropX: 528 },  // swipe swipe swipe
    { a: 9.5,  b: 16,   scene: 103,   l0: 4.5, cropX: 528 },  // black screen reflection
    { a: 16,   b: 23.5, scene: 116,   l0: 3.0, cropX: 860 },  // he puts the phone out, cable snaps
    { a: 23.5, b: 29.5, scene: 172.2, l0: 0.0, cropX: 800 },  // "not tonight." — shatter
  ],
  cards: [{ a: 29.5, b: 33, draw: endCard('EVERY NIGHT IS', 'A TINY WAR.') }],
  caps: [
    { a: 0.15, b: 2.8, text: 'He thought he was holding the phone.' },
    { a: 2.9, b: 5.4, text: 'It was holding him.' },
    { a: 5.7, b: 9.3, text: 'Swipe. Laugh. Swipe. Forget.' },
    { a: 10.0, b: 12.8, text: "The feed wasn't showing him the world." },
    { a: 13.0, b: 15.8, text: 'It was taking his.' },
    { a: 20.2, b: 23.3, text: 'Night one was the hardest.' },
    { a: 24.0, b: 26.6, text: '"not tonight."', color: PAL.amber },
  ],
  whispers: [
    { a: 1.4, b: 5.3, text: "you're not tired yet." },
    { a: 16.4, b: 19.8, text: "you'll miss everything." },
  ],
  top: t => t < 16 ? [['YOUR PHONE IS'], ['HOLDING YOU.', '#ff4d4d']]
    : t < 29.5 ? [['HOW HE'], ['FOUGHT BACK.', PAL.amber]] : null,
});

// ---- sound: hit at 0, cuts on every turn
const sw = FEED_SWIPES.filter(s => s >= 0.4 && s < 4.4).map(s => ({ t: 5.5 + s - 0.4, kind: 'swipe' }));
FILM.audio = {
  bpm: 84, seed: 21,
  music: [
    { a: 0, b: 5.5, mode: 'muffled' },
    { a: 5.5, b: 9.5, mode: 'full' },
    { a: 9.5, b: 16, mode: 'silent', stop: 'tape' },
    { a: 16, b: 22.4, mode: 'muffled' },
    { a: 22.4, b: 23.5, mode: 'calm' },
    { a: 23.5, b: 26.3, mode: 'silent', stop: 'hard' },
    { a: 26.3, b: 33, mode: 'full' },
  ],
  sfx: [
    { t: 0.0, kind: 'impact' }, { t: 0.0, kind: 'drone', dur: 5.4 }, { t: 0.4, kind: 'heartbeat', dur: 4.8 },
    ...sw,
    { t: 9.6, kind: 'heartbeat', dur: 6.2 }, { t: 9.6, kind: 'drone', dur: 6.4, gain: 0.4 },
    { t: 11.8, kind: 'riser', dur: 1.2 }, { t: 13.0, kind: 'impact', gain: 0.7 }, { t: 13.0, kind: 'ring', dur: 3 },
    { t: 16.0, kind: 'drone', dur: 6.4 }, { t: 17.5, kind: 'door', gain: 0.4 },
    { t: 21.6, kind: 'riser', dur: 0.8 }, { t: 22.4, kind: 'door' }, { t: 22.4, kind: 'snap' }, { t: 22.4, kind: 'impact', gain: 0.7 },
    { t: 23.6, kind: 'heartbeat', dur: 2.6 }, { t: 25.1, kind: 'riser', dur: 1.2 }, { t: 26.3, kind: 'impact' }, { t: 26.3, kind: 'shatter' },
    { t: 29.6, kind: 'bell', gain: 0.6 },
  ],
};
