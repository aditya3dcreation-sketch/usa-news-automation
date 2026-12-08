"use client";
import type { Flavour } from "./data";
import { FONT } from "./fonts";

export const LABEL_W = 2048;
export const LABEL_H = 980;

export function rng(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export async function loadLabelFonts() {
  if (typeof document === "undefined" || !document.fonts) return;
  const loads = [
    `900 80px ${FONT.display}`,
    `700 40px ${FONT.display}`,
    `400 120px ${FONT.deva}`,
    `italic 400 36px ${FONT.serif}`,
    `700 40px ${FONT.logo}`,
  ].map((f) => document.fonts.load(f, "MAUSAM बसंत गर्मी").catch(() => null));
  await Promise.race([Promise.all(loads), new Promise((r) => setTimeout(r, 2500))]);
}

type Ctx = CanvasRenderingContext2D;

const setSpacing = (ctx: Ctx, px: number) => {
  (ctx as unknown as { letterSpacing: string }).letterSpacing = `${px}px`;
};
const setStretch = (ctx: Ctx, v: string) => {
  (ctx as unknown as { fontStretch: string }).fontStretch = v;
};

function fitText(ctx: Ctx, text: string, font: (px: number) => string, maxW: number, maxPx: number) {
  let px = maxPx;
  ctx.font = font(px);
  const w = ctx.measureText(text).width;
  if (w > maxW) px = Math.floor((px * maxW) / w);
  ctx.font = font(px);
  return px;
}

/** draw fn at x, x-W, x+W so motifs meet across the seam */
const wrapDraw = (x: number, fn: (x: number) => void) => {
  fn(x);
  if (x < 300) fn(x + LABEL_W);
  if (x > LABEL_W - 300) fn(x - LABEL_W);
};

function motif(ctx: Ctx, f: Flavour, r: () => number) {
  const { soft, accent, deep } = f.colors;
  const W = LABEL_W, H = LABEL_H;
  ctx.save();
  switch (f.motif) {
    case "petals": {
      for (let i = 0; i < 70; i++) {
        const x = r() * W, y = r() * H, s = 22 + r() * 46, a = r() * Math.PI * 2;
        const col = i % 3 === 0 ? accent : i % 3 === 1 ? soft : "#ffffff";
        wrapDraw(x, (xx) => {
          ctx.save();
          ctx.translate(xx, y);
          ctx.rotate(a);
          ctx.globalAlpha = 0.55;
          ctx.fillStyle = col;
          ctx.beginPath();
          ctx.moveTo(0, -s);
          ctx.bezierCurveTo(s * 0.9, -s * 0.6, s * 0.7, s * 0.7, 0, s);
          ctx.bezierCurveTo(-s * 0.7, s * 0.7, -s * 0.9, -s * 0.6, 0, -s);
          ctx.fill();
          ctx.restore();
        });
      }
      break;
    }
    case "rays": {
      const cx = W / 2, cy = 470;
      ctx.globalAlpha = 0.35;
      ctx.fillStyle = "#fff6cf";
      const n = 36;
      for (let i = 0; i < n; i += 2) {
        const a0 = (i / n) * Math.PI * 2, a1 = ((i + 1) / n) * Math.PI * 2;
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.lineTo(cx + Math.cos(a0) * 1400, cy + Math.sin(a0) * 1400);
        ctx.lineTo(cx + Math.cos(a1) * 1400, cy + Math.sin(a1) * 1400);
        ctx.fill();
      }
      ctx.globalAlpha = 0.9;
      const stripes = [accent, "#ff7a1a", deep];
      stripes.forEach((c, k) => {
        ctx.fillStyle = c;
        ctx.fillRect(0, H - 150 + k * 40, W, 22);
      });
      break;
    }
    case "rain": {
      ctx.strokeStyle = soft;
      ctx.lineCap = "round";
      for (let i = 0; i < 260; i++) {
        const x = r() * W, y = r() * H, l = 30 + r() * 70;
        ctx.globalAlpha = 0.15 + r() * 0.35;
        ctx.lineWidth = 3 + r() * 4;
        wrapDraw(x, (xx) => {
          ctx.beginPath();
          ctx.moveTo(xx, y);
          ctx.lineTo(xx - l * 0.25, y + l);
          ctx.stroke();
        });
      }
      ctx.globalAlpha = 0.6;
      ctx.fillStyle = accent;
      for (let i = 0; i < 26; i++) {
        const x = r() * W, y = r() * H, s = 10 + r() * 16;
        wrapDraw(x, (xx) => {
          ctx.beginPath();
          ctx.moveTo(xx, y - s * 1.6);
          ctx.quadraticCurveTo(xx + s, y, xx, y + s);
          ctx.quadraticCurveTo(xx - s, y, xx, y - s * 1.6);
          ctx.fill();
        });
      }
      break;
    }
    case "dots": {
      ctx.fillStyle = soft;
      const step = 34;
      for (let y = 0; y < H + step; y += step) {
        for (let x = 0; x < W; x += step) {
          const ox = (y / step) % 2 ? step / 2 : 0;
          const k = 0.5 + 0.5 * Math.sin(((x + ox) / W) * Math.PI * 6) * Math.cos((y / H) * Math.PI * 2);
          const rr = 2 + k * 11;
          ctx.globalAlpha = 0.85;
          ctx.beginPath();
          ctx.arc(x + ox, y, rr, 0, Math.PI * 2);
          ctx.fill();
        }
      }
      break;
    }
    case "snow": {
      ctx.strokeStyle = "#ffffff";
      ctx.lineCap = "round";
      for (let i = 0; i < 90; i++) {
        const x = r() * W, y = r() * H, s = 8 + r() * 26;
        ctx.globalAlpha = 0.25 + r() * 0.5;
        ctx.lineWidth = 2 + s * 0.08;
        wrapDraw(x, (xx) => {
          for (let k = 0; k < 3; k++) {
            const a = (k / 3) * Math.PI;
            ctx.beginPath();
            ctx.moveTo(xx - Math.cos(a) * s, y - Math.sin(a) * s);
            ctx.lineTo(xx + Math.cos(a) * s, y + Math.sin(a) * s);
            ctx.stroke();
          }
        });
      }
      ctx.globalAlpha = 0.85;
      ctx.fillStyle = accent;
      ctx.fillRect(0, 60, W, 14);
      ctx.fillRect(0, H - 74, W, 14);
      break;
    }
  }
  ctx.restore();
}

function blob(ctx: Ctx, x: number, y: number, rx: number, ry: number, fill: string, hi = true) {
  ctx.save();
  ctx.fillStyle = fill;
  ctx.beginPath();
  ctx.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
  ctx.fill();
  if (hi) {
    ctx.globalAlpha = 0.45;
    ctx.fillStyle = "#ffffff";
    ctx.beginPath();
    ctx.ellipse(x - rx * 0.35, y - ry * 0.4, rx * 0.22, ry * 0.14, -0.6, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}

function leaf(ctx: Ctx, x: number, y: number, s: number, a: number, col = "#2f8f46") {
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(a);
  ctx.fillStyle = col;
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.quadraticCurveTo(s * 0.5, -s * 0.38, s, 0);
  ctx.quadraticCurveTo(s * 0.5, s * 0.38, 0, 0);
  ctx.fill();
  ctx.strokeStyle = "rgba(255,255,255,.45)";
  ctx.lineWidth = s * 0.03;
  ctx.beginPath();
  ctx.moveTo(s * 0.05, 0);
  ctx.lineTo(s * 0.9, 0);
  ctx.stroke();
  ctx.restore();
}

function badgeArt(ctx: Ctx, f: Flavour, cx: number, cy: number, R: number, r: () => number) {
  switch (f.id) {
    case "basant": {
      for (let k = 0; k < 7; k++) {
        const a = (k / 7) * Math.PI * 2;
        ctx.save();
        ctx.translate(cx - R * 0.22 + Math.cos(a) * R * 0.16, cy - R * 0.1 + Math.sin(a) * R * 0.16);
        ctx.rotate(a);
        ctx.fillStyle = k % 2 ? "#e0457b" : "#f37aa0";
        ctx.beginPath();
        ctx.ellipse(0, 0, R * 0.26, R * 0.17, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }
      blob(ctx, cx - R * 0.22, cy - R * 0.1, R * 0.12, R * 0.12, "#b8234f", false);
      leaf(ctx, cx - R * 0.5, cy + R * 0.3, R * 0.4, 2.6);
      blob(ctx, cx + R * 0.32, cy + R * 0.25, R * 0.26, R * 0.26, "#c9304f");
      for (let i = 0; i < 40; i++) {
        const a = r() * Math.PI * 2, d = r() * R * 0.24;
        ctx.fillStyle = "rgba(90,10,30,.35)";
        ctx.beginPath();
        ctx.arc(cx + R * 0.32 + Math.cos(a) * d, cy + R * 0.25 + Math.sin(a) * d, 4, 0, Math.PI * 2);
        ctx.fill();
      }
      blob(ctx, cx + R * 0.12, cy + R * 0.42, R * 0.16, R * 0.19, "#fbf3ea");
      break;
    }
    case "garmi": {
      leaf(ctx, cx + R * 0.05, cy - R * 0.42, R * 0.45, -0.4, "#3fae6a");
      leaf(ctx, cx - R * 0.1, cy - R * 0.38, R * 0.4, -2.5, "#2f8f46");
      ctx.save();
      ctx.translate(cx, cy + R * 0.05);
      ctx.rotate(-0.35);
      blob(ctx, 0, 0, R * 0.42, R * 0.55, "#9cc43a");
      ctx.globalAlpha = 0.35;
      blob(ctx, R * 0.12, R * 0.2, R * 0.25, R * 0.3, "#f2c230", false);
      ctx.restore();
      for (let i = 0; i < 5; i++) blob(ctx, cx - R * 0.55 + i * 18, cy + R * 0.55 - i * 6, 9, 9, "#ffffff", false);
      break;
    }
    case "barsaat": {
      const pts = [
        [-0.25, 0.05], [0.05, -0.12], [0.3, 0.08], [-0.05, 0.28], [0.22, 0.38], [-0.32, 0.38],
      ];
      pts.forEach(([x, y]) => blob(ctx, cx + x * R, cy + y * R, R * 0.17, R * 0.22, "#2b1440"));
      leaf(ctx, cx + R * 0.0, cy - R * 0.25, R * 0.5, -1.0, "#3e8a4f");
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = 5;
      for (let i = 0; i < 9; i++) {
        const x = cx - R * 0.6 + r() * R * 1.2, y = cy - R * 0.7 + r() * R * 0.4;
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.lineTo(x - 8, y + 26);
        ctx.stroke();
      }
      break;
    }
    case "sharad": {
      blob(ctx, cx - R * 0.18, cy, R * 0.42, R * 0.42, "#a7cf55");
      ctx.fillStyle = "#ff8f86";
      ctx.beginPath();
      ctx.arc(cx + R * 0.2, cy + R * 0.12, R * 0.36, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = "#c3e07a";
      ctx.lineWidth = 12;
      ctx.stroke();
      for (let i = 0; i < 14; i++) {
        const a = (i / 14) * Math.PI * 2;
        blob(ctx, cx + R * 0.2 + Math.cos(a) * R * 0.18, cy + R * 0.12 + Math.sin(a) * R * 0.18, 6, 8, "#ffe0a0", false);
      }
      ctx.save();
      ctx.translate(cx + R * 0.1, cy - R * 0.5);
      ctx.rotate(0.5);
      ctx.fillStyle = "#e3262c";
      ctx.beginPath();
      ctx.moveTo(-R * 0.36, 0);
      ctx.quadraticCurveTo(0, -R * 0.12, R * 0.36, -R * 0.02);
      ctx.quadraticCurveTo(0, R * 0.08, -R * 0.36, 0);
      ctx.fill();
      ctx.fillStyle = "#2f8f46";
      ctx.fillRect(R * 0.33, -R * 0.05, R * 0.1, R * 0.05);
      ctx.restore();
      break;
    }
    case "sardi": {
      ctx.fillStyle = "#d9a85f";
      [[-0.2, 0.1, 0.3, 0.16, 0.3], [0.08, 0.2, 0.22, 0.13, -0.5], [-0.35, -0.05, 0.14, 0.1, 1.1]].forEach(([x, y, a, b, rot]) => {
        ctx.beginPath();
        ctx.ellipse(cx + x * R, cy + y * R, a * R, b * R, rot, 0, Math.PI * 2);
        ctx.fill();
      });
      ctx.fillStyle = "#7a3f12";
      ctx.beginPath();
      ctx.roundRect(cx + R * 0.05, cy - R * 0.45, R * 0.38, R * 0.3, 18);
      ctx.fill();
      ctx.save();
      ctx.translate(cx + R * 0.3, cy + R * 0.42);
      ctx.fillStyle = "#5b3a29";
      ctx.beginPath();
      for (let k = 0; k < 16; k++) {
        const rr = k % 2 ? R * 0.07 : R * 0.2;
        const a = (k / 16) * Math.PI * 2;
        ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr);
      }
      ctx.closePath();
      ctx.fill();
      ctx.restore();
      break;
    }
  }
}

function arcText(ctx: Ctx, text: string, cx: number, cy: number, R: number, start: number) {
  const chars = text.split("");
  const widths = chars.map((c) => ctx.measureText(c).width);
  const total = widths.reduce((a, b) => a + b, 0);
  let a = start - total / R / 2;
  chars.forEach((c, i) => {
    const w = widths[i];
    a += w / 2 / R;
    ctx.save();
    ctx.translate(cx + Math.cos(a) * R, cy + Math.sin(a) * R);
    ctx.rotate(a + Math.PI / 2);
    ctx.fillText(c, 0, 0);
    ctx.restore();
    a += w / 2 / R;
  });
}

function wrapLines(ctx: Ctx, words: string[], maxW: number) {
  const lines: string[][] = [];
  let cur: string[] = [];
  for (const w of words) {
    const test = [...cur, w].join(" ");
    if (ctx.measureText(test).width > maxW && cur.length) {
      lines.push(cur);
      cur = [w];
    } else cur.push(w);
  }
  if (cur.length) lines.push(cur);
  return lines;
}

function backPanel(ctx: Ctx, f: Flavour, cx: number) {
  const { ink, can, soft, accent } = f.colors;
  const pw = 620;
  const x0 = cx - pw / 2;
  ctx.save();
  ctx.fillStyle = "rgba(255,255,255,0.92)";
  ctx.beginPath();
  ctx.roundRect(x0, 120, pw, 760, 28);
  ctx.fill();
  ctx.textAlign = "center";
  ctx.fillStyle = "#15110d";
  setStretch(ctx, "expanded");
  setSpacing(ctx, 10);
  ctx.font = `900 54px ${FONT.display}`;
  ctx.fillText("MAUSAM", cx, 200);
  setSpacing(ctx, 4);
  ctx.font = `700 20px ${FONT.display}`;
  ctx.fillText("SMALL BATCH · BOTTLED IN JAIPUR", cx, 238);
  ctx.fillStyle = accent;
  ctx.fillRect(x0 + 40, 262, pw - 80, 6);

  // description
  setSpacing(ctx, 0);
  setStretch(ctx, "normal");
  ctx.textAlign = "left";
  ctx.font = `italic 400 33px ${FONT.serif}`;
  const lines = wrapLines(ctx, f.desc.split(" "), pw - 90);
  let y = 320;
  lines.forEach((ln) => {
    ctx.fillStyle = "#15110d";
    ctx.fillText(ln.join(" "), x0 + 45, y);
    y += 44;
  });

  // spec table
  y += 20;
  ctx.fillStyle = can;
  ctx.fillRect(x0 + 40, y, pw - 80, 4);
  y += 50;
  ctx.font = `700 24px ${FONT.display}`;
  const cols = [
    ["KCAL", String(f.kcal)],
    ["SUGAR", f.sugar + " g"],
    ["SERVE", f.temp + "°C"],
  ];
  cols.forEach(([k, v], i) => {
    const cxx = x0 + 40 + ((pw - 80) / 3) * (i + 0.5);
    ctx.textAlign = "center";
    ctx.fillStyle = "#6b6157";
    ctx.font = `700 20px ${FONT.display}`;
    ctx.fillText(k, cxx, y);
    ctx.fillStyle = "#15110d";
    ctx.font = `900 44px ${FONT.display}`;
    ctx.fillText(v, cxx, y + 48);
  });
  // barcode
  const r = rng(f.id.length * 97);
  let bx = x0 + 60;
  const by = Math.min(800, y + 90);
  ctx.fillStyle = "#15110d";
  while (bx < x0 + 300) {
    const w = 2 + Math.floor(r() * 5);
    ctx.fillRect(bx, by, w, 60);
    bx += w + 2 + Math.floor(r() * 4);
  }
  ctx.textAlign = "right";
  ctx.font = `700 22px ${FONT.display}`;
  ctx.fillStyle = soft === "#fff0b8" ? "#4d3300" : "#15110d";
  ctx.fillText(`${f.volume} ML`, x0 + pw - 50, by + 40);
  ctx.restore();
  void ink;
}

export function paintLabel(f: Flavour, scale = 1): HTMLCanvasElement {
  const c = document.createElement("canvas");
  c.width = Math.round(LABEL_W * scale);
  c.height = Math.round(LABEL_H * scale);
  const ctx = c.getContext("2d")!;
  ctx.scale(scale, scale);
  const r = rng(f.id.charCodeAt(0) * 131 + f.id.length);
  const { can, ink, soft, accent, deep } = f.colors;
  const W = LABEL_W, H = LABEL_H, cx = W / 2;

  ctx.fillStyle = can;
  ctx.fillRect(0, 0, W, H);
  motif(ctx, f, r);

  // wordmark
  ctx.save();
  ctx.textAlign = "center";
  ctx.fillStyle = ink;
  setStretch(ctx, "expanded");
  setSpacing(ctx, 18);
  ctx.font = `900 70px ${FONT.display}`;
  ctx.fillText("MAUSAM", cx + 9, 150);
  ctx.fillRect(cx - 420, 126, 120, 6);
  ctx.fillRect(cx + 300, 126, 120, 6);
  ctx.restore();

  // badge
  const by = 430, R = 230;
  ctx.save();
  ctx.fillStyle = soft;
  ctx.beginPath();
  ctx.arc(cx, by, R, 0, Math.PI * 2);
  ctx.fill();
  ctx.lineWidth = 12;
  ctx.strokeStyle = ink;
  ctx.stroke();
  ctx.setLineDash([10, 12]);
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.arc(cx, by, R - 62, 0, Math.PI * 2);
  ctx.stroke();
  ctx.setLineDash([]);
  ctx.fillStyle = ink;
  ctx.font = `700 26px ${FONT.display}`;
  setSpacing(ctx, 6);
  ctx.textAlign = "center";
  arcText(ctx, `SPARKLING · ${f.season.toUpperCase()} · ${f.months.toUpperCase()}`, cx, by, R - 34, -Math.PI / 2);
  ctx.restore();
  ctx.save();
  ctx.beginPath();
  ctx.arc(cx, by, R - 66, 0, Math.PI * 2);
  ctx.clip();
  badgeArt(ctx, f, cx, by, R - 40, r);
  ctx.restore();

  // Devanagari name, screen-print offset
  ctx.save();
  ctx.textAlign = "center";
  const font = (px: number) => `400 ${px}px ${FONT.deva}`;
  fitText(ctx, f.deva, font, 560, 190);
  ctx.fillStyle = deep;
  ctx.fillText(f.deva, cx + 10, 830 + 10);
  ctx.fillStyle = f.motif === "snow" || f.motif === "rain" ? "#ffffff" : ink;
  ctx.fillText(f.deva, cx, 830);
  ctx.restore();

  // style line
  ctx.save();
  ctx.textAlign = "center";
  setSpacing(ctx, 6);
  ctx.fillStyle = ink;
  ctx.font = `800 34px ${FONT.display}`;
  ctx.fillText(f.style.toUpperCase(), cx, 900);
  ctx.font = `700 22px ${FONT.display}`;
  ctx.fillStyle = accent === can ? ink : ink;
  ctx.fillText(`${f.volume} ML · ${f.kcal} KCAL · REAL FRUIT`, cx, 940);
  ctx.restore();

  // back panel wraps the seam
  backPanel(ctx, f, 0);
  backPanel(ctx, f, W);

  // print grain
  ctx.save();
  for (let i = 0; i < 14000; i++) {
    ctx.fillStyle = r() > 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.05)";
    ctx.fillRect(r() * W, r() * H, 2, 2);
  }
  ctx.restore();
  return c;
}

/** Condensation: mist + beads + runners, seeded so every run looks the same */
export function paintFrost(scale = 1): HTMLCanvasElement {
  const W = Math.round(1024 * scale), H = Math.round(490 * scale);
  const c = document.createElement("canvas");
  c.width = W;
  c.height = H;
  const ctx = c.getContext("2d")!;
  const r = rng(7);
  // mist
  for (let i = 0; i < 260; i++) {
    const x = r() * W, y = r() * H, rr = (30 + r() * 90) * scale;
    const g = ctx.createRadialGradient(x, y, 0, x, y, rr);
    g.addColorStop(0, "rgba(255,255,255,0.10)");
    g.addColorStop(1, "rgba(255,255,255,0)");
    ctx.fillStyle = g;
    ctx.fillRect(x - rr, y - rr, rr * 2, rr * 2);
  }
  const bead = (x: number, y: number, rr: number) => {
    ctx.globalCompositeOperation = "destination-out";
    ctx.fillStyle = "rgba(0,0,0,0.6)";
    ctx.beginPath();
    ctx.arc(x, y, rr * 1.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.globalCompositeOperation = "source-over";
    const g = ctx.createRadialGradient(x - rr * 0.3, y - rr * 0.35, rr * 0.05, x, y, rr);
    g.addColorStop(0, "rgba(255,255,255,0.95)");
    g.addColorStop(0.25, "rgba(255,255,255,0.18)");
    g.addColorStop(0.8, "rgba(255,255,255,0.12)");
    g.addColorStop(1, "rgba(255,255,255,0.55)");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(x, y, rr, 0, Math.PI * 2);
    ctx.fill();
  };
  const passes: [number, number, number][] = [
    [60, 7, 12],
    [500, 3, 7],
    [2200, 1.2, 3],
  ];
  passes.forEach(([n, a, b]) => {
    for (let i = 0; i < n; i++) bead(r() * W, r() * H, (a + r() * (b - a)) * scale);
  });
  // runners
  for (let k = 0; k < 9; k++) {
    let x = r() * W, y = r() * H * 0.4;
    const len = (90 + r() * 230) * scale;
    const y1 = y + len;
    ctx.globalCompositeOperation = "destination-out";
    ctx.strokeStyle = "rgba(0,0,0,0.9)";
    ctx.lineWidth = 7 * scale;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + (r() - 0.5) * 10, y1);
    ctx.stroke();
    ctx.globalCompositeOperation = "source-over";
    while (y < y1) {
      bead(x + (r() - 0.5) * 3, y, (1.5 + r() * 2) * scale);
      y += (7 + r() * 16) * scale;
      x += (r() - 0.5) * 2;
    }
    bead(x, y1, 8 * scale);
  }
  return c;
}
