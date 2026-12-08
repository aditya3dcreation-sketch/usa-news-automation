"use client";

import { useEffect, useRef } from "react";
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { regions } from "@/data/news";

gsap.registerPlugin(ScrollTrigger);

/**
 * Pinned section: vertical scrolling moves the region cards sideways.
 * On small screens / reduced motion it falls back to a native horizontal scroller.
 */
export function Regions() {
  const root = useRef<HTMLElement>(null);
  const track = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const mm = gsap.matchMedia();
    mm.add("(min-width: 768px) and (prefers-reduced-motion: no-preference)", () => {
      const el = track.current!;
      const distance = () => el.scrollWidth - window.innerWidth;
      gsap.to(el, {
        x: () => -distance(),
        ease: "none",
        scrollTrigger: {
          trigger: root.current,
          start: "top top",
          end: () => `+=${distance()}`,
          pin: true,
          scrub: 1,
          invalidateOnRefresh: true,
        },
      });
      gsap.to(".region-progress", {
        scaleX: 1,
        ease: "none",
        scrollTrigger: {
          trigger: root.current,
          start: "top top",
          end: () => `+=${distance()}`,
          scrub: true,
        },
      });
    });
    return () => mm.revert();
  }, []);

  return (
    <section ref={root} className="overflow-hidden bg-navy text-paper">
      <div className="flex min-h-screen flex-col justify-center py-16">
        <div className="mb-10 flex items-end justify-between px-5 md:px-10">
          <div>
            <p className="caps mb-3 text-gold">Across the states</p>
            <h2 className="font-serif text-4xl font-bold md:text-6xl">Coast to coast</h2>
          </div>
          <div className="hidden w-48 md:block">
            <div className="h-px bg-paper/20">
              <div className="region-progress h-px origin-left scale-x-0 bg-gold" />
            </div>
          </div>
        </div>

        <div
          ref={track}
          className="flex gap-6 overflow-x-auto px-5 pb-4 md:w-max md:overflow-visible md:px-10"
        >
          {regions.map((r, i) => (
            <article
              key={r.name}
              className="flex w-[80vw] shrink-0 flex-col overflow-hidden rounded-sm bg-paper/5 ring-1 ring-paper/10 md:w-[34vw]"
            >
              <div
                className="cover h-52 md:h-64"
                style={{ "--c1": r.tone[0], "--c2": r.tone[1] } as React.CSSProperties}
              >
                <span className="absolute top-4 left-5 z-10 font-serif text-6xl font-bold text-paper/90">
                  0{i + 1}
                </span>
              </div>
              <div className="flex flex-1 flex-col p-6">
                <div className="flex items-baseline justify-between">
                  <h3 className="font-serif text-3xl font-semibold">{r.name}</h3>
                  <span className="text-sm text-paper/60">
                    <strong className="text-gold">{r.stat}</strong> {r.statLabel}
                  </span>
                </div>
                <p className="caps mt-2 text-paper/50">{r.states}</p>
                <p className="mt-5 text-lg leading-snug">{r.headline}</p>
                <span className="caps mt-auto pt-6 text-gold">Regional desk →</span>
              </div>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}
