"use client";
import { useEffect, useRef, useState } from "react";
import gsap from "gsap";
import CanLogo, { LogoHandle } from "./CanLogo";
import { useStore } from "@/lib/store";
import { VIEW } from "@/lib/rig";

export default function Gate({ onOpen }: { onOpen: () => void }) {
  const [gone, setGone] = useState(false);
  const gate = useRef<HTMLDivElement>(null);
  const num = useRef<HTMLSpanElement>(null);
  const status = useRef<HTMLParagraphElement>(null);
  const fly = useRef<HTMLDivElement>(null);
  const logo = useRef<LogoHandle>(null);

  useEffect(() => {
    let seen = false;
    try {
      seen = sessionStorage.getItem("mausam-intro") === "1";
    } catch {
      /* storage blocked */
    }
    const reduced = VIEW.reduced || matchMedia("(prefers-reduced-motion: reduce)").matches;
    const speed = seen ? 1.8 : 1;
    const o = { v: 0 };
    const write = () => {
      if (num.current) num.current.textContent = String(Math.round(o.v));
      logo.current?.setLevel(0.08 + (o.v / 100) * 0.74);
    };
    const counter = gsap.to(o, { v: 86, duration: reduced ? 0.4 : 2.2 / speed, ease: "power2.out", onUpdate: write });
    gsap.fromTo(".gate-logo svg", { scale: 0.6, opacity: 0, rotation: -12 }, { scale: 1, opacity: 1, rotation: 0, duration: 0.9, ease: "back.out(1.7)" });

    let started = false;
    const setStatus = (t: string) => {
      if (status.current) status.current.textContent = t;
    };
    const open = () => {
      try {
        sessionStorage.setItem("mausam-intro", "1");
      } catch {
        /* storage blocked */
      }
      onOpen();
      const g = gate.current;
      if (g) gsap.to(g, { clipPath: "inset(0% 0% 100% 0%)", duration: reduced ? 0.3 : 0.95, ease: "expo.inOut" });
      const f = fly.current;
      const slot = document.getElementById("nav-logo-slot");
      if (f && slot) {
        const a = f.getBoundingClientRect();
        const b = slot.getBoundingClientRect();
        const k = b.height / a.height;
        const dx = b.left + b.width / 2 - (a.left + a.width / 2);
        const dy = b.top + b.height / 2 - (a.top + a.height / 2);
        const tw = { t: 0 };
        gsap.to(tw, {
          t: 1,
          duration: reduced ? 0.3 : 1.4,
          ease: "expo.inOut",
          onUpdate: () => {
            const t = tw.t;
            const arc = 40 * Math.sin(Math.PI * t);
            const spin = 12 * Math.sin(Math.PI * t);
            f.style.transform = `translate3d(${dx * t}px, ${dy * t - arc}px, 0) scale(${1 + (k - 1) * t}) rotate(${spin}deg)`;
          },
          onComplete: () => {
            document.documentElement.classList.add("logo-docked");
            setGone(true);
          },
        });
      } else {
        document.documentElement.classList.add("logo-docked");
        setTimeout(() => setGone(true), 1000);
      }
    };
    const finale = () => {
      if (reduced) return open();
      setStatus("Cracking one open");
      const svg = logo.current?.root;
      const tl = gsap.timeline({ onComplete: open });
      tl.timeScale(speed);
      if (svg) {
        tl.to(svg.querySelector(".logo-tab"), { rotation: -28, transformOrigin: "28px 5px", duration: 0.25, ease: "back.out(3)" }, 0.1)
          .add(() => logo.current?.kick(5), 0.2)
          .fromTo(svg, { scaleX: 1, scaleY: 1 }, { scaleX: 1.1, scaleY: 0.9, duration: 0.12, yoyo: true, repeat: 1, ease: "power2.out" }, 0.2)
          .add(() => setStatus("Cheers!"), 0.55)
          .to(svg, { rotation: -14, duration: 0.35, ease: "power2.inOut" }, 0.55)
          .to(svg, { rotation: 0, duration: 0.7, ease: "elastic.out(1, 0.35)" }, 0.9)
          .fromTo(".gate-burst i", { scale: 0, opacity: 1 }, { scale: 1, opacity: 0, duration: 0.6, stagger: 0.015, ease: "power2.out" }, 0.22)
          .to({}, { duration: 0.15 });
      } else tl.to({}, { duration: 0.6 });
    };
    const go = () => {
      if (started) return;
      started = true;
      counter.kill();
      gsap.to(o, {
        v: 100,
        duration: 0.35,
        onUpdate: write,
        onComplete: () => {
          if (num.current) gsap.fromTo(num.current, { scale: 1.25 }, { scale: 1, duration: 0.5, ease: "elastic.out(1,0.4)" });
          setTimeout(finale, 250 / speed);
        },
      });
    };
    setStatus("Chilling the cans");
    const unsub = useStore.subscribe((s) => {
      if (s.ready) setTimeout(go, Math.max(0, 1200 / speed - performance.now()));
    });
    if (useStore.getState().ready) go();
    return () => {
      unsub();
      counter.kill();
    };
  }, [onOpen]);

  if (gone) return null;
  return (
    <>
      <div className="gate" ref={gate}>
        <div className="gate-inner">
          <p className="gate-num">
            <span ref={num}>0</span>
            <small>%</small>
          </p>
          <p className="gate-status" ref={status} aria-live="polite" />
        </div>
      </div>
      <div className="gate-logo" ref={fly}>
        <div className="gate-burst" aria-hidden>
          {Array.from({ length: 10 }).map((_, i) => (
            <i key={i} style={{ transform: `rotate(${i * 36}deg)` }} />
          ))}
        </div>
        <CanLogo id="gate" ref={logo} initial={0.08} />
      </div>
    </>
  );
}
