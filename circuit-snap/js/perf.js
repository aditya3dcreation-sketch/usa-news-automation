/* One performance summary about every 30 seconds of active play, for the portal's statistics. */
const Perf = (() => {
  let last = 0, start = 0, times = [];
  const round = v => Math.round(v * 10) / 10;
  function send(now) {
    const s = times.slice().sort((a, b) => a - b), active = s.reduce((a, b) => a + b, 0), at = q => s[Math.min(s.length - 1, Math.floor(q * s.length))];
    const over = ms => s.filter(v => v > ms).length;
    Portal.track('performance_sample', {
      target_fps: 60, window_ms: Math.round(now - start), active_ms: Math.round(active), frame_count: s.length,
      fps_avg: round(s.length * 1000 / active), fps_p10: round(1000 / at(0.9)),
      frame_time_p50_ms: round(at(0.5)), frame_time_p95_ms: round(at(0.95)), frame_time_p99_ms: round(at(0.99)), frame_time_max_ms: round(at(1)),
      frames_over_50ms: over(50), frames_over_100ms: over(100), frames_over_250ms: over(250), frames_over_500ms: over(500), frames_over_1000ms: over(1000),
      game_version: CONFIG.version,
    });
    times = []; start = now;
  }
  return {
    /** Called once per drawn frame of a round. */
    tick(now) {
      if (document.hidden || document.querySelector('dialog[open]')) { last = 0; return; }
      if (!start) start = now;
      if (last) times.push(now - last);
      last = now;
      if (now - start >= 30000 && times.length > 60) send(now);
    },
    /** Pauses, menus and hidden tabs must not look like slow frames. */
    gap() { last = 0; },
  };
})();
