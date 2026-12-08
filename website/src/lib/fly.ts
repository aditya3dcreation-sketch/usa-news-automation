"use client";
import gsap from "gsap";
import { FLAVOURS } from "./data";
import { LABELS, VIEW } from "./rig";
import { useStore } from "./store";

function paintToken(i: number, w: number, h: number) {
  const c = document.createElement("canvas");
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  c.width = Math.round(w * dpr);
  c.height = Math.round(h * dpr);
  const ctx = c.getContext("2d")!;
  ctx.scale(dpr, dpr);
  const f = FLAVOURS[i];
  const label = LABELS[i];
  const rim = h * 0.09;
  // body
  if (label) {
    const cols = Math.ceil(w);
    for (let x = 0; x < cols; x++) {
      const tx = ((x + 0.5) / w) * 2 - 1;
      const u = 0.5 + (Math.asin(Math.max(-1, Math.min(1, tx))) / Math.PI) * 0.5;
      ctx.drawImage(label, u * label.width, 0, Math.max(1, label.width / w / 2), label.height, x, rim, 1, h - rim * 2);
    }
  } else {
    ctx.fillStyle = f.colors.can;
    ctx.fillRect(0, rim, w, h - rim * 2);
  }
  // cylinder shading
  const g = ctx.createLinearGradient(0, 0, w, 0);
  g.addColorStop(0, "rgba(0,0,0,0.45)");
  g.addColorStop(0.25, "rgba(255,255,255,0.18)");
  g.addColorStop(0.55, "rgba(0,0,0,0)");
  g.addColorStop(1, "rgba(0,0,0,0.5)");
  ctx.fillStyle = g;
  ctx.fillRect(0, rim, w, h - rim * 2);
  // aluminium rims
  const m = ctx.createLinearGradient(0, 0, w, 0);
  m.addColorStop(0, "#8d939b");
  m.addColorStop(0.3, "#f4f6f8");
  m.addColorStop(0.7, "#b9bec5");
  m.addColorStop(1, "#7d838b");
  ctx.fillStyle = m;
  ctx.beginPath();
  ctx.roundRect(w * 0.08, 0, w * 0.84, rim + 1, [rim * 0.6, rim * 0.6, 0, 0]);
  ctx.fill();
  ctx.beginPath();
  ctx.roundRect(w * 0.06, h - rim - 1, w * 0.88, rim + 1, [0, 0, rim * 0.8, rim * 0.8]);
  ctx.fill();
  return c;
}

export function popBadge() {
  const badge = document.getElementById("cart-badge");
  const pill = document.getElementById("cart-pill");
  if (badge) gsap.fromTo(badge, { scale: 1.6 }, { scale: 1, duration: 0.7, ease: "elastic.out(1, 0.4)" });
  if (pill)
    gsap.fromTo(pill, { scaleX: 1.08, scaleY: 0.9 }, { scaleX: 1, scaleY: 1, duration: 0.6, ease: "elastic.out(1, 0.4)" });
}

export function flyToCart(source: Element | DOMRect | null, i: number, quiet = false, onLand?: () => void) {
  const st = useStore.getState();
  const f = FLAVOURS[i];
  const badge = document.getElementById("cart-badge");
  const land = () => {
    st.add(f.id, 1, quiet);
    popBadge();
    onLand?.();
  };
  if (VIEW.reduced || !badge || !source) return land();
  const src = source instanceof Element ? source.getBoundingClientRect() : source;
  const h = Math.min(src.height, src.width * 2.1, 150);
  const w = h / 1.9;
  const token = document.createElement("div");
  token.className = "fly-token";
  token.style.width = w + "px";
  token.style.height = h + "px";
  const cv = paintToken(i, w, h);
  cv.style.width = "100%";
  cv.style.height = "100%";
  token.appendChild(cv);
  document.body.appendChild(token);

  const b = badge.getBoundingClientRect();
  const P0 = { x: src.left + src.width / 2, y: src.top + src.height / 2 };
  const P2 = { x: b.left + b.width / 2, y: b.top + b.height / 2 };
  const dy = Math.abs(P2.y - P0.y);
  const P1 = {
    x: P0.x + (P2.x - P0.x) * 0.35,
    y: Math.min(P0.y, P2.y) - Math.max(70, Math.min(220, 0.35 * dy + 60)),
  };
  const rotDir = P2.x > P0.x ? 1 : -1;
  const rot = (14 + Math.random() * 10) * rotDir;
  const endScale = (b.height * 1.15) / h;
  const o = { t: 0 };
  gsap.fromTo(token, { opacity: 0 }, { opacity: 1, duration: 0.12 });
  gsap.to(o, {
    t: 1,
    duration: 0.85,
    ease: "power2.in",
    onUpdate: () => {
      const t = o.t, u = 1 - t;
      const x = u * u * P0.x + 2 * u * t * P1.x + t * t * P2.x;
      const y = u * u * P0.y + 2 * u * t * P1.y + t * t * P2.y;
      const sc = 1 + (endScale - 1) * t * t;
      token.style.transform = `translate3d(${x - w / 2}px, ${y - h / 2}px, 0) rotate(${rot * Math.sin(Math.PI * t)}deg) scale(${sc})`;
    },
    onComplete: () => {
      land();
      gsap.to(token, { opacity: 0, duration: 0.14, onComplete: () => token.remove() });
    },
  });
}
