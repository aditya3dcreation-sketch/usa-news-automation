/* Canvas drawing and pointer/keyboard input for the board and tray.
   It reads the game state and reports what the player wants through `act`. */
const View = (() => {
  const { N, SHAPES } = Engine;
  const COLOURS = ['', '#2ff3ff', '#ff4fd0', '#b4ff3c'], VOLT = '#ffe45c', FONT = 'Chakra,"Trebuchet MS",sans-serif';
  const cv = document.getElementById('board'), cx = cv.getContext('2d');
  const SRC = [0, 1, 2, 'hold'];
  let g = null, act = null, low = false, L = null, back = null, sprites = {}, dirty = true, running = false;
  let drag = null, key = null, armed = null, fly = null, guide = null;
  let ghosts = [], bolts = [], sparks = [], words = [], pops = new Map();

  // ---------- Layout ----------
  function layout() {
    const W = cv.clientWidth, H = cv.clientHeight, dpr = Math.min(2, window.devicePixelRatio || 1);
    if (!W || !H) return;
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    const pad = 8, wide = W > H * 1.08;
    const S = Math.floor(wide ? Math.min(H - pad * 2, (W - pad * 3) * 0.66) : Math.min(W - pad * 2, (H - pad * 3) / 1.26));
    let bx, by, slots;
    if (wide) {
      const tw = Math.min(W - S - pad * 3, S * 0.62), x0 = (W - S - tw - pad) / 2;
      bx = x0; by = (H - S) / 2;
      const w = (tw - pad) / 2, hh = (S - pad) / 2;
      slots = [0, 1, 2, 3].map(i => ({ x: bx + S + pad * 2 + (i % 2) * (w + pad), y: by + (i >> 1) * (hh + pad), w: w - pad / 2, h: hh }));
    } else {
      const th = Math.min(H - S - pad * 3, S * 0.36), y0 = (H - S - th - pad) / 2, w = (S - pad * 3) / 4;
      bx = (W - S) / 2; by = y0;
      slots = [0, 1, 2, 3].map(i => ({ x: bx + i * (w + pad), y: by + S + pad, w, h: th }));
    }
    const cell = S / N;
    L = { W, H, dpr, S, bx, by, cell, slots };
    sprites = {}; back = null; dirty = true;
  }

  // ---------- Sprites ----------
  function canvas(w, h) { const c = document.createElement('canvas'); c.width = Math.ceil(w); c.height = Math.ceil(h); return c; }
  function rr(c, x, y, w, h, r) { c.beginPath(); c.roundRect(x, y, w, h, r); }
  /** A glowing chip. Each colour also has its own part drawn on it, so colour is never the only cue. */
  function chip(colour, size) {
    const id = colour + ':' + size.toFixed(1) + low;
    if (sprites[id]) return sprites[id];
    const s = size * L.dpr, m = s * 0.3, c = canvas(s + m * 2, s + m * 2), q = c.getContext('2d'), col = COLOURS[colour];
    q.translate(m, m);
    const i = s * 0.07, w = s - i * 2;
    q.fillStyle = '#0d1436'; rr(q, i, i, w, w, s * 0.16); q.fill();
    q.fillStyle = col; q.globalAlpha = 0.2; q.fill(); q.globalAlpha = 1;
    if (!low) { q.shadowColor = col; q.shadowBlur = s * 0.24; }
    q.strokeStyle = col; q.lineWidth = Math.max(1.5, s * 0.055); q.stroke();
    q.shadowBlur = 0;
    q.strokeStyle = '#ffffff'; q.globalAlpha = 0.55; q.lineWidth = Math.max(1, s * 0.03);
    q.beginPath(); q.moveTo(s * 0.24, i + s * 0.09); q.lineTo(s * 0.62, i + s * 0.09); q.stroke(); q.globalAlpha = 1;
    q.fillStyle = q.strokeStyle = col; q.lineWidth = Math.max(1, s * 0.05);
    if (colour === 1) { // processor
      rr(q, s * 0.36, s * 0.36, s * 0.28, s * 0.28, s * 0.04); q.fill();
      q.beginPath();
      for (const k of [0.43, 0.57]) { q.moveTo(s * k, s * 0.25); q.lineTo(s * k, s * 0.75); q.moveTo(s * 0.25, s * k); q.lineTo(s * 0.75, s * k); }
      q.stroke();
    } else if (colour === 2) { // capacitor
      q.beginPath(); q.arc(s / 2, s / 2, s * 0.21, 0, 7); q.stroke();
      q.beginPath(); q.arc(s / 2, s / 2, s * 0.09, 0, 7); q.fill();
    } else { // resistor
      q.beginPath(); q.moveTo(s * 0.2, s * 0.5); q.lineTo(s * 0.32, s * 0.5);
      [0.36, 0.64, 0.36, 0.64].forEach((y, k) => q.lineTo(s * (0.38 + k * 0.08), s * y));
      q.lineTo(s * 0.68, s * 0.5); q.lineTo(s * 0.8, s * 0.5); q.stroke();
    }
    return (sprites[id] = { c, m: m / L.dpr, w: c.width / L.dpr });
  }
  const drawChip = (colour, x, y, size, alpha = 1) => {
    const s = chip(colour, size);
    cx.globalAlpha = alpha; cx.drawImage(s.c, x - s.m, y - s.m, s.w, s.w); cx.globalAlpha = 1;
  };
  function drawBack() {
    back = canvas(cv.width, cv.height);
    const q = back.getContext('2d'), { S, bx, by, cell, slots } = L;
    q.scale(L.dpr, L.dpr);
    // copper traces from the board to the tray sockets
    q.lineWidth = 2; q.strokeStyle = '#26326b';
    for (const s of slots) {
      const x = s.x + s.w / 2;
      if (s.y > by + S) for (const d of [-8, 0, 8]) { q.beginPath(); q.moveTo(x + d, by + S - 4); q.lineTo(x + d, s.y + 4); q.stroke(); }
      else for (const d of [-8, 0, 8]) { q.beginPath(); q.moveTo(bx + S - 4, s.y + s.h / 2 + d); q.lineTo(slots[0].x + 4, s.y + s.h / 2 + d); q.stroke(); }
    }
    rr(q, bx - 5, by - 5, S + 10, S + 10, 12); q.fillStyle = '#0c1233'; q.fill(); q.strokeStyle = '#3d4c92'; q.stroke();
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
      const px = bx + x * cell, py = by + y * cell;
      rr(q, px + 1.5, py + 1.5, cell - 3, cell - 3, cell * 0.14);
      q.fillStyle = (Math.floor(x / 3) + Math.floor(y / 3)) % 2 ? '#131b45' : '#101739'; q.fill();
      q.fillStyle = '#2a3670'; q.beginPath(); q.arc(px + cell / 2, py + cell / 2, Math.max(1.2, cell * 0.045), 0, 7); q.fill();
    }
    slots.forEach((s, i) => {
      rr(q, s.x, s.y, s.w, s.h, 10); q.fillStyle = '#0c1233'; q.fill();
      q.setLineDash(i === 3 ? [5, 5] : []); q.strokeStyle = i === 3 ? '#7a7142' : '#26326b'; q.stroke(); q.setLineDash([]);
    });
  }
  function drawNode(x, y, size, t, covered) {
    const mx = x + size / 2, my = y + size / 2, p = low ? 0.5 : 0.5 + 0.5 * Math.sin(t / 420 + x);
    if (covered) { cx.fillStyle = '#0d1436'; cx.beginPath(); cx.arc(mx, my, size * 0.3, 0, 7); cx.fill(); }
    cx.strokeStyle = VOLT; cx.lineWidth = Math.max(1.5, size * 0.05); cx.globalAlpha = 0.55 + 0.45 * p;
    cx.beginPath(); cx.arc(mx, my, size * (covered ? 0.3 : 0.34 + 0.03 * p), 0, 7); cx.stroke(); cx.globalAlpha = 1;
    bolt(mx, my, size * 0.22);
  }
  function bolt(x, y, r) {
    cx.fillStyle = VOLT; cx.beginPath();
    [[0.25, -1], [-0.7, 0.2], [-0.05, 0.2], [-0.25, 1], [0.7, -0.2], [0.05, -0.2]].forEach(([a, b], i) => cx[i ? 'lineTo' : 'moveTo'](x + a * r, y + b * r));
    cx.fill();
  }

  // ---------- Frame ----------
  /** Chips in the tray are drawn as large as their slot allows. */
  const mini = s => Math.min((L.slots[0].w - 12) / Math.max(3.4, s.w), (L.slots[0].h - 16) / Math.max(3.4, s.h), L.cell * 0.62);
  function slotPos(i, shape, size = mini(shape)) {
    const s = L.slots[i];
    return [s.x + (s.w - shape.w * size) / 2, s.y + (s.h - shape.h * size) / 2];
  }
  function piece(p, x, y, size, alpha) { for (const [a, b] of SHAPES[p.s].cells) drawChip(p.c, x + a * size, y + b * size, size, alpha); }

  function frame(t) {
    if (!running) return;
    requestAnimationFrame(frame);
    if (!L || !g) return;
    Perf.tick(t);
    const busy = ghosts.length || bolts.length || sparks.length || words.length || pops.size || fly || drag || armed || guide;
    if (!dirty && !busy && low) return;
    dirty = false;
    const { bx, by, cell, S } = L;
    if (!back) drawBack();
    cx.setTransform(1, 0, 0, 1, 0, 0); cx.clearRect(0, 0, cv.width, cv.height); cx.drawImage(back, 0, 0);
    cx.scale(L.dpr, L.dpr);

    const aim = target();
    // lines that this placement would complete
    if (aim && aim.ok) {
      const p = Engine.pieceAt(g, aim.src), r = Engine.drop(g.cells, SHAPES[p.s], aim.x, aim.y, p.c);
      cx.fillStyle = COLOURS[p.c]; cx.globalAlpha = 0.28;
      for (const y of r.lines.rows) cx.fillRect(bx, by + y * cell, S, cell);
      for (const x of r.lines.cols) cx.fillRect(bx + x * cell, by, cell, S);
      cx.globalAlpha = 1;
    }
    const over = g.status === 'over';
    for (let i = 0; i < g.cells.length; i++) if (g.cells[i]) {
      const x = bx + (i % N) * cell, y = by + Math.floor(i / N) * cell, t0 = pops.get(i);
      let k = 0;
      if (t0) { k = 1 - (t - t0) / 160; if (k <= 0) { pops.delete(i); k = 0; } }
      const s = cell * (1 + 0.16 * Math.min(1, k));
      cx.globalAlpha = 1;
      if (k) { const im = chip(g.cells[i], cell), o = (s - cell) / 2, f = s / cell; cx.drawImage(im.c, x - o - im.m * f, y - o - im.m * f, im.w * f, im.w * f); }
      else drawChip(g.cells[i], x, y, cell, over ? 0.45 : 1);
    }
    if (aim && aim.on) {
      const p = Engine.pieceAt(g, aim.src);
      for (const [a, b] of SHAPES[p.s].cells) {
        const x = bx + (aim.x + a) * cell, y = by + (aim.y + b) * cell;
        if (aim.ok) drawChip(p.c, x, y, cell, key ? 0.85 : 0.45);
        else { cx.globalAlpha = 0.75; cx.strokeStyle = '#ff6b6b'; cx.lineWidth = 3; rr(cx, x + 4, y + 4, cell - 8, cell - 8, 5); cx.stroke(); cx.globalAlpha = 1; }
      }
    }
    for (const i of g.nodes) drawNode(bx + (i % N) * cell, by + Math.floor(i / N) * cell, cell, t, !!g.cells[i]);

    // cleared chips stay until the current reaches them
    ghosts = ghosts.filter(o => {
      const k = t - o.at, x = bx + (o.i % N) * cell, y = by + Math.floor(o.i / N) * cell;
      if (k < 0) { drawChip(o.c, x, y, cell); return true; }
      if (!o.hit) { o.hit = true; spray(x + cell / 2, y + cell / 2, COLOURS[o.c]); }
      if (k > 170) return false;
      const f = 1 - k / 170, s = cell * f;
      cx.fillStyle = '#fff'; cx.globalAlpha = f; rr(cx, x + (cell - s) / 2, y + (cell - s) / 2, s, s, s * 0.2); cx.fill(); cx.globalAlpha = 1;
      return true;
    });
    bolts = bolts.filter(b => {
      const k = (t - b.at) / b.len;
      if (k > 1.25) return false;
      if (k < 0) return true;
      const head = Math.min(1, k) * S, tail = Math.max(0, k - 0.45) * S;
      cx.strokeStyle = '#fff'; cx.lineWidth = Math.max(2, cell * 0.09); cx.globalAlpha = k > 1 ? (1.25 - k) * 4 : 1;
      if (!low) { cx.shadowColor = VOLT; cx.shadowBlur = 14; }
      cx.beginPath();
      for (let d = tail, n = 0; d <= head; d += cell * 0.4, n++) {
        const j = (Math.random() - 0.5) * cell * 0.5, m = (b.i + 0.5) * cell;
        const x = b.row ? bx + d : bx + m + j, y = b.row ? by + m + j : by + d;
        cx[n ? 'lineTo' : 'moveTo'](x, y);
      }
      cx.stroke(); cx.shadowBlur = 0; cx.globalAlpha = 1;
      return true;
    });
    sparks = sparks.filter(p => {
      const k = (t - p.at) / 520;
      if (k > 1) return false;
      p.x += p.vx; p.y += p.vy; p.vy += 0.16;
      cx.strokeStyle = p.c; cx.lineWidth = 2; cx.globalAlpha = 1 - k;
      cx.beginPath(); cx.moveTo(p.x, p.y); cx.lineTo(p.x - p.vx * 2.4, p.y - p.vy * 2.4); cx.stroke(); cx.globalAlpha = 1;
      return true;
    });

    drawTray(t);
    if (guide && !drag && !key && !armed && g.status === 'play') drawGuide(t);
    if (fly) {
      const k = Math.min(1, (t - fly.at) / 140), e = 1 - (1 - k) ** 2, p = Engine.pieceAt(g, fly.src);
      if (p) { const [x, y] = slotPos(SRC.indexOf(fly.src), SHAPES[p.s]); piece(p, fly.x + (x - fly.x) * e, fly.y + (y - fly.y) * e, L.cell + (mini(SHAPES[p.s]) - L.cell) * e); }
      if (k >= 1) { fly = null; dirty = true; }
    }
    if (drag && drag.moved) { const p = Engine.pieceAt(g, drag.src), [x, y] = dragPos(); if (p) piece(p, x, y, cell, aim && aim.ok ? 0.8 : 1); }

    cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.lineJoin = 'round';
    words = words.filter(w => {
      const k = (t - w.at) / w.len;
      if (k > 1) return false;
      if (k < 0) return true;
      const pop = low ? 1 : k < 0.12 ? 0.6 + k / 0.12 * 0.5 : 1.1 - Math.min(0.1, (k - 0.12));
      cx.save(); cx.translate(w.x, w.y - (low ? 0 : k * cell * 0.7)); cx.scale(pop, pop);
      cx.globalAlpha = k > 0.7 ? (1 - k) / 0.3 : 1;
      cx.font = `700 ${w.size}px ${FONT}`; cx.lineWidth = w.size * 0.22; cx.strokeStyle = '#070b1f'; cx.strokeText(w.text, 0, 0);
      cx.fillStyle = w.c; cx.fillText(w.text, 0, 0);
      cx.restore();
      return true;
    });
    cx.globalAlpha = 1;
  }
  function drawTray(t) {
    SRC.forEach((src, i) => {
      const s = L.slots[i], p = Engine.pieceAt(g, src);
      const can = armed && (armed === 'hold' ? Engine.canHold(g, src) : Engine.canRotate(g, src));
      const dropHere = src === 'hold' && drag && drag.moved && Engine.canHold(g, drag.src) && !target().on;
      if (can || dropHere || (key && key.src === src)) { cx.strokeStyle = VOLT; cx.lineWidth = 2.5; rr(cx, s.x, s.y, s.w, s.h, 10); cx.stroke(); }
      if (!p) {
        if (src === 'hold') { cx.fillStyle = '#b7ab6c'; cx.font = `500 ${Math.min(15, s.w / 4.5)}px ${FONT}`; cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.fillText('Hold slot', s.x + s.w / 2, s.y + s.h / 2); }
        return;
      }
      if ((drag && drag.moved && drag.src === src) || (fly && fly.src === src)) return;
      const shape = SHAPES[p.s], usable = Engine.fits(g.cells, shape);
      const [x, y] = slotPos(i, shape), shake = can && !low ? Math.sin(t / 45 + i) * 1.5 : 0;
      piece(p, x + shake, y, mini(shape), usable || can ? 1 : 0.32);
      if (src === 'hold') bolt(s.x + s.w - 11, s.y + 13, 7);
    });
  }

  /** Tutorial: outlines the goal cells and keeps showing the drag with a pointer. */
  function drawGuide(t) {
    const p = Engine.pieceAt(g, guide.src);
    if (!p) return;
    const s = SHAPES[p.s], { bx, by, cell } = L;
    cx.strokeStyle = VOLT; cx.lineWidth = 2.5; cx.globalAlpha = 0.6 + 0.4 * Math.sin(t / 250);
    for (const [a, b] of s.cells) { rr(cx, bx + (guide.x + a) * cell + 3, by + (guide.y + b) * cell + 3, cell - 6, cell - 6, 5); cx.stroke(); }
    cx.globalAlpha = 1;
    const k = (t % 2000) / 2000, m = Math.max(0, Math.min(1, (k - 0.15) / 0.55)), e = m * m * (3 - 2 * m);
    const [x0, y0] = slotPos(SRC.indexOf(guide.src), s), z0 = mini(s);
    const size = z0 + (cell - z0) * e, x = x0 + (bx + guide.x * cell - x0) * e, y = y0 + (by + guide.y * cell - y0) * e;
    piece(p, x, y, size, k > 0.85 ? (1 - k) * 4 : 0.65);
    const hx = x + s.w * size / 2, hy = y + s.h * size / 2, r = cell * 0.45;
    cx.fillStyle = '#fff'; cx.strokeStyle = '#070b1f'; cx.lineWidth = 2;
    cx.beginPath(); [[0, 0], [0, 1.5], [0.36, 1.16], [0.62, 1.74], [0.86, 1.62], [0.6, 1.06], [1.06, 1.02]].forEach(([a, b], i) => cx[i ? 'lineTo' : 'moveTo'](hx + a * r, hy + b * r));
    cx.closePath(); cx.fill(); cx.stroke();
  }

  // ---------- Effects ----------
  function spray(x, y, c) {
    const n = low ? 0 : sparks.length > 220 ? 1 : 5;
    for (let i = 0; i < n; i++) { const a = Math.random() * 6.3, v = 1.5 + Math.random() * 4.5; sparks.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 1.5, c: i ? c : '#fff', at: performance.now() }); }
  }
  function word(text, x, y, size, c = '#fff', delay = 0, len = 1000) {
    const half = text.length * size * 0.3;
    x = Math.max(half + 4, Math.min(L.W - half - 4, x)); y = Math.max(size + 14, y);
    words.push({ text, x, y, size, c, at: performance.now() + delay, len });
  }
  function burst(lines, removed) {
    const now = performance.now(), step = low ? 0 : 26, at = new Map();
    for (const r of lines.rows) { if (!low) bolts.push({ row: true, i: r, at: now, len: step * N }); for (let i = 0; i < N; i++) at.set(r * N + i, now + i * step); }
    for (const c of lines.cols) { if (!low) bolts.push({ row: false, i: c, at: now, len: step * N }); for (let i = 0; i < N; i++) { const k = i * N + c; at.set(k, Math.min(at.get(k) ?? Infinity, now + i * step)); } }
    for (const r of removed) ghosts.push({ ...r, at: at.get(r.i) });
  }
  function placed(res) {
    const now = performance.now(), { bx, by, cell, S } = L;
    dirty = true;
    if (!low) for (const i of res.placed) if (g.cells[i]) pops.set(i, now);
    if (!res.count) return;
    burst(res.lines, res.removed);
    words = []; // a quick next clear replaces the old text
    const xs = res.placed.map(i => i % N), ys = res.placed.map(i => Math.floor(i / N));
    const x = bx + (Math.min(...xs) + Math.max(...xs) + 1) / 2 * cell, y = by + (Math.min(...ys) + Math.max(...ys) + 1) / 2 * cell;
    word('+' + res.gained, x, y, cell * 0.72, COLOURS[res.colour], 60, 1100);
    const say = res.blackout ? 'Blackout Cleared!' : res.count >= 2 ? 'Overload!' : res.nodesHit.length ? 'Charged!' : '';
    const mid = y > by + S * 0.5 ? by + S * 0.25 : by + S * 0.72;
    if (say) word(say, bx + S / 2, mid, Math.min(S * 0.11, cell * 1.15), res.nodesHit.length && res.count < 2 ? VOLT : '#fff', 120, 1300);
    if (res.combo > 1) word('Combo ' + res.combo, bx + S / 2, mid + (say ? cell * 1.15 : 0), cell * 0.85, VOLT, 180, 1300);
  }

  // ---------- Input ----------
  function dragPos() {
    const p = Engine.pieceAt(g, drag.src), s = SHAPES[p.s], c = L.cell;
    // on touch the chip floats above the finger so that it stays visible
    return [drag.x - s.w * c / 2, drag.touch ? drag.y - s.h * c - c * 1.1 : drag.y - s.h * c / 2];
  }
  /** Where the current chip would land: { src, x, y, on: over the board, ok: fits }. */
  function target() {
    if (key) { const p = Engine.pieceAt(g, key.src); return p ? { ...key, on: true, ok: Engine.canPlace(g.cells, SHAPES[p.s], key.x, key.y) } : null; }
    if (!drag || !drag.moved) return null;
    const p = Engine.pieceAt(g, drag.src);
    if (!p) return null;
    const [px, py] = dragPos(), fx = (px - L.bx) / L.cell, fy = (py - L.by) / L.cell, s = SHAPES[p.s];
    let best = null, top = 0.95; // nearest fitting cell within about one cell
    for (let y = Math.floor(fy); y <= Math.ceil(fy); y++) for (let x = Math.floor(fx); x <= Math.ceil(fx); x++) {
      const d = Math.hypot(x - fx, y - fy);
      if (d < top && Engine.canPlace(g.cells, s, x, y)) { top = d; best = { x, y }; }
    }
    return best ? { src: drag.src, ...best, on: true, ok: true } : { src: drag.src, on: false, ok: false };
  }
  const slotAt = (x, y) => { const i = L.slots.findIndex(s => x >= s.x - 4 && x <= s.x + s.w + 4 && y >= s.y - 6 && y <= s.y + s.h + 6); return i < 0 ? null : SRC[i]; };
  const at = e => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };

  cv.addEventListener('pointerdown', e => {
    if (!g || g.status !== 'play' || drag || e.button) return;
    const [x, y] = at(e), src = slotAt(x, y);
    key = null; dirty = true;
    if (armed) { const a = armed; act.arm(null); if (src !== null) act.power(a, src); return; }
    if (src === null || !Engine.pieceAt(g, src)) return;
    cv.setPointerCapture(e.pointerId);
    drag = { id: e.pointerId, src, x, y, x0: x, y0: y, touch: e.pointerType !== 'mouse', moved: false };
  });
  cv.addEventListener('pointermove', e => {
    if (!drag || e.pointerId !== drag.id) return;
    [drag.x, drag.y] = at(e);
    if (!drag.moved && Math.hypot(drag.x - drag.x0, drag.y - drag.y0) > 6) { drag.moved = true; fly = null; act.lift(); }
  });
  function release(e, cancelled) {
    if (!drag || e.pointerId !== drag.id) return;
    const d = drag, aim = target(), pos = d.moved ? dragPos() : null;
    const toHold = d.moved && !cancelled && d.src !== 'hold' && slotAt(d.x, d.y) === 'hold' && !(aim && aim.ok);
    drag = null; dirty = true;
    if (!d.moved) { if (!cancelled) act.tapped(); return; }
    if (!cancelled && aim && aim.ok) return act.place(d.src, aim.x, aim.y);
    if (toHold && Engine.canHold(g, d.src)) return act.power('hold', d.src);
    if (toHold) act.power('hold', d.src); else if (!cancelled) act.refused();
    fly = { src: d.src, x: pos[0], y: pos[1], at: performance.now() };
  }
  cv.addEventListener('pointerup', e => release(e, false));
  cv.addEventListener('pointercancel', e => release(e, true));

  cv.addEventListener('keydown', e => {
    if (!g || g.status !== 'play' || e.ctrlKey || e.metaKey || e.altKey) return;
    const k = e.key.toLowerCase(), n = '1234'.indexOf(k);
    const clamp = () => { const s = SHAPES[Engine.pieceAt(g, key.src).s]; key.x = Math.max(0, Math.min(N - s.w, key.x)); key.y = Math.max(0, Math.min(N - s.h, key.y)); };
    if (k.length === 1 && n >= 0) {
      const src = SRC[n];
      if (!Engine.pieceAt(g, src)) return;
      if (key && key.src === src) { key = null; dirty = true; e.preventDefault(); return; } // same number again: put it back
      key = { src, x: key ? key.x : 3, y: key ? key.y : 3 }; clamp(); act.lift();
    } else if (k === 'r' || k === 'h') {
      const what = k === 'r' ? 'rotate' : 'hold';
      if (key) { const src = key.src; if (what === 'hold') key = null; act.power(what, src); if (key) clamp(); } else act.arm(what);
    } else if (key && k.startsWith('arrow')) { key.x += (k === 'arrowright') - (k === 'arrowleft'); key.y += (k === 'arrowdown') - (k === 'arrowup'); clamp(); }
    else if (key && (k === 'enter' || k === ' ')) { const a = target(); if (a.ok) { key = null; act.place(a.src, a.x, a.y); } else act.refused(); }
    else return;
    e.preventDefault(); dirty = true;
  });

  const resize = new ResizeObserver(layout);
  resize.observe(cv);
  document.fonts?.ready.then(() => { dirty = true; });

  return {
    bind(a) { act = a; },
    show(game) {
      g = game; drag = key = armed = fly = guide = null; ghosts = []; bolts = []; sparks = []; words = []; pops.clear();
      layout();
      if (!running) { running = true; requestAnimationFrame(frame); }
    },
    stop() { running = false; drag = key = null; },
    low(v) { low = v; sprites = {}; dirty = true; },
    arm(v) { armed = v; dirty = true; },
    touch() { dirty = true; },
    guide(v) { guide = v; dirty = true; },
    placed, burst,
  };
})();
