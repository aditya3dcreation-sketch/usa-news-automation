"""Overlay for the bicycle Short. Reuses the shared pixel UI."""
import numpy as np
import scene  # noqa: F401
import ui
from ui import (panel, draw_text, text_width, caption, step_label, watermark, WHITE, YELLOW, GREY, GREEN, REDC)
from engine import W

ui.STEP_WORD = {1: 'BREATHE', 2: 'BURN', 3: 'REPEAT'}
T_REAL = int(round(scene.SPARKS_PER_S))


def gauge(img, t):
    if t < scene.T_TITLE or t >= scene.CARD[1]:
        return
    ph = scene.phase(t)
    x0, y0, x1, y1 = 140, 392, 264, 458
    panel(img, x0, y0, x1, y1)
    draw_text(img, x0 + 8, y0 + 6, 'STROKE', 1, color=GREY, shadow=False)
    names = ('INTAKE', 'SQUEEZE', 'POWER', 'EXHAUST')
    k = int(ph // 180) % 4
    draw_text(img, x0 + 8, y0 + 20, names[k], 2, color=YELLOW if k == 2 else WHITE, shadow=False)
    for i in range(4):
        c = YELLOW if i == k else GREY
        img[y0 + 50:y0 + 56, x0 + 8 + 28 * i:x0 + 8 + 28 * i + 24] = c


def tag(img, t):
    if t < scene.T1 or t >= scene.T_UP:
        return
    if scene._T[4] <= t:
        txt = 'FAST-FORWARD'
    else:
        txt = 'SLOW-MO 1/%d' % scene.SLOWMO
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
    for i, (s, col) in enumerate((('HOW DOES A', WHITE), ('4-STROKE', YELLOW), ('ENGINE WORK?', WHITE))):
        if age < 0.1 * i:
            break
        sc = 3 if text_width(s, 3) <= W - 16 else 2
        tw = text_width(s, sc); draw_text(img, (W - tw) // 2, y, s, sc, color=col); y += 26
    if age > 0.4:
        img[y + 2:y + 4, 20:W - 20] = GREY; y += 10
        for s in ('GUESS THE', '*SPARK RATE*'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19


def final_card(img, age):
    x0, y0, x1, y1 = 4, 70, W - 4, 252
    panel(img, x0, y0, x1, y1, bw=3)
    y = y0 + 10
    s = '%d' % T_REAL; sc = 7 if age > 0.1 else 5
    tw = text_width(s, sc); draw_text(img, (W - tw) // 2, y, s, sc, color=YELLOW); y += 7 * sc + 8
    if age > 0.35:
        for s in ('*SPARKS* EVERY SECOND', 'IN JUST ONE CYLINDER'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 1.0:
        img[y + 1:y + 3, 20:W - 20] = GREY; y += 9
        for s in ('AT *6,000 RPM*: 1 BANG', 'EVERY *2 TURNS*'):
            tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y, s, 2); y += 19
    if age > 2.0:
        panel(img, x0, y1 + 4, x1, y1 + 38, bw=2)
        s = 'NEW MACHINE EVERY DAY'
        tw = text_width(s, 1); draw_text(img, (W - tw) // 2, y1 + 10, s, 1, color=GREY, shadow=False)
        s = '*FOLLOW* FOR MORE'
        tw = text_width(s, 2); draw_text(img, (W - tw) // 2, y1 + 20, s, 2)


_T = scene.T_STEPS
CAPTIONS = [
    (0.0, scene.T_COLD, 'ONE *BANG* PUSHES THE PISTON. HOW OFTEN?', None),
    (scene.T_TITLE, _T[0], "LET'S *SLOW DOWN*", None),
    (_T[0], _T[1], 'PISTON DOWN: *AIR + FUEL* ENTERS', 1),
    (_T[1], _T[2], 'PISTON UP: *SQUEEZES* IT 11 TO 1', 1),
    (_T[2], _T[3], 'SPARK! *HOT GAS* PUSHES THE PISTON', 2),
    (_T[3], _T[4], 'PISTON UP: *EXHAUST* LEAVES', 3),
    (_T[4], _T[5], 'THEN IT *REPEATS*, FASTER AND FASTER', 3),
    (_T[5], scene.T_UP, 'AND IT *NEVER STOPS*', 3),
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
