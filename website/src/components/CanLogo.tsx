"use client";
import { forwardRef, useEffect, useImperativeHandle, useRef } from "react";
import gsap from "gsap";
import { RIG } from "@/lib/rig";

export type LogoHandle = { setLevel: (v: number) => void; kick: (v: number) => void; root: SVGSVGElement | null };

const TOP = 14, BOTTOM = 82, X0 = 8, X1 = 52;

/** A cartoon can whose liquid is a damped spring that stays level and sloshes with scroll speed. */
const CanLogo = forwardRef<LogoHandle, { id: string; initial?: number; className?: string }>(function CanLogo(
  { id, initial = 1, className },
  ref
) {
  const svg = useRef<SVGSVGElement>(null);
  const liq = useRef<SVGPathElement>(null);
  const foam = useRef<SVGPathElement>(null);
  const bubbles = useRef<(SVGCircleElement | null)[]>([]);
  const sim = useRef({ level: initial, target: initial, slope: 0, slopeV: 0, kick: 0, phase: 0, b: [0, 0, 0, 0, 0].map((_, i) => ({ y: 80 - i * 13, x: 16 + i * 7, s: 16 + i * 5 })) });

  useImperativeHandle(ref, () => ({
    setLevel: (v) => (sim.current.target = v),
    kick: (v) => (sim.current.kick += v),
    get root() {
      return svg.current;
    },
  }));

  useEffect(() => {
    const tick = (_t: number, dms: number) => {
      const el = svg.current;
      if (!el || !el.isConnected) return;
      const dt = Math.min(0.05, dms / 1000);
      const s = sim.current;
      const tilt = (Number(gsap.getProperty(el, "rotation")) || 0) * (Math.PI / 180);
      const targetSlope = Math.tan(-tilt) + Math.max(-0.22, Math.min(0.22, RIG.vel * -0.00006));
      s.slopeV += (targetSlope - s.slope) * 70 * dt - s.slopeV * 6 * dt;
      s.slope += s.slopeV * dt;
      s.kick *= Math.exp(-2.2 * dt);
      s.phase += dt * 3;
      const amp = 1.2 + s.kick + Math.min(5, Math.abs(s.slopeV) * 12);
      s.level += (s.target - s.level) * (1 - Math.exp(-5 * dt));
      const base = BOTTOM - (BOTTOM - TOP) * s.level;
      let d = `M ${X0 - 2} ${BOTTOM + 4}`;
      let df = "";
      for (let x = X0 - 2; x <= X1 + 2; x += 2) {
        const y = base + s.slope * (x - 30) + amp * Math.sin(x * 0.32 + s.phase * 2.3);
        d += ` L ${x} ${y.toFixed(2)}`;
        const y2 = base + s.slope * (x - 30) + amp * 0.6 * Math.sin(x * 0.5 - s.phase * 2.3) - 2;
        df += `${df ? " L" : "M"} ${x} ${y2.toFixed(2)}`;
      }
      d += ` L ${X1 + 2} ${BOTTOM + 4} Z`;
      liq.current?.setAttribute("d", d);
      foam.current?.setAttribute("d", df + ` L ${X1 + 2} ${(base + 5).toFixed(1)} L ${X0 - 2} ${(base + 5).toFixed(1)} Z`);
      s.b.forEach((b, i) => {
        b.y -= b.s * dt;
        if (b.y < base + 2) b.y = BOTTOM - 2;
        const c = bubbles.current[i];
        if (c) {
          c.setAttribute("cy", b.y.toFixed(1));
          c.setAttribute("cx", (b.x + Math.sin(s.phase + i) * 1.2).toFixed(1));
          c.setAttribute("opacity", s.level > 0.1 ? "0.8" : "0");
        }
      });
    };
    gsap.ticker.add(tick);
    return () => gsap.ticker.remove(tick);
  }, []);

  return (
    <svg ref={svg} viewBox="0 0 60 92" className={className} aria-hidden>
      <defs>
        <clipPath id={`${id}-body`}>
          <rect x="8" y="12" width="44" height="72" rx="9" />
        </clipPath>
      </defs>
      <rect x="8" y="12" width="44" height="72" rx="9" fill="#fffaf2" />
      <g clipPath={`url(#${id}-body)`}>
        <path ref={liq} fill="var(--accent)" className="logo-liquid" />
        <path ref={foam} fill="#fff6e6" opacity="0.9" />
        {[0, 1, 2, 3, 4].map((i) => (
          <circle key={i} ref={(el) => { bubbles.current[i] = el; }} r={1.3 + (i % 2) * 0.6} fill="#fff" opacity="0" />
        ))}
        <rect x="14" y="16" width="4" height="62" rx="2" fill="#fff" opacity="0.45" />
      </g>
      <rect x="8" y="12" width="44" height="72" rx="9" fill="none" stroke="#16120e" strokeWidth="3" />
      <rect x="13" y="5" width="34" height="8" rx="3" fill="#d6dbe1" stroke="#16120e" strokeWidth="2.5" />
      <g className="logo-tab">
        <ellipse cx="34" cy="5" rx="6" ry="2.4" fill="#eef1f4" stroke="#16120e" strokeWidth="1.8" />
      </g>
      <text x="30" y="58" textAnchor="middle" className="logo-m">M</text>
    </svg>
  );
});

export default CanLogo;
