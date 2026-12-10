"""City housing-market deep dive: "Is the Austin housing market crashing?"

Builds a report from Zillow + FRED data, writes narration that only states
what the numbers show, and renders charts for each point.
"""
from __future__ import annotations

import math
import random
import shutil
import subprocess
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw

from . import zillow
from .render import (ACCENT, BAR, BG, MUTED, PANEL, TEXT, _encode_segment, ease, fit_font,
                     font)
from .tts import speak

FPS = 30
DOWN = (255, 99, 99)
UP = (72, 214, 140)
SOURCE = "Data: Zillow Research, Freddie Mac via FRED"


# ---------------------------------------------------------------- analysis
@dataclass
class Compare:
    label: str
    now: float
    before: float
    unit: str          # money | count | percent | days

    @property
    def change_pct(self) -> float:
        return (self.now / self.before - 1) * 100 if self.before else 0.0

    @property
    def change_pts(self) -> float:
        return self.now - self.before


@dataclass
class Report:
    metro: str
    city: str                      # "Austin"
    asof: date
    values: zillow.Series          # home value history
    value: float
    yoy: float
    us_yoy: float | None
    peak: float
    peak_date: date
    from_peak: float
    five_yr: float | None
    inventory: Compare | None = None
    price_cuts: Compare | None = None
    days: Compare | None = None
    rent: Compare | None = None
    payment: Compare | None = None   # monthly P&I now vs 3 years ago
    rate_now: float | None = None
    rate_then: float | None = None
    signals: list[tuple[str, bool]] = field(default_factory=list)  # (text, is_cooling)
    verdict: str = ""
    demo: bool = False


def _pct(a: float, b: float) -> float:
    return (a / b - 1) * 100


def monthly_payment(price: float, rate_pct: float, down: float = 0.20, years: int = 30) -> float:
    loan = price * (1 - down)
    r = rate_pct / 100 / 12
    n = years * 12
    return loan * r / (1 - (1 + r) ** -n)


def _compare(series: zillow.Series | None, label: str, unit: str) -> Compare | None:
    if not series:
        return None
    d_now, now = series[-1]
    before = zillow.value_at(series, zillow.months_ago(d_now, 12))
    return Compare(label, now, before, unit) if before else None


def analyze(metro: str, data: dict[str, dict[str, zillow.Series]], rates: zillow.Series | None) -> Report:
    hv = data["home_value"][metro]
    asof, value = hv[-1]
    year_ago = zillow.value_at(hv, zillow.months_ago(asof, 12))
    five = zillow.value_at(hv, zillow.months_ago(asof, 60))
    peak_date, peak = max(hv, key=lambda p: p[1])
    us = data["home_value"].get(zillow.NATIONAL)
    us_yoy = None
    if us:
        us_prev = zillow.value_at(us, zillow.months_ago(us[-1][0], 12))
        us_yoy = _pct(us[-1][1], us_prev) if us_prev else None

    rep = Report(
        metro=metro, city=metro.split(",")[0].split("-")[0], asof=asof, values=hv,
        value=value, yoy=_pct(value, year_ago), us_yoy=us_yoy, peak=peak, peak_date=peak_date,
        from_peak=_pct(value, peak), five_yr=_pct(value, five) if five else None,
    )
    get = lambda k: data.get(k, {}).get(metro)  # noqa: E731
    rep.inventory = _compare(get("inventory"), "Homes for sale", "count")
    rep.price_cuts = _compare(get("price_cuts"), "Listings with a price cut", "percent")
    rep.days = _compare(get("days_pending"), "Days to go under contract", "days")
    rep.rent = _compare(get("rent"), "Typical rent", "money")

    if rates:
        rate_now = rates[-1][1]
        then = zillow.months_ago(asof, 36)
        rate_then = zillow.value_at(rates, then)
        price_then = zillow.value_at(hv, then)
        if rate_then and price_then:
            rep.rate_now, rep.rate_then = rate_now, rate_then
            rep.payment = Compare("Monthly mortgage payment", monthly_payment(value, rate_now),
                                  monthly_payment(price_then, rate_then), "money")

    # cooling signals, each a plain fact
    s = rep.signals
    s.append((f"Prices {'down' if rep.yoy < 0 else 'up'} {abs(rep.yoy):.1f}% in a year", rep.yoy < 0))
    if rep.inventory:
        c = rep.inventory.change_pct
        s.append((f"Listings {'up' if c >= 0 else 'down'} {abs(c):.0f}% in a year", c > 15))
    if rep.price_cuts:
        c = rep.price_cuts.change_pts
        s.append((f"Price cuts {'up' if c >= 0 else 'down'} {abs(c):.1f} pts", c > 2))
    if rep.days:
        c = rep.days.now - rep.days.before
        s.append((f"Homes selling {abs(c):.0f} days {'slower' if c >= 0 else 'faster'}", c > 5))
    cooling = sum(1 for _, c in s if c)

    if rep.from_peak <= -15:
        rep.verdict = "SHARP DECLINE"
    elif rep.from_peak <= -5 and rep.yoy < 0:
        rep.verdict = "CORRECTING"
    elif rep.yoy < 0 or cooling >= 2:
        rep.verdict = "COOLING"
    elif rep.yoy >= 5:
        rep.verdict = "HOT"
    else:
        rep.verdict = "STABLE"
    return rep


# ---------------------------------------------------------------- narration
def money(v: float, spoken=False) -> str:
    if spoken:
        return f"{round(v, -3):,.0f} dollars" if v >= 10000 else f"{round(v):,} dollars"
    return f"${round(v):,}"


def month_name(d: date) -> str:
    return d.strftime("%B %Y")


@dataclass
class Seg:
    kind: str     # hook | yoy | compare | verdict | outro
    text: str
    data: object = None


def title_for(rep: Report) -> str:
    if rep.verdict == "HOT":
        return f"Why {rep.city} Home Prices Keep Rising ({rep.asof:%b %Y} Data)"
    return f"Is the {rep.city} Housing Market Crashing? ({rep.asof:%b %Y} Data)"


def build_script(rep: Report, short: bool = False) -> list[Seg]:
    c = rep.city
    segs: list[Seg] = []

    if rep.from_peak <= -2:
        hook = (f"{c} home values are now {abs(rep.from_peak):.1f} percent below their peak from "
                f"{month_name(rep.peak_date)}. So is the {c} housing market crashing? "
                f"Let's look at what the latest data actually says.")
    else:
        hook = (f"The typical home in the {c} area is now worth about {money(rep.value, True)}, "
                f"close to an all time high. But is the market about to turn? Let's look at the data.")
    segs.append(Seg("hook", hook))

    yoy_dir = "down" if rep.yoy < 0 else "up"
    line = (f"As of {month_name(rep.asof)}, the typical {c} home is worth {money(rep.value, True)}. "
            f"That's {yoy_dir} {abs(rep.yoy):.1f} percent from a year ago.")
    if rep.us_yoy is not None:
        line += (f" Nationally, home values are {'down' if rep.us_yoy < 0 else 'up'} "
                 f"{abs(rep.us_yoy):.1f} percent, so {c} is "
                 f"{'doing worse than' if rep.yoy < rep.us_yoy - 0.5 else 'doing better than' if rep.yoy > rep.us_yoy + 0.5 else 'tracking'}"
                 f" the country.")
    if rep.five_yr is not None and not short:
        line += f" Over five years, values are {'up' if rep.five_yr >= 0 else 'down'} {abs(rep.five_yr):.0f} percent."
    segs.append(Seg("yoy", line))

    if not short:
        if rep.inventory:
            i = rep.inventory
            t = (f"Now, supply. There are about {round(i.now):,} homes for sale in the {c} metro, "
                 f"compared with {round(i.before):,} a year ago. That's "
                 f"{'an increase' if i.change_pct >= 0 else 'a drop'} of {abs(i.change_pct):.0f} percent.")
            t += (" More listings give buyers more choice and more negotiating power."
                  if i.change_pct > 10 else " Tight supply like this tends to support prices."
                  if i.change_pct < 0 else "")
            segs.append(Seg("compare", t, i))
        if rep.price_cuts:
            p = rep.price_cuts
            t = (f"Next, price cuts. {p.now:.1f} percent of listings in {c} had a price cut, "
                 f"versus {p.before:.1f} percent a year earlier.")
            t += " Sellers are having to adjust." if p.change_pts > 1 else " Sellers are mostly holding firm."
            segs.append(Seg("compare", t, p))
        if rep.days:
            d = rep.days
            t = (f"Homes are going under contract in a median of {d.now:.0f} days, "
                 f"compared with {d.before:.0f} days a year ago.")
            segs.append(Seg("compare", t, d))
        if rep.payment:
            pm = rep.payment
            t = (f"Affordability. With 20 percent down and today's average 30 year mortgage rate of "
                 f"{rep.rate_now:.2f} percent, the monthly principal and interest on a typical {c} home "
                 f"is about {money(pm.now, True)}. Three years ago, at {rep.rate_then:.2f} percent, it was "
                 f"about {money(pm.before, True)}.")
            segs.append(Seg("compare", t, pm))
        if rep.rent:
            r = rep.rent
            t = (f"And rent: the typical {c} rent is {money(r.now, True)} a month, "
                 f"{'up' if r.change_pct >= 0 else 'down'} {abs(r.change_pct):.1f} percent from last year.")
            segs.append(Seg("compare", t, r))

    v = rep.verdict
    answer = {
        "SHARP DECLINE": f"So, is {c} crashing? By the numbers, this is a significant decline: "
                         f"values are {abs(rep.from_peak):.0f} percent below the peak.",
        "CORRECTING": f"So, is {c} crashing? Not a crash, but it is a real correction: values are "
                      f"{abs(rep.from_peak):.1f} percent below the peak and still falling.",
        "COOLING": f"So, is {c} crashing? No. But the market is cooling, and buyers have more leverage than before.",
        "STABLE": f"So, is {c} crashing? No. The market looks stable right now.",
        "HOT": f"So, is {c} crashing? Not even close. Prices are still rising {rep.yoy:.1f} percent a year.",
    }[v]
    segs.append(Seg("verdict", answer + " This is data, not financial advice."))
    segs.append(Seg("outro", "Should we cover your city next? Drop it in the comments, "
                             "and subscribe for a fresh housing update every month."))
    return segs


# ---------------------------------------------------------------- drawing
def _fmt(v: float, unit: str) -> str:
    return {"money": money(v), "percent": f"{v:.1f}%", "days": f"{v:.0f} days",
            "count": f"{round(v):,}"}[unit]


class Painter:
    def __init__(self, rep: Report, short: bool):
        self.r = rep
        self.W, self.H = (1080, 1920) if short else (1920, 1080)
        self.short = short

    def base(self, subtitle: str = "") -> tuple[Image.Image, ImageDraw.ImageDraw]:
        img = Image.new("RGB", (self.W, self.H), BG)
        d = ImageDraw.Draw(img)
        top = 170 if self.short else 110
        d.rectangle([0, 0, self.W, top], fill=PANEL)
        head = f"{self.r.city} Housing Market · {self.r.asof:%b %Y}"
        d.text((40, top / 2), head, font=fit_font(d, head, self.W - 80, 52), fill=TEXT, anchor="lm")
        src = "DEMO DATA - NOT REAL - DO NOT PUBLISH" if self.r.demo else SOURCE
        d.text((40, self.H - 50), src, font=font(26, "regular"), fill=MUTED)
        if subtitle:
            d.text((self.W / 2, top + 70), subtitle, font=fit_font(d, subtitle, self.W - 100, 56),
                   fill=ACCENT, anchor="mm")
        return img, d

    def line_chart(self, t: float, subtitle: str) -> Image.Image:
        img, d = self.base(subtitle)
        top = (170 if self.short else 110) + 150
        box = (150, top, self.W - 80, self.H - (500 if self.short else 130))
        x0, y0, x1, y1 = box
        pts = self.r.values[-121:]  # last 10 years
        lo = min(v for _, v in pts) * 0.95
        hi = max(v for _, v in pts) * 1.03
        sx = lambda i: x0 + (x1 - x0) * i / (len(pts) - 1)  # noqa: E731
        sy = lambda v: y1 - (y1 - y0) * (v - lo) / (hi - lo)  # noqa: E731
        for k in range(5):  # grid + labels
            v = lo + (hi - lo) * k / 4
            y = sy(v)
            d.line([x0, y, x1, y], fill=PANEL, width=2)
            d.text((x0 - 16, y), f"${v / 1000:.0f}K", font=font(26, "regular"), fill=MUTED, anchor="rm")
        for i, (dt, _) in enumerate(pts):
            if dt.month == 1:
                d.text((sx(i), y1 + 30), str(dt.year), font=font(26, "regular"), fill=MUTED, anchor="mm")
        n = max(2, int(len(pts) * ease(t)))
        xy = [(sx(i), sy(v)) for i, (_, v) in enumerate(pts[:n])]
        d.line(xy, fill=BAR, width=7, joint="curve")
        # peak marker
        pk = max(range(len(pts)), key=lambda i: pts[i][1])
        if pk < n:
            px, py = sx(pk), sy(pts[pk][1])
            d.ellipse([px - 12, py - 12, px + 12, py + 12], fill=ACCENT)
            d.text((px, py - 40), f"Peak {money(pts[pk][1])}", font=font(32), fill=ACCENT, anchor="mb")
        if t >= 0.999:
            lx, ly = xy[-1]
            col = DOWN if self.r.from_peak < -1 else UP
            d.ellipse([lx - 12, ly - 12, lx + 12, ly + 12], fill=col)
            d.text((lx - 20, ly + 50), f"Now {money(pts[-1][1])}", font=font(34), fill=col, anchor="rm")
        return img

    def yoy_frame(self, t: float) -> Image.Image:
        img, d = self.base("Home values: 1-year change")
        r = self.r
        items = [(r.city, r.yoy)] + ([("U.S.", r.us_yoy)] if r.us_yoy is not None else [])
        cx, mid = self.W / 2, self.H * 0.55
        m = max(abs(v) for _, v in items) or 1
        half = (self.W - (420 if self.short else 640)) / 2
        d.line([cx, mid - 250, cx, mid + 250], fill=MUTED, width=3)
        for k, (lab, v) in enumerate(items):
            y = mid - 130 + k * 230
            w = half * abs(v) / m * ease(t)
            col = DOWN if v < 0 else UP
            if v < 0:
                d.rounded_rectangle([cx - w, y - 60, cx, y + 60], radius=20, fill=col)
            else:
                d.rounded_rectangle([cx, y - 60, cx + w, y + 60], radius=20, fill=col)
            d.text((cx + (-1 if v >= 0 else 1) * 30, y), lab, font=font(48),
                   fill=TEXT, anchor="rm" if v >= 0 else "lm")
            if t > 0.6:
                tx = cx + (w + 24) * (1 if v >= 0 else -1)
                d.text((tx, y), f"{v:+.1f}%", font=font(56), fill=col, anchor="lm" if v >= 0 else "rm")
        d.text((cx, self.H * 0.55 + 330), f"Typical home value: {money(r.value)}", font=font(44),
               fill=TEXT, anchor="mm")
        return img

    def compare_frame(self, c: Compare, t: float) -> Image.Image:
        img, d = self.base(c.label)
        r = self.r
        then = zillow.months_ago(r.asof, 36 if c.label.startswith("Monthly") else 12)
        items = [(f"{then:%b %Y}", c.before, MUTED), (f"{r.asof:%b %Y}", c.now, ACCENT)]
        m = max(c.before, c.now) or 1
        base_y = self.H - (420 if self.short else 200)
        bar_h_max = self.H * (0.42 if self.short else 0.38)
        bw = 260 if self.short else 300
        gap = 140
        x = self.W / 2 - bw - gap / 2
        for lab, v, col in items:
            h = bar_h_max * v / m * ease(t)
            d.rounded_rectangle([x, base_y - h, x + bw, base_y], radius=24, fill=col)
            d.text((x + bw / 2, base_y + 45), lab, font=font(40, "regular"), fill=TEXT, anchor="mm")
            if t > 0.5:
                d.text((x + bw / 2, base_y - h - 40), _fmt(v, c.unit), font=fit_font(d, _fmt(v, c.unit), bw + 80, 52),
                       fill=TEXT, anchor="mm")
            x += bw + gap
        if t > 0.8:
            if c.unit == "percent":
                badge = f"{c.change_pts:+.1f} pts"
            elif c.unit == "days":
                badge = f"{c.now - c.before:+.0f} days"
            else:
                badge = f"{c.change_pct:+.0f}%"
            d.text((self.W / 2, (170 if self.short else 110) + 160), badge, font=font(64),
                   fill=TEXT, anchor="mm")
        return img

    def verdict_frame(self, t: float) -> Image.Image:
        img, d = self.base()
        r = self.r
        col = {"SHARP DECLINE": DOWN, "CORRECTING": DOWN, "COOLING": ACCENT,
               "STABLE": BAR, "HOT": UP}[r.verdict]
        y = self.H * (0.25 if self.short else 0.25)
        d.text((self.W / 2, y), "VERDICT", font=font(48, "regular"), fill=MUTED, anchor="mm")
        d.text((self.W / 2, y + 110), r.verdict, font=fit_font(d, r.verdict, self.W - 100, 140),
               fill=col, anchor="mm")
        y += 260
        show = int(len(r.signals) * min(1.0, t * 1.4) + 0.999)
        for text, cooling in r.signals[:show]:
            mark_col = DOWN if cooling else MUTED
            d.ellipse([self.W / 2 - 420, y - 16, self.W / 2 - 388, y + 16], fill=mark_col)
            d.text((self.W / 2 - 360, y), text, font=fit_font(d, text, 780, 46, "regular"),
                   fill=TEXT, anchor="lm")
            y += 80
        d.text((self.W / 2, self.H - 120), "Not financial advice", font=font(30, "regular"),
               fill=MUTED, anchor="mm")
        return img

    def outro_frame(self) -> Image.Image:
        img, d = self.base()
        msg = "Which city should we cover next?"
        d.text((self.W / 2, self.H * 0.42), msg, font=fit_font(d, msg, self.W - 120, 80), fill=ACCENT, anchor="mm")
        d.text((self.W / 2, self.H * 0.42 + 120), "Comment below & subscribe for monthly updates",
               font=fit_font(d, "Comment below & subscribe for monthly updates", self.W - 120, 48, "regular"),
               fill=TEXT, anchor="mm")
        return img

    def thumbnail(self, out: Path) -> Path:
        W, H = 1280, 720
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        r = self.r
        down = r.from_peak < -1
        col = DOWN if down else UP
        d.rectangle([0, 0, W, 16], fill=col)
        head = f"{r.city.upper()} HOUSING"
        d.text((50, 90), head, font=fit_font(d, head, 700, 96), fill=TEXT)
        q = "CRASHING?" if r.verdict != "HOT" else "STILL RISING?"
        d.text((50, 210), q, font=fit_font(d, q, 700, 120), fill=ACCENT)
        big = f"{r.from_peak:+.0f}%" if down else f"{r.yoy:+.0f}%"
        sub = "from peak" if down else "in 1 year"
        d.rounded_rectangle([800, 150, 1230, 520], radius=30, fill=PANEL)
        d.text((1015, 300), big, font=fit_font(d, big, 400, 170), fill=col, anchor="mm")
        d.text((1015, 440), sub, font=font(52, "regular"), fill=TEXT, anchor="mm")
        d.text((50, H - 90), f"{r.asof:%B %Y} DATA", font=font(52), fill=MUTED)
        img.save(out, quality=92)
        return out


def _frames_for(p: Painter, seg: Seg, n: int) -> list[Image.Image]:
    ts = [k / (n - 1) for k in range(n)]
    if seg.kind == "hook":
        sub = (f"{abs(p.r.from_peak):.1f}% below the {p.r.peak_date:%b %Y} peak"
               if p.r.from_peak <= -2 else "Typical home value, last 10 years")
        return [p.line_chart(t, sub) for t in ts]
    if seg.kind == "yoy":
        return [p.yoy_frame(t) for t in ts]
    if seg.kind == "compare":
        return [p.compare_frame(seg.data, t) for t in ts]
    if seg.kind == "verdict":
        return [p.verdict_frame(t) for t in ts]
    return [p.outro_frame()]


def render(rep: Report, segs: list[Seg], out: Path, short: bool, voice: str, allow_silent: bool) -> Path:
    p = Painter(rep, short)
    tmp = out.parent / f".work_{out.stem}"
    tmp.mkdir(parents=True, exist_ok=True)
    parts = []
    for i, seg in enumerate(segs):
        audio = tmp / f"a{i:02d}.mp3"
        alen = speak(seg.text, audio, voice=voice, allow_silent=allow_silent)
        n = 60 if seg.kind == "hook" else 24 if seg.kind in ("yoy", "compare", "verdict") else 1
        part = tmp / f"s{i:02d}.mp4"
        _encode_segment(_frames_for(p, seg, n) if n > 1 else _frames_for(p, seg, 2)[:1],
                        audio, alen, part, tmp)
        parts.append(part)
        print(f"  segment {i + 1}/{len(segs)} ({seg.kind}) {alen:.1f}s")
    listing = tmp / "list.txt"
    listing.write_text("".join(f"file '{q.resolve()}'\n" for q in parts))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", str(listing), "-c", "copy", str(out)], check=True)
    shutil.rmtree(tmp)
    return out


def metadata(rep: Report, short: bool) -> dict:
    title = title_for(rep)
    if short:
        title = f"Is {rep.city} Housing Crashing? #shorts"
    lines = [
        f"{rep.metro} housing market update with {rep.asof:%B %Y} data.",
        "",
        f"Typical home value: {money(rep.value)} ({rep.yoy:+.1f}% in 1 year)",
        f"Peak: {money(rep.peak)} in {rep.peak_date:%B %Y} ({rep.from_peak:+.1f}% since)",
    ]
    if rep.us_yoy is not None:
        lines.append(f"U.S. 1-year change: {rep.us_yoy:+.1f}%")
    for c in (rep.inventory, rep.price_cuts, rep.days, rep.rent, rep.payment):
        if c:
            lines.append(f"{c.label}: {_fmt(c.now, c.unit)} (was {_fmt(c.before, c.unit)})")
    if rep.payment:
        lines.append(f"(Payment = principal & interest, 20% down, 30-yr fixed at {rep.rate_now:.2f}% "
                     f"vs {rep.rate_then:.2f}% three years ago)")
    lines += [
        "", f"Verdict: {rep.verdict}", "",
        "Data provided by Zillow Research (zillow.com/research/data). Mortgage rates: Freddie Mac PMMS via FRED.",
        "Metro-area figures. This video is for information only and is not financial advice.",
        "", f"#{rep.city.replace(' ', '')} #HousingMarket #RealEstate #HousingCrash",
    ]
    tags = [f"{rep.city} housing market", f"{rep.city} real estate", f"{rep.city} home prices",
            "housing market", "housing crash", "real estate", f"home prices {rep.asof.year}",
            f"is {rep.city} housing market crashing", "mortgage rates"]
    return {"title": title[:100], "description": "\n".join(lines), "tags": tags, "categoryId": "27"}


# ---------------------------------------------------------------- demo data
def demo_data(metro: str) -> tuple[dict, zillow.Series]:
    rnd = random.Random(metro)
    today = date.today()
    months = [zillow.months_ago(today, k) for k in range(130, 0, -1)]

    def walk(start, drift, peak_at=None, after=0.0, noise=0.004):
        v, out = start, []
        for i, d in enumerate(months):
            g = drift if (peak_at is None or i < peak_at) else after
            v *= 1 + g + rnd.uniform(-noise, noise)
            out.append((d, v))
        return out

    hv = walk(250000, 0.007, peak_at=88, after=-0.003)
    us = walk(220000, 0.005, peak_at=None, after=0)
    data = {
        "home_value": {metro: hv, zillow.NATIONAL: us},
        "inventory": {metro: walk(4000, 0.004)},
        "price_cuts": {metro: walk(15, 0.003, noise=0.01)},
        "days_pending": {metro: walk(25, 0.004, noise=0.01)},
        "rent": {metro: walk(1500, 0.003)},
    }
    rates = [(d, 3.0 + 4.0 * (1 - math.exp(-i / 60)) + rnd.uniform(-0.1, 0.1)) for i, d in enumerate(months)]
    return data, rates


def load_live(metro_query: str) -> tuple[str, dict, zillow.Series | None]:
    data, metros = {}, []
    for key in zillow.FILES:
        try:
            data[key], m = zillow.load(key)
            if key == "home_value":
                metros = m
        except Exception as e:  # optional metrics may be missing / renamed
            if key == "home_value":
                raise
            print(f"  warning: {key} unavailable ({e})")
    metro = zillow.find_metro(metro_query, metros)
    try:
        rates = zillow.mortgage_rates()
    except Exception as e:  # noqa: BLE001
        print(f"  warning: mortgage rates unavailable ({e})")
        rates = None
    return metro, data, rates
