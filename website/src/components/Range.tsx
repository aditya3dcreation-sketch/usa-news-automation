"use client";
import { useEffect, useRef } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { FLAVOURS, formatINR } from "@/lib/data";
import { RANGE } from "@/lib/rig";
import { useStore } from "@/lib/store";
import { flyToCart } from "@/lib/fly";
import { measureRange } from "@/lib/scroll";

export default function Range() {
  const open = useStore((s) => s.open);
  const setOpen = useStore((s) => s.setOpen);
  const boxes = useRef<(HTMLDivElement | null)[]>([]);
  const cards = useRef<(HTMLElement | null)[]>([]);

  useEffect(() => {
    const ro = new ResizeObserver(() => measureRange());
    const el = document.getElementById("range");
    if (el) ro.observe(el);
    const esc = (e: KeyboardEvent) => e.key === "Escape" && setOpen(null);
    window.addEventListener("keydown", esc);
    const st = ScrollTrigger.create({ trigger: "#range", start: "top bottom", end: "bottom top", onLeave: () => setOpen(null), onLeaveBack: () => setOpen(null) });
    return () => {
      ro.disconnect();
      window.removeEventListener("keydown", esc);
      st.kill();
    };
  }, [setOpen]);

  const tap = (i: number, e: React.MouseEvent | React.KeyboardEvent) => {
    const opening = open !== i;
    setOpen(opening ? i : null);
    if (!opening) return;
    const card = cards.current[i];
    if (card) {
      const r = card.getBoundingClientRect();
      const x = "clientX" in e && e.clientX ? e.clientX - r.left : r.width / 2;
      const y = "clientY" in e && e.clientY ? e.clientY - r.top : r.height / 2;
      card.style.setProperty("--tx", `${x}px`);
      card.style.setProperty("--ty", `${y}px`);
      card.classList.remove("shock");
      void card.offsetWidth;
      card.classList.add("shock");
      gsap.fromTo(card, { scale: 0.96 }, { scale: 1, duration: 0.6, ease: "elastic.out(1, 0.45)" });
    }
    gsap.to(RANGE.fx[i], { spin: RANGE.fx[i].spin + Math.PI * 2, duration: 1.4, ease: "power3.inOut" });
  };

  const add = (i: number, e: React.MouseEvent) => {
    e.stopPropagation();
    flyToCart(boxes.current[i], i);
  };

  return (
    <section id="range" className="range" aria-label="The range">
      <div className="range-head">
        <p className="tag">(05) The range</p>
        <h2 className="giant range-title" data-vel>
          THE <em>line-up</em>
        </h2>
        <p className="range-sub">Five seasons. One fridge. Zero filler.</p>
      </div>
      <div className={`cards ${open !== null ? "has-open" : ""}`}>
        {FLAVOURS.map((f, i) => (
          <article
            key={f.id}
            ref={(el) => { cards.current[i] = el; }}
            className={`card ${open === i ? "open" : ""}`}
            style={
              {
                "--a": f.colors.accent,
                "--c": f.colors.can,
                "--d": f.colors.deep,
                "--s": f.colors.soft,
              } as React.CSSProperties
            }
            tabIndex={0}
            role="button"
            aria-label={`${f.name}, ${f.style}. ${open === i ? "Close" : "Open"} details`}
            onMouseEnter={() => (RANGE.hover = i)}
            onMouseLeave={() => (RANGE.hover = -1)}
            onClick={(e) => tap(i, e)}
            onKeyDown={(e) => (e.key === "Enter" || e.key === " ") && (e.preventDefault(), tap(i, e))}
          >
            <div className="card-flip">
              <div className="card-face front">
                <header>
                  <span className="card-deva">{f.deva}</span>
                  <h3>{f.name}</h3>
                  <p>{f.style}</p>
                </header>
                <div className="can-box" data-canbox ref={(el) => { boxes.current[i] = el; }} />
                <footer>
                  <span>{formatINR(f.price)}</span>
                  <button className="plus" aria-label={`Add ${f.name} to cart`} onClick={(e) => add(i, e)}>
                    +
                  </button>
                </footer>
              </div>
              <div className="card-face back">
                <p className="card-season">
                  {f.season} · {f.months}
                </p>
                <h3>{f.name}</h3>
                <dl>
                  <div>
                    <dt>kcal</dt>
                    <dd>{f.kcal}</dd>
                  </div>
                  <div>
                    <dt>sugar</dt>
                    <dd>{f.sugar}g</dd>
                  </div>
                  <div>
                    <dt>serve</dt>
                    <dd>{f.temp}°</dd>
                  </div>
                </dl>
                <ul className="chips">
                  {f.notes.map((n) => (
                    <li key={n.title}>{n.title}</li>
                  ))}
                </ul>
                <button className="btn-add" onClick={(e) => add(i, e)}>
                  Add · {formatINR(f.price)}
                </button>
              </div>
            </div>
            <i className="flash" />
          </article>
        ))}
      </div>
    </section>
  );
}
