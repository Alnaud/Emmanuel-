"""Zuba Stories Ep 8 - Zuba Brushes Her Teeth (our own story).
Bedtime in the bathroom. Zuba licks a big lollipop, yawns "Bedtime!" - but Mr. Brush, her
toothbrush, hops out of his cup: "WAIT! Brush your teeth!". Zuba grins - close-up of her mouth:
giggly sugar bugs are munching on her teeth. Mr. Brush gets a big squeeze of toothpaste and
it's "Brush! Brush! Brush!" - the bugs get caught in foam bubbles and POP (counted 1-5 in
Kinyarwanda). A cheeky bug hides at the back - "Brush the back teeth too!" - POP! Rinse,
swish swish, sparkly clean. Then Zuba and Mr. Brush do the toothbrush dance and say goodnight.
Lesson: brush your teeth twice a day."""
import math, subprocess, sys, os
import numpy as np
import cairocffi as cairo
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as M
from common import W, H, FPS, INK, ORANGE, NUMS, clamp, pop, ease_in_out
import ep01_last_banana as E1
from ep01_last_banana import zuba, star, burst, keys, lerp
from ep04_wash_hands import draw_text, germ, blob

# ---------------- timeline ----------------
TOTAL = 47.5
LOLLY = (3.5, 7.2)
YAWN_T = 7.2
WAIT_T = 8.6
TALK_T = 10.0
GRIN_T = 10.9
CLOSE_T = 11.8          # cut to the mouth close-up
BUGS_IN = [12.1 + i * 0.45 for i in range(5)]
BRUSH_IN = 17.0
SQUEEZE = (18.2, 19.4)
BRUSH_T = 19.6
CATCH = [20.4, 21.6, 22.8, 24.0, 27.6]
POPT = [c + 0.9 for c in CATCH]
CHEEKY_T = 25.3
BACK_T = 27.0
BRUSH_OUT = 28.7
RINSE = (29.3, 30.8)
CLEAN_T = 30.8
OUT_T = 32.2            # back to the bathroom
DANCE_T = 34.6
NIGHT_T = 39.6
END_T = 41.4

FY = E1.FY
ZX = 470
CUP = (745, 1180)       # cup bottom-centre on the sink
SKIN = (1.0, 0.72, 0.35)
TEAL = (0.15, 0.72, 0.78)
TEAL_D = (0.08, 0.52, 0.6)
MINT = (0.45, 0.9, 0.7)
YEL, BLUE, GREEN, PINKT, LEMON, RED = (255, 210, 40), (140, 230, 255), (170, 255, 120), (255, 170, 220), (255, 240, 140), (255, 90, 90)

# ---------------- Mr. Brush ----------------
def mr_brush(c, t, x, y, ang=0.0, sc=1.0, flip=1, expr="happy", paste=0.0, foam=0.0, face=True, fsc=None):
    """(x, y) = centre of the brush head. In local coords the handle runs along +x,
    bristles point to -y (flip=-1 points them the other way)."""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(sc, sc * flip)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    # handle
    c.move_to(60, 0); c.curve_to(140, 0, 160, 10, 220, 10); c.line_to(560, 10)
    c.set_source_rgb(*INK); c.set_line_width(74); c.stroke_preserve()
    c.set_source_rgb(*TEAL); c.set_line_width(58); c.stroke()
    c.move_to(240, -6); c.line_to(540, -6)
    c.set_source_rgba(1, 1, 1, 0.45); c.set_line_width(12); c.stroke()
    # head
    r = 22
    c.move_to(-70 + r, -22); c.line_to(90, -22); c.line_to(90, 24); c.line_to(-70 + r, 24)
    c.arc_negative(-70 + r, 24 - r, r, math.pi / 2, math.pi / 2)
    c.arc(-70 + r, 2, r + 2, math.pi / 2, 1.5 * math.pi); c.close_path()
    c.set_source_rgb(*TEAL); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    # bristles
    for k in range(7):
        bx = -58 + k * 20
        c.rectangle(bx - 8, -82, 16, 62)
        c.set_source_rgb(*((1, 1, 1) if k % 2 == 0 else (0.7, 0.88, 1.0))); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    # toothpaste on the bristles
    if paste > 0.01:
        L = 150 * paste
        c.move_to(-66, -82)
        n = 14
        for k in range(n + 1):
            px = -66 + L * k / n
            c.line_to(px, -112 - 10 * math.sin(k * 1.4))
        c.line_to(-66 + L, -82); c.close_path()
        c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        c.move_to(-60, -97)
        for k in range(n + 1):
            c.line_to(-60 + (L - 14) * k / n, -97 - 7 * math.sin(k * 1.4))
        c.set_source_rgb(*MINT); c.set_line_width(9); c.stroke()
    c.restore()
    if foam > 0.01:   # foam puff around the head
        rng = np.random.default_rng(5)
        for k in range(12):
            fx = x + rng.uniform(-90, 90) * sc; fy = y + rng.uniform(-90, 40) * sc * flip
            rr = rng.uniform(16, 30) * sc * foam * (1 + 0.1 * math.sin(t * 8 + k))
            c.arc(fx, fy, rr, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill_preserve()
            c.set_source_rgb(0.6, 0.8, 0.95); c.set_line_width(3); c.stroke()
    if face:
        fs = fsc or max(sc, 0.75)
        fx = x + math.cos(ang) * 230 * sc; fy = y + math.sin(ang) * 230 * sc + 6 * sc * flip
        brush_face(c, t, fx, fy, fs, expr)

def brush_face(c, t, x, y, s, expr):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    blink = (t % 2.9) < 0.12
    for d in (-1, 1):
        ex, ey = x + d * 30 * s, y - 8 * s
        if blink or (expr == "wink" and d == 1):
            c.set_source_rgb(*INK); c.set_line_width(5 * s)
            c.move_to(ex - 10 * s, ey); c.curve_to(ex - 4 * s, ey + 6 * s, ex + 4 * s, ey + 6 * s, ex + 10 * s, ey); c.stroke()
            continue
        er = 15 * s if expr == "shout" else 13 * s
        c.arc(ex, ey, er, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(3.5 * s); c.stroke()
        c.arc(ex + 2 * s, ey + 2 * s, er * 0.5, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(ex + 4 * s, ey - 1 * s, er * 0.18, 0, 2 * math.pi); c.fill()
    if expr == "shout":
        c.save(); c.translate(x, y + 18 * s); c.scale(1, 1.2); c.arc(0, 0, 11 * s, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.75, 0.15, 0.2); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3.5 * s); c.stroke()
    else:
        c.move_to(x - 16 * s, y + 10 * s); c.curve_to(x - 8 * s, y + 26 * s, x + 8 * s, y + 26 * s, x + 16 * s, y + 10 * s)
        c.close_path(); c.set_source_rgb(0.75, 0.15, 0.2); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(3.5 * s); c.stroke()

def tube(c, x, y, ang, squeeze=0.0):
    """toothpaste tube; (x, y) = nozzle tip, body runs up-right along ang."""
    c.save(); c.translate(x, y); c.rotate(ang)
    c.rectangle(0, -14, 40, 28)  # nozzle
    c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.rectangle(30, -30, 40, 60)  # cap ring
    c.set_source_rgb(0.95, 0.3, 0.4); c.fill_preserve(); c.set_source_rgb(*INK); c.stroke()
    pinch = 22 * squeeze
    c.move_to(70, -60); c.curve_to(150, -60 + pinch, 220, -60 + pinch, 300, -70); c.line_to(310, 70)
    c.curve_to(220, 60 - pinch, 150, 60 - pinch, 70, 60); c.close_path()
    c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.move_to(90, 0); c.line_to(290, 0)
    c.set_source_rgb(*MINT); c.set_line_width(30 - pinch * 0.6); c.stroke()
    c.rectangle(296, -78, 22, 156); c.set_source_rgb(0.85, 0.88, 0.92); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.restore()

# ---------------- bathroom ----------------
def make_bath_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.set_source_rgb(0.74, 0.88, 0.98); c.paint()
    c.set_source_rgb(0.9, 0.97, 1.0); c.set_line_width(6)
    for y in range(0, 1530, 120):
        c.move_to(0, y); c.line_to(W, y); c.stroke()
    for i, y in enumerate(range(0, 1530, 120)):
        off = 60 if i % 2 else 0
        for x in range(-off, W, 120):
            c.move_to(x, y); c.line_to(x, y + 120); c.stroke()
    # stripe of pink tiles
    c.set_source_rgb(1, 0.72, 0.82); c.rectangle(0, 1320, W, 60); c.fill()
    # floor
    for i in range(10):
        for j in range(4):
            c.rectangle(i * 120 - 30, 1530 + j * 110, 120, 110)
            c.set_source_rgb(*((0.98, 0.9, 0.7) if (i + j) % 2 else (0.92, 0.78, 0.55))); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(6); c.move_to(0, 1530); c.line_to(W, 1530); c.stroke()
    # bath mat
    c.save(); c.translate(ZX, 1585); c.scale(230, 48); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.55, 0.45, 0.95); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    # night window with moon & stars
    wx, wy, ww, wh = 70, 720, 250, 260
    c.rectangle(wx, wy, ww, wh); c.set_source_rgb(0.12, 0.15, 0.4); c.fill()
    c.arc(wx + 170, wy + 85, 46, 0, 2 * math.pi); c.set_source_rgb(1, 0.95, 0.65); c.fill()
    c.arc(wx + 192, wy + 70, 42, 0, 2 * math.pi); c.set_source_rgb(0.12, 0.15, 0.4); c.fill()
    for sx, sy in ((wx + 50, wy + 60), (wx + 90, wy + 180), (wx + 200, wy + 200), (wx + 40, wy + 140)):
        c.arc(sx, sy, 6, 0, 2 * math.pi); c.set_source_rgb(1, 1, 0.8); c.fill()
    c.rectangle(wx, wy, ww, wh); c.set_source_rgb(1, 1, 1); c.set_line_width(18); c.stroke()
    c.move_to(wx + ww / 2, wy); c.line_to(wx + ww / 2, wy + wh); c.move_to(wx, wy + wh / 2); c.line_to(wx + ww, wy + wh / 2)
    c.set_line_width(10); c.stroke()
    c.rectangle(wx - 9, wy - 9, ww + 18, wh + 18); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    # mirror
    c.save(); c.translate(900, 860); c.scale(105, 135); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.85, 0.95, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(10); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(850, 800); c.line_to(880, 760); c.stroke(); c.move_to(860, 840); c.line_to(905, 780); c.stroke()
    # sink pedestal + basin
    c.move_to(800, 1220); c.line_to(880, 1220); c.line_to(870, 1530); c.line_to(810, 1530); c.close_path()
    c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    c.move_to(690, 1175); c.line_to(1000, 1175); c.curve_to(990, 1250, 920, 1270, 840, 1270)
    c.curve_to(760, 1270, 700, 1250, 690, 1175); c.close_path()
    c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    c.rectangle(680, 1160, 330, 26); c.set_source_rgb(0.96, 0.97, 1); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    # tap
    c.move_to(870, 1160); c.line_to(870, 1120); c.line_to(840, 1120)
    c.set_source_rgb(*INK); c.set_line_width(26); c.stroke_preserve()
    c.set_source_rgb(0.75, 0.78, 0.82); c.set_line_width(14); c.stroke()
    s.flush(); return s

def cup_back(c):
    x, y = CUP
    c.save(); c.translate(x, y - 105); c.scale(48, 12); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.85, 0.45, 0.25); c.fill()

def cup_front(c):
    x, y = CUP
    c.move_to(x - 48, y - 105); c.line_to(x + 48, y - 105); c.line_to(x + 40, y - 18); c.line_to(x - 40, y - 18); c.close_path()
    c.set_source_rgb(1, 0.6, 0.3); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.set_source_rgb(1, 1, 1)
    for k in range(3):
        c.arc(x - 22 + k * 22, y - 62, 7, 0, 2 * math.pi); c.fill()

def brush_in_cup(c, t, hop=0.0, lean=0.0, expr="happy", fsc=1.0):
    """Mr. Brush standing in the cup, head up, bristles facing Zuba on the left."""
    sc = 0.6
    ang = math.pi / 2 + lean                      # handle direction (pointing down)
    dx, dy = math.cos(ang), math.sin(ang)
    bx, by = CUP[0], CUP[1] - 30 - hop
    hx, hy = bx - 560 * sc * dx, by - 560 * sc * dy
    mr_brush(c, t, hx, hy, ang, sc, flip=-1, expr=expr, face=False)
    brush_face(c, t, hx + 330 * sc * dx, hy + 330 * sc * dy, fsc, expr)

def hand_pos(t, x, jump=0.0, drop=0.0, h=(90, 110)):
    bob = math.sin(t * 2 * math.pi * 1.2) * 4
    return (x + h[0], FY - 150 - jump + drop - 120 + bob + h[1])

def lollipop(c, x, y, left=1.0, t=0.0):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x, y); c.line_to(x, y - 150)
    c.set_source_rgb(*INK); c.set_line_width(18); c.stroke_preserve()
    c.set_source_rgb(1, 1, 1); c.set_line_width(10); c.stroke()
    if left <= 0.02: return
    r = 70 * (0.35 + 0.65 * left)
    cx, cy = x, y - 150 - r * 0.8
    c.arc(cx, cy, r, 0, 2 * math.pi); c.set_source_rgb(1, 0.35, 0.6); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.set_source_rgb(1, 0.92, 0.4); c.set_line_width(r * 0.18)
    for k in range(40):
        a = k * 0.42; rr = r * 0.9 * k / 40
        (c.move_to if k == 0 else c.line_to)(cx + rr * math.cos(a), cy + rr * math.sin(a))
    c.stroke()

def zuba_wide(c, t):
    """Zuba + Mr. Brush in the bathroom (both outdoor-style scenes)."""
    # ---------- before the close-up ----------
    if t < CLOSE_T:
        if t < LOLLY[0]:
            w = math.sin(t * 2 * math.pi * 2.5) * 40
            zuba(c, t, ZX, rh=(130 + w, -150))
            brush_in_cup(c, t)
        elif t < YAWN_T:
            lt = t - LOLLY[0]
            left = 1.0 - clamp((lt - 1.6) / 2.0)
            licking = lt > 1.6
            lick = 12 * max(0, math.sin(lt * 2 * math.pi * 1.6)) if licking else 0
            rh = (75 - lick * 0.5, -55 - lick)
            zuba(c, t, ZX, rh=rh, expr="yum" if licking else "happy", look=(0.6, -0.6))
            hx, hy = hand_pos(t, ZX, h=rh)
            lollipop(c, hx, hy + 10, left, t)
            brush_in_cup(c, t)
        elif t < WAIT_T:
            lt = t - YAWN_T
            k = clamp(lt / 0.5)
            x = keys(lt, [(0.0, ZX), (0.8, ZX), (1.4, ZX - 70)])
            zuba(c, t, x, lh=(-60 - 30 * k, 110 - 290 * k), rh=(60 + 30 * k, 110 - 290 * k),
                 expr="surprised" if lt < 0.9 else "happy", look=(-1, 0))
            brush_in_cup(c, t)
        elif t < TALK_T:
            lt = t - WAIT_T
            zuba(c, t, ZX - 70 + keys(lt, [(0.3, 0), (0.8, 50)]), expr="surprised", look=(1, -0.3),
                 lh=(-140, -60), rh=(140, -60), jump=40 * max(0, math.sin(math.pi * clamp(lt / 0.35))))
            hop = 120 * abs(math.sin(lt * 2 * math.pi * 1.4)) if lt < 1.1 else 0
            brush_in_cup(c, t, hop=hop, expr="shout")
        elif t < GRIN_T:
            lt = t - TALK_T
            zuba(c, t, ZX - 20, expr="happy", look=(1, -0.3))
            brush_in_cup(c, t, lean=0.18 * math.sin(lt * 9), expr="shout")
        else:
            zuba(c, t, ZX - 20, expr="laugh", lh=(-120, -20), rh=(120, -20))
            brush_in_cup(c, t)
        return
    # ---------- after the close-up ----------
    if t < DANCE_T:
        jj = 50 * max(0, math.sin(math.pi * clamp((t - (OUT_T + 0.5)) / 0.5)))
        zuba(c, t, ZX - 20, expr="laugh", lh=(-120, -170), rh=(120, -170), jump=jj)
        tooth_glint(c, t, ZX - 20, jj)
        brush_in_cup(c, t, expr="wink" if t > OUT_T + 1.2 else "happy")
    elif t < NIGHT_T:
        lt = t - DANCE_T
        k = math.sin(lt * 2 * math.pi * 1.5)
        x = ZX + 40 * k
        rh = (110, -190 + 30 * abs(k)); lh = (-130, -60 - 90 * k)
        jj = 14 * abs(k)
        zuba(c, t, x, rh=rh, lh=lh, lf=(-45 - 15 * k, 150), rf=(45 - 15 * k, 150 - max(0, 30 * k)),
             jump=jj, expr="laugh" if (lt % 2) < 1.2 else "happy", rot=0.08 * k)
        hx, hy = hand_pos(t, x, jump=jj, h=rh)
        a = 1.9 + 0.35 * k
        # hand holds the handle 330 px (scaled) from the head
        sc = 0.55
        bx = hx - math.cos(a) * 330 * sc; by = hy - math.sin(a) * 330 * sc
        mr_brush(c, t, bx, by, a, sc, expr="happy", fsc=0.85)
        cup_back(c); cup_front(c)
    elif t < END_T:
        lt = t - NIGHT_T
        if lt < 0.7:
            p = ease_in_out(lt / 0.7)
            zuba(c, t, ZX + 80 * p, rh=(lerp(110, 190, p), lerp(-190, -80, p)), look=(1, 0))
            hx, hy = hand_pos(t, ZX + 80 * p, h=(lerp(110, 190, p), lerp(-190, -80, p)))
            a = lerp(1.9, math.pi / 2, p)
            sc = lerp(0.55, 0.6, p)
            bx, by = hx - math.cos(a) * 330 * sc, hy - math.sin(a) * 330 * sc
            cx_, cy_ = CUP[0], CUP[1] - 30 - 560 * 0.6
            q = ease_in_out(clamp((lt - 0.3) / 0.4))
            mr_brush(c, t, lerp(bx, cx_, q), lerp(by, cy_, q), a, sc, fsc=lerp(0.85, 1.0, p), flip=-1 if q > 0.5 else 1)
            cup_back(c); cup_front(c)
        else:
            k = math.sin(t * 6)
            zuba(c, t, ZX + keys(lt, [(0.7, 80), (1.3, 20)]), lh=(-100, -150 - 30 * k), look=(1, -0.3),
                 expr="happy")
            brush_in_cup(c, t, expr="wink")
    else:
        lt = t - END_T
        k = math.sin(lt * 2 * math.pi * 1.8)
        zuba(c, t, ZX, lh=(-130, -60 - 90 * k), rh=(130, -60 + 90 * k), lf=(-45 - 15 * k, 150),
             rf=(45 - 15 * k, 150 - max(0, 30 * k)), jump=12 * abs(k), expr="laugh")
        brush_in_cup(c, t, hop=-20 + 25 * abs(math.sin(lt * 2 * math.pi * 0.9)))

def tooth_glint(c, t, x, jump):
    hy = FY - 150 - jump - 240
    p = (t - OUT_T) % 1.4
    star(c, x + 28, hy + 62, 10 + 26 * math.sin(math.pi * clamp(p / 0.5)))

def wide_frame(c, t):
    global BBG
    if BBG is None: BBG = make_bath_bg()
    zoom = 0.0
    if GRIN_T + 0.2 < t < CLOSE_T:
        zoom = ease_in_out((t - GRIN_T - 0.2) / (CLOSE_T - GRIN_T - 0.2))
    c.save()
    if zoom > 0:
        cx, cy = ZX - 20, FY - 390 + 55
        s = 1 + 4.0 * zoom
        c.translate(cx + (540 - cx) * zoom, cy + (1150 - cy) * zoom); c.scale(s, s); c.translate(-cx, -cy)
    c.set_source_surface(BBG); c.paint()
    cup_back(c)
    zuba_wide(c, t)
    if not (DANCE_T <= t < NIGHT_T + 0.7):
        cup_front(c)
    c.restore()
    if t >= END_T:
        M.confetti(c, t, END_T)

BBG = None

# ---------------- mouth close-up ----------------
OFF = -150
MC = (540, 1150 + OFF); MRX, MRY = 440, 345
TEETH_X = [190, 330, 470, 610, 750, 890]
UP_Y, LO_Y = 925 + OFF, 1372 + OFF

def make_mouth_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.set_source_surface(make_bath_bg(), 0, 0); c.paint()
    # huge head
    c.arc(540, 1010, 960, 0, 2 * math.pi); c.set_source_rgb(*SKIN); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(14); c.stroke()
    c.set_source_rgb(0.25, 0.15, 0.1)
    for hx in (-60, 1140):
        c.arc(hx, 230, 210, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 0.4, 0.4, 0.45)
    for bx in (120, 960):
        c.save(); c.translate(bx, 1500); c.scale(1.3, 1); c.arc(0, 0, 80, 0, 2 * math.pi); c.restore(); c.fill()
    s.flush(); return s

def mouth_path(c):
    c.save(); c.translate(*MC); c.scale(MRX, MRY); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()

def tooth(c, x, top, bot, up=True):
    w = 124; r = 40
    if up:
        c.move_to(x - w / 2, top); c.line_to(x + w / 2, top); c.line_to(x + w / 2, bot - r)
        c.arc(x + w / 2 - r, bot - r, r, 0, math.pi / 2); c.arc(x - w / 2 + r, bot - r, r, math.pi / 2, math.pi)
    else:
        c.move_to(x - w / 2, bot); c.line_to(x - w / 2, top + r)
        c.arc(x - w / 2 + r, top + r, r, math.pi, 1.5 * math.pi); c.arc(x + w / 2 - r, top + r, r, 1.5 * math.pi, 2 * math.pi)
        c.line_to(x + w / 2, bot)
    c.close_path()

def plaque_level(t):
    return keys(t, [(12.0, 0.0), (15.5, 1.0), (BRUSH_T, 1.0), (POPT[3], 0.25), (POPT[4], 0.0)])

def foam_level(t):
    return keys(t, [(BRUSH_T + 0.3, 0.0), (23.0, 1.0), (RINSE[0] + 0.2, 1.0), (RINSE[0] + 1.0, 0.0)])

rngm = np.random.default_rng(21)
PLAQUE = [(x + rngm.uniform(-35, 35), y + rngm.uniform(-30, 30), rngm.uniform(16, 28))
          for x in TEETH_X for y in (UP_Y + 20, LO_Y - 10) for _ in range(2)]
MFOAM = [(rngm.uniform(150, 930), rngm.choice([UP_Y + 60, LO_Y - 60]) + rngm.uniform(-40, 40), rngm.uniform(18, 36))
         for _ in range(46)]

def mouth(c, t):
    c.save()
    mouth_path(c); c.clip()
    c.set_source_rgb(0.5, 0.08, 0.16); c.paint()
    # throat shading
    c.save(); c.translate(540, 1150 + OFF); c.scale(260, 150); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.38, 0.04, 0.12); c.fill()
    # tongue
    c.save(); c.translate(540, 1300 + OFF + 6 * math.sin(t * 2)); c.scale(300, 120); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(1, 0.45, 0.55); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.move_to(540, 1215 + OFF); c.line_to(540, 1290 + OFF); c.set_source_rgb(0.85, 0.3, 0.42); c.set_line_width(6); c.stroke()
    # gums
    c.rectangle(0, 700 + OFF, W, 175); c.set_source_rgb(1, 0.55, 0.62); c.fill()
    c.rectangle(0, 1425 + OFF, W, 200); c.fill()
    # teeth
    pl = plaque_level(t)
    for up, top, bot in ((True, 860 + OFF, 1000 + OFF), (False, 1300 + OFF, 1440 + OFF)):
        for x in TEETH_X:
            tooth(c, x, top, bot, up)
            c.set_source_rgb(1, 1, 0.98); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
            c.set_source_rgba(1, 1, 1, 1); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(x - 38, top + (25 if up else 45)); c.line_to(x - 38, bot - (45 if up else 25)); c.stroke()
    if pl > 0.01:
        c.save()
        for up, top, bot in ((True, 860 + OFF, 1000 + OFF), (False, 1300 + OFF, 1440 + OFF)):
            for x in TEETH_X: tooth(c, x, top, bot, up)
        c.clip()
        for i, (px, py, r) in enumerate(PLAQUE):
            blob(c, px, py, r * (0.6 + 0.4 * pl), i * 1.3, 0.25)
            c.set_source_rgba(0.85, 0.82, 0.25, 0.85 * pl); c.fill()
        c.restore()
    # foam
    f = foam_level(t)
    if f > 0.01:
        n = int(len(MFOAM) * f)
        for k, (x, y, r) in enumerate(MFOAM[:n]):
            rr = r * (1 + 0.08 * math.sin(t * 6 + k))
            c.arc(x, y, rr, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill_preserve()
            c.set_source_rgb(0.6, 0.8, 0.95); c.set_line_width(4); c.stroke()
            c.set_source_rgb(0.85, 0.95, 1); c.arc(x - rr * 0.35, y - rr * 0.35, rr * 0.22, 0, 2 * math.pi); c.fill()
    # rinse water
    if RINSE[0] <= t < RINSE[1] + 0.2:
        p = clamp((t - RINSE[0]) / 0.3) * clamp((RINSE[1] + 0.2 - t) / 0.4)
        level = 1490 + OFF - 330 * p
        c.move_to(0, H)
        for x in range(0, W + 30, 30):
            c.line_to(x, level + 40 * math.sin(x * 0.012 + t * 9) * math.sin(t * 7))
        c.line_to(W, H); c.close_path()
        c.set_source_rgba(0.35, 0.72, 1.0, 0.75); c.fill()
        rng = np.random.default_rng(int(t * 15))
        for k in range(8):
            c.arc(rng.uniform(150, 930), level - rng.uniform(0, 80), rng.uniform(8, 16), 0, 2 * math.pi)
            c.set_source_rgba(0.5, 0.8, 1.0, 0.8); c.fill()
    c.restore()
    # lips
    mouth_path(c); c.set_source_rgb(*INK); c.set_line_width(16); c.stroke()
    mouth_path(c); c.set_source_rgb(0.85, 0.3, 0.35); c.set_line_width(8); c.stroke()
    if t >= CLEAN_T:
        for i, (x, y) in enumerate([(x, UP_Y) for x in TEETH_X[1:5]] + [(x, LO_Y) for x in TEETH_X[1:5]]):
            tw = abs(math.sin(t * 6 + i * 1.3))
            star(c, x + 20, y - 10, (14 + 22 * tw) * pop(t - CLEAN_T - i * 0.06, 0.3))

BUGS = [  # x, y, r, colour
    (330, UP_Y - 10, 48, (0.45, 0.85, 0.3)),
    (610, LO_Y + 5, 46, (0.72, 0.45, 0.95)),
    (750, UP_Y - 5, 44, (1.0, 0.5, 0.65)),
    (330, LO_Y + 5, 44, (0.98, 0.7, 0.15)),
    (205, 1215 + OFF, 50, (0.3, 0.8, 0.75)),     # the cheeky one, at the back of the mouth
]

def bug_pos(i, t):
    x, y, r, col = BUGS[i]
    if t < BRUSH_IN - 0.3:
        expr = "happy"; y -= abs(math.sin(t * 6 + i)) * 18
    elif i == 4 and t < BACK_T:
        expr = "cheeky" if t >= CHEEKY_T else "happy"
        y -= abs(math.sin(t * 7 + i)) * 20; x += 8 * math.sin(t * 5)
    else:
        expr = "scared"; x += 3 * math.sin(t * 60 + i)
    return x, y, expr

def bugs(c, t):
    for i, (bx, by, r, col) in enumerate(BUGS):
        if t < BUGS_IN[i] or t >= POPT[i] + 0.45: continue
        sc = pop(t - BUGS_IN[i], 0.35)
        tc = CATCH[i]
        if t < tc:
            x, y, expr = bug_pos(i, t)
            if expr == "cheeky": sc *= 1.0 + 0.25 * pop(t - CHEEKY_T, 0.35)
            germ(c, x, y, r * sc, col, t, i * 1.3, expr)
            continue
        q = t - tc
        x0, y0, _ = bug_pos(i, tc)
        p = clamp((q - 0.3) / (POPT[i] - tc - 0.3))
        x = x0 + 28 * math.sin(q * 8) * (q > 0.3); y = y0 - 330 * ease_in_out(p)
        if t < POPT[i]:
            germ(c, x, y, r * 0.8, col, t, i * 1.3, "scared")
            br = r * 1.55 * pop(q, 0.35)
            c.arc(x, y + r * 0.1, br, 0, 2 * math.pi)
            c.set_source_rgba(0.8, 0.93, 1, 0.35); c.fill_preserve()
            c.set_source_rgba(0.3, 0.6, 0.95, 0.95); c.set_line_width(6); c.stroke()
            c.set_source_rgba(1, 1, 1, 0.9); c.arc(x - br * 0.4, y - br * 0.4, br * 0.18, 0, 2 * math.pi); c.fill()
        else:
            pp = t - POPT[i]
            px = x0 + 28 * math.sin((POPT[i] - tc) * 8); py = y0 - 330
            big = 1.5 if i == 4 else 1.0
            burst(c, px, py, 95 * big * pop(pp, 0.15), (0.75, 0.92, 1.0))
            draw_text(c, "POP!", px, py, int(56 * big), scale=pop(pp, 0.15), fill=(255, 255, 255), sw=8)

def target(i):
    x, y, r, col = BUGS[i]
    if i == 4: return (x + 60, y + 95, -0.35, 1)
    if y < 1150 + OFF: return (x, y + 95, 0.0, 1)        # upper tooth: bristles up
    return (x, y - 95, 0.0, -1)                    # lower tooth: bristles down

SQ_POS = (470, 590)

def brush_state(t):
    """returns (x, y, ang, flip, scrub_amp) or None"""
    if t < BRUSH_IN or t >= BRUSH_OUT + 0.6: return None
    if t < SQUEEZE[0]:
        p = ease_in_out((t - BRUSH_IN) / (SQUEEZE[0] - BRUSH_IN))
        return (lerp(1400, SQ_POS[0], p), SQ_POS[1] + 40 * math.sin(p * math.pi), 0.0, 1, 0)
    if t < BRUSH_T:
        return (SQ_POS[0], SQ_POS[1], 0.0, 1, 0)
    # path of keyframes: (time, x, y, ang, flip)
    pts = [(BRUSH_T, SQ_POS[0], SQ_POS[1], 0.0, 1)]
    for i in range(4):
        x, y, a, f = target(i)
        pts.append((CATCH[i] - 0.45, x, y, a, f)); pts.append((CATCH[i] + 0.55, x, y, a, f))
    # sweep along all the teeth while the cheeky bug laughs
    pts += [(25.0, 540, UP_Y + 95, 0.0, 1), (26.6, 760, UP_Y + 95, 0.0, 1)]
    x, y, a, f = target(4)
    pts += [(CATCH[4] - 0.45, x, y, a, f), (CATCH[4] + 0.6, x, y, a, f), (BRUSH_OUT + 0.6, 1500, y - 200, 0.0, 1)]
    for (t0, x0, y0, a0, f0), (t1, x1, y1, a1, f1) in zip(pts, pts[1:]):
        if t0 <= t < t1:
            p = ease_in_out((t - t0) / (t1 - t0))
            moving = not (x0 == x1 and y0 == y1)
            flip = f1 if p > 0.5 else f0
            amp = 0 if t >= CATCH[4] + 0.6 else (14 if moving else 40)
            return (lerp(x0, x1, p), lerp(y0, y1, p), lerp(a0, a1, p), flip, amp)
    return None

def paste_level(t):
    return keys(t, [(SQUEEZE[0] + 0.3, 0.0), (SQUEEZE[1] - 0.1, 1.0), (BRUSH_T + 0.6, 1.0), (CATCH[0] + 0.3, 0.0)])

def close_frame(c, t):
    global MBG
    if MBG is None: MBG = make_mouth_bg()
    c.set_source_surface(MBG); c.paint()
    mouth(c, t)
    bugs(c, t)
    bs = brush_state(t)
    if bs:
        x, y, a, flip, amp = bs
        sx = amp * math.sin(2 * math.pi * 5 * t)
        sy = amp * 0.3 * math.cos(2 * math.pi * 10 * t)
        f = clamp((t - (BRUSH_T + 0.6)) / 0.6) * clamp((BRUSH_OUT - t) / 0.4)
        expr = "happy" if t < BACK_T or t > CATCH[4] else "shout"
        mr_brush(c, t, x + sx, y + sy, a, 1.0, flip, expr=expr, paste=paste_level(t), foam=f, fsc=1.15)
    if SQUEEZE[0] - 0.3 <= t < SQUEEZE[1] + 0.4:
        p_in = ease_in_out((t - (SQUEEZE[0] - 0.3)) / 0.4)
        p_out = ease_in_out((t - SQUEEZE[1]) / 0.4)
        L = 150 * paste_level(t)
        nx = SQ_POS[0] - 66 + L + 10; ny = SQ_POS[1] - 150
        ox = (1 - p_in + p_out) * 700
        tube(c, nx + ox, ny - ox * 0.3, -0.35, squeeze=clamp((t - SQUEEZE[0]) / 0.8))

MBG = None

# ---------------- text ----------------
def cap(c, t, txt, start, end, y=300, size=100, fill=(255, 255, 255), sw=10):
    if start <= t < end:
        draw_text(c, txt, W / 2, y, size, scale=pop(t - start, 0.35), fill=fill, sw=sw)

def text_layer(c, t):
    if t < LOLLY[0]:
        draw_text(c, "Zuba Stories", W / 2, 280, 140, scale=pop(t - 0.1, 0.5), fill=(255, 200, 40))
        draw_text(c, "Zuba Brushes", W / 2, 480, 115, scale=pop(t - 0.6, 0.4))
        draw_text(c, "Her Teeth!", W / 2, 610, 120, scale=pop(t - 0.8, 0.4), fill=LEMON)
        return
    cap(c, t, "Yum! A lollipop!", LOLLY[0] + 0.1, LOLLY[0] + 1.8, fill=PINKT)
    cap(c, t, "Lick! Lick! Lick!", LOLLY[0] + 1.8, YAWN_T, fill=LEMON)
    cap(c, t, "Yaaawn...", YAWN_T, YAWN_T + 0.8, fill=BLUE)
    cap(c, t, "Bedtime!", YAWN_T + 0.7, WAIT_T, y=430, fill=BLUE)
    cap(c, t, "WAIT!", WAIT_T, TALK_T, y=330, size=170, fill=RED, sw=14)
    cap(c, t, "Brush your teeth!", TALK_T, GRIN_T + 0.1, y=300, size=100, fill=GREEN)
    cap(c, t, "Okay! Cheese!", GRIN_T + 0.1, CLOSE_T, y=430, size=95, fill=YEL)
    # close-up
    cap(c, t, "Hee hee! Sugar bugs!", BUGS_IN[0], 15.0, y=250, fill=GREEN)
    cap(c, t, "Munch! Munch!", 15.0, BRUSH_IN, y=250, fill=LEMON)
    cap(c, t, "Here comes Mr. Brush!", BRUSH_IN, SQUEEZE[0], y=250, size=95, fill=BLUE)
    cap(c, t, "Squeeeeze!", SQUEEZE[0], BRUSH_T, y=250, fill=PINKT)
    cap(c, t, "Brush! Brush! Brush!", BRUSH_T, CHEEKY_T, y=250, fill=LEMON)
    if BRUSH_T <= t < BRUSH_T + 1.6:
        for i in (0, 1, 2, 3):
            x, y, _ = bug_pos(i, t)
            draw_text(c, "Eek!", x, y - BUGS[i][2] - 45, 46, scale=pop(t - BRUSH_T - i * 0.15, 0.3), sw=7)
    for i in range(5):
        en, rw = NUMS[i]
        endt = POPT[i] + 1.05 if i < 4 else POPT[i] + 1.3
        if POPT[i] <= t < endt:
            draw_text(c, f"{i + 1}  {rw}!", W / 2, 1640, 100, scale=pop(t - POPT[i], 0.3), fill=YEL, sw=10)
    cap(c, t, "Hee hee! Can't reach me!", CHEEKY_T, BACK_T, y=250, fill=GREEN)
    cap(c, t, "Brush the back teeth too!", BACK_T, POPT[4], y=250, size=95, fill=LEMON)
    cap(c, t, "Rinse! Swish! Swish!", RINSE[0], CLEAN_T, y=250, fill=BLUE)
    cap(c, t, "Sparkly clean!", CLEAN_T, OUT_T, y=250, fill=YEL)
    # bathroom again
    cap(c, t, "Shiny teeth!", OUT_T + 0.2, DANCE_T, y=300, fill=YEL)
    cap(c, t, "Yego!", OUT_T + 0.7, DANCE_T, y=430, size=110, fill=LEMON)
    cap(c, t, "The toothbrush dance!", DANCE_T, DANCE_T + 2.5, y=300, fill=PINKT)
    cap(c, t, "Wiggle! Wiggle!", DANCE_T + 2.5, NIGHT_T, y=300, fill=GREEN)
    cap(c, t, "Goodnight, Mr. Brush!", NIGHT_T + 0.3, END_T, y=300, size=95, fill=BLUE)
    if t >= END_T:
        p = t - END_T
        draw_text(c, "Brush your teeth", W / 2, 280, 100, scale=pop(p, 0.35), fill=(140, 255, 160))
        draw_text(c, "twice a day!", W / 2, 400, 100, scale=pop(p - 0.3, 0.35), fill=(140, 255, 160))
        draw_text(c, "Subscribe for more", W / 2, 600, 80, scale=pop(p - 1.4, 0.35))
        draw_text(c, "Zuba Stories!", W / 2, 710, 90, scale=pop(p - 1.6, 0.35), fill=(255, 200, 40))

# ---------------- frame ----------------
def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    if t < CLOSE_T or t >= OUT_T:
        wide_frame(c, t)
    else:
        close_frame(c, t)
    text_layer(c, t)
    wa = 0.0
    for a in (CLOSE_T, OUT_T):
        if a - 0.3 <= t < a: wa = max(wa, (t - (a - 0.3)) / 0.3)
        if a <= t < a + 0.3: wa = max(wa, 1 - (t - a) / 0.3)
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
