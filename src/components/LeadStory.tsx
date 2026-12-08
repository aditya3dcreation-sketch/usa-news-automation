"use client";

import { useEffect, useRef } from "react";
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { leadStory as s } from "@/data/news";

gsap.registerPlugin(ScrollTrigger);

export function LeadStory() {
  const root = useRef<HTMLElement>(null);
  const art = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const ctx = gsap.context(() => {
      gsap.from(".lead-word", {
        yPercent: 100,
        opacity: 0,
        duration: 1,
        ease: "expo.out",
        stagger: 0.04,
        delay: 0.35,
      });
      gsap.from(".lead-fade", { opacity: 0, y: 24, duration: 1, delay: 0.9, stagger: 0.12 });

      // Parallax: stripes drift and the art panel slowly zooms while scrolling past.
      gsap.to(art.current, {
        "--shift": "140px",
        scale: 1.08,
        ease: "none",
        scrollTrigger: { trigger: root.current, start: "top top", end: "bottom top", scrub: true },
      });
    }, root);
    return () => ctx.revert();
  }, []);

  return (
    <section ref={root} className="grid gap-8 px-5 py-10 md:grid-cols-12 md:gap-10 md:px-10 md:py-16">
      <div className="md:col-span-7 md:pr-6">
        <p className="caps lead-fade mb-5 text-red">
          {s.category} · Lead story · {s.minutes} min read
        </p>
        <h2 className="font-serif text-4xl leading-[1.05] font-bold md:text-6xl">
          {s.title.split(" ").map((w, i) => (
            <span key={i} className="inline-block overflow-hidden pb-1 align-bottom">
              <span className="lead-word inline-block">{w}&nbsp;</span>
            </span>
          ))}
        </h2>
        <p className="lead-fade mt-6 max-w-xl text-lg leading-relaxed text-ink-soft">{s.dek}</p>
        <div className="lead-fade mt-8 flex items-center gap-4">
          <a
            href="#top-stories"
            className="caps rounded-full bg-ink px-6 py-3 text-paper transition hover:bg-red"
          >
            Read the briefing
          </a>
          <span className="text-sm text-ink-soft">By the Ledger Desk</span>
        </div>
      </div>

      <div className="relative overflow-hidden rounded-sm md:col-span-5">
        <div
          ref={art}
          className="cover aspect-[4/5] h-full w-full md:aspect-auto md:min-h-[520px]"
          style={{ "--c1": s.tone[0], "--c2": s.tone[1] } as React.CSSProperties}
        />
        <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/70 to-transparent p-6 text-paper">
          <p className="caps text-gold">Special report</p>
          <p className="mt-1 font-serif text-2xl">Fifty states. Fifty test cases.</p>
        </div>
      </div>
    </section>
  );
}
