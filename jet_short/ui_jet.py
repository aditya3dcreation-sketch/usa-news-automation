"""Overlay for the F1 engine Short. Reuses the shared pixel UI (font, panels, tag, steps, watermark)."""
import math
import numpy as np
import scene  # noqa: F401  (puts quartz_short on sys.path)
import ui
from ui import (panel, draw_text, text_width, caption, speed_tag, step_label, watermark, fmt_int,
                WHITE, YELLOW, GREY, REDC)
from engine import W, hexrgb

ui.STEP_WORD = {1: 'AIR', 2: 'FIRE', 3: 'EXIT'}


TEMP_KEYS = None


def gas_temp(t):
    """Temperature of the gas at the part of the engine on screen (deg C), smoothly interpolated."""
    T = scene.T_STEPS
    keys = [(0.0, 1600), (scene.T_TITLE, 1600), (T[0] - 0.3, 15), (T[0] + 0.9, 20), (T[1] + 1.2, 600), (T[2] + 1.0, 1600),
            (T[3] + 1.2, 1100), (T[4] + 1.2, 650), (T[5] - 0.2, 1600), (T[6], 1600), (scene.T_END_RAMP, 1600)]
    xs = [k[0] for k in keys]; ys = [k[1] for k in keys]
    return float(np.interp(t, xs, ys))


def temp_gauge(img, temp):
    x0, y0, x1, y1 = 170, 384, 264, 458
    panel(img, x0, y0, x1, y1)
    draw_text(img, x0 + 8, y0 + 6, 'GAS TEMP', 1, color=GREY, shadow=False)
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
    for k in range(5):   # 0 .. 2000 C, linear
        a = math.pi * (1 - k / 4)
        for rr in range(R - 8, R - 4):
            img[int(round(cy - rr * math.sin(a))), int(round(cx + rr * math.cos(a)))] = WHITE
    lv = min(max(temp / 2000.0, 0), 1)
    a = math.pi * (1 - lv)
    for rr in np.linspace(0, R - 6, 40):
        px = int(round(cx + rr * math.cos(a))); py = int(round(cy - rr * math.sin(a)))
        img[py:py + 2, px:px + 2] = WHITE
    img[cy - 2:cy + 2, cx - 2:cx + 2] = REDC
    txt = fmt_int(int(round(temp / 5.0) * 5)) + ' C'
    tw = text_width(txt, 1)
    draw_text(img, cx - tw // 2, cy + 6, txt, 1, color=YELLOW, shadow=False)


def title_card(img, age):
    x0, y0, x1, y1 = 4, 30, W - 4, 172
    if age < 0:
        return
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    for i, (s, col) in enumerate((('HOW DOES A', WHITE), ('JET ENGINE', YELLOW), ('WORK?', WHITE))):
        if age < 0.1 * i:
            break
        tw = text_width(s, 3); draw_text(img, (W - tw) // 2, y, s, 3, color=col); y += 26
    if age > 0.4:
        img[y + 2:y + 4, 20:W - 20] = GREY; y += 10
        for s in ('GUESS WHY IT', "*DOESN'T MELT*"):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19


def final_card(img, age):
    x0, y0, x1, y1 = 4, 84, W - 4, 252
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    s = '1,600 C'; sc = 5 if age > 0.1 else 4
    tw = text_width(s, sc); draw_text(img, (W - tw) // 2, y, s, sc, color=YELLOW); y += 7 * sc + 8
    if age > 0.35:
        for s in ('GAS IS *HOTTER* THAN', 'THE METAL *MELTS*'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 1.0:
        img[y + 1:y + 3, 20:W - 20] = GREY; y += 9
        for s in ('COOL AIR *FILM*', 'KEEPS BLADES ALIVE'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19


_T = scene.T_STEPS
CAPTIONS = [
    (0.0, scene.T_COLD, 'THIS FLAME IS *HOTTER* THAN THE METAL', None),
    (scene.T_RAMP, _T[0], "LET'S *SLOW DOWN*", None),
    (_T[0], _T[1], 'A GIANT *FAN* SUCKS IN AIR', 1),
    (_T[1], _T[2], 'AIR IS *SQUEEZED* UP TO 40x', 1),
    (_T[2], _T[3], 'FUEL *BURNS* IN THE AIR', 2),
    (_T[3], _T[4], 'HOT GAS SPINS THE *TURBINE*', 2),
    (_T[4], _T[5], 'GAS BLASTS OUT = *THRUST*', 3),
    (_T[5], _T[6], 'BUT THE BLADES *DONT MELT*...', None),
    (_T[6], _T[6] + 2.4, 'BACK TO *REAL SPEED*', None),
]
T_CARD0, T_CARD1 = scene.T_UP + 1.0, scene.T_END_RAMP - 0.3


def overlay(img, t, v):
    speed_tag(img, v, t)
    if scene.T_COLD <= t < scene.T_TITLE:
        title_card(img, t - scene.T_COLD)
    for t0, t1, cap, step in CAPTIONS:
        if t0 <= t < t1:
            caption(img, cap, t - t0)
            if step:
                first = min(c[0] for c in CAPTIONS if c[3] == step)
                step_label(img, step, t - first)
    if T_CARD0 <= t < T_CARD1:
        final_card(img, t - T_CARD0)
    temp_gauge(img, gas_temp(t))
    watermark(img)   # @RPMPixels on every frame (CLAUDE.md rule) -- always last
    return img
