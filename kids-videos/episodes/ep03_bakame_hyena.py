"""Zuba Stories Ep 3 - Bakame the Clever Hare and the Greedy Hyena
(inspired by traditional Bakame trickster tales and the old 'greedy animal and its
reflection' fable, retold in our own words).
Zuba and Bakame have a picnic basket to share. Greedy Hyena grabs it: "MINE!".
Bakame gets an idea: "Look in the pond!" Hyena sees ANOTHER hyena with food, growls,
jumps in - SPLASH! - and drops the basket into Bakame's paws. Wet and hungry, Hyena
learns it was just him. Zuba shares a banana; Hyena says "Murakoze!".
Lesson: sharing is caring / being clever beats being greedy."""
import math, subprocess, sys, os
import numpy as np
import cairocffi as cairo
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as M
from common import W, H, FPS, INK, clamp, pop, ease_in_out, hare, hyena, banana, BAKAME, BAKAME_SCARF
import ep01_last_banana as E1
from ep01_last_banana import zuba, star, burst, keys, lerp
import ep02_tortoise_hare as E2

def draw_text(c, txt, cx, cy, size, scale=1.0, alpha=1.0, maxw=1010, **kw):
    """common.draw_text, shrunk to fit the 1080 px width"""
    w = M.text_surface(txt, size, **kw)[1]
    M.draw_text(c, txt, cx, cy, size, scale=scale * min(1.0, maxw / w), alpha=alpha, **kw)

# ---------------- timeline ----------------
S = dict(title=0.0, picnic=3.5, hyena=8.0, think=15.5, pond=20.0, splash=28.0, wet=31.5,
         share=36.5, lesson=42.0)
TOTAL = 48.0
GRAB_T = 9.2
DIVE_T = 28.0       # hyena leaps
WATER_T = 28.6      # hits the water
POP_T = 29.7        # head pops up
CLIMB_T = 31.5      # climbs out (to CLIMB_T + 0.7)

FY = E1.FY                     # 1530 Zuba feet line
BLANKET_X = 300
ZX0, BX0 = 590, 905           # Zuba, Bakame start
ZX1 = 690                      # Zuba after hopping aside
POND = (560, 1765, 320, 118)  # cx, cy, rx, ry
WL = 1652                      # water line for reflection mirror
HY_POND_X, HY_POND_Y = 370, 1625
BAK_BASKET_Y = FY - 120 - 105 + 55   # basket held at Bakame's belly
BAK_HOLD = dict(lh=(-60, 50), rh=(60, 50))
HY_BANK_X, HY_BANK_Y = 135, 1575

def bak(c, t, x, **kw):
    hare(c, t, x, kw.pop("feet", FY), fur=BAKAME, scarf=BAKAME_SCARF, **kw)

# ---------------- background ----------------
def pond_path(c, grow=0.0):
    cx, cy, rx, ry = POND
    c.save(); c.translate(cx, cy); c.scale(rx + grow, ry + grow * 0.4); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()

def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, 1400)
    g.add_color_stop_rgb(0, 0.42, 0.76, 1.0); g.add_color_stop_rgb(1, 0.85, 0.95, 1.0)
    c.set_source(g); c.paint()
    for (x, y, sc) in [(170, 930, 0.8), (640, 860, 0.6)]:
        c.set_source_rgb(1, 1, 1)
        for dx, dy, r in [(-60, 10, 45), (0, -15, 60), (60, 10, 45), (0, 20, 45)]:
            c.arc(x + dx * sc, y + dy * sc, r * sc, 0, 2 * math.pi); c.fill()
    s.flush(); return s

def make_fg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    cols = [(0.52, 0.78, 0.48), (0.45, 0.72, 0.42)]
    for i, x in enumerate(range(-400, W + 200, 420)):
        E2.hill(c, x, x + 760, 1060 + (i * 53 % 90), 1400, cols[i % 2], (0.4, 0.64, 0.36))
    for i, x in enumerate(range(-300, W, 650)):
        E2.hill(c, x, x + 1000, 1250 + (i * 71 % 60), 1470, (0.42, 0.74, 0.33) if i % 2 else (0.38, 0.69, 0.3))
    c.set_source_rgb(0.36, 0.72, 0.27); c.rectangle(0, 1440, W, H - 1440); c.fill()
    E2.acacia(c, 960, 1470)
    # bushes
    for bx, by in ((40, 1470), (1050, 1500)):
        for dx, dy, r in ((-50, 0, 55), (10, -30, 65), (70, 0, 50)):
            c.arc(bx + dx, by + dy, r, 0, 2 * math.pi); c.set_source_rgb(0.25, 0.58, 0.2); c.fill()
    # grass tufts
    c.set_source_rgb(0.25, 0.58, 0.18); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for gx in range(30, W, 95):
        gy = 1480 + (gx * 37 % 70)
        if 200 < gx < 920 and gy > 1600: continue
        for a in (-0.4, 0, 0.4):
            c.move_to(gx, gy); c.line_to(gx + 30 * math.sin(a), gy - 30 * math.cos(a)); c.stroke()
    # picnic blanket (red/white checks)
    c.save(); c.translate(BLANKET_X, 1548); c.scale(1, 0.28)
    c.arc(0, 0, 215, 0, 2 * math.pi); c.clip_preserve()
    c.set_source_rgb(1, 1, 1); c.fill()
    c.set_source_rgba(0.92, 0.22, 0.28, 0.85)
    for k in range(-6, 7):
        c.rectangle(k * 36 - 9, -230, 18, 460); c.fill()
        c.rectangle(-230, k * 36 - 9, 460, 18); c.fill()
    c.restore()
    c.save(); c.translate(BLANKET_X, 1548); c.scale(1, 0.28); c.arc(0, 0, 215, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    # pond bank + water
    cx, cy, rx, ry = POND
    c.save(); c.translate(cx, cy + 6); c.scale(rx + 28, ry + 22); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.62, 0.48, 0.3); c.fill()
    pond_path(c)
    g = cairo.LinearGradient(0, cy - ry, 0, cy + ry)
    g.add_color_stop_rgb(0, 0.35, 0.72, 0.95); g.add_color_stop_rgb(1, 0.18, 0.5, 0.85)
    c.set_source(g); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    # stones on the bank
    for sx, sy, r in ((250, 1700, 22), (870, 1730, 26), (300, 1840, 18), (820, 1850, 20), (560, 1895, 16)):
        c.save(); c.translate(sx, sy); c.scale(1.4, 1); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.7, 0.7, 0.72); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    # flowers
    for i, (fx, fy) in enumerate([(60, 1640), (960, 1620), (90, 1860), (1010, 1820), (180, 1600)]):
        c.set_source_rgb(*[(1, 0.4, 0.6), (1, 0.9, 0.2), (0.7, 0.5, 1.0)][i % 3])
        for k in range(5):
            a = k * 2 * math.pi / 5; c.arc(fx + 14 * math.cos(a), fy + 14 * math.sin(a), 10, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 0.85, 0.3); c.arc(fx, fy, 8, 0, 2 * math.pi); c.fill()
    s.flush(); return s

def pond_overlay(c, t):
    """ripples + lily pad drawn on the water every frame"""
    cx, cy, rx, ry = POND
    c.save(); pond_path(c); c.clip()
    c.set_source_rgba(1, 1, 1, 0.45); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k, (ox, oy, L) in enumerate([(-170, 10, 70), (120, -30, 90), (40, 60, 60), (-60, -60, 50)]):
        d = 10 * math.sin(t * 1.5 + k)
        c.move_to(cx + ox + d, cy + oy); c.line_to(cx + ox + L + d, cy + oy); c.stroke()
    # lily pad
    lx, ly = cx + 210, cy + 45 + 4 * math.sin(t * 2)
    c.save(); c.translate(lx, ly); c.scale(1.6, 0.7)
    c.move_to(0, 0); c.arc(0, 0, 30, 0.3, 2 * math.pi - 0.3); c.close_path(); c.restore()
    c.set_source_rgb(0.3, 0.7, 0.3); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.set_source_rgb(1, 0.55, 0.75); c.arc(lx - 10, ly - 8, 9, 0, 2 * math.pi); c.fill()
    c.restore()

# ---------------- props ----------------
def mango(c, x, y, r=24):
    c.save(); c.translate(x, y); c.scale(1.15, 1); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
    g = cairo.RadialGradient(x - 8, y - 8, 2, x, y, r * 1.2)
    g.add_color_stop_rgb(0, 1.0, 0.8, 0.2); g.add_color_stop_rgb(1, 0.95, 0.45, 0.15)
    c.set_source(g); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.set_source_rgb(0.25, 0.6, 0.2); c.move_to(x + 4, y - r); c.curve_to(x + 20, y - r - 18, x + 34, y - r - 8, x + 30, y - r + 2)
    c.close_path(); c.fill()

def basket(c, x, y, sc=1.0, ang=0.0):
    """fruit basket, (x,y) = centre of basket body"""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(sc, sc)
    # handle
    c.set_source_rgb(*INK); c.set_line_width(18); c.arc(0, -30, 78, math.pi, 2 * math.pi); c.stroke()
    c.set_source_rgb(0.82, 0.55, 0.25); c.set_line_width(10); c.arc(0, -30, 78, math.pi, 2 * math.pi); c.stroke()
    # fruit
    banana(c, -25, -45, -0.3, 0.8); banana(c, 30, -50, 0.4, 0.75)
    mango(c, -50, -38); mango(c, 48, -34, 22); mango(c, 0, -40, 26)
    # body
    c.move_to(-95, -30); c.line_to(95, -30); c.line_to(75, 45); c.line_to(-75, 45); c.close_path()
    c.set_source_rgb(0.82, 0.55, 0.25); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.set_source_rgb(0.65, 0.4, 0.15); c.set_line_width(5)
    for k in (1, 2):
        yy = -30 + k * 25
        c.move_to(-95 + k * 7, yy); c.line_to(95 - k * 7, yy); c.stroke()
    c.restore()

def bulb(c, x, y, s):
    if s <= 0.01: return
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgba(1, 0.95, 0.4, 0.45); c.arc(0, 0, 80, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(1, 0.92, 0.25); c.arc(0, -10, 42, 0, 2 * math.pi); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.rectangle(-20, 28, 40, 26); c.set_source_rgb(0.7, 0.7, 0.75); c.fill_preserve(); c.set_source_rgb(*INK); c.stroke()
    c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(5):
        a = -math.pi / 2 + (k - 2) * 0.55
        c.move_to(62 * math.cos(a), -10 + 62 * math.sin(a)); c.line_to(86 * math.cos(a), -10 + 86 * math.sin(a)); c.stroke()
    c.restore()

def drops(c, x, y, t, n=5, spread=150):
    for k in range(n):
        ph = (t * 1.3 + k / n) % 1
        dx = x + (k - n / 2) * spread / n + 10 * math.sin(k * 7)
        dy = y + 260 * ph
        a = 1 - ph
        c.save(); c.translate(dx, dy)
        c.move_to(0, -18); c.curve_to(10, -4, 12, 4, 0, 10); c.curve_to(-12, 4, -10, -4, 0, -18); c.close_path(); c.restore()
        c.set_source_rgba(0.35, 0.7, 1.0, a); c.fill_preserve(); c.set_source_rgba(0.1, 0.2, 0.5, a); c.set_line_width(3); c.stroke()

def splash(c, t, t0):
    dt = t - t0
    if dt < 0 or dt > 1.3: return
    cx, cy = POND[0], POND[1] - 10
    rng = np.random.default_rng(11)
    for k in range(26):
        a = rng.uniform(-math.pi * 0.95, -math.pi * 0.05); v = rng.uniform(500, 1000)
        x = cx + math.cos(a) * v * dt * 0.8
        y = cy + math.sin(a) * v * dt + 900 * dt * dt
        r = rng.uniform(10, 22) * (1 - dt / 1.3)
        c.arc(x, y, max(1, r), 0, 2 * math.pi); c.set_source_rgba(0.55, 0.85, 1, 0.95); c.fill_preserve()
        c.set_source_rgba(0.1, 0.3, 0.6, 0.9); c.set_line_width(3); c.stroke()
    # crown
    h = 220 * math.sin(math.pi * clamp(dt / 0.9))
    if h > 2:
        c.move_to(cx - 170, cy + 10)
        for k in range(9):
            xx = cx - 170 + k * 42.5
            c.line_to(xx + 21, cy + 10 - h * (0.6 + 0.4 * (k % 2)))
            c.line_to(xx + 42.5, cy + 10 - h * 0.25)
        c.close_path(); c.set_source_rgba(0.6, 0.88, 1, 0.9); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()

def rings(c, t, t0, x, y, n=3):
    c.save(); pond_path(c); c.clip()
    for k in range(n):
        dt = t - t0 - k * 0.35
        if dt < 0: continue
        ph = (dt % 1.2) / 1.2
        c.save(); c.translate(x, y); c.scale(1, 0.32); c.arc(0, 0, 40 + 220 * ph, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(1, 1, 1, 0.8 * (1 - ph)); c.set_line_width(7); c.stroke()
    c.restore()

# ---------------- hyena helpers ----------------
def hy_walk(t, speed=2.2, amp=1.0):
    k = math.sin(t * speed * 2 * math.pi)
    return dict(lf=(-55 + 45 * k * amp, 150 - 25 * max(0, k) * amp), rf=(55 - 45 * k * amp, 150 - 25 * max(0, -k) * amp),
                lh=(-85 - 40 * k * amp, 95), rh=(85 + 40 * k * amp, 95))

HUG = dict(lh=(85, 55), rh=(122, 50))   # hugging basket in front (facing right)

def hy_basket_pos(x, feet, facing=1, jump=0.0):
    return (x + facing * 105, feet - 210 - jump)

def hyena_reflection(c, t, draw):
    c.save(); pond_path(c); c.clip()
    c.push_group()
    c.translate(0, WL); c.scale(1, -0.42); c.translate(0, -WL)
    draw()
    c.pop_group_to_source(); c.paint_with_alpha(0.55)
    c.set_source_rgba(0.2, 0.5, 0.9, 0.18); pond_path(c); c.fill()
    c.restore()

# ---------------- characters ----------------
def characters(c, t):
    s = S
    def draw_hyena():
        # ===================== HYENA =====================
        basket_drawn = False
        def draw_hyena_pond(cc, refl=False):
            lt = t - s["pond"]
            feet = HY_POND_Y
            if lt < 1.5:      # walks from blanket to pond
                p = ease_in_out(lt / 1.5)
                x = lerp(BLANKET_X + 10, HY_POND_X, p)
                f = lerp(1560, HY_POND_Y, p)
                hyena(cc, t, x, f, expr="grin", look=(1, 0), lf=hy_walk(t)["lf"], rf=hy_walk(t)["rf"], **HUG)
                basket(cc, *hy_basket_pos(x, f), 0.9)
            else:
                q = lt - 1.5
                if q < 1.5:   expr, brow, look, j, talk = "happy", None, (0.6, 1), 0, False
                elif q < 3.3: expr, brow, look, j, talk = "surprised", None, (0.6, 1), 30 * abs(math.sin(q * 9)) if q < 2.0 else 0, False
                elif q < 5.0: expr, brow, look, j, talk = "grin", "angry", (0.6, 1), 0, True
                else:         expr, brow, look, j, talk = "laugh", "angry", (0.6, 1), 8 * abs(math.sin(t * 20)), True
                shake = 5 * math.sin(t * 40) if q > 5.0 else 0
                hyena(cc, t, HY_POND_X + shake, feet, expr=expr, brow=brow, look=look, jump=j, talk=talk, rot=0.12, **HUG)
                basket(cc, *hy_basket_pos(HY_POND_X + shake, feet, jump=j), 0.9, 0.12)

        if t < s["hyena"]:
            pass
        elif t < GRAB_T:      # runs in from the left
            p = clamp((t - s["hyena"]) / (GRAB_T - s["hyena"] - 0.1))
            x = lerp(-260, BLANKET_X - 60, ease_in_out(p) ** 0.8)
            hyena(c, t, x, 1560, expr="grin", look=(1, 0.3), rot=0.15, jump=18 * abs(math.sin(t * 9)), **hy_walk(t, 2.5))
        elif t < s["pond"]:
            lt = t - GRAB_T
            if lt < 0.4:      # grab!
                p = lt / 0.4
                x = BLANKET_X - 60
                hyena(c, t, x, 1560, expr="surprised", lh=(85, lerp(90, 55, p)), rh=(lerp(150, 122, p), lerp(90, 50, p)))
                basket(c, lerp(BLANKET_X, x + 105, p), lerp(1500, 1560 - 210, p), 0.9)
            else:
                x = BLANKET_X - 60
                if t < 12.5:      # MINE! ALL MINE! hop
                    j = 50 * abs(math.sin((t - GRAB_T) * math.pi * 1.8))
                    hyena(c, t, x, 1560, expr="laugh", brow="angry", jump=j, talk=True, **HUG)
                    basket(c, *hy_basket_pos(x, 1560, jump=j), 0.9)
                elif t < 14.0:    # Zuba protests; hyena turns nose up
                    hyena(c, t, x, 1560, expr="grin", brow="angry", look=(1, -0.6), rot=-0.08, **HUG)
                    basket(c, *hy_basket_pos(x, 1560), 0.9, -0.08)
                elif t < s["think"]:  # hee hee hee!
                    k = math.sin(t * 30) * 4
                    hyena(c, t, x, 1560 + k, expr="laugh", squash=0.05 * math.sin(t * 30), talk=True, **HUG)
                    basket(c, *hy_basket_pos(x, 1560 + k), 0.9)
                else:            # waiting / listening to Bakame
                    look = (1, 0)
                    hyena(c, t, x, 1560, expr="grin", look=look, **HUG)
                    basket(c, *hy_basket_pos(x, 1560), 0.9)
        elif t < DIVE_T:
            hyena_reflection(c, t, lambda: draw_hyena_pond(c, True))
            draw_hyena_pond(c)
        elif t < WATER_T:     # leap!
            p = (t - DIVE_T) / (WATER_T - DIVE_T)
            x = lerp(HY_POND_X, POND[0], p)
            f = lerp(HY_POND_Y, POND[1] + 150, p) - 90 * math.sin(math.pi * p)
            hyena(c, t, x, f, rot=0.12 + 1.35 * ease_in_out(p), expr="laugh", brow="angry", lh=(-120, -150), rh=(120, -150),
                  lf=(-80, 110), rf=(60, 130))
        elif t < POP_T:
            pass
        elif t < CLIMB_T:     # head pops up out of the water
            p = clamp((t - POP_T) / 0.3)
            hfeet = POND[1] + 420 - 90 * ease_in_out(p)
            c.save(); c.rectangle(0, 0, W, POND[1] + 5); c.clip()
            hyena(c, t, POND[0], hfeet, expr="dizzy" if t < POP_T + 1.0 else "surprised", ears=1.0,
                  rot=0.06 * math.sin(t * 5))
            c.restore()
            rings(c, t, POP_T, POND[0] + 40, POND[1], 3)
        else:
            lt = t - CLIMB_T
            if lt < 0.7:      # hop out to the bank
                p = lt / 0.7
                x = lerp(POND[0], HY_BANK_X, p)
                f = lerp(POND[1] + 330, HY_BANK_Y, p) - 280 * math.sin(math.pi * p)
                c.save()
                if p < 0.25: c.rectangle(0, 0, W, POND[1] + 5); c.clip()
                hyena(c, t, x, f, expr="surprised", ears=1.0, lf=(-60, 120), rf=(60, 120), lh=(-110, -60), rh=(110, -60))
                c.restore()
            elif t < s["share"] + 1.3:  # wet + sad
                q = t - (CLIMB_T + 0.7)
                sq = max(0, 0.6 - q * 2.5)
                shake = 0
                if t < 32.5: expr, brow = "surprised", None
                elif t < 34.3: expr, brow = "sad", "sad"; shake = 0
                else: expr, brow = "sad", "sad"
                look = (1, 0) if t > s["share"] else (0, 0.5)
                hyena(c, t, HY_BANK_X + shake, HY_BANK_Y, expr=expr, brow=brow, ears=1.0, squash=sq, look=look,
                      lh=(-60, 90), rh=(60, 90), talk=32.5 < t < 36.0)
                drops(c, HY_BANK_X + 30, HY_BANK_Y - 380, t, n=7, spread=220)
            elif t < s["lesson"]:     # takes banana and eats it, then thanks
                q = t - (s["share"] + 1.3)
                eat = q < 1.6
                left = 1.0 - clamp(q / 1.5)
                left = math.floor(left * 3 + 0.999) / 3
                hx, hy = HY_BANK_X + 60 + 110, HY_BANK_Y - 150 - 120 - 60
                if eat:
                    hyena(c, t, HY_BANK_X, HY_BANK_Y, expr="eat" if q > 0.2 else "happy", ears=0.4 * (1 - q / 1.6),
                          rh=(60 + 50, -60), lh=(-80, 95), look=(1, 0))
                    if left > 0.02:
                        c.save(); c.rectangle(hx - 80, hy - 125 + 120 * (1 - left), 160, 400); c.clip()
                        banana(c, hx, hy - 60, -1.57, 1.0); c.restore()
                    E1.peel(c, hx, hy - 10, 0.75, open_=1 - left)
                else:
                    k = math.sin(t * 2 * math.pi * 1.6)
                    hyena(c, t, HY_BANK_X, HY_BANK_Y, expr="laugh", jump=35 * abs(k), lh=(-110, -150 - 20 * k),
                          rh=(110, -150 + 20 * k), talk=True)
            else:                       # dance
                k = math.sin(t * 2 * math.pi * 1.8)
                hyena(c, t, HY_BANK_X, HY_BANK_Y, expr="laugh", jump=40 * abs(k), lh=(-120, -60 - 90 * k), rh=(120, -60 + 90 * k),
                      lf=(-60 - 15 * k, 150), rf=(60 - 15 * k, 150 - max(0, 30 * k)))

    # basket sitting on the blanket before the grab
    if t < GRAB_T:
        bj = 0
        if s["picnic"] + 0.5 < t < s["picnic"] + 1.1:
            bj = 40 * math.sin(math.pi * (t - s["picnic"] - 0.5) / 0.6)
        basket(c, BLANKET_X, 1500 - bj, 1.0)

    # ===================== ZUBA =====================
    if t < s["picnic"]:
        w = math.sin(t * 2 * math.pi * 2.5) * 40
        zuba(c, t, ZX0, rh=(130 + w, -150), expr="happy")
    elif t < s["hyena"]:
        lt = t - s["picnic"]
        k = math.sin(t * 2 * math.pi * 1.6)
        zuba(c, t, ZX0, lh=(-120, -170 + 20 * k), rh=(120, -170 - 20 * k), expr="laugh" if lt < 2.4 else "happy",
             jump=30 * abs(k) if lt < 2.4 else 0, look=(-1, 0.3))
    elif t < s["think"]:
        lt = t - s["hyena"]
        if t < GRAB_T + 0.5:
            zuba(c, t, ZX0, expr="surprised", look=(-1, 0), jump=60 * math.sin(math.pi * clamp((t - GRAB_T) / 0.4)),
                 lh=(-120, -120), rh=(120, -120))
        elif t < 12.5:
            zuba(c, t, ZX0, expr="surprised", look=(-1, 0), lh=(-60, -20), rh=(60, -20))
        elif t < 14.0:      # "Hey! It's for sharing!" (points)
            zuba(c, t, ZX0, expr="happy", look=(-1, 0), lh=(-170, -60 + 15 * math.sin(t * 14)))
        else:
            zuba(c, t, ZX0, expr="surprised", look=(-1, 0), lh=(-60, 90), rh=(60, 90))
    elif t < s["share"]:
        # hop aside to make room, then watch
        lt = t - s["think"]
        if lt < 0.8:
            p = lt / 0.8
            zuba(c, t, lerp(ZX0, ZX1, p), jump=80 * math.sin(math.pi * p), expr="happy", look=(1, 0))
        elif t < DIVE_T:
            look = (-1, 0.6) if t > s["pond"] + 1.4 else (-1, 0)
            zuba(c, t, ZX1, expr="happy" if t < s["pond"] + 3.0 else "surprised", look=look,
                 lh=(-40, 60) if t < s["pond"] + 3.0 else (-50, -100), rh=(40, 60) if t < s["pond"] + 3.0 else (50, -100))
        elif t < CLIMB_T:
            j = 70 * math.sin(math.pi * clamp((t - WATER_T) / 0.5))
            zuba(c, t, ZX1, expr="surprised", look=(-1, 0.6), jump=j, lh=(-120, -150), rh=(120, -150))
        else:
            zuba(c, t, ZX1, expr="happy" if t > 34.0 else "laugh", look=(-1, 0))
    elif t < s["lesson"]:
        lt = t - s["share"]
        ZX2 = 445
        if lt < 1.0:        # walks over with a banana
            x = lerp(ZX1, ZX2, ease_in_out(lt))
            k = math.sin(lt * 10)
            zuba(c, t, x, lf=(-35 + 30 * k, 150), rf=(35 - 30 * k, 150), lh=(-150, -20), expr="happy", look=(-1, 0))
            banana(c, x - 150, FY - 150 - 120 - 20 - 30, -1.4, 1.0)
        elif lt < 1.3:
            p = (lt - 1.0) / 0.3
            zuba(c, t, ZX2, lh=(-150, -20), expr="happy", look=(-1, 0))
            banana(c, lerp(ZX2 - 150, HY_BANK_X + 170, p), lerp(FY - 320, HY_BANK_Y - 330 - 60, p), lerp(-1.4, -1.57, p), 1.0)
        else:
            zuba(c, t, ZX2, expr="laugh" if lt > 3.0 else "happy", look=(-1, 0),
                 lh=(-110, -150) if lt > 3.0 else (-90, 110), rh=(110, -150) if lt > 3.0 else (90, 110),
                 jump=30 * abs(math.sin(t * 6)) if lt > 3.0 else 0)
    else:
        k = math.sin(t * 2 * math.pi * 1.8 + 1)
        zuba(c, t, 445, jump=40 * abs(k), lh=(-130, -60 - 90 * k), rh=(130, -60 + 90 * k),
             lf=(-60 - 15 * k, 150), rf=(60 - 15 * k, 150 - max(0, 30 * k)), expr="laugh")

    # ===================== BAKAME =====================
    BX = BX0
    if t < s["picnic"]:
        w = math.sin(t * 2 * math.pi * 2.2) * 35
        bak(c, t, BX, facing=-1, rh=(110 + w, -140), expr="happy")
    elif t < s["hyena"]:
        lt = t - s["picnic"]
        j = 55 * abs(math.sin(lt * math.pi * 2.0)) if lt < 2.4 else 0
        bak(c, t, BX, facing=-1, jump=j, lh=(-100, -110), rh=(100, -110), expr="laugh" if lt < 2.4 else "happy",
            talk=2.4 < lt < 4.2, look=(1, 0))
    elif t < s["think"]:
        if t < GRAB_T + 0.6:
            bak(c, t, BX, facing=-1, expr="surprised", ears=0.0, jump=70 * math.sin(math.pi * clamp((t - GRAB_T) / 0.5)),
                lh=(-110, -120), rh=(110, -120), look=(1, 0))
        else:
            bak(c, t, BX, facing=-1, expr="surprised" if t < 12.5 else "happy", ears=0.5, look=(1, 0),
                lh=(-60, 60), rh=(60, 60))
    elif t < DIVE_T:
        lt = t - s["think"]
        if lt < 1.5:        # hmm... taps chin
            tap = 12 * math.sin(t * 16)
            bak(c, t, BX, facing=-1, expr="happy", look=(-0.5, -1), rh=(60, -40 + tap), lh=(-60, 70))
        elif lt < 3.0:      # idea! jump
            q = lt - 1.5
            bak(c, t, BX, facing=-1, expr="laugh", jump=80 * math.sin(math.pi * clamp(q / 0.5)), rh=(70, -190), lh=(-90, -100))
            bulb(c, BX - 10, FY - 120 - 560, pop(q, 0.35))
        elif t < s["pond"] + 1.5:   # "Look in the pond!" points down
            bak(c, t, BX, facing=-1, expr="happy", talk=True, rh=(170, 40 + 10 * math.sin(t * 12)), lh=(-70, 60), look=(1, 0.5))
        else:               # watches, giggles behind paw
            q = t - (s["pond"] + 1.5)
            gig = q > 4.0
            bak(c, t, BX, facing=-1, expr="laugh" if gig else "happy", look=(1, 0.6),
                rh=(60, -80 + 6 * math.sin(t * 25)) if gig else (60, 70), lh=(-60, 70))
    elif t < s["share"]:
        q = t - DIVE_T
        catch = 29.0
        if t < catch:       # basket flying to Bakame
            p = clamp((t - DIVE_T - 0.05) / (catch - DIVE_T - 0.05))
            x0, y0 = hy_basket_pos(HY_POND_X, HY_POND_Y)
            bxp, byp = BX, BAK_BASKET_Y
            bak(c, t, BX, facing=-1, expr="surprised", lh=(-80, -60), rh=(80, -60), look=(1, -0.5))
            basket(c, lerp(x0, bxp, p), lerp(y0, byp, p) - 620 * math.sin(math.pi * p), 0.9, 6.28 * p)
        else:
            q = t - catch
            sq = max(0, 0.6 - q * 3)
            j = 40 * abs(math.sin(q * math.pi * 1.5)) if q > 0.4 and t < CLIMB_T else 0
            bak(c, t, BX, facing=-1, expr="laugh" if t < CLIMB_T + 1.5 else "happy", **BAK_HOLD,
                squash=sq, jump=j, look=(1, 0.3))
            basket(c, BX, BAK_BASKET_Y - j, 0.9)
    else:
        lt = t - s["share"]
        BX2 = 760
        if lt < 1.2:
            p = ease_in_out(lt / 1.2)
            x = lerp(BX, BX2, p)
            k = math.sin(lt * 10)
            bak(c, t, x, facing=-1, expr="happy", **BAK_HOLD, jump=12 * abs(k), look=(1, 0))
            basket(c, x, BAK_BASKET_Y - 12 * abs(k), 0.9)
        elif t < s["lesson"]:
            q = lt - 1.2
            p = clamp(q / 0.4)
            bx_ = BX2 + 115
            basket(c, lerp(BX2, bx_, p), lerp(BAK_BASKET_Y, FY - 40, p), 0.9 * lerp(1, 0.9, p))
            bak(c, t, BX2, facing=-1, expr="laugh" if q > 0.6 else "happy", look=(1, 0),
                lh=(-110, -140) if q > 0.6 else (-70, 40), rh=(110, -140) if q > 0.6 else (100, 60),
                jump=25 * abs(math.sin(t * 6)) if q > 0.6 else 0, talk=t > 41.0)
        else:
            basket(c, BX2 + 115, FY - 40, 0.81)
            k = math.sin(t * 2 * math.pi * 1.8 + 2)
            bak(c, t, BX2, facing=-1, jump=40 * abs(k), lh=(-110, -100 - 60 * k), rh=(110, -100 + 60 * k), expr="laugh")
    draw_hyena()

# ---------------- text ----------------
ZUBA_COL = (255, 210, 40)
BAK_COL = (255, 215, 170)
HY_COL = (255, 150, 110)

def text_layer(c, t):
    def cap(txt, start, end, y=330, size=100, fill=(255, 255, 255)):
        if start <= t < end:
            draw_text(c, txt, W / 2, y, size, scale=pop(t - start, 0.35), fill=fill)
    s = S
    if t < s["picnic"]:
        draw_text(c, "Zuba Stories", W / 2, 250, 140, scale=pop(t - 0.1, 0.5), fill=(255, 200, 40))
        draw_text(c, "Bakame and the", W / 2, 440, 100, scale=pop(t - 0.6, 0.4), fill=BAK_COL)
        draw_text(c, "Greedy Hyena!", W / 2, 570, 115, scale=pop(t - 0.8, 0.4), fill=HY_COL)
        return
    p0 = s["picnic"]
    cap("Picnic time!", p0 + 0.1, p0 + 2.4, size=110, fill=ZUBA_COL)
    cap("Fruit for everyone!", p0 + 2.4, s["hyena"], size=92, fill=BAK_COL)
    # hyena arrives
    if s["hyena"] + 0.1 <= t < GRAB_T:
        draw_text(c, "STOMP! STOMP!", W / 2, 330, 110, scale=pop(t - s["hyena"] - 0.1, 0.3), fill=HY_COL)
    if GRAB_T <= t < GRAB_T + 0.8:
        p = t - GRAB_T
        burst(c, 330, 1080, 150 * pop(p, 0.2), (1, 0.85, 0.3))
        draw_text(c, "GRAB!", 330, 1080, 90, scale=pop(p, 0.2), fill=(255, 255, 255), sw=12)
    cap("MINE! ALL MINE!", GRAB_T + 0.3, 12.5, size=112, fill=HY_COL)
    cap("Hey! It's for sharing!", 12.5, 14.0, size=88, fill=ZUBA_COL)
    cap("No! Hee hee hee!", 14.0, s["think"], size=104, fill=HY_COL)
    th = s["think"]
    cap("Hmm...", th + 0.1, th + 1.5, size=130, fill=BAK_COL)
    cap("I have an idea!", th + 1.5, th + 3.0, size=104, fill=BAK_COL)
    cap("Hyena! Look in", th + 3.0, s["pond"] + 1.5, size=100, fill=BAK_COL)
    cap("the pond!", th + 3.15, s["pond"] + 1.5, y=460, size=100, fill=BAK_COL)
    pd = s["pond"] + 1.5
    cap("Huh?", pd + 0.2, pd + 1.5, size=130, fill=HY_COL)
    cap("ANOTHER hyena?!", pd + 1.5, pd + 3.3, size=104, fill=HY_COL)
    cap("With MORE food!", pd + 1.8, pd + 3.3, y=460, size=90, fill=HY_COL)
    cap("I want THAT too!", pd + 3.3, pd + 5.0, size=100, fill=HY_COL)
    cap("GRRRR!", pd + 5.0, DIVE_T, size=150, fill=HY_COL)
    if WATER_T <= t < WATER_T + 1.3:
        p = t - WATER_T
        burst(c, W / 2, 400, 230 * pop(p, 0.2), (0.6, 0.88, 1.0))
        draw_text(c, "SPLASH!", W / 2, 400, 135, scale=pop(p, 0.2), fill=(255, 255, 255), sw=14)
    if 28.3 <= t < WATER_T:
        draw_text(c, "Oops!", 870, 800, 90, scale=pop(t - 28.3, 0.2), fill=BAK_COL)
    cap("Blub blub!", POP_T + 0.2, CLIMB_T, size=110, fill=(170, 220, 255))
    cap("It was just ME!", 32.5, 34.3, size=100, fill=HY_COL)
    cap("I'm so hungry...", 34.3, s["share"], size=96, fill=HY_COL)
    sh = s["share"]
    cap("Come! Let's share!", sh + 0.1, sh + 2.6, size=96, fill=ZUBA_COL)
    if sh + 2.9 <= t < s["lesson"]:
        draw_text(c, "Thank you!", W / 2, 330, 110, scale=pop(t - (sh + 2.9), 0.35), fill=HY_COL)
        draw_text(c, "Murakoze!", W / 2, 470, 100, scale=pop(t - (sh + 3.1), 0.35), fill=(255, 240, 140))
    if t >= sh + 2.9:
        confetti_t0 = sh + 2.9
        E2.confetti(c, t, confetti_t0)
    if t >= s["lesson"]:
        p = t - s["lesson"]
        draw_text(c, "Sharing", W / 2, 280, 130, scale=pop(p, 0.35), fill=(140, 255, 160), sw=14)
        draw_text(c, "is caring!", W / 2, 420, 120, scale=pop(p - 0.2, 0.35), fill=(140, 255, 160), sw=14)
        draw_text(c, "Be kind. Be clever!", W / 2, 570, 80, scale=pop(p - 1.6, 0.35), fill=BAK_COL)
        draw_text(c, "Subscribe for more", W / 2, 700, 74, scale=pop(p - 3.0, 0.35))
        draw_text(c, "Zuba Stories!", W / 2, 805, 88, scale=pop(p - 3.2, 0.35), fill=(255, 200, 40))

# ---------------- frame ----------------
BG = FG = None
def frame(t):
    global BG, FG
    if BG is None: BG, FG = make_bg(), make_fg()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_surface(BG); c.paint()
    c.save(); c.translate(860, 780); c.scale(0.7, 0.7); c.translate(-930, -1000); M.sun(c, t); c.restore()
    c.set_source_surface(FG); c.paint()
    pond_overlay(c, t)
    if WATER_T <= t < CLIMB_T:
        rings(c, t, WATER_T, POND[0], POND[1], 3)
    characters(c, t)
    splash(c, t, WATER_T)
    text_layer(c, t)
    if t < 0.3:
        c.set_source_rgba(1, 1, 1, 1 - t / 0.3); c.paint()
    if t > TOTAL - 0.5:
        c.set_source_rgba(1, 1, 1, clamp((t - (TOTAL - 0.5)) / 0.5)); c.paint()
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
