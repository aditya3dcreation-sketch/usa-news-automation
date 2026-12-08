"use client";

import { useEffect, useRef } from "react";
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { topStories } from "@/data/news";

gsap.registerPlugin(ScrollTrigger);

export function TopStories() {
  const root = useRef<HTMLElement>(null);

  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const ctx = gsap.context(() => {
      gsap.set(".story-card", { opacity: 0, y: 60 });
      ScrollTrigger.batch(".story-card", {
        start: "top 88%",
        onEnter: (els) =>
          gsap.to(els, { opacity: 1, y: 0, duration: 0.9, ease: "power3.out", stagger: 0.1, overwrite: true }),
      });
      gsap.from(".ts-heading", {
        opacity: 0,
        x: -40,
        duration: 1,
        ease: "power3.out",
        scrollTrigger: { trigger: ".ts-heading", start: "top 85%" },
      });
    }, root);
    return () => ctx.revert();
  }, []);

  return (
    <section id="top-stories" ref={root} className="scroll-mt-14 px-5 py-16 md:px-10">
      <div className="ts-heading rule-double mb-10 flex items-end justify-between pt-4">
        <h2 className="font-serif text-3xl font-bold md:text-5xl">Top stories</h2>
        <span className="caps text-ink-soft">{topStories.length} stories</span>
      </div>

      <div className="grid gap-x-8 gap-y-12 sm:grid-cols-2 lg:grid-cols-3">
        {topStories.map((s) => (
          <article key={s.id} className="story-card group cursor-pointer">
            <div className="overflow-hidden rounded-sm">
              <div
                className="cover aspect-[16/10] transition-transform duration-700 ease-out group-hover:scale-105"
                style={{ "--c1": s.tone[0], "--c2": s.tone[1] } as React.CSSProperties}
              />
            </div>
            <p className="caps mt-4 text-red">
              {s.category}
              {s.state && <span className="text-ink-soft"> · {s.state}</span>}
            </p>
            <h3 className="mt-2 font-serif text-2xl leading-snug font-semibold decoration-red decoration-2 underline-offset-4 group-hover:underline">
              {s.title}
            </h3>
            <p className="mt-2 leading-relaxed text-ink-soft">{s.dek}</p>
            <p className="mt-3 text-xs text-ink-soft">{s.minutes} min read</p>
          </article>
        ))}
      </div>
    </section>
  );
}
