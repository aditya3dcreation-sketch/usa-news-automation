"""Overlay for the F1 engine Short. Reuses the shared pixel UI (font, panels, tag, steps, watermark)."""
import math
import numpy as np
import scene  # noqa: F401  (puts quartz_short on sys.path)
import ui
from ui import (panel, draw_text, text_width, caption, speed_tag, step_label, watermark, fmt_int,
                WHITE, YELLOW, GREY, REDC)
from engine import W, hexrgb

ui.STEP_WORD = {1: 'POWER', 2: 'LOCK', 3: 'BEAT'}


def tick_counter(img, ticks):
    x0, y0, x1, y1 = 170, 408, 264, 458
    panel(img, x0, y0, x1, y1)
    draw_text(img, x0 + 8, y0 + 6, 'TICKS SO FAR', 1, color=GREY, shadow=False)
    txt = fmt_int(int(ticks))
    sc = 2 if len(txt) <= 7 else 1
    tw = text_width(txt, sc)
    draw_text(img, x1 - 8 - tw, y0 + 22, txt, sc, color=YELLOW, shadow=False)


def fast_tag(img, v, t):
    if v <= 1.5:
        speed_tag(img, v, t)
        return
    txt = 'FAST-FORWARD'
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
    for i, (s, col) in enumerate((('HOW DOES A', WHITE), ('WATCH TICK?', YELLOW))):
        if age < 0.1 * i:
            break
        tw = text_width(s, 3); draw_text(img, (W - tw) // 2, y, s, 3, color=col); y += 26
    if age > 0.4:
        img[y + 2:y + 4, 20:W - 20] = GREY; y += 10
        for s in ('GUESS HOW MANY', '*TICKS* A DAY'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19


def final_card(img, age):
    x0, y0, x1, y1 = 4, 84, W - 4, 250
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    s = '691,200'; sc = 5 if age > 0.1 else 4
    tw = text_width(s, sc); draw_text(img, (W - tw) // 2, y, s, sc, color=YELLOW); y += 7 * sc + 8
    if age > 0.35:
        for s in ('*TICKS* EVERY DAY', 'AT 8 A SECOND'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 1.0:
        img[y + 1:y + 3, 20:W - 20] = GREY; y += 9
        for s in ('NO BATTERY,', 'JUST A *SPRING*'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19


_T = scene.T_STEPS
CAPTIONS = [
    (0.0, scene.T_COLD, 'HOW MANY TIMES DOES IT *TICK* A DAY?', None),
    (scene.T_RAMP, _T[0], "LET'S *SLOW DOWN*", None),
    (_T[0], _T[1], 'A COILED *SPRING* STORES ENERGY', 1),
    (_T[1], _T[2], 'GEARS PASS IT ON, *SLOWER*', 1),
    (_T[2], _T[3], 'THE ESCAPE WHEEL WANTS TO *SPIN*', 2),
    (_T[3], _T[4], 'BUT A *FORK* HOLDS IT BACK', 2),
    (_T[4], _T[5], 'THE *BALANCE* SWINGS 4x A SECOND', 3),
    (_T[5], _T[6], 'EACH SWING LETS ONE *TOOTH* GO', 3),
    (_T[6], scene.T_FF_END, 'NOW *FAST-FORWARD* ONE DAY', None),
]
T_CARD0, T_CARD1 = scene.T_FF_END + 0.2, scene.DUR - 1.7


def overlay(img, t, v):
    fast_tag(img, v, t)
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
    ticks = min(scene.BPS * scene.sim_time(t), scene.TICKS_DAY)
    tick_counter(img, ticks)
    watermark(img)   # @RPMPixels on every frame (CLAUDE.md rule) -- always last
    return img
