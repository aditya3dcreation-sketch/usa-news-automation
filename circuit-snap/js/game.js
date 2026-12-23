/* Screens, saved progress, modes, the tutorial and the flow between rounds. */
(async () => {
  const $ = id => document.getElementById(id), fmt = n => n.toLocaleString('en-US');
  const DISTRICTS = ['Harbour', 'Market row', 'Signal hill', 'Old town', 'Station yard', 'Museum mile', 'River side', 'Skyline'];
  const KEY = 'circuit-snap:v1';

  // ---------- Portal and saved progress (the game works without either) ----------
  const reasons = new Set();
  function block(why, on) {
    Sound.block(why, on); Perf.gap();
    if (on) reasons.add(why); else reasons.delete(why);
    document.body.inert = reasons.has('pause');
    if (on && why !== 'ad') flush();
  }
  await Portal.init(block);
  const save = {
    best: 0, fails: 0, bonus: 0, lit: 0, daily: { done: 0, streak: 0 }, sound: true, music: true,
    low: matchMedia('(prefers-reduced-motion: reduce)').matches, seen: false, runs: {}, last: '',
  };
  Object.assign(save, await Portal.read(KEY));
  let unsaved = false;
  const store = () => { unsaved = false; Portal.write(KEY, save); };
  function flush() { if (unsaved) store(); }

  const dayKey = (back = 0) => { const d = new Date(); d.setDate(d.getDate() - back); return d.getFullYear() * 10000 + (d.getMonth() + 1) * 100 + d.getDate(); };
  const streak = () => (save.daily.done >= dayKey(1) ? save.daily.streak : 0);

  let g = null, lesson = -1, day = 0, armed = null, shown = 0, ending = 0, bestAtStart = 0;

  // ---------- Screens ----------
  function screen(name) {
    for (const id of ['home', 'city', 'game']) $(id).hidden = id !== name;
    if (name !== 'game') { View.stop(); Perf.gap(); flush(); }
    if (name === 'home') {
      $('homebest').textContent = fmt(save.best);
      $('play').textContent = save.runs.endless ? 'Resume endless' : 'Play endless';
      const n = streak();
      $('dailynote').textContent = save.daily.done === dayKey() ? `Done, ${n}-day streak` : n ? `${n}-day streak` : 'New today';
      $('citynote').textContent = `${save.lit} of ${Engine.LEVELS} lit`;
    }
    if (name === 'city') city();
  }
  function city() {
    $('citycount').textContent = `${save.lit} / ${Engine.LEVELS}`;
    $('districts').innerHTML = DISTRICTS.map((d, k) => {
      const levels = [1, 2, 3, 4, 5].map(i => k * 5 + i), lit = levels.filter(n => n <= save.lit).length;
      return `<section><h3>${d}<span>${lit} of 5 lit</span></h3><div class="street">${levels.map(n =>
        `<button data-level="${n}" ${n > save.lit + 1 ? 'disabled' : ''} aria-label="Block ${n}, ${n <= save.lit ? 'lit, play again' : n === save.lit + 1 ? 'dark, play' : 'locked'}">${Art.building(n, n <= save.lit, n === save.lit + 1)}</button>`).join('')}</div>
        <div class="nums" aria-hidden="true">${levels.map(n => `<span class="${n === save.lit + 1 ? 'now' : ''}">${n}</span>`).join('')}</div></section>`;
    }).join('');
    document.querySelector('.nums .now')?.closest('section').scrollIntoView({ block: 'center' });
  }

  // ---------- Runs ----------
  function begin(mode, level = 0) {
    day = dayKey();
    const seed = mode === 'daily' ? day : (Math.random() * 2 ** 31) | 0;
    const charge = mode === 'endless' ? save.bonus : 0;
    if (charge) save.bonus = 0;
    enter(Engine.newGame({ mode, level, seed, charge, assist: mode === 'endless' && save.fails >= 2 }));
    Portal.event('started', mode, level);
    if (mode === 'endless') say(charge ? 'Daily reward: you start with 3 charges.' : g.assist ? 'Two weak runs in a row, so pieces are a little easier.' : 'Every tray is solvable when it is dealt.');
    else say(goalText());
    keep(true);
  }
  function enter(game) {
    clearTimeout(ending); ending = 0;
    $('game').classList.toggle('lesson', lesson >= 0);
    g = game; shown = g.score; bestAtStart = save.best;
    screen('game'); arm(null); View.show(g); hud();
    $('board').focus({ preventScroll: true });
  }
  /** Only unfinished runs are kept. Between important moments a portal's storage is left alone. */
  function keep(important) {
    save.runs[g.mode] = g.status === 'play' ? { g, day, from: bestAtStart } : null;
    save.last = g.mode;
    if (g.mode === 'endless') save.best = Math.max(save.best, g.score);
    if (important || Portal.eachMove) store(); else unsaved = true;
  }
  function resume(mode, level) {
    const r = save.runs[mode];
    if (!r || r.g.v !== 1 || (mode === 'level' && r.g.level !== level) || (mode === 'daily' && r.day !== dayKey())) return false;
    day = r.day; enter(r.g); Portal.event('resumed', mode, level); bestAtStart = r.from; say(mode === 'endless' ? 'Welcome back. Your run is where you left it.' : goalText());
    return true;
  }
  const open = (mode, level = 0) => { Sound.wake(); if (!save.seen) teach(0, () => open(mode, level)); else if (!resume(mode, level)) begin(mode, level); };

  const goalText = () => [g.goal.nodes && `collect ${g.goal.nodes} nodes`, g.goal.score && `score ${fmt(g.goal.score)}`].filter(Boolean).join(' and ').replace(/^./, c => c.toUpperCase());

  // ---------- Tutorial: three small boards, each with one move to make ----------
  let afterLesson = null;
  const chipOf = (w, h) => Engine.SHAPES.find(s => s.w === w && s.h === h && s.size === w * h).id;
  const LESSONS = [
    { say: 'Drag the chip into the gap to fill the row.', gap: [3, 5, 3, 1], tray: [3, 1], aim: { x: 3, y: 5 }, node: -1 },
    { say: 'Clear a line through the yellow node to earn a charge.', gap: [4, 4, 1, 3], tray: [1, 3], aim: { x: 4, y: 4 }, node: 5 * 9 + 2 },
    { say: 'This chip lies the wrong way. Press Rotate, then tap the chip.', gap: [6, 3, 1, 3], tray: [3, 1], aim: null, node: -1, charge: 3 },
  ];
  function teach(n, then) {
    lesson = n; afterLesson = then || afterLesson;
    const l = LESSONS[n], [gx, gy, gw, gh] = l.gap, t = Engine.newGame({ seed: 5 + n });
    t.mode = 'tutorial'; t.charge = l.charge || 0;
    t.cells = t.cells.map((_, i) => { const x = i % 9, y = Math.floor(i / 9); return y >= gy && y < gy + gh && !(x >= gx && x < gx + gw) ? 1 + (x * 2 + y) % 3 : 0; });
    t.cells[73] = 1; t.cells[74] = 3; // the board never empties completely, so no blackout bonus here
    t.nodes = l.node >= 0 ? [l.node] : [];
    t.tray = [null, { s: chipOf(...l.tray), c: 2 }, null];
    enter(t);
    if (l.aim) View.guide({ src: 1, ...l.aim }); else $('rotate').classList.add('pulse');
    say(l.say);
    Portal.track('tutorial_step', { step: n + 1 });
  }
  function taught(res) {
    hud(); View.touch();
    if (!res.count) { setTimeout(() => lesson >= 0 && teach(lesson), 500); return; }
    View.guide(null); say(['Current flows and the row is gone.', 'Charge earned. Three of them buy a rotation or a hold.', 'You are ready.'][lesson]);
    const n = lesson + 1;
    ending = setTimeout(() => { if (n < LESSONS.length) teach(n); else endLesson(true); }, 1500);
  }
  function endLesson(done) {
    clearTimeout(ending); ending = 0;
    lesson = -1; save.seen = true; $('rotate').classList.remove('pulse'); $('game').classList.remove('lesson');
    Portal.track(done ? 'tutorial_completed' : 'tutorial_skipped');
    const then = afterLesson; afterLesson = null; store();
    then();
  }

  // ---------- Heads-up display ----------
  function hud() {
    const { nodes, score } = g.goal;
    $('sub').textContent = lesson >= 0 ? `Tutorial ${lesson + 1} of ${LESSONS.length}` : g.mode === 'endless' ? `Best ${fmt(Math.max(save.best, g.score))}` :
      [g.mode === 'level' ? `Block ${g.level}` : 'Daily', nodes && `nodes ${Math.min(g.collected, nodes)}/${nodes}`, score && `target ${fmt(score)}`].filter(Boolean).join(', ');
    $('pips').innerHTML = Array.from({ length: Engine.MAX_CHARGE }, (_, i) => `<i class="${i < g.charge ? 'on' : ''}"></i>`).join('');
    $('chargetext').textContent = `${g.charge} ${g.charge === 1 ? 'charge' : 'charges'}`;
    const any = fn => [0, 1, 2, 'hold'].some(s => fn(g, s));
    for (const [id, ok] of [['rotate', any(Engine.canRotate)], ['hold', any(Engine.canHold)]]) { $(id).disabled = !ok; $(id).classList.toggle('ready', ok); }
    count();
  }
  let counting = false;
  function count() {
    if (counting) return;
    counting = true;
    const step = () => {
      const gap = g.score - shown;
      shown = save.low || Math.abs(gap) < 2 ? g.score : shown + Math.ceil(gap * 0.2);
      $('score').textContent = fmt(shown);
      if (shown !== g.score) requestAnimationFrame(step); else counting = false;
    };
    step();
  }
  function say(text, hot = false) { $('msg').textContent = text; $('msg').classList.toggle('hot', hot); }

  // ---------- Moves ----------
  function arm(what) {
    armed = what && armed !== what && !$(what).disabled ? what : null;
    View.arm(armed);
    for (const id of ['rotate', 'hold']) { $(id).classList.toggle('armed', armed === id); $(id).setAttribute('aria-pressed', armed === id); }
    if (armed) say(armed === 'rotate' ? 'Tap the chip to rotate.' : 'Tap the chip to hold.', true);
    else if (what === null && g && lesson < 0) hint();
  }
  /** Afterwards: is the player stuck, close to stuck, or fine? */
  function hint() {
    if (g.status !== 'play') return;
    if (Engine.options(g) === 'charge') say('Nothing fits as it is. Use Rotate or Hold.', true);
    else if (g.combo > 1) say(g.trayCleared ? `Combo ${g.combo}` : `Combo ${g.combo}. Clear a line in this tray to keep it.`, true);
    else say('');
  }
  function after() {
    hud(); hint(); View.touch(); keep(g.status !== 'play');
    if (g.status === 'play') return;
    say(g.status === 'won' ? 'Goal reached.' : 'No chip fits any more.', true);
    if (g.status === 'over') Sound.over();
    ending = setTimeout(finish, g.status === 'won' ? 1100 : 1300);
  }
  View.bind({
    lift: () => Sound.lift(),
    refused: () => Sound.refuse(),
    tapped: () => { if (g.charge >= Engine.COST) say('Drag to place it, or press Rotate or Hold first.'); else say('Drag the chip onto the board.'); },
    arm,
    place(src, x, y) {
      const res = Engine.place(g, src, x, y);
      if (!res) return;
      Sound.place();
      if (res.count) Sound.clear(res.count, res.combo);
      if (res.nodesHit.length) Sound.charge();
      try { navigator.vibrate?.(res.count ? [12, 30, 24] : 8); } catch { /* not allowed here */ }
      View.placed(res);
      if (lesson >= 0) taught(res); else after();
    },
    power(what, src) {
      const ok = what === 'rotate' ? Engine.rotate(g, src) : Engine.hold(g, src);
      if (ok) {
        Sound.spend();
        if (lesson >= 0) { hud(); View.touch(); $('rotate').classList.remove('pulse'); View.guide({ src: 1, x: 6, y: 3 }); say('Now it fits. Drag it into the gap.'); } else after();
        return;
      }
      Sound.refuse();
      say(g.charge < Engine.COST ? `That needs 3 charges, you have ${g.charge}. Clear lines through yellow nodes.` :
        what === 'hold' ? (g.hold ? 'The hold slot is already in use.' : 'Pick a chip from the tray.') : 'This chip looks the same when turned.');
      View.touch();
    },
  });

  // ---------- End of a round ----------
  function finish() {
    const won = g.status === 'won', level = g.mode === 'level', daily = g.mode === 'daily';
    let title = 'Circuit full', text = 'None of your chips fit any more.', next = 'Play again';
    $('endart').innerHTML = '';
    if (won && level) {
      const fresh = g.level > save.lit;
      save.lit = Math.max(save.lit, g.level);
      title = `Block ${g.level} is lit`;
      text = save.lit === Engine.LEVELS && fresh ? 'The whole city is glowing.' : g.level % 5 === 0 && fresh ? `${DISTRICTS[g.level / 5 - 1]} is fully lit.` : 'Power is back in the building.';
      next = g.level < Engine.LEVELS ? `Play block ${g.level + 1}` : 'See the city';
      $('endart').innerHTML = Art.building(g.level, true);
    } else if (won && daily) {
      if (save.daily.done !== day) { save.daily = { done: day, streak: streak() + 1 }; save.bonus = Engine.COST; }
      title = 'Daily circuit done';
      text = `${save.daily.streak}-day streak.${save.bonus ? ' Your next endless run starts with 3 charges.' : ''}`;
      next = 'Play endless';
    } else if (!won && g.mode !== 'endless') { text = `Goal: ${goalText().toLowerCase()}. None of your chips fit any more.`; next = 'Try again'; }
    if (g.mode === 'endless' && bestAtStart && g.score > bestAtStart) title = 'New best score';
    if (won) Sound.win();
    Portal.event(won ? 'completed' : 'failed', g.mode, g.level);
    $('endtitle').textContent = title; $('endtext').textContent = text; $('endmsg').textContent = '';
    $('endscore').textContent = fmt(g.score);
    $('endbest').textContent = g.mode === 'endless' ? `Best ${fmt(save.best)}` : `Best combo ${g.bestCombo}`;
    $('revive').hidden = won || g.continued || !Portal.canReward(); $('revive').disabled = false;
    $('next').textContent = next;
    $('next').classList.toggle('big', $('revive').hidden);
    $('endhome').textContent = level ? 'City' : 'Home';
    store();
    $('end').showModal();
  }
  /** The round is really over now: the player did not continue it. */
  function closeRound() {
    if (g.status === 'over' && g.mode === 'endless') { save.fails = g.score < bestAtStart * 0.5 ? save.fails + 1 : 0; store(); }
    $('end').close();
  }
  $('end').addEventListener('cancel', e => e.preventDefault());
  $('revive').onclick = async () => {
    $('revive').disabled = true;
    const ok = await Portal.rewarded();
    if (!ok) { $('endmsg').textContent = 'No ad was available, so the run could not continue. You can try once more.'; $('revive').disabled = false; return; }
    $('end').close();
    const cleared = Engine.revive(g);
    View.burst(cleared.lines, cleared.removed);
    Sound.revive(); Portal.event('resumed', g.mode, g.level); after();
    if (g.status === 'play') say('Power restored. The four fullest lines are gone.', true);
  };
  /** CrazyGames does not allow an interstitial in a break that already offered a rewarded continue. */
  const roundBreak = async offered => { if (Portal.ownPacing || !offered) await Portal.interstitial(); };
  $('next').onclick = async () => {
    const won = g.status === 'won', offered = !$('revive').hidden, { mode, level } = g;
    closeRound();
    await roundBreak(offered);
    if (won && mode === 'level') { if (level < Engine.LEVELS) begin('level', level + 1); else screen('city'); }
    else if (won) open('endless');
    else begin(mode, level);
  };
  $('endhome').onclick = async () => { const { mode } = g, offered = !$('revive').hidden; closeRound(); await roundBreak(offered); screen(mode === 'level' ? 'city' : 'home'); };

  // ---------- Buttons ----------
  $('play').onclick = () => open('endless');
  $('daily').onclick = () => open('daily');
  $('tocity').onclick = () => { Sound.wake(); screen('city'); };
  $('districts').onclick = e => { const b = e.target.closest('[data-level]'); if (b && !b.disabled) open('level', +b.dataset.level); };
  for (const b of document.querySelectorAll('[data-home]')) b.onclick = () => {
    const playing = !$('game').hidden, level = playing && g.mode === 'level';
    if (lesson >= 0) { clearTimeout(ending); ending = 0; lesson = -1; $('rotate').classList.remove('pulse'); return screen('home'); }
    if (ending && g && g.status !== 'play' && !$('game').hidden) return; // the result is about to open
    if (playing) Portal.event('paused', g.mode, g.level);
    screen(level ? 'city' : 'home');
  };
  for (const id of ['rotate', 'hold']) $(id).onclick = () => { arm(id); $('board').focus({ preventScroll: true }); };
  $('skip').onclick = () => endLesson(false);
  $('tutorial').onclick = () => { $('howto').close(); Sound.wake(); teach(0, () => screen('home')); };
  $('how').onclick = () => $('howto').showModal();
  const settings = () => { $('restart').hidden = $('game').hidden; $('options').showModal(); };
  $('settings').onclick = settings; $('gear').onclick = settings;
  $('restart').onclick = () => { if (g.status !== 'play') return; $('options').close(); begin(g.mode, g.level); };
  for (const b of document.querySelectorAll('[data-close]')) b.onclick = () => b.closest('dialog').close();
  $('optsound').checked = save.sound; $('optmusic').checked = save.music; $('optlow').checked = save.low;
  $('optsound').onchange = e => { save.sound = e.target.checked; Sound.effects(save.sound); Sound.tap(); store(); };
  $('optmusic').onchange = e => { save.music = e.target.checked; Sound.music(save.music); store(); };
  $('optlow').onchange = e => { save.low = e.target.checked; View.low(save.low); store(); };
  document.addEventListener('visibilitychange', () => block('hidden', document.hidden));
  addEventListener('pagehide', flush);
  addEventListener('contextmenu', e => e.preventDefault());
  document.addEventListener('click', e => { if (e.target.closest('button')) Sound.tap(); }, { capture: true });
  for (const type of ['pointerdown', 'pointerup', 'keydown']) addEventListener(type, () => Sound.wake(), { capture: true });

  // ---------- Start ----------
  $('title').textContent = CONFIG.name; document.title = CONFIG.name;
  $('poster').innerHTML = Art.poster();
  Sound.effects(save.sound); Sound.music(save.music); View.low(save.low);
  const hot = window.claude?.hot;
  hot?.snapshot?.(() => ({ playing: !$('game').hidden }));
  const start = data => {
    screen('home');
    requestAnimationFrame(() => requestAnimationFrame(Portal.loaded));
    if (CONFIG.portal !== 'playgama') Sound.load(); // boot.js has already done it there
    const run = save.runs[save.last];
    if (data?.playing && run) resume(save.last, run.g.level);
  };
  if (hot?.ready) hot.ready(start); else start(hot?.data);
})();
