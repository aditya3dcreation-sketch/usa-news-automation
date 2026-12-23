/* node --test circuit-snap/test/engine.test.js */
const test = require('node:test');
const assert = require('node:assert');
const E = require('../js/engine.js');

/* A middling player: looks one move ahead and sometimes plays carelessly. */
function botMove(g, noise = 6) {
  let best = null, top = -Infinity;
  for (const src of [0, 1, 2, 'hold']) {
    const p = E.pieceAt(g, src);
    if (!p) continue;
    const s = E.SHAPES[p.s];
    for (const [x, y] of E.spots(g.cells, s)) {
      const r = E.drop(g.cells, s, x, y, 1);
      const v = (r.lines.rows.length + r.lines.cols.length) * 30 + E.touch(g.cells, s, x, y) + s.size + Math.random() * noise;
      if (v > top) { top = v; best = [src, x, y]; }
    }
  }
  if (best) return E.place(g, ...best);
  for (const src of [0, 1, 2]) if (E.canHold(g, src) && g.tray.filter(Boolean).length === 1) return E.hold(g, src);
  for (const src of [0, 1, 2, 'hold']) if (E.canRotate(g, src)) return E.rotate(g, src);
  return null;
}
function play(g, max = 3000) {
  let moves = 0;
  while (g.status === 'play' && moves++ < max) assert.ok(botMove(g), 'status says play but no move exists');
  return moves;
}

test('every dealt tray can be placed completely, on boards of any fullness', () => {
  for (let n = 0; n < 1500; n++) {
    const g = E.newGame({ seed: n, assist: n % 3 === 0 });
    g.score = n * 20;
    const fill = (n % 95) / 100;
    g.cells = g.cells.map(() => (Math.random() < fill ? 1 : 0));
    for (let i = 0; i < E.N; i++) { g.cells[i * E.N + ((i * 4) % E.N)] = 0; } // one gap per row and column
    const plan = E.deal(g);
    let cells = g.cells;
    assert.equal(plan.length, 3);
    assert.deepEqual(new Set(plan.map(p => p.piece)), new Set(g.tray));
    for (const { piece, x, y } of plan) {
      assert.ok(E.canPlace(cells, E.SHAPES[piece.s], x, y));
      cells = E.drop(cells, E.SHAPES[piece.s], x, y, 1).cells;
    }
  }
});

test('rotation cycles return to the start', () => {
  for (const s of E.SHAPES) {
    let t = s, n = 0;
    do { t = E.SHAPES[t.next]; n++; } while (t !== s && n < 9);
    assert.ok(n === 1 || n === 2 || n === 4, s.fam);
  }
});

test('row and column clear together, score, combo and node charge', () => {
  const g = E.newGame({ seed: 5 });
  g.cells.fill(0);
  for (let i = 1; i < 9; i++) { g.cells[i] = 1; g.cells[i * 9] = 2; }
  g.nodes = [3];
  g.tray = [{ s: 0, c: 1 }, { s: 0, c: 1 }, null];
  const r = E.place(g, 0, 0, 0);
  assert.equal(r.count, 2);
  assert.equal(r.gained, 1 + 270 + 300); // chip, two lines +50%, empty board
  assert.equal(r.blackout, true);
  assert.equal(g.charge, 1);
  assert.equal(g.combo, 1);
  assert.equal(g.nodes.length, 3);
});

test('combo breaks after a tray without a clear', () => {
  const g = E.newGame({ seed: 9 });
  g.cells.fill(0); g.combo = 4; g.trayCleared = false;
  g.tray = [{ s: 0, c: 1 }, null, null];
  assert.equal(E.place(g, 0, 4, 4).dealt, true);
  assert.equal(g.combo, 0);
});

test('rotate and hold cost 3 charges; symmetric pieces cannot be turned', () => {
  const g = E.newGame({ seed: 2, charge: 6 });
  const line = E.SHAPES.find(s => s.fam === 'line3'), sq = E.SHAPES.find(s => s.fam === 'square2');
  g.tray = [{ s: line.id, c: 1 }, { s: sq.id, c: 1 }, null];
  assert.equal(E.rotate(g, 1), false);
  assert.equal(E.rotate(g, 0), true);
  assert.equal(E.SHAPES[g.tray[0].s].h, 3);
  assert.ok(E.hold(g, 1));
  assert.equal(g.charge, 0);
  assert.equal(E.hold(g, 0), null);
});

test('continue works once and always gives a playable board', () => {
  let seen = 0;
  for (let n = 0; n < 60; n++) {
    const g = E.newGame({ seed: 100 + n });
    play(g);
    if (g.status !== 'over') continue;
    seen++;
    assert.ok(E.revive(g));
    assert.equal(g.status, 'play');
    assert.equal(E.options(g), 'move');
    g.status = 'over';
    assert.equal(E.revive(g), null);
  }
  assert.ok(seen > 20);
});

test('a saved run resumes identically', () => {
  const a = E.newGame({ seed: 77 }), b = JSON.parse(JSON.stringify(a));
  for (let i = 0; i < 12 && a.status === 'play'; i++) {
    const src = [0, 1, 2].find(k => a.tray[k] && E.fits(a.cells, E.SHAPES[a.tray[k].s]));
    if (src === undefined) break;
    const [x, y] = E.spots(a.cells, E.SHAPES[a.tray[src].s])[0];
    E.place(a, src, x, y); E.place(b, src, x, y);
  }
  assert.deepEqual(a, b);
});

test('every city block and a month of dailies can be won', t => {
  const rate = make => { let w = 0; for (let i = 0; i < 12; i++) { const g = make(); play(g); if (g.status === 'won') w++; } return w; };
  const levels = [], days = [];
  for (let n = 1; n <= E.LEVELS; n++) levels.push(rate(() => E.newGame({ mode: 'level', level: n })));
  for (let d = 1; d <= 30; d++) days.push(rate(() => E.newGame({ mode: 'daily', seed: 20270100 + d })));
  t.diagnostic('level wins of 12: ' + levels.join(' '));
  t.diagnostic('daily wins of 12: ' + days.join(' '));
  assert.ok(levels.every(Boolean));
  assert.ok(days.every(Boolean));
});

test('endless run length', t => {
  const s = [];
  for (let i = 0; i < 80; i++) { const g = E.newGame({ seed: i * 7 }); const m = play(g); s.push([g.score, m]); }
  s.sort((a, b) => a[0] - b[0]);
  t.diagnostic(`score p10 ${s[8]} median ${s[40]} p90 ${s[72]} (score,moves)`);
  assert.ok(s[40][1] > 20);
});
