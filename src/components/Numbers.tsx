"use client";

import { useEffect, useRef } from "react";
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { figures } from "@/data/news";

gsap.registerPlugin(ScrollTrigger);

export function Numbers() {
  const root = useRef<HTMLElement>(null);

  useEffect(() => {
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const ctx = gsap.context(() => {
      gsap.utils.toArray<HTMLElement>(".num").forEach((el) => {
        const target = Number(el.dataset.value);
        if (reduced) return;
        const obj = { v: 0 };
        el.textContent = "0";
        gsap.to(obj, {
          v: target,
          duration: 2,
          ease: "power2.out",
          scrollTrigger: { trigger: el, start: "top 90%" },
          onUpdate: () => {
            el.textContent = Math.round(obj.v).toLocaleString("en-US");
          },
        });
      });
    }, root);
    return () => ctx.revert();
  }, []);

  return (
    <section ref={root} className="border-y border-ink/15 px-5 py-16 md:px-10">
      <p className="caps mb-10 text-center text-ink-soft">By the numbers</p>
      <div className="grid grid-cols-2 gap-y-10 md:grid-cols-4">
        {figures.map((f) => (
          <div key={f.label} className="border-ink/15 px-4 text-center md:border-l md:first:border-l-0">
            <p className="font-serif text-5xl font-bold text-navy md:text-6xl">
              <span className="num" data-value={f.value}>
                {f.value.toLocaleString("en-US")}
              </span>
              <span className="text-red">{f.suffix}</span>
            </p>
            <p className="mt-2 text-sm text-ink-soft">{f.label}</p>
          </div>
        ))}
      </div>
    </section>
  );
}
