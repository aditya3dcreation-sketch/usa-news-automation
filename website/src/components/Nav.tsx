"use client";
import { useEffect, useRef } from "react";
import gsap from "gsap";
import CanLogo from "./CanLogo";
import { cartCount, useStore } from "@/lib/store";
import { VIEW } from "@/lib/rig";
import { lenis } from "@/lib/scroll";
import { popBadge } from "@/lib/fly";

const LINKS = [
  { id: "hero", label: "Flavours" },
  { id: "dive", label: "Dive in" },
  { id: "taste", label: "Taste" },
  { id: "range", label: "Shop" },
];

export const goTo = (id: string) => {
  const el = document.getElementById(id);
  if (!el) return;
  const y = el.getBoundingClientRect().top + window.scrollY + (id === "range" ? -60 : 0);
  if (lenis) lenis.scrollTo(y, { duration: 1.6 });
  else window.scrollTo({ top: y, behavior: "smooth" });
};

export default function Nav() {
  const count = useStore((s) => cartCount(s.cart));
  const menu = useStore((s) => s.menu);
  const setMenu = useStore((s) => s.setMenu);
  const linksRef = useRef<HTMLDivElement>(null);
  const pill = useRef<HTMLSpanElement>(null);
  const prev = useRef(count);

  useEffect(() => {
    if (count !== prev.current) popBadge();
    prev.current = count;
  }, [count]);

  // current link: last section whose top is above 45% of the viewport
  useEffect(() => {
    let tops: number[] = [];
    let darkRange: [number, number][] = [];
    const refresh = () => {
      tops = LINKS.map((l) => {
        const el = document.getElementById(l.id);
        return el ? el.getBoundingClientRect().top + window.scrollY : 0;
      });
      darkRange = ["read"].map((id) => {
        const el = document.getElementById(id);
        if (!el) return [0, 0] as [number, number];
        const t = el.getBoundingClientRect().top + window.scrollY;
        return [t - VIEW.h * 0.5, t + el.offsetHeight - VIEW.h * 0.6] as [number, number];
      });
    };
    refresh();
    const ro = new ResizeObserver(refresh);
    ro.observe(document.body);
    let cur = -1;
    let dark = false;
    const move = (i: number) => {
      const wrap = linksRef.current;
      const p = pill.current;
      if (!wrap || !p) return;
      const a = wrap.querySelectorAll<HTMLAnchorElement>("a")[i];
      wrap.querySelectorAll("a").forEach((el, k) => el.classList.toggle("on", k === i));
      if (!a) return;
      gsap.to(p, { x: a.offsetLeft, width: a.offsetWidth, duration: 0.7, ease: "expo.out" });
      gsap.fromTo(p, { scaleY: 0.8 }, { scaleY: 1, duration: 0.5, ease: "back.out(2)" });
    };
    const tick = () => {
      const y = VIEW.y + VIEW.h * 0.45;
      let i = 0;
      for (let k = 0; k < tops.length; k++) if (tops[k] <= y) i = k;
      if (i !== cur) {
        cur = i;
        move(i);
      }
      const d = darkRange.some(([a, b]) => VIEW.y > a && VIEW.y < b);
      if (d !== dark) {
        dark = d;
        document.documentElement.classList.toggle("nav-dark", d);
      }
    };
    gsap.ticker.add(tick);
    return () => {
      gsap.ticker.remove(tick);
      ro.disconnect();
    };
  }, []);

  useEffect(() => {
    if (menu) lenis?.stop();
    else if (useStore.getState().entered) lenis?.start();
    if (menu) gsap.fromTo(".menu-item", { yPercent: 110 }, { yPercent: 0, duration: 0.8, stagger: 0.06, ease: "expo.out", delay: 0.2 });
  }, [menu]);

  const click = (id: string) => (e: React.MouseEvent) => {
    e.preventDefault();
    setMenu(false);
    goTo(id);
  };

  return (
    <>
      <header className="nav">
        <div className="nav-inner">
          <a href="#hero" className="nav-brand" onClick={click("hero")} aria-label="Mausam home">
            <span id="nav-logo-slot" className="nav-logo">
              <CanLogo id="nav" />
            </span>
            <span className="nav-word">MAUSAM</span>
          </a>
          <div className="nav-links" ref={linksRef}>
            <span className="nav-pill" ref={pill} />
            {LINKS.map((l) => (
              <a key={l.id} href={`#${l.id}`} onClick={click(l.id)}>
                {l.label}
              </a>
            ))}
          </div>
          <div className="nav-right">
            <a href="#range" className="cart" id="cart-pill" onClick={click("range")}>
              Cart
              <span id="cart-badge" className="badge">
                {count}
              </span>
            </a>
            <button className={`burger ${menu ? "x" : ""}`} aria-label="Menu" aria-expanded={menu} onClick={() => setMenu(!menu)}>
              <i />
              <i />
            </button>
          </div>
        </div>
      </header>
      <div className={`menu ${menu ? "open" : ""}`} aria-hidden={!menu}>
        <ul>
          {LINKS.map((l, i) => (
            <li key={l.id}>
              <a href={`#${l.id}`} className="menu-item" onClick={click(l.id)}>
                <small>0{i + 1}</small>
                {l.label}
              </a>
            </li>
          ))}
        </ul>
        <p className="menu-foot">Sparkling sodas for every season · Jaipur</p>
      </div>
    </>
  );
}

export function Toast() {
  const toast = useStore((s) => s.toast);
  const el = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!toast || !el.current) return;
    const t = gsap.timeline();
    t.fromTo(el.current, { y: -20, opacity: 0 }, { y: 0, opacity: 1, duration: 0.5, ease: "expo.out" }).to(
      el.current,
      { y: -20, opacity: 0, duration: 0.4, ease: "power2.in" },
      2.2
    );
    return () => {
      t.kill();
    };
  }, [toast]);
  return (
    <div className="toast" ref={el} role="status" aria-live="polite">
      <i />
      {toast?.msg}
    </div>
  );
}
