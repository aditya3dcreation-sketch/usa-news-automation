"use client";
import { useEffect, useMemo, useRef } from "react";
import gsap from "gsap";
import { FLAVOURS, N, formatINR, pad2 } from "@/lib/data";
import { HERO, RIG, VIEW } from "@/lib/rig";
import { useStore } from "@/lib/store";
import { rng } from "@/lib/labels";
import { flyToCart } from "@/lib/fly";

/** rough brush swipes + spatter, deterministic so SSR and client agree */
function swipes(i: number) {
  const r = rng(i * 31 + 5);
  const strokes: { d: string; fill: string; op: number }[] = [];
  const fills = ["var(--a)", "var(--s)", "var(--a)", "var(--d)"];
  for (let k = 0; k < 4; k++) {
    const y0 = 210 - k * 34 + (r() - 0.5) * 10;
    const th = 46 + r() * 30;
    const rise = 40 + r() * 40;
    let top = "";
    let bot = "";
    const n = 26;
    for (let j = 0; j <= n; j++) {
      const x = 40 + (j / n) * 920;
      const y = y0 - (j / n) * rise;
      const jt = (r() - 0.5) * 9;
      top += `${j ? " L" : "M"} ${x.toFixed(0)} ${(y - th / 2 + jt).toFixed(1)}`;
      bot = ` L ${x.toFixed(0)} ${(y + th / 2 + (r() - 0.5) * 12).toFixed(1)}` + bot;
    }
    strokes.push({ d: top + bot + " Z", fill: fills[k], op: k === 3 ? 0.18 : 0.85 - k * 0.12 });
  }
  const dots = Array.from({ length: 56 }, () => ({
    cx: 40 + r() * 920,
    cy: 40 + r() * 230,
    rr: 1.5 + Math.pow(r(), 3) * 12,
    d: r(),
  }));
  return { strokes, dots };
}

export default function Hero() {
  const active = useStore((s) => s.active);
  const f = FLAVOURS[active];
  const names = useRef<(HTMLDivElement | null)[]>([]);
  const art = useMemo(() => FLAVOURS.map((_, i) => swipes(i)), []);
  const lastPos = useRef({ pos: 0, t: 0, stretch: 1 });

  const renderNames = () => {
    const now = performance.now();
    const lp = lastPos.current;
    const dt = Math.max(1, now - lp.t) / 1000;
    const speed = Math.abs(HERO.pos - lp.pos) / dt;
    lp.pos = HERO.pos;
    lp.t = now;
    lp.stretch += (1 + Math.min(0.55, speed * 0.16) - lp.stretch) * 0.35;
    const blur = !VIEW.touch && !VIEW.reduced && !/^((?!chrome|android).)*safari/i.test(navigator.userAgent);
    names.current.forEach((el, n) => {
      if (!el) return;
      const k = n + N * Math.round((HERO.pos - n) / N);
      const d = k - HERO.pos;
      const vis = Math.abs(d) < 1.2;
      el.style.visibility = vis ? "visible" : "hidden";
      if (!vis) return;
      el.style.transform = `translate3d(${(d * 100).toFixed(3)}vw, -50%, 0) scaleX(${lp.stretch.toFixed(3)})`;
      el.style.filter = blur && lp.stretch > 1.03 ? `blur(${Math.min(14, (lp.stretch - 1) * 40).toFixed(1)}px)` : "";
    });
  };

  const paint = (i: number, delay = 0) => {
    const el = names.current[i];
    if (!el) return;
    el.classList.remove("painted");
    void el.offsetWidth;
    setTimeout(() => el.classList.add("painted"), delay);
  };

  // react to beer changes (store subscription, not page re-render)
  useEffect(() => {
    renderNames();
    const unsub = useStore.subscribe((s, p) => {
      if (s.active === p.active) return;
      const from = p.active, to = s.active, dir = s.dir;
      let steps = (((to - from) % N) + N) % N;
      if (dir < 0) steps = steps - N;
      if (steps === 0) steps = dir * N;
      gsap.to(HERO, {
        pos: HERO.pos + steps,
        duration: 0.95 + 0.15 * (Math.abs(steps) - 1),
        ease: "power3.inOut",
        overwrite: true,
        onUpdate: renderNames,
        onComplete: () => {
          lastPos.current.stretch = 1;
          renderNames();
        },
      });
      const old = HERO.cans[from];
      old.side = -dir;
      gsap.to(old, { off: 1, duration: 0.7, ease: "power3.in", overwrite: true });
      const nw = HERO.cans[to];
      if (nw.off > 0.9) {
        nw.off = 1;
        nw.side = dir;
      }
      gsap.to(nw, { off: 0, duration: 1.15, ease: "power4.out", delay: 0.3, overwrite: true });
      const now = performance.now() / 1000;
      HERO.garnish.forEach((g, i) => {
        if (i === to) Object.assign(g, { mode: "arriving", t0: now, side: dir });
        else if (g.mode !== "out") Object.assign(g, { mode: "leaving", t0: now, side: -dir });
      });
      paint(to, 420);
      gsap.fromTo(".hero-copy > *", { x: 28 * dir, opacity: 0 }, { x: 0, opacity: 1, duration: 0.7, stagger: 0.05, delay: 0.25, ease: "expo.out", overwrite: true });
    });
    return unsub;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // intro after the gate
  useEffect(() => {
    const run = () => {
      gsap.to(RIG, { intro: 1, duration: VIEW.reduced ? 0.01 : 2.4, ease: "power3.out" });
      Object.assign(HERO.garnish[0], { mode: "arriving", t0: performance.now() / 1000 + 0.5, side: 1 });
      paint(0, 600);
      gsap.fromTo(".hero-ui", { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 1.1, stagger: 0.08, delay: 0.9, ease: "expo.out" });
    };
    if (useStore.getState().entered) run();
    const unsub = useStore.subscribe((s, p) => {
      if (s.entered && !p.entered) run();
    });
    return unsub;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // keyboard, swipe, sideways wheel
  useEffect(() => {
    const can = () => RIG.story < 0.05 && RIG.intro > 0.6 && !useStore.getState().menu;
    const key = (e: KeyboardEvent) => {
      if (!can()) return;
      if (e.key === "ArrowRight") useStore.getState().next(1);
      if (e.key === "ArrowLeft") useStore.getState().next(-1);
    };
    let wheelLock = 0;
    const wheel = (e: WheelEvent) => {
      if (!can()) return;
      if (Math.abs(e.deltaX) > Math.abs(e.deltaY) && Math.abs(e.deltaX) > 25 && performance.now() > wheelLock) {
        wheelLock = performance.now() + 800;
        useStore.getState().next(e.deltaX > 0 ? 1 : -1);
      }
    };
    window.addEventListener("keydown", key);
    window.addEventListener("wheel", wheel, { passive: true });
    return () => {
      window.removeEventListener("keydown", key);
      window.removeEventListener("wheel", wheel);
    };
  }, []);

  const down = useRef<{ x: number; y: number } | null>(null);
  const onDown = (e: React.PointerEvent) => {
    down.current = { x: e.clientX, y: e.clientY };
  };
  const onUp = (e: React.PointerEvent) => {
    const d = down.current;
    down.current = null;
    if (!d || RIG.story > 0.05) return;
    const dx = e.clientX - d.x, dy = e.clientY - d.y;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.2) useStore.getState().next(dx < 0 ? 1 : -1);
  };

  const buy = (e: React.MouseEvent) => {
    const rect = (e.currentTarget as HTMLElement).getBoundingClientRect();
    const src = new DOMRect(VIEW.w / 2 - 60, VIEW.h * 0.3, 120, Math.min(260, VIEW.h * 0.4));
    flyToCart(VIEW.mobile ? rect : src, active);
  };

  return (
    <section id="hero" className="stage hero" aria-label="Flavours">
      <div className="panel back hero-back">
        <div id="hero-names" className="hero-names">
          {FLAVOURS.map((fl, i) => (
            <div
              key={fl.id}
              ref={(el) => { names.current[i] = el; }}
              className="hero-name"
              aria-hidden={i !== active}
              style={
                {
                  "--a": fl.colors.accent,
                  "--d": fl.colors.deep,
                  "--s": fl.colors.soft,
                  "--len": fl.name.length,
                  visibility: i === 0 ? "visible" : "hidden",
                  transform: `translate3d(${i === 0 ? 0 : 100}vw, -50%, 0)`,
                } as React.CSSProperties
              }
            >
              <svg className="swipes" viewBox="0 0 1000 300" preserveAspectRatio="none" aria-hidden>
                {art[i].strokes.map((s, k) => (
                  <path key={k} d={s.d} fill={s.fill} opacity={s.op} />
                ))}
                {art[i].dots.map((d, k) => (
                  <circle key={k} cx={d.cx} cy={d.cy} r={d.rr} fill={d.d > 0.5 ? "var(--a)" : "var(--d)"} opacity={0.7} style={{ transitionDelay: `${250 + d.d * 350}ms` }} />
                ))}
              </svg>
              <span className="latin">{fl.name}</span>
              <span className="deva">{fl.deva}</span>
            </div>
          ))}
        </div>
      </div>

      <div id="hero-front" className="panel front hero-front" onPointerDown={onDown} onPointerUp={onUp}>
        <button className="hero-arrow hero-ui left" aria-label="Previous flavour" onClick={() => useStore.getState().next(-1)}>
          <svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7" /></svg>
        </button>
        <button className="hero-arrow hero-ui right" aria-label="Next flavour" onClick={() => useStore.getState().next(1)}>
          <svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7" /></svg>
        </button>

        <div className="hero-info hero-ui">
          <div className="hero-copy">
            <span className="chip">{pad2(active + 1)}</span>
            <p className="hero-style">
              <em>{f.style}</em> · {f.season}
            </p>
            <p className="hero-blurb">{f.blurb}</p>
            <p className="hero-meta">
              {f.volume} ml · {f.kcal} kcal · {f.sugar} g sugar
            </p>
          </div>
        </div>

        <div className="hero-pager hero-ui">
          <div className="dots">
            {FLAVOURS.map((fl, i) => (
              <button
                key={fl.id}
                className={i === active ? "on" : ""}
                aria-label={`Show ${fl.name}`}
                onClick={() => useStore.getState().setActive(i)}
              />
            ))}
          </div>
          <span className="count">
            {pad2(active + 1)} / {pad2(N)}
          </span>
        </div>

        <div className="hero-buy hero-ui">
          <span className="price">{formatINR(f.price)}</span>
          <button className="btn-buy" onClick={buy}>
            Add to cart <b>+</b>
          </button>
        </div>
        <p className="hero-hint hero-ui">Scroll to taste ↓</p>
      </div>
    </section>
  );
}
