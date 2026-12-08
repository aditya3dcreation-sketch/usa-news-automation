"use client";
import { useEffect, useRef, useState } from "react";
import { FLAVOURS } from "@/lib/data";
import { useStore } from "@/lib/store";
import { goTo } from "./Nav";

function ist() {
  const parts = new Intl.DateTimeFormat("en-GB", { timeZone: "Asia/Kolkata", weekday: "short", hour: "2-digit", minute: "2-digit", hour12: false }).formatToParts(new Date());
  const get = (t: string) => parts.find((p) => p.type === t)?.value || "";
  const days = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
  return { day: days.indexOf(get("weekday")), h: Number(get("hour")) + Number(get("minute")) / 60 };
}

// Tasting room: Tue–Sun, 11:00–21:00 IST
const OPEN_DAYS = [2, 3, 4, 5, 6, 0];
function status() {
  const { day, h } = ist();
  const openDay = OPEN_DAYS.includes(day);
  if (openDay && h >= 11 && h < 21) return { open: true, text: "Open now · till 9 pm" };
  if (openDay && h < 11) return { open: false, text: "Opens today at 11 am" };
  if (OPEN_DAYS.includes((day + 1) % 7)) return { open: false, text: "Closed · opens tomorrow, 11 am" };
  return { open: false, text: "Closed · back Tuesday, 11 am" };
}

export default function Footer() {
  const [st, setSt] = useState<{ open: boolean; text: string } | null>(null);
  const [joined, setJoined] = useState(false);
  const word = useRef<HTMLDivElement>(null);
  const showToast = useStore((s) => s.showToast);

  useEffect(() => {
    setSt(status());
    const id = setInterval(() => setSt(status()), 60000);
    return () => clearInterval(id);
  }, []);

  // letters near the cursor swell and light up
  useEffect(() => {
    const el = word.current;
    if (!el || matchMedia("(pointer: coarse)").matches) return;
    const letters = Array.from(el.querySelectorAll<HTMLSpanElement>("span"));
    let centres: number[] = [];
    const measure = () => {
      centres = letters.map((l) => {
        const r = l.getBoundingClientRect();
        return r.left + r.width / 2;
      });
    };
    const ro = new ResizeObserver(measure);
    ro.observe(el);
    let raf = 0;
    const move = (e: PointerEvent) => {
      if (!centres.length) measure();
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(() => {
        letters.forEach((l, i) => {
          const d = Math.abs(e.clientX - centres[i]);
          const k = Math.max(0, 1 - d / 260);
          l.style.setProperty("--k", k.toFixed(3));
        });
      });
    };
    const leave = () => letters.forEach((l) => l.style.setProperty("--k", "0"));
    el.addEventListener("pointermove", move);
    el.addEventListener("pointerleave", leave);
    return () => {
      ro.disconnect();
      el.removeEventListener("pointermove", move);
      el.removeEventListener("pointerleave", leave);
    };
  }, []);

  const submit = (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const input = e.currentTarget.querySelector("input");
    if (!input || !input.checkValidity()) return;
    setJoined(true);
    showToast("You're on the can list. Fresh drops, first.");
  };

  return (
    <footer className="footer" id="footer">
      <div className="stripe" aria-hidden>
        {FLAVOURS.map((f) => (
          <i key={f.id} style={{ background: f.colors.accent }} />
        ))}
      </div>
      <div className="foot-grid">
        <div className="foot-join">
          <p className="kicker">fresh drops, first</p>
          <h3>
            Get on the <em>can list</em>
          </h3>
          {joined ? (
            <p className="joined">Shukriya! We&apos;ll write when the next season lands.</p>
          ) : (
            <form onSubmit={submit} className="join">
              <label className="sr" htmlFor="email">
                Email
              </label>
              <input id="email" type="email" required placeholder="you@example.com" autoComplete="email" />
              <button type="submit">Join →</button>
            </form>
          )}
        </div>
        <div className="foot-cols">
          <div>
            <h4>Tasting room</h4>
            <p>
              The Bottling House
              <br />
              Jaipur, Rajasthan
            </p>
          </div>
          <div>
            <h4>Hours</h4>
            <p>
              Tue – Sun · 11 am – 9 pm
              <br />
              {st && (
                <span className={`status ${st.open ? "open" : ""}`}>
                  <i /> {st.text}
                </span>
              )}
            </p>
          </div>
          <div>
            <h4>Follow</h4>
            <p>
              <a href="#footer">Instagram</a>
              <br />
              <a href="#footer">YouTube</a>
            </p>
          </div>
        </div>
      </div>
      <div className="foot-word" ref={word} aria-label="Mausam">
        {"MAUSAM".split("").map((c, i) => (
          <span key={i} style={{ "--c": FLAVOURS[i % FLAVOURS.length].colors.accent } as React.CSSProperties}>
            {c}
          </span>
        ))}
      </div>
      <div className="foot-legal">
        <button className="top-sticker" onClick={() => goTo("hero")} aria-label="Back to the top">
          <svg viewBox="0 0 100 100" aria-hidden>
            <defs>
              <path id="circ" d="M50,50 m-36,0 a36,36 0 1,1 72,0 a36,36 0 1,1 -72,0" />
            </defs>
            <text>
              <textPath href="#circ">BACK TO THE TOP ✦ BACK TO THE TOP ✦</textPath>
            </text>
          </svg>
          <b>↑</b>
        </button>
        <p>© {new Date().getFullYear()} Mausam Sparkling Co. — a fictional brand. All 3D is procedural, made in code.</p>
        <p>Real fruit. Real fizz. Please recycle the can.</p>
      </div>
    </footer>
  );
}
