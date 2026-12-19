"""Zuba Stories Ep 4 - Zuba Washes Her Hands (our own story).
Zuba jumps in a mud puddle (SPLAT!), then goes for a banana snack - WAIT!
Close-up of her muddy hands: silly little germs pop up and dance ("Hee hee! We're germs!").
Water - the germs hold on ("Eek!"). Soap - scrub, scrub, scrub! Germs get caught in soap
bubbles and POP, one by one (counted 1-6 in Kinyarwanda). One cheeky germ hides between
the fingers - scrub between fingers - POP! Rinse - squeaky clean. Zuba eats her banana and
the peel goes in the bin. Lesson: wash your hands before you eat."""
import math, subprocess, sys, os
import numpy as np
import cairocffi as cairo
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as M
from common import W, H, FPS, INK, ORANGE, NUMS, clamp, pop, ease_in_out, banana
import ep01_last_banana as E1
from ep01_last_banana import zuba, star, burst, keys, lerp, peel, bin_

def draw_text(c, txt, cx, cy, size, scale=1.0, alpha=1.0, maxw=1010, **kw):
    """common.draw_text, shrunk to fit the 1080 px width"""
    w = M.text_surface(txt, size, **kw)[1]
    M.draw_text(c, txt, cx, cy, size, scale=scale * min(1.0, maxw / w), alpha=alpha, **kw)

# ---------------- timeline ----------------
TOTAL = 47.0
CLOSE_T = 11.25      # cut to close-up of hands
OUT_T = 34.8         # back outside
SPLAT_T = 5.4
WATER1 = (16.5, 20.0)
SOAP_T = 20.0
SCRUB_T = 22.5
CHEEKY_T = 28.6
FINGERS_T = 30.2
RINSE = (32.2, 34.4)
CLEAN_T = 33.6
GERM_IN = [11.8 + i * 0.45 for i in range(6)]
CATCH = [22.8, 23.9, 25.0, 26.1, 27.2, 31.0]
POPT = [c + 0.9 for c in CATCH]
EAT_T = 38.0
THROW_T = 40.6
END_T = 41.2

FY = E1.FY
PUDDLE = (440, 1548, 175, 40)
ZX_START, ZX_PUD, ZX_TABLE = 200, 440, 640
STOOL_X = 820
BIN_X = 990
MUD = (0.48, 0.30, 0.15)

# ---------------- outdoor props ----------------
def puddle(c, t):
    cx, cy, rx, ry = PUDDLE
    c.save(); c.translate(cx, cy); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*MUD); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.save(); c.translate(cx - 20, cy - 4); c.scale(rx * 0.7, ry * 0.55); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.58, 0.38, 0.2); c.fill()
    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
    d = 6 * math.sin(t * 2)
    c.move_to(cx - 90 + d, cy - 8); c.line_to(cx - 40 + d, cy - 8); c.stroke()
    c.move_to(cx + 40 - d, cy + 10); c.line_to(cx + 80 - d, cy + 10); c.stroke()

def stool(c):
    x = STOOL_X
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for lx in (x - 60, x + 60):
        c.move_to(lx, 1410); c.line_to(lx + (lx - x) * 0.15, 1545)
        c.set_source_rgb(*INK); c.set_line_width(26); c.stroke_preserve()
        c.set_source_rgb(0.62, 0.4, 0.2); c.set_line_width(14); c.stroke()
    c.rectangle(x - 85, 1395, 170, 28)
    c.set_source_rgb(0.75, 0.5, 0.26); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    # plate
    c.save(); c.translate(x, 1392); c.scale(1, 0.25); c.arc(0, 0, 72, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()

def splat_drops(c, t):
    dt = t - SPLAT_T
    if not (0 <= dt < 0.9): return
    rng = np.random.default_rng(4)
    for i in range(16):
        a = math.pi + rng.uniform(0.15, math.pi - 0.15); v = rng.uniform(450, 900)
        x = PUDDLE[0] + math.cos(a) * v * dt * 0.8
        y = PUDDLE[1] - 10 + math.sin(a) * v * dt + 1500 * dt * dt
        if y > PUDDLE[1] + 20: continue
        c.arc(x, y, rng.uniform(9, 18), 0, 2 * math.pi)
        c.set_source_rgb(*MUD); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()

def blob(c, x, y, r, seed, wob=0.18):
    for k in range(13):
        a = k * 2 * math.pi / 12
        rr = r * (1 + wob * math.sin(3 * a + seed) + wob * 0.6 * math.cos(5 * a + seed * 2))
        (c.move_to if k == 0 else c.line_to)(x + rr * math.cos(a), y + rr * math.sin(a))
    c.close_path()

def Z(c, t, x, mud=0.0, sparkle=False, **kw):
    """Zuba from Ep 1 plus mud spots / clean sparkles on hands and feet."""
    zuba(c, t, x, **kw)
    jump, drop = kw.get("jump", 0.0), kw.get("drop", 0.0)
    lh, rh = kw.get("lh") or (-90, 110), kw.get("rh") or (90, 110)
    lf, rf = kw.get("lf") or (-55, 150), kw.get("rf") or (55, 150)
    bob = math.sin(t * 2 * math.pi * 1.2) * 4
    hipy = FY - 150 - jump + drop
    hands = [(x + h[0], hipy - 120 + bob + h[1]) for h in (lh, rh)]
    feet = [(x + f[0], hipy + f[1]) for f in (lf, rf)]
    if mud > 0.01:
        c.set_source_rgba(*MUD, 0.9 * mud)
        for i, (hx, hy) in enumerate(hands):
            blob(c, hx + 4, hy + 2, 17, i + 1); c.fill()
        for i, (fx, fy) in enumerate(feet):
            blob(c, fx + (-1 if i == 0 else 1) * 12, fy + 2, 22, i + 5); c.fill()
            blob(c, fx * 0.7 + x * 0.3, fy - 60, 11, i + 8); c.fill()
    if sparkle:
        for i, (hx, hy) in enumerate(hands):
            for k in range(3):
                a = t * 3 + k * 2.1 + i
                r = 18 + 8 * math.sin(t * 9 + k)
                star(c, hx + 55 * math.cos(a), hy + 55 * math.sin(a), r)

# ---------------- close-up scene ----------------
def make_close_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.set_source_rgb(0.72, 0.9, 0.95); c.paint()
    c.set_source_rgb(0.92, 0.98, 1.0); c.set_line_width(6)
    for y in range(0, H, 135):
        c.move_to(0, y); c.line_to(W, y); c.stroke()
    for i, y in enumerate(range(0, H, 135)):
        off = 67 if i % 2 else 0
        for x in range(-off, W, 135):
            c.move_to(x, y); c.line_to(x, y + 135); c.stroke()
    # little flower tiles
    for fx, fy in ((135 + 67, 135 * 4 + 67), (135 * 6 + 67, 135 * 6 + 67), (67, 135 * 7 + 67), (135 * 7, 135 * 9 + 67)):
        c.set_source_rgb(1, 0.55, 0.7)
        for k in range(5):
            a = k * 2 * math.pi / 5; c.arc(fx + 16 * math.cos(a), fy + 16 * math.sin(a), 12, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 0.85, 0.3); c.arc(fx, fy, 10, 0, 2 * math.pi); c.fill()
    # basin
    c.save(); c.translate(540, 1830); c.scale(560, 190); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
    c.save(); c.translate(540, 1845); c.scale(470, 120); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.8, 0.88, 0.92); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.save(); c.translate(540, 1880); c.scale(40, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.4, 0.45, 0.5); c.fill()
    s.flush(); return s

def tap(c, t):
    # pipe from the right wall
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(1100, 660); c.line_to(560, 660); c.line_to(540, 700); c.line_to(540, 745)
    c.set_source_rgb(*INK); c.set_line_width(62); c.stroke_preserve()
    c.set_source_rgb(0.75, 0.78, 0.82); c.set_line_width(48); c.stroke()
    c.move_to(1100, 648); c.line_to(580, 648)
    c.set_source_rgb(0.93, 0.95, 0.97); c.set_line_width(10); c.stroke()
    c.rectangle(505, 735, 70, 30)
    c.set_source_rgb(0.65, 0.68, 0.72); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    # handle (turns when water on)
    on = 1.0 if (WATER1[0] <= t < WATER1[1] or RINSE[0] <= t < RINSE[1]) else 0.0
    c.save(); c.translate(680, 610); c.rotate(on * 0.8)
    for a in (0, math.pi / 2):
        c.save(); c.rotate(a)
        c.move_to(-50, 0); c.line_to(50, 0)
        c.set_source_rgb(*INK); c.set_line_width(30); c.stroke_preserve()
        c.set_source_rgb(0.95, 0.3, 0.35); c.set_line_width(18); c.stroke(); c.restore()
    c.arc(0, 0, 16, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(5); c.stroke(); c.restore()
    c.move_to(680, 640); c.line_to(680, 660)
    c.set_source_rgb(*INK); c.set_line_width(22); c.stroke_preserve()
    c.set_source_rgb(0.75, 0.78, 0.82); c.set_line_width(12); c.stroke()

def water(c, t):
    for (a, b) in (WATER1, RINSE):
        if a <= t < b:
            p = clamp((t - a) / 0.25); q = clamp((b - t) / 0.2)
            top = 765 + (1 - q) * 900; bot = 765 + p * 1100
            c.save()
            c.move_to(518, top)
            for y in np.arange(top, bot, 30):
                c.line_to(518 + 6 * math.sin(y * 0.05 + t * 30), y)
            for y in np.arange(bot, top, -30):
                c.line_to(562 + 6 * math.sin(y * 0.05 + t * 30 + 1), y)
            c.close_path()
            c.set_source_rgba(0.35, 0.7, 1.0, 0.7); c.fill_preserve()
            c.set_source_rgba(0.1, 0.4, 0.8, 0.8); c.set_line_width(4); c.stroke()
            c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(6)
            c.move_to(530, top + 20); c.line_to(530, bot - 20); c.stroke()
            # splashes on the hands
            if p >= 1:
                rng = np.random.default_rng(int(t * 30))
                for k in range(10):
                    x = 540 + rng.uniform(-200, 200); y = 1120 + rng.uniform(-40, 120)
                    c.arc(x, y, rng.uniform(6, 12), 0, 2 * math.pi)
                    c.set_source_rgba(0.4, 0.75, 1.0, 0.85); c.fill()
            c.restore()

FINGERS = [(-84, 190), (-28, 225), (28, 215), (84, 175)]

def hand_state(t):
    """[(x, y, ang, mirror)] for left and right big hands"""
    base = keys(t, [(16.5, 320), (17.0, 420), (22.5, 420), (22.9, 395)])
    ang = keys(t, [(16.5, 0.14), (17.0, 0.2)])
    e1 = clamp((t - SCRUB_T) / 0.25) * clamp((CHEEKY_T - 0.2 - t) / 0.25)
    osc = 36 * e1 * math.sin(2 * math.pi * 2.2 * (t - SCRUB_T))
    e2 = clamp((t - FINGERS_T) / 0.2) * clamp((CATCH[5] + 0.5 - t) / 0.2)
    osc += 30 * e2 * math.sin(2 * math.pi * 4.5 * t)
    vy = 22 * e2 * math.cos(2 * math.pi * 4.5 * t) + 8 * e1 * math.cos(2 * math.pi * 2.2 * (t - SCRUB_T))
    e3 = clamp((t - RINSE[0] - 0.1) / 0.2) * clamp((CLEAN_T - t) / 0.2)
    osc += 16 * e3 * math.sin(2 * math.pi * 2 * t)
    bob = 6 * math.sin(t * 2)
    return [(base + osc, 1260 + bob + vy, -ang, -1), (W - base - osc, 1260 + bob - vy, ang, 1)]

def to_world(hs, lx, ly):
    x, y, a, m = hs
    X = m * lx
    return (x + X * math.cos(a) - ly * math.sin(a), y + X * math.sin(a) + ly * math.cos(a))

MUD_SPOTS = [(-40, 30, 40), (50, -20, 32), (10, 75, 28), (-84, -225, 20), (28, -265, 22), (84, -205, 18),
             (-140, -45, 22), (20, 170, 36), (-20, 260, 30)]

def mud_level(t):
    return keys(t, [(17.0, 1.0), (20.0, 0.45), (21.0, 0.45), (23.5, 0.0)])

def foam_level(t):
    return keys(t, [(20.7, 0.0), (23.6, 1.0), (RINSE[0] + 0.3, 1.0), (CLEAN_T + 0.1, 0.0)])

def big_hand(c, hs, t, mud):
    x, y, a, m = hs
    # arm goes straight down-outward in world space; convert its end to hand-local coords
    ex, ey = (x - m * 40 - (W / 2 - x) * 0.25) - x, 2050 - y
    alx = (ex * math.cos(a) + ey * math.sin(a)) / m
    aly = -ex * math.sin(a) + ey * math.cos(a)
    c.save(); c.translate(x, y); c.rotate(a); c.scale(m, 1)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    caps = [((0, 120), (alx, aly), 150)] + [((fx, -80), (fx * 1.08, -80 - L), 56) for fx, L in FINGERS] \
           + [((-95, 10), (-190, -80), 60)]
    for col, extra in ((INK, 16), (ORANGE, 0)):
        for p0, p1, w in caps:
            c.move_to(*p0); c.line_to(*p1); c.set_source_rgb(*col); c.set_line_width(w + extra); c.stroke()
        c.save(); c.scale(1, 1.12); c.arc(0, 0, 125 + extra / 2, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*col); c.fill()
    # palm lines, finger creases, nails
    c.set_source_rgb(0.85, 0.42, 0.05); c.set_line_width(6)
    c.move_to(-80, -20); c.curve_to(-30, 10, 30, 0, 80, -40); c.stroke()
    c.move_to(-90, 30); c.curve_to(-40, 50, 0, 70, 20, 120); c.stroke()
    for fx, L in FINGERS:
        tx = fx * 1.08
        c.move_to(tx - 16, -80 - L * 0.5); c.line_to(tx + 16, -80 - L * 0.5); c.stroke()
        c.save(); c.translate(tx, -80 - L + 4); c.scale(1, 1.3); c.arc(0, 0, 14, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(1, 0.82, 0.62); c.fill(); c.set_source_rgb(0.85, 0.42, 0.05)
    if mud > 0.01:
        c.set_source_rgba(*MUD, 0.92 * mud)
        for i, (mx, my, r) in enumerate(MUD_SPOTS):
            blob(c, mx, my, r, i * 1.7, 0.22); c.fill()
    c.restore()

rng0 = np.random.default_rng(11)
FOAM = [[(rng0.uniform(-150, 150), rng0.uniform(-240, 170), rng0.uniform(20, 44)) for _ in range(30)] for _ in range(2)]
FREE = [(rng0.uniform(250, 830), rng0.uniform(0, 1), rng0.uniform(14, 34)) for _ in range(16)]

def foam(c, t, hss):
    f = foam_level(t)
    if f <= 0.01: return
    for hs, pts in zip(hss, FOAM):
        n = int(len(pts) * min(1.0, f * 1.4))
        for k, (lx, ly, r) in enumerate(pts[:n]):
            x, y = to_world(hs, lx, ly)
            rr = r * min(1.0, f * 1.5) * (1 + 0.06 * math.sin(t * 6 + k))
            c.arc(x, y, rr, 0, 2 * math.pi)
            c.set_source_rgb(1, 1, 1); c.fill_preserve()
            c.set_source_rgb(0.6, 0.8, 0.95); c.set_line_width(4); c.stroke()
            c.set_source_rgb(0.85, 0.95, 1); c.arc(x - rr * 0.35, y - rr * 0.35, rr * 0.22, 0, 2 * math.pi); c.fill()

def free_bubbles(c, t):
    if not (20.8 < t < OUT_T): return
    for k, (x0, ph, r) in enumerate(FREE):
        q = ((t - 20.8) * 0.35 + ph) % 1.0
        x = x0 + 30 * math.sin(t * 2 + k); y = 1150 - q * 700
        c.arc(x, y, r, 0, 2 * math.pi)
        c.set_source_rgba(0.85, 0.95, 1, 0.45); c.fill_preserve()
        c.set_source_rgba(0.4, 0.65, 0.95, 0.9); c.set_line_width(4); c.stroke()
        c.set_source_rgba(1, 1, 1, 0.9); c.arc(x - r * 0.35, y - r * 0.35, r * 0.25, 0, 2 * math.pi); c.fill()

GERMS = [  # hand, lx, ly, r, colour
    (0, -30, 30, 50, (0.45, 0.85, 0.3)),
    (1, 20, 40, 48, (0.72, 0.45, 0.95)),
    (0, 28, -255, 38, (0.3, 0.8, 0.75)),
    (1, 84, -215, 38, (0.98, 0.78, 0.2)),
    (0, 75, -40, 42, (1.0, 0.5, 0.65)),
    (1, -56, -150, 44, (0.6, 0.9, 0.2)),   # the cheeky one, between the fingers
]

def germ(c, x, y, r, col, t, seed, expr="happy"):
    c.save()
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    # feet
    for d in (-1, 1):
        c.save(); c.translate(x + d * r * 0.4, y + r * 0.95); c.scale(1.5, 0.8); c.arc(0, 0, r * 0.2, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    # arms
    wav = math.sin(t * (14 if expr == "scared" else 7) + seed)
    for d in (-1, 1):
        ax = x + d * r * 0.95; ay = y + r * 0.1
        hx = ax + d * r * 0.5; hy = ay - r * 0.45 - (wav * d) * r * 0.3
        if expr == "scared": hy = ay - r * 0.7
        c.move_to(ax, ay); c.line_to(hx, hy)
        c.set_source_rgb(*INK); c.set_line_width(12); c.stroke_preserve()
        c.set_source_rgb(*col); c.set_line_width(6); c.stroke()
        c.arc(hx, hy, r * 0.14, 0, 2 * math.pi); c.set_source_rgb(*col); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    # fuzzy bumps
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.42
        c.arc(x + r * 0.95 * math.cos(a), y + r * 0.95 * math.sin(a), r * 0.2, 0, 2 * math.pi)
        c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    # body
    for k in range(25):
        a = k * 2 * math.pi / 24
        rr = r * (1 + 0.07 * math.sin(5 * a + t * 7 + seed) + 0.04 * math.sin(3 * a - t * 5))
        (c.move_to if k == 0 else c.line_to)(x + rr * math.cos(a), y + rr * math.sin(a))
    c.close_path(); c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.35); c.arc(x - r * 0.45, y + r * 0.35, r * 0.14, 0, 2 * math.pi); c.fill()
    # eyes
    er = r * (0.36 if expr == "scared" else 0.3)
    for d in (-1, 1):
        ex, ey = x + d * r * 0.36, y - r * 0.22
        if expr == "cheeky" and d == -1:
            c.set_source_rgb(*INK); c.set_line_width(5)
            c.move_to(ex - er * 0.8, ey); c.curve_to(ex - er * 0.3, ey - er * 0.6, ex + er * 0.3, ey - er * 0.6, ex + er * 0.8, ey); c.stroke()
            continue
        c.arc(ex, ey, er, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
        pr = er * (0.35 if expr == "scared" else 0.5)
        jx = (2 * math.sin(t * 50 + d)) if expr == "scared" else er * 0.25 * math.sin(t * 2 + seed)
        c.arc(ex + jx, ey + er * 0.15, pr, 0, 2 * math.pi); c.fill()
    # mouth
    mx, my = x, y + r * 0.35
    if expr == "scared":
        c.save(); c.translate(mx, my + r * 0.05); c.scale(1, 1.3); c.arc(0, 0, r * 0.17, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.75, 0.15, 0.2); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
        # sweat drop
        c.move_to(x + r * 0.9, y - r * 0.7); c.curve_to(x + r * 1.05, y - r * 0.4, x + r * 1.15, y - r * 0.3, x + r * 0.95, y - r * 0.28)
        c.curve_to(x + r * 0.75, y - r * 0.3, x + r * 0.8, y - r * 0.45, x + r * 0.9, y - r * 0.7)
        c.set_source_rgb(0.5, 0.8, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    else:
        c.move_to(mx - r * 0.38, my - r * 0.05); c.curve_to(mx - r * 0.2, my + r * 0.35, mx + r * 0.2, my + r * 0.35, mx + r * 0.38, my - r * 0.05)
        c.close_path(); c.set_source_rgb(0.75, 0.15, 0.2); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
        c.rectangle(mx - r * 0.1, my - r * 0.05, r * 0.2, r * 0.13); c.set_source_rgb(1, 1, 1); c.fill()
        if expr == "cheeky":
            c.save(); c.translate(mx + r * 0.08, my + r * 0.25); c.scale(1, 1.2); c.arc(0, 0, r * 0.13, 0, 2 * math.pi); c.restore()
            c.set_source_rgb(1, 0.45, 0.55); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    c.restore()

def germ_pos(i, t):
    h, lx, ly, r, col = GERMS[i]
    x, y = to_world(hand_state(t)[h], lx, ly)
    expr = "happy"
    if WATER1[0] + 0.3 <= t < SCRUB_T or (SCRUB_T <= t and not (i == 5 and CHEEKY_T <= t < FINGERS_T)):
        expr = "scared"
    if i == 5 and CHEEKY_T <= t < FINGERS_T:
        expr = "cheeky"
    if expr == "happy":
        y -= abs(math.sin(t * 6 + i)) * 16
    elif expr == "cheeky":
        y -= abs(math.sin(t * 7)) * 22; x += 8 * math.sin(t * 5)
    else:
        x += 3 * math.sin(t * 60 + i)
    return x, y, expr

def germs(c, t):
    for i, (h, lx, ly, r, col) in enumerate(GERMS):
        if t < GERM_IN[i] or t >= POPT[i] + 0.45: continue
        sc = pop(t - GERM_IN[i], 0.35)
        tc = CATCH[i]
        if t < tc:
            x, y, expr = germ_pos(i, t)
            if expr == "cheeky": sc *= 1.0 + 0.3 * pop(t - CHEEKY_T, 0.35)
            germ(c, x, y, r * sc, col, t, i * 1.3, expr)
            continue
        q = t - tc
        if q < 0.35:
            x, y, _ = germ_pos(i, t)
        else:
            x0, y0, _ = germ_pos(i, tc + 0.35)
            p = (q - 0.35) / (POPT[i] - tc - 0.35)
            x = x0 + 28 * math.sin(q * 8); y = y0 - 300 * ease_in_out(p) * 1.0
        if t < POPT[i]:
            germ(c, x, y, r * 0.8, col, t, i * 1.3, "scared")
            br = r * 1.55 * pop(q, 0.35)
            c.arc(x, y + r * 0.1, br, 0, 2 * math.pi)
            c.set_source_rgba(0.8, 0.93, 1, 0.35); c.fill_preserve()
            c.set_source_rgba(0.3, 0.6, 0.95, 0.95); c.set_line_width(6); c.stroke()
            c.set_source_rgba(1, 1, 1, 0.9); c.arc(x - br * 0.4, y - br * 0.4, br * 0.18, 0, 2 * math.pi); c.fill()
        else:
            p = t - POPT[i]
            x0, y0, _ = germ_pos(i, tc + 0.35)
            px = x0 + 28 * math.sin((POPT[i] - tc) * 8); py = y0 - 300
            big = 1.5 if i == 5 else 1.0
            burst(c, px, py, 95 * big * pop(p, 0.15), (0.75, 0.92, 1.0))
            draw_text(c, "POP!", px, py, int(56 * big), scale=pop(p, 0.15), fill=(255, 255, 255), sw=8)

def soap(c, t):
    if not (SOAP_T + 0.1 <= t < SCRUB_T): return
    lt = t - SOAP_T
    if lt < 0.6:
        x = lerp(1200, 540, ease_in_out((lt - 0.1) / 0.5)); y = lerp(900, 1130, ease_in_out((lt - 0.1) / 0.5))
    elif lt < 2.0:
        x = 540 + 100 * math.sin(2 * math.pi * 1.6 * (lt - 0.6)); y = 1130 + 15 * math.cos(2 * math.pi * 3.2 * (lt - 0.6))
    else:
        p = (lt - 2.0) / 0.5
        x = lerp(540, 1250, ease_in_out(p)); y = lerp(1130, 850, ease_in_out(p))
    c.save(); c.translate(x, y); c.rotate(0.15 * math.sin(t * 6))
    r = 40
    c.move_to(-95 + r, -55); c.arc(95 - r, -55 + r, r, -math.pi / 2, 0); c.arc(95 - r, 55 - r, r, 0, math.pi / 2)
    c.arc(-95 + r, 55 - r, r, math.pi / 2, math.pi); c.arc(-95 + r, -55 + r, r, math.pi, 1.5 * math.pi); c.close_path()
    c.set_source_rgb(1, 0.6, 0.78); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    c.set_source_rgb(1, 0.82, 0.9)
    c.move_to(-60, -30); c.line_to(30, -30); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    for bx, by, br in ((-55, -70, 16), (-20, -85, 12), (20, -72, 18)):
        c.arc(bx, by, br, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill_preserve()
        c.set_source_rgb(0.5, 0.75, 0.95); c.set_line_width(3); c.stroke()
    c.restore()

def close_frame(c, t):
    global CBG
    if CBG is None: CBG = make_close_bg()
    c.set_source_surface(CBG); c.paint()
    # rubber duck on the basin rim
    dx, dy = 905, 1700 + 4 * math.sin(t * 3)
    c.save(); c.translate(dx, dy); c.scale(1.4, 1); c.arc(0, 0, 38, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(1, 0.85, 0.15); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.arc(dx + 30, dy - 45, 28, 0, 2 * math.pi); c.set_source_rgb(1, 0.85, 0.15); c.fill_preserve()
    c.set_source_rgb(*INK); c.stroke()
    c.move_to(dx + 52, dy - 48); c.line_to(dx + 78, dy - 40); c.line_to(dx + 52, dy - 32); c.close_path()
    c.set_source_rgb(1, 0.5, 0.1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.arc(dx + 38, dy - 52, 5, 0, 2 * math.pi); c.fill()
    tap(c, t)
    hss = hand_state(t)
    mud = mud_level(t)
    for hs in hss:
        big_hand(c, hs, t, mud)
    water(c, t)
    foam(c, t, hss)
    free_bubbles(c, t)
    germs(c, t)
    soap(c, t)
    if CLEAN_T <= t:
        for i, hs in enumerate(hss):
            for k, (lx, ly) in enumerate(((-60, -200), (70, -150), (0, 40), (-120, -40))):
                x, y = to_world(hs, lx, ly)
                tw = abs(math.sin(t * 6 + k * 1.3 + i))
                star(c, x, y, 16 + 22 * tw * pop(t - CLEAN_T - k * 0.08, 0.3))

CBG = None

# ---------------- outdoor scenes ----------------
def zuba_out(c, t):
    if t < 3.5:
        w = math.sin(t * 2 * math.pi * 2.5) * 40
        Z(c, t, ZX_START, rh=(130 + w, -150))
    elif t < 4.6:
        Z(c, t, ZX_START, rh=(150, -60), look=(1, 0.6))
    elif t < SPLAT_T:
        p = (t - 4.6) / (SPLAT_T - 4.6)
        Z(c, t, lerp(ZX_START, ZX_PUD, p), jump=230 * math.sin(math.pi * p), lf=(-40, 120), rf=(40, 120),
          lh=(-120, -120), rh=(120, -120), expr="laugh")
    elif t < 7.5:
        lt = t - SPLAT_T
        sq = max(0, 0.6 - lt * 3)
        k = math.sin(lt * 2 * math.pi * 2.2)
        mud = clamp(lt / 1.2)
        Z(c, t, ZX_PUD, mud=mud, squash=sq, lf=(-55, 150 - 45 * max(0, k)), rf=(55, 150 - 45 * max(0, -k)),
          lh=(-110, 60 + 60 * k), rh=(110, 60 - 60 * k), expr="laugh", jump=8 * abs(k))
    elif t < 9.5:
        lt = t - 7.5
        x = lerp(ZX_PUD, ZX_TABLE, ease_in_out(lt / 1.8))
        k = math.sin(lt * 10) if lt < 1.8 else 0
        Z(c, t, x, mud=1, lf=(-35 + 30 * k, 150), rf=(35 - 30 * k, 150), lh=(-90 - 20 * k, 100), rh=(90 + 20 * k, 100),
          look=(1, 0.3), jump=abs(k) * 10)
    elif t < 10.3:
        p = clamp((t - 9.5) / 0.4)
        Z(c, t, ZX_TABLE, mud=1, rh=(lerp(90, 150, p), lerp(110, 100, p)), look=(1, 0.8))
    elif t < CLOSE_T:
        Z(c, t, ZX_TABLE, mud=1, lh=(-70, -40), rh=(70, -40), expr="surprised", look=(0, 1))
    # ----- back outside, clean -----
    elif t < 37.5:
        jj = 50 * max(0, math.sin(math.pi * clamp((t - 35.2) / 0.5)))
        Z(c, t, ZX_TABLE, sparkle=True, lh=(-110, -160), rh=(110, -160), expr="laugh", jump=jj)
    elif t < EAT_T:
        p = clamp((t - 37.5) / 0.35)
        Z(c, t, ZX_TABLE, rh=(lerp(90, 150, p), lerp(110, 100, p)), look=(1, 0.8))
    elif t < THROW_T:
        lt = t - EAT_T
        left = 1.0 - clamp((lt - 0.3) / 2.0)
        left = math.floor(left * 3 + 0.999) / 3 if lt < 2.3 else 0
        Z(c, t, ZX_TABLE, rh=(140, -70), holding=left, expr="yum" if lt > 0.4 else "happy")
    elif t < END_T:
        p = clamp((t - THROW_T) / 0.3)
        Z(c, t, ZX_TABLE, rh=(lerp(140, 160, p), lerp(-70, -180, p)), look=(1, 0))
        q = clamp((t - THROW_T - 0.1) / 0.5)
        if 0 < q < 1:
            peel(c, lerp(790, BIN_X, q), lerp(1140, 1380, q * q) - 260 * math.sin(math.pi * q), 0.8, 1, q * 8)
    else:
        lt = t - END_T
        k = math.sin(lt * 2 * math.pi * 1.8)
        Z(c, t, ZX_TABLE + 20, lh=(-130, -60 - 90 * k), rh=(130, -60 + 90 * k), lf=(-45 - 15 * k, 150),
          rf=(45 - 15 * k, 150 - max(0, 30 * k)), jump=12 * abs(k), expr="laugh")

def out_frame(c, t):
    global BG
    if BG is None: BG = M.make_background()
    zoom = 0.0
    if 10.4 < t < CLOSE_T:
        zoom = ease_in_out((t - 10.4) / (CLOSE_T - 10.4))
    c.save()
    if zoom > 0:
        cx, cy = ZX_TABLE, FY - 330
        s = 1 + 0.8 * zoom
        c.translate(cx, cy); c.scale(s, s); c.translate(-cx, -cy)
    c.set_source_surface(BG); c.paint()
    M.sun(c, t)
    puddle(c, t)
    bin_(c, BIN_X, 1545)
    stool(c)
    if t < 37.9:
        banana(c, STOOL_X, 1370, 0.1, 1.15)
    if t < CLOSE_T:
        splat_drops(c, t)
    zuba_out(c, t)
    c.restore()
    if t >= END_T:
        M.confetti(c, t, END_T)

# ---------------- text ----------------
def cap(c, t, txt, start, end, y=300, size=100, fill=(255, 255, 255), sw=10):
    if start <= t < end:
        draw_text(c, txt, W / 2, y, size, scale=pop(t - start, 0.35), fill=fill, sw=sw)

YEL, BLUE, GREEN, PINKT, LEMON, RED = (255, 210, 40), (140, 230, 255), (170, 255, 120), (255, 170, 220), (255, 240, 140), (255, 90, 90)

def text_layer(c, t):
    if t < 3.5:
        draw_text(c, "Zuba Stories", W / 2, 280, 140, scale=pop(t - 0.1, 0.5), fill=(255, 200, 40))
        draw_text(c, "Zuba Washes", W / 2, 480, 115, scale=pop(t - 0.6, 0.4))
        draw_text(c, "Her Hands!", W / 2, 610, 120, scale=pop(t - 0.8, 0.4), fill=LEMON)
        return
    cap(c, t, "Ooh! A mud puddle!", 3.6, SPLAT_T)
    if SPLAT_T <= t < SPLAT_T + 1.0:
        p = t - SPLAT_T
        burst(c, 700, 1020, 170 * pop(p, 0.2), (0.75, 0.52, 0.3))
        draw_text(c, "SPLAT!", 700, 1020, 120, scale=pop(p, 0.2), fill=(255, 220, 150), sw=12)
    cap(c, t, "Splish! Splosh!", 6.2, 7.5, fill=BLUE)
    cap(c, t, "Snack time!", 7.6, 10.3, fill=YEL)
    cap(c, t, "Igitoki!", 8.2, 10.3, y=430, size=90, fill=LEMON)
    cap(c, t, "WAIT!", 10.3, CLOSE_T, y=330, size=170, fill=RED, sw=14)
    # close-up
    cap(c, t, "Hee hee! We're germs!", 11.8, 14.6, y=270, fill=GREEN)
    cap(c, t, "Eww! Yucky germs!", 14.6, 16.5, y=270)
    cap(c, t, "Water! Splash!", 16.6, SOAP_T, y=270, fill=BLUE)
    if 17.0 <= t < 19.6:
        for i in (1, 2, 3):
            x, y, _ = germ_pos(i, t)
            draw_text(c, "Eek!", x, y - GERMS[i][3] - 45, 46, scale=pop(t - 17.0 - i * 0.15, 0.3), sw=7)
    cap(c, t, "Now... SOAP!", SOAP_T + 0.2, SCRUB_T, y=270, fill=PINKT)
    cap(c, t, "Scrub! Scrub! Scrub!", SCRUB_T, CHEEKY_T, y=270, fill=LEMON)
    for i in range(6):
        en, rw = NUMS[i]
        endt = POPT[i] + 1.05 if i < 5 else POPT[i] + 1.4
        if POPT[i] <= t < endt:
            draw_text(c, f"{i + 1}  {rw}!", W / 2, 420, 100, scale=pop(t - POPT[i], 0.3), fill=YEL, sw=10)
    cap(c, t, "Hee hee! Can't catch me!", CHEEKY_T, FINGERS_T, y=270, fill=GREEN)
    cap(c, t, "Scrub between fingers!", FINGERS_T, POPT[5], y=270, fill=LEMON)
    if CATCH[5] <= t < POPT[5]:
        x, y, _ = germ_pos(5, CATCH[5] + 0.35)
        draw_text(c, "Nooo!", x - 150, y - 160, 60, scale=pop(t - CATCH[5], 0.3), sw=8)
    cap(c, t, "Rinse!", RINSE[0], CLEAN_T, y=270, fill=BLUE)
    cap(c, t, "Squeaky clean!", CLEAN_T, OUT_T, y=270, fill=YEL)
    # outside again
    cap(c, t, "Clean hands!", 35.0, 37.5, y=300, fill=YEL)
    cap(c, t, "Yego!", 35.5, 37.5, y=430, size=110, fill=LEMON)
    cap(c, t, "Yum yum yum!", EAT_T + 0.3, THROW_T + 0.6, fill=LEMON)
    if t >= END_T:
        p = t - END_T
        draw_text(c, "Wash your hands", W / 2, 280, 100, scale=pop(p, 0.35), fill=(140, 255, 160))
        draw_text(c, "before you eat!", W / 2, 400, 100, scale=pop(p - 0.3, 0.35), fill=(140, 255, 160))
        draw_text(c, "Subscribe for more", W / 2, 600, 80, scale=pop(p - 1.4, 0.35))
        draw_text(c, "Zuba Stories!", W / 2, 710, 90, scale=pop(p - 1.6, 0.35), fill=(255, 200, 40))

# ---------------- frame ----------------
BG = None
def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    if t < CLOSE_T or t >= OUT_T:
        out_frame(c, t)
    else:
        close_frame(c, t)
    text_layer(c, t)
    # white flashes between scenes
    wa = 0.0
    for a, b in ((CLOSE_T, CLOSE_T), (OUT_T, OUT_T)):
        if a - 0.35 <= t < a: wa = max(wa, (t - (a - 0.35)) / 0.35)
        if a <= t < a + 0.35: wa = max(wa, 1 - (t - a) / 0.35)
    if t < 0.3: wa = max(wa, 1 - t / 0.3)
    if t > TOTAL - 0.5: wa = max(wa, clamp((t - (TOTAL - 0.5)) / 0.5))
    if wa > 0:
        c.set_source_rgba(1, 1, 1, wa); c.paint()
    s.flush()
    return np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4).copy()

def render_scene(name, t0, t1):
    tmp = f"{name}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "19",
                          "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for n in range(round(t0 * FPS), round(t1 * FPS)):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f"{name}.mp4")
    else: sys.exit("ffmpeg failed " + name)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        for tt in [float(x) for x in sys.argv[2:]]:
            buf = frame(tt)
            Image.fromarray(buf[..., [2, 1, 0]].copy()).save(f"st_{tt:05.1f}.png")
    elif mode == "scene":
        render_scene(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))
