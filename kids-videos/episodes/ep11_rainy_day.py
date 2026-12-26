"""Zuba Stories Ep 11 - Zuba's Rainy Day.
A sunny day - "Muraho!" - then RUMBLE! "Imvura!" (Rain!). Brrr, so wet! Zuba opens her big
umbrella - POP! - nice and dry... WHOOSH! The wind flips it inside out (FLIP!), she fixes it
(Phew!), it flips AGAIN ("Not again!"), then a BIG gust lifts her off her feet - Whoaaa! - she
lets go and the umbrella sails away and lands upside down in a puddle: a boat! Little Frog hops
in - "Ribbit!" - "A frog boat!". Puddle jumping: Rimwe (splash), Kabiri (SPLASH), Gatatu (SUPER
SPLASH)! Frog: "My turn!" - one tiny frog, one GIANT SPLOOSH that soaks Zuba. Ha ha ha!
They dance in the rain, the sun and a rainbow come out - "WOW!". Zuba picks up her umbrella,
flips it over her head... SPLOOSH, all the rain water pours on her. Ha ha! Oops!
Lesson: rainy days can be fun days!"""
import math, subprocess, sys, os
import numpy as np
import cairocffi as cairo
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as M
from common import W, H, FPS, INK, clamp, pop, ease_in_out, frog
import ep01_last_banana as E1
from ep01_last_banana import zuba, burst, lerp, keys

FY = E1.FY   # 1530, Zuba's feet line

def draw_text(c, txt, cx, cy, size, scale=1.0, alpha=1.0, maxw=1010, **kw):
    """common.draw_text, shrunk to fit the 1080 px width"""
    w = M.text_surface(txt, size, **kw)[1]
    M.draw_text(c, txt, cx, cy, size, scale=scale * min(1.0, maxw / w), alpha=alpha, **kw)

# ---------------- timeline ----------------
S = dict(title=0.0, rain=3.5, umb=8.0, wind=10.8, frog=18.4, puddle=21.6, fsplash=27.0,
         dance=30.6, sun=34.0, pour=37.4, lesson=42.2)
TOTAL = 48.0
THUNDER = 3.8
POP_T = 8.7
FLIP1, BACK, FLIP2, LIFT, LETGO, LAND = 11.2, 12.7, 13.8, 15.2, 16.7, 18.0
FROG_IN = 19.3
JUMPS = (22.8, 24.2, 25.7)          # landings: Rimwe, Kabiri, Gatatu
FROG_LAND = 28.1
GRAB, DUMP = 38.7, 39.25
GUSTS = [(10.8, 12.3), (13.4, 14.9), (15.0, 17.0)]

ZX = 470                 # Zuba's spot
PUD = (540, 1548, 190)   # jumping puddle x, y, radius
BOAT_X, BOAT_Y = 860, 1780   # umbrella boat: tip of the canopy in the water
FROG_FEET = 1708             # frog sitting inside the boat
FROG2_X = 650                # where frog lands in Zuba's puddle
UL = 300                     # umbrella shaft length

ZUBA_COL = (255, 210, 40)
FROG_COL = (175, 255, 120)
WHITE = (255, 255, 255)
SUN_COL = (255, 240, 140)
WATER_COL = (150, 210, 255)

# ---------------- weather ----------------
def darkness(t):
    if t < THUNDER: return 0.0
    if t < S["sun"]: return clamp((t - THUNDER) / 0.7)
    return 1 - clamp((t - S["sun"]) / 1.0)

def rain_amt(t):
    return clamp((t - THUNDER - 0.3) / 0.5) * (1 - clamp((t - S["sun"]) / 0.6))

def gust(t):
    g = 0.0
    for a, b in GUSTS:
        if a <= t < b:
            g = max(g, clamp((t - a) / 0.3) * clamp((b - t) / 0.4))
    return g

def clouds(c, t):
    p = clamp((t - S["rain"]) / 0.8) * (1 - clamp((t - S["sun"]) / 1.2))
    if p <= 0: return
    for k, (x, y, sc, d) in enumerate([(220, 330, 1.4, -1), (760, 280, 1.6, 1), (480, 560, 1.2, -1),
                                       (930, 980, 1.3, 1), (150, 800, 1.0, -1)]):
        xx = x + d * (1 - p) * 900 + 15 * math.sin(t + k) + 25 * gust(t)
        c.save(); c.translate(xx, y); c.scale(sc, sc)
        blobs = [(-90, 20, 70), (0, -20, 95), (95, 15, 75), (0, 40, 70)]
        for dx, dy, r in blobs:
            c.arc(dx, dy, r + 5, 0, 2 * math.pi); c.set_source_rgb(0.3, 0.32, 0.42); c.fill()
        for dx, dy, r in blobs:
            c.arc(dx, dy, r, 0, 2 * math.pi); c.set_source_rgb(0.58, 0.61, 0.72); c.fill()
        c.restore()

def rain(c, t):
    a = rain_amt(t)
    if a <= 0: return
    rng = np.random.default_rng(3)
    sl = 0.18 + 0.9 * gust(t)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(6)
    c.set_source_rgba(0.75, 0.88, 1.0, 0.8 * a)
    for i in range(120):
        x0 = rng.uniform(-900, W + 100); sp = rng.uniform(1500, 2100); ph = rng.uniform(0, 2000)
        y = (ph + t * sp) % 2100 - 100
        x = x0 + y * sl
        c.move_to(x, y); c.line_to(x + 60 * sl, y + 60); c.stroke()
    c.set_line_width(4)
    for i in range(16):
        ph = (t * 2.2 + i * 0.37) % 1
        x = (i * 211) % W; y = 1600 + (i * 53) % 280
        r = 10 + 30 * ph
        c.save(); c.translate(x, y); c.scale(1, 0.35); c.arc(0, 0, r, math.pi, 2 * math.pi); c.restore()
        c.set_source_rgba(0.85, 0.93, 1, a * (1 - ph)); c.stroke()

def wind(c, t):
    g = gust(t)
    if g <= 0: return
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i in range(9):
        y = 650 + i * 120 + 30 * math.sin(i * 2.1)
        x = ((t * 1900 + i * 397) % (W + 700)) - 400
        c.move_to(x, y)
        c.curve_to(x + 120, y - 30, x + 220, y + 30, x + 330, y)
        c.set_source_rgba(1, 1, 1, 0.75 * g); c.set_line_width(9); c.stroke()
    for i in range(6):   # leaves blowing past
        x = ((t * 1500 + i * 271) % (W + 400)) - 200
        y = 900 + i * 140 + 60 * math.sin(t * 5 + i)
        c.save(); c.translate(x, y); c.rotate(t * 8 + i)
        c.scale(1, 0.45); c.arc(0, 0, 30, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.25, 0.65, 0.22, g); c.fill()

def rainbow(c, t):
    a = clamp((t - S["sun"] - 0.4) / 1.2)
    if a <= 0: return
    cols = [(1, 0.3, 0.3), (1, 0.6, 0.2), (1, 0.9, 0.2), (0.4, 0.85, 0.3), (0.3, 0.6, 1), (0.6, 0.4, 0.95)]
    for k, col in enumerate(cols):
        c.arc(W / 2, 1400, 760 - k * 38, math.pi, 2 * math.pi)
        c.set_source_rgba(*col, 0.85 * a); c.set_line_width(40); c.stroke()

def puddle(c, x, y, r, g, t):
    if g <= 0.01: return
    c.save(); c.translate(x, y); c.scale(r * g, 34 * g); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(0.42, 0.62, 0.95, 0.85); c.fill_preserve()
    c.set_source_rgba(0.25, 0.4, 0.75, 0.9); c.set_line_width(5); c.stroke()
    c.save(); c.translate(x - r * 0.35 * g, y - 8 * g); c.scale(r * 0.3 * g, 7 * g); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(1, 1, 1, 0.55); c.fill()
    if rain_amt(t) > 0:   # ripples
        for k in range(3):
            ph = (t * 1.3 + k * 0.33) % 1
            rx = x + ((k * 97) % 140 - 70) * g
            c.save(); c.translate(rx, y); c.scale(1, 0.3); c.arc(0, 0, 10 + 50 * ph, 0, 2 * math.pi); c.restore()
            c.set_source_rgba(1, 1, 1, 0.6 * (1 - ph) * rain_amt(t)); c.set_line_width(3); c.stroke()

def puddles(c, t):
    g = clamp((t - THUNDER - 0.6) / 2.0)
    if t > S["sun"] + 6: g = 1
    puddle(c, PUD[0], PUD[1], PUD[2], g, t)
    puddle(c, BOAT_X - 10, BOAT_Y - 12, 230, g, t)

def splash(c, x, y, p, size):
    """crown of water drops; p = seconds since landing"""
    if p < 0 or p > 1.0: return
    a = 1 - clamp((p - 0.6) / 0.4)
    c.save(); c.translate(x, y); c.scale(1, 0.3)
    c.arc(0, 0, 40 + size * 1.2 * p, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(1, 1, 1, 0.8 * a); c.set_line_width(6); c.stroke()
    n = 16
    for i in range(n):
        ang = math.pi + (i + 0.5) / n * math.pi
        v = size * (0.75 + 0.35 * ((i * 7) % 5) / 4) * 3.0
        dx = math.cos(ang) * v * p * 0.8; dy = math.sin(ang) * v * p * 1.3 + 0.5 * size * 14 * p * p
        r = 9 + size / 22
        c.arc(x + dx, y + dy, r, 0, 2 * math.pi)
        c.set_source_rgba(0.55, 0.78, 1.0, a); c.fill_preserve()
        c.set_source_rgba(0.2, 0.35, 0.7, a); c.set_line_width(3); c.stroke()

def drips(c, t, x, top, amt):
    """water dripping off a soaked Zuba"""
    if amt <= 0: return
    for i in range(9):
        ph = (t * 1.4 + i * 0.29) % 1
        dx = (-110 + i * 28) + 8 * math.sin(i)
        y0 = top + 60 + (i % 3) * 90
        y = y0 + ph * 260
        c.save(); c.translate(x + dx, y); c.scale(1, 1.4); c.arc(0, 0, 9, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.55, 0.8, 1.0, amt * (1 - ph)); c.fill_preserve()
        c.set_source_rgba(0.2, 0.35, 0.7, amt * (1 - ph)); c.set_line_width(2.5); c.stroke()

# ---------------- umbrella ----------------
RED, YEL = (0.95, 0.27, 0.32), (1.0, 0.85, 0.2)

def umbrella(c, hx, hy, ang=0.0, open_=1.0, f=1.0, water=0.0, R=230):
    """(hx, hy) = hand on the shaft. f=1 normal dome, f=-1 blown inside out."""
    c.save(); c.translate(hx, hy); c.rotate(ang)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    L = UL
    # shaft + hook handle
    c.move_to(0, 40); c.line_to(0, -L)
    c.set_source_rgb(*INK); c.set_line_width(16); c.stroke_preserve()
    c.set_source_rgb(0.55, 0.35, 0.2); c.set_line_width(8); c.stroke()
    c.arc_negative(22, 40, 22, math.pi, 0.0)
    c.set_source_rgb(*INK); c.set_line_width(18); c.stroke_preserve()
    c.set_source_rgb(0.55, 0.35, 0.2); c.set_line_width(10); c.stroke()
    f = math.copysign(max(abs(f), 0.45), f if f != 0 else 1)
    yr = -L + (150 + 230 * (1 - open_)) * f
    Rr = R * (0.08 + 0.92 * open_) * (1.12 if f < 0 else 1.0)
    n = 6
    pts = [(-Rr + 2 * Rr * i / n, yr) for i in range(n + 1)]
    def rib(p, back=False):
        x, y = p
        c1 = (x * 0.55, -L); c2 = (x * 0.97, -L + (y + L) * 0.35)
        if back: c.curve_to(*c2, *c1, 0, -L)
        else: c.curve_to(*c1, *c2, x, y)
    for i in range(n):
        c.move_to(0, -L); rib(pts[i])
        mx = (pts[i][0] + pts[i + 1][0]) / 2
        c.curve_to(mx - Rr / n * 0.4, yr - 34 * f, mx + Rr / n * 0.4, yr - 34 * f, *pts[i + 1])
        rib(pts[i + 1], back=True); c.close_path()
        col = RED if i % 2 == 0 else YEL
        if f < 0: col = tuple(v * 0.85 for v in col)
        c.set_source_rgb(*col); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    # knob on top
    c.arc(0, -L - 16 * (1 if f >= 0 else -1), 14, 0, 2 * math.pi)
    c.set_source_rgb(*YEL); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    if water > 0.01:   # rain water collected in the upside-down canopy
        c.save(); c.translate(0, yr - 22); c.scale(Rr * 0.9, 22); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.45, 0.68, 1.0, 0.9 * water); c.fill_preserve()
        c.set_source_rgba(0.2, 0.35, 0.7, water); c.set_line_width(4); c.stroke()
    c.restore()

def flip_f(t):
    """canopy shape during the windy bit"""
    if t < FLIP1: return 1.0
    if t < BACK: return lerp(1, -1, clamp((t - FLIP1) / 0.2))
    if t < FLIP2: return lerp(-1, 1, clamp((t - BACK) / 0.2))
    if t < LETGO + 0.3: return lerp(1, -1, clamp((t - FLIP2) / 0.2))
    return lerp(-1, 1, clamp((t - LETGO - 0.5) / 0.12))

# ---------------- characters ----------------
def walk(t, speed=2.2):
    k = math.sin(t * speed * 2 * math.pi)
    return dict(lf=(-35 + 30 * k, 150), rf=(35 - 30 * k, 150), jump=abs(k) * 10)

def hand_pos(x, rh, jump=0.0, drop=0.0):
    return (x + rh[0], FY - 270 + rh[1] - jump + drop)

def wetness(t):
    a = 0.0
    if FROG_LAND + 0.15 <= t: a = 1 - clamp((t - S["sun"] - 1.0) / 1.5)
    if t >= DUMP + 0.3: a = 1.0
    return a

def zuba_frame(c, t):
    """draws Zuba, returns the umbrella she holds as (hx, hy, ang, open, f, water) or None"""
    U = None
    s = S
    if t < s["rain"]:
        w = math.sin(t * 2 * math.pi * 2.5) * 40
        zuba(c, t, ZX, rh=(130 + w, -150), expr="happy")
    elif t < s["umb"]:
        lt = t - s["rain"]
        if t < THUNDER + 0.6:
            zuba(c, t, ZX, expr="surprised", look=(0, -1), jump=40 * max(0, math.sin(math.pi * clamp((t - THUNDER) / 0.4))))
        elif t < 6.0:
            zuba(c, t, ZX, expr="surprised", look=(0, -1), lh=(-120, -60), rh=(120, -60))
        else:   # shivering, hugging herself
            k = 5 * math.sin(t * 50)
            zuba(c, t, ZX + k, expr="ouch", lh=(40, 30), rh=(-40, 30))
    elif t < s["wind"]:
        lt = t - s["umb"]
        rh = (keys(lt, [(0, 110), (0.5, 130)]), keys(lt, [(0, 40), (0.5, -140)]))
        zuba(c, t, ZX, rh=rh, expr="happy" if t >= POP_T else "surprised", look=(0.3, -1))
        hx, hy = hand_pos(ZX, rh)
        U = (hx, hy, 0.0, clamp((t - POP_T) / 0.18) if t >= POP_T else 0.0, 1.0, 0.0)
    elif t < LETGO:
        g = gust(t)
        x = ZX + 40 * g
        jig = 0.0
        if BACK - 0.5 <= t < BACK: jig = 25 * math.sin(t * 45)   # shake it back the right way
        if t < LIFT:
            rh = (130 + 30 * g + jig, -140 - 10 * g)
            expr = "surprised" if FLIP1 <= t < BACK or t >= FLIP2 else "happy"
            if BACK <= t < FLIP2 - 0.4: expr = "laugh"
            zuba(c, t, x, rh=rh, lh=(-90, 60 - 60 * g), rot=0.12 * g, expr=expr, look=(1, -1),
                 lf=(-55 + 25 * g, 150), rf=(55 + 25 * g, 150))
            hx, hy = hand_pos(x, rh)
            U = (hx, hy, 0.35 * g + 0.04 * math.sin(t * 20) * g, 1.0, flip_f(t), 0.0)
        else:   # lifted off her feet!
            p = t - LIFT
            j = keys(p, [(0, 0), (0.4, 110), (1.5, 150)]) + 15 * math.sin(t * 9)
            x = ZX + 40 + 50 * clamp(p / 1.5)
            k = math.sin(t * 14)
            rh = (110, -200)
            zuba(c, t, x, jump=j, rh=rh, lh=(-60, -190), rot=0.15 * math.sin(t * 6), expr="surprised", look=(0, -1),
                 lf=(-40 + 30 * k, 140), rf=(40 - 30 * k, 140))
            hx, hy = hand_pos(x, rh, j)
            U = (hx, hy, 0.3 + 0.1 * math.sin(t * 8), 1.0, -1.0, 0.0)
    elif t < s["frog"]:
        p = t - LETGO
        x = ZX + 90
        if p < 0.35:
            j = lerp(150, 0, (p / 0.35) ** 2)
            zuba(c, t, x, jump=j, expr="surprised", lh=(-120, -120), rh=(120, -120))
        else:
            q = p - 0.35
            sq = max(0, 0.7 - q * 3)
            zuba(c, t, x, squash=sq, expr="ouch" if q < 0.5 else "surprised", look=(1, -0.5),
                 rh=(140, -100) if q > 0.5 else None)
    elif t < s["puddle"]:
        lt = t - s["frog"]
        x = keys(lt, [(0, ZX + 90), (1.0, ZX + 90), (2.0, ZX)])
        expr = "surprised" if lt < 1.1 else "laugh"
        zuba(c, t, x, expr=expr, look=(1, 0), **(walk(t) if 1.0 < lt < 2.0 else {}),
             rh=(110, -40 + 6 * math.sin(t * 30)) if lt > 1.1 else None)
    elif t < s["fsplash"]:
        x = ZX; j = 0; sq = 0
        heights = (110, 170, 240)
        expr = "happy"; lh = rh = None; lf = rf = None
        for i, L in enumerate(JUMPS):
            if L - 0.75 <= t < L:
                q = (t - (L - 0.75)) / 0.75
                if q < 0.25: sq = 0.5 * math.sin(math.pi * q / 0.25)
                else:
                    j = heights[i] * math.sin(math.pi * (q - 0.25) / 0.75)
                    lh, rh = (-110, -170), (110, -170)
                    lf, rf = (-40, 120), (40, 120)
                expr = "laugh"
            elif L <= t < L + 0.35:
                sq = 0.6 * (1 - (t - L) / 0.35); expr = "laugh"; lh, rh = (-130, -20), (130, -20)
        zuba(c, t, x, jump=j, squash=sq, expr=expr, lh=lh, rh=rh, lf=lf, rf=rf, look=(0, 1))
    elif t < s["dance"]:
        if t < FROG_LAND:
            zuba(c, t, ZX, expr="happy", look=(1, -0.3))
        elif t < FROG_LAND + 0.6:
            zuba(c, t, ZX, expr="surprised", squash=0.3 * (1 - (t - FROG_LAND) / 0.6), lh=(-120, -40), rh=(120, -40))
        else:
            sh = 6 * math.sin(t * 30)
            zuba(c, t, ZX, expr="laugh", lh=(-110, -40 + sh), rh=(110, -40 + sh))
    elif t < s["pour"]:
        if t < s["sun"]:   # dance in the rain
            k = math.sin((t - s["dance"]) * 2 * math.pi * 1.1)
            zuba(c, t, ZX, jump=40 * abs(k), lh=(-120, -170 if k > 0 else 40), rh=(120, 40 if k > 0 else -170),
                 rot=0.12 * k, expr="laugh")
        else:
            lt = t - s["sun"]
            zuba(c, t, ZX, expr="surprised" if lt < 1.2 else "happy", look=(0, -1),
                 lh=(-120, -150) if lt > 0.5 else None, rh=(120, -150) if lt > 0.5 else None,
                 jump=50 * max(0, math.sin(math.pi * clamp((lt - 0.6) / 0.5))))
    elif t < s["lesson"]:
        lt = t - s["pour"]
        WX = 720
        if t < GRAB:
            x = keys(lt, [(0, ZX), (1.1, WX)])
            zuba(c, t, x, expr="happy", look=(1, 0.5), **(walk(t) if lt < 1.1 else {}),
                 rh=(keys(lt, [(0.9, 90), (1.3, 140)]), keys(lt, [(0.9, 110), (1.3, 220)])))
            if t >= GRAB - 0.1:
                pass
        else:
            p = clamp((t - GRAB) / (DUMP - GRAB))
            rh = (lerp(140, 130, ease_in_out(p)), lerp(220, -150, ease_in_out(p)))
            q = t - DUMP
            if t < DUMP:
                zuba(c, t, WX, rh=rh, expr="happy", look=(0.5, -1))
            elif q < 0.6:
                zuba(c, t, WX, rh=rh, expr="surprised", squash=0.35 * max(0, 1 - (q - 0.25) / 0.35) if q > 0.25 else 0)
            else:
                sh = 5 * math.sin(t * 30)
                zuba(c, t, WX, rh=rh, lh=(-110, -40 + sh), expr="laugh")
            hx, hy = hand_pos(WX, rh)
            ang = lerp(math.pi, 0.0, ease_in_out(p))
            U = (hx, hy, ang, 1.0, 1.0, 1.0 - clamp((t - DUMP + 0.15) / 0.2))
    else:   # lesson
        rh = (130, -150)
        zuba(c, t, 720, rh=rh, expr="happy", lh=(-120, -100 + 20 * math.sin(t * 6)))
        hx, hy = hand_pos(720, rh)
        U = (hx, hy, 0.0, 1.0, 1.0, 0.0)
    return U

def frog_frame(c, t):
    s = S
    if t < s["frog"]: return
    if t < FROG_IN:   # two hops in from the right, into the boat
        p = t - s["frog"]
        hops = [(0.0, 1180, 1760, 1030, 1760), (0.5, 1030, 1760, BOAT_X - 10, FROG_FEET)]
        for (t0, x0, y0, x1, y1) in hops:
            if t0 <= p < t0 + 0.5 or (t0 == 0.5 and p >= 0.5):
                q = clamp((p - t0) / 0.45)
                x = lerp(x0, x1, q); y = lerp(y0, y1, q) - 150 * math.sin(math.pi * q)
                frog(c, t, x, y, facing=-1, leap=math.sin(math.pi * q), expr="happy")
        return
    if t < s["fsplash"]:   # sitting in the boat
        cr = max(0, math.sin(math.pi * clamp((t - FROG_IN) / 0.6)))
        cr = max(cr, max(0, math.sin(math.pi * clamp((t - 23.5) / 0.5))))
        bob = 6 * math.sin(t * 3)
        frog(c, t, BOAT_X - 10, FROG_FEET + bob, facing=-1, croak=cr,
             expr="laugh" if 20.0 < t < 21.6 else "happy", look=(-1, 0), squash=0.4 * max(0, 1 - (t - FROG_IN) / 0.3))
        return
    if t < FROG_LAND:   # crouch, then a big jump into Zuba's puddle
        if t < s["fsplash"] + 0.5:
            cr = math.sin(math.pi * clamp((t - s["fsplash"]) / 0.5))
            frog(c, t, BOAT_X - 10, FROG_FEET, facing=-1, croak=cr, expr="happy", look=(-1, 0))
        else:
            q = clamp((t - s["fsplash"] - 0.5) / (FROG_LAND - s["fsplash"] - 0.5))
            x = lerp(BOAT_X - 10, FROG2_X, q); y = lerp(FROG_FEET, PUD[1] + 5, q) - 420 * math.sin(math.pi * q)
            frog(c, t, x, y, facing=-1, leap=math.sin(math.pi * q), rot=-0.4 * (1 - 2 * q), expr="laugh")
        return
    if t < s["dance"]:
        q = t - FROG_LAND
        frog(c, t, FROG2_X, PUD[1] + 5, facing=-1, squash=0.5 * max(0, 1 - q / 0.3),
             expr="laugh" if q > 0.4 else "surprised", croak=max(0, math.sin(math.pi * clamp((q - 0.4) / 0.5))))
        return
    if t < s["pour"]:
        k = abs(math.sin((t - s["dance"]) * 2 * math.pi * 0.55))
        if t < s["sun"]:
            frog(c, t, FROG2_X, PUD[1] + 5, facing=-1, jump=90 * k, leap=k, expr="laugh")
        else:
            frog(c, t, FROG2_X, PUD[1] + 5, facing=-1, expr="surprised" if t < s["sun"] + 1.4 else "happy", look=(0, -1))
        return
    # the pour gag + ending: frog watches, laughs
    q = clamp((t - s["pour"]) / 0.55)   # hops out of Zuba's way
    if q < 1:
        frog(c, t, lerp(FROG2_X, 280, q), lerp(PUD[1] + 5, 1700, q) - 200 * math.sin(math.pi * q),
             facing=1, leap=math.sin(math.pi * q), expr="happy")
        return
    laugh = DUMP + 0.4 <= t < s["lesson"] or t >= s["lesson"] + 1.0
    hop = 50 * abs(math.sin(t * 7)) if laugh else 0
    frog(c, t, 280, 1700, facing=1, jump=hop, expr="laugh" if laugh else "happy", look=(1, -0.5),
         croak=0.8 * abs(math.sin(t * 7)) if laugh else 0)

def boat(c, t):
    """the umbrella after it flew away: flight, then floating upside down in the puddle"""
    if t < LETGO or t >= GRAB: return
    hx1, hy1 = BOAT_X, BOAT_Y - UL
    if t < LAND:
        q = clamp((t - LETGO) / (LAND - LETGO))
        x = lerp(ZX + 200, hx1, q) + 120 * math.sin(math.pi * q)
        y = lerp(FY - 620, hy1, q) - 650 * math.sin(math.pi * q)
        ang = lerp(0.3, math.pi * 3, ease_in_out(q))
        umbrella(c, x, y, ang, 1.0, flip_f(t))
    else:
        bob = 5 * math.sin(t * 3)
        rock = 0.05 * math.sin(t * 2.2)
        q = t - LAND
        dip = 30 * math.exp(-q * 5) * math.cos(q * 18)
        water = clamp((t - LAND) / 6.0)
        umbrella(c, hx1, hy1 + bob + dip, math.pi + rock, 1.0, 1.0, water)

# ---------------- frame ----------------
BG = None

def frame(t):
    global BG
    if BG is None: BG = M.make_background()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    sx = sy = 0
    if THUNDER <= t < THUNDER + 0.5:
        k = 1 - (t - THUNDER) / 0.5; sx = 14 * k * math.sin(t * 80); sy = 10 * k * math.cos(t * 70)
    if FROG_LAND <= t < FROG_LAND + 0.35:
        k = 1 - (t - FROG_LAND) / 0.35; sy = 16 * k * math.sin(t * 90)
    c.set_source_rgb(0.45, 0.78, 1.0); c.paint()
    c.translate(sx, sy)
    c.set_source_surface(BG); c.paint()
    if darkness(t) < 0.6: M.sun(c, t)
    d = darkness(t)
    if d > 0:
        c.set_source_rgba(0.12, 0.16, 0.35, 0.35 * d); c.paint()
    if THUNDER <= t < THUNDER + 0.25:   # lightning flash
        c.set_source_rgba(1, 1, 0.9, 0.6 * (1 - (t - THUNDER) / 0.25)); c.paint()
    clouds(c, t)
    rainbow(c, t)
    puddles(c, t)
    if t >= LAND: boat(c, t)
    frog_frame(c, t)
    U = zuba_frame(c, t)
    if U: umbrella(c, *U)
    if t < LAND: boat(c, t)
    # Zuba is soaked
    zx = 720 if t >= S["pour"] + 1.1 else ZX
    drips(c, t, zx, FY - 500, wetness(t))
    # splashes
    for i, L in enumerate(JUMPS):
        splash(c, PUD[0] - 30, PUD[1], t - L, (90, 140, 210)[i])
    splash(c, FROG2_X - 20, PUD[1], t - FROG_LAND, 330)
    if t >= LAND: splash(c, BOAT_X, BOAT_Y - 20, t - LAND, 120)
    # water pouring out of the umbrella onto Zuba's head
    if DUMP - 0.05 <= t < DUMP + 0.6:
        q = t - DUMP + 0.05
        a = 1 - clamp((q - 0.4) / 0.25)
        for i in range(26):
            ph = (i * 0.37) % 1
            y = 940 + (q * 1500 + ph * 300) % 360
            if y > 1250: continue
            x = 770 + ((i * 53) % 260 - 130)
            c.save(); c.translate(x, y); c.scale(1, 1.6); c.arc(0, 0, 15, 0, 2 * math.pi); c.restore()
            c.set_source_rgba(0.5, 0.75, 1.0, 0.9 * a); c.fill()
    if DUMP + 0.25 <= t < DUMP + 1.2:
        splash(c, 740, FY - 380, t - DUMP - 0.25, 140)
    rain(c, t)
    wind(c, t)
    text_layer(c, t)
    if t < 0.3:
        c.set_source_rgba(1, 1, 1, 1 - t / 0.3); c.paint()
    if t > TOTAL - 0.5:
        c.set_source_rgba(1, 1, 1, clamp((t - (TOTAL - 0.5)) / 0.5)); c.paint()
    s.flush()
    return np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4).copy()

def text_layer(c, t):
    def cap(txt, start, end, y=330, size=100, fill=WHITE):
        if start <= t < end:
            draw_text(c, txt, W / 2, y, size, scale=pop(t - start, 0.35), fill=fill)
    def boom(txt, t0, x, y, r, size, col, fill, dur=1.0):
        if t0 <= t < t0 + dur:
            p = t - t0
            burst(c, x, y, r * pop(p, 0.2), col)
            draw_text(c, txt, x, y, size, scale=pop(p, 0.2), fill=fill, sw=12)
    s = S
    if t < s["rain"]:
        draw_text(c, "Zuba Stories", W / 2, 260, 140, scale=pop(t - 0.1, 0.5), fill=(255, 200, 40))
        draw_text(c, "Zuba's", W / 2, 450, 110, scale=pop(t - 0.6, 0.4), fill=ZUBA_COL)
        draw_text(c, "Rainy Day!", W / 2, 585, 125, scale=pop(t - 0.8, 0.4) * (1 + 0.04 * math.sin(t * 12)), fill=WHITE)
        cap("Muraho!", 1.4, s["rain"], y=760, size=100, fill=ZUBA_COL)
        return
    boom("RUMBLE!", THUNDER, W / 2, 360, 250, 140, (0.7, 0.75, 0.95), (230, 235, 255))
    cap("Imvura!", 4.9, 6.0, size=140, fill=WATER_COL)
    cap("(Rain!)", 5.1, 6.0, y=480, size=84)
    cap("Brrr!", 6.0, s["umb"], size=130, fill=WATER_COL)
    cap("I'm getting WET!", 6.3, s["umb"], y=470, size=100)
    cap("My umbrella!", s["umb"] + 0.1, POP_T, size=110, fill=ZUBA_COL)
    boom("POP!", POP_T, 820, 560, 140, 110, (1, 0.9, 0.4), (255, 90, 90), 0.8)
    cap("Nice and dry!", POP_T + 0.6, s["wind"], size=110, fill=ZUBA_COL)
    cap("WHOOSH!", s["wind"], FLIP1, size=140, fill=WHITE)
    boom("FLIP!", FLIP1, 760, 600, 150, 120, (1, 0.8, 0.3), (255, 255, 255), 0.9)
    cap("Oh no!", FLIP1 + 0.5, BACK - 0.6, size=130, fill=ZUBA_COL)
    cap("Shake shake!", BACK - 0.6, BACK, size=110)
    cap("Phew!", BACK + 0.1, FLIP2 - 0.4, size=130, fill=ZUBA_COL)
    cap("WHOOSH!", FLIP2 - 0.4, FLIP2, size=140)
    boom("FLIP!", FLIP2, 760, 600, 150, 120, (1, 0.8, 0.3), (255, 255, 255), 0.9)
    cap("Not AGAIN!", FLIP2 + 0.4, LIFT, size=120, fill=ZUBA_COL)
    cap("Whoa! Whoaaa!", LIFT + 0.2, LETGO, size=120, fill=ZUBA_COL)
    boom("BUMP!", LETGO + 0.35, ZX + 220, 1350, 110, 76, (1, 0.85, 0.3), (255, 140, 60), 0.8)
    cap("Come back!", LETGO + 0.6, LAND, size=120, fill=ZUBA_COL)
    boom("PLOP!", LAND, BOAT_X, 1300, 130, 100, (0.6, 0.85, 1.0), (255, 255, 255), 0.9)
    cap("A boat?!", LAND + 0.3, s["frog"] + 0.6, size=120, fill=ZUBA_COL)
    cap("Ribbit!", FROG_IN, FROG_IN + 1.0, size=140, fill=FROG_COL)
    cap("Ha ha!", 20.0, s["puddle"], size=120, fill=ZUBA_COL)
    cap("A frog boat!", 20.2, s["puddle"], y=470, size=110, fill=ZUBA_COL)
    cap("Puddle jumping!", s["puddle"] + 0.1, JUMPS[0] - 0.1, size=110, fill=WATER_COL)
    for i, (L, word, sp) in enumerate(zip(JUMPS, ("Rimwe!", "Kabiri!", "Gatatu!"),
                                          ("Splash!", "SPLASH!", "SUPER SPLASH!"))):
        cap(word, L - 0.7, L + 0.7, size=130, fill=SUN_COL)
        cap(sp, L, L + 0.9, y=480 + i * 10, size=100 + i * 12, fill=WATER_COL)
    cap("Ribbit! My turn!", s["fsplash"], FROG_LAND, size=110, fill=FROG_COL)
    boom("SPLOOSH!", FROG_LAND, W / 2, 420, 270, 150, (0.6, 0.85, 1.0), (255, 255, 255), 1.1)
    cap("Ha ha ha!", FROG_LAND + 1.1, s["dance"], size=130, fill=ZUBA_COL)
    cap("Rain is FUN!", s["dance"] + 0.2, s["sun"], size=120, fill=WATER_COL)
    cap("Splish! Splash!", s["dance"] + 1.2, s["sun"], y=470, size=100, fill=SUN_COL)
    cap("WOW!", s["sun"] + 0.6, s["pour"], size=150, fill=SUN_COL)
    cap("A rainbow!", s["sun"] + 1.0, s["pour"], y=480, size=120, fill=(255, 170, 200))
    cap("My umbrella!", s["pour"] + 0.2, DUMP, size=110, fill=ZUBA_COL)
    boom("SPLOOSH!", DUMP + 0.25, W / 2, 420, 250, 150, (0.6, 0.85, 1.0), (255, 255, 255), 1.0)
    cap("Ha ha! Oops!", DUMP + 1.25, s["lesson"], size=120, fill=ZUBA_COL)
    cap("Ribbit ribbit!", DUMP + 1.5, s["lesson"], y=470, size=100, fill=FROG_COL)
    if t >= s["lesson"]:
        p = t - s["lesson"]
        draw_text(c, "Rainy days can be", W / 2, 280, 100, scale=pop(p, 0.35), fill=(140, 255, 160), sw=14)
        draw_text(c, "FUN days!", W / 2, 420, 130, scale=pop(p - 0.3, 0.35), fill=(140, 255, 160), sw=14)
        draw_text(c, "Subscribe for more", W / 2, 580, 74, scale=pop(p - 2.2, 0.35))
        draw_text(c, "Zuba Stories!", W / 2, 690, 88, scale=pop(p - 2.4, 0.35), fill=(255, 200, 40))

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
