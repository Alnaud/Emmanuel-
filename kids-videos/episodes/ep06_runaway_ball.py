"""Zuba Stories Ep 6 - Zuba and the Runaway Ball (our own story).
Zuba bounces her new ball, gives it one BIG kick - and it runs away! It bounces off
the screen, comes back, BONKs Pip on the head, BOINGs off Kobe's shell and gets stuck
high up in the acacia tree. Jump? Too short. Big jump? Too short. Tiny tortoise hop? Ha!
Zuba has an idea: let's work together! Rimwe - Kobe, Kabiri - Zuba, Gatatu - Pip.
Wobble... wobble... Got it! The tower tumbles, PLOP, everyone laughs and plays catch.
Lesson: teamwork makes it work."""
import math, subprocess, sys, os
import numpy as np
import cairocffi as cairo
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as M
from common import W, H, FPS, INK, clamp, pop, ease_in_out, hare, tortoise
from ep01_last_banana import zuba, burst, keys, lerp, star
import ep02_tortoise_hare as E2
import ep03_bakame_hyena as E3

def draw_text(c, txt, cx, cy, size, scale=1.0, alpha=1.0, maxw=1010, **kw):
    """common.draw_text, shrunk to fit the 1080 px width"""
    w = M.text_surface(txt, size, **kw)[1]
    M.draw_text(c, txt, cx, cy, size, scale=scale * min(1.0, maxw / w), alpha=alpha, **kw)

# ---------------- timeline ----------------
TOTAL = 46.5
BOUNCE_T = 3.5
WIND_T = 6.1
KICK_T = 7.0
CHASE_T = 8.2
BACK_T = 9.6
BONK_T = 11.5
SHELL_T = 12.3
STUCK_T = 13.3
TRY_T = 15.5
ZJUMP_T = 15.6
PJUMP_T = 17.0
KHOP_T = 18.4
SAD_T = 19.4
IDEA_T = 20.8
TOGETHER_T = 22.0
COUNT_T = (23.6, 24.6, 25.6)
WOBBLE_T = 26.4
GOT_T = 28.0
TOPPLE_T = 29.0
FALL_T = 29.6
PLOP_T = 30.2
LAND_T = 32.3
LAUGH_T = 32.4
PLAY_T = 34.4
PASS_T = 36.0
LESSON_T = 39.5

FY = 1530
GB = FY - 50            # ball centre when on the ground
BR = 52                 # ball radius
TREE_X, TREE_S = 450, 1.7
STUCK = (450, 560)      # ball stuck in the acacia
KX = 260                # Kobe's spot (shell centre)
SHELL_TOP = FY - 197
ZX0 = 700               # Zuba at the start
ZT = 560                # Zuba tries / falls here
PX_TRY = 830            # Pip tries here
ZEND, PEND = 690, 930   # playing catch at the end
ZUBA_ON_SHELL = 195     # zuba(jump=...) standing on Kobe
PIP_ON_ZUBA = 845       # Pip's feet_y standing on Zuba's head

# ---------------- background ----------------
def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, 1400)
    g.add_color_stop_rgb(0, 0.42, 0.76, 1.0); g.add_color_stop_rgb(1, 0.85, 0.95, 1.0)
    c.set_source(g); c.paint()
    for (x, y, sc) in [(860, 900, 0.8), (150, 300, 0.6), (900, 260, 0.5)]:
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
    g = cairo.LinearGradient(0, 1440, 0, H)
    g.add_color_stop_rgb(0, 0.55, 0.8, 0.35); g.add_color_stop_rgb(1, 0.45, 0.72, 0.28)
    c.set_source(g); c.rectangle(0, 1440, W, H - 1440); c.fill()
    # big acacia tree (scaled around its base)
    c.save(); c.translate(TREE_X, 1500); c.scale(TREE_S, TREE_S); c.translate(-TREE_X, -1500)
    E2.acacia(c, TREE_X, 1500); c.restore()
    # bush on the right
    for bx, by in ((1040, 1480),):
        for dx, dy, r in ((-50, 0, 55), (10, -30, 65), (70, 0, 50)):
            c.arc(bx + dx, by + dy, r, 0, 2 * math.pi); c.set_source_rgb(0.3, 0.58, 0.22); c.fill()
    # grass tufts + flowers
    c.set_source_rgb(0.32, 0.58, 0.2); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for gx in range(30, W, 90):
        gy = 1600 + (gx * 37 % 260)
        for a in (-0.4, 0, 0.4):
            c.move_to(gx, gy); c.line_to(gx + 30 * math.sin(a), gy - 34 * math.cos(a)); c.stroke()
    for i, (fx, fy) in enumerate([(70, 1820), (990, 1640), (300, 1880), (780, 1690), (560, 1790)]):
        c.set_source_rgb(*[(1, 0.4, 0.6), (1, 0.9, 0.2), (0.7, 0.5, 1.0)][i % 3])
        for k in range(5):
            a = k * 2 * math.pi / 5; c.arc(fx + 14 * math.cos(a), fy + 14 * math.sin(a), 10, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 0.85, 0.3); c.arc(fx, fy, 8, 0, 2 * math.pi); c.fill()
    s.flush(); return s

# ---------------- props ----------------
BALL_COLS = [(0.95, 0.22, 0.3), (1.0, 0.85, 0.15), (0.2, 0.55, 1.0), (1, 1, 1)]
def ball(c, x, y, spin=0.0, sq=0.0):
    c.save(); c.translate(x, y); c.scale(1 + sq * 0.3, 1 - sq * 0.3)
    c.save(); c.arc(0, 0, BR, 0, 2 * math.pi); c.clip()
    c.rotate(spin)
    for k in range(6):
        c.move_to(0, 0); c.arc(0, 0, BR + 2, k * math.pi / 3, (k + 1) * math.pi / 3); c.close_path()
        c.set_source_rgb(*BALL_COLS[k % 4 if k < 4 else (k - 3)]); c.fill()
    c.restore()
    c.arc(0, 0, 13, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()
    c.arc(0, 0, BR, 0, 2 * math.pi); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.6); c.arc(-BR * 0.4, -BR * 0.45, BR * 0.2, 0, 2 * math.pi); c.fill()
    c.restore()

def leaves_over(c, x, y):
    """a few leaf clumps in front of the stuck ball"""
    for dx, dy, rx, ry, col in ((-60, 40, 90, 34, (0.25, 0.6, 0.22)), (50, 50, 80, 30, (0.28, 0.63, 0.24))):
        c.save(); c.translate(x + dx, y + dy); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*col); c.fill()

def stars_ring(c, t, x, y, rx=110):
    for k in range(4):
        a = t * 4 + k * math.pi / 2
        star(c, x + rx * math.cos(a), y + 28 * math.sin(a), 24)

def shadow(c, x, w=60):
    c.save(); c.translate(x, FY + 8); c.scale(w, 12); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(0, 0, 0, 0.15); c.fill()

# ---------------- helpers ----------------
def arc_pt(t, t0, t1, p0, p1, h):
    p = clamp((t - t0) / (t1 - t0))
    return (lerp(p0[0], p1[0], p), lerp(p0[1], p1[1], p) - 4 * h * p * (1 - p))

def zuba_up_ball(x, jump=0.0, drop=0.0):
    """ball held over Zuba's head with both hands up"""
    return (x, FY - 150 - jump + drop - 345 - BR - 30)

def pip_up_ball(x, feet_y=FY, jump=0.0):
    return (x, feet_y - 120 - jump - 105 - 150 - 45)

KOBE_HEAD = (KX + 195, FY - 130 - 56 - BR + 6)

def run(t, speed=9.0, amp=1.0):
    return E2.run_legs(t, speed, amp)

def wobble(t):
    if t < WOBBLE_T: return 0.0
    if t < GOT_T: return 50 * math.sin((t - WOBBLE_T) * 6.5) * min(1, (t - WOBBLE_T) * 1.5)
    if t < TOPPLE_T: return 25 * math.sin((t - WOBBLE_T) * 6.5)
    return 0.0

def lean(t):
    """tower leaning right before falling"""
    return 0.0 if t < TOPPLE_T else 0.35 * ease_in_out((t - TOPPLE_T) / (FALL_T - TOPPLE_T))

def tower_pip(t):
    """Pip's (x, feet_y, rot) while on the tower"""
    w = wobble(t); L = lean(t)
    x = KX + w + math.sin(L) * 690
    return x, PIP_ON_ZUBA + (1 - math.cos(L)) * 690, L

def tower_zuba(t):
    w = wobble(t) * 0.5; L = lean(t)
    return KX + w + math.sin(L) * 300, L

def pip_hand(t):
    x, fy, rot = tower_pip(t)
    return (x + 115, fy - 120 - 105 - 40)

# ---------------- ball path ----------------
def ball_state(t):
    """returns (x, y, spin, squash) or None if a character holds it"""
    if t < BOUNCE_T:
        return None
    if t < WIND_T:
        lt = t - BOUNCE_T - 0.2
        if lt < 0: return None
        ph = (lt % 0.8) / 0.8
        top = FY - 150 - 120 - 10 + BR + 18
        y = lerp(top, GB, math.sin(math.pi * ph))
        sq = 0.4 if abs(ph - 0.5) < 0.05 else 0
        return (ZX0 + 100, y, 0.0, sq)
    if t < KICK_T:
        p = clamp((t - WIND_T) / 0.3)
        top = FY - 150 - 120 - 10 + BR + 18
        return (ZX0 + 110, lerp(top, GB, p * p), 0.0, 0)
    if t < KICK_T + 0.6:
        x, y = arc_pt(t, KICK_T, KICK_T + 0.6, (ZX0 + 110, GB), (960, GB), 650)
        return (x, y, (t - KICK_T) * 12, 0)
    if t < KICK_T + 1.1:
        x, y = arc_pt(t, KICK_T + 0.6, KICK_T + 1.1, (960, GB), (1250, GB), 320)
        return (x, y, (t - KICK_T) * 12, 0)
    if t < BACK_T:
        return None
    segs = [(BACK_T, BACK_T + 0.6, (1250, GB), (1010, GB), 380),
            (BACK_T + 0.6, BACK_T + 1.2, (1010, GB), (820, GB), 320),
            (BACK_T + 1.2, BONK_T, (820, GB), (650, 1000), 280),
            (BONK_T, SHELL_T, (650, 1000), (KX, SHELL_TOP - BR), 300)]
    for t0, t1, a, b, h in segs:
        if t < t1:
            x, y = arc_pt(t, t0, t1, a, b, h)
            return (x, y, -(t - BACK_T) * 10, 0)
    if t < STUCK_T:
        p = (t - SHELL_T) / (STUCK_T - SHELL_T)
        q = 1 - (1 - p) ** 2
        return (lerp(KX, STUCK[0], p), lerp(SHELL_TOP - BR, STUCK[1], q), -t * 6, 0.3 * max(0, 1 - p * 6))
    if t < GOT_T:
        wig = 0.0
        if t < STUCK_T + 0.6: wig = 8 * math.sin(t * 40) * (1 - (t - STUCK_T) / 0.6)
        return (STUCK[0] + wig, STUCK[1], 0.0, 0)
    if t < FALL_T:
        x, y = pip_hand(t)
        return (x, y, 0.0, 0)
    if t < LAND_T:
        h0 = pip_hand(FALL_T - 0.01)
        segs = [(FALL_T, FALL_T + 1.1, h0, (KX, SHELL_TOP - BR), 380),
                (FALL_T + 1.1, FALL_T + 1.8, (KX, SHELL_TOP - BR), (ZT + 20, 1180), 300),
                (FALL_T + 1.8, LAND_T, (ZT + 20, 1180), zuba_up_ball(ZT), 120)]
        for t0, t1, a, b, h in segs:
            if t < t1:
                x, y = arc_pt(t, t0, t1, a, b, h)
                return (x, y, t * 8, 0)
    if t < PASS_T:
        return None
    # playing catch: Zuba -> Pip -> Kobe's head -> Zuba ...
    Z = zuba_up_ball(ZEND); P = pip_up_ball(PEND); K = KOBE_HEAD
    lt = (t - PASS_T) % 2.4
    if lt < 0.75: x, y = arc_pt(lt, 0, 0.75, Z, P, 260)
    elif lt < 0.85: x, y = P
    elif lt < 1.6: x, y = arc_pt(lt, 0.85, 1.6, P, K, 300)
    elif lt < 2.3: x, y = arc_pt(lt, 1.6, 2.3, K, Z, 280)
    else: x, y = Z
    return (x, y, t * 6, 0)

def holding_zuba(t):
    if t < BOUNCE_T + 0.2: return True
    if LAND_T <= t < PASS_T: return True
    if t >= PASS_T:
        lt = (t - PASS_T) % 2.4
        return lt >= 2.3
    return False

# ---------------- characters ----------------
def zuba_layer(c, t):
    hands_up = dict(lh=(-72, -290), rh=(72, -290))
    if t < BOUNCE_T:
        j = 30 * abs(math.sin(t * 2 * math.pi * 0.9))
        zuba(c, t, ZX0, jump=j, expr="laugh", **hands_up)
        return zuba_up_ball(ZX0, j)
    if t < WIND_T:
        lt = t - BOUNCE_T - 0.2
        dip = 0
        if lt > 0:
            ph = (lt % 0.8) / 0.8
            dip = 40 * math.sin(math.pi * ph) if ph < 0.25 or ph > 0.75 else 40
        zuba(c, t, ZX0, rh=(100, -10 + 0.5 * dip * 0), expr="happy", look=(1, 0.8))
        return None
    if t < KICK_T:
        p = clamp((t - WIND_T - 0.3) / 0.6)
        zuba(c, t, ZX0, rf=(lerp(55, -70, p), lerp(150, 110, p)), lh=(-120, -40), rh=(110, -40),
             expr="happy", look=(1, 1), rot=-0.08 * p)
        return None
    if t < CHASE_T:
        p = clamp((t - KICK_T) / 0.2)
        if t < KICK_T + 0.5:
            zuba(c, t, ZX0, rf=(lerp(-70, 150, p), lerp(110, 30, p)), lh=(-130, -60), rh=(120, -20),
                 expr="laugh", rot=0.1 * p)
        else:
            zuba(c, t, ZX0, expr="surprised", look=(1, -0.3), lh=(-110, -130), rh=(110, -130))
        return None
    if t < BACK_T:
        p = (t - CHASE_T) / 1.2
        zuba(c, t, lerp(ZX0, 1300, ease_in_out(clamp(p)) ** 1.3), expr="surprised", look=(1, 0), **run(t, 10),
             jump=12 * abs(math.sin(t * 15)))
        return None
    if t < STUCK_T:
        if t < BACK_T + 0.8: return None
        p = clamp((t - BACK_T - 0.8) / 1.4)
        x = lerp(1300, 900, ease_in_out(p))
        if p < 1:
            zuba(c, t, x, expr="surprised", look=(-1, 0), **run(t, 10), jump=12 * abs(math.sin(t * 15)))
        else:
            zuba(c, t, x, expr="surprised", look=(-1, -0.6), lh=(-100, -120), rh=(100, -120))
        return None
    if t < TRY_T:
        p = clamp((t - STUCK_T - 0.3) / 1.5)
        x = lerp(900, ZT, ease_in_out(p))
        k = math.sin(t * 12) if p < 1 else 0
        zuba(c, t, x, expr="surprised", look=(-1, -1), lf=(-40 + 30 * k, 150), rf=(40 - 30 * k, 150),
             rh=(20, -75) if p >= 1 else None)
        return None
    if t < IDEA_T:
        lt = t - ZJUMP_T
        j = 0
        if 0 <= lt < 0.7: j = 170 * math.sin(math.pi * lt / 0.7)
        expr = "happy" if t < ZJUMP_T + 0.8 else ("surprised" if t < SAD_T else "ouch")
        if t >= SAD_T:
            zuba(c, t, ZT, expr="ouch", lh=(-60, 80), rh=(60, 80), rot=0.04 * math.sin(t * 3))
        else:
            zuba(c, t, ZT, jump=j, expr=expr, look=(0.3, -1) if t < PJUMP_T else (1, 0),
                 lh=(-30, -210) if j > 5 else None, rh=(30, -210) if j > 5 else None,
                 lf=(-40, 130) if j > 5 else None, rf=(40, 130) if j > 5 else None)
        return None
    if t < COUNT_T[1]:
        k = 20 * math.sin(t * 2 * math.pi * 2)
        zuba(c, t, ZT, expr="laugh", rh=(110, -190 + k), lh=(-90, 100), jump=15 * abs(math.sin(t * 7)) if t > TOGETHER_T else 0)
        if IDEA_T <= t < TOGETHER_T + 0.4:
            E3.bulb(c, ZT + 40, FY - 150 - 240 - 230, pop(t - IDEA_T, 0.4))
        return None
    if t < FALL_T:
        if t < COUNT_T[1] + 0.6:     # jump onto Kobe's shell
            p = (t - COUNT_T[1]) / 0.6
            j = lerp(0, ZUBA_ON_SHELL, p) + 200 * math.sin(math.pi * p)
            zuba(c, t, lerp(ZT, KX, p), jump=j, expr="laugh", lh=(-120, -150), rh=(120, -150),
                 lf=(-40, 120), rf=(40, 120))
        else:
            x, L = tower_zuba(t)
            sq = 0.2 * max(0, 1 - (t - COUNT_T[1] - 0.6) * 5)
            under = t > COUNT_T[2] + 0.5
            zuba(c, t, x, jump=ZUBA_ON_SHELL, rot=L + wobble(t) * 0.002, squash=sq + (0.08 if under else 0),
                 expr="surprised" if t >= TOPPLE_T else ("laugh" if t < WOBBLE_T else "happy"),
                 lh=(-150, -60 + wobble(t)) if t >= WOBBLE_T else (-110, -100),
                 rh=(150, -60 - wobble(t)) if t >= WOBBLE_T else (110, -100), look=(0, -1))
        return None
    if t < LAUGH_T:
        # fall and land flat on her back
        x0, _ = tower_zuba(FALL_T - 0.01)
        if t < PLOP_T:
            p = (t - FALL_T) / (PLOP_T - FALL_T)
            zuba(c, t, lerp(x0, ZT, p), jump=lerp(ZUBA_ON_SHELL, 0, p) + 120 * math.sin(math.pi * p),
                 drop=lerp(0, 105, p), rot=lerp(0.35, 1.57, p), expr="surprised",
                 lh=(-140, -40), rh=(140, -60), lf=(80, 100), rf=(120, 60))
        elif t < LAND_T - 0.7:
            q = t - PLOP_T
            b = 18 * math.exp(-q * 6) * abs(math.sin(q * 20))
            zuba(c, t, ZT, rot=1.57, jump=b, drop=105, expr="dizzy", stars=True,
                 lf=(-20, 150), rf=(40, 150), lh=(-60, 160), rh=(60, -60))
        else:   # sit up, hands up to catch the ball
            p = clamp((t - (LAND_T - 0.7)) / 0.5)
            zuba(c, t, ZT, rot=lerp(1.57, 0, ease_in_out(p)), drop=lerp(105, 0, ease_in_out(p)),
                 expr="surprised", look=(0, -1), lh=(-72, -290), rh=(72, -290))
        return None
    if t < PLAY_T:
        k = 6 * math.sin(t * 30)
        zuba(c, t, ZT, expr="laugh", lh=(-72, -290 + k), rh=(72, -290 - k), jump=10 * abs(math.sin(t * 9)))
        return zuba_up_ball(ZT, 10 * abs(math.sin(t * 9)))
    if t < PASS_T:
        p = clamp((t - PLAY_T) / 0.8)
        x = lerp(ZT, ZEND, ease_in_out(p))
        j = 70 * abs(math.sin((t - PLAY_T) * math.pi * 1.6)) if p >= 1 else 15 * abs(math.sin(t * 12))
        zuba(c, t, x, jump=j, expr="laugh", lh=(-72, -290), rh=(72, -290))
        return zuba_up_ball(x, j)
    lt = (t - PASS_T) % 2.4
    j = 0 if (lt < 0.2 or lt > 2.2) else 20 * abs(math.sin(t * 6))
    zuba(c, t, ZEND, jump=j, expr="laugh", lh=(-72, -290), rh=(72, -290), look=(1, -0.5) if lt < 0.8 else (-1, -0.5))
    return zuba_up_ball(ZEND, j)

def pip_layer(c, t):
    if t < BACK_T + 0.4: return
    if t < BONK_T:      # chases the ball from the right, then leaps
        lt = t - (BACK_T + 0.4)
        if t < BONK_T - 0.35:
            x = lerp(1350, 760, clamp(lt / 1.15))
            hare(c, t, x, FY, facing=-1, jump=35 * abs(math.sin(lt * 9)), expr="happy", look=(1, -0.5), talk=True,
                 **run(t, 11))
        else:
            p = (t - (BONK_T - 0.35)) / 0.35
            hare(c, t, lerp(760, 680, p), FY, facing=-1, jump=150 * math.sin(math.pi * 0.5 * p), expr="happy",
                 look=(1, -1), lh=(-30, -170), rh=(30, -170), lf=(-60, 90), rf=(40, 110))
        return
    if t < TRY_T:
        if t < BONK_T + 0.5:
            p = (t - BONK_T) / 0.5
            hare(c, t, lerp(680, 640, p), FY, facing=-1, jump=150 * (1 - p * p), drop=55 * p, squash=0.3 * p,
                 expr="dizzy", ears=1, lf=(60, 70), rf=(90, 80))
        elif t < STUCK_T + 1.0:
            hare(c, t, 640, FY, facing=-1, drop=55, expr="dizzy", ears=1, lf=(60, 70), rf=(90, 80),
                 rot=0.06 * math.sin(t * 5))
            stars_ring(c, t, 640, FY - 120 + 55 - 215 - 110)
        else:
            p = clamp((t - STUCK_T - 1.0) / 1.0)
            x = lerp(640, PX_TRY, ease_in_out(p))
            hare(c, t, x, FY, facing=-1, drop=55 * (1 - p), expr="surprised", look=(1, -1), ears=0.3)
        return
    if t < COUNT_T[2]:
        lt = t - PJUMP_T
        j = 0
        if 0 <= lt < 0.9: j = 300 * math.sin(math.pi * lt / 0.9)
        if t >= SAD_T and t < IDEA_T:
            hare(c, t, PX_TRY, FY, facing=-1, expr="happy", ears=1, look=(1, 0.5))
        elif t >= IDEA_T:
            hare(c, t, PX_TRY, FY, facing=-1, expr="laugh" if t > TOGETHER_T else "surprised", look=(1, -0.2),
                 jump=20 * abs(math.sin(t * 8)) if t > TOGETHER_T else 0, lh=(-80, -150), rh=(80, -150))
        else:
            hare(c, t, PX_TRY, FY, facing=-1, jump=j, expr="happy" if j < 200 else "surprised", look=(1, -1),
                 lh=(-30, -200) if j > 5 else None, rh=(30, -200) if j > 5 else None, ears=0.0)
        return
    if t < FALL_T:
        if t < COUNT_T[2] + 0.7:      # big hop onto Zuba's head
            p = (t - COUNT_T[2]) / 0.7
            hare(c, t, lerp(PX_TRY, KX, p), lerp(FY, PIP_ON_ZUBA, p) - 260 * math.sin(math.pi * p), facing=1,
                 expr="laugh", lh=(-90, -150), rh=(90, -150), lf=(-50, 90), rf=(50, 90))
        else:
            x, fy, rot = tower_pip(t)
            if t < GOT_T:
                reach = clamp((t - WOBBLE_T) / 1.2) if t > WOBBLE_T else 0
                hare(c, t, x, fy, facing=1, rot=rot + wobble(t) * 0.003,
                     expr="surprised" if WOBBLE_T < t else "laugh", look=(1, -1),
                     rh=(lerp(80, 115, reach), lerp(-120, -40, reach)), lh=(-130, -40 + wobble(t)))
            else:
                hare(c, t, x, fy, facing=1, rot=rot + wobble(t) * 0.003,
                     expr="laugh" if t < TOPPLE_T else "surprised", talk=t < TOPPLE_T,
                     rh=(115, -40), lh=(-130, -110), ears=0.3 if t >= TOPPLE_T else 0)
        return
    if t < PLAY_T:
        x0, fy0, _ = tower_pip(FALL_T - 0.01)
        if t < PLOP_T:
            p = (t - FALL_T) / (PLOP_T - FALL_T)
            hare(c, t, lerp(x0, 960, p), lerp(fy0, FY, p * p) - 120 * math.sin(math.pi * p), facing=-1,
                 rot=lerp(-0.35, -6.28, p), expr="surprised", lh=(-120, -60), rh=(120, -60))
        elif t < LAUGH_T:
            q = t - PLOP_T
            b = 30 * math.exp(-q * 5) * abs(math.sin(q * 16))
            hare(c, t, 960, FY, facing=-1, drop=55, jump=b, squash=0.15, expr="dizzy", ears=1, lf=(60, 70), rf=(90, 80))
            if q < 1.4: stars_ring(c, t, 960, FY - 120 + 55 - 215 - 110)
        else:
            k = 5 * math.sin(t * 30)
            hare(c, t, 960, FY, facing=-1, drop=55 * (1 - clamp(t - (PLAY_T - 0.5)) * 2), expr="laugh", talk=True,
                 lf=(60, 70), rf=(90, 80), lh=(-80, -60 + k), rh=(80, -60 - k))
        return
    lt = t - PLAY_T
    x = lerp(960, PEND, clamp(lt / 0.6))
    if t < PASS_T:
        j = 60 * abs(math.sin(lt * math.pi * 1.6))
        hare(c, t, x, FY, facing=-1, jump=j, expr="laugh", lh=(-80, -160), rh=(80, -160), talk=True)
    else:
        pl = (t - PASS_T) % 2.4
        catch = 0.6 < pl < 1.0
        hare(c, t, PEND, FY, facing=-1, expr="laugh" if not catch else "happy", look=(1, -0.6),
             lh=(-50, -150), rh=(50, -150), jump=15 * abs(math.sin(t * 7)) if not catch else 0)

def kobe_layer(c, t):
    if t < BACK_T + 0.4: return
    if t < SHELL_T:
        p = clamp((t - (BACK_T + 0.4)) / 1.9)
        x = lerp(-250, KX, p)
        tortoise(c, t, x, FY, facing=1, walk=t * 1.8 if p < 1 else None, expr="happy", look=(1, -0.3) if p >= 1 else (1, 0))
        return
    if t < TRY_T:
        q = t - SHELL_T
        sq = 0.35 * math.exp(-q * 8) * abs(math.cos(q * 25))
        tortoise(c, t, KX, FY, facing=1, squash=sq, expr="surprised" if q < 2.0 else "happy", look=(0, -1), neck=1.2)
        return
    if t < COUNT_T[0]:
        lt = t - KHOP_T
        j = 0
        if 0 <= lt < 0.35: j = 14 * math.sin(math.pi * lt / 0.35)
        expr = "happy"
        if KHOP_T <= t < SAD_T: expr = "laugh"
        if SAD_T <= t < IDEA_T: expr = "happy"
        if t >= TOGETHER_T: expr = "laugh"
        tortoise(c, t, KX, FY, facing=1, jump=j, expr=expr, look=(0, -1), neck=1.3 if KHOP_T <= t < SAD_T else 1.0,
                 squash=0.15 if (0 <= lt < 0.05 or 0.33 < lt < 0.45) else 0)
        return
    if t < PLOP_T:
        rim = t < COUNT_T[0] + 0.5
        sq = 0
        if COUNT_T[1] + 0.55 < t < COUNT_T[1] + 0.8: sq = 0.25
        if COUNT_T[2] + 0.65 < t < COUNT_T[2] + 0.9: sq = 0.3
        tortoise(c, t, KX + wobble(t) * 0.12, FY, facing=1, jump=20 * math.sin(math.pi * (t - COUNT_T[0]) / 0.5) if rim else 0,
                 squash=sq + (0.08 if t > COUNT_T[2] + 0.7 else 0),
                 expr="laugh" if t < COUNT_T[2] + 0.9 else ("happy" if t < TOPPLE_T else "surprised"),
                 look=(0.5, -1), neck=0.9)
        return
    if t < PLAY_T:
        q = t - PLOP_T
        sq = 0.3 * math.exp(-q * 6) * abs(math.cos(q * 20))
        if FALL_T + 1.1 <= t < FALL_T + 1.35: sq = 0.3
        tortoise(c, t, KX, FY, facing=1, squash=sq, expr="dizzy" if q < 1.2 else "laugh", talk=t > LAUGH_T)
        return
    if t < PASS_T:
        tortoise(c, t, KX, FY, facing=1, jump=25 * abs(math.sin((t - PLAY_T) * math.pi * 1.6)), expr="laugh", talk=True)
        return
    pl = (t - PASS_T) % 2.4
    nod = 1.0 + (0.25 * math.sin(math.pi * clamp((pl - 1.5) / 0.2)) if 1.5 < pl < 1.7 else 0)
    tortoise(c, t, KX, FY, facing=1, expr="laugh" if 1.5 < pl < 1.9 else "happy", look=(1, -1), neck=nod)

def characters(c, t):
    bs = ball_state(t)
    # stuck ball sits in the tree behind everyone
    if bs and STUCK_T <= t < GOT_T:
        ball(c, bs[0], bs[1], bs[2], bs[3]); leaves_over(c, STUCK[0], STUCK[1])
    if bs and not (STUCK_T <= t < GOT_T):
        shadow(c, bs[0], 50 * clamp(1 - (GB - bs[1]) / 900, 0.3, 1))
    kobe_layer(c, t)
    zpos = zuba_layer(c, t)
    pip_layer(c, t)
    if holding_zuba(t) and zpos:
        ball(c, zpos[0], zpos[1], 0.0, 0)
    elif bs and not (STUCK_T <= t < GOT_T):
        ball(c, bs[0], bs[1], bs[2], bs[3])

# ---------------- text ----------------
ZUBA_COL = (255, 210, 40)
PIP_COL = (215, 200, 255)
KOBE_COL = (170, 255, 140)

def text_layer(c, t):
    def cap(txt, start, end, y=300, size=100, fill=(255, 255, 255)):
        if start <= t < end:
            draw_text(c, txt, W / 2, y, size, scale=pop(t - start, 0.35), fill=fill)
    def boom(txt, t0, x, y, r, size, col=(1, 0.85, 0.3), dur=0.9, fill=(255, 255, 255)):
        if t0 <= t < t0 + dur:
            p = t - t0
            burst(c, x, y, r * pop(p, 0.2), col)
            draw_text(c, txt, x, y, size, scale=pop(p, 0.2), fill=fill, sw=12)
    if t < BOUNCE_T:
        draw_text(c, "Zuba Stories", W / 2, 240, 140, scale=pop(t - 0.1, 0.5), fill=(255, 200, 40))
        draw_text(c, "Zuba and the", W / 2, 420, 105, scale=pop(t - 0.6, 0.4))
        draw_text(c, "Runaway Ball!", W / 2, 550, 120, scale=pop(t - 0.8, 0.4), fill=(255, 140, 140))
        return
    cap("My new ball!", BOUNCE_T + 0.1, BOUNCE_T + 1.3, size=115, fill=ZUBA_COL)
    cap("Bounce, bounce!", BOUNCE_T + 1.3, WIND_T, size=110, fill=(140, 230, 255))
    cap("One BIG kick...", WIND_T, KICK_T, size=110, fill=ZUBA_COL)
    boom("KICK!", KICK_T, 930, 950, 150, 95, (1, 0.6, 0.3))
    cap("Whoa! Too far!", KICK_T + 0.5, CHASE_T, size=110, fill=ZUBA_COL)
    cap("Come back, ball!", CHASE_T, BACK_T + 0.2, size=105, fill=ZUBA_COL)
    cap("I'll get it!", BACK_T + 0.6, BONK_T, size=115, fill=PIP_COL)
    boom("BONK!", BONK_T, 700, 800, 170, 100, (1, 0.85, 0.2), fill=(255, 90, 90))
    boom("BOING!", SHELL_T, KX, 1060, 150, 80, (0.6, 0.9, 1.0))
    cap("Oh no!", STUCK_T + 0.2, STUCK_T + 1.2, size=140, fill=(255, 130, 130))
    cap("It's stuck", STUCK_T + 1.2, TRY_T, y=260, size=110)
    cap("in the tree!", STUCK_T + 1.35, TRY_T, y=385, size=110)
    cap("Jump!", ZJUMP_T, PJUMP_T, y=280, size=130, fill=ZUBA_COL)
    cap("BIG jump!", PJUMP_T, KHOP_T, y=280, size=130, fill=PIP_COL)
    cap("Hop!", KHOP_T, SAD_T, y=280, size=130, fill=KOBE_COL)
    cap("(tiny hop)", KHOP_T + 0.4, SAD_T, y=410, size=80, fill=KOBE_COL)
    cap("Too high!", SAD_T, IDEA_T, size=130, fill=(255, 130, 130))
    cap("I know!", IDEA_T + 0.3, TOGETHER_T, y=250, size=130, fill=ZUBA_COL)
    cap("Let's work", TOGETHER_T, COUNT_T[0], y=250, size=115, fill=ZUBA_COL)
    cap("together!", TOGETHER_T + 0.15, COUNT_T[0], y=380, size=125, fill=ZUBA_COL)
    words = ("Rimwe", "Kabiri", "Gatatu")
    cols = (KOBE_COL, ZUBA_COL, PIP_COL)
    for i, ct in enumerate(COUNT_T):
        end = COUNT_T[i + 1] if i < 2 else WOBBLE_T
        if ct <= t < end:
            pt = t - ct
            draw_text(c, str(i + 1), 860, 1660, 170, scale=pop(pt, 0.4), fill=(255, 210, 40), sw=14)
            draw_text(c, words[i], 860, 1810, 100, scale=pop(pt - 0.15, 0.35), fill=cols[i])
    cap("Wobble... wobble...", WOBBLE_T, GOT_T, y=1740, size=95, fill=(255, 255, 255))
    cap("Got it!", GOT_T, TOPPLE_T, y=1740, size=130, fill=PIP_COL)
    cap("Whoa-oa-oa!", TOPPLE_T, PLOP_T, y=1740, size=120, fill=(255, 130, 130))
    boom("PLOP!", PLOP_T, 700, 1250, 160, 100, (1, 0.75, 0.35), dur=1.0)
    boom("BOING!", FALL_T + 1.1, KX, 1100, 120, 66, (0.6, 0.9, 1.0), dur=0.6)
    cap("Ha ha ha!", LAUGH_T, PLAY_T, size=140, fill=ZUBA_COL)
    cap("We did it!", PLAY_T, PASS_T, y=280, size=130, fill=ZUBA_COL)
    cap("Together!", PLAY_T + 0.5, PASS_T, y=420, size=110, fill=KOBE_COL)
    cap("Catch!", PASS_T, LESSON_T, y=300, size=130, fill=PIP_COL)
    if t >= PLAY_T:
        E2.confetti(c, t, PLAY_T)
    if t >= LESSON_T:
        p = t - LESSON_T
        draw_text(c, "Teamwork", W / 2, 240, 135, scale=pop(p, 0.35), fill=(140, 255, 160), sw=14)
        draw_text(c, "makes it work!", W / 2, 375, 115, scale=pop(p - 0.2, 0.35), fill=(140, 255, 160), sw=14)
        draw_text(c, "Friends help each other!", W / 2, 1720, 80, scale=pop(p - 1.6, 0.35), fill=ZUBA_COL)
        draw_text(c, "Subscribe for more Zuba Stories!", W / 2, 1830, 66, scale=pop(p - 3.0, 0.35))

# ---------------- frame ----------------
BG = FG = None
def frame(t):
    global BG, FG
    if BG is None: BG, FG = make_bg(), make_fg()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    sx = sy = 0
    if PLOP_T <= t < PLOP_T + 0.35:
        k = 1 - (t - PLOP_T) / 0.35; sy = 20 * k * math.sin(t * 90); sx = 12 * k * math.cos(t * 70)
    c.translate(sx, sy)
    c.set_source_surface(BG); c.paint()
    c.save(); c.translate(900, 640); c.scale(0.7, 0.7); c.translate(-930, -1000); M.sun(c, t); c.restore()
    c.set_source_surface(FG); c.paint()
    characters(c, t)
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
