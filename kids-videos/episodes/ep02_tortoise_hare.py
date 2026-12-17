"""Zuba Stories Ep 2 - The Tortoise and the Hare (Aesop, retold in our own words).
Zuba is the race starter. Pip the hare zooms off, naps under an acacia tree,
Kobe the tortoise walks slow and steady and wins. Lesson: slow and steady wins the race."""
import math, subprocess, sys, os
import numpy as np
import cairocffi as cairo
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as M
from common import W, H, FPS, INK, clamp, pop, ease_in_out, draw_text, hare, tortoise
import ep01_last_banana as E1          # Zuba v2 drawing (same look as Ep 1)
from ep01_last_banana import zuba, star, burst, keys, lerp

# ---------------- timeline ----------------
S = dict(title=0.0, boast=3.5, ready=8.0, go=11.0, nap=15.0, sneak=21.0, wake=28.5,
         finish=31.5, win=36.0, lesson=40.5)
TOTAL = 47.0
GO_T = 11.0
BREAK_T = 35.0      # tortoise breaks the ribbon
LAND_T = 36.1       # hare lands after tumble
LANDX = 745         # where the hare lands (screen x, finish scene)

BACK, FRONT = 1500, 1620     # lane feet lines (hare back lane, tortoise front lane)
NAP_Y = 1405                 # hare naps on the grass behind the path
START_X, TREE_X, FINISH_X = 640, 2050, 3500
WORLD_W = 4400

def cam_x(t):
    if t < S["nap"]: return 0
    if t < S["finish"]: return 1650
    return 3200

# ---------------- backgrounds ----------------
def make_sky():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, 1400)
    g.add_color_stop_rgb(0, 0.42, 0.76, 1.0); g.add_color_stop_rgb(1, 0.85, 0.95, 1.0)
    c.set_source(g); c.paint()
    s.flush(); return s

def hill(c, x0, x1, top, base, col, terr=None):
    c.move_to(x0, base); c.curve_to(x0 + (x1 - x0) * 0.25, top, x0 + (x1 - x0) * 0.75, top, x1, base)
    c.close_path(); c.set_source_rgb(*col); c.fill()
    if terr:  # terraced farm lines - land of a thousand hills
        c.save()
        c.move_to(x0, base); c.curve_to(x0 + (x1 - x0) * 0.25, top, x0 + (x1 - x0) * 0.75, top, x1, base); c.close_path()
        c.clip(); c.set_source_rgb(*terr); c.set_line_width(5)
        for k in range(1, 8):
            yy = base - (base - top) * k / 8.5
            c.move_to(x0, yy + 30); c.curve_to(x0 + (x1 - x0) * 0.3, yy - 10, x0 + (x1 - x0) * 0.7, yy - 10, x1, yy + 30); c.stroke()
        c.restore()

def make_far():  # parallax layer (moves at 0.3x)
    w = int(WORLD_W * 0.3 + W + 200)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, H); c = cairo.Context(s)
    # clouds
    for (x, y, sc) in [(200, 1000, 0.8), (700, 930, 1.0), (1250, 1020, 0.7), (1800, 950, 0.9), (2300, 1000, 0.8)]:
        c.set_source_rgb(1, 1, 1)
        for dx, dy, r in [(-60, 10, 45), (0, -15, 60), (60, 10, 45), (0, 20, 45)]:
            c.arc(x + dx * sc, y + dy * sc, r * sc, 0, 2 * math.pi); c.fill()
    cols = [(0.52, 0.78, 0.48), (0.45, 0.72, 0.42)]
    for i, x in enumerate(range(-300, w, 420)):
        hill(c, x, x + 760, 1080 + (i * 53 % 90), 1420, cols[i % 2], (0.4, 0.64, 0.36))
    s.flush(); return s

def acacia(c, x, base):
    c.set_source_rgb(0.5, 0.33, 0.18)
    c.move_to(x - 30, base); c.curve_to(x - 20, base - 200, x - 30, base - 330, x - 90, base - 460)
    c.line_to(x - 50, base - 470); c.curve_to(x, base - 380, x + 10, base - 330, x + 20, base - 380)
    c.line_to(x + 90, base - 470); c.line_to(x + 120, base - 455)
    c.curve_to(x + 40, base - 360, x + 30, base - 200, x + 40, base); c.close_path(); c.fill()
    for dx, dy, rx, ry, col in [(-40, -500, 300, 70, (0.22, 0.55, 0.2)), (60, -530, 260, 60, (0.28, 0.63, 0.24)),
                                (-120, -480, 160, 50, (0.25, 0.6, 0.22)), (160, -490, 170, 50, (0.25, 0.6, 0.22))]:
        c.save(); c.translate(x + dx, base + dy); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*col); c.fill()

def make_world():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, WORLD_W, H); c = cairo.Context(s)
    # near hills
    for i, x in enumerate(range(-200, WORLD_W, 700)):
        hill(c, x, x + 1100, 1230 + (i * 71 % 80), 1480, (0.42, 0.74, 0.33) if i % 2 else (0.38, 0.69, 0.3))
    # grass
    c.set_source_rgb(0.36, 0.72, 0.27); c.rectangle(0, 1420, WORLD_W, H - 1420); c.fill()
    # dirt path
    c.set_source_rgb(0.87, 0.71, 0.46); c.rectangle(0, 1450, WORLD_W, 240); c.fill()
    c.set_source_rgb(0.74, 0.57, 0.34); c.set_line_width(8)
    c.move_to(0, 1450); c.line_to(WORLD_W, 1450); c.stroke(); c.move_to(0, 1690); c.line_to(WORLD_W, 1690); c.stroke()
    rng = np.random.default_rng(3)
    c.set_source_rgb(0.78, 0.62, 0.4)
    for _ in range(160):
        c.arc(rng.uniform(0, WORLD_W), rng.uniform(1470, 1680), rng.uniform(3, 8), 0, 2 * math.pi); c.fill()
    # grass tufts + flowers below the path
    c.set_source_rgb(0.25, 0.58, 0.18); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for gx in range(30, WORLD_W, 90):
        gy = 1760 + (gx * 37 % 90)
        for a in (-0.4, 0, 0.4):
            c.move_to(gx, gy); c.line_to(gx + 30 * math.sin(a), gy - 30 * math.cos(a)); c.stroke()
    for i, fx in enumerate(range(120, WORLD_W, 230)):
        fy = 1830 + (i * 53 % 60)
        c.set_source_rgb(*[(1, 0.4, 0.6), (1, 0.9, 0.2), (0.7, 0.5, 1.0)][i % 3])
        for k in range(5):
            a = k * 2 * math.pi / 5; c.arc(fx + 14 * math.cos(a), fy + 14 * math.sin(a), 10, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 0.85, 0.3); c.arc(fx, fy, 8, 0, 2 * math.pi); c.fill()
    # start line
    c.set_source_rgb(1, 1, 1)
    c.move_to(START_X - 20, 1452); c.line_to(START_X + 20, 1452); c.line_to(START_X - 10, 1688); c.line_to(START_X - 50, 1688)
    c.close_path(); c.fill()
    # acacia tree (nap spot)
    acacia(c, TREE_X, 1460)
    # finish poles
    for px, base in ((FINISH_X + 25, 1455), (FINISH_X - 25, 1690)):
        c.set_source_rgb(*INK); c.rectangle(px - 11, 1090, 22, base - 1090); c.fill()
        c.set_source_rgb(1, 1, 1); c.rectangle(px - 6, 1095, 12, base - 1100); c.fill()
    # checkered line on path
    for k in range(10):
        for j in range(2):
            c.set_source_rgb(*((0.15, 0.15, 0.15) if (k + j) % 2 else (1, 1, 1)))
            yy = 1452 + k * 23.6; xx = FINISH_X + 25 - (yy - 1452) * 50 / 236 - 20 + j * 20
            c.rectangle(xx, yy, 20, 23.6); c.fill()
    s.flush(); return s

SKY = FAR = WORLD = None

def finish_banner(c, sx, t):
    # checkered banner on top of the poles + FINISH text
    c.save(); c.translate(sx, 1060)
    for k in range(12):
        for j in range(2):
            c.set_source_rgb(*((0.15, 0.15, 0.15) if (k + j) % 2 else (1, 1, 1)))
            c.rectangle(-180 + k * 30, -70 + j * 30 + 70, 30, 30); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(6); c.rectangle(-180, 0, 360, 60); c.stroke()
    c.restore()
    draw_text(c, "FINISH", sx, 1010, 70, fill=(255, 220, 60), sw=9)

def ribbon(c, sx, t):
    a = (sx + 25, 1380); b = (sx - 25, 1520)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if t < BREAK_T:
        c.move_to(*a); c.line_to(*b)
        c.set_source_rgb(*INK); c.set_line_width(20); c.stroke_preserve()
        c.set_source_rgb(0.95, 0.2, 0.3); c.set_line_width(12); c.stroke()
    else:
        p = clamp((t - BREAK_T) / 0.6)
        for (px, py), d in ((a, 1), (b, -1)):
            c.move_to(px, py)
            c.curve_to(px + 20 * d, py + 40, px + 60 * p, py + 60 + 30 * p, px + 30 * p + 10, py + 90 * (0.3 + p))
            c.set_source_rgb(*INK); c.set_line_width(20); c.stroke_preserve()
            c.set_source_rgb(0.95, 0.2, 0.3); c.set_line_width(12); c.stroke()

def flag(c, hx, hy, t, up=True, ang=0.0):
    c.save(); c.translate(hx, hy); c.rotate(ang)
    c.set_source_rgb(*INK); c.set_line_width(12); c.move_to(0, 30); c.line_to(0, -170); c.stroke()
    c.set_source_rgb(0.55, 0.35, 0.2); c.set_line_width(6); c.move_to(0, 30); c.line_to(0, -170); c.stroke()
    w = math.sin(t * 9) * 10
    c.move_to(0, -170); c.curve_to(50, -185 + w, 90, -150 - w, 130, -165 + w)
    c.line_to(130, -85 + w); c.curve_to(90, -70 - w, 50, -105 + w, 0, -90); c.close_path()
    c.set_source_rgb(1.0, 0.82, 0.15); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.restore()

def dust(c, x, y, t0, t, n=6, dirn=-1):
    dt = t - t0
    if dt < 0 or dt > 1.0: return
    for k in range(n):
        r = 30 + 40 * dt + k * 6
        a = 1 - dt
        c.set_source_rgba(0.9, 0.82, 0.68, 0.8 * a)
        c.arc(x + dirn * (k * 45 + 80 * dt), y - 20 - (k % 3) * 25 - 30 * dt, r, 0, 2 * math.pi); c.fill()

def speed_lines(c, x, y, alpha=1.0):
    c.set_source_rgba(1, 1, 1, 0.85 * alpha); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k, (dy, L) in enumerate([(-300, 160), (-220, 230), (-140, 180), (-60, 250), (10, 150)]):
        c.move_to(x - 150, y + dy); c.line_to(x - 150 - L, y + dy); c.stroke()

def zzz(c, x, y, t):
    for k in range(3):
        ph = ((t * 0.7) + k / 3) % 1
        draw_text(c, "z" if k % 2 else "Z", x + 60 * ph + 20 * math.sin(ph * 6), y - 220 * ph, 50 + 30 * ph,
                  alpha=1 - ph, fill=(255, 255, 255), stroke=(80, 80, 160), sw=6)

def confetti(c, t, t0):
    rng = np.random.default_rng(7)
    cols = [(1, 0.3, 0.4), (1, 0.85, 0.1), (0.3, 0.6, 1), (0.5, 0.85, 0.3), (0.8, 0.4, 1)]
    dt = t - t0
    for i in range(70):
        x0 = rng.uniform(0, W); sp = rng.uniform(250, 500); ph = rng.uniform(0, 6)
        yy = -100 + (dt * sp + i * 27) % 2000
        xx = x0 + 40 * math.sin(dt * 2 + ph)
        c.save(); c.translate(xx, yy); c.rotate(dt * 3 + ph)
        c.set_source_rgb(*cols[i % 5]); c.rectangle(-10, -6, 20, 12); c.fill(); c.restore()

# ---------------- characters per scene ----------------
def run_legs(t, speed=9.0, amp=1.0):
    k = math.sin(t * speed * 2 * math.pi / 3)
    lf = (-60 * k * amp + 10, 110 - 30 * max(0, k) * amp)
    rf = (60 * k * amp + 10, 110 - 30 * max(0, -k) * amp)
    lh = (-60 + 70 * k * amp, 60); rh = (60 - 70 * k * amp, 60)
    return dict(lf=lf, rf=rf, lh=lh, rh=rh)

def scene_start(c, t):
    """Scene A: start line. cam 0."""
    TX, HX, ZX = 370, 150, 860
    # ---- hare (back lane) ----
    if t < S["boast"]:
        w = math.sin(t * 2 * math.pi * 2.2) * 35
        hare(c, t, HX, BACK, rh=(110 + w, -140), expr="happy")
    elif t < S["ready"]:
        lt = t - S["boast"]
        if lt < 2.6:  # boasting: hop + flex
            j = 60 * abs(math.sin(lt * math.pi * 2.0))
            hare(c, t, HX, BACK, jump=j, lh=(-110, -90), rh=(110, -90), expr="proud", talk=lt < 2.0)
        else:
            hare(c, t, HX, BACK, lh=(-80, 40), rh=(60, 40), expr="laugh" if lt < 3.6 else "happy", look=(-0.5, 0.5))
    elif t < GO_T:
        hare(c, t, HX, BACK, drop=25, rot=0.25, lh=(80, 70), rh=(110, 70), lf=(-70, 115), rf=(55, 110),
             expr="happy", look=(1, 0))
    elif t < GO_T + 0.6:
        p = (t - GO_T) / 0.5
        x = HX + 1300 * clamp(p) ** 1.6
        speed_lines(c, x, BACK - 150)
        hare(c, t, x, BACK, rot=0.3, expr="laugh", **run_legs(t, 14))
    dust(c, HX + 60, BACK + 10, GO_T, t, n=7)
    # ---- Zuba (starter, with flag) ----
    hip_y = E1.FY - 150
    if t < S["boast"]:
        w = math.sin(t * 2 * math.pi * 2.5) * 40
        zuba(c, t, ZX, lh=(-130 - w, -150), expr="happy")
    elif t < S["ready"]:
        lt = t - S["boast"]
        zuba(c, t, ZX, expr="surprised" if lt < 2.6 else "laugh", look=(-1, 0))
    elif t < GO_T + 0.1:
        lt = t - S["ready"]
        zuba(c, t, ZX, rh=(110, -170), expr="happy", look=(-1, 0))
        flag(c, ZX + 110, hip_y - 120 - 170, t)
    else:
        lt = t - GO_T
        wob = 0.35 * math.exp(-lt * 2.2) * math.sin(lt * 14)
        expr = "surprised" if lt < 1.5 else "laugh"
        zuba(c, t, ZX, rot=wob, rh=(140, 40), lh=(-120, -60 - 50 * math.sin(lt * 12) * math.exp(-lt)),
             expr=expr, look=(1, 0))
        if lt < 0.4:
            flag(c, ZX + 140, hip_y - 120 + 40, t, ang=1.2 * clamp(lt / 0.2))
    # ---- tortoise (front lane) ----
    if t < GO_T:
        lt = t - S["boast"]
        talk = S["boast"] + 2.7 < t < S["boast"] + 4.2
        tortoise(c, t, TX, FRONT, expr="happy", talk=talk, look=(1, 0) if t < S["boast"] + 2.6 else (0, 0))
    else:
        lt = t - GO_T
        x = TX + 22 * lt
        tortoise(c, t, x, FRONT, walk=lt * 0.6, expr="surprised" if lt < 0.8 else "happy")

def scene_nap(c, t, cam):
    """Scene C: the acacia tree. Hare naps, tortoise sneaks past."""
    HSX = 690  # hare nap spot (screen)
    # ---- hare ----
    if t < S["nap"] + 1.0:  # zooms in and skids
        p = clamp((t - S["nap"]) / 0.9)
        x = lerp(-250, HSX + 80, 1 - (1 - p) ** 3)
        if p < 1: speed_lines(c, x, BACK - 150, 1 - p)
        hare(c, t, x, BACK, rot=0.3 * (1 - p) - 0.15 * math.sin(math.pi * p), expr="laugh", **run_legs(t, 14, 1 - p * 0.8))
        dust(c, x - 60, BACK + 10, S["nap"] + 0.7, t, n=4)
    elif t < S["nap"] + 2.2:  # looks back
        hare(c, t, HSX + 80, BACK, facing=-1, rh=(70, -150), lh=(-70, 60), expr="happy", look=(1, 0))
    elif t < S["nap"] + 4.0:  # yawn + stretch
        lt = t - (S["nap"] + 2.2)
        hare(c, t, HSX + 80, BACK, lh=(-60, -190), rh=(60, -190), expr="surprised" if lt < 1.0 else "sleep",
             squash=-0.1 * math.sin(math.pi * clamp(lt)))
    elif t < S["wake"]:  # sleeping on his back
        lt = t - (S["nap"] + 4.0)
        p = clamp(lt / 0.5)
        breathe = 0.03 * math.sin(t * 2.5)
        fy = lerp(BACK, NAP_Y, ease_in_out(p))
        hare(c, t, HSX + 80, fy, rot=-1.57 * ease_in_out(p), drop=88 * ease_in_out(p), squash=breathe,
             lh=(-40, -40), rh=(-60, -20), lf=(25, 120), rf=(-10, 125), expr="sleep", ears=0.15 * p)
        if p >= 1:
            zzz(c, HSX - 120, NAP_Y - 200, t)
    elif t < S["wake"] + 2.1:  # wakes up!
        lt = t - S["wake"]
        p = clamp(lt / 0.25)
        j = 120 * math.sin(math.pi * clamp(lt / 0.5)) if lt < 0.5 else 0
        hare(c, t, HSX + 80, lerp(NAP_Y, BACK, p), rot=-1.57 * (1 - p), drop=88 * (1 - p), jump=j, ears=0.0,
             lh=(-120, -120), rh=(120, -120), expr="surprised", look=(1, 0) if lt > 1.0 else (0, 0))
    else:
        lt = t - (S["wake"] + 2.1)
        x = HSX + 80 + 1400 * clamp(lt / 0.5) ** 1.6
        speed_lines(c, x, BACK - 150)
        hare(c, t, x, BACK, rot=0.3, expr="surprised", **run_legs(t, 14))
        dust(c, HSX + 120, BACK + 10, S["wake"] + 2.1, t, n=6)
    # ---- tortoise ----
    if S["sneak"] <= t:
        lt = t - S["sneak"]
        x = lerp(-260, 1350, lt / 9.0)
        near = 360 < x < 860
        tortoise(c, t, x, 1680, walk=lt * (0.9 if near else 0.6), expr="shh" if near else "happy",
                 look=(0, -1) if near else (0, 0), jump=8 * abs(math.sin(lt * 5)) if near else 0)

def scene_finish(c, t, cam):
    sx = FINISH_X - cam
    ZX = 930
    finish_banner(c, sx, t)
    # ---- hare (back lane) ----
    arrive = 33.9
    if t >= arrive:
        lt = t - arrive
        if lt < 1.2:  # zooming in
            x = lerp(-300, sx + 40, ease_in_out(lt / 1.2) ** 0.8)
            speed_lines(c, x, BACK - 150)
            hare(c, t, x, BACK, rot=0.3, expr="surprised", talk=True, **run_legs(t, 16))
        elif t < LAND_T:  # tumble head over heels
            p = clamp((t - (arrive + 1.2)) / (LAND_T - arrive - 1.2))
            x = lerp(sx + 40, LANDX, p)
            hare(c, t, x, BACK, rot=4 * math.pi * p, jump=170 * math.sin(math.pi * p), lh=(-100, -60),
                 rh=(100, -60), lf=(-60, 100), rf=(60, 100), expr="surprised")
        elif t < S["win"] + 2.2:  # dizzy
            q = t - LAND_T
            hare(c, t, LANDX, BACK, squash=max(0, 0.9 - q * 3), rot=0.12 * math.sin(t * 5), expr="dizzy", ears=1.0)
            if q > 0.2:
                for k in range(4):
                    a = t * 4 + k * math.pi / 2
                    star(c, LANDX + 10 + 120 * math.cos(a), BACK - 470 + 25 * math.sin(a), 24)
        elif t < S["lesson"]:  # good sport: claps
            k = math.sin(t * 16)
            hare(c, t, LANDX, BACK, lh=(-30 + 20 * k, -30), rh=(50 - 20 * k, -30), expr="laugh", ears=0.3,
                 talk=t < S["win"] + 4.0)
        else:  # pats tortoise's head, then dances
            lt = t - S["lesson"]
            if lt < 1.8:
                hare(c, t, LANDX, BACK, facing=-1, rh=(150, 200 + 15 * math.sin(t * 14)), lh=(-70, 60), expr="laugh")
            else:
                k = math.sin(t * 2 * math.pi * 1.8)
                hare(c, t, LANDX, BACK, jump=40 * abs(k), lh=(-110, -100 - 60 * k), rh=(110, -100 + 60 * k),
                     expr="laugh")
    # ---- Zuba (cheering behind the finish) ----
    if t < BREAK_T:
        k = math.sin(t * 2 * math.pi * 2)
        zuba(c, t, ZX, rh=(110 + 20 * k, -170), lh=(-110 - 20 * k, -170), expr="happy", look=(-1, 0),
             jump=25 * abs(k))
    elif t < S["lesson"]:
        lt = t - BREAK_T
        k = math.sin(t * 2 * math.pi * 1.6)
        zuba(c, t, ZX, rh=(120, -180 + 30 * k), lh=(-120, -180 - 30 * k), expr="laugh", jump=70 * abs(k))
    else:
        k = math.sin(t * 2 * math.pi * 1.8)
        zuba(c, t, ZX, jump=40 * abs(k), lh=(-130, -60 - 90 * k), rh=(130, -60 + 90 * k),
             lf=(-60 - 15 * k, 150), rf=(60 - 15 * k, 150 - max(0, 30 * k)), expr="laugh")
    ribbon(c, sx, t)
    # ---- tortoise (front lane) ----
    lt = t - S["finish"]
    stop = 430
    if t < BREAK_T:
        x = lerp(-350, sx - 200, lt / (BREAK_T - S["finish"]))
        tortoise(c, t, x, FRONT, walk=lt * 0.6, expr="happy", talk=False)
    elif t < S["lesson"]:
        x = lerp(sx - 200, stop, clamp((t - BREAK_T) / 0.8))
        q = t - BREAK_T
        j = 50 * abs(math.sin(q * math.pi * 1.5)) if q > 0.8 else 0
        tortoise(c, t, x, FRONT, walk=q * 0.6 if q < 0.8 else None, expr="laugh" if q > 0.8 else "happy", jump=j)
    else:
        q = t - S["lesson"]
        tortoise(c, t, stop, FRONT, expr="laugh" if q < 1.8 else "happy", jump=30 * abs(math.sin(q * math.pi * 1.8)),
                 neck=1.0 + 0.2 * math.sin(q * 6))

# ---------------- text ----------------
HARE_COL = (225, 205, 255)
TORT_COL = (170, 255, 150)
ZUBA_COL = (255, 210, 40)

def text_layer(c, t):
    def cap(txt, start, end, y=330, size=100, fill=(255, 255, 255)):
        if start <= t < end:
            draw_text(c, txt, W / 2, y, size, scale=pop(t - start, 0.35), fill=fill)
    if t < S["boast"]:
        draw_text(c, "Zuba Stories", W / 2, 260, 140, scale=pop(t - 0.1, 0.5), fill=(255, 200, 40))
        draw_text(c, "The Tortoise", W / 2, 460, 110, scale=pop(t - 0.6, 0.4))
        draw_text(c, "and the Hare!", W / 2, 590, 110, scale=pop(t - 0.8, 0.4), fill=(255, 240, 140))
        return
    b = S["boast"]
    cap("I'm the FASTEST!", b + 0.1, b + 2.6, size=96, fill=HARE_COL)
    cap("Nobody can beat me!", b + 0.8, b + 2.6, y=460, size=82, fill=HARE_COL)
    cap("Let's have a race!", b + 2.7, S["ready"], size=100, fill=TORT_COL)
    # countdown (Kinyarwanda numbers from Ep 1)
    for i, (n, rw) in enumerate([("1", "Rimwe!"), ("2", "Kabiri!"), ("3", "Gatatu!")]):
        st = S["ready"] + 0.3 + i * 0.9
        if st <= t < st + 0.9:
            draw_text(c, n, W / 2, 320, 260, scale=pop(t - st, 0.3), fill=(255, 210, 40), sw=16)
            draw_text(c, rw, W / 2, 540, 100, scale=pop(t - st - 0.1, 0.3), fill=(255, 240, 140))
    if S["ready"] + 0.3 + 2.7 <= t < GO_T + 0.3:
        draw_text(c, "GO!", W / 2, 380, 240, scale=pop(t - (S["ready"] + 3.0), 0.3), fill=(140, 255, 160), sw=16)
    if GO_T + 0.15 <= t < GO_T + 1.6:
        p = t - (GO_T + 0.15)
        burst(c, 560, 680, 190 * pop(p, 0.2), (0.6, 0.9, 1.0))
        draw_text(c, "ZOOM!", 560, 680, 110, scale=pop(p, 0.2), fill=(255, 255, 255), sw=12)
    cap("Whoa! So fast!", GO_T + 1.6, GO_T + 2.6, size=100, fill=ZUBA_COL)
    cap("Step... step...", GO_T + 2.6, S["nap"], size=100, fill=TORT_COL)
    n = S["nap"]
    cap("Ha! He's sooo slow!", n + 1.0, n + 2.2, size=92, fill=HARE_COL)
    cap("Time for a nap!", n + 2.3, n + 4.4, size=100, fill=HARE_COL)
    cap("Zzz... snore...", n + 4.6, S["sneak"], size=100, fill=(200, 210, 255))
    s = S["sneak"]
    cap("Step... step... step...", s + 0.2, s + 2.6, size=90, fill=TORT_COL)
    cap("Shhh!", s + 2.6, s + 5.0, size=150, fill=TORT_COL)
    cap("Slow and steady!", s + 5.1, S["wake"], size=100, fill=TORT_COL)
    w = S["wake"]
    if w <= t < w + 1.0:
        p = t - w
        burst(c, W / 2, 380, 210 * pop(p, 0.2), (1, 0.85, 0.2))
        draw_text(c, "HUH?!", W / 2, 380, 140, scale=pop(p, 0.2), fill=(255, 80, 80), sw=14)
    cap("Oh no! Where is he?!", w + 1.0, S["finish"], size=88, fill=HARE_COL)
    f = S["finish"]
    cap("Go, Tortoise, go!", f + 0.2, 33.9, size=100, fill=ZUBA_COL)
    cap("WAIT FOR MEEE!", 33.9, BREAK_T, size=105, fill=HARE_COL)
    if BREAK_T <= t < S["lesson"]:
        p = t - BREAK_T
        confetti(c, t, BREAK_T)
        draw_text(c, "Tortoise", W / 2, 300, 130, scale=pop(p, 0.35), fill=(170, 255, 150), sw=14)
        draw_text(c, "WINS!", W / 2, 450, 150, scale=pop(p - 0.2, 0.35), fill=(255, 210, 40), sw=14)
        if t >= S["win"] + 2.2:
            draw_text(c, "Good race, friend!", W / 2, 620, 82, scale=pop(t - (S["win"] + 2.2), 0.35), fill=HARE_COL)
    if LAND_T <= t < LAND_T + 1.0:
        p = t - LAND_T
        burst(c, 540, 700, 120 * pop(p, 0.2))
        draw_text(c, "THUD!", 540, 700, 72, scale=pop(p, 0.2), fill=(255, 140, 60))
    if t >= S["lesson"]:
        p = t - S["lesson"]
        confetti(c, t, BREAK_T)
        draw_text(c, "Slow and steady", W / 2, 300, 105, scale=pop(p, 0.35), fill=(140, 255, 160))
        draw_text(c, "wins the race!", W / 2, 420, 105, scale=pop(p - 0.2, 0.35), fill=(140, 255, 160))
        draw_text(c, "Subscribe for more", W / 2, 600, 78, scale=pop(p - 2.2, 0.35))
        draw_text(c, "Zuba Stories!", W / 2, 710, 90, scale=pop(p - 2.4, 0.35), fill=(255, 200, 40))

# ---------------- frame ----------------
def frame(t):
    global SKY, FAR, WORLD
    if SKY is None: SKY, FAR, WORLD = make_sky(), make_far(), make_world()
    cam = cam_x(t)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_surface(SKY); c.paint()
    c.save(); c.translate(960, 850); c.scale(0.75, 0.75); c.translate(-930, -1000); M.sun(c, t); c.restore()
    c.set_source_surface(FAR, -cam * 0.3 - 100, 0); c.paint()
    c.set_source_surface(WORLD, -cam, 0); c.paint()
    if t < S["nap"]: scene_start(c, t)
    elif t < S["finish"]: scene_nap(c, t, cam)
    else: scene_finish(c, t, cam)
    text_layer(c, t)
    # flash on scene cuts
    for tc in (S["nap"], S["finish"]):
        if tc <= t < tc + 0.2:
            c.set_source_rgba(1, 1, 1, 1 - (t - tc) / 0.2); c.paint()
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
