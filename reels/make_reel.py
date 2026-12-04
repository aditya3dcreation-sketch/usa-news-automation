"""Render a vertical (1080x1920) text-animated Reel from a JSON script.

Usage: python3 reels/make_reel.py reels/scripts/ssa_earnings_check.json out.mp4
Requires: Pillow, ffmpeg on PATH.
"""
import json
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BG_TOP, BG_BOTTOM = (10, 22, 48), (22, 48, 96)
WHITE, YELLOW, MUTED = (255, 255, 255), (255, 204, 0), (170, 185, 210)
FONT_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_REG = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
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


def background():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOTTOM)))
    return img


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def render_slide(base, slide, local_t, brand, progress):
    img = base.copy()
    d = ImageDraw.Draw(img, "RGBA")

    # Brand bar
    d.text((W // 2, 150), brand.upper(), font=font(FONT_BOLD, 44), fill=YELLOW, anchor="mm")
    d.line([(W // 2 - 120, 195), (W // 2 + 120, 195)], fill=YELLOW, width=4)

    # Optional small label (e.g. "STEP 1")
    a = ease(local_t / 0.35)
    shift = int((1 - a) * 80)
    alpha = int(255 * a)
    y = 760
    if slide.get("label"):
        lf = font(FONT_BOLD, 54)
        tw = d.textlength(slide["label"], font=lf)
        d.rounded_rectangle([(W - tw) / 2 - 30, y - 50 + shift, (W + tw) / 2 + 30, y + 40 + shift],
                            radius=20, fill=YELLOW + (alpha,))
        d.text((W // 2, y - 5 + shift), slide["label"], font=lf, fill=(10, 22, 48, alpha), anchor="mm")
        y += 140

    # Main text, highlight words wrapped in *asterisks*
    size = slide.get("size", 84)
    mf = font(FONT_BOLD, size)
    lines = wrap(d, slide["text"].replace("*", ""), mf, W - 160)
    highlights, on = set(), False
    for w in slide["text"].split():
        if w.startswith("*"):
            on = True
        if on:
            highlights.add(w.strip("*.,!?:").lower())
        if w.rstrip(".,!?:").endswith("*"):
            on = False
    line_h = int(size * 1.3)
    for i, line in enumerate(lines):
        la = ease((local_t - 0.08 * i) / 0.35)
        ly = y + i * line_h + int((1 - la) * 60)
        x = (W - d.textlength(line, font=mf)) / 2
        for word in line.split():
            color = YELLOW if word.strip(".,!?:").lower() in highlights else WHITE
            d.text((x, ly), word, font=mf, fill=color + (int(255 * la),))
            x += d.textlength(word + " ", font=mf)

    if slide.get("sub"):
        sa = ease((local_t - 0.3) / 0.4)
        sf = font(FONT_REG, 46)
        sy = y + len(lines) * line_h + 50
        for j, sl in enumerate(wrap(d, slide["sub"], sf, W - 200)):
            d.text((W // 2, sy + j * 62), sl, font=sf, fill=MUTED + (int(255 * sa),), anchor="mm")

    # Progress bar
    d.rectangle([0, H - 14, W, H], fill=(255, 255, 255, 40))
    d.rectangle([0, H - 14, int(W * progress), H], fill=YELLOW)
    return img


def main(script_path, out_path):
    spec = json.load(open(script_path))
    base = background()
    total = sum(s["seconds"] for s in spec["slides"])
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
         "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20",
         "-c:a", "aac", "-movflags", "+faststart", out_path],
        stdin=subprocess.PIPE)
    elapsed = 0.0
    for slide in spec["slides"]:
        n = int(slide["seconds"] * FPS)
        for f in range(n):
            t = f / FPS
            frame = render_slide(base, slide, t, spec["brand"], (elapsed + t) / total)
            ff.stdin.write(frame.tobytes())
        elapsed += slide["seconds"]
    ff.stdin.close()
    ff.wait()


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
