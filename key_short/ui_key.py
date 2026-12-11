"""Overlay for the keyboard-switch Short. Reuses the shared pixel UI (font, panels, tag, steps, watermark)."""
import numpy as np
import scene  # noqa: F401  (puts quartz_short on sys.path)
import ui
from ui import (panel, draw_text, text_width, caption, speed_tag, step_label, watermark, WHITE, YELLOW, GREY, GREEN, REDC)
from engine import W

ui.STEP_WORD = {1: 'PRESS', 2: 'TOUCH', 3: 'BACK'}


def key_gauge(img, tr):
    x0, y0, x1, y1 = 150, 396, 264, 458
    panel(img, x0, y0, x1, y1)
    draw_text(img, x0 + 8, y0 + 6, 'KEY TRAVEL', 1, color=GREY, shadow=False)
    txt = '%.1f' % tr
    tw = text_width(txt, 2)
    draw_text(img, x0 + 8, y0 + 16, txt, 2, color=YELLOW, shadow=False)
    draw_text(img, x0 + 12 + tw, y0 + 23, 'MM', 1, color=YELLOW, shadow=False)
    bx0, bx1 = x0 + 8, x1 - 8                                 # travel bar with the 2 mm actuation mark
    img[y0 + 33:y0 + 38, bx0:bx1] = np.array([44, 51, 72], np.uint8)
    fill = int((bx1 - bx0) * min(tr / scene.TRAVEL, 1.0))
    img[y0 + 33:y0 + 38, bx0:bx0 + fill] = YELLOW
    mx = bx0 + int((bx1 - bx0) * scene.ACT / scene.TRAVEL)
    img[y0 + 30:y0 + 41, mx:mx + 1] = WHITE
    on = scene.closed(tr)
    draw_text(img, x0 + 8, y0 + 45, 'CIRCUIT:', 1, color=GREY, shadow=False)
    draw_text(img, x0 + 56, y0 + 45, 'CLOSED' if on else 'OPEN', 1, color=GREEN if on else REDC, shadow=False)


def title_card(img, age):
    x0, y0, x1, y1 = 4, 30, W - 4, 172
    if age < 0:
        return
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    for i, (s, col) in enumerate((('HOW DOES A', WHITE), ('KEYBOARD', YELLOW), ('KEY WORK?', WHITE))):
        if age < 0.1 * i:
            break
        tw = text_width(s, 3); draw_text(img, (W - tw) // 2, y, s, 3, color=col); y += 26
    if age > 0.4:
        img[y + 2:y + 4, 20:W - 20] = GREY; y += 10
        for s in ('GUESS HOW MANY', '*PRESSES* IT LASTS'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19


def final_card(img, age):
    x0, y0, x1, y1 = 4, 70, W - 4, 252
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    s = '50 MILLION'; sc = 4 if age > 0.1 else 3
    tw = text_width(s, sc); draw_text(img, (W - tw) // 2, y, s, sc, color=YELLOW); y += 7 * sc + 8
    if age > 0.35:
        for s in ('*PRESSES*, THE RATED', 'LIFE OF ONE KEY'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 1.0:
        img[y + 1:y + 3, 20:W - 20] = GREY; y += 9
        for s in ('10 A SECOND =', '*58 DAYS* NON-STOP'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 2.0:
        panel(img, x0, y1 + 4, x1, y1 + 38, bw=2)
        s = 'NEW MACHINE EVERY DAY'
        tw = text_width(s, 1); draw_text(img, (W - tw) // 2, y1 + 10, s, 1, color=GREY, shadow=False)
        s = '*FOLLOW* FOR MORE'
        tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y1 + 20, s, 2)


_T = scene.T_STEPS
CAPTIONS = [
    (0.0, scene.T_COLD, 'HOW MANY *PRESSES* CAN ONE KEY TAKE?', None),
    (scene.T_TITLE, _T[0], "LET'S *SLOW DOWN*", None),
    (_T[0], _T[1], 'A *SPRING* HOLDS THE KEY UP', 1),
    (_T[1], _T[2], 'PRESS: THE *STEM* SINKS', 1),
    (_T[2], _T[3], 'AT *2 MM* TWO METAL LEAVES TOUCH', 2),
    (_T[3], _T[4], 'IT *BOTTOMS OUT* HERE', 2),
    (_T[4], _T[5], 'LET GO: THE SPRING *PUSHES* BACK', 3),
    (_T[5], scene.T_UP, 'LEAVES *SPRING APART*', 3),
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
    key_gauge(img, scene.travel(t, scene.sim_time(t)))
    watermark(img)   # @RPMPixels on every frame (CLAUDE.md rule) -- always last
    return img
