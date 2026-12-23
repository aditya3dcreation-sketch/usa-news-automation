/* Game rules only: no drawing, no DOM. Runs in the browser and in Node (see test/). */
const Engine = (() => {
  const N = 9, CELLS = N * N, COST = 3, MAX_CHARGE = 9, NODES = 3, LEVELS = 40;

  // ---------- Seeded random. The state lives in the game, so a saved run resumes exactly. ----------
  function rnd(g) {
    g.rng = (g.rng + 0x6D2B79F5) | 0;
    let t = Math.imul(g.rng ^ (g.rng >>> 15), 1 | g.rng);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }
  const pick = (g, list) => list[Math.floor(rnd(g) * list.length)];

  // ---------- Shapes. Every orientation is its own piece. ----------
  // ease: +1 gets more common in easy deals, -1 gets more common in hard deals
  const FAMILIES = [
    ['dot', ['#'], 0.3, 1], ['line2', ['##'], 1, 1], ['line3', ['###'], 1.3, 1],
    ['line4', ['####'], 1.2, 0], ['line5', ['#####'], 1, -1],
    ['square2', ['##', '##'], 1.3, 0], ['square3', ['###', '###', '###'], 0.9, -1],
    ['L', ['#.', '#.', '##'], 1.2, 0], ['J', ['.#', '.#', '##'], 1.2, 0],
    ['T', ['###', '.#.'], 1.2, -1], ['S', ['.##', '##.'], 0.7, -1], ['Z', ['##.', '.##'], 0.7, -1],
    ['corner3', ['#.', '##'], 1.2, 1], ['corner5', ['#..', '#..', '###'], 1.2, -1],
  ];
  const SHAPES = [];
  {
    const keyOf = c => c.map(p => p.join()).sort().join(' ');
    for (const [fam, rows, weight, ease] of FAMILIES) {
      const seen = [];
      let cells = rows.flatMap((r, y) => [...r].flatMap((ch, x) => (ch === '#' ? [[x, y]] : [])));
      for (let turn = 0; turn < 4; turn++) {
        if (!seen.some(s => s.key === keyOf(cells))) {
          seen.push({
            id: SHAPES.length + seen.length, fam, ease, cells, key: keyOf(cells), size: cells.length,
            w: Math.max(...cells.map(c => c[0])) + 1, h: Math.max(...cells.map(c => c[1])) + 1,
          });
        }
        const h = Math.max(...cells.map(c => c[1])) + 1;
        cells = cells.map(([x, y]) => [h - 1 - y, x]); // 90 degrees clockwise
      }
      seen.forEach((s, i) => { s.weight = weight / seen.length; s.next = seen[(i + 1) % seen.length].id; });
      SHAPES.push(...seen);
    }
  }

  // ---------- Board ----------
  function canPlace(cells, shape, x, y) {
    if (x < 0 || y < 0 || x + shape.w > N || y + shape.h > N) return false;
    for (const [cx, cy] of shape.cells) if (cells[(y + cy) * N + x + cx]) return false;
    return true;
  }
  function spots(cells, shape) {
    const out = [];
    for (let y = 0; y + shape.h <= N; y++)
      for (let x = 0; x + shape.w <= N; x++) if (canPlace(cells, shape, x, y)) out.push([x, y]);
    return out;
  }
  function fits(cells, shape) {
    for (let y = 0; y + shape.h <= N; y++)
      for (let x = 0; x + shape.w <= N; x++) if (canPlace(cells, shape, x, y)) return true;
    return false;
  }
  function fullLines(cells) {
    const rows = [], cols = [];
    for (let i = 0; i < N; i++) {
      let r = true, c = true;
      for (let j = 0; j < N; j++) { if (!cells[i * N + j]) r = false; if (!cells[j * N + i]) c = false; }
      if (r) rows.push(i);
      if (c) cols.push(i);
    }
    return { rows, cols };
  }
  const lineCells = ({ rows, cols }) => {
    const set = new Set();
    for (const r of rows) for (let i = 0; i < N; i++) set.add(r * N + i);
    for (const c of cols) for (let i = 0; i < N; i++) set.add(i * N + c);
    return [...set];
  };
  /** Board after a placement, with completed lines removed. */
  function drop(cells, shape, x, y, colour) {
    const next = cells.slice();
    for (const [cx, cy] of shape.cells) next[(y + cy) * N + x + cx] = colour;
    const lines = fullLines(next), cleared = lineCells(lines);
    const removed = cleared.map(i => ({ i, c: next[i] }));
    for (const i of cleared) next[i] = 0;
    return { cells: next, lines, removed };
  }

  // ---------- Fair dealer ----------
  /* The three pieces are chosen one after another on a copy of the board: each new piece must fit
     after the previous ones were placed. So every tray, always, has at least one order and set of
     positions in which all three fit. After clears a board is never full, so the 1x1 is always a
     valid last resort. Neither the best score nor ads are an input here. */
  function touch(cells, shape, x, y) {
    let n = 0;
    for (const [cx, cy] of shape.cells)
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const a = x + cx + dx, b = y + cy + dy;
        if (a < 0 || b < 0 || a >= N || b >= N || cells[b * N + a]) n++;
      }
    return n;
  }
  function goodSpot(g, cells, shape) {
    let best = null, top = -1;
    for (const [x, y] of spots(cells, shape)) {
      const { lines } = drop(cells, shape, x, y, 1);
      const v = (lines.rows.length + lines.cols.length) * 100 + touch(cells, shape, x, y) + rnd(g);
      if (v > top) { top = v; best = [x, y]; }
    }
    return best;
  }
  function difficulty(g) {
    let d = g.mode === 'level' ? 0.1 + 0.5 * g.level / LEVELS : g.mode === 'daily' ? 0.45 : Math.min(1, 0.2 + g.score / 12000);
    if (g.assist) d = Math.max(0, d - 0.5);
    return d;
  }
  function deal(g) {
    const d = difficulty(g), tray = [], plan = [];
    let cells = g.cells;
    for (let k = 0; k < 3; k++) {
      const options = SHAPES.filter(s => fits(cells, s) && !(k === 2 && tray[0].s === s.id && tray[1].s === s.id));
      const list = options.length ? options : [SHAPES[0]];
      const w = list.map(s => s.weight * (s.ease > 0 ? 1.6 - 1.45 * d : s.ease < 0 ? 0.4 + 3 * d : 1));
      let r = rnd(g) * w.reduce((a, b) => a + b, 0), i = 0;
      while (i < list.length - 1 && (r -= w[i]) > 0) i++;
      const s = list[i], [x, y] = goodSpot(g, cells, s);
      const piece = { s: s.id, c: 1 + Math.floor(rnd(g) * 3) };
      tray.push(piece);
      plan.push({ piece, x, y });
      cells = drop(cells, s, x, y, 1).cells;
    }
    for (let i = 2; i > 0; i--) { const j = Math.floor(rnd(g) * (i + 1)); [tray[i], tray[j]] = [tray[j], tray[i]]; }
    g.tray = tray;
    g.trayCleared = false;
    return plan; // the proof that this tray is solvable; used by the tests
  }

  // ---------- Setup ----------
  function seedBoard(g, count) {
    let guard = 0;
    while (count > 0 && guard++ < 400) {
      const x = Math.floor(rnd(g) * 5), y = Math.floor(rnd(g) * N), c = 1 + Math.floor(rnd(g) * 3);
      const put = [...new Set([y * N + x, y * N + (N - 1 - x)])];
      if (g.cells[put[0]]) continue;
      const next = g.cells.slice();
      for (const i of put) next[i] = c;
      // leave at least two gaps per line so that nothing starts almost finished
      const row = next.slice(y * N, y * N + N).filter(Boolean).length;
      const col = next.filter((v, i) => v && i % N === x).length;
      if (row > N - 3 || col > N - 3) continue;
      g.cells = next;
      count -= put.length;
    }
  }
  function topUpNodes(g) {
    while (g.nodes.length < NODES) {
      const free = [];
      for (let i = 0; i < CELLS; i++) if (!g.cells[i] && !g.nodes.includes(i)) free.push(i);
      if (!free.length) return;
      g.nodes.push(pick(g, free));
    }
  }
  function levelSpec(n) {
    const both = n % 5 === 0;
    return {
      seed: 7000 + n * 131, chips: n < 3 ? 0 : Math.min(30, 4 + Math.round(n * 0.65)),
      nodes: both || n % 2 === 1 ? 2 + Math.round(n * 0.3) : 0,
      score: both || n % 2 === 0 ? 300 + n * 60 : 0,
    };
  }
  /** key is YYYYMMDD in the player's own time zone. */
  function dailySpec(key) {
    const g = { rng: key };
    for (let i = 0; i < 5; i++) rnd(g);
    const byNodes = rnd(g) < 0.5;
    return {
      seed: key, chips: 14 + Math.floor(rnd(g) * 10),
      nodes: byNodes ? 8 + Math.floor(rnd(g) * 5) : 0, score: byNodes ? 0 : 1500 + 100 * Math.floor(rnd(g) * 11),
    };
  }
  function newGame({ mode = 'endless', level = 0, seed = 1, assist = false, charge = 0 } = {}) {
    const spec = mode === 'level' ? levelSpec(level) : mode === 'daily' ? dailySpec(seed) : { seed, chips: 0, nodes: 0, score: 0 };
    const g = {
      v: 1, mode, level, seed: spec.seed, rng: spec.seed | 0, assist: assist && mode !== 'daily',
      cells: Array(CELLS).fill(0), nodes: [], tray: [null, null, null], hold: null,
      charge, score: 0, combo: 0, bestCombo: 0, trayCleared: false, collected: 0, lines: 0,
      goal: { nodes: spec.nodes, score: spec.score }, continued: false, status: 'play',
    };
    seedBoard(g, spec.chips);
    topUpNodes(g);
    deal(g);
    return g;
  }

  // ---------- Moves. src is 0, 1, 2 (tray) or 'hold'. ----------
  const pieceAt = (g, src) => (src === 'hold' ? g.hold : g.tray[src]);
  const setPiece = (g, src, p) => { if (src === 'hold') g.hold = p; else g.tray[src] = p; };
  const trayCount = g => g.tray.filter(Boolean).length;

  function nextTrayIfEmpty(g) {
    if (trayCount(g)) return false;
    if (!g.trayCleared) g.combo = 0;
    deal(g);
    return true;
  }
  const goalMet = g => (g.goal.nodes || g.goal.score) && g.collected >= g.goal.nodes && g.score >= g.goal.score;

  function place(g, src, x, y) {
    const p = pieceAt(g, src);
    if (g.status !== 'play' || !p || !canPlace(g.cells, SHAPES[p.s], x, y)) return null;
    const shape = SHAPES[p.s], res = drop(g.cells, shape, x, y, p.c);
    const placed = shape.cells.map(([cx, cy]) => (y + cy) * N + x + cx);
    const n = res.lines.rows.length + res.lines.cols.length;
    g.cells = res.cells;
    setPiece(g, src, null);

    let gained = shape.size, nodesHit = [];
    if (n) {
      g.combo++;
      g.bestCombo = Math.max(g.bestCombo, g.combo);
      g.trayCleared = true;
      g.lines += n;
      const multi = n === 1 ? 1 : n === 2 ? 1.5 : n === 3 ? 2 : 3;
      gained += Math.round(90 * n * multi * (1 + 0.1 * (g.combo - 1)));
      nodesHit = res.removed.map(r => r.i).filter(i => g.nodes.includes(i));
      g.nodes = g.nodes.filter(i => !nodesHit.includes(i));
      g.collected += nodesHit.length;
      g.charge = Math.min(MAX_CHARGE, g.charge + nodesHit.length);
    }
    const blackout = n > 0 && g.cells.every(c => !c);
    if (blackout) gained += 300;
    g.score += gained;
    topUpNodes(g);
    const won = goalMet(g);
    let dealt = false;
    if (won) g.status = 'won';
    else { dealt = nextTrayIfEmpty(g); settle(g); }
    return { placed, colour: p.c, lines: res.lines, count: n, removed: res.removed, gained, nodesHit, blackout, dealt, combo: g.combo };
  }
  function canRotate(g, src) {
    const p = pieceAt(g, src);
    return !!p && g.status === 'play' && g.charge >= COST && SHAPES[p.s].next !== p.s;
  }
  function rotate(g, src) {
    if (!canRotate(g, src)) return false;
    const p = pieceAt(g, src);
    setPiece(g, src, { s: SHAPES[p.s].next, c: p.c });
    g.charge -= COST;
    settle(g);
    return true;
  }
  const canHold = (g, src) => g.status === 'play' && src !== 'hold' && !!g.tray[src] && !g.hold && g.charge >= COST;
  function hold(g, src) {
    if (!canHold(g, src)) return null;
    g.hold = g.tray[src];
    g.tray[src] = null;
    g.charge -= COST;
    const dealt = nextTrayIfEmpty(g);
    settle(g);
    return { dealt };
  }

  /** 'move' = something fits, 'charge' = only rotate or hold can help, 'none' = stuck. */
  function options(g) {
    const pieces = [...g.tray, g.hold].filter(Boolean);
    if (pieces.some(p => fits(g.cells, SHAPES[p.s]))) return 'move';
    const turns = Math.floor(g.charge / COST);
    for (const p of pieces) {
      let s = SHAPES[p.s];
      for (let t = 0; t < Math.min(3, turns); t++) { s = SHAPES[s.next]; if (fits(g.cells, s)) return 'charge'; }
    }
    // holding the last tray piece brings a new tray, and a new tray always fits
    if (!g.hold && turns >= 1 && trayCount(g) === 1) return 'charge';
    return 'none';
  }
  function settle(g) { if (g.status === 'play' && options(g) === 'none') g.status = 'over'; }

  /** Rewarded continue, once per run: the four fullest lines are removed and a fair tray is dealt. */
  function revive(g) {
    if (g.status !== 'over' || g.continued) return null;
    const lines = { rows: [], cols: [] };
    const cells = g.cells.slice(), all = [];
    for (let k = 0; k < 4; k++) {
      let best = null, top = 0;
      for (let i = 0; i < N; i++) {
        let r = 0, c = 0;
        for (let j = 0; j < N; j++) { if (cells[i * N + j]) r++; if (cells[j * N + i]) c++; }
        if (r > top) { top = r; best = ['rows', i]; }
        if (c > top) { top = c; best = ['cols', i]; }
      }
      if (!best) break;
      lines[best[0]].push(best[1]);
      for (const i of lineCells({ rows: [], cols: [], [best[0]]: [best[1]] })) if (cells[i]) { all.push({ i, c: cells[i] }); cells[i] = 0; }
    }
    g.cells = cells;
    g.continued = true;
    g.status = 'play';
    topUpNodes(g);
    deal(g);
    settle(g);
    return { lines, removed: all };
  }

  return {
    N, CELLS, COST, MAX_CHARGE, LEVELS, SHAPES, canPlace, spots, fits, drop, touch, deal, newGame, levelSpec, dailySpec,
    pieceAt, place, rotate, canRotate, hold, canHold, options, revive,
  };
})();
if (typeof module !== 'undefined') module.exports = Engine;
