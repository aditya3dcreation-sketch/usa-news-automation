"use client";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import Lenis from "lenis";
import { RIG, VIEW, RANGE, Pose, damp, measureView, REST_DESKTOP, REST_MOBILE } from "./rig";

gsap.registerPlugin(ScrollTrigger);

export let lenis: Lenis | null = null;

/* ------------------------------------------------------------------ */
/* Smooth scroll + cached view                                         */
/* ------------------------------------------------------------------ */
export function initScroll() {
  (window as unknown as { __mausam: object }).__mausam = { RIG, VIEW, RANGE };
  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
  window.scrollTo(0, 0);
  measureView();

  lenis = new Lenis({ lerp: 0.085, wheelMultiplier: 0.95, syncTouch: false });
  // Lenis is the very first ticker callback, so everything after it reads fresh scroll
  gsap.ticker.add((t) => lenis && lenis.raf(t * 1000), false, true);
  gsap.ticker.lagSmoothing(0);
  lenis.on("scroll", (l: Lenis) => {
    VIEW.y = l.scroll;
    ScrollTrigger.update();
  });
  lenis.stop();

  // velocity + skew/stretch for giant type
  let lastY = 0;
  let skew = 0;
  let lastWritten = 0;
  const near = new Set<HTMLElement>();
  const io = new IntersectionObserver(
    (entries) => {
      for (const e of entries) {
        const el = e.target as HTMLElement;
        if (e.isIntersecting) near.add(el);
        else {
          near.delete(el);
          el.style.setProperty("--vst", "0");
          el.style.setProperty("--vskew", "0deg");
        }
      }
    },
    { rootMargin: "25% 0px 25% 0px" }
  );
  const observeAll = () => document.querySelectorAll<HTMLElement>("[data-vel]").forEach((el) => io.observe(el));
  observeAll();
  let ticks = 0;
  gsap.ticker.add((_t, dms) => {
    const dt = Math.max(0.001, Math.min(0.1, dms / 1000));
    const v = (VIEW.y - lastY) / dt;
    lastY = VIEW.y;
    RIG.vel = damp(RIG.vel, v, 10, dt);
    if (Math.abs(RIG.vel) < 0.5) RIG.vel = 0;
    const target = Math.max(-2.5, Math.min(2.5, RIG.vel * -0.0016));
    skew = damp(skew, target, 8, dt);
    if (Math.abs(skew - lastWritten) > 0.02) {
      lastWritten = skew;
      const st = Math.min(46, Math.abs(skew) * 18).toFixed(1);
      near.forEach((el) => {
        el.style.setProperty("--vst", st);
        el.style.setProperty("--vskew", skew.toFixed(2) + "deg");
      });
    }
    if (++ticks % 120 === 0) observeAll();
  });

  window.addEventListener(
    "pointermove",
    (e) => {
      RIG.px = (e.clientX / VIEW.w) * 2 - 1;
      RIG.py = (e.clientY / VIEW.h) * 2 - 1;
    },
    { passive: true }
  );

  return lenis;
}

/* ------------------------------------------------------------------ */
/* Pose sets                                                           */
/* ------------------------------------------------------------------ */
const PI = Math.PI;
type PoseSet = {
  rest: Pose;
  diveTo: Pose;
  readFrom: Pose;
  readTo: Pose;
  tasteFrom: Pose;
  tasteTo: Pose;
  coldFrom: Pose;
  coldTo: Pose;
};
const p = (x: number, y: number, s: number, rx: number, ry: number, rz: number): Pose => ({ x, y, s, rx, ry, rz });

const DESKTOP: PoseSet = {
  rest: REST_DESKTOP,
  diveTo: p(0.2, -0.06, 0.6, 0.2, 1.3, 0.22),
  readFrom: p(0.24, -0.22, 1.12, 0.04, PI, 0),
  readTo: p(0.24, 0.24, 1.12, 0.04, PI, 0),
  tasteFrom: p(0, -0.02, 0.48, 0.12, 2 * PI, -0.2),
  tasteTo: p(0, 0.02, 0.5, 0.16, 2 * PI + 0.9, 0.18),
  coldFrom: p(-0.19, -0.03, 0.62, 0.1, 4 * PI - 0.55, -0.1),
  coldTo: p(-0.17, 0.02, 0.66, 0.1, 4 * PI + 0.35, 0.06),
};
const MOBILE: PoseSet = {
  rest: REST_MOBILE,
  diveTo: p(0.12, 0.14, 0.4, 0.2, 1.3, 0.22),
  readFrom: p(0.02, -0.05, 0.8, 0.04, PI, 0),
  readTo: p(0.02, 0.36, 0.8, 0.04, PI, 0),
  tasteFrom: p(0, 0.02, 0.36, 0.12, 2 * PI, -0.2),
  tasteTo: p(0, 0.05, 0.38, 0.16, 2 * PI + 0.9, 0.18),
  coldFrom: p(0, 0.1, 0.44, 0.1, 4 * PI - 0.55, -0.1),
  coldTo: p(0, 0.14, 0.46, 0.1, 4 * PI + 0.35, 0.06),
};
const shrink = (s: PoseSet, k: number): PoseSet =>
  Object.fromEntries(Object.entries(s).map(([key, v]) => [key, { ...v, s: v.s * k }])) as PoseSet;

/* ------------------------------------------------------------------ */
/* Scroll director: ONE timeline in document pixels                    */
/* ------------------------------------------------------------------ */
let tl: gsap.core.Timeline | null = null;
let st: ScrollTrigger | null = null;

function section(id: string) {
  const el = document.getElementById(id);
  if (!el) return { top: 0, pin: 0, h: 0 };
  const top = el.getBoundingClientRect().top + window.scrollY;
  const h = el.offsetHeight;
  return { top, pin: Math.max(1, h - VIEW.h), h };
}

export function measureRange() {
  const stage = document.getElementById("range");
  if (!stage) return;
  const sy = window.scrollY;
  const r = stage.getBoundingClientRect();
  RANGE.top = r.top + sy;
  RANGE.end = r.bottom + sy;
  RANGE.boxes = Array.from(document.querySelectorAll<HTMLElement>("[data-canbox]")).map((el) => {
    const b = el.getBoundingClientRect();
    return { cx: b.left + b.width / 2, cy: b.top + sy + b.height / 2, h: b.height };
  });
}

export function buildDirector() {
  measureView();
  if (st) st.kill();
  if (tl) tl.kill();

  const vh = VIEW.h;
  let P = VIEW.mobile ? MOBILE : DESKTOP;
  if (VIEW.short) P = shrink(MOBILE, 0.9);

  const K = section("dive");
  const Rd = section("read");
  const T = section("taste");
  const C = section("cold");
  const Rg = section("range");
  const max = ScrollTrigger.maxScroll(window);

  const t = gsap.timeline({ paused: true, defaults: { ease: "none" } });
  const seg = (target: gsap.TweenTarget, from: object, to: object, at: number, dur: number, ease = "none") =>
    t.fromTo(target, { ...from }, { ...to, duration: Math.max(1, dur), ease, immediateRender: false }, Math.max(0, at));

  t.set(RIG, { story: 0, dive: 0, deep: 0, drain: 0, spot: 0, read: 0, burst: 0, orbit: 0, frost: 0, range: 0 }, 0);
  t.set(RIG.pose, { ...P.rest }, 0);

  // hero -> solo flight
  seg(RIG, { story: 0 }, { story: 1 }, 0, K.top);
  seg("#hero-bgs", { opacity: 1 }, { opacity: 0 }, 0.2 * vh, 0.8 * vh);
  seg("#hero-front", { opacity: 1, y: 0 }, { opacity: 0, y: -40 }, 0, 0.45 * vh);
  seg("#hero-names", { opacity: 1, scale: 1, y: 0 }, { opacity: 0, scale: 1.18, y: 80 }, 0.05 * vh, 0.7 * vh);

  // 01 dive
  seg(RIG, { dive: 0 }, { dive: 1 }, K.top - 0.3 * vh, 0.3 * vh + 0.5 * K.pin);
  seg(RIG.pose, P.rest, P.diveTo, K.top + 0.12 * K.pin, 0.85 * K.pin, "power1.inOut");
  seg(RIG, { deep: 0 }, { deep: 1 }, K.top + 0.62 * K.pin, 0.38 * K.pin + 0.1 * vh, "power1.in");
  seg("#dive-copy", { opacity: 0, y: 40 }, { opacity: 1, y: 0 }, K.top + 0.38 * K.pin, 0.25 * K.pin, "power2.out");
  seg("#dive-copy", { opacity: 1 }, { opacity: 0 }, Rd.top - 0.7 * vh, 0.4 * vh);

  // 02 read
  seg(RIG.pose, P.diveTo, P.readFrom, Rd.top - vh, vh, "power1.inOut");
  seg(RIG, { drain: 0 }, { drain: 1 }, Rd.top - 0.75 * vh, 0.65 * vh);
  seg(RIG, { spot: 0 }, { spot: 1 }, Rd.top - vh, 0.9 * vh);
  seg("#dark-room", { opacity: 0 }, { opacity: 1 }, Rd.top - vh, 0.9 * vh);
  seg(RIG, { read: 0 }, { read: 1 }, Rd.top, 0.9 * Rd.pin);
  seg(RIG.pose, P.readFrom, P.readTo, Rd.top, Rd.pin);
  seg(RIG, { spot: 1 }, { spot: 0 }, T.top - vh, 0.85 * vh);
  seg("#dark-room", { opacity: 1 }, { opacity: 0 }, T.top - vh, 0.85 * vh);

  // 03 flavour
  seg(RIG.pose, P.readTo, P.tasteFrom, T.top - vh, vh, "power1.inOut");
  seg(RIG, { burst: 0 }, { burst: 1 }, T.top - 0.55 * vh, 0.8 * vh, "power2.out");
  seg(RIG.pose, P.tasteFrom, P.tasteTo, T.top, T.pin);
  seg(RIG, { orbit: 0 }, { orbit: 1 }, T.top, T.pin);
  [0, 1, 2].forEach((k) =>
    seg(`.splat-${k}`, { scale: 0, rotate: -25, opacity: 0 }, { scale: 1, rotate: 0, opacity: 1 }, T.top - 0.35 * vh + k * 0.22 * T.pin, 0.3 * vh, "back.out(1.8)")
  );
  seg("#taste-front", { opacity: 1 }, { opacity: 0 }, C.top - vh, 0.5 * vh);
  seg(RIG, { burst: 1 }, { burst: 0 }, C.top - vh, 0.6 * vh, "power2.in");

  // 04 cold
  seg(RIG.pose, P.tasteTo, P.coldFrom, C.top - vh, vh, "power1.inOut");
  seg("#cold-room", { clipPath: "circle(0% at 50% 50%)" }, { clipPath: "circle(78% at 50% 50%)" }, C.top - 0.9 * vh, 0.85 * vh);
  seg(RIG, { frost: 0 }, { frost: 1 }, C.top - 0.5 * vh, 0.9 * vh);
  seg(RIG.pose, P.coldFrom, P.coldTo, C.top, C.pin);
  seg(".marquee-a", { xPercent: 0 }, { xPercent: -30 }, C.top - vh, C.h + vh);
  seg(".marquee-b", { xPercent: -30 }, { xPercent: 0 }, C.top - vh, C.h + vh);
  seg("#cold-copy", { opacity: 0, y: 30 }, { opacity: 1, y: 0 }, C.top - 0.6 * vh, 0.6 * vh, "power2.out");

  // 05 range
  seg(RIG, { range: 0 }, { range: 1 }, Rg.top - vh, vh);
  seg(RIG, { frost: 1 }, { frost: 0 }, Rg.top - vh, 0.8 * vh);
  seg("#cold-room", { clipPath: "circle(78% at 50% 50%)" }, { clipPath: "circle(0% at 50% 50%)" }, Rg.top - vh, 0.8 * vh);

  t.to({}, { duration: 0.001 }, max);
  tl = t;
  st = ScrollTrigger.create({ start: 0, end: max, scrub: true, animation: t });
  measureRange();
  ScrollTrigger.refresh();
}
