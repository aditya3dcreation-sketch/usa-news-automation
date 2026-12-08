"use client";

import { useEffect, useRef, useState } from "react";
import { gsap } from "gsap";
import { tickerItems, type Category } from "@/data/news";

const sections: Category[] = ["Politics", "Economy", "Tech", "Climate", "Health", "Sports", "Culture"];

export function Masthead() {
  const [today, setToday] = useState("");
  const titleRef = useRef<HTMLHeadingElement>(null);
  const trackRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setToday(
      new Date().toLocaleDateString("en-US", {
        weekday: "long",
        month: "long",
        day: "numeric",
        year: "numeric",
      })
    );
  }, []);

  useEffect(() => {
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const ctx = gsap.context(() => {
      if (!reduced && titleRef.current) {
        gsap.from(titleRef.current.querySelectorAll("span"), {
          yPercent: 110,
          opacity: 0,
          duration: 1.1,
          ease: "expo.out",
          stagger: 0.05,
        });
      }
      // Breaking-news ticker: the track holds the list twice, so sliding by half loops seamlessly.
      if (!reduced && trackRef.current) {
        gsap.to(trackRef.current, { xPercent: -50, duration: 45, ease: "none", repeat: -1 });
      }
    });
    return () => ctx.revert();
  }, []);

  return (
    <header className="bg-paper">
      <div className="flex items-center justify-between border-b border-ink/15 px-5 py-2 text-xs text-ink-soft md:px-10">
        <span suppressHydrationWarning>{today || " "}</span>
        <span className="caps hidden text-[0.65rem] sm:inline">Automated edition · Updated hourly</span>
        <a href="#newsletter" className="caps text-[0.65rem] text-red hover:underline">
          Subscribe
        </a>
      </div>

      <div className="px-5 pt-8 pb-7 text-center md:px-10 md:pt-12 md:pb-10">
        <p className="caps mb-3 text-ink-soft">News from all fifty states</p>
        <h1
          ref={titleRef}
          aria-label="The Fifty Ledger"
          className="font-serif text-[13vw] leading-[0.9] font-bold tracking-tight md:text-[8.5rem]"
        >
          {"The Fifty Ledger".split("").map((ch, i) => (
            <span key={i} aria-hidden="true" className="-mb-[0.18em] inline-block overflow-hidden pb-[0.18em] align-bottom">
              <span className="inline-block">{ch === " " ? " " : ch}</span>
            </span>
          ))}
        </h1>
      </div>

      <nav
        aria-label="Sections"
        className="rule-double sticky top-0 z-40 border-b border-ink/80 bg-paper/95 backdrop-blur"
      >
        <ul className="flex gap-6 overflow-x-auto px-5 py-3 md:justify-center md:gap-10 md:px-10">
          {sections.map((s) => (
            <li key={s}>
              <a href="#top-stories" className="caps whitespace-nowrap text-ink hover:text-red">
                {s}
              </a>
            </li>
          ))}
        </ul>
      </nav>

      <div className="flex items-stretch overflow-hidden bg-ink text-paper" role="region" aria-label="Breaking news">
        <span className="caps z-10 flex shrink-0 items-center gap-2 bg-red px-4 py-2.5">
          <span className="h-2 w-2 animate-pulse rounded-full bg-paper" /> Live
        </span>
        <div className="relative flex-1 overflow-hidden">
          <div ref={trackRef} className="flex w-max whitespace-nowrap py-2.5 text-sm">
            {[...tickerItems, ...tickerItems].map((item, i) => (
              <span key={i} className="px-6" aria-hidden={i >= tickerItems.length}>
                {item}
                <span className="ml-6 text-gold">★</span>
              </span>
            ))}
          </div>
        </div>
      </div>
    </header>
  );
}
