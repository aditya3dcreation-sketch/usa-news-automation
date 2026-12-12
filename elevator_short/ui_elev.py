"""Overlay for the elevator-brake Short. Reuses the shared pixel UI (font, panels, tag, steps, watermark)."""
import numpy as np
import scene  # noqa: F401  (puts quartz_short on sys.path)
import ui
from ui import (panel, draw_text, text_width, caption, speed_tag, step_label, watermark, WHITE, YELLOW, GREY, GREEN, REDC)
from engine import W

ui.STEP_WORD = {1: 'FAIL', 2: 'CATCH', 3: 'STOP'}


def elev_gauge(img, t):
    s = scene.sim_time(t)
    y, v, tau = scene.car_state(t, s)
    x0, y0, x1, y1 = 140, 392, 264, 458
    panel(img, x0, y0, x1, y1)
    failed = tau is not None and t < scene.T_RISE0
    draw_text(img, x0 + 8, y0 + 6, 'BRAKE:', 1, color=GREY, shadow=False)
    draw_text(img, x0 + 50, y0 + 6, 'FAILED' if failed else 'OK', 1, color=REDC if failed else GREEN, shadow=False)
    draw_text(img, x0 + 8, y0 + 18, 'CAR SPEED', 1, color=GREY, shadow=False)
    txt = '%.1f' % abs(v)
    tw = text_width(txt, 2)
    draw_text(img, x0 + 8, y0 + 28, txt, 2, color=YELLOW, shadow=False)
    draw_text(img, x0 + 12 + tw, y0 + 35, 'M/S', 1, color=YELLOW, shadow=False)
    if failed:
        draw_text(img, x0 + 8, y0 + 50, 'FAIL +%.2f S' % min(tau, scene.TAU_S + 0.1), 1, color=WHITE, shadow=False)


def title_card(img, age):
    x0, y0, x1, y1 = 4, 30, W - 4, 172
    if age < 0:
        return
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    for i, (s, col) in enumerate((('HOW DOES AN', WHITE), ('ELEVATOR', YELLOW), ('STOP A FALL?', WHITE))):
        if age < 0.1 * i:
            break
        tw = text_width(s, 3); draw_text(img, (W - tw) // 2, y, s, 3, color=col); y += 26
    if age > 0.4:
        img[y + 2:y + 4, 20:W - 20] = GREY; y += 10
        for s in ('GUESS HOW *FAST*', 'IT STOPS'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19


def final_card(img, age):
    x0, y0, x1, y1 = 4, 70, W - 4, 252
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    s = '%.1f SEC' % scene.TAU_S; sc = 5 if age > 0.1 else 4
    tw = text_width(s, sc); draw_text(img, (W - tw) // 2, y, s, sc, color=YELLOW); y += 7 * sc + 8
    if age > 0.35:
        for s in ('FROM *BRAKE FAIL* TO', 'A FULL STOP'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 1.0:
        img[y + 1:y + 3, 20:W - 20] = GREY; y += 9
        for s in ('IT MOVES JUST', '*%d CM* MORE' % round(scene.DIST_S * 100)):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 2.0:
        panel(img, x0, y1 + 4, x1, y1 + 38, bw=2)
        s = 'NEW MACHINE EVERY DAY'
        tw = text_width(s, 1); draw_text(img, (W - tw) // 2, y1 + 10, s, 1, color=GREY, shadow=False)
        s = '*FOLLOW* FOR MORE'
        tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y1 + 20, s, 2)


_T = scene.T_STEPS
CAPTIONS = [
    (0.0, scene.T_COLD, 'THE *BRAKE* FAILS. WHAT NOW?', None),
    (scene.T_TITLE, _T[0], "LET'S *SLOW DOWN*", None),
    (_T[0], _T[1], 'BRAKE FAILS: THE CAR *SPEEDS UP*', 1),
    (_T[1], _T[2], 'A *GOVERNOR* FEELS THE OVERSPEED', 1),
    (_T[2], _T[3], 'ITS ROPE PULLS *SAFETY WEDGES*', 2),
    (_T[3], _T[4], 'WEDGES *SQUEEZE* THE RAILS', 2),
    (_T[4], _T[5], 'THE CAR *STOPS*', 3),
    (_T[5], scene.T_UP, 'STUCK, BUT *SAFE*', 3),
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
    elev_gauge(img, t)
    watermark(img)   # @RPMPixels on every frame (CLAUDE.md rule) -- always last
    return img
