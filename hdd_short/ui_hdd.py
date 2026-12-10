"""Overlay for the hard-drive Short. Reuses the shared pixel UI (font, panels, tag, steps, watermark)."""
import math
import numpy as np
import scene  # noqa: F401  (puts quartz_short on sys.path)
import ui
from ui import (panel, draw_text, text_width, caption, speed_tag, step_label, watermark, WHITE, YELLOW, GREY, GREEN, REDC)
from engine import W

ui.STEP_WORD = {1: 'SPIN', 2: 'MOVE', 3: 'READ'}


def drive_gauge(img, kmh, spinning):
    x0, y0, x1, y1 = 170, 408, 264, 458
    panel(img, x0, y0, x1, y1)
    draw_text(img, x0 + 8, y0 + 6, '7,200 RPM', 1, color=GREY, shadow=False)
    draw_text(img, x0 + 8, y0 + 18, 'HEAD SPEED', 1, color=GREY, shadow=False)
    txt = str(int(round(kmh)))
    tw = text_width(txt, 2)
    draw_text(img, x0 + 8, y0 + 31, txt, 2, color=YELLOW, shadow=False)
    draw_text(img, x0 + 12 + tw, y0 + 38, 'KM/H', 1, color=YELLOW, shadow=False)


def title_card(img, age):
    x0, y0, x1, y1 = 4, 30, W - 4, 172
    if age < 0:
        return
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    for i, (s, col) in enumerate((('HOW DOES A', WHITE), ('HARD DRIVE', YELLOW), ('READ DATA?', WHITE))):
        if age < 0.1 * i:
            break
        tw = text_width(s, 3); draw_text(img, (W - tw) // 2, y, s, 3, color=col); y += 26
    if age > 0.4:
        img[y + 2:y + 4, 20:W - 20] = GREY; y += 10
        for s in ('GUESS THE *GAP* UNDER', 'THE HEAD'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19


def final_card(img, age):
    x0, y0, x1, y1 = 4, 70, W - 4, 252
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    s = '10 NM'; sc = 5 if age > 0.1 else 4
    tw = text_width(s, sc); draw_text(img, (W - tw) // 2, y, s, sc, color=YELLOW); y += 7 * sc + 8
    if age > 0.35:
        for s in ('OR LESS: THE *GAP*', 'UNDER THE HEAD'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 1.0:
        img[y + 1:y + 3, 20:W - 20] = GREY; y += 9
        for s in ('~7,000x THINNER', 'THAN A *HAIR*'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 2.0:
        panel(img, x0, y1 + 4, x1, y1 + 38, bw=2)
        s = 'NEW MACHINE EVERY DAY'
        tw = text_width(s, 1); draw_text(img, (W - tw) // 2, y1 + 10, s, 1, color=GREY, shadow=False)
        s = '*FOLLOW* FOR MORE'
        tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y1 + 20, s, 2)


def fly_diagram(img, t):
    """Side-view cutaway: slider above the moving disc, gap exaggerated."""
    x0, y0, x1, y1 = 14, 92, W - 14, 262
    panel(img, x0, y0, x1, y1, bw=2)
    STEEL = np.array([122, 135, 164], np.uint8); DSTEEL = np.array([44, 51, 72], np.uint8)
    RED = np.array([224, 64, 74], np.uint8); GOLD = np.array([232, 192, 64], np.uint8); AIRC = np.array([138, 176, 255], np.uint8)
    img[212:226, x0 + 6:x1 - 6] = STEEL                                  # the disc surface
    off = int(t * 40) % 16
    for xx in range(x0 + 6 - off, x1 - 6, 16):                           # marks slide by: the disc moves
        a, b = max(xx, x0 + 6), min(xx + 6, x1 - 6)
        if b > a:
            img[218:222, a:b] = DSTEEL
    for i, (xa, xb) in enumerate(((84, 176), (88, 180), (92, 184), (96, 188))):   # slider (wedge)
        img[176 + i * 3:179 + i * 3, xa:xb] = RED
    img[176:188, 170:188] = GOLD                                         # head element
    for k in range(14):                                                  # air dragged along by the disc
        xx = x0 + 10 + (k * 17 + int(t * 60)) % (x1 - x0 - 20)
        yy = 191 + (k * 5) % 18
        img[yy:yy + 2, xx:xx + 2] = AIRC
    img[188:212, 58:60] = WHITE                                          # gap marker
    img[188:191, 55:63] = WHITE; img[209:212, 55:63] = WHITE
    draw_text(img, 66, 193, '*GAP*', 2)
    draw_text(img, x0 + 10, y0 + 8, 'SIDE VIEW', 1, color=GREY, shadow=False)


_T = scene.T_STEPS
CAPTIONS = [
    (0.0, scene.T_COLD, 'HOW *CLOSE* DOES THE HEAD FLY?', None),
    (scene.T_TITLE, _T[0], "LET'S *SLOW DOWN*", None),
    (_T[0], _T[1], 'PLATTERS SPIN AT *7,200 RPM*', 1),
    (_T[1], _T[2], 'DATA = TINY *MAGNETS* ON THE DISC', 1),
    (_T[2], _T[3], 'AN ARM *SWINGS* THE HEAD OVER A TRACK', 2),
    (_T[3], _T[4], 'THE HEAD *FLIES* ON A CUSHION OF AIR', 2),
    (_T[4], _T[5], 'IT *READS* EACH MAGNET', 3),
    (_T[5], scene.T_UP, 'NORTH = *1*, SOUTH = *0*', 3),
]
T_CARD0, T_CARD1 = scene.CARD[0] + 0.3, scene.DUR - 1.7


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
    if scene.T_STEPS[3] <= t < scene.T_STEPS[4]:
        fly_diagram(img, t)
        s_ = 'GAP *NOT TO SCALE*'
        panel(img, 4, 392, 4 + text_width(s_, 1) + 12, 406, bw=1)
        draw_text(img, 10, 396, s_, 1)
    drive_gauge(img, scene.head_speed_kmh(t), v >= 0.1)
    watermark(img)   # @RPMPixels on every frame (CLAUDE.md rule) -- always last
    return img
