// Scene templates. Each factory builds DOM once and returns { update(t, dur) }.
const U = {
  clamp: (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)),
  seg(t, start, len) { return U.clamp((t - start) / len); },
  out: p => 1 - Math.pow(1 - p, 3),
  back(p) { const c = 1.9; return 1 + (c + 1) * Math.pow(p - 1, 3) + c * Math.pow(p - 1, 2); },
  inr: n => Math.round(n).toLocaleString('en-IN'),
  el(parent, html, cls = '', style = '') {
    const d = document.createElement('div');
    if (cls) d.className = cls;
    if (style) d.style.cssText = style;
    d.innerHTML = html;
    parent.appendChild(d);
    return d;
  },
  pop(el, p) {
    el.style.opacity = U.clamp(p * 2);
    el.style.transform = `scale(${0.4 + 0.6 * U.back(p)})`;
  },
  rise(el, p, dist = 40) {
    el.style.opacity = U.out(p);
    el.style.transform = `translateY(${(1 - U.out(p)) * dist}px)`;
  },
  slide(el, p, dist = -80) {
    el.style.opacity = U.out(p);
    el.style.transform = `translateX(${(1 - U.out(p)) * dist}px)`;
  },
  // when the i-th of n items appears, spread across the narration
  at(i, n, dur, lead = 0.06, span = 0.72) { return dur * (lead + span * (n <= 1 ? 0 : i / (n - 1)) * (n <= 1 ? 0 : 1)); },
  steam(root, t) {
    root.querySelectorAll('.steam').forEach((s, i) => {
      s.style.opacity = 0.4 + 0.4 * Math.sin(t * 3 + i);
      s.setAttribute('transform', `translate(0 ${-((t * 18 + i * 9) % 18)})`);
    });
    root.querySelectorAll('.drop').forEach((d, i) => d.setAttribute('transform', `translate(0 ${((t * 140 + i * 37) % 70)})`));
  },
  person(root, look, mood, x, y, scale = 1) {
    const w = U.el(root, ART.person(look, mood), 'abs', `left:${x}px;top:${y}px;transform-origin:50% 100%;`);
    w._scale = scale;
    return w;
  },
  animP(w, t, talking, p = 1) {
    if (!w) return;
    w.style.opacity = U.clamp(p * 2);
    w.style.transform = `scale(${w._scale * (0.85 + 0.15 * U.back(p))})`;
    ART.animatePerson(w.querySelector('svg'), t, talking);
  },
};

const SCENES = {
  hook(root, s, ctx) {
    const coins = Array.from({ length: 14 }, (_, i) => U.el(root, ART.PROPS.coin(), 'abs',
      `left:${(i * 97) % 1220}px;top:-100px;opacity:.85`));
    const big = U.el(root, s.big, 'center big', 'top:150px;font-size:180px');
    const sub = U.el(root, s.sub || '', 'center h2', 'top:350px');
    const q = U.el(root, s.question || '', 'center h1 hl', 'top:420px');
    const p = s.character ? U.person(root, ctx.char(s.character), s.mood || 'shock', 960, 220, 0.9) : null;
    return {
      update(t, dur) {
        coins.forEach((c, i) => {
          const y = ((t * (160 + (i % 5) * 40) + i * 140) % 900) - 120;
          c.style.transform = `translateY(${y}px) rotate(${t * 90 + i * 30}deg) scale(${0.6 + (i % 3) * 0.2})`;
        });
        U.pop(big, U.seg(t, 0.1, 0.6));
        U.rise(sub, U.seg(t, dur * 0.25, 0.5));
        U.pop(q, U.seg(t, dur * 0.55, 0.6));
        U.animP(p, t, true, U.seg(t, 0.3, 0.6));
      },
    };
  },

  title(root, s) {
    const k = U.el(root, s.kicker || 'BUSINESS CASE STUDY', 'center kicker', 'top:200px;letter-spacing:4px');
    const h = U.el(root, s.title, 'center h1', 'top:250px;padding:0 120px');
    const line = U.el(root, '', 'abs', 'left:440px;width:400px;height:8px;border-radius:4px;background:var(--red);top:420px;transform-origin:left');
    const sub = U.el(root, s.sub || '', 'center h2 muted', 'top:455px;padding:0 140px;font-size:32px');
    return {
      update(t, dur) {
        U.rise(k, U.seg(t, 0.05, 0.4));
        U.pop(h, U.seg(t, 0.25, 0.6));
        line.style.transform = `scaleX(${U.out(U.seg(t, 0.7, 0.6))})`;
        U.rise(sub, U.seg(t, dur * 0.35, 0.6));
      },
    };
  },

  character(root, s, ctx) {
    const propName = s.prop;
    const prop = propName ? U.el(root, ART.PROPS[propName](), 'abs', 'left:780px;top:230px') : null;
    const p = U.person(root, ctx.char(s.character), s.mood || 'happy', propName ? 450 : 150, 190, 0.95);
    const nameTag = s.name ? U.el(root, s.name, 'abs', `left:${propName ? 470 : 170}px;top:660px;width:260px;text-align:center;font-size:24px;color:var(--yellow);display:none`) : null;
    const bubble = s.text ? U.el(root, s.text, 'bubble', propName ? 'left:90px;top:110px;max-width:360px;' : 'left:500px;top:170px;max-width:640px;') : null;
    if (bubble && propName) bubble.classList.add('tail-right');
    return {
      update(t, dur) {
        if (prop) { U.slide(prop, U.seg(t, 0.1, 0.6), 120); U.steam(prop, t); }
        U.animP(p, t, true, U.seg(t, 0, 0.6));
        if (bubble) U.pop(bubble, U.seg(t, 0.5, 0.5));
        if (nameTag) nameTag.style.display = 'block', U.rise(nameTag, U.seg(t, 0.4, 0.5));
      },
    };
  },

  counter(root, s) {
    const label = U.el(root, s.label || '', 'center kicker', 'top:170px;font-size:28px');
    const num = U.el(root, '', 'center big', 'top:230px');
    const note = U.el(root, s.note || '', 'center h2 muted', 'top:430px;padding:0 160px;font-size:32px');
    const icons = s.icon ? Array.from({ length: 8 }, (_, i) => U.el(root, ART.PROPS[s.icon](), 'abs',
      `left:${i < 4 ? 40 + (i % 2) * 90 : 1060 + (i % 2) * 90}px;top:${120 + Math.floor((i % 4) / 2) * 200 + (i % 2) * 60}px;opacity:0`)) : [];
    return {
      update(t, dur) {
        U.rise(label, U.seg(t, 0, 0.4));
        const p = U.out(U.seg(t, 0.3, Math.max(1, dur * 0.55)));
        const v = (s.from || 0) + ((s.to || 0) - (s.from || 0)) * p;
        const digits = `${s.prefix || ''}${U.inr(s.to || 0)}`.length;
        num.style.fontSize = `${Math.min(150, 760 / digits * 1.15)}px`;
        num.innerHTML = `${s.prefix || ''}${U.inr(v)}<span style="font-size:52px;color:#fff">${s.suffix || ''}</span>`;
        num.style.transform = `scale(${1 + (p >= 1 ? 0.04 * Math.sin(t * 6) : 0)})`;
        U.rise(note, U.seg(t, dur * 0.55, 0.5));
        icons.forEach((ic, i) => { U.pop(ic, U.seg(t, 0.2 + i * 0.15, 0.5)); U.steam(ic, t); ic.style.transform += ` translateY(${Math.sin(t * 2 + i) * 8}px)`; });
      },
    };
  },

  math(root, s) {
    const title = U.el(root, s.title || '', 'center kicker', 'top:110px');
    const n = s.lines.length;
    const top0 = 360 - n * 60;
    const lines = s.lines.map((toks, li) => {
      const row = U.el(root, '', 'mline', `top:${top0 + li * 125}px`);
      const els = toks.map((tok, ti) => {
        const isOp = ['×', '=', '−', '+', '÷'].includes(tok);
        const isRes = ti === toks.length - 1 && toks.includes('=');
        return U.el(row, tok, `tok${isOp ? ' op' : ''}${isRes ? ' res' : ''}`);
      });
      return els;
    });
    const res = s.result ? U.el(root, s.result, 'center h2 hl', `top:${top0 + n * 125 + 20}px`) : null;
    return {
      update(t, dur) {
        U.rise(title, U.seg(t, 0, 0.4));
        lines.forEach((els, li) => {
          const start = U.at(li, n + (res ? 1 : 0), dur, 0.05, 0.75);
          els.forEach((e, ei) => U.pop(e, U.seg(t, start + ei * 0.3, 0.45)));
        });
        if (res) U.pop(res, U.seg(t, U.at(n, n + 1, dur, 0.05, 0.75), 0.5));
      },
    };
  },

  breakdown(root, s) {
    const title = U.el(root, s.title || '', 'center h2', 'top:80px');
    const n = s.items.length;
    const max = Math.max(...s.items.map(i => i.value));
    const colors = ['var(--yellow)', 'var(--blue)', 'var(--orange)', 'var(--green)', 'var(--red)', '#b388ff'];
    const top0 = 170 + Math.max(0, (5 - n) * 30);
    const rows = s.items.map((it, i) => {
      const r = U.el(root, `<div class="bar-label">${it.label}</div><div class="bar-track"><div class="bar-fill" style="background:${it.color || colors[i % colors.length]}"></div></div><div class="bar-val"></div>`, 'bar-row', `top:${top0 + i * 82}px`);
      return { r, fill: r.querySelector('.bar-fill'), val: r.querySelector('.bar-val'), it };
    });
    const total = s.total ? U.el(root, s.total, 'center h2 hl', `top:${top0 + n * 82 + 26}px`) : null;
    return {
      update(t, dur) {
        U.rise(title, U.seg(t, 0, 0.4));
        rows.forEach(({ r, fill, val, it }, i) => {
          const st = U.at(i, n + (total ? 1 : 0), dur, 0.08, 0.78);
          U.slide(r, U.seg(t, st, 0.4));
          const p = U.out(U.seg(t, st + 0.2, 0.9));
          fill.style.width = `${(it.value / max) * 100 * p}%`;
          val.textContent = `${s.prefix ?? '₹'}${it.decimals ? (it.value * p).toFixed(it.decimals) : U.inr(it.value * p)}`;
        });
        if (total) U.pop(total, U.seg(t, U.at(n, n + 1, dur, 0.08, 0.78), 0.5));
      },
    };
  },

  list(root, s) {
    const title = U.el(root, s.title || '', 'center h1', `top:70px;font-size:50px;${s.tone === 'dark' ? 'color:var(--red)' : ''}`);
    const n = s.items.length;
    const top0 = 180 + Math.max(0, (5 - n) * 22);
    const items = s.items.map((txt, i) => U.el(root, `<span class="ic">${(s.icons && s.icons[i]) || s.icon || '✅'}</span><span>${txt}</span>`,
      'li', `top:${top0 + i * 98}px;${s.tone === 'dark' ? 'border-left-color:var(--red)' : ''}`));
    return {
      update(t, dur) {
        U.pop(title, U.seg(t, 0, 0.5));
        items.forEach((it, i) => U.slide(it, U.seg(t, U.at(i, n, dur, 0.1, 0.75), 0.5)));
      },
    };
  },

  versus(root, s) {
    const mk = (side, x, bg) => U.el(root, `<h3>${side.title}</h3>${side.items.map(i => `<div class="it">${i}</div>`).join('')}`,
      'vs-col', `left:${x}px;background:${bg}`);
    const title = s.title ? U.el(root, s.title, 'center h2', 'top:60px') : null;
    const L = mk(s.left, 80, 'rgba(255,77,77,.16);border:3px solid var(--red)');
    const R = mk(s.right, 720, 'rgba(46,229,157,.12);border:3px solid var(--green)');
    const badge = U.el(root, 'VS', 'vs-badge');
    const lis = [...L.querySelectorAll('.it'), ...R.querySelectorAll('.it')];
    return {
      update(t, dur) {
        if (title) U.rise(title, U.seg(t, 0, 0.4));
        U.slide(L, U.seg(t, 0.1, 0.6), -120);
        U.slide(R, U.seg(t, dur * 0.45, 0.6), 120);
        U.pop(badge, U.seg(t, 0.4, 0.5));
        const nl = s.left.items.length;
        lis.forEach((li, i) => {
          const st = i < nl ? 0.4 + (i / nl) * dur * 0.4 : dur * 0.45 + 0.3 + ((i - nl) / (lis.length - nl)) * dur * 0.4;
          U.rise(li, U.seg(t, st, 0.4), 20);
        });
      },
    };
  },

  outro(root, s, ctx) {
    const p = s.character ? U.person(root, ctx.char(s.character), 'happy', 140, 200, 0.95) : null;
    const ch = U.el(root, ctx.channel, 'abs h1', 'left:520px;top:200px');
    const tag = U.el(root, ctx.tagline || '', 'abs h2 muted', 'left:520px;top:280px;font-size:28px;width:680px');
    const btn = U.el(root, '🔔 SUBSCRIBE', 'abs', 'left:520px;top:380px;background:var(--red);padding:18px 40px;border-radius:12px;font-size:40px;font-weight:900');
    const next = U.el(root, s.next || '', 'abs h2', 'left:520px;top:500px;font-size:30px;color:var(--yellow);width:680px');
    return {
      update(t, dur) {
        U.animP(p, t, true, U.seg(t, 0, 0.6));
        U.slide(ch, U.seg(t, 0.2, 0.5), 80);
        U.slide(tag, U.seg(t, 0.4, 0.5), 80);
        const bp = U.seg(t, 0.8, 0.6);
        U.pop(btn, bp);
        if (bp >= 1) btn.style.transform = `scale(${1 + 0.05 * Math.sin(t * 5)})`;
        U.rise(next, U.seg(t, dur * 0.5, 0.5));
      },
    };
  },

  // Thumbnail (still frame, rendered at t = large)
  thumbnail(root, s, ctx) {
    root.parentElement.querySelector('#bg').style.background = s.bg || 'linear-gradient(135deg,#ffd23f,#ff9f1c)';
    const big = U.el(root, s.big, 'abs', 'left:40px;top:50px;font-size:108px;font-weight:900;color:#fff;-webkit-text-stroke:8px #10203a;paint-order:stroke fill;line-height:1');
    const l2 = U.el(root, s.line2, 'abs', 'left:44px;top:200px;font-size:76px;font-weight:900;color:#10203a;line-height:1.15;max-width:700px');
    const tag = U.el(root, s.tag || '', 'abs', 'left:44px;top:560px;background:#ff2d2d;color:#fff;font-size:52px;font-weight:900;padding:6px 22px;border-radius:10px;transform:rotate(-3deg)');
    const prop = s.prop ? U.el(root, ART.PROPS[s.prop](), 'abs', 'left:600px;top:380px;transform:scale(.75);transform-origin:0 0') : null;
    const p = s.character ? U.person(root, ctx.char(s.character), s.mood || 'shock', 920, 200, 1.1) : null;
    return { update(t) { if (p) { p.style.transform = 'scale(1.1)'; ART.animatePerson(p.querySelector('svg'), 1.0, false); } if (prop) U.steam(prop, 0.5); } };
  },
};
