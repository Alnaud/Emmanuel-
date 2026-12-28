"""Zuba Stories Ep 13 - Zuba Learns to Ride a Bike.
A shiny new bike! "Igare!" (Bike!) Ding! Ding! "Here I go!" Wobble... wobble... CRASH! into the bush.
"Oops!" Try again! Pedal! Pedal! BONK! into the banana tree - and a banana drops on her head:
"Not the banana AGAIN!" "I can't do it..." Pip hops in: "Don't give up, Zuba! I'll help you!"
Pip holds the seat - Rimwe, Kabiri, Gatatu - and lets go. "Pip... are you still holding me?" "Nope!"
"I'M RIDING!" WHEEE! Ding! Ding! "No more wobbles!" ... "Uh oh... how do I STOP?!" CRASH! - into
the bush again. Ha ha ha! "Next time: BRAKES!" Lesson: keep trying - you'll get there!"""
import math, subprocess, sys, os
import numpy as np
import cairocffi as cairo
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as M
from common import W, H, FPS, INK, clamp, pop, ease_in_out, hare, banana
import ep01_last_banana as E1
from ep01_last_banana import zuba, burst, lerp, keys

FY = E1.FY       # 1530 ground line

def draw_text(c, txt, cx, cy, size, scale=1.0, alpha=1.0, maxw=1010, **kw):
    """common.draw_text, shrunk to fit the 1080 px width"""
    w = M.text_surface(txt, size, **kw)[1]
    M.draw_text(c, txt, cx, cy, size, scale=scale * min(1.0, maxw / w), alpha=alpha, **kw)

# ---------------- sad face for Zuba ----------------
_face0 = E1.face
def _face(c, hx, hy, t, expr, look):
    if expr != "sad":
        return _face0(c, hx, hy, t, expr, look)
    c.set_source_rgba(1, 0.4, 0.4, 0.35)
    c.arc(hx - 58, hy + 30, 18, 0, 2 * math.pi); c.fill()
    c.arc(hx + 58, hy + 30, 18, 0, 2 * math.pi); c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for d in (-1, 1):
        c.set_source_rgb(1, 1, 1); c.arc(hx + d * 38, hy - 8, 22, 0, 2 * math.pi); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
        c.arc(hx + d * 38, hy + 2, 12, 0, 2 * math.pi); c.fill()
        c.set_line_width(7)   # droopy brows
        c.move_to(hx + d * 18, hy - 42); c.line_to(hx + d * 56, hy - 32); c.stroke()
    c.set_line_width(7)
    c.move_to(hx - 28, hy + 62); c.curve_to(hx - 10, hy + 44, hx + 10, hy + 44, hx + 28, hy + 62); c.stroke()
    # a little tear
    c.set_source_rgb(0.45, 0.75, 1.0)
    ty = hy + 22 + 30 * ((t * 0.8) % 1)
    c.move_to(hx + 52, ty - 14); c.curve_to(hx + 62, ty, hx + 60, ty + 8, hx + 52, ty + 8)
    c.curve_to(hx + 44, ty + 8, hx + 42, ty, hx + 52, ty - 14); c.fill()
E1.face = _face

# ---------------- timeline ----------------
S = dict(title=0.0, new=3.6, climb=6.6, try1=8.0, crash1=11.0, pop1=11.8, again=13.6, try2=14.6,
         bonk=16.6, banana=17.2, fall=17.8, sad=19.6, pip=21.0, help=22.4, hop=25.4, ride=26.6,
         letgo=29.6, riding=33.0, back=34.2, loop=36.6, uhoh=38.0, crash2=40.0, pop2=40.6, lesson=43.2)
TOTAL = 48.5
COUNTS = (27.0, 28.0, 29.0)

BX0 = 470          # parked bike
CRASH_X = 720      # bike stuck at the bush
TREE_X = 542       # bike stopped by the tree (facing left)
ZSIT = 640         # Zuba sits on the ground after the bonk
PIP_IN = 850
PIP_STOP = 360
BUSH = 1000
POPX = 940         # where Zuba's head pops out of the bush

ZUBA_COL = (255, 210, 40)
PIP_COL = (215, 200, 255)
WHITE = (255, 255, 255)
RED_T = (255, 120, 110)
GREEN_T = (140, 255, 160)

RED = (0.92, 0.22, 0.25)
RED_DARK = (0.7, 0.12, 0.16)
TYRE = (0.22, 0.2, 0.28)
R = 72             # wheel radius
WB = 135           # half wheelbase
HIP = (-58, -228)  # Zuba's hip on the seat (bike coords)
GRIP = (75, -248)
BB = (-5, -70)

# ---------------- the bike ----------------
def bike(c, t, spin=0.0, crank=0.0, bow=0.0, ring=False):
    """bike in local coords: origin = ground under the pedals, front wheel to +x"""
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    def wheel(wx):
        cy = -R
        c.arc(wx, cy, R, 0, 2 * math.pi); c.set_source_rgb(*INK); c.set_line_width(24); c.stroke()
        c.arc(wx, cy, R, 0, 2 * math.pi); c.set_source_rgb(*TYRE); c.set_line_width(14); c.stroke()
        c.arc(wx, cy, R - 12, 0, 2 * math.pi); c.set_source_rgb(0.75, 0.78, 0.85); c.set_line_width(5); c.stroke()
        c.set_source_rgb(0.7, 0.72, 0.8); c.set_line_width(3)
        for k in range(8):
            a = spin + k * math.pi / 4
            c.move_to(wx, cy); c.line_to(wx + (R - 12) * math.cos(a), cy + (R - 12) * math.sin(a)); c.stroke()
        # one bright spoke-bead so the spin reads
        c.arc(wx + 40 * math.cos(spin), cy + 40 * math.sin(spin), 8, 0, 2 * math.pi)
        c.set_source_rgb(1, 0.85, 0.2); c.fill()
        c.arc(wx, cy, 12, 0, 2 * math.pi); c.set_source_rgb(0.6, 0.62, 0.7); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    wheel(-WB); wheel(WB)
    rear = (-WB, -R); front = (WB, -R)
    sj = (-48, -195); ht = (108, -215); hb = (122, -160)
    def tube(a, b, w=16, col=RED):
        c.move_to(*a); c.line_to(*b)
        c.set_source_rgb(*INK); c.set_line_width(w + 9); c.stroke()
        c.move_to(*a); c.line_to(*b)
        c.set_source_rgb(*col); c.set_line_width(w); c.stroke()
    tube(sj, rear, 12, RED_DARK); tube(BB, rear, 12, RED_DARK)
    tube(BB, sj); tube(sj, ht); tube(BB, hb); tube(ht, front, 13)
    # mudguard over the front wheel
    c.arc(WB, -R, R + 16, math.pi * 1.1, math.pi * 1.7); c.set_source_rgb(*INK); c.set_line_width(14); c.stroke()
    c.arc(WB, -R, R + 16, math.pi * 1.1, math.pi * 1.7); c.set_source_rgb(1, 0.85, 0.2); c.set_line_width(7); c.stroke()
    # seat post + seat
    tube(sj, (-58, -232), 10, (0.6, 0.62, 0.7))
    c.save(); c.translate(-62, -236); c.scale(48, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.3, 0.22, 0.4); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    # stem + handlebar
    tube(ht, (100, -255), 10, (0.6, 0.62, 0.7))
    c.move_to(100, -255); c.curve_to(95, -268, 85, -262, GRIP[0], GRIP[1])
    c.set_source_rgb(*INK); c.set_line_width(14); c.stroke()
    c.arc(GRIP[0], GRIP[1], 11, 0, 2 * math.pi); c.set_source_rgb(0.2, 0.75, 0.95); c.fill()
    # streamers
    for k, col in enumerate([(1, 0.4, 0.7), (1, 0.9, 0.3), (0.4, 0.85, 1)]):
        c.move_to(GRIP[0] - 4, GRIP[1] + 4)
        fl = math.sin(t * 14 + k)
        c.curve_to(GRIP[0] - 20, GRIP[1] + 20 + k * 6, GRIP[0] - 30, GRIP[1] + 30 + fl * 8,
                   GRIP[0] - 40 - k * 6, GRIP[1] + 42 + k * 8 + fl * 10)
        c.set_source_rgb(*col); c.set_line_width(5); c.stroke()
    # bell
    by = -272 - (3 * math.sin(t * 60) if ring else 0)
    c.arc(108, by, 13, math.pi, 2 * math.pi); c.close_path()
    c.set_source_rgb(1, 0.82, 0.15); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    # chainring + crank + pedals
    c.arc(*BB, 24, 0, 2 * math.pi); c.set_source_rgb(0.6, 0.62, 0.7); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    for d in (0, math.pi):
        a = crank + d
        p = (BB[0] + 32 * math.cos(a), BB[1] + 32 * math.sin(a))
        c.move_to(*BB); c.line_to(*p); c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
        c.rectangle(p[0] - 14, p[1] - 5, 28, 10); c.set_source_rgb(0.3, 0.3, 0.38); c.fill()
    if bow > 0:   # big pink present bow on the handlebar
        s = pop(bow, 0.3)
        c.save(); c.translate(98, -262); c.scale(s, s)
        for d in (-1, 1):
            c.move_to(0, 0); c.curve_to(d * 50, -50, d * 70, 10, 0, 0)
            c.set_source_rgb(1, 0.45, 0.7); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
            c.move_to(0, 0); c.line_to(d * 26, 45); c.set_source_rgb(1, 0.45, 0.7); c.set_line_width(10); c.stroke()
        c.arc(0, 0, 13, 0, 2 * math.pi); c.set_source_rgb(1, 0.6, 0.8); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
        c.restore()

def pedal_feet(crank):
    out = []
    for d in (0, math.pi):
        a = crank + d
        p = (BB[0] + 32 * math.cos(a), BB[1] + 32 * math.sin(a))
        out.append((p[0] - HIP[0], p[1] - 4 - HIP[1]))
    return out

def rider(c, t, x, facing=1, tilt=0.0, spin=0.0, crank=0.0, lift=0.0, on=True, bob=0.0, ring=False,
          expr="happy", look=(1, 0), feet_out=False, wave=False, bow=0.0, pivot=0.0, hop=0.0):
    """bike (+ Zuba riding it). tilt rotates around the ground point `pivot` (bike coords)."""
    c.save()
    if abs(facing) < 0.03: facing = 0.03 if facing >= 0 else -0.03
    c.translate(x + facing * pivot, FY - lift); c.rotate(tilt * facing); c.translate(-facing * pivot, 0)
    c.scale(facing, 1)
    bike(c, t, spin, crank, bow, ring)
    if on:
        c.save(); c.translate(0, -FY)
        f1, f2 = pedal_feet(crank)
        if feet_out:
            k = 10 * math.sin(t * 30)
            f1 = (150, 90 + k); f2 = (130, 120 - k)
        lh = (GRIP[0] - HIP[0] - 18, GRIP[1] - HIP[1] + 122 + bob)
        rh = (GRIP[0] - HIP[0] + 4, GRIP[1] - HIP[1] + 118 + bob)
        if wave:
            rh = (100 + 30 * math.sin(t * 16), -150)
        zuba(c, t, HIP[0], jump=FY - 150 - (FY + HIP[1]) + bob + hop, lf=f2, rf=f1, lh=lh, rh=rh,
             expr=expr, look=(look[0] * facing, look[1]))
        c.restore()
    c.restore()

# ---------------- scenery ----------------
BUSH_BLOBS = [(905, 1480, 70, 0.30), (950, 1400, 95, 0.36), (1040, 1340, 110, 0.30), (1075, 1460, 100, 0.34),
              (980, 1500, 85, 0.40), (1000, 1290, 70, 0.36), (920, 1330, 60, 0.42), (1060, 1240, 55, 0.40)]

def bush(c, t):
    sh = 0.0
    for t0 in (S["crash1"], S["crash2"]):
        if t0 <= t < t0 + 1.2: sh = 14 * math.exp(-(t - t0) * 3) * math.sin((t - t0) * 40)
    c.save(); c.translate(sh, 0)
    for x, y, r, g in BUSH_BLOBS:
        c.arc(x, y, r + 8, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
    for x, y, r, g in BUSH_BLOBS:
        c.arc(x, y, r, 0, 2 * math.pi); c.set_source_rgb(0.18, g + 0.24, 0.16); c.fill()
        c.arc(x - r * 0.3, y - r * 0.3, r * 0.35, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
    for k, (x, y) in enumerate([(930, 1380), (1010, 1300), (1050, 1420), (960, 1480)]):   # berries
        c.arc(x, y, 11, 0, 2 * math.pi); c.set_source_rgb(1, 0.3, 0.45); c.fill()
    c.restore()

def leaf_shape(c, x, y, a, s, col=(0.3, 0.75, 0.25)):
    c.save(); c.translate(x, y); c.rotate(a); c.scale(s, s)
    c.move_to(-22, 0); c.curve_to(-8, -16, 8, -16, 22, 0); c.curve_to(8, 16, -8, 16, -22, 0)
    c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    c.restore()

def leaf_burst(c, t, t0, x, y):
    p = t - t0
    if not (0 <= p < 1.6): return
    for k in range(14):
        a = -math.pi * (0.1 + 0.8 * k / 13)
        v = 520 + 140 * ((k * 37) % 5)
        lx = x + math.cos(a) * v * p; ly = y + math.sin(a) * v * p + 700 * p * p
        leaf_shape(c, lx, ly, p * 6 + k, 1.2, (0.25 + 0.05 * (k % 3), 0.7, 0.22))

def head_leaves(c, x, y):
    for dx, dy, a in [(-60, -95, -0.6), (10, -112, 0.3), (70, -80, 1.0), (-20, -60, 2.2)]:
        leaf_shape(c, x + dx, y + dy, a, 1.1)

def bunch(c, t):
    """banana bunch hanging from the tree; one falls on Zuba"""
    for k, (dx, dy, a) in enumerate([(-30, 0, -1.9), (0, 10, -1.57), (30, 0, -1.25), (-15, 40, -1.75), (15, 40, -1.4)]):
        if k == 1 and t >= S["banana"] - 0.55: continue
        banana(c, 380 + dx, 930 + dy, a, 0.75)
    c.set_source_rgb(0.45, 0.33, 0.16); c.set_line_width(10); c.move_to(380, 880); c.line_to(380, 925); c.stroke()

def falling_banana(c, t):
    t0 = S["banana"] - 0.55
    if t < t0: return
    hx, hy = TREE_X + 58, FY - 228 - 240 - 108     # top of Zuba's head
    if t < S["banana"]:
        q = (t - t0) / 0.55
        banana(c, lerp(380, hx, q), lerp(940, hy, q) - 160 * math.sin(math.pi * q), -1.57 + 5 * q, 0.75); return
    q = clamp((t - S["banana"]) / 0.6)
    if q < 1:
        banana(c, lerp(hx, 430, q), lerp(hy, FY + 12, q * q) - 180 * math.sin(math.pi * q * 0.7), 3.5 + 6 * q, 0.75); return
    banana(c, 430, FY + 12, 0.15, 0.75)

def stars_ring(c, t, x, y):
    for k in range(4):
        a = t * 4 + k * math.pi / 2
        E1.star(c, x + 130 * math.cos(a), y - 120 + 30 * math.sin(a), 26)

def ding(c, t, t0, x, y):
    p = t - t0
    if not (0 <= p < 0.7): return
    for k in range(3):
        rr = 30 + 40 * p + k * 22
        c.arc(x, y, rr, -0.9, 0.9); c.set_source_rgba(1, 0.85, 0.2, 1 - p / 0.7); c.set_line_width(6); c.stroke()

# ---------------- motion ----------------
def run(t, speed=2.4):
    k = math.sin(t * speed * 2 * math.pi)
    return dict(lf=(-35 + 30 * k, 150), rf=(35 - 30 * k, 150), jump=abs(k) * 10)

def ride_state(t):
    """returns dict for rider() or None. Also 'zuba' key: how Zuba is drawn if not on bike."""
    s = S
    if t < s["climb"]:
        return dict(x=BX0, on=False, bow=1.0 - clamp((t - 5.2) / 0.3) if t > 5.2 else 1.0, ring=5.4 < t < 6.4)
    if t < s["try1"]:
        q = clamp((t - s["climb"] - 0.3) / 0.6)
        return dict(x=BX0, on=q >= 1, tilt=0.05 * math.sin(t * 12) if q >= 1 else 0.0)
    if t < s["crash1"]:
        lt = t - s["try1"]
        x = keys(lt, [(0, BX0), (3.0, CRASH_X)])
        w = (0.12 + 0.05 * lt) * math.sin(t * 9)
        return dict(x=x, tilt=w, spin=x / R, crank=x / R * 0.8, expr="surprised" if lt > 2.0 else "happy",
                    bob=8 * math.sin(t * 18), look=(1, 0))
    if t < s["again"]:
        q = clamp((t - s["crash1"]) / 0.15)
        return dict(x=CRASH_X, tilt=0.2 * q, pivot=WB + R * 0.6, spin=CRASH_X / R + (t - s["crash1"]) * 9,
                    on=False, crank=CRASH_X / R * 0.8)
    if t < s["try2"]:
        q = clamp((t - s["again"] - 0.2) / 0.5)
        f = math.cos(math.pi * q)
        return dict(x=CRASH_X, tilt=0.2 * (1 - clamp((t - s["again"]) / 0.2)), pivot=WB + R * 0.6, facing=f,
                    on=False, spin=0, crank=0)
    if t < s["bonk"]:
        lt = t - s["try2"]
        x = keys(lt, [(0, CRASH_X), (2.0, TREE_X)])
        return dict(x=x, facing=-1, tilt=0.14 * math.sin(t * 10), spin=-x / R, crank=-x / R * 0.9,
                    expr="happy" if lt < 1.6 else "surprised", bob=8 * math.sin(t * 22))
    if t < s["fall"]:
        p = t - s["bonk"]
        sq = 0.4 * max(0, 1 - p / 0.3)
        expr = "ouch" if p < 0.6 else ("dizzy" if t > s["banana"] + 0.1 else "surprised")
        return dict(x=TREE_X, facing=-1, tilt=-0.06 * math.exp(-p * 5) * math.sin(p * 30), spin=-TREE_X / R,
                    crank=-TREE_X / R * 0.9, expr=expr, look=(-0.3, -1), stars=t > s["banana"] + 0.1)
    if t < s["hop"]:
        return dict(x=TREE_X, facing=-1, on=False, spin=-TREE_X / R, crank=-TREE_X / R * 0.9)
    if t < s["ride"]:
        q = clamp((t - s["hop"] - 0.15) / 0.5)
        return dict(x=TREE_X, facing=-math.cos(math.pi * q), on=t > s["hop"] + 0.7,
                    spin=0, crank=0, expr="happy")
    if t < s["riding"]:
        x = ride_x(t)
        lt = t - s["ride"]
        w = 0.06 * math.sin(t * 7) * max(0.3, 1 - lt / 3)
        expr = "happy"
        look = (1, 0)
        if s["letgo"] + 0.6 < t < s["letgo"] + 2.2: look = (-1, 0)
        if t > 31.8: expr, look = "surprised", (-1, 0)
        return dict(x=x, tilt=w, spin=x / R, crank=lt * 6.0, expr=expr, look=look, bob=4 * math.sin(t * 12))
    if t < s["back"]:
        x = ride_x(t)
        return dict(x=x, spin=x / R, crank=x / R * 0.9, expr="laugh", look=(1, 0))
    if t < s["loop"]:
        x = lerp(1350, -320, (t - s["back"]) / (s["loop"] - s["back"]))
        return dict(x=x, facing=-1, spin=-x / R, crank=-x / R * 0.9, expr="laugh", ring=t < 35.4 or 35.9 < t < 36.4,
                    wave=False, look=(1, 0), hop=40 * max(0, math.sin((t - s["back"]) * 5)) if 35.2 < t < 35.85 else 0)
    if t < s["crash2"]:
        x = ride_x(t)
        uh = t > s["uhoh"]
        return dict(x=x, spin=x / R, crank=x / R * 0.9, expr="surprised" if uh else "laugh", feet_out=t > 38.6,
                    tilt=0.08 * math.sin(t * 16) if t > 38.6 else 0.0, look=(1, 0) if not uh else (1, -0.3),
                    wave=t < s["uhoh"] - 0.2 and t > 37.0)
    q = clamp((t - s["crash2"]) / 0.15)
    return dict(x=CRASH_X, tilt=0.2 * q, pivot=WB + R * 0.6, spin=CRASH_X / R + (t - s["crash2"]) * 9, on=False,
                crank=0.7)

def ride_x(t):
    s = S
    if t < s["letgo"]:
        return keys(t, [(s["ride"], TREE_X), (s["letgo"], 640)])
    if t < s["riding"]:
        return lerp(640, 735, (t - s["letgo"]) / (s["riding"] - s["letgo"]))
    if t < s["back"]:
        q = clamp((t - s["riding"]) / 0.9)
        return lerp(735, 1400, q * q)
    # loop: re-enter from the left, slow down, then speed up into the bush
    if t < s["uhoh"]:
        q = clamp((t - s["loop"]) / (s["uhoh"] - s["loop"]))
        return lerp(-320, 300, 1 - (1 - q) ** 2)
    q = clamp((t - s["uhoh"]) / (s["crash2"] - s["uhoh"]))
    return lerp(300, CRASH_X, q ** 1.6)

def zuba_off_bike(c, t):
    """Zuba when she isn't on the bike"""
    s = S
    if t < s["new"]:
        w = math.sin(t * 2 * math.pi * 2.5) * 40
        zuba(c, t, 760, lh=(-130 - w, -150), expr="happy", look=(-0.5, 0))
        return
    if t < s["climb"]:
        lt = t - s["new"]
        if lt < 1.6:
            j = 70 * abs(math.sin(lt * 2 * math.pi / 0.8))
            zuba(c, t, 760, jump=j, lh=(-110, -170), rh=(110, -170), expr="surprised" if lt < 0.4 else "laugh",
                 look=(-1, 0.3))
        else:   # rings the bell
            zuba(c, t, 760 - 60 * ease_in_out(clamp((lt - 1.6) / 0.3)), lh=(-170, 0), expr="laugh", look=(-1, 0.3),
                 rh=(90, -150 + 20 * math.sin(t * 20)) if lt > 1.8 else None)
        return
    if t < s["try1"]:
        q = clamp((t - s["climb"] - 0.3) / 0.6)
        if q < 1:
            x = lerp(700, BX0 + HIP[0], ease_in_out(q))
            zuba(c, t, x, jump=(FY - 150 - (FY + HIP[1])) * ease_in_out(q) + 150 * math.sin(math.pi * q),
                 expr="happy", lh=(-100, -170), rh=(100, -170), look=(-1, 0))
        return
    if s["crash1"] <= t < s["again"]:
        p = t - s["crash1"]
        if p < 0.35:   # flies over the handlebars into the bush
            q = p / 0.35
            x = lerp(CRASH_X + HIP[0], BUSH, q)
            zuba(c, t, x, jump=78 + 120 * math.sin(math.pi * q) - 260 * q * q, rot=1.8 * q,
                 lh=(-120, -160), rh=(120, -160), expr="surprised")
            return
        if t >= s["pop1"]:   # head pops out of the bush with leaves
            q = t - s["pop1"]
            d = lerp(380, 60, min(1.0, pop(q, 0.3)))
            c.save(); c.rectangle(0, 0, W, 1560); c.clip()
            zuba(c, t, POPX, drop=d, expr="surprised" if q < 0.3 else "laugh", look=(-1, 0))
            c.restore()
        return
    if s["again"] <= t < s["try2"]:
        q = clamp((t - s["again"] - 0.2) / 0.7)
        if q < 1:
            x = lerp(POPX, CRASH_X - HIP[0], ease_in_out(q))
            jb = lerp(-60, FY - 150 - (FY + HIP[1]), ease_in_out(q)) + 260 * math.sin(math.pi * q)
            zuba(c, t, x, jump=jb, expr="happy", lh=(-110, -170), rh=(110, -170), look=(-1, 0))
        return
    if s["fall"] <= t < s["hop"]:
        p = t - s["fall"]
        if p < 0.5:   # slides off the back of the bike and plops down
            q = p / 0.5
            x = lerp(TREE_X - HIP[0], ZSIT, q)
            zuba(c, t, x, jump=lerp(78, -110, q * q) + 80 * math.sin(math.pi * q), rot=-0.5 * math.sin(math.pi * q),
                 expr="dizzy", stars=True)
            return
        sitting = dict(drop=110, lf=(-90, 30), rf=(90, 30))
        if t < s["sad"]:
            zuba(c, t, ZSIT, expr="dizzy", stars=True, rot=0.06 * math.sin(t * 6), lh=(-110, 60), rh=(110, 60),
                 **sitting)
            return
        if t < s["help"]:
            zuba(c, t, ZSIT, expr="sad" if t < s["pip"] + 0.8 else "surprised", look=(1, 0) if t > s["pip"] else (0, 1),
                 lh=(-40, 40), rh=(40, 40), **sitting)
            return
        lt = t - s["help"]
        if lt < 0.4:
            zuba(c, t, ZSIT, drop=110 * (1 - lt / 0.4), expr="happy", look=(1, 0))
        elif t < 24.0:
            zuba(c, t, ZSIT, expr="happy", look=(1, -0.2))
        else:
            zuba(c, t, ZSIT, expr="laugh", lh=(-110, -170), rh=(110, -170),
                 jump=45 * max(0, math.sin((t - 24.0) * 2 * math.pi / 0.7)))
        return
    if s["hop"] <= t < s["ride"]:
        q = clamp((t - s["hop"]) / 0.7)
        if q < 1:
            x = lerp(ZSIT, TREE_X + HIP[0], ease_in_out(q))
            zuba(c, t, x, jump=(FY - 150 - (FY + HIP[1])) * ease_in_out(q) + 200 * math.sin(math.pi * q),
                 expr="laugh", lh=(-110, -170), rh=(110, -170))
        return
    if t >= s["pop2"]:
        q = t - s["pop2"]
        if t < s["lesson"]:
            d = lerp(380, 60, min(1.0, pop(q, 0.3)))
            c.save(); c.rectangle(0, 0, W, 1560); c.clip()
            sh = 6 * math.sin(t * 30)
            zuba(c, t, POPX, drop=d, expr="laugh", lh=(-110, -60 + sh) if q > 0.6 else None,
                 rh=(110, -60 + sh) if q > 0.6 else None)
            c.restore()
            return
        lt = t - s["lesson"]
        if lt < 0.8:
            q = lt / 0.8
            zuba(c, t, lerp(POPX, 380, ease_in_out(q)), jump=lerp(-60, 0, q) + 320 * math.sin(math.pi * q),
                 expr="laugh", lh=(-110, -170), rh=(110, -170))
            return
        k = math.sin((lt - 0.8) * 2 * math.pi * 1.0)
        zuba(c, t, 380, jump=40 * abs(k), lh=(-120, -170 if k > 0 else 40), rh=(120, 40 if k > 0 else -170),
             rot=0.1 * k, expr="laugh")
    elif s["crash2"] <= t < s["pop2"]:
        p = t - s["crash2"]
        if p < 0.35:
            q = p / 0.35
            x = lerp(CRASH_X + HIP[0], BUSH, q)
            zuba(c, t, x, jump=78 + 120 * math.sin(math.pi * q) - 260 * q * q, rot=1.8 * q,
                 lh=(-120, -160), rh=(120, -160), expr="surprised")

def pip_frame(c, t):
    s = S
    if t < s["pip"]: return
    if t < s["pip"] + 1.0:
        x = lerp(1250, PIP_IN, ease_in_out(t - s["pip"]))
        hare(c, t, x, FY, facing=-1, jump=60 * abs(math.sin((t - s["pip"]) * 2 * math.pi / 0.5)), expr="happy")
        return
    if t < s["hop"]:
        talk = s["help"] < t < 25.2
        hare(c, t, PIP_IN, FY, facing=-1, expr="happy", talk=talk,
             lh=(-60, -170) if s["help"] < t < 24.0 else None, rh=(-110, -40) if t >= 24.0 else None)
        return
    if t < s["ride"]:
        q = clamp((t - s["hop"]) / 0.8)
        x = lerp(PIP_IN, TREE_X - 205, ease_in_out(q))
        hare(c, t, x, FY, facing=-1 if q < 0.5 else 1, jump=300 * math.sin(math.pi * q), expr="laugh",
             lh=(-80, -150) if q < 1 else None, rh=(80, -150) if q < 1 else None)
        return
    if t < s["letgo"]:   # runs behind, holding the seat
        x = ride_x(t) - 205
        k = math.sin(t * 2.6 * 2 * math.pi)
        hare(c, t, x, FY, facing=1, rh=(118, 2), lh=(100, 20), lf=(-35 + 35 * k, 120), rf=(35 - 35 * k, 120),
             jump=abs(k) * 8, expr="happy", talk=t > 26.1)
        return
    if t < s["letgo"] + 0.6:
        q = (t - s["letgo"]) / 0.6
        x = lerp(ride_x(s["letgo"]) - 205, PIP_STOP, 1 - (1 - q) ** 2)
        hare(c, t, x, FY, facing=1, expr="laugh", lh=(-60, -150), rh=(80, 40))
        return
    if t < s["riding"]:
        talk = 31.8 < t < 33.0
        w = 30 * math.sin(t * 16)
        hare(c, t, PIP_STOP, FY, facing=1, expr="laugh" if talk else "happy", talk=talk,
             rh=(90 + w, -160), lh=(-90 - w, -160) if talk else None, jump=30 * abs(math.sin(t * 9)) if talk else 0)
        return
    if t < s["crash2"]:
        cheer = 34.9 < t < 35.9 or t < s["back"]
        hare(c, t, PIP_STOP, FY, facing=1 if t < 35.4 else -1, expr="laugh" if cheer else "happy",
             jump=60 * abs(math.sin(t * 7)) if cheer else 0, lh=(-80, -170) if cheer else None,
             rh=(80, -170) if cheer else None, look=(1, 0), ears=0.0)
        return
    if t < s["lesson"]:
        sh = 6 * math.sin(t * 30)
        hare(c, t, PIP_STOP, FY, facing=1, expr="laugh" if t > s["crash2"] + 0.4 else "surprised",
             lh=(-90, -40 + sh), rh=(90, -40 + sh), rot=0.05 * math.sin(t * 8))
        return
    lt = t - s["lesson"]
    x = lerp(PIP_STOP, 640, ease_in_out(clamp(lt / 0.8)))
    k = math.sin((lt - 0.8) * 2 * math.pi * 1.0)
    if lt < 0.8:
        hare(c, t, x, FY, facing=1, **run(t))
    else:
        hare(c, t, x, FY, facing=-1, jump=40 * abs(k), lh=(-100, 40 if k > 0 else -170), rh=(100, -170 if k > 0 else 40),
             rot=-0.1 * k, expr="laugh")

# ---------------- frame ----------------
BG = None

def frame(t):
    global BG
    if BG is None: BG = M.make_background()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    sy = 0
    for t0, a in ((S["crash1"], 16), (S["bonk"], 12), (S["crash2"], 18)):
        if t0 <= t < t0 + 0.4: sy = a * (1 - (t - t0) / 0.4) * math.sin(t * 90)
    c.translate(0, sy)
    c.set_source_surface(BG); c.paint()
    c.save(); c.translate(-60, -300); M.sun(c, t); c.restore()
    bunch(c, t)
    st = ride_state(t)
    pip_front = S["pip"] <= t < S["hop"] or t >= S["crash2"]
    if not pip_front: pip_frame(c, t)
    if st is not None:
        stars = st.pop("stars", False)
        x = st.pop("x")
        rider(c, t, x, **st)
        if stars:
            stars_ring(c, t, TREE_X + 58, FY - 228 - 240)
    zuba_off_bike(c, t)
    bush(c, t)
    if pip_front: pip_frame(c, t)
    if S["pop1"] <= t < S["again"] + 0.2:
        q = t - S["pop1"]; d = lerp(380, 60, min(1.0, pop(q, 0.3)))
        head_leaves(c, POPX, FY - 150 + d - 240)
    if S["pop2"] <= t < S["lesson"]:
        q = t - S["pop2"]; d = lerp(380, 60, min(1.0, pop(q, 0.3)))
        head_leaves(c, POPX, FY - 150 + d - 240)
    if t >= S["lesson"]:
        lt = t - S["lesson"]
        if lt >= 0.8:
            k = math.sin((lt - 0.8) * 2 * math.pi)
            c.save(); c.translate(380, FY - 150 - 40 * abs(k)); c.rotate(0.1 * k); c.translate(-380, -(FY - 150))
            head_leaves(c, 380, FY - 150 - 240); c.restore()
    leaf_burst(c, t, S["crash1"], 960, 1300)
    leaf_burst(c, t, S["crash2"], 960, 1300)
    falling_banana(c, t)
    if 5.4 <= t < 6.6:
        ding(c, t, 5.4 + 0.5 * ((t - 5.4) // 0.5), BX0 + 108, FY - 272)
    if S["back"] <= t < S["loop"]:
        bx = lerp(1350, -320, (t - S["back"]) / (S["loop"] - S["back"]))
        for t0 in (34.4, 34.9, 36.0):
            ding(c, t, t0, bx - 108, FY - 272)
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
    if t < s["new"]:
        draw_text(c, "Zuba Stories", W / 2, 260, 140, scale=pop(t - 0.1, 0.5), fill=(255, 200, 40))
        draw_text(c, "Zuba Learns", W / 2, 450, 115, scale=pop(t - 0.6, 0.4), fill=RED_T)
        draw_text(c, "to Ride a Bike!", W / 2, 585, 115, scale=pop(t - 0.8, 0.4) * (1 + 0.04 * math.sin(t * 12)), fill=WHITE)
        return
    cap("A NEW bike!", s["new"] + 0.1, 5.2, size=130, fill=ZUBA_COL)
    cap("Igare!", 4.1, 5.2, y=480, size=110, fill=RED_T)
    cap("(Bike!)", 4.3, 5.2, y=590, size=80)
    cap("Ding! Ding!", 5.4, s["climb"], size=130, fill=(255, 230, 90))
    cap("Here I go!", s["climb"] + 0.1, s["try1"] + 0.3, size=130, fill=ZUBA_COL)
    cap("Wobble...", s["try1"] + 0.3, 10.0, size=120, fill=ZUBA_COL)
    cap("...wobble...", 9.0, 10.0, y=470, size=100, fill=ZUBA_COL)
    cap("Whoa! WHOA!", 10.0, s["crash1"], size=130, fill=RED_T)
    boom("CRASH!", s["crash1"], W / 2, 360, 240, 150, (0.6, 1.0, 0.5), WHITE, 0.8)
    cap("Oops!", s["pop1"] + 0.1, s["again"], size=150, fill=ZUBA_COL)
    cap("Try again!", s["again"], s["try2"] + 0.4, size=130, fill=GREEN_T)
    cap("Pedal! Pedal!", s["try2"] + 0.4, s["bonk"] - 0.2, size=120, fill=ZUBA_COL)
    boom("BONK!", s["bonk"], W / 2, 360, 220, 150, (1, 0.9, 0.3), WHITE, 0.6)
    boom("BONK!", s["banana"], W / 2, 360, 200, 130, (1, 0.95, 0.4), WHITE, 0.5)
    cap("Not the banana", s["banana"] + 0.5, s["sad"], size=105, fill=(255, 235, 90))
    cap("AGAIN!", s["banana"] + 0.7, s["sad"], y=470, size=130, fill=(255, 235, 90))
    cap("I can't do it...", s["sad"] + 0.2, s["pip"] + 1.2, size=110, fill=ZUBA_COL)
    cap("Don't give up,", s["help"], 24.0, size=110, fill=PIP_COL)
    cap("Zuba!", s["help"] + 0.3, 24.0, y=470, size=120, fill=PIP_COL)
    cap("I'll help you!", 24.0, s["hop"] + 0.3, size=120, fill=PIP_COL)
    cap("Look ahead...", s["hop"] + 0.4, COUNTS[0], size=110, fill=PIP_COL)
    cap("...and PEDAL!", 26.0, COUNTS[0], y=470, size=110, fill=PIP_COL)
    for p, word in zip(COUNTS, ("Rimwe!", "Kabiri!", "Gatatu!")):
        cap(word, p, p + 1.0, size=140, fill=(255, 240, 140))
    cap("Pip... are you", s["letgo"] + 0.6, 31.8, size=105, fill=ZUBA_COL)
    cap("still holding me?", s["letgo"] + 0.8, 31.8, y=470, size=100, fill=ZUBA_COL)
    cap("Nope!", 31.8, s["riding"], size=160, fill=PIP_COL)
    boom("I'M RIDING!", s["riding"], W / 2, 380, 300, 125, (1, 0.6, 0.8), WHITE, 1.2)
    cap("WHEEE!", s["back"], 35.6, size=150, fill=ZUBA_COL)
    cap("Ding! Ding!", 35.0, s["loop"], y=480, size=100, fill=(255, 230, 90))
    cap("No more wobbles!", s["loop"] + 0.2, s["uhoh"], size=110, fill=GREEN_T)
    cap("Uh oh...", s["uhoh"], 38.6, size=130, fill=ZUBA_COL)
    cap("How do I STOP?!", 38.6, s["crash2"], size=115, fill=RED_T)
    boom("CRASH!", s["crash2"], W / 2, 360, 240, 150, (0.6, 1.0, 0.5), WHITE, 0.8)
    cap("Ha ha ha!", s["pop2"] + 0.2, s["lesson"], size=130, fill=ZUBA_COL)
    cap("Next time: BRAKES!", 41.6, s["lesson"], y=470, size=100, fill=PIP_COL)
    if t >= s["lesson"]:
        p = t - s["lesson"]
        draw_text(c, "Keep trying!", W / 2, 280, 125, scale=pop(p, 0.35), fill=GREEN_T, sw=14)
        draw_text(c, "You'll get there!", W / 2, 420, 105, scale=pop(p - 0.3, 0.35), fill=GREEN_T, sw=14)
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
