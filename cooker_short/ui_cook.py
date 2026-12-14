"""Overlay for the pressure-cooker Short. Reuses the shared pixel UI."""
import numpy as np
import scene  # noqa: F401
import ui
from ui import (panel, draw_text, text_width, caption, step_label, watermark, WHITE, YELLOW, GREY, GREEN, REDC)
from engine import W

ui.STEP_WORD = {1: 'HEAT', 2: 'SEAL', 3: 'VENT'}
T_REAL = int(round(scene.boil_temp(scene.P_SET)))


def gauge(img, t):
    p = scene.pressure(t); T = scene.water_temp(t)
    x0, y0, x1, y1 = 140, 392, 264, 458
    panel(img, x0, y0, x1, y1)
    draw_text(img, x0 + 8, y0 + 6, 'PRESSURE', 1, color=GREY, shadow=False)
    ptxt = '%.1f PSI' % p
    draw_text(img, x1 - 8 - text_width(ptxt, 1), y0 + 6, ptxt, 1, color=WHITE, shadow=False)
    draw_text(img, x0 + 8, y0 + 18, 'WATER', 1, color=GREY, shadow=False)
    ttxt = '%d C' % round(T)
    draw_text(img, x1 - 8 - text_width(ttxt, 2), y0 + 30, ttxt, 2, color=YELLOW if p > 1 else WHITE, shadow=False)
    # bar: pressure
    bx0, bx1, by = x0 + 8, x1 - 8, y0 + 52
    img[by:by + 5, bx0:bx1] = (6, 7, 15)
    n = int((bx1 - bx0) * min(p / scene.P_SET, 1.0))
    img[by + 1:by + 4, bx0:bx0 + n] = GREEN if p < scene.P_SET - 0.05 else REDC


def tag(img, t):
    if not (scene.T1 <= t < scene.T_UP):
        return
    txt = 'TIME-LAPSE'
    w = text_width(txt, 1) + 14
    panel(img, 4, 6, 4 + w, 20, border=YELLOW, bw=1)
    if int(t * 4) % 2 == 0:
        img[11:15, 8:12] = YELLOW
    draw_text(img, 15, 10, txt, 1, color=YELLOW, shadow=False)


def title_card(img, age):
    x0, y0, x1, y1 = 4, 30, W - 4, 172
    if age < 0:
        return
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    for i, (s, col) in enumerate((('HOW DOES A', WHITE), ('PRESSURE', YELLOW), ('COOKER COOK?', WHITE))):
        if age < 0.1 * i:
            break
        sc = 3 if text_width(s, 3) <= W - 16 else 2
        tw = text_width(s, sc); draw_text(img, (W - tw) // 2, y, s, sc, color=col); y += 26
    if age > 0.4:
        img[y + 2:y + 4, 20:W - 20] = GREY; y += 10
        for s in ('GUESS THE', '*TEMPERATURE*'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19


def final_card(img, age):
    x0, y0, x1, y1 = 4, 70, W - 4, 252
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    s = '%d C' % T_REAL; sc = 7 if age > 0.1 else 5
    tw = text_width(s, sc); draw_text(img, (W - tw) // 2, y, s, sc, color=YELLOW); y += 7 * sc + 8
    if age > 0.35:
        for s in ('WATER BOILS AT', '*%d C*, NOT 100' % T_REAL):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 1.0:
        img[y + 1:y + 3, 20:W - 20] = GREY; y += 9
        for s in ('HOTTER WATER =', '*FASTER* COOKING'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 2.0:
        panel(img, x0, y1 + 4, x1, y1 + 38, bw=2)
        s = 'NEW MACHINE EVERY DAY'
        tw = text_width(s, 1); draw_text(img, (W - tw) // 2, y1 + 10, s, 1, color=GREY, shadow=False)
        s = '*FOLLOW* FOR MORE'
        tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y1 + 20, s, 2)


_T = scene.T_STEPS
CAPTIONS = [
    (0.0, scene.T_COLD, 'THE *WEIGHT* JIGGLES. WHY?', None),
    (scene.T_TITLE, _T[0], "LET'S *REWIND*", None),
    (_T[0], _T[1], 'HEAT BOILS THE *WATER*', 1),
    (_T[1], _T[2], 'THE *LID* TRAPS THE STEAM', 1),
    (_T[2], _T[3], '*PRESSURE* RAISES THE BOILING POINT', 2),
    (_T[3], _T[4], 'AT *15 PSI* THE WEIGHT LIFTS', 2),
    (_T[4], _T[5], 'STEAM ESCAPES, *HEAT STAYS*', 3),
    (_T[5], scene.T_UP, 'HOTTER WATER *COOKS FASTER*', 3),
]
T_CARD0, T_CARD1 = scene.CARD[0] + 0.2, scene.CARD[1]


def overlay(img, t, v):
    tag(img, t)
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
    gauge(img, t)
    watermark(img)   # @RPMPixels on every frame (CLAUDE.md rule) -- always last
    return img
