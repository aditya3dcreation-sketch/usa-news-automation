#!/usr/bin/env python3
"""Generate a vertical (9:16) "cost breakdown" explainer short from a JSON script.

Style: crumpled-paper background, hero product on top, one item per scene with a
big red "APPROX <price>" stamp, a running total, a final bill/receipt and a
"COMMENT" call-to-action - the format of popular Reels / Shorts cost explainers.

Usage:
    python make_video.py scripts/india_ladakh_bike_trip.json
    python make_video.py scripts/usa_dog_first_year_cost.json --tts none   # silent preview
"""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tts  # noqa: E402

W, H, FPS = 1080, 1920, 30
SR = tts.SAMPLE_RATE

FONT_DIR = os.path.join(HERE, "assets", "fonts")
F_IMPACT = os.path.join(FONT_DIR, "Anton-Regular.ttf")
F_BOLD = os.path.join(FONT_DIR, "Poppins-Bold.ttf")
F_SEMI = os.path.join(FONT_DIR, "Poppins-SemiBold.ttf")
EMOJI_FONTS = [
    os.path.join(FONT_DIR, "NotoColorEmoji.ttf"),
    "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",
    "/usr/share/fonts/noto/NotoColorEmoji.ttf",
    "/System/Library/Fonts/Apple Color Emoji.ttc",
    "C:/Windows/Fonts/seguiemj.ttf",
]

RED = (214, 20, 32)
DARK = (22, 22, 24)
INK = (30, 30, 30)


# --------------------------------------------------------------------------- helpers
def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def fmt_money(value: float, currency: str, style: str) -> str:
    v = int(round(value))
    if style == "IN":  # Indian grouping: 1,50,000
        s = str(v)
        if len(s) > 3:
            head, tail = s[:-3], s[-3:]
            groups = []
            while len(head) > 2:
                groups.insert(0, head[-2:])
                head = head[:-2]
            if head:
                groups.insert(0, head)
            s = ",".join(groups) + "," + tail
        return f"{currency}{s}"
    return f"{currency}{v:,}"


def ease_out_back(t: float, s: float = 1.9) -> float:
    t = min(max(t, 0.0), 1.0) - 1
    return 1 + t * t * ((s + 1) * t + s)


def ease_out(t: float) -> float:
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


def paper_texture(seed: int = 7) -> Image.Image:
    """Procedural crumpled white paper: shaded Voronoi facets + fine grain."""
    rng = np.random.default_rng(seed)
    w, h = W // 4, H // 4
    pts = rng.random((90, 2)) * [w, h]
    yy, xx = np.mgrid[0:h, 0:w]
    d = (xx[..., None] - pts[:, 0]) ** 2 + (yy[..., None] - pts[:, 1]) ** 2
    cell = d.argmin(-1)
    gx, gy, c = rng.normal(0, 0.045, 90), rng.normal(0, 0.045, 90), rng.normal(0, 3, 90)
    shade = gx[cell] * (xx - pts[cell, 0]) + gy[cell] * (yy - pts[cell, 1]) + c[cell]
    img = Image.fromarray(np.clip(244 + shade, 218, 254).astype(np.uint8))
    img = img.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.6))
    arr = np.asarray(img, dtype=np.float32) + rng.normal(0, 3.2, (H, W))
    yy, xx = np.mgrid[0:H, 0:W]
    vign = 1 - 0.10 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    arr = np.clip(arr * vign, 0, 255).astype(np.uint8)
    rgb = np.stack([arr, arr, (arr * 0.985).astype(np.uint8)], -1)
    return Image.fromarray(rgb, "RGB")


_emoji_font = None


def emoji_sprite(ch: str, size: int) -> Image.Image:
    global _emoji_font
    if _emoji_font is None:
        for p in EMOJI_FONTS:
            if os.path.exists(p):
                _emoji_font = ImageFont.truetype(p, 109)
                break
        else:
            raise RuntimeError("No color emoji font found; set an 'image' for every item instead.")
    im = Image.new("RGBA", (400, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=_emoji_font, embedded_color=True)
    im = im.crop(im.getbbox())
    r = size / max(im.size)
    return im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)


def image_sprite(path: str, size: int) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    im.thumbnail((size, size), Image.LANCZOS)
    return im


def visual(spec: dict, key_img: str, key_emoji: str, size: int, base: str) -> Image.Image:
    if spec.get(key_img):
        return image_sprite(os.path.join(base, spec[key_img]), size)
    return emoji_sprite(spec.get(key_emoji, "💰"), size)


def drop_shadow(sprite: Image.Image, blur: int = 14, offset=(0, 18), alpha: int = 90) -> Image.Image:
    pad = blur * 3
    out = Image.new("RGBA", (sprite.width + pad * 2, sprite.height + pad * 2), (0, 0, 0, 0))
    a = sprite.split()[-1].point(lambda v: v * alpha // 255)
    sh = Image.new("RGBA", sprite.size, (0, 0, 0, 255))
    sh.putalpha(a)
    out.paste(sh, (pad + offset[0], pad + offset[1]), sh)
    out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(sprite, (pad, pad))
    return out


def text_sprite(text, fnt, fill, stroke=0, stroke_fill=(255, 255, 255), shadow=None) -> Image.Image:
    l, t, r, b = fnt.getbbox(text, stroke_width=stroke)
    pad = 30
    im = Image.new("RGBA", (r - l + pad * 2, b - t + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if shadow:
        d.text((pad - l + shadow[0], pad - t + shadow[1]), text, font=fnt, fill=shadow[2],
               stroke_width=stroke, stroke_fill=shadow[2])
    d.text((pad - l, pad - t), text, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im


def fit_font(text, path, size, max_w, stroke=0):
    while size > 20:
        f = font(path, size)
        l, _, r, _ = f.getbbox(text, stroke_width=stroke)
        if r - l <= max_w:
            return f
        size -= 4
    return font(path, size)


def place(frame: Image.Image, sprite: Image.Image, cx: float, cy: float, scale: float = 1.0,
          alpha: float = 1.0, angle: float = 0.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    sp = sprite
    if abs(scale - 1) > 1e-3:
        sp = sp.resize((max(1, int(sp.width * scale)), max(1, int(sp.height * scale))), Image.BILINEAR)
    if abs(angle) > 0.05:
        sp = sp.rotate(angle, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        sp = sp.copy()
        sp.putalpha(sp.split()[-1].point(lambda v: int(v * alpha)))
    frame.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)))


def rounded_card(w, h, fill, radius=28, outline=None) -> Image.Image:
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=fill, outline=outline, width=4)
    return im


# --------------------------------------------------------------------------- sfx
def sfx_pop(sr=SR):
    t = np.arange(int(0.12 * sr)) / sr
    f = 900 * np.exp(-t * 18) + 300
    return (0.35 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 30)).astype(np.float32)


def sfx_whoosh(sr=SR):
    n = int(0.35 * sr)
    noise = np.random.default_rng(1).normal(0, 1, n)
    env = np.sin(np.linspace(0, np.pi, n)) ** 2
    k = np.ones(40) / 40
    return (0.12 * np.convolve(noise, k, "same") * env * 6).astype(np.float32)


def sfx_ching(sr=SR):
    t = np.arange(int(0.9 * sr)) / sr
    tone = sum(np.sin(2 * np.pi * f * t) for f in (2093, 2637, 3136)) / 3
    return (0.28 * tone * np.exp(-t * 5)).astype(np.float32)


# --------------------------------------------------------------------------- video
class Explainer:
    def __init__(self, cfg: dict, base: str, tts_override: str | None = None):
        self.cfg = cfg
        self.base = base
        self.cur = cfg.get("currency", "$")
        self.style = cfg.get("number_style", "US")
        self.voice = dict(cfg.get("voice", {}))
        if tts_override:
            self.voice["engine"] = tts_override
        self.bg = paper_texture(cfg.get("seed", 7)).convert("RGBA")
        self.hero = drop_shadow(visual(cfg, "hero_image", "hero", 330, base))
        self.hero_big = drop_shadow(visual(cfg, "hero_image", "hero", 520, base))
        self.items = cfg["items"]
        self.total = sum(i["price"] for i in self.items)
        self.approx = cfg.get("approx_word", "APPROX")
        self.title_sprite = text_sprite(cfg.get("brand", ""), font(F_IMPACT, 62), RED)

    def money(self, v):
        return fmt_money(v, self.cur, self.style)

    # ----- scene builders: each returns (duration_s, draw(frame, t), voice_text, sfx)
    def build_scenes(self):
        c = self.cfg
        scenes = [("intro", c["intro"].get("say", ""), None)]
        for idx, it in enumerate(self.items):
            scenes.append(("item", it.get("say", ""), idx))
        scenes.append(("total", c["total"].get("say", ""), None))
        scenes.append(("outro", c["outro"].get("say", ""), None))
        return scenes

    def draw_header(self, fr, t, running=None, hero_y=330, brand=True):
        if brand and self.cfg.get("brand"):
            place(fr, self.title_sprite, W / 2, 120)
        place(fr, self.hero, W / 2, hero_y + 6 * math.sin(t * 2.2))
        if running is not None:
            lab = f"TOTAL SO FAR: {self.money(running)}"
            chip = text_sprite(lab, font(F_BOLD, 40), (255, 255, 255))
            card = rounded_card(chip.width + 20, chip.height - 10, DARK + (235,), radius=40)
            card.alpha_composite(chip, (10, -5))
            place(fr, card, W / 2, 575)

    def intro(self, fr, t, dur):
        c = self.cfg["intro"]
        place(fr, self.hero_big, W / 2, 560 + 10 * math.sin(t * 2), scale=ease_out_back(t / 0.5))
        lines = c.get("title_lines", [])
        y = 990
        for i, line in enumerate(lines):
            col = RED if i % 2 == 0 else INK
            f = fit_font(line, F_IMPACT, 150, W - 120)
            sp = text_sprite(line, f, col, shadow=(5, 6, (0, 0, 0, 60)))
            k = ease_out_back((t - 0.25 - 0.18 * i) / 0.45)
            place(fr, sp, W / 2, y + sp.height / 2 - 30, scale=k)
            y += sp.height - 30
        if c.get("subtitle"):
            sp = text_sprite(c["subtitle"], fit_font(c["subtitle"], F_BOLD, 54, W - 140), INK)
            place(fr, sp, W / 2, y + 60, alpha=ease_out((t - 0.8) / 0.4))
        if self.cfg.get("brand"):
            place(fr, self.title_sprite, W / 2, 120, alpha=ease_out(t / 0.4))

    def item(self, fr, t, dur, idx):
        it = self.items[idx]
        running_before = sum(i["price"] for i in self.items[:idx])
        k_count = ease_out((t - 0.9) / 0.6)
        self.draw_header(fr, t, running_before + it["price"] * k_count)
        if not hasattr(self, "_item_cache"):
            self._item_cache = {}
        if idx not in self._item_cache:
            icon = drop_shadow(visual(it, "image", "icon", 400, self.base))
            name = it["name"]
            name_sp = text_sprite(name, fit_font(name, F_BOLD, 66, W - 120), INK)
            price_txt = f"{self.approx} {self.money(it['price'])}"
            pf = fit_font(price_txt, F_IMPACT, 132, W - 100, stroke=6)
            price_sp = text_sprite(price_txt, pf, RED, stroke=6, stroke_fill=(255, 255, 255),
                                   shadow=(6, 8, (60, 0, 0, 140)))
            note = it.get("note")
            note_sp = text_sprite(note, fit_font(note, F_SEMI, 40, W - 160), (90, 90, 90)) if note else None
            self._item_cache[idx] = (icon, name_sp, price_sp, note_sp)
        icon, name_sp, price_sp, note_sp = self._item_cache[idx]
        place(fr, icon, W / 2, 960 + 8 * math.sin(t * 3), scale=ease_out_back(t / 0.4),
              angle=8 * (1 - ease_out(t / 0.5)))
        place(fr, name_sp, W / 2, 1230, alpha=ease_out((t - 0.2) / 0.3))
        ks = (t - 0.45) / 0.3
        if ks > 0:
            sc = 1 + 0.9 * (1 - ease_out(ks))  # stamp: big -> normal
            place(fr, price_sp, W / 2, 1380, scale=sc, alpha=ease_out(ks * 2), angle=-3)
        if note_sp:
            place(fr, note_sp, W / 2, 1500, alpha=ease_out((t - 1.0) / 0.4))

    def total_scene(self, fr, t, dur):
        self.draw_header(fr, t, None, hero_y=330, brand=False)
        tc = self.cfg["total"]
        n = len(self.items)
        row_h = 78
        card_w, card_h = 960, 190 + n * row_h + 40
        if not hasattr(self, "_bill"):
            card = rounded_card(card_w, card_h, (17, 17, 19, 245), radius=24)
            d = ImageDraw.Draw(card)
            fb, fs = font(F_BOLD, 46), font(F_SEMI, 38)
            d.text((40, 40), "TOTAL", font=fb, fill=(255, 255, 255))
            d.text((230, 46), tc.get("label", ""), font=font(F_SEMI, 40), fill=(220, 220, 220))
            d.line((40, 150, card_w - 40, 150), fill=(80, 80, 80), width=3)
            self._bill = card
            self._rows = []
            for i, it in enumerate(self.items):
                row = Image.new("RGBA", (card_w - 80, row_h), (0, 0, 0, 0))
                rd = ImageDraw.Draw(row)
                nm = it.get("bill_name", it["name"])
                rd.text((0, 14), f"{i + 1}. {nm}", font=fs, fill=(235, 235, 235))
                pr = self.money(it["price"])
                rd.text((row.width - fs.getlength(pr), 14), pr, font=fs, fill=(255, 210, 60))
                self._rows.append(row)
        y0 = 560 + (1 - ease_out(t / 0.45)) * 900
        fr.alpha_composite(self._bill, (int((W - card_w) / 2), int(y0)))
        for i, row in enumerate(self._rows):
            a = ease_out((t - 0.5 - 0.22 * i) / 0.25)
            if a > 0:
                place(fr, row, W / 2, y0 + 190 + i * row_h + row_h / 2 - 10, alpha=a)
        kt = ease_out((t - 0.5) / (0.22 * n + 0.4))
        tot = text_sprite(self.money(self.total * kt), font(F_BOLD, 50), (255, 255, 255))
        place(fr, tot, (W - card_w) / 2 + card_w - 40 - tot.width / 2 + 30, y0 + 75)
        tstart = 0.6 + 0.22 * n
        if t > tstart:
            big = f"{self.approx} {self.money(self.total)}"
            sp = text_sprite(big, fit_font(big, F_IMPACT, 140, W - 80, 6), RED, stroke=6,
                             shadow=(6, 8, (60, 0, 0, 140)))
            sc = 1 + 0.8 * (1 - ease_out((t - tstart) / 0.3))
            place(fr, sp, W / 2, min(y0 + card_h + 120, 1640), scale=sc, angle=-3)

    def outro(self, fr, t, dur):
        oc = self.cfg["outro"]
        place(fr, self.hero_big, W / 2, 640 + 10 * math.sin(t * 2), scale=ease_out_back(t / 0.4))
        if not hasattr(self, "_cta"):
            lab = oc.get("cta", "COMMENT")
            f = font(F_IMPACT, 110)
            ts = text_sprite(lab, f, (255, 255, 255))
            badge = rounded_card(ts.width + 80, ts.height + 10, RED + (255,), radius=34)
            badge.alpha_composite(ts, (40, 5))
            bubble = emoji_sprite("💬", 120)
            self._cta = (drop_shadow(badge, 12, (0, 12), 110), bubble)
        badge, bubble = self._cta
        pulse = 1 + 0.05 * math.sin(t * 7)
        place(fr, badge, W / 2, 1120, scale=ease_out_back((t - 0.2) / 0.4) * pulse, angle=-4)
        place(fr, bubble, W / 2 + badge.width / 2 - 30, 1030, scale=ease_out_back((t - 0.5) / 0.4))
        if oc.get("text"):
            for i, line in enumerate(oc["text"].split("\n")):
                sp = text_sprite(line, fit_font(line, F_BOLD, 56, W - 120), INK)
                place(fr, sp, W / 2, 1330 + i * 80, alpha=ease_out((t - 0.6 - 0.15 * i) / 0.4))

    # ----- render
    def render(self, out_path: str):
        scenes = self.build_scenes()
        pad_after = float(self.cfg.get("pause", 0.35))
        timeline, audio_parts, sfx_events, cursor = [], [], [], 0.0
        sub_lines = []
        print(f"TTS ({self.voice.get('engine', 'kokoro')}) for {len(scenes)} scenes...")
        for kind, say, idx in scenes:
            lead = 0.15 if kind != "intro" else 0.05
            voice = tts.speak(say, self.voice)
            vdur = len(voice) / SR
            min_d = {"intro": 2.6, "item": 2.2, "total": 1.2 + 0.22 * len(self.items), "outro": 2.8}[kind]
            dur = max(min_d, lead + vdur + pad_after)
            audio_parts.append((cursor + lead, voice))
            if say:
                sub_lines.append((cursor + lead, cursor + lead + vdur, say))
            sfx_events.append((cursor, {"intro": sfx_whoosh, "item": sfx_pop,
                                        "total": sfx_whoosh, "outro": sfx_pop}[kind]()))
            if kind == "item":
                sfx_events.append((cursor + 0.45, sfx_pop()))
            if kind == "total":
                sfx_events.append((cursor + 0.6 + 0.22 * len(self.items), sfx_ching()))
            timeline.append((cursor, dur, kind, idx))
            cursor += dur
        total_dur = cursor
        n = int(total_dur * SR) + SR
        mix = np.zeros(n, dtype=np.float32)
        for start, a in audio_parts + sfx_events:
            s = int(start * SR)
            mix[s:s + len(a)] += a[: max(0, n - s)]
        music = self.cfg.get("music")
        if music:
            m, msr = sf.read(os.path.join(self.base, music), dtype="float32", always_2d=True)
            m = tts._resample(m.mean(1), msr)
            m = np.tile(m, int(n / len(m)) + 1)[:n] * float(self.cfg.get("music_volume", 0.12))
            mix += m
        peak = np.abs(mix).max() or 1
        mix = mix / max(peak, 1.0) * 0.95
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        wav = out_path.rsplit(".", 1)[0] + ".wav"
        sf.write(wav, mix, SR)
        write_srt(out_path.rsplit(".", 1)[0] + ".srt", sub_lines)

        n_frames = int(math.ceil(total_dur * FPS))
        print(f"Rendering {n_frames} frames ({total_dur:.1f}s) -> {out_path}")
        proc = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
             "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "20",
             "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
             out_path],
            stdin=subprocess.PIPE,
        )
        si = 0
        for f in range(n_frames):
            gt = f / FPS
            while si < len(timeline) - 1 and gt >= timeline[si + 1][0]:
                si += 1
            start, dur, kind, idx = timeline[si]
            t = gt - start
            fr = self.bg.copy()
            if kind == "intro":
                self.intro(fr, t, dur)
            elif kind == "item":
                self.item(fr, t, dur, idx)
            elif kind == "total":
                self.total_scene(fr, t, dur)
            else:
                self.outro(fr, t, dur)
            proc.stdin.write(fr.convert("RGB").tobytes())
            if f % 150 == 0:
                print(f"  frame {f}/{n_frames}", flush=True)
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError("ffmpeg failed")
        os.remove(wav)
        print("Done:", out_path)


def write_srt(path, lines):
    def ts(x):
        ms = int(round(x * 1000))
        return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"

    with open(path, "w", encoding="utf-8") as fh:
        for i, (a, b, text) in enumerate(lines, 1):
            fh.write(f"{i}\n{ts(a)} --> {ts(b)}\n{text}\n\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", help="JSON script file")
    ap.add_argument("-o", "--out", help="output .mp4 (default: output/<script name>.mp4)")
    ap.add_argument("--tts", choices=["kokoro", "edge", "none"], help="override the TTS engine")
    args = ap.parse_args()
    with open(args.script, encoding="utf-8") as fh:
        cfg = json.load(fh)
    name = os.path.splitext(os.path.basename(args.script))[0]
    out = args.out or os.path.join(HERE, "output", name + ".mp4")
    Explainer(cfg, os.path.dirname(os.path.abspath(args.script)), args.tts).render(out)
    up = cfg.get("upload")
    if up:
        with open(out.rsplit(".", 1)[0] + "_upload.txt", "w", encoding="utf-8") as fh:
            fh.write(f"TITLE:\n{up.get('title', '')}\n\nDESCRIPTION:\n{up.get('description', '')}\n\n"
                     f"HASHTAGS:\n{' '.join(up.get('hashtags', []))}\n")


if __name__ == "__main__":
    main()
