"""Overlay for the bicycle Short. Reuses the shared pixel UI."""
import numpy as np
import scene  # noqa: F401
import ui
from ui import (panel, draw_text, text_width, caption, step_label, watermark, WHITE, YELLOW, GREY, GREEN, REDC)
from engine import W

ui.STEP_WORD = {1: 'PEDAL', 2: 'GEARS', 3: 'WHEEL'}
T_REAL = scene.METERS_PER_TURN


def gauge(img, t):
    if t < scene.T_TITLE or t >= scene.CARD[1]:
        return
    p, w, m = scene.counted(t)
    x0, y0, x1, y1 = 140, 392, 264, 458
    panel(img, x0, y0, x1, y1)
    for row, (lab, val) in enumerate((('PEDAL TURNS', '%.1f' % p), ('WHEEL TURNS', '%.1f' % w))):
        draw_text(img, x0 + 8, y0 + 6 + 11 * row, lab, 1, color=GREY, shadow=False)
        draw_text(img, x1 - 8 - text_width(val, 1), y0 + 6 + 11 * row, val, 1, color=WHITE, shadow=False)
    mt = '%.1f M' % m
    draw_text(img, x1 - 8 - text_width(mt, 2), y0 + 34, mt, 2, color=YELLOW, shadow=False)
    draw_text(img, x0 + 8, y0 + 52, 'DISTANCE', 1, color=GREY, shadow=False)


def tag(img, t):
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
    for i, (s, col) in enumerate((('HOW FAR DOES', WHITE), ('1 PEDAL TURN', YELLOW), ('TAKE YOU?', WHITE))):
        if age < 0.1 * i:
            break
        sc = 3 if text_width(s, 3) <= W - 16 else 2
        tw = text_width(s, sc); draw_text(img, (W - tw) // 2, y, s, sc, color=col); y += 26
    if age > 0.4:
        img[y + 2:y + 4, 20:W - 20] = GREY; y += 10
        for s in ('GUESS THE', '*DISTANCE*'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19


def final_card(img, age):
    x0, y0, x1, y1 = 4, 70, W - 4, 252
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    s = '%.1f M' % T_REAL; sc = 7 if age > 0.1 else 5
    tw = text_width(s, sc); draw_text(img, (W - tw) // 2, y, s, sc, color=YELLOW); y += 7 * sc + 8
    if age > 0.35:
        for s in ('ONE *PEDAL* TURN =', '*%.1f METERS*' % T_REAL):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 1.0:
        img[y + 1:y + 3, 20:W - 20] = GREY; y += 9
        for s in ('GEAR RATIO', '*50 : 12* = %.1f : 1' % scene.RATIO):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 2.0:
        panel(img, x0, y1 + 4, x1, y1 + 38, bw=2)
        s = 'NEW MACHINE EVERY DAY'
        tw = text_width(s, 1); draw_text(img, (W - tw) // 2, y1 + 10, s, 1, color=GREY, shadow=False)
        s = '*FOLLOW* FOR MORE'
        tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y1 + 20, s, 2)


_T = scene.T_STEPS
CAPTIONS = [
    (0.0, scene.T_COLD, 'ONE *PEDAL* TURN. HOW FAR?', None),
    (scene.T_TITLE, _T[0], "LET'S *COUNT*", None),
    (_T[0], _T[1], 'ONE FULL TURN OF THE *PEDALS*', 1),
    (_T[1], _T[2], 'BIG GEAR: *50* TEETH. SMALL: *12*', 1),
    (_T[2], _T[3], 'THE SMALL GEAR TURNS *MUCH FASTER*', 2),
    (_T[3], _T[4], 'IT SPINS THE *WHEEL* WITH IT', 2),
    (_T[4], _T[5], '1 WHEEL TURN = *2.1 M*', 3),
    (_T[5], scene.T_UP, 'SO EACH PEDAL TURN GOES *FAR*', 3),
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
