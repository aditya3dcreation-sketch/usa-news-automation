/* SVG pictures: the 40 city buildings and the home poster. */
const Art = (() => {
  const NEON = ['#2ff3ff', '#ff4fd0', '#b4ff3c'];
  // steady pseudo-random number for building n, detail k
  const h = (n, k) => { const v = Math.sin(n * 127.1 + k * 311.7) * 43758.5453; return v - Math.floor(v); };

  /** Building n inside a 100 x 200 box that stands on y = 200. */
  function shape(n, lit) {
    const colour = NEON[n % 3], kind = (n * 3 + Math.floor(n / 5)) % 6, w = 58 + h(n, 1) * 26, H = 86 + h(n, 2) * 66;
    const l = 50 - w / 2, r = 50 + w / 2, t = 200 - H, m = 50;
    const outline = [
      `M${l} 200V${t}H${r}V200`,
      `M${l} 200V${t + 26}H${l + w * 0.22}V${t}H${r - w * 0.22}V${t + 26}H${r}V200`,
      `M${l} 200V${t + 24}L${r} ${t}V200`,
      `M${l} 200V${t + 14}Q${m} ${t - 24} ${r} ${t + 14}V200`,
      `M${l} 200V${t + 10}H${l + 9}L${m} ${t - 18}L${r - 9} ${t + 10}H${r}V200`,
      `M${l} 200V${t + 9}Q${l} ${t} ${l + 9} ${t}H${r - 9}Q${r} ${t} ${r} ${t + 9}V200`,
    ][kind];
    const top = [t, t, t + 12, t - 5, t - 18, t][kind];
    const mast = kind === 2 || kind === 3 ? '' : `<path d="M${m} ${top}V${top - 22}M${m - 6} ${top - 12}H${m + 6}" stroke="${lit ? colour : '#3a477d'}" stroke-width="2"/><circle cx="${m}" cy="${top - 23}" r="3" fill="${lit ? '#ffe45c' : '#3a477d'}"/>`;
    const cols = w > 70 ? 4 : 3, gap = (w - 16) / cols;
    let win = '';
    for (let y = t + 34, j = 0; y < 184; y += 17, j++)
      for (let i = 0; i < cols; i++)
        win += `<rect x="${(l + 8 + i * gap + 2).toFixed(1)}" y="${y.toFixed(1)}" width="${(gap - 4).toFixed(1)}" height="9" rx="1" fill="${!lit ? '#0c1233' : h(n, 20 + j * 5 + i) > 0.28 ? (h(n, 90 + j * 5 + i) > 0.7 ? '#ffe45c' : colour) : '#26307a'}"/>`;
    return `<g><path d="${outline}Z" fill="${lit ? '#141c4d' : '#141a3a'}"/><path d="M${m + w * 0.24} 200V${t + 28}H${r}V200Z" fill="#000" opacity=".22"/>${win}${mast}<path d="${outline}" fill="none" stroke="${lit ? colour : '#3a477d'}" stroke-width="2.5" stroke-linejoin="round"/></g>`;
  }
  const building = (n, lit, target) =>
    `<svg viewBox="0 0 100 200" aria-hidden="true">${lit ? `<ellipse cx="50" cy="150" rx="56" ry="70" fill="${NEON[n % 3]}" opacity=".13"/>` : ''}${shape(n, lit)}${target ? '<path d="M44 6h12v12h9L50 34 35 18h9z" fill="#ffe45c"/>' : ''}</svg>`;

  function poster() {
    const W = 1200, G = 560; // ground line
    let far = '', near = '', wires = '';
    for (let x = -20, i = 0; x < W; i++) { const w = 34 + h(i, 5) * 50, t = 70 + h(i, 6) * 190; far += `M${x.toFixed()} ${G}V${(G - t).toFixed()}h${w.toFixed()}V${G}z`; x += w + 4; }
    for (let i = 0; i < 11; i++) { const s = 1.3 + h(i, 8) * 0.75; near += `<g transform="translate(${(i * 112 - 40).toFixed()} ${G - 200 * s}) scale(${s.toFixed(2)})">${shape(i + 3, h(i, 9) > 0.2)}</g>`; }
    for (let i = 0; i < 25; i++) {
      const x = i * 50 + 10, d = (i % 2 ? 1 : -1) * (20 + h(i, 11) * 40), y = G + 40 + h(i, 12) * 70, end = y + 60 + h(i, 13) * 200, c = NEON[i % 3];
      wires += `<path d="M${x} ${G + 6}V${y.toFixed()}l${d.toFixed()} ${Math.abs(d).toFixed()}V${end.toFixed()}" fill="none" stroke="${c}" stroke-width="3" opacity=".5"/><circle cx="${(x + d).toFixed()}" cy="${end.toFixed()}" r="6" fill="#070b1f" stroke="${c}" stroke-width="3" opacity=".7"/>`;
    }
    return `<svg viewBox="0 0 ${W} 1000" preserveAspectRatio="xMidYMid slice">
      <defs><linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff8ae2"/><stop offset="1" stop-color="#8a35d6"/></linearGradient>
      <linearGradient id="pcb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#10184a"/><stop offset="1" stop-color="#070b1f"/></linearGradient></defs>
      <circle cx="600" cy="300" r="185" fill="#ff4fd0" opacity=".12"/><circle cx="600" cy="300" r="150" fill="url(#sun)"/>
      <path d="M440 330h320v7H440zM440 358h320v10H440zM440 388h320v13H440zM440 420h320v16H440z" fill="#17124a"/>
      <path d="${far}" fill="#231c68"/>${near}
      <rect y="${G}" width="${W}" height="440" fill="url(#pcb)"/><rect y="${G}" width="${W}" height="5" fill="#2ff3ff"/>${wires}</svg>`;
  }
  return { building, poster };
})();
