"""Overlay for the dentist-drill Short. Reuses the shared pixel UI (font, panels, tag, steps, watermark)."""
import math
import numpy as np
import scene  # noqa: F401  (puts quartz_short on sys.path)
import ui
from ui import (panel, draw_text, text_width, caption, speed_tag, step_label, watermark, fmt_int,
                WHITE, YELLOW, GREY, REDC)
from engine import W, hexrgb

ui.STEP_WORD = {1: 'AIR', 2: 'SPIN', 3: 'CUT'}


def rpm_gauge(img, rpm):
    x0, y0, x1, y1 = 170, 384, 264, 458
    panel(img, x0, y0, x1, y1)
    draw_text(img, x0 + 8, y0 + 6, 'RPM', 1, color=GREY, shadow=False)
    cx, cy, R = (x0 + x1) // 2, y0 + 50, 30
    yy, xx = np.mgrid[y0 + 14:cy + 1, x0 + 4:x1 - 4]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    ang = np.arctan2(cy - yy, xx - cx)
    zone = np.clip(1 - ang / math.pi, 0, 1)
    ring = (d >= R - 4) & (d < R) & (yy <= cy)
    cols = np.where((zone < 0.4)[..., None], np.array(hexrgb('#5cff7a'), np.uint8),
                    np.where((zone < 0.75)[..., None], np.array(hexrgb('#ffd23f'), np.uint8), np.array(hexrgb('#ff4a5a'), np.uint8)))
    sub = img[y0 + 14:cy + 1, x0 + 4:x1 - 4]
    sub[ring] = cols[ring]
    for dec in range(7):   # 1 .. 1,000,000 RPM, log scale
        a = math.pi * (1 - dec / 6)
        for rr in range(R - 8, R - 4):
            img[int(round(cy - rr * math.sin(a))), int(round(cx + rr * math.cos(a)))] = WHITE
    lv = min(max(math.log10(max(rpm, 1)) / 6.0, 0), 1)
    a = math.pi * (1 - lv)
    for rr in np.linspace(0, R - 6, 40):
        px = int(round(cx + rr * math.cos(a))); py = int(round(cy - rr * math.sin(a)))
        img[py:py + 2, px:px + 2] = WHITE
    img[cy - 2:cy + 2, cx - 2:cx + 2] = REDC
    txt = fmt_int(int(round(rpm))) if rpm >= 10 else f'{rpm:.1f}'
    tw = text_width(txt, 1)
    draw_text(img, cx - tw // 2, cy + 6, txt, 1, color=YELLOW, shadow=False)


def title_card(img, age):
    x0, y0, x1, y1 = 4, 30, W - 4, 172
    if age < 0:
        return
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    for i, (s, col) in enumerate((('HOW DOES A', WHITE), ('DENTIST DRILL', YELLOW), ('WORK?', WHITE))):
        if age < 0.12 * i:
            break
        tw = text_width(s, 3); draw_text(img, (W - tw) // 2, y, s, 3, color=col); y += 26
    if age > 0.6:
        img[y + 2:y + 4, 20:W - 20] = GREY; y += 10
        for s in ('IT SPINS UP TO', '*400,000 RPM*'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19


def final_card(img, age):
    x0, y0, x1, y1 = 4, 84, W - 4, 222
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    s = '400,000'; sc = 5 if age > 0.1 else 4
    tw = text_width(s, sc); draw_text(img, (W - tw) // 2, y, s, sc, color=YELLOW); y += 7 * 5 + 8
    if age > 0.35:
        s = '6,667 SPINS A SECOND'
        tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 20
    if age > 1.1:
        img[y + 1:y + 3, 20:W - 20] = GREY; y += 9
        for s in ('BLADE TIPS OUTRUN', 'AN *F1 CAR*!'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19


CAPTIONS = [
    (3.5, 7.0, "LET'S *SLOW DOWN* TIME...", None),
    (7.0, 10.5, 'COMPRESSED *AIR* RUSHES IN', 1),
    (10.5, 14.0, 'AIR HITS A TINY *TURBINE*', 2),
    (14.0, 17.5, '12 BLADES SPIN ON *BALL BEARINGS*', 2),
    (17.5, 21.0, 'THE *BUR* SPINS WITH IT', 3),
    (21.0, 25.0, '*WATER* SPRAY KEEPS IT COOL', 3),
    (25.0, 30.0, 'BACK TO *REAL SPEED*', None),
]


def overlay(img, t, v):
    speed_tag(img, v, t)
    if t < 3.5:
        title_card(img, t - 0.1)
    for t0, t1, cap, step in CAPTIONS:
        if t0 <= t < t1:
            caption(img, cap, t - t0)
            if step:
                first = min(c[0] for c in CAPTIONS if c[3] == step)
                step_label(img, step, t - first)
    if t >= 25.8:
        final_card(img, t - 25.8)
    rpm_gauge(img, scene.RPM * v)
    watermark(img)   # @RPMPixels on every frame (CLAUDE.md rule) -- always last
    return img
