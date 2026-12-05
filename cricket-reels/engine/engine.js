/* Cricket reel engine: builds scenes from window.EPISODE and renders any time t via window.seek(t).
   Everything is a pure function of t, so frames are deterministic (no real-time animation). */
(function () {
  const EP = window.EPISODE;
  const $ = (h) => { const d = document.createElement("div"); d.innerHTML = h.trim(); return d.firstChild; };
  const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  // "LINE ONE\nLINE *TWO*" -> lines, *x* = accent colour
  const rich = (s) => esc(s).replace(/\*(.+?)\*/g, '<span class="y">$1</span>').replace(/\n/g, "<br>");
  const asset = (p) => (p && !/^(https?:|data:|file:)/.test(p) ? EP.__base + p : p);

  // ---------- easing ----------
  const clamp = (x) => Math.max(0, Math.min(1, x));
  const outCubic = (x) => 1 - Math.pow(1 - x, 3);
  const outBack = (x) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };

  // ---------- theme / chrome ----------
  const br = EP.brand || {};
  const root = document.documentElement.style;
  if (br.accent) root.setProperty("--accent", br.accent);
  if (br.primary) root.setProperty("--primary", br.primary);
  if (br.bg) root.setProperty("--bg", br.bg);
  const stage = document.getElementById("stage");
  if (br.background) document.querySelector("#bg .photo").style.backgroundImage = `url("${asset(br.background)}")`;
  const logo = document.getElementById("logo");
  if (br.logo) logo.innerHTML = `<img src="${esc(asset(br.logo))}">`;
  else if (br.logoText) logo.innerHTML = `<div class="txt">${esc(br.logoText)}</div>`;
  const handle = document.getElementById("handle");
  if (br.handle) handle.innerHTML = rich(br.handle).replace(/<span class="y">(.+?)<\/span>/g, "<b>$1</b>");
  else handle.remove();

  // procedural crowd silhouette + floodlights
  (function crowd() {
    let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    let s = '<svg viewBox="0 0 1200 640" preserveAspectRatio="none" width="100%" height="100%"><defs><linearGradient id="cg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".0"/><stop offset=".35" stop-color="#000" stop-opacity=".75"/><stop offset="1" stop-color="#000"/></linearGradient></defs>';
    for (let row = 0; row < 6; row++) {
      const y = 260 + row * 70, op = 0.35 + row * 0.1;
      s += `<g fill="#06050a" opacity="${op}">`;
      for (let x = -20; x < 1220; x += 34 + rnd() * 16) {
        const r = 15 + rnd() * 7, hy = y + rnd() * 26;
        s += `<circle cx="${x}" cy="${hy}" r="${r}"/><rect x="${x - r * 1.5}" y="${hy + r * 0.8}" width="${r * 3}" height="120" rx="${r}"/>`;
        if (rnd() < 0.08) s += `<rect x="${x + r * 0.6}" y="${hy - 70}" width="9" height="70" transform="rotate(${-20 + rnd() * 40} ${x} ${hy})"/>`;
      }
      s += "</g>";
    }
    s += '<rect width="1200" height="640" fill="url(#cg)"/></svg>';
    document.querySelector("#bg .crowd").innerHTML = s;
    const bg = document.getElementById("bg");
    [[120, 430, 260], [880, 380, 320], [520, 300, 180]].forEach(([x, y, r]) => {
      const g = document.createElement("div"); g.className = "glow";
      Object.assign(g.style, { left: x + "px", top: y + "px", width: r + "px", height: r + "px" }); bg.appendChild(g);
    });
  })();

  // ---------- placeholder silhouette when no photo is given ----------
  function silhouette(label) {
    const ini = esc(String(label || "?").replace(/\*/g, "").split(/\s|\n/).filter(Boolean).map((w) => w[0]).join("").slice(0, 2));
    return `<svg viewBox="0 0 400 480" preserveAspectRatio="xMidYMax meet">
      <defs><linearGradient id="sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a3440"/><stop offset="1" stop-color="#17131b"/></linearGradient></defs>
      <circle cx="200" cy="150" r="88" fill="url(#sg)"/>
      <path d="M40 480 C40 330 110 268 200 268 C290 268 360 330 360 480 Z" fill="url(#sg)"/>
      <text x="200" y="420" text-anchor="middle" font-family="Head" font-size="110" fill="rgba(255,255,255,.18)">${ini}</text></svg>`;
  }
  const pic = (img, label) => (img ? `<img src="${esc(asset(img))}">` : silhouette(label));
  const A = (anim, d, extra = "") => `data-a="${anim}" data-d="${d}" ${extra}`;
  const chips = (arr, d) => (arr && arr.length ? `<div class="chips" ${A("up", d)}>${arr.map((c) => {
    const o = typeof c === "string" ? { text: c } : c; return `<span class="chip ${o.style || ""}">${esc(o.text)}</span>`; }).join("")}</div>` : "");
  const head = (s, d = 0.05) => `${s.kicker ? `<div class="kicker" ${A("pop", d)}><span class="chip">${esc(s.kicker)}</span></div>` : ""}
    ${s.title ? `<div class="h1" ${A("up", d + 0.1)}>${rich(s.title)}</div>` : ""}`;
  const counter = (v, s, d) => `<span data-count="${Number(v)}" data-dec="${s.decimals || 0}" data-d="${d}" data-cd="${s.countDur || 1.1}">${esc(s.prefix || "")}0${esc(s.suffix || "")}</span>`;
  const isNum = (v) => v !== undefined && v !== null && v !== "" && !isNaN(Number(v));
  const val = (v, s, d) => (isNum(v) && s.count !== false ? counter(v, s, d) : esc(v ?? ""));

  // ---------- scene templates ----------
  const T = {
    title: (s) => `
      ${s.kicker ? `<div ${A("pop", 0.05)}><span class="chip">${esc(s.kicker)}</span></div>` : ""}
      <div class="h1" style="margin-top:22px;font-size:${s.size || 130}px" ${A("up", 0.15)}>${rich(s.title)}</div>
      ${s.badge ? `<div class="badge" ${A("pop", 0.45)}>${esc(s.badge)}</div>` : ""}
      ${s.image ? `<img class="title-img" src="${esc(asset(s.image))}" ${A("zoom", 0.35)}>` : s.hero === false ? `<div class="spacer"></div>` : `<div class="hero" ${A("spin", 0.3)}><svg viewBox="0 0 200 200" width="520" height="520">
        <defs><radialGradient id="bl" cx="38%" cy="32%" r="70%"><stop offset="0" stop-color="#ff6b5e"/><stop offset=".55" stop-color="#c3141f"/><stop offset="1" stop-color="#5a0309"/></radialGradient></defs>
        <circle cx="100" cy="100" r="92" fill="url(#bl)"/>
        <path d="M58 22 C92 70 92 130 58 178" fill="none" stroke="#f3e2c0" stroke-width="3" stroke-dasharray="5 4"/>
        <path d="M70 18 C104 68 104 132 70 182" fill="none" stroke="#f3e2c0" stroke-width="3" stroke-dasharray="5 4"/>
        <ellipse cx="72" cy="58" rx="26" ry="14" fill="rgba(255,255,255,.25)" transform="rotate(-30 72 58)"/></svg></div>`}
      ${s.sub ? `<div class="sub" ${A("up", 0.6)}>${rich(s.sub)}</div>` : ""}
      ${chips(s.chips, 0.75)}`,

    bigstat: (s) => `
      <div class="spacer"></div>
      ${s.kicker ? `<div ${A("pop", 0.05)}><span class="chip">${esc(s.kicker)}</span></div>` : ""}
      ${s.label ? `<div class="h2" style="margin-top:20px" ${A("up", 0.1)}>${rich(s.label)}</div>` : ""}
      <div class="mega" style="font-size:${String((s.prefix || "") + s.value + (s.suffix || "")).length > 4 ? 230 : 330}px" ${A("zoom", 0.2)}>${val(s.value, s, 0.2)}${s.small ? `<small>${esc(s.small)}</small>` : ""}</div>
      ${s.unit ? `<div class="unit" ${A("up", 0.45)}>${rich(s.unit)}</div>` : ""}
      ${s.value2 !== undefined ? `<div class="divider" ${A("wipe", 0.7)}></div>
        <div class="mega" style="font-size:240px" ${A("zoom", 0.9)}>${val(s.value2, s.v2 || {}, 0.9)}</div>
        ${s.unit2 ? `<div class="unit" ${A("up", 1.1)}>${rich(s.unit2)}</div>` : ""}` : ""}
      ${chips(s.chips, 1.0)}
      <div class="spacer"></div>`,

    player: (s) => `
      ${s.bignum ? `<div class="ghostnum" ${A("fade", 0)}>${esc(s.bignum)}</div>` : ""}
      ${s.tag ? `<div style="z-index:2" ${A("pop", 0.05)}><span class="chip">${esc(s.tag)}</span></div>` : ""}
      <div class="h1" style="z-index:2;margin-top:16px;font-size:${s.size || 100}px" ${A("up", 0.12)}>${rich(s.name)}</div>
      <div class="player-wrap" ${A("rise", 0.2)}>${pic(s.image, s.name)}</div>
      ${s.value !== undefined ? `<div class="player-stat" ${A("zoom", 0.45)}><span class="num">${val(s.value, s, 0.45)}</span><span class="u">${rich(s.unit || "")}</span></div>` : ""}
      <div class="player-sub" ${A("up", 0.7)}>${s.sub ? `<span class="sub">${rich(s.sub)}</span>` : ""}${s.chip ? `<span class="chip">${esc(s.chip)}</span>` : ""}</div>`,

    duo: (s) => {
      const c = (p, i) => `<div class="card" ${A(i ? "right" : "left", 0.25 + i * 0.15)}>
        <div class="ph">${pic(p.image, p.name)}</div><div class="nm">${rich(p.name)}</div>
        ${p.value !== undefined ? `<div class="val">${val(p.value, p, 0.5 + i * 0.15)}<small>${esc(p.unit || "")}</small></div>` : ""}
        ${p.tag ? `<div class="tg"><span class="chip ${p.tagStyle || (i ? "red" : "")}">${esc(p.tag)}</span></div>` : "<div style='height:20px'></div>"}</div>`;
      return `${head(s)}<div class="duo" style="position:relative">${c(s.left, 0)}${c(s.right, 1)}
        ${s.vs === false ? "" : `<div class="vs" ${A("pop", 0.6)}>${esc(s.vsText || "VS")}</div>`}</div>
        <div class="spacer"></div>${s.foot ? `<div class="sub" ${A("up", 0.9)}>${rich(s.foot)}</div>` : ""}${chips(s.chips, 1)}`;
    },

    bars: (s) => {
      const max = s.max || Math.max(...s.items.map((i) => i.value));
      return `${head(s)}<div class="bars">${s.items.map((it, i) => `
        <div class="bar ${it.style || (i % 2 ? "red" : "")}" ${A("left", 0.3 + i * 0.25)}>
          <div class="lbl"><span>${esc(it.label)}</span><span class="y">${esc(it.note || "")}</span></div>
          <div class="track"><div class="fill" data-bar="${(it.value / max) * 100}" data-d="${0.45 + i * 0.25}"><span>${val(it.value, it, 0.45 + i * 0.25)}</span></div></div>
        </div>`).join("")}</div><div class="spacer"></div>${chips(s.chips, 1.2)}`;
    },

    list: (s) => {
      const n = s.items.length, slots = s.slots || n;
      const first = s.revealStart ?? 0.9, gap = s.revealGap ?? Math.max(0.35, (s.dur - first - 1.0) / Math.max(1, n));
      let rows = "";
      for (let i = 0; i < slots; i++) {
        const it = s.items[i]; const o = typeof it === "string" ? { text: it } : it || {};
        const d = (o.at ?? first + i * gap);
        rows += `<div class="row" ${A("left", 0.2 + i * 0.07)}><div class="n">${i + 1}</div><div class="t">
          <span class="q" data-hide="${it ? d : 999}">?</span>
          ${it ? `<span ${A("left", d)}>${rich(o.text)}</span>${o.sub ? `<span class="sub" ${A("fade", d + 0.15)}>${esc(o.sub)}</span>` : ""}` : ""}
        </div></div>`;
      }
      return `${head(s)}<div class="list">${rows}</div><div class="spacer"></div>${chips(s.chips, 1)}`;
    },

    points: (s) => {
      const n = s.items.length, first = s.revealStart ?? 0.6, gap = s.revealGap ?? Math.max(0.4, (s.dur - first - 1.0) / Math.max(1, n));
      return `${head(s)}<div class="points">${s.items.map((it, i) => {
        const o = typeof it === "string" ? { text: it } : it; const d = o.at ?? first + i * gap;
        return `<div class="pt" ${A("left", d)}><div class="ic">${esc(o.icon || i + 1)}</div><div class="tx">${rich(o.text)}${o.sub ? `<small>${esc(o.sub)}</small>` : ""}</div></div>`;
      }).join("")}</div><div class="spacer"></div>${chips(s.chips, 1.2)}`;
    },

    grid: (s) => `${head(s)}<div class="grid">${s.cards.map((c, i) => `
      <div class="gcard" ${A("pop", 0.3 + i * 0.15)}>
        ${c.icon ? `<div class="ic">${esc(c.icon)}</div>` : pic(c.image, c.title)}
        <div class="cap">${rich(c.title)}</div>
        ${c.stamp ? `<div class="stamp ${c.ok ? "ok" : ""}" ${A("stamp", c.stampAt ?? 0.9 + i * 0.25)}>${esc(c.stamp)}</div>` : ""}
      </div>`).join("")}</div><div class="spacer"></div>
      ${s.foot ? `<div class="sub" ${A("up", 1.4)}>${rich(s.foot)}</div>` : ""}${chips(s.chips, 1.5)}`,

    cta: (s) => `<div class="spacer" style="flex:.4"></div>
      ${s.kicker ? `<div ${A("pop", 0.05)}><span class="chip">${esc(s.kicker)}</span></div>` : ""}
      <div class="h1" style="font-size:${s.size || 150}px;margin-top:20px" ${A("zoom", 0.1)}>${rich(s.title)}</div>
      ${s.avatars ? `<div class="avatars">${s.avatars.map((a, i) => `<div class="av" ${A("pop", 0.4 + i * 0.1)}>
        <div class="c">${pic(a.image, a.name)}</div><div class="l">${esc(a.name)}</div></div>`).join("")}</div>` : ""}
      ${s.button ? `<div class="btn" ${A("pulse", 0.9)}>${esc(s.button)}</div>` : ""}
      ${s.foot ? `<div class="sub" style="margin-top:30px" ${A("up", 1.1)}>${rich(s.foot)}</div>` : ""}
      <div class="spacer"></div>`,
  };

  // ---------- build ----------
  let t0 = 0;
  const scenes = EP.scenes.map((s, idx) => {
    const el = $(`<section class="scene">${(T[s.type] || T.title)(s)}</section>`);
    stage.appendChild(el);
    const sc = { el, start: t0, dur: s.dur, s, idx, parts: [...el.querySelectorAll("[data-a]")].map((e) => ({ e, a: e.dataset.a, d: +e.dataset.d })),
      counters: [...el.querySelectorAll("[data-count]")], bars: [...el.querySelectorAll("[data-bar]")], hides: [...el.querySelectorAll("[data-hide]")] };
    t0 += s.dur;
    return sc;
  });
  window.TOTAL = t0;

  const fmt = (v, dec) => Number(v).toLocaleString("en-IN", { minimumFractionDigits: dec, maximumFractionDigits: dec });
  const TR = 0.35; // transition length

  function applyPart(p, lt) {
    const x = clamp((lt - p.d) / 0.5), e = outCubic(x);
    let tf = "", op = e;
    switch (p.a) {
      case "up": tf = `translateY(${(1 - e) * 70}px)`; break;
      case "left": tf = `translateX(${(1 - e) * -120}px)`; break;
      case "right": tf = `translateX(${(1 - e) * 120}px)`; break;
      case "pop": tf = `scale(${0.4 + 0.6 * outBack(x)})`; break;
      case "zoom": tf = `scale(${1.35 - 0.35 * e})`; break;
      case "rise": tf = `translateY(${(1 - e) * 160}px) scale(${0.94 + 0.06 * e})`; break;
      case "wipe": tf = `scaleX(${e})`; op = 1; if (x <= 0) op = 0; break;
      case "stamp": { const k = clamp((lt - p.d) / 0.25); tf = `scale(${2.2 - 1.2 * outCubic(k)})`; op = k; break; }
      case "pulse": tf = `scale(${(0.5 + 0.5 * outBack(x)) * (1 + 0.04 * Math.sin(Math.max(0, lt - p.d) * 6))})`; break;
      case "spin": tf = `scale(${0.3 + 0.7 * outBack(x)}) rotate(${-90 + 90 * e + Math.max(0, lt - p.d) * 25}deg)`; break;
      case "fade": default: break;
    }
    if (p.e.classList.contains("stamp")) tf = "rotate(-10deg) " + tf;
    if (p.e.classList.contains("ghostnum")) { tf = "translateX(-50%)"; op = e; }
    p.e.style.opacity = op;
    p.e.style.transform = tf;
  }

  // captions: [{t, d, text}] in global time
  const capEl = document.getElementById("cap");
  const caps = EP.__captions || [];

  window.seek = function (t) {
    // background drift
    document.getElementById("bg").style.transform = `scale(${1.04 + 0.02 * Math.sin(t / 6)}) translate(${Math.sin(t / 5) * 14}px, ${Math.cos(t / 7) * 10}px)`;
    for (const sc of scenes) {
      const lt = t - sc.start;
      const on = lt >= -0.0001 && lt < sc.dur + (sc.idx === scenes.length - 1 ? 1 : 0);
      sc.el.style.display = on ? "flex" : "none";
      if (!on) continue;
      // scene transition: quick zoom-in on enter, blur/scale-out on leave
      const tin = outCubic(clamp(lt / TR)), tout = clamp((lt - (sc.dur - TR * 0.7)) / (TR * 0.7));
      const last = sc.idx === scenes.length - 1;
      sc.el.style.opacity = sc.idx === 0 ? 1 : tin * (last ? 1 : 1 - tout);
      sc.el.style.transform = `scale(${(sc.idx === 0 ? 1 : 1.06 - 0.06 * tin) * (last ? 1 : 1 + 0.08 * tout)})`;
      sc.el.style.filter = !last && tout > 0 ? `blur(${tout * 10}px)` : "none";
      sc.parts.forEach((p) => applyPart(p, lt));
      sc.counters.forEach((c) => {
        const k = outCubic(clamp((lt - +c.dataset.d) / +c.dataset.cd));
        const pre = c.dataset.pre ?? (c.dataset.pre = c.textContent.split("0")[0]);
        const suf = c.dataset.suf ?? (c.dataset.suf = c.textContent.slice(c.textContent.indexOf("0") + 1));
        c.textContent = pre + fmt(+c.dataset.count * k, +c.dataset.dec) + suf;
      });
      sc.bars.forEach((b) => { b.style.width = +b.dataset.bar * outCubic(clamp((lt - +b.dataset.d) / 0.9)) + "%"; });
      sc.hides.forEach((h) => { h.style.opacity = 0.6 * (1 - clamp((lt - +h.dataset.hide) / 0.2)); });
    }
    if (capEl) {
      const c = caps.find((c) => t >= c.t && t < c.t + c.d);
      const html = c ? `<span>${rich(c.text)}</span>` : "";
      if (capEl.innerHTML !== html) capEl.innerHTML = html;
    }
  };

  window.ready = (async () => {
    await document.fonts.ready;
    await Promise.all([...document.images].map((i) => (i.complete ? 0 : new Promise((r) => { i.onload = i.onerror = r; }))));
    window.seek(0);
    return window.TOTAL;
  })();
})();
