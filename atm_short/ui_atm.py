"""Overlay for the F1 engine Short. Reuses the shared pixel UI (font, panels, tag, steps, watermark)."""
import math
import numpy as np
import scene  # noqa: F401  (puts quartz_short on sys.path)
import ui
from ui import (panel, draw_text, text_width, caption, speed_tag, step_label, watermark, fmt_int,
                WHITE, YELLOW, GREY, REDC, GREEN)
from engine import W, hexrgb

ui.STEP_WORD = {1: 'PICK', 2: 'CHECK', 3: 'GIVE'}


def sensor_gauge(img, thick, verdict, t):
    x0, y0, x1, y1 = 170, 396, 264, 458
    panel(img, x0, y0, x1, y1)
    draw_text(img, x0 + 8, y0 + 6, 'THICKNESS', 1, color=GREY, shadow=False)
    if thick is None:
        draw_text(img, x1 - 8 - text_width('-.-- MM', 2), y0 + 22, '-.-- MM', 2, color=GREY, shadow=False)
        return
    bad = verdict == 'DOUBLE'
    col = REDC if bad else GREEN
    txt = f'{thick:.2f} MM'
    draw_text(img, x1 - 8 - text_width(txt, 2), y0 + 22, txt, 2, color=col, shadow=False)
    if (not bad) or int(t * 6) % 2 == 0:
        v = 'DOUBLE NOTE!' if bad else 'ONE NOTE: OK'
        draw_text(img, x1 - 8 - text_width(v, 1), y0 + 44, v, 1, color=col, shadow=False)


def title_card(img, age):
    x0, y0, x1, y1 = 4, 30, W - 4, 172
    if age < 0:
        return
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    for i, (s, col) in enumerate((('HOW DOES AN', WHITE), ('ATM DISPENSE', YELLOW), ('CASH?', WHITE))):
        if age < 0.1 * i:
            break
        tw = text_width(s, 3 if i != 1 else 3); draw_text(img, (W - tw) // 2, y, s, 3, color=col); y += 26
    if age > 0.4:
        img[y + 2:y + 4, 20:W - 20] = GREY; y += 10
        for s in ('GUESS HOW THIN THE', '*DIFFERENCE* IS'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19


def final_card(img, age):
    x0, y0, x1, y1 = 4, 84, W - 4, 250
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    s = '0.1 MM'; sc = 6 if age > 0.1 else 5
    tw = text_width(s, sc); draw_text(img, (W - tw) // 2, y, s, sc, color=YELLOW); y += 7 * sc + 8
    if age > 0.35:
        for s in ('IS HOW IT SPOTS', '*2 NOTES* STUCK'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 1.0:
        img[y + 1:y + 3, 20:W - 20] = GREY; y += 9
        for s in ('ONE NOTE: 0.11 MM', 'ABOUT ONE *HAIR* WIDE'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19


_T = scene.T_STEPS
CAPTIONS = [
    (0.0, scene.T_COLD, 'HOW DOES AN ATM SPOT *2 NOTES*?', None),
    (scene.T_RAMP, _T[0], "LET'S *SLOW DOWN*", None),
    (_T[0], _T[1], 'A ROLLER PEELS OFF THE *TOP NOTE*', 1),
    (_T[1], _T[2], 'A SEPARATOR HOLDS BACK THE *2ND*', 1),
    (_T[2], _T[3], 'A SENSOR *MEASURES* THICKNESS', 2),
    (_T[3], _T[4], '2 NOTES STUCK? *REJECT BIN*', 2),
    (_T[4], _T[5], 'TRY AGAIN: ONE NOTE = *OK*', 2),
    (_T[5], _T[6] + 1.0, 'SHUTTER OPENS: *CASH OUT*', 3),
]
T_CARD0, T_CARD1 = scene.T_CARD0, scene.DUR - 1.6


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
    th, verdict = scene.sensor_state(scene.sim_time(t))
    sensor_gauge(img, th, verdict, t)
    watermark(img)   # @RPMPixels on every frame (CLAUDE.md rule) -- always last
    return img
