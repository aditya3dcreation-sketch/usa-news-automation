"""Overlay for the hydraulic-jack Short. Reuses the shared pixel UI (font, panels, tag, steps, watermark)."""
import numpy as np
import scene  # noqa: F401  (puts quartz_short on sys.path)
import ui
from ui import (panel, draw_text, text_width, caption, speed_tag, step_label, watermark, WHITE, YELLOW, GREY, GREEN, REDC)
from engine import W

ui.STEP_WORD = {1: 'PUMP', 2: 'HOLD', 3: 'SCALE'}
R = int(round(scene.RATIO))


def jack_gauge(img, t):
    s = scene.sim_time(t)
    q, pb, done, p, flow = scene.state(t, s)
    x0, y0, x1, y1 = 140, 392, 264, 458
    panel(img, x0, y0, x1, y1)
    draw_text(img, x0 + 8, y0 + 6, 'PUSHES:', 1, color=GREY, shadow=False)
    push = scene.PUSH_KG if flow == 'down' else 0
    draw_text(img, x0 + 56, y0 + 6, '%d KG' % push, 1, color=WHITE if push else GREY, shadow=False)
    draw_text(img, x0 + 8, y0 + 18, 'HOLDS:', 1, color=GREY, shadow=False)
    draw_text(img, x0 + 56, y0 + 18, '%d KG' % scene.LIFT_KG, 1, color=YELLOW, shadow=False)
    draw_text(img, x0 + 8, y0 + 30, 'STROKES', 1, color=GREY, shadow=False)
    txt = str(int(done))
    draw_text(img, x1 - 8 - text_width(txt, 2), y0 + 38, txt, 2, color=YELLOW, shadow=False)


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
    for i, (s, col) in enumerate((('HOW DOES A', WHITE), ('HYDRAULIC', YELLOW), ('JACK WORK?', WHITE))):
        if age < 0.1 * i:
            break
        tw = text_width(s, 3); draw_text(img, (W - tw) // 2, y, s, 3, color=col); y += 26
    if age > 0.4:
        img[y + 2:y + 4, 20:W - 20] = GREY; y += 10
        for s in ('GUESS THE *FORCE*', 'BOOST'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19


def final_card(img, age):
    x0, y0, x1, y1 = 4, 70, W - 4, 252
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    s = '%dx' % R; sc = 7 if age > 0.1 else 5
    tw = text_width(s, sc); draw_text(img, (W - tw) // 2, y, s, sc, color=YELLOW); y += 7 * sc + 8
    if age > 0.35:
        for s in ('PUSH *%d KG*, LIFT' % scene.PUSH_KG, '*%d KG*' % scene.LIFT_KG):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 1.0:
        img[y + 1:y + 3, 20:W - 20] = GREY; y += 9
        for s in ('DIAMETER *4x* =', 'AREA *%dx*' % R):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 2.0:
        panel(img, x0, y1 + 4, x1, y1 + 38, bw=2)
        s = 'NEW MACHINE EVERY DAY'
        tw = text_width(s, 1); draw_text(img, (W - tw) // 2, y1 + 10, s, 1, color=GREY, shadow=False)
        s = '*FOLLOW* FOR MORE'
        tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y1 + 20, s, 2)


_T = scene.T_STEPS
CAPTIONS = [
    (0.0, scene.T_COLD, 'A *SMALL* PUSH LIFTS A *BIG* LOAD. HOW?', None),
    (scene.T_TITLE, _T[0], "LET'S *SLOW DOWN*", None),
    (_T[0], _T[1], 'PUSH DOWN: OIL FLOWS *RIGHT*', 1),
    (_T[1], _T[2], 'PULL UP: A *VALVE* TRAPS THE LOAD', 1),
    (_T[2], _T[3], 'PUSH AGAIN: THE LOAD *CREEPS UP*', 2),
    (_T[3], _T[4], 'PULL UP: *FRESH OIL* FROM THE TANK', 2),
    (_T[4], _T[5], 'PISTON *4x* WIDER = *%dx* AREA' % R, 3),
    (_T[5], scene.T_UP, 'SO THE *FORCE* IS %dx BIGGER' % R, 3),
    (scene.T_UP, scene.T_FF_END, 'KEEP *PUMPING*...', None),
]
T_CARD0, T_CARD1 = scene.CARD[0] + 0.2, scene.CARD[1]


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
    jack_gauge(img, t)
    watermark(img)   # @RPMPixels on every frame (CLAUDE.md rule) -- always last
    return img
