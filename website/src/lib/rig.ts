import { FLAVOURS } from "./data";

/** Cached viewport + scroll. Per-frame code reads this, never window.* */
export const VIEW = {
  y: 0,
  w: 1440,
  h: 900,
  mobile: false,
  short: false,
  touch: false,
  reduced: false,
};

export type Pose = { x: number; y: number; s: number; rx: number; ry: number; rz: number };

/** The rig: GSAP writes it, the render loop reads it. */
export const RIG = {
  pose: { x: 0, y: -0.04, s: 0.6, rx: 0.12, ry: -0.25, rz: -0.14 } as Pose,
  intro: 0,
  story: 0,
  dive: 0,
  deep: 0,
  drain: 0,
  spot: 0,
  read: 0,
  burst: 0,
  orbit: 0,
  frost: 0,
  range: 0,
  vel: 0,
  px: 0,
  py: 0,
};

/** Hero slider state (per can) */
export const HERO = {
  cans: FLAVOURS.map((_, i) => ({ off: i === 0 ? 0 : 1, side: 1 })),
  garnish: FLAVOURS.map((_, i) => ({
    mode: (i === 0 ? "in" : "out") as "in" | "out" | "arriving" | "leaving",
    t0: 0,
    side: 1,
  })),
  pos: 0,
};

/** Product-card boxes measured from the DOM (document px, centre) */
export const RANGE = {
  boxes: [] as { cx: number; cy: number; h: number }[],
  top: 0,
  end: 0,
  hover: -1,
  fx: FLAVOURS.map(() => ({ spin: 0, pop: 0 })),
};

/** Where the active can is this frame, in world units (for particles around it) */
export const CAN_WORLD = { x: 0, y: 0, h: 1, ry: 0 };

export const STORM = { wind: 1 };

/** Painted labels, shared with the fly-to-cart token */
export const LABELS: (HTMLCanvasElement | null)[] = FLAVOURS.map(() => null);

export const REST_DESKTOP: Pose = { x: 0, y: -0.04, s: 0.6, rx: 0.12, ry: -0.25, rz: -0.14 };
export const REST_MOBILE: Pose = { x: 0, y: -0.06, s: 0.42, rx: 0.12, ry: -0.25, rz: -0.12 };
export const restPose = () => (VIEW.mobile ? REST_MOBILE : REST_DESKTOP);

export const clamp01 = (x: number) => (x < 0 ? 0 : x > 1 ? 1 : x);
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const damp = (a: number, b: number, rate: number, dt: number) =>
  lerp(a, b, 1 - Math.exp(-rate * dt));
export const easeOut = (t: number) => 1 - Math.pow(1 - t, 3);
export const easeInOut = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
export const easeOutBack = (t: number) => {
  const c1 = 1.70158;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
};
export const smoothstep = (e0: number, e1: number, x: number) => {
  const t = clamp01((x - e0) / (e1 - e0));
  return t * t * (3 - 2 * t);
};

export function measureView() {
  const probe = document.getElementById("vh-probe");
  VIEW.w = window.innerWidth;
  VIEW.h = probe ? probe.offsetHeight : window.innerHeight;
  VIEW.mobile = VIEW.w < 768 || VIEW.w / VIEW.h < 0.8;
  VIEW.short = VIEW.mobile && VIEW.h / VIEW.w < 1.95;
  VIEW.touch = matchMedia("(pointer: coarse)").matches;
  VIEW.reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
}
