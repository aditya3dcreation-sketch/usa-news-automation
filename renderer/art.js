// Flat 2D vector art: characters and props. All original, drawn in code.
const ART = (() => {
  const MOUTHS = {
    happy: 'M -16 0 Q 0 16 16 0',
    shock: 'M -9 -4 Q 0 -14 9 -4 Q 10 12 0 14 Q -10 12 -9 -4 Z',
    sad: 'M -15 8 Q 0 -6 15 8',
    think: 'M -12 4 L 12 0',
  };

  // look: { skin, shirt, pants, hair, moustache, cap, apron, glasses }
  function person(look = {}, mood = 'happy') {
    const L = Object.assign({ skin: '#c98b5e', shirt: '#4da3ff', pants: '#2b3a55', hair: '#1d1d1d',
      moustache: false, cap: false, apron: false, glasses: false }, look);
    const mouth = MOUTHS[mood] || MOUTHS.happy;
    const filled = mood === 'shock';
    const brow = mood === 'shock' ? -8 : mood === 'sad' ? 4 : mood === 'think' ? -3 : 0;
    return `
<svg viewBox="-150 -40 300 460" width="300" height="460" class="person">
  <ellipse cx="0" cy="410" rx="95" ry="14" fill="rgba(0,0,0,.25)"/>
  <g class="body">
    <rect x="-46" y="250" width="36" height="150" rx="14" fill="${L.pants}"/>
    <rect x="10" y="250" width="36" height="150" rx="14" fill="${L.pants}"/>
    <rect x="-52" y="392" width="48" height="16" rx="8" fill="#222"/>
    <rect x="4" y="392" width="48" height="16" rx="8" fill="#222"/>
    <path d="M -70 150 Q -70 120 -40 115 L 40 115 Q 70 120 70 150 L 66 270 L -66 270 Z" fill="${L.shirt}"/>
    ${L.apron ? `<path d="M -40 140 L 40 140 L 48 280 L -48 280 Z" fill="#f4efe6"/><rect x="-22" y="200" width="44" height="26" rx="4" fill="#e3dccd"/>` : ''}
    <g class="armL"><rect x="-92" y="125" width="30" height="120" rx="15" fill="${L.shirt}"/><circle cx="-77" cy="250" r="15" fill="${L.skin}"/></g>
    <g class="armR" style="transform-origin:77px 135px"><rect x="62" y="125" width="30" height="120" rx="15" fill="${L.shirt}"/><circle cx="77" cy="250" r="15" fill="${L.skin}"/></g>
    <rect x="-14" y="92" width="28" height="30" fill="${L.skin}"/>
  </g>
  <g class="head">
    <circle cx="-62" cy="40" r="12" fill="${L.skin}"/><circle cx="62" cy="40" r="12" fill="${L.skin}"/>
    <ellipse cx="0" cy="35" rx="62" ry="68" fill="${L.skin}"/>
    <path d="M -64 22 Q -62 -40 0 -36 Q 62 -40 64 22 Q 50 -8 0 -10 Q -45 -8 -64 22 Z" fill="${L.hair}"/>
    ${L.cap ? `<path d="M -62 0 Q -60 -48 0 -48 Q 60 -48 62 0 Z" fill="${L.cap}"/><rect x="-10" y="-14" width="96" height="14" rx="7" fill="${L.cap}"/>` : ''}
    <g class="eyes">
      <ellipse class="eye" cx="-22" cy="30" rx="8" ry="${mood === 'shock' ? 11 : 9}" fill="#1a1a1a"/>
      <ellipse class="eye" cx="22" cy="30" rx="8" ry="${mood === 'shock' ? 11 : 9}" fill="#1a1a1a"/>
      <circle cx="-19" cy="27" r="2.5" fill="#fff"/><circle cx="25" cy="27" r="2.5" fill="#fff"/>
    </g>
    <path d="M -34 ${10 + brow} L -12 ${12 + brow / 2}" stroke="#1a1a1a" stroke-width="5" stroke-linecap="round"/>
    <path d="M 34 ${10 + brow} L 12 ${12 + brow / 2}" stroke="#1a1a1a" stroke-width="5" stroke-linecap="round"/>
    ${L.glasses ? `<g fill="none" stroke="#111" stroke-width="4"><circle cx="-22" cy="30" r="17"/><circle cx="22" cy="30" r="17"/><path d="M -5 30 L 5 30"/></g>` : ''}
    ${L.moustache ? `<path d="M -26 60 Q -12 50 0 56 Q 12 50 26 60 Q 12 64 0 60 Q -12 64 -26 60 Z" fill="${L.hair}"/>` : ''}
    <g transform="translate(0 72)"><path class="mouth" d="${mouth}" fill="${filled ? '#5a1f1f' : 'none'}" stroke="#5a1f1f" stroke-width="5" stroke-linecap="round"/></g>
    ${mood === 'shock' ? `<g fill="#9fe7ff"><path d="M 70 -10 Q 78 4 70 10 Q 62 4 70 -10 Z"/></g>` : ''}
  </g>
</svg>`;
  }

  // Per-frame animation for a person element. talking: mouth flaps.
  function animatePerson(svg, t, talking = true) {
    if (!svg) return;
    const bob = Math.sin(t * 2.2) * 4;
    const body = svg.querySelector('.body'), head = svg.querySelector('.head');
    body.setAttribute('transform', `translate(0 ${bob * 0.4})`);
    head.setAttribute('transform', `translate(0 ${bob}) rotate(${Math.sin(t * 1.3) * 2.5})`);
    const armR = svg.querySelector('.armR');
    armR.setAttribute('transform', `rotate(${-8 + Math.sin(t * 3.1) * (talking ? 10 : 2)} 77 135)`);
    const blink = (t % 3.2) < 0.12;
    svg.querySelectorAll('.eye').forEach(e => {
      if (!e.dataset.ry) e.dataset.ry = e.getAttribute('ry');
      e.setAttribute('ry', blink ? 1.5 : e.dataset.ry);
    });
    const m = svg.querySelector('.mouth');
    const open = talking ? Math.max(0, Math.sin(t * 17) * Math.sin(t * 5.3)) : 0;
    m.setAttribute('transform', `scale(1 ${1 + open * 0.9})`);
  }

  const PROPS = {
    stall: () => `
<svg viewBox="0 0 420 360" width="420" height="360">
  <rect x="20" y="40" width="380" height="40" fill="#ff4d4d"/>
  ${[0,1,2,3,4,5,6].map(i => `<path d="M ${20 + i * 54} 80 q 27 34 54 0" fill="${i % 2 ? '#fff' : '#ff4d4d'}"/>`).join('')}
  <rect x="40" y="80" width="12" height="260" fill="#8a5a3b"/><rect x="368" y="80" width="12" height="260" fill="#8a5a3b"/>
  <rect x="20" y="210" width="380" height="150" rx="8" fill="#c47a3a"/>
  <rect x="20" y="210" width="380" height="22" fill="#a8622b"/>
  <text x="210" y="300" text-anchor="middle" font-size="44" font-weight="900" fill="#fff" font-family="Poppins">चाय</text>
  <rect x="270" y="150" width="70" height="60" rx="8" fill="#888"/><rect x="264" y="142" width="82" height="12" rx="6" fill="#666"/>
  <path class="steam" d="M 290 130 q -12 -20 0 -40 q 12 -20 0 -40" stroke="rgba(255,255,255,.6)" stroke-width="6" fill="none" stroke-linecap="round"/>
  <path class="steam" d="M 318 130 q -12 -20 0 -40 q 12 -20 0 -40" stroke="rgba(255,255,255,.45)" stroke-width="6" fill="none" stroke-linecap="round"/>
  ${[0,1,2].map(i => `<g transform="translate(${80 + i * 46} 168)"><path d="M 0 0 L 34 0 L 29 42 L 5 42 Z" fill="rgba(255,255,255,.85)"/><rect x="4" y="12" width="26" height="28" fill="#c98b4a"/></g>`).join('')}
</svg>`,
    chai: () => `
<svg viewBox="0 0 120 150" width="120" height="150">
  <path class="steam" d="M 45 30 q -10 -15 0 -30" stroke="rgba(255,255,255,.6)" stroke-width="5" fill="none" stroke-linecap="round"/>
  <path class="steam" d="M 72 30 q -10 -15 0 -30" stroke="rgba(255,255,255,.6)" stroke-width="5" fill="none" stroke-linecap="round"/>
  <path d="M 15 40 L 105 40 L 95 145 L 25 145 Z" fill="rgba(255,255,255,.9)"/>
  <path d="M 19 62 L 101 62 L 95 140 L 25 140 Z" fill="#c98b4a"/>
</svg>`,
    coin: () => `
<svg viewBox="0 0 80 80" width="80" height="80"><circle cx="40" cy="40" r="36" fill="#f5b800"/><circle cx="40" cy="40" r="28" fill="#ffd23f"/>
<text x="40" y="54" text-anchor="middle" font-size="38" font-weight="900" fill="#b37f00" font-family="Poppins">₹</text></svg>`,
    office: () => `
<svg viewBox="0 0 300 380" width="300" height="380"><rect x="30" y="20" width="240" height="360" fill="#33507a"/>
${Array.from({ length: 24 }, (_, i) => `<rect x="${55 + (i % 4) * 55}" y="${45 + Math.floor(i / 4) * 55}" width="35" height="35" fill="${(i * 7) % 5 ? '#9fd3ff' : '#ffd23f'}" opacity=".85"/>`).join('')}</svg>`,
    rain: () => `
<svg viewBox="0 0 300 260" width="300" height="260"><g fill="#cfd8e6"><circle cx="90" cy="80" r="50"/><circle cx="160" cy="60" r="60"/><circle cx="220" cy="90" r="45"/><rect x="60" y="80" width="190" height="55" rx="27"/></g>
${Array.from({ length: 9 }, (_, i) => `<path class="drop" d="M ${80 + i * 20} ${150 + (i % 3) * 18} l -6 22" stroke="#4da3ff" stroke-width="5" stroke-linecap="round"/>`).join('')}</svg>`,
  };

  return { person, animatePerson, PROPS };
})();
