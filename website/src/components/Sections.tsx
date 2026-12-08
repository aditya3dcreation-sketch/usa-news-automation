"use client";
import { useDeferredValue, useEffect, useMemo, useRef } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { FLAVOURS, Flavour } from "@/lib/data";
import { STORM, clamp01 } from "@/lib/rig";
import { useStore } from "@/lib/store";
import { rng } from "@/lib/labels";

const useFlavour = () => {
  const active = useStore((s) => s.active);
  const deferred = useDeferredValue(active);
  return FLAVOURS[deferred];
};

/* ------------------------------------------------------------------ */
export function Backdrops() {
  const active = useStore((s) => s.active);
  return (
    <div className="backdrops" aria-hidden>
      <div id="hero-bgs">
        {FLAVOURS.map((f, i) => (
          <div
            key={f.id}
            className={`hero-bg ${i === active ? "on" : ""}`}
            style={
              {
                "--a": f.colors.accent,
                "--s": f.colors.soft,
              } as React.CSSProperties
            }
          >
            <i className="glow g1" />
            <i className="glow g2" />
          </div>
        ))}
      </div>
      <div id="dark-room" />
      <div id="cold-room">
        <i className="frost-edge" />
      </div>
    </div>
  );
}

/* ------------------------------------------------------------------ */
export function Dive() {
  const f = useFlavour();
  return (
    <section id="dive" className="stage dive" aria-label="Dive in">
      <div className="panel back">
        <p className="tag">(01) Dive in</p>
        <h2 className="giant dive-word" data-vel>
          <span className="ink">DIVE</span>
          <em>in.</em>
        </h2>
        <p className="dive-hint">
          keep scrolling, it&apos;s rising <i />
        </p>
      </div>
      <div className="panel front">
        <div id="dive-copy" className="dive-copy">
          <p className="kicker">real fruit · cold-pressed · alive —</p>
          <h3>
            Farm to fizz
            <br />
            <em>in days, not months</em>
          </h3>
          <p>
            Every can of <b>{f.name}</b> is pressed, blended and carbonated within 72 hours of harvest. No concentrates,
            no colours, nothing from a lab. Just {f.style.toLowerCase()} and bubbles.
          </p>
        </div>
      </div>
    </section>
  );
}

/* ------------------------------------------------------------------ */
type Word = { w: string; mark: number };
function tokenize(f: Flavour): Word[] {
  const words = f.desc.split(" ").map((w) => ({ w, mark: -1 }));
  const clean = (s: string) => s.toLowerCase().replace(/[^a-z'-]/g, "");
  f.marks.forEach((m, mi) => {
    const mw = m.split(" ").map(clean);
    for (let i = 0; i <= words.length - mw.length; i++) {
      if (mw.every((x, k) => clean(words[i + k].w) === x)) {
        for (let k = 0; k < mw.length; k++) words[i + k].mark = mi;
        break;
      }
    }
  });
  return words;
}

export function Read() {
  const f = useFlavour();
  const words = useMemo(() => tokenize(f), [f]);
  const root = useRef<HTMLDivElement>(null);
  const odo = useRef<HTMLSpanElement>(null);
  const fuse = useRef<HTMLSpanElement>(null);
  const notes = useRef<HTMLDivElement>(null);
  const progress = useRef(0);

  useEffect(() => {
    const el = root.current;
    if (!el) return;
    const spans = Array.from(el.querySelectorAll<HTMLSpanElement>(".w"));
    const noteEls = notes.current ? Array.from(notes.current.querySelectorAll<HTMLElement>("li")) : [];
    let lastD = -1;
    const update = (p: number) => {
      progress.current = p;
      const r = Math.min(1, p / 0.9);
      const d = clamp01((r - 0.1) / 0.76) * spans.length;
      if (Math.abs(d - lastD) < 0.01) return;
      lastD = d;
      spans.forEach((s, i) => {
        const lit = clamp01(d - i);
        s.style.setProperty("--lit", lit.toFixed(3));
        s.classList.toggle("cur", d > i && d < i + 1);
      });
      f.marks.forEach((_, mi) => {
        const idx = words.map((w, i) => (w.mark === mi ? i : -1)).filter((i) => i >= 0);
        if (!idx.length) return;
        const done = d >= idx[idx.length - 1] + 1;
        const started = d >= idx[0] + 0.35;
        noteEls[mi]?.classList.toggle("on", started);
        idx.forEach((i) => spans[i].classList.toggle("done", done));
      });
      if (odo.current) odo.current.textContent = String(Math.min(spans.length, Math.floor(d)));
      if (fuse.current) fuse.current.style.transform = `scaleX(${r.toFixed(3)})`;
    };
    update(progress.current);
    const st = ScrollTrigger.create({ trigger: "#read", start: "top top", end: "bottom bottom", onUpdate: (s) => update(s.progress) });
    return () => st.kill();
  }, [f, words]);

  return (
    <section id="read" className="stage read" aria-label="Read the can">
      <div className="panel back" />
      <div className="panel front">
        <div className="read-col" ref={root}>
          <p className="tag light">(02) Read the can</p>
          <h3 className="read-head">
            Turn it around <span className="spin">↻</span>
          </h3>
          <p className="read-text">
            {words.map((w, i) => (
              <span key={f.id + i} className={`w ${w.mark >= 0 ? "mk mk" + w.mark : ""}`}>
                {w.w}{" "}
              </span>
            ))}
          </p>
          <div className="read-meta">
            <span className="fuse">
              <span ref={fuse} />
            </span>
            <span className="odo">
              <span ref={odo}>0</span> / {words.length} words read
            </span>
          </div>
          <div className="read-notes" ref={notes}>
            <ul>
              {f.marks.map((m, i) => (
                <li key={m}>
                  <sup>{i + 1}</sup> {["Brewer's note: no shortcuts here.", "We taste every batch twice.", "That's the whole point."][i]}
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </section>
  );
}

/* ------------------------------------------------------------------ */
function splatPath(seed: number) {
  const r = rng(seed);
  const spikes = Array.from({ length: 9 }, () => ({ a: r() * Math.PI * 2, h: 0.08 + r() * 0.25, w: 0.04 + r() * 0.08 }));
  const pts: string[] = [];
  const n = 120;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    let rad = 0.62 + Math.sin(a * 3 + seed) * 0.03 + Math.sin(a * 7) * 0.015;
    for (const s of spikes) {
      let da = Math.abs(a - s.a);
      da = Math.min(da, Math.PI * 2 - da);
      rad += s.h * Math.exp(-(da * da) / (2 * s.w * s.w));
    }
    pts.push(`${(100 + Math.cos(a) * rad * 100).toFixed(1)},${(100 + Math.sin(a) * rad * 100).toFixed(1)}`);
  }
  const drops = Array.from({ length: 6 }, () => {
    const a = r() * Math.PI * 2, d = 0.95 + r() * 0.25;
    return { cx: 100 + Math.cos(a) * d * 100, cy: 100 + Math.sin(a) * d * 100, r: 2 + r() * 6 };
  });
  return { d: "M" + pts.join(" L") + " Z", drops };
}

const luminance = (hex: string) => {
  const c = parseInt(hex.slice(1), 16);
  const r = (c >> 16) & 255, g = (c >> 8) & 255, b = c & 255;
  return (0.299 * r + 0.587 * g + 0.114 * b) / 255;
};

export function Taste() {
  const f = useFlavour();
  const splats = useMemo(() => f.notes.map((_, k) => splatPath(k * 17 + f.id.length * 3)), [f]);
  const gauge = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    let acc = 0;
    const tick = (_t: number, dms: number) => {
      acc += dms;
      if (acc < 66) return;
      acc = 0;
      if (gauge.current) gauge.current.textContent = (STORM.wind * 24.4 + Math.random() * 0.4).toFixed(1);
    };
    gsap.ticker.add(tick);
    return () => gsap.ticker.remove(tick);
  }, []);
  const sentence = `${f.notes[0].title.toLowerCase()}, ${f.notes[1].title.toLowerCase()} and ${f.notes[2].title.toLowerCase()}`;
  return (
    <section id="taste" className="stage taste" aria-label="Flavour">
      <div className="panel back">
        <p className="tag">(03) Flavour</p>
        <h2 className="giant taste-word" data-vel>
          {"FLAVOUR".split("").map((c, i) => (
            <span key={i} style={{ "--i": i } as React.CSSProperties}>
              {c}
            </span>
          ))}
        </h2>
      </div>
      <div id="taste-front" className="panel front">
        {f.notes.map((n, k) => (
          <div key={k} className={`splat splat-${k}`} style={{ color: luminance(n.color) > 0.6 ? "#16120e" : "#fffaf2" }}>
            <svg viewBox="-20 -20 240 240" aria-hidden>
              <path d={splats[k].d} fill={n.color} />
              {splats[k].drops.map((d, j) => (
                <circle key={j} cx={d.cx} cy={d.cy} r={d.r} fill={n.color} />
              ))}
            </svg>
            <div className="splat-text">
              <b>{n.title}</b>
              <span>{n.text}</span>
            </div>
          </div>
        ))}
        <aside className="taste-aside">
          <p className="kicker">Tastes like</p>
          <p className="taste-sentence">
            {sentence}, <em>fizzing.</em>
          </p>
          <a href="#cold" className="serve">
            serve at {f.temp}°C →
          </a>
        </aside>
        <div className="gauge">
          <span className="gauge-label">Wind speed</span>
          <span className="gauge-val">
            <span ref={gauge}>24.4</span> <small>{f.unit}</small>
          </span>
        </div>
      </div>
    </section>
  );
}

/* ------------------------------------------------------------------ */
export function Cold() {
  const f = useFlavour();
  const temp = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    const st = ScrollTrigger.create({
      trigger: "#cold",
      start: "top 70%",
      end: "bottom bottom",
      onUpdate: (s) => {
        const t = clamp01((s.progress - 0.05) / 0.6);
        if (temp.current) temp.current.textContent = String(Math.round(30 + (f.temp - 30) * t));
      },
    });
    return () => st.kill();
  }, [f]);
  const rowA = Array.from({ length: 4 }, (_, i) => (
    <span key={i}>
      CHILL <i>✦</i> FIZZ <i>✦</i> <em>repeat</em> <i>✦</i>{" "}
    </span>
  ));
  const rowB = Array.from({ length: 4 }, (_, i) => (
    <span key={i}>
      <em>ice</em> COLD <i>✦</i> <b className="outline">{f.name.toUpperCase()}</b> <i>✦</i>{" "}
    </span>
  ));
  return (
    <section id="cold" className="stage cold" aria-label="Served ice cold">
      <div className="panel back">
        <p className="tag">(04) Served ice cold</p>
        <div className="marquee" data-vel>
          <div className="marquee-a">{rowA}</div>
          <div className="marquee-b">{rowB}</div>
        </div>
        <p className="temp">
          <span ref={temp}>30</span>°
        </p>
      </div>
      <div className="panel front">
        <div id="cold-copy" className="cold-copy">
          <h3>
            Chilled slow.
            <br />
            <em>Never rushed.</em>
          </h3>
          <p>
            We cold-condition every batch for five days at 2°C so the fizz stays fine and the fruit stays bright. Pour{" "}
            {f.name} straight from the fridge at {f.temp}°C. Ice is optional, smiles are not.
          </p>
        </div>
      </div>
    </section>
  );
}
