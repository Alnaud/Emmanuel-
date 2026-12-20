"""Zuba Stories Ep 5 - The Lion and the Mouse
(Aesop's fable, public domain, retold in our own words).
Lion naps under the acacia. A tiny mouse thinks he is a fuzzy hill and bounces on his
nose - ROAR! Lion catches her by the tail. "Please let me go! One day I'll help YOU!"
Lion laughs and lets her go. Next day - WHOOSH - Lion is stuck in a net. Help! The
mouse nibbles the rope (Rimwe, Kabiri, Gatatu) - SNAP! Lion is free. "Murakoze!"
Lesson: be kind to everyone - little friends can help big friends."""
import math, subprocess, sys, os
import numpy as np
import cairocffi as cairo
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as M
from common import W, H, FPS, INK, clamp, pop, ease_in_out, thick, bend_pt, cartoon_eyes, lion, mouse
import ep01_last_banana as E1
from ep01_last_banana import zuba, burst, keys, lerp
import ep02_tortoise_hare as E2

def draw_text(c, txt, cx, cy, size, scale=1.0, alpha=1.0, maxw=1010, **kw):
    """common.draw_text, shrunk to fit the 1080 px width"""
    w = M.text_surface(txt, size, **kw)[1]
    M.draw_text(c, txt, cx, cy, size, scale=scale * min(1.0, maxw / w), alpha=alpha, **kw)

# ---------------- timeline ----------------
TOTAL = 48.0
SHH_T = 3.5
MOUSE_T = 7.0
ROAR_T = 12.5
CATCH_T = 13.2
BEG_T = 14.0
LAUGH_T = 17.5
LETGO_T = 20.5
THANKS_T = 22.2
NEXT_T = 23.5
NET_T = 25.0
NETLAND_T = 25.4
HERO_T = 29.5
NIBBLE_T = 31.0
COUNT_T = (31.6, 32.6, 33.6)
SNAP_T = 34.4
FREE_T = 34.4
HUG_T = 36.8
SEE_T = 38.6
LESSON_T = 40.5

FY = 1530                 # ground line (feet)
TREE_X = 250
LX_SIT = 400               # lion sitting under the acacia
LX = 520                   # lion standing in the net
NET_CX, NET_W, NET_H = 540, 640, 660
HOLE = (790, 1468)         # where the mouse nibbles the rope

# ---------------- background ----------------
def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, 1400)
    g.add_color_stop_rgb(0, 0.42, 0.76, 1.0); g.add_color_stop_rgb(1, 0.85, 0.95, 1.0)
    c.set_source(g); c.paint()
    for (x, y, sc) in [(820, 880, 0.8), (380, 790, 0.6)]:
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
    # golden savanna ground
    g = cairo.LinearGradient(0, 1440, 0, H)
    g.add_color_stop_rgb(0, 0.62, 0.78, 0.3); g.add_color_stop_rgb(1, 0.5, 0.7, 0.24)
    c.set_source(g); c.rectangle(0, 1440, W, H - 1440); c.fill()
    E2.acacia(c, TREE_X, 1500)
    # bushes + rocks
    for bx, by in ((1030, 1480),):
        for dx, dy, r in ((-50, 0, 55), (10, -30, 65), (70, 0, 50)):
            c.arc(bx + dx, by + dy, r, 0, 2 * math.pi); c.set_source_rgb(0.3, 0.58, 0.22); c.fill()
    for sx, sy, r in ((120, 1700, 30), (930, 1760, 26), (640, 1850, 20)):
        c.save(); c.translate(sx, sy); c.scale(1.4, 1); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.72, 0.68, 0.62); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    # dry grass tufts
    c.set_source_rgb(0.42, 0.55, 0.16); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for gx in range(30, W, 90):
        gy = 1600 + (gx * 37 % 260)
        for a in (-0.4, 0, 0.4):
            c.move_to(gx, gy); c.line_to(gx + 30 * math.sin(a), gy - 34 * math.cos(a)); c.stroke()
    for i, (fx, fy) in enumerate([(70, 1820), (990, 1640), (300, 1880), (780, 1690)]):
        c.set_source_rgb(*[(1, 0.4, 0.6), (1, 0.9, 0.2), (0.7, 0.5, 1.0)][i % 3])
        for k in range(5):
            a = k * 2 * math.pi / 5; c.arc(fx + 14 * math.cos(a), fy + 14 * math.sin(a), 10, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 0.85, 0.3); c.arc(fx, fy, 8, 0, 2 * math.pi); c.fill()
    s.flush(); return s

# ---------------- props ----------------
def dome(c, cx, base, w, h):
    c.move_to(cx - w / 2, base)
    c.curve_to(cx - w / 2, base - h * 1.25, cx + w / 2, base - h * 1.25, cx + w / 2, base)
    c.close_path()

def net(c, t, dy=0.0, rot=0.0, hole=0.0, alpha=1.0, wob=0.0):
    """rope net over the lion. hole = radius of the nibbled gap at HOLE."""
    cx, base = NET_CX, FY + 15
    c.save()
    c.translate(cx, base - NET_H / 2 + dy); c.rotate(rot); c.scale(1 + wob, 1 - wob); c.translate(-cx, -(base - NET_H / 2))
    c.push_group()
    dome(c, cx, base, NET_W, NET_H)
    c.set_source_rgba(0.95, 0.85, 0.6, 0.18); c.fill_preserve()
    c.save(); c.clip()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for d in (1, -1):
        for k in range(-9, 10):
            x0 = cx + k * 115
            c.move_to(x0 - d * 700, base - 700); c.line_to(x0 + d * 700, base + 700)
    c.set_source_rgb(*INK); c.set_line_width(11); c.stroke_preserve()
    c.set_source_rgb(0.86, 0.68, 0.38); c.set_line_width(6); c.stroke()
    c.restore()
    dome(c, cx, base, NET_W, NET_H)
    c.set_source_rgb(*INK); c.set_line_width(20); c.stroke_preserve()
    c.set_source_rgb(0.76, 0.56, 0.28); c.set_line_width(12); c.stroke()
    # big knot on top
    c.arc(cx, base - NET_H * 0.94, 24, 0, 2 * math.pi)
    c.set_source_rgb(0.76, 0.56, 0.28); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    if hole > 1:
        c.set_operator(cairo.OPERATOR_CLEAR)
        c.arc(HOLE[0], HOLE[1], hole, 0, 2 * math.pi); c.fill()
        c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source(); c.paint_with_alpha(alpha)
    # chewed rope ends around the hole
    if hole > 1 and alpha > 0.5:
        c.set_source_rgb(0.86, 0.68, 0.38); c.set_line_width(5)
        for k in range(10):
            a = k * 2 * math.pi / 10 + 0.3
            r0 = hole; x0, y0 = HOLE[0] + r0 * math.cos(a), HOLE[1] + r0 * math.sin(a)
            c.move_to(x0, y0); c.line_to(x0 - 10 * math.cos(a), y0 - 10 * math.sin(a)); c.stroke()
    c.restore()

def crumbs(c, t, t0, x, y):
    dt = t - t0
    if dt < 0 or dt > 0.8: return
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.4
        xx = x + math.cos(a) * 160 * dt; yy = y + math.sin(a) * 160 * dt + 400 * dt * dt
        c.rectangle(xx - 5, yy - 3, 10, 6); c.set_source_rgba(0.86, 0.68, 0.38, 1 - dt / 0.8); c.fill()

def zzz(c, x, y, t):
    for k in range(3):
        ph = ((t * 0.7) + k / 3) % 1
        draw_text(c, "z" if k % 2 else "Z", x + 60 * ph + 20 * math.sin(ph * 6), y - 220 * ph, 60 + 30 * ph,
                  alpha=1 - ph, fill=(255, 255, 255), stroke=(80, 80, 160), sw=6)

def hearts(c, t, t0, x, y):
    dt = t - t0
    if dt < 0: return
    for k in range(4):
        ph = (dt * 0.6 + k / 4) % 1
        hx = x + 70 * math.sin(k * 2.1 + ph * 4); hy = y - 260 * ph; s = 22 * (1 - ph * 0.3)
        c.save(); c.translate(hx, hy); c.scale(s / 20, s / 20)
        c.move_to(0, 12); c.curve_to(-28, -6, -14, -28, 0, -12); c.curve_to(14, -28, 28, -6, 0, 12); c.close_path()
        c.restore()
        c.set_source_rgba(1, 0.35, 0.5, 1 - ph); c.fill()

# ---------------- poses ----------------
def lion_walk(t, speed=2.0, amp=1.0):
    k = math.sin(t * speed * 2 * math.pi)
    return dict(lf=(-55 + 45 * k * amp, 150 - 25 * max(0, k) * amp), rf=(55 - 45 * k * amp, 150 - 25 * max(0, -k) * amp),
                lh=(-85 - 40 * k * amp, 95), rh=(85 + 40 * k * amp, 95))

def lion_sit_paw(t):
    """position (screen) of the sitting lion's raised right paw holding the mouse"""
    if t < LETGO_T: rh = (230, -100)
    else: rh = (lerp(230, 200, clamp((t - LETGO_T) / 0.5)), lerp(-100, 60, ease_in_out((t - LETGO_T) / 0.5)))
    bob = math.sin(t * 2 * math.pi * 1.2) * 4
    hip = (LX_SIT, FY - 50)
    return rh, (hip[0] + rh[0], hip[1] - 120 + bob + rh[1])

# mouse climbing path on the sleeping lion (feet point)
MPATH_X = [(MOUSE_T, 1180), (MOUSE_T + 1.2, 640), (MOUSE_T + 1.6, 560), (MOUSE_T + 2.0, 470),
           (MOUSE_T + 2.6, 480), (MOUSE_T + 3.3, 450), (MOUSE_T + 4.0, 492)]
MPATH_Y = [(MOUSE_T, FY), (MOUSE_T + 1.2, FY), (MOUSE_T + 1.6, FY - 25), (MOUSE_T + 2.0, 1418),
           (MOUSE_T + 2.6, 1330), (MOUSE_T + 3.3, 1100), (MOUSE_T + 4.0, 1180)]

def hole_r(t):
    if t >= SNAP_T: return 78
    return sum(26 * clamp((t - ct + 0.5) / 0.5) for ct in COUNT_T)

def nib_x(t):
    return HOLE[0] + hole_r(t) + 110

def characters(c, t):
    # ===================== LION =====================
    lion_paw = None
    if t < NEXT_T:
        if t < ROAR_T:   # asleep, sitting against the acacia
            twitch = 0.08 * math.sin(t * 30) if t > MOUSE_T + 4.0 else 0
            sq = 0.12 if MOUSE_T + 1.9 < t < MOUSE_T + 2.2 else 0   # belly boing
            lion(c, t, LX_SIT, FY, sit=True, expr="sleep", rot=-0.05 + twitch * 0.2, squash=sq,
                 lh=(-60, 95), rh=(60, 95), nose_wiggle=twitch)
        elif t < BEG_T:  # ROAR! jumps awake, catches the mouse
            p = t - ROAR_T
            shake = 6 * math.sin(t * 50) if p < 0.9 else 0
            rh = (230, -100) if t >= CATCH_T - 0.15 else (lerp(160, 230, clamp(p / 0.5)), lerp(-90, -100, clamp(p / 0.5)))
            lion(c, t, LX_SIT + shake, FY, sit=True, expr="surprised" if p < 0.15 else "happy", brow="angry",
                 roar=clamp(p / 0.15) * (1 - clamp((p - 1.2) / 0.3)), lh=(-160, -90), rh=rh, look=(0.6, -0.8),
                 mane_shake=1 if p < 0.9 else 0)
        else:
            rh, lion_paw = lion_sit_paw(t)
            if t < LAUGH_T:
                lion(c, t, LX_SIT, FY, sit=True, expr="happy", brow="angry", look=(1, -0.3), rh=rh, lh=(-60, 95))
            elif t < LETGO_T:
                k = math.sin(t * 22)
                lion(c, t, LX_SIT, FY + 3 * k, sit=True, expr="laugh", talk=True, rh=rh, lh=(-30, 30 + 10 * k),
                     squash=0.04 * k)
            else:
                lion(c, t, LX_SIT, FY, sit=True, expr="happy", look=(1, 0.5), rh=rh, lh=(-60, 95),
                     talk=t < THANKS_T - 0.2)
    elif t < NET_T:      # gets up, stretches, strolls to the middle
        p = t - NEXT_T
        if p < 0.5:
            q = p / 0.5
            lion(c, t, LX_SIT, FY, jump=110 * math.sin(math.pi * q), lh=(-110, -150), rh=(110, -150), expr="happy",
                 lf=(-50, 120), rf=(50, 120))
        else:
            q = (p - 0.5) / 1.0
            x = lerp(LX_SIT, LX, ease_in_out(q))
            lion(c, t, x, FY, expr="happy", **lion_walk(t), look=(1, 0))
    elif t < FREE_T:     # stuck in the net
        p = t - NETLAND_T
        if t < NETLAND_T:
            lion(c, t, LX, FY, expr="happy", look=(0, -1))
        elif p < 1.9:
            lion(c, t, LX, FY, expr="surprised", look=(0, -1), squash=max(0, 0.3 - p), lh=(-110, -120), rh=(110, -120),
                 ears=0.5)
        elif t < HERO_T:
            k = math.sin(t * 14)
            lion(c, t, LX + 12 * k, FY, expr="surprised", brow="sad", talk=True, rot=0.06 * k, look=(0.4 * k, -0.5),
                 lh=(-140, -150 + 30 * k), rh=(140, -150 - 30 * k), jump=20 * abs(k), ears=0.6)
        else:
            lion(c, t, LX, FY, expr="happy" if t > NIBBLE_T else "surprised", look=(1, 0.6), ears=0.3 if t > NIBBLE_T else 0.6,
                 lh=(-100, -60), rh=(110, -60))
    elif t < HUG_T:      # FREE! jumps for joy
        p = t - FREE_T
        k = abs(math.sin(p * math.pi * 1.6))
        lion(c, t, LX, FY, expr="laugh", jump=110 * k, lh=(-140, -170), rh=(140, -170), lf=(-60, 120), rf=(60, 120),
             squash=0.25 * (1 - k) if p > 0.3 else 0, talk=True)
    elif t < LESSON_T:
        lion(c, t, LX, FY, expr="laugh" if t < SEE_T else "happy", look=(0, -1), talk=t < SEE_T,
             lh=(-90, 100), rh=(90, 100))
    else:                # dance
        k = math.sin(t * 2 * math.pi * 1.6)
        lion(c, t, LX, FY, expr="laugh", jump=35 * abs(k), lh=(-130, -60 - 90 * k), rh=(130, -60 + 90 * k),
             lf=(-60 - 15 * k, 150), rf=(60 - 15 * k, 150 - max(0, 30 * k)))

    # ===================== NET =====================
    if NET_T <= t < SNAP_T + 1.2:
        if t < NETLAND_T:
            p = (t - NET_T) / (NETLAND_T - NET_T)
            net(c, t, dy=-1300 * (1 - p * p))
        elif t < SNAP_T:
            p = t - NETLAND_T
            wob = 0.08 * math.exp(-p * 5) * math.cos(p * 30)
            if HERO_T > t > NETLAND_T + 1.9: wob += 0.02 * math.sin(t * 14)
            net(c, t, wob=wob, hole=hole_r(t))
        else:
            p = (t - SNAP_T) / 1.2
            net(c, t, dy=-1500 * p * p - 200 * p, rot=-0.8 * p, hole=78, alpha=1 - clamp((p - 0.6) / 0.4))

    # ===================== MOUSE =====================
    if MOUSE_T <= t < ROAR_T:
        x = keys(t, MPATH_X); y = keys(t, MPATH_Y)
        lt = t - MOUSE_T
        if lt < 1.2:
            mouse(c, t, x, y, facing=-1, run=True, expr="happy", talk=True)
        elif lt < 4.0:
            hop = 40 * abs(math.sin(lt * math.pi * 2.5))
            mouse(c, t, x, y, facing=-1, run=True, jump=hop, expr="laugh", rot=-0.3 if 2.0 < lt < 3.3 else 0)
        else:      # bouncing on the lion's nose
            j = 70 * abs(math.sin((lt - 4.0) * math.pi * 2.0))
            mouse(c, t, x, y, facing=-1, jump=j, expr="laugh", arms_up=True)
    elif ROAR_T <= t < CATCH_T:      # blown up into the air by the ROAR
        p = (t - ROAR_T) / (CATCH_T - ROAR_T)
        _, paw = lion_sit_paw(CATCH_T)
        x = lerp(492, paw[0] + 10, p); y = lerp(1180, paw[1], p) - 380 * math.sin(math.pi * p)
        mouse(c, t, x, y, facing=-1, rot=6.0 * p, expr="surprised")
    elif CATCH_T <= t < LETGO_T + 0.5:   # dangling by the tail
        if lion_paw is None: _, lion_paw = lion_sit_paw(t)
        sw = 0.28 * math.sin((t - CATCH_T) * 3.2) * math.exp(-(t - CATCH_T) * 0.3) + 0.1 * math.sin(t * 2.2)
        expr = "scared" if t < LAUGH_T else ("surprised" if t < LETGO_T else "happy")
        mouse(c, t, lion_paw[0] + 4, lion_paw[1] + 10, facing=1, rot=math.pi / 2 + sw, pivot_tail=True, expr=expr,
              talk=BEG_T < t < LAUGH_T, arms_up=t < LAUGH_T)
    elif LETGO_T + 0.5 <= t < NEXT_T:
        p = t - (LETGO_T + 0.5)
        if t < THANKS_T + 0.6:
            mouse(c, t, 640, FY, facing=-1, jump=30 * abs(math.sin(p * 6)) if t > THANKS_T else 0, expr="laugh" if t > THANKS_T else "happy",
                  talk=t > THANKS_T, arms_up=t > THANKS_T, squash=max(0, 0.4 - p * 2))
        else:
            q = t - (THANKS_T + 0.6)
            mouse(c, t, 640 + 700 * q, FY, facing=1, run=True, expr="happy")
    elif HERO_T <= t < HUG_T + 0.3:
        if t < NIBBLE_T:
            p = (t - HERO_T) / (NIBBLE_T - HERO_T - 0.2)
            x = lerp(1200, nib_x(t), ease_in_out(clamp(p)))
            mouse(c, t, x, FY, facing=-1, run=p < 1, expr="happy", talk=True, jump=10 * abs(math.sin(t * 14)))
        elif t < SNAP_T:
            chew = math.sin(t * 40)
            mouse(c, t, nib_x(t) + 6 * chew, FY, facing=-1, expr="chew", rot=0.08 * chew, look=(-1, -0.3))
        else:
            p = t - SNAP_T
            j = 90 * abs(math.sin(p * math.pi * 1.6))
            mouse(c, t, nib_x(t), FY, facing=-1, jump=j, expr="laugh", arms_up=True)
    if HUG_T <= t:
        # hop up onto the lion's head, ride along
        bob = math.sin(t * 2 * math.pi * 1.2) * 4
        if t < LESSON_T:
            lj = 0
        else:
            lj = 35 * abs(math.sin(t * 2 * math.pi * 1.6))
        head_top = (LX + 20, FY - 150 - 262 - 70 + bob - lj)
        p = clamp((t - HUG_T) / 0.6)
        x = lerp(nib_x(t), head_top[0], p); y = lerp(FY, head_top[1], p) - 420 * math.sin(math.pi * p)
        if t < SEE_T:
            mouse(c, t, x, y, facing=-1, expr="laugh", arms_up=p >= 1)
        else:
            j = 25 * abs(math.sin(t * 2 * math.pi * 1.6 + 1)) if t > LESSON_T else 0
            mouse(c, t, x, y, facing=-1, expr="laugh", talk=t < LESSON_T, arms_up=True, jump=j)
        if HUG_T + 0.5 < t < LESSON_T:
            hearts(c, t, HUG_T + 0.5, LX + 20, FY - 560)

    # ===================== ZUBA =====================
    if t < SHH_T:
        w = math.sin(t * 2 * math.pi * 2.5) * 40
        zuba(c, t, 820, lh=(-130 - w, -150), expr="happy", look=(-1, 0))
    elif t < MOUSE_T:
        lt = t - SHH_T
        if lt < 2.6:
            zuba(c, t, 820, rh=(30, -75), lh=(-90, 110), expr="happy", look=(-1, 0))
        else:      # tiptoes away
            q = lt - 2.6
            k = math.sin(q * 12)
            zuba(c, t, 820 + 420 * q, lf=(-40 + 30 * k, 140), rf=(40 - 30 * k, 140), rh=(30, -75), jump=15 * abs(k),
                 expr="happy", look=(-1, 0))
    elif t >= LESSON_T:
        p = t - LESSON_T
        if p < 1.0:
            k = math.sin(p * 12)
            zuba(c, t, lerp(1200, 880, ease_in_out(p)), lf=(-40 + 30 * k, 150), rf=(40 - 30 * k, 150), expr="laugh",
                 look=(-1, 0))
        else:
            k = math.sin(t * 2 * math.pi * 1.6 + 1)
            zuba(c, t, 880, jump=40 * abs(k), lh=(-130, -60 - 90 * k), rh=(130, -60 + 90 * k),
                 lf=(-60 - 15 * k, 150), rf=(60 - 15 * k, 150 - max(0, 30 * k)), expr="laugh")

    # sleeping z's
    if t < ROAR_T:
        zzz(c, LX_SIT + 120, FY - 560, t)
    # nibble crumbs
    for ct in COUNT_T:
        crumbs(c, t, ct - 0.3, nib_x(ct) - 120, HOLE[1] - 20)

# ---------------- text ----------------
ZUBA_COL = (255, 210, 40)
LION_COL = (255, 190, 90)
MOUSE_COL = (215, 220, 255)

def text_layer(c, t):
    def cap(txt, start, end, y=330, size=100, fill=(255, 255, 255)):
        if start <= t < end:
            draw_text(c, txt, W / 2, y, size, scale=pop(t - start, 0.35), fill=fill)
    if t < SHH_T:
        draw_text(c, "Zuba Stories", W / 2, 250, 140, scale=pop(t - 0.1, 0.5), fill=(255, 200, 40))
        draw_text(c, "The Lion", W / 2, 440, 120, scale=pop(t - 0.6, 0.4), fill=LION_COL)
        draw_text(c, "and the Mouse!", W / 2, 580, 110, scale=pop(t - 0.8, 0.4), fill=MOUSE_COL)
        return
    cap("Shhh!", SHH_T + 0.1, SHH_T + 1.6, size=140, fill=ZUBA_COL)
    cap("Lion is sleeping...", SHH_T + 1.6, MOUSE_T, size=96, fill=ZUBA_COL)
    cap("La la la!", MOUSE_T + 0.1, MOUSE_T + 1.9, size=120, fill=MOUSE_COL)
    if MOUSE_T + 1.95 <= t < MOUSE_T + 2.7:
        p = t - (MOUSE_T + 1.95)
        burst(c, 600, 1250, 120 * pop(p, 0.2), (1, 0.85, 0.3))
        draw_text(c, "BOING!", 600, 1250, 70, scale=pop(p, 0.2), sw=10)
    cap("What a fuzzy hill!", MOUSE_T + 2.7, MOUSE_T + 4.0, size=96, fill=MOUSE_COL)
    cap("Boing! Boing!", MOUSE_T + 4.0, ROAR_T, size=110, fill=MOUSE_COL)
    if ROAR_T <= t < BEG_T:
        p = t - ROAR_T
        sh = 8 * math.sin(t * 60) if p < 1.0 else 0
        burst(c, W / 2 + sh, 400, 260 * pop(p, 0.2), (1, 0.6, 0.25))
        draw_text(c, "ROAR!", W / 2 + sh, 400, 170, scale=pop(p, 0.2), fill=(255, 255, 255), sw=16)
    cap("Please let me go!", BEG_T + 0.1, BEG_T + 1.8, size=96, fill=MOUSE_COL)
    cap("One day I will", BEG_T + 1.8, LAUGH_T, size=100, fill=MOUSE_COL)
    cap("help YOU!", BEG_T + 1.95, LAUGH_T, y=460, size=110, fill=MOUSE_COL)
    cap("HA HA HA!", LAUGH_T + 0.1, LAUGH_T + 1.3, size=140, fill=LION_COL)
    cap("A tiny mouse", LAUGH_T + 1.3, LETGO_T, size=100, fill=LION_COL)
    cap("help ME?", LAUGH_T + 1.45, LETGO_T, y=460, size=110, fill=LION_COL)
    cap("Okay. Off you go!", LETGO_T + 0.1, THANKS_T, size=96, fill=LION_COL)
    cap("Thank you, Lion!", THANKS_T, NEXT_T, size=100, fill=MOUSE_COL)
    cap("The next day...", NEXT_T + 0.1, NET_T, size=104, fill=(255, 255, 255))
    if NET_T <= t < NETLAND_T + 0.6:
        draw_text(c, "WHOOSH!", W / 2, 330, 130, scale=pop(t - NET_T, 0.2), fill=(255, 255, 255))
    if NETLAND_T <= t < NETLAND_T + 1.9:
        cap("Oh no! A net!", NETLAND_T + 0.6, NETLAND_T + 1.9, size=110, fill=LION_COL)
    cap("Help! HELP!", NETLAND_T + 1.9, HERO_T, size=130, fill=LION_COL)
    cap("I'm coming!", HERO_T + 0.1, NIBBLE_T, size=120, fill=MOUSE_COL)
    cap("Nibble, nibble!", NIBBLE_T, COUNT_T[0], size=110, fill=MOUSE_COL)
    words = ("Rimwe", "Kabiri", "Gatatu")
    for i, ct in enumerate(COUNT_T):
        end = COUNT_T[i + 1] if i < 2 else SNAP_T
        if ct <= t < end:
            pt = t - ct
            draw_text(c, str(i + 1), W / 2, 300, 230, scale=pop(pt, 0.4), fill=(255, 210, 40), sw=16)
            draw_text(c, words[i], W / 2, 500, 130, scale=pop(pt - 0.15, 0.35), fill=(255, 240, 140))
    if SNAP_T <= t < SNAP_T + 1.0:
        p = t - SNAP_T
        burst(c, W / 2, 400, 230 * pop(p, 0.2), (1, 0.85, 0.3))
        draw_text(c, "SNAP!", W / 2, 400, 140, scale=pop(p, 0.2), fill=(255, 255, 255), sw=14)
    cap("I'm FREE!", SNAP_T + 1.0, HUG_T, size=140, fill=LION_COL)
    if HUG_T <= t < SEE_T:
        draw_text(c, "You saved me!", W / 2, 300, 104, scale=pop(t - HUG_T - 0.1, 0.35), fill=LION_COL)
        draw_text(c, "Murakoze!", W / 2, 440, 110, scale=pop(t - HUG_T - 0.6, 0.35), fill=(255, 240, 140))
    cap("See? Little friends", SEE_T + 0.1, LESSON_T, size=92, fill=MOUSE_COL)
    cap("can help too!", SEE_T + 0.25, LESSON_T, y=450, size=100, fill=MOUSE_COL)
    if t >= HUG_T:
        E2.confetti(c, t, HUG_T)
    if t >= LESSON_T:
        p = t - LESSON_T
        draw_text(c, "Be kind", W / 2, 250, 130, scale=pop(p, 0.35), fill=(140, 255, 160), sw=14)
        draw_text(c, "to everyone!", W / 2, 385, 120, scale=pop(p - 0.2, 0.35), fill=(140, 255, 160), sw=14)
        draw_text(c, "Little friends help BIG!", W / 2, 530, 78, scale=pop(p - 1.6, 0.35), fill=MOUSE_COL)
        draw_text(c, "Subscribe for more", W / 2, 660, 74, scale=pop(p - 3.0, 0.35))
        draw_text(c, "Zuba Stories!", W / 2, 765, 88, scale=pop(p - 3.2, 0.35), fill=(255, 200, 40))

# ---------------- frame ----------------
BG = FG = None
def frame(t):
    global BG, FG
    if BG is None: BG, FG = make_bg(), make_fg()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_surface(BG); c.paint()
    c.save(); c.translate(870, 700); c.scale(0.7, 0.7); c.translate(-930, -1000); M.sun(c, t); c.restore()
    c.set_source_surface(FG); c.paint()
    characters(c, t)
    text_layer(c, t)
    if t < 0.3:
        c.set_source_rgba(1, 1, 1, 1 - t / 0.3); c.paint()
    if NEXT_T - 0.15 < t < NEXT_T + 0.25:   # little flash for "the next day"
        c.set_source_rgba(1, 1, 1, 0.6 * (1 - abs(t - NEXT_T) / 0.25)); c.paint()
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
