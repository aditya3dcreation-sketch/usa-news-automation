"""Draw frames with Pillow and assemble the video with ffmpeg.

Two layouts:
  long  -> 1920x1080 (regular YouTube video)
  short -> 1080x1920 (YouTube Shorts)
"""
from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .script import Segment, fmt
from .tts import speak

FPS = 30
ANIM_FRAMES = 18  # bar-growth animation at the start of each rank

BG = (14, 20, 38)
PANEL = (24, 33, 58)
TEXT = (240, 243, 250)
MUTED = (150, 160, 185)
ACCENT = (255, 196, 61)
BAR = (77, 132, 255)
BAR_NEW = (255, 196, 61)
NEG = (230, 92, 92)
POS = (64, 190, 125)

_FONT_CANDIDATES = {
    "bold": [
        "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ],
    "regular": [
        "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ],
}
_font_cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def font(size: int, weight: str = "bold") -> ImageFont.FreeTypeFont:
    key = (weight, size)
    if key not in _font_cache:
        path = next((p for p in _FONT_CANDIDATES[weight] if Path(p).exists()), None)
        _font_cache[key] = ImageFont.truetype(path, size) if path else ImageFont.load_default(size)
    return _font_cache[key]


def fit_font(draw: ImageDraw.ImageDraw, text: str, max_w: int, size: int, weight="bold"):
    while size > 14 and draw.textlength(text, font=font(size, weight)) > max_w:
        size -= 2
    return font(size, weight)


def wrap(draw, text: str, fnt, max_w: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def ease(t: float) -> float:
    return 1 - (1 - t) ** 3


@dataclass
class Layout:
    w: int
    h: int
    short: bool


class Renderer:
    def __init__(self, topic: dict, ranked, ds, fmt_kind: str, short: bool):
        self.topic, self.ranked, self.ds, self.f = topic, ranked, ds, fmt_kind
        self.L = Layout(1080, 1920, True) if short else Layout(1920, 1080, False)
        self.vmax = max(abs(r.value) for r in ranked) or 1

    # ---------- shared pieces ----------
    def _base(self) -> tuple[Image.Image, ImageDraw.ImageDraw]:
        img = Image.new("RGB", (self.L.w, self.L.h), BG)
        d = ImageDraw.Draw(img)
        bar_h = 110 if not self.L.short else 170
        d.rectangle([0, 0, self.L.w, bar_h], fill=PANEL)
        title = self.topic["title"]
        if self.L.short:
            lines = wrap(d, title, font(52), self.L.w - 80)[:2]
            y = 30 if len(lines) == 2 else 55
            for ln in lines:
                d.text((40, y), ln, font=font(52), fill=TEXT)
                y += 62
        else:
            d.text((50, 30), title, font=fit_font(d, title, self.L.w - 100, 50), fill=TEXT)
        src = self.ds.source_line or f"Source: U.S. Census Bureau, ACS {self.ds.year} 1-Year Estimates"
        if self.ds.source_url.startswith("DEMO"):
            src = "DEMO DATA - NOT REAL - DO NOT PUBLISH"
        d.text((40, self.L.h - 50), src, font=font(26, "regular"), fill=MUTED)
        return img, d

    def _bars(self, d, box, upto_rank: int | None, grow: float):
        """Horizontal bars for ranks >= upto_rank (already revealed). grow animates the newest."""
        x0, y0, x1, y1 = box
        rows = [(i, r) for i, r in enumerate(self.ranked, start=1)
                if upto_rank is None or i >= upto_rank]
        n = len(self.ranked)
        slot = min((y1 - y0) / n, 120)
        y0 = y0 + ((y1 - y0) - slot * n) / 2  # center the block vertically
        bh = slot * 0.72
        label_w = int((x1 - x0) * (0.42 if self.L.short else 0.36))
        value_w = 190 if self.L.short else 200
        bar_x0 = x0 + label_w
        bar_max = x1 - value_w - bar_x0
        fs = max(18, min(40, int(bh * 0.62)))
        for i, r in rows:
            y = y0 + (i - 1) * slot
            is_new = upto_rank is not None and i == upto_rank
            frac = (ease(grow) if is_new else 1.0)
            w = max(4, bar_max * (abs(r.value) / self.vmax) * frac)
            name = f"{i}. {r.name}"
            d.text((x0, y + bh / 2), name, font=fit_font(d, name, label_w - 16, fs, "regular"),
                   fill=TEXT if is_new else MUTED, anchor="lm")
            if self.f == "change":  # signed values: colour by direction, outline the new one
                d.rounded_rectangle([bar_x0, y, bar_x0 + w, y + bh], radius=int(bh / 4),
                                    fill=NEG if r.value < 0 else POS,
                                    outline=BAR_NEW if is_new else None, width=5)
            else:
                d.rounded_rectangle([bar_x0, y, bar_x0 + w, y + bh], radius=int(bh / 4),
                                    fill=BAR_NEW if is_new else BAR)
            if frac > 0.6:
                d.text((bar_x0 + w + 14, y + bh / 2), fmt(r.value, self.f), font=font(fs),
                       fill=TEXT, anchor="lm")

    # ---------- frames ----------
    def intro_frame(self) -> Image.Image:
        img, d = self._base()
        W, H = self.L.w, self.L.h
        n = len(self.ranked)
        place = {"state": "STATES", "city": "CITIES", "metro": "METROS"}[self.topic["geo"]]
        big = f"TOP {n} {place}"
        d.text((W / 2, H * 0.36), big, font=fit_font(d, big, W - 120, 150), fill=ACCENT, anchor="mm")
        lines = wrap(d, self.topic["metric"].upper(), font(60), W - 160)
        y = H * 0.36 + 140
        for ln in lines:
            d.text((W / 2, y), ln, font=font(60), fill=TEXT, anchor="mm")
            y += 74
        if self.ds.national:
            nat = f"U.S. overall: {fmt(self.ds.national, self.f)}"
            d.text((W / 2, y + 50), nat, font=font(46, "regular"), fill=MUTED, anchor="mm")
        return img

    def rank_frame(self, rank: int, row, grow: float) -> Image.Image:
        img, d = self._base()
        W, H = self.L.w, self.L.h
        if self.L.short:
            card = (40, 210, W - 40, 760)
            chart = (50, 820, W - 30, H - 90)
        else:
            card = (50, 150, 760, H - 90)
            chart = (820, 160, W - 40, H - 100)
        d.rounded_rectangle(card, radius=36, fill=PANEL)
        cx = (card[0] + card[2]) / 2
        ch = card[3] - card[1]
        alpha = ease(min(1.0, grow * 1.5))
        col = tuple(int(BG[k] + (ACCENT[k] - BG[k]) * alpha) for k in range(3))
        txt = tuple(int(BG[k] + (TEXT[k] - BG[k]) * alpha) for k in range(3))
        d.text((cx, card[1] + ch * 0.24), f"#{rank}", font=font(int(ch * 0.30)), fill=col, anchor="mm")
        cw = card[2] - card[0] - 60
        name_lines = wrap(d, row.name, font(64), cw)[:2]
        y = card[1] + ch * 0.50
        for ln in name_lines:
            d.text((cx, y), ln, font=fit_font(d, ln, cw, 64), fill=txt, anchor="mm")
            y += 74
        d.text((cx, card[1] + ch * 0.80), fmt(row.value, self.f), font=font(int(ch * 0.13)),
               fill=col, anchor="mm")
        self._bars(d, chart, rank, grow)
        return img

    def outro_frame(self) -> Image.Image:
        img, d = self._base()
        W, H = self.L.w, self.L.h
        chart = (50, 230, W - 30, H - 300) if self.L.short else (60, 150, W - 60, H - 200)
        self._bars(d, chart, None, 1.0)
        msg = "Where does yours rank? Comment below!"
        d.text((W / 2, H - (200 if self.L.short else 120)), msg,
               font=fit_font(d, msg, W - 100, 54), fill=ACCENT, anchor="mm")
        return img


def _encode_segment(frames: list[Image.Image], audio: Path, audio_len: float, out: Path, tmp: Path):
    fdir = tmp / (out.stem + "_frames")
    fdir.mkdir(parents=True, exist_ok=True)
    for i, fr in enumerate(frames):
        fr.save(fdir / f"f{i:04d}.png", optimize=False, compress_level=1)
    total = audio_len + 0.6
    hold = max(0.0, total - len(frames) / FPS)
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-framerate", str(FPS), "-i", str(fdir / "f%04d.png"), "-i", str(audio),
        "-vf", f"tpad=stop_mode=clone:stop_duration={hold:.3f},format=yuv420p",
        "-af", "apad", "-t", f"{total:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2",
        str(out),
    ], check=True)
    shutil.rmtree(fdir)


def render_video(topic, ranked, ds, segments: list[Segment], out: Path, short: bool,
                 voice: str, allow_silent: bool, music: Path | None = None) -> Path:
    r = Renderer(topic, ranked, ds, topic["format"], short)
    tmp = out.parent / f".work_{out.stem}"
    tmp.mkdir(parents=True, exist_ok=True)
    parts = []
    for idx, seg in enumerate(segments):
        audio = tmp / f"a{idx:02d}.mp3"
        alen = speak(seg.text, audio, voice=voice, allow_silent=allow_silent)
        if seg.kind == "intro":
            frames = [r.intro_frame()]
        elif seg.kind == "outro":
            frames = [r.outro_frame()]
        else:
            frames = [r.rank_frame(seg.rank, seg.row, k / (ANIM_FRAMES - 1)) for k in range(ANIM_FRAMES)]
        part = tmp / f"s{idx:02d}.mp4"
        _encode_segment(frames, audio, alen, part, tmp)
        parts.append(part)
        print(f"  segment {idx + 1}/{len(segments)} ({seg.kind}) {alen:.1f}s")

    listing = tmp / "list.txt"
    listing.write_text("".join(f"file '{p.resolve()}'\n" for p in parts))
    joined = tmp / "joined.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", str(listing), "-c", "copy", str(joined)], check=True)

    if music:  # optional royalty-free background track, ducked low under the voice
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(joined), "-stream_loop", "-1", "-i", str(music),
            "-filter_complex", "[1:a]volume=0.08[m];[0:a][m]amix=inputs=2:duration=first[a]",
            "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", str(out),
        ], check=True)
    else:
        shutil.move(joined, out)
    shutil.rmtree(tmp)
    return out
