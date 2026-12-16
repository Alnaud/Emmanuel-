import math, subprocess, sys, os
import numpy as np
import cairocffi as cairo
from PIL import Image
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), ".."))
import common as M
from common import W, H, FPS, INK, ORANGE, clamp, pop, ease_in_out, draw_text, banana

FY = 1530  # Zuba feet line

# ---------------- timeline ----------------
S = dict(title=0.0, see=3.5, jump=7.5, stretch=12.5, shake=17.5, dizzy=23.0,
         eat=28.0, slip=32.0, end=37.0)
TOTAL = 44.0
BONK_T = 21.2
BANANA_X, BANANA_Y = 470, 905   # hanging banana

def lerp(a, b, p): return a + (b - a) * p
def keys(t, ks):
    """piecewise linear (smoothed) keyframes [(t,v),...]"""
    if t <= ks[0][0]: return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t <= t1:
            return lerp(v0, v1, ease_in_out((t - t0) / (t1 - t0)))
    return ks[-1][1]

# ---------------- Zuba v2 ----------------
def limb(c, pts, w=22):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.set_source_rgb(*INK); c.set_line_width(w + 12); c.stroke_preserve()
    c.set_source_rgb(*ORANGE); c.set_line_width(w); c.stroke()

def elbow(a, b, bend):
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1
    return (mx - dy / L * bend, my + dx / L * bend)

def face(c, hx, hy, t, expr, look):
    lx, ly = look
    # cheeks
    c.set_source_rgba(1, 0.4, 0.4, 0.55 if expr in ("yum", "laugh") else 0.4)
    c.arc(hx - 58, hy + 30, 18, 0, 2 * math.pi); c.fill()
    c.arc(hx + 58, hy + 30, 18, 0, 2 * math.pi); c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if expr == "dizzy":
        c.set_source_rgb(*INK); c.set_line_width(6)
        for d in (-1, 1):
            cx, cy = hx + d * 38, hy - 12
            for k in range(30):
                a = k * 0.45 + t * 8 * d; r = 2 + k * 0.75
                (c.move_to if k == 0 else c.line_to)(cx + r * math.cos(a), cy + r * math.sin(a))
            c.stroke()
        c.move_to(hx - 35, hy + 50)
        for k in range(8): c.line_to(hx - 35 + k * 10, hy + 50 + (8 if k % 2 else -8))
        c.stroke()
        return
    if expr in ("laugh", "yum"):
        c.set_source_rgb(*INK); c.set_line_width(8)
        for d in (-1, 1):
            c.arc(hx + d * 38, hy - 5, 18, math.pi * 1.1, math.pi * 1.9); c.stroke()
    elif expr == "ouch":
        c.set_source_rgb(*INK); c.set_line_width(8)
        for d in (-1, 1):
            cx, cy = hx + d * 38, hy - 12
            c.move_to(cx - 16 * d, cy - 14); c.line_to(cx + 14 * d, cy); c.line_to(cx - 16 * d, cy + 14); c.stroke()
    else:
        blink = (t % 3.3) < 0.12 and expr != "surprised"
        er = 30 if expr == "surprised" else 24
        for d in (-1, 1):
            if blink:
                c.set_source_rgb(*INK); c.set_line_width(7)
                c.move_to(hx + d * 38 - 16, hy - 10); c.line_to(hx + d * 38 + 16, hy - 10); c.stroke()
            else:
                c.set_source_rgb(1, 1, 1); c.arc(hx + d * 38, hy - 12, er, 0, 2 * math.pi); c.fill_preserve()
                c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
                c.arc(hx + d * 38 + lx * 10, hy - 10 + ly * 10, 13, 0, 2 * math.pi); c.fill()
                c.set_source_rgb(1, 1, 1); c.arc(hx + d * 38 + lx * 10 + 5, hy - 15 + ly * 10, 4.5, 0, 2 * math.pi); c.fill()
    # mouth
    if expr == "surprised" or expr == "ouch":
        c.set_source_rgb(0.75, 0.15, 0.2); c.save(); c.translate(hx, hy + 55); c.scale(1, 1.3)
        c.arc(0, 0, 20, 0, 2 * math.pi); c.restore(); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    elif expr == "yum":
        chew = math.sin(t * 2 * math.pi * 4)
        c.set_source_rgb(*INK); c.set_line_width(7)
        c.move_to(hx - 30, hy + 50); c.curve_to(hx - 10, hy + 60 + 10 * chew, hx + 10, hy + 60 + 10 * chew, hx + 30, hy + 50); c.stroke()
    else:
        open_ = 85 if expr == "laugh" else 80
        c.set_source_rgb(0.75, 0.15, 0.2)
        c.move_to(hx - 42, hy + 30); c.curve_to(hx - 30, hy + open_, hx + 30, hy + open_, hx + 42, hy + 30)
        c.close_path(); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()

def zuba(c, t, x, jump=0.0, rot=0.0, drop=0.0, lh=None, rh=None, lf=None, rf=None,
         expr="happy", look=(0, 0), stars=False, holding=None, squash=0.0):
    """lh/rh: hand offsets from shoulder; lf/rf: foot offsets from hip."""
    c.save()
    hipy0 = FY - 150
    c.translate(x, hipy0 - jump + drop)
    c.rotate(rot)
    c.scale(1 + squash * 0.25, 1 - squash * 0.25)
    # now hip at (0,0)
    bob = math.sin(t * 2 * math.pi * 1.2) * 4
    neck = (0, -150 + bob); sh = (0, -120 + bob); head = (0, -240 + bob)
    lf = lf or (-55, 150); rf = rf or (55, 150)
    lh = lh or (-90, 110); rh = rh or (90, 110)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for f, b in ((lf, -10), (rf, 10)):
        limb(c, [(0, 0), elbow((0, 0), f, b), f])
    c.set_source_rgb(0.2, 0.45, 0.95)
    for f, d in ((lf, -1), (rf, 1)):
        c.save(); c.translate(f[0] + d * 12, f[1] + 4); c.scale(1.5, 1)
        c.arc(0, 0, 17, 0, 2 * math.pi); c.restore(); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(4); c.stroke(); c.set_source_rgb(0.2, 0.45, 0.95)
    c.move_to(0, 0); c.line_to(*neck)
    c.set_source_rgb(*INK); c.set_line_width(64); c.stroke_preserve()
    c.set_source_rgb(*ORANGE); c.set_line_width(50); c.stroke()
    LH = (sh[0] + lh[0], sh[1] + lh[1]); RH = (sh[0] + rh[0], sh[1] + rh[1])
    limb(c, [sh, elbow(sh, LH, 25), LH]); limb(c, [sh, elbow(sh, RH, -25), RH])
    for hnd in (LH, RH):
        c.arc(*hnd, 20, 0, 2 * math.pi); c.set_source_rgb(*ORANGE); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    if holding is not None:  # banana in right hand, holding = fraction left (1 full, 0 peel)
        hx, hy = RH
        if holding > 0.02:
            c.save(); c.rectangle(hx - 80, hy - 125 + 120 * (1 - holding), 160, 400); c.clip()
            banana(c, hx, hy - 60, -1.57, 1.1); c.restore()
        peel(c, hx, hy - 10, 0.8, open_=1 - holding)
    hx, hy = head
    c.arc(hx, hy, 105, 0, 2 * math.pi)
    c.set_source_rgb(1.0, 0.72, 0.35); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
    c.set_source_rgb(0.25, 0.15, 0.1)
    for ang in (-2.2, -1.57, -0.95):
        c.arc(hx + 95 * math.cos(ang), hy + 95 * math.sin(ang), 34, 0, 2 * math.pi); c.fill()
    face(c, hx, hy, t, expr, look)
    if stars:
        for k in range(4):
            a = t * 4 + k * math.pi / 2
            sx, sy = hx + 130 * math.cos(a), hy - 120 + 30 * math.sin(a)
            star(c, sx, sy, 26)
    c.restore()

def star(c, x, y, r):
    c.move_to(x, y - r)
    for k in range(1, 10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        c.line_to(x + rr * math.cos(a), y + rr * math.sin(a))
    c.close_path(); c.set_source_rgb(1, 0.9, 0.2); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()

def peel(c, x, y, sc=1.0, open_=1.0, ang=0.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(sc, sc)
    c.set_source_rgb(1.0, 0.86, 0.15)
    for k in (-1, 0, 1):
        a = k * 0.6 * open_
        c.save(); c.rotate(a)
        c.move_to(-14, 0); c.curve_to(-18, -40, -8, -70, 0, -80); c.curve_to(8, -70, 18, -40, 14, 0); c.close_path()
        c.set_source_rgb(1.0, 0.86, 0.15); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(5); c.stroke(); c.restore()
    c.set_source_rgb(0.4, 0.3, 0.1); c.rectangle(-10, 0, 20, 22); c.fill()
    c.restore()

def bin_(c, x, y):
    c.move_to(x - 70, y - 160); c.line_to(x + 70, y - 160); c.line_to(x + 55, y); c.line_to(x - 55, y); c.close_path()
    c.set_source_rgb(0.25, 0.7, 0.45); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.rectangle(x - 80, y - 180, 160, 22); c.set_source_rgb(0.2, 0.6, 0.38); c.fill_preserve()
    c.set_source_rgb(*INK); c.stroke()
    # recycle-ish arrows icon: simple circle arrow
    c.set_source_rgb(1, 1, 1); c.set_line_width(8); c.arc(x, y - 80, 28, 0.3, 5.5); c.stroke()

def burst(c, x, y, r, col=(1, 0.95, 0.4)):
    c.move_to(x + r, y)
    for k in range(1, 24):
        a = k * math.pi / 12; rr = r if k % 2 == 0 else r * 0.65
        c.line_to(x + rr * math.cos(a), y + rr * math.sin(a))
    c.close_path(); c.set_source_rgb(*col); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()

# ---------------- frame ----------------
BG = None
LEAVES = [(np.random.default_rng(i).uniform(180, 560), np.random.default_rng(i + 99).uniform(0, 1)) for i in range(14)]

def frame(t):
    global BG
    if BG is None: BG = M.make_background()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    # camera shake during tree shaking and bonk
    sx = sy = 0
    if S["shake"] + 1.0 < t < BONK_T:
        sx = 10 * math.sin(t * 60)
    if BONK_T <= t < BONK_T + 0.35:
        k = 1 - (t - BONK_T) / 0.35; sy = 22 * k * math.sin(t * 90); sx = 14 * k * math.cos(t * 70)
    c.translate(sx, sy)
    c.set_source_surface(BG); c.paint()
    M.sun(c, t)

    # ---- hanging / falling banana ----
    if t < BONK_T:
        if t < S["shake"] + 3.0:
            wig = 0.05 * math.sin(t * 2)
            if S["shake"] + 1.0 < t: wig = 0.3 * math.sin(t * 25)
            # stem
            c.set_source_rgb(0.4, 0.55, 0.15); c.set_line_width(10)
            c.move_to(330, 880); c.curve_to(400, 860, 450, 860, BANANA_X, BANANA_Y - 40); c.stroke()
            banana(c, BANANA_X, BANANA_Y, 1.57 + wig, 1.3)
        else:  # falling onto head
            p = clamp((t - (S["shake"] + 3.0)) / (BONK_T - (S["shake"] + 3.0)))
            zx = 470
            hy = FY - 390 - 130
            banana(c, lerp(BANANA_X, zx, p), lerp(BANANA_Y, hy, p * p), 1.57 + p * 6, 1.3)

    # falling leaves while shaking
    if S["shake"] + 1.0 < t < S["dizzy"] + 2:
        for i, (lx, ph) in enumerate(LEAVES):
            dt = t - (S["shake"] + 1.0) - ph * 1.5
            if dt < 0: continue
            y = 820 + dt * 300; x = lx + 60 * math.sin(dt * 3 + i)
            if y > FY: continue
            c.save(); c.translate(x, y); c.rotate(math.sin(dt * 4 + i))
            c.set_source_rgb(0.25, 0.65, 0.22); c.scale(1, 0.45); c.arc(0, 0, 32, 0, 2 * math.pi); c.fill(); c.restore()

    # bin appears at end scene
    if t >= S["slip"]:
        bin_(c, 920, 1540)

    # ---- peel on ground ----
    PEEL_X = 640
    if S["eat"] + 3.2 <= t < S["end"] + 3.0:
        tt = t - (S["eat"] + 3.2)
        if tt < 0.6:  # thrown over shoulder in arc
            p = tt / 0.6
            peel(c, lerp(470, PEEL_X, p), lerp(1180, 1545, p * p) - 200 * math.sin(math.pi * p), 0.8, 1, p * 8)
        elif t < S["slip"] + 2.0:
            peel(c, PEEL_X, 1545, 0.8, 1)
        elif t < S["slip"] + 2.6:  # flies up after slip
            p = (t - (S["slip"] + 2.0)) / 0.6
            peel(c, PEEL_X + 150 * p, 1545 - 500 * math.sin(math.pi * p * 0.9), 0.8, 1, p * 10)
        elif t < S["end"]:
            peel(c, PEEL_X + 160, 1560, 0.8, 1, 0.3)

    # ---- Zuba ----
    zuba_frame(c, t)

    # ---- effects & text ----
    text_layer(c, t)

    if t < 0.3:
        c.set_source_rgba(1, 1, 1, 1 - t / 0.3); c.paint()
    if t > TOTAL - 0.5:
        c.set_source_rgba(1, 1, 1, clamp((t - (TOTAL - 0.5)) / 0.5)); c.paint()
    s.flush()
    return np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4).copy()

def zuba_frame(c, t):
    ZX = 470
    if t < S["see"]:
        w = math.sin(t * 2 * math.pi * 2.5) * 40
        zuba(c, t, 560, rh=(130 + w, -150), expr="happy")
    elif t < S["jump"]:
        lt = t - S["see"]
        x = keys(lt, [(0, 560), (1.2, 560), (2.4, ZX)])
        zuba(c, t, x, rh=(110, -170) if lt > 0.6 else (90, 110), expr="surprised" if lt < 1.2 else "happy", look=(0.5, -1))
    elif t < S["stretch"]:
        lt = t - S["jump"]
        cyc = lt % 1.25; n = int(lt // 1.25)
        j = 0
        if n < 3 and cyc < 0.7: j = 75 * math.sin(math.pi * cyc / 0.7)
        sq = 0.5 * max(0, 1 - abs(cyc - 0.75) / 0.12) if n < 3 else 0
        expr = "happy" if n < 3 else "surprised"
        lf = (-40, 130) if j > 5 else None; rf = (40, 130) if j > 5 else None
        zuba(c, t, ZX, jump=j, rh=(40, -200), lh=(-40, -200) if j > 5 else None, lf=lf, rf=rf,
             expr=expr, look=(0, -1), squash=sq)
    elif t < S["shake"]:
        lt = t - S["stretch"]
        # arm stretches from 200 to 470 then boings back
        if lt < 3.0: L = keys(lt, [(0, 200), (0.4, 200), (2.6, 430), (3.0, 435)])
        else:
            p = lt - 3.0
            L = 200 + 235 * math.exp(-p * 6) * math.cos(p * 30)
        wob = 6 * math.sin(lt * 20) if lt < 3 else 0
        expr = "happy" if lt < 3 else ("ouch" if lt < 4.0 else "surprised")
        zuba(c, t, ZX, rh=(20 + wob, -L), expr=expr, look=(0, -1))
    elif t < S["dizzy"]:
        lt = t - S["shake"]
        x = keys(lt, [(0, ZX), (0.9, 400)])
        if lt < 0.9:
            zuba(c, t, x, expr="happy", look=(-1, 0))
        elif t < BONK_T:
            k = math.sin(t * 25) * 15
            zuba(c, t, 400 + k * 0.3, lh=(-60 + k, -10), rh=(-30 + k, 20), expr="laugh")
        else:
            # bonk: squash then dizzy
            p = t - BONK_T
            sq = max(0, 0.9 - p * 3)
            zuba(c, t, 400, squash=sq, expr="ouch" if p < 0.4 else "dizzy", stars=p > 0.2,
                 rot=0.08 * math.sin(t * 6))
    elif t < S["eat"]:
        lt = t - S["dizzy"]
        if lt < 2.2:
            zuba(c, t, 400, expr="dizzy", stars=True, rot=0.1 * math.sin(t * 6))
        else:
            zuba(c, t, 400 + keys(lt, [(2.2, 0), (3.0, 70)]), rh=(110, -60), holding=1.0, expr="happy", look=(1, -0.5),
                 jump=40 * max(0, math.sin(math.pi * clamp((lt - 3.0) / 0.5))))
    elif t < S["slip"]:
        lt = t - S["eat"]
        left = 1.0 - clamp(lt / 3.0)
        left = math.floor(left * 3 + 0.999) / 3 if lt < 3.0 else 0  # bite steps
        if lt < 3.2:
            zuba(c, t, 470, rh=(140, -70), holding=left, expr="yum" if lt > 0.3 else "happy")
        else:  # toss peel over shoulder
            p = clamp((lt - 3.2) / 0.3)
            zuba(c, t, 470, rh=(lerp(60, 120, p), lerp(-60, -200, p)), expr="happy")
    elif t < S["end"]:
        lt = t - S["slip"]
        if lt < 2.0:  # walk right happily toward peel
            x = lerp(470, 620, lt / 2.0)
            k = math.sin(lt * 10)
            zuba(c, t, x, lf=(-35 + 30 * k, 150), rf=(35 - 30 * k, 150), lh=(-90 - 20 * k, 100), rh=(90 + 20 * k, 100),
                 expr="happy", look=(1, 0), jump=abs(k) * 10)
        else:  # slip: feet fly, fall flat on back
            p = clamp((lt - 2.0) / 0.55)
            rot = -1.57 * (p ** 1.5)
            up = 160 * math.sin(math.pi * min(p, 1)) * 0.8
            drop = lerp(0, 105, p)
            x = 650 + 60 * p
            if p < 1:
                zuba(c, t, x, rot=rot, jump=up, drop=drop, lf=(80, 100), rf=(120, 60), lh=(-140, -40), rh=(140, -60),
                     expr="surprised")
            else:
                q = lt - 2.55
                b = 18 * math.exp(-q * 6) * abs(math.sin(q * 20))
                zuba(c, t, x, rot=-1.57, jump=b, drop=105, lf=(40, 150), rf=(-20, 150), lh=(-60, -60), rh=(60, 160),
                     expr="dizzy" if q < 1.4 else "laugh", stars=q < 1.4)
    else:
        lt = t - S["end"]
        if lt < 3.0:  # sit up laughing, then pick up peel and throw in bin
            rot = keys(lt, [(0, -1.57), (0.8, 0)])
            drop = keys(lt, [(0, 105), (0.8, 0)])
            shake = 6 * math.sin(t * 30)
            zuba(c, t, 710, rot=rot, drop=drop, expr="laugh", rh=(110, -40 + shake), lh=(-110, -40 + shake))
        else:
            p = clamp((lt - 3.0) / 0.5)
            zuba(c, t, 710, expr="happy", rh=(lerp(90, 160, p), lerp(110, -120, p)), lh=(-110, -150) if lt > 4.0 else None,
                 look=(1, 0))
            if p < 1:  # peel flying into bin
                peel(c, lerp(800, 920, p), lerp(1560, 1380, p) - 150 * math.sin(math.pi * p), 0.8, 1, p * 6)

def text_layer(c, t):
    if t < S["see"]:
        draw_text(c, "Zuba Stories", W / 2, 280, 140, scale=pop(t - 0.1, 0.5), fill=(255, 200, 40))
        draw_text(c, "Zuba and the", W / 2, 480, 100, scale=pop(t - 0.6, 0.4))
        draw_text(c, "Last Banana!", W / 2, 600, 120, scale=pop(t - 0.8, 0.4), fill=(255, 240, 140))
        return
    def cap(txt, start, end, y=330, size=100, fill=(255, 255, 255), lt=None):
        if start <= t < end:
            draw_text(c, txt, W / 2, y, size, scale=pop(t - start, 0.35), fill=fill)
    cap("Ooh! A banana!", S["see"] + 0.2, S["jump"])
    cap("Igitoki!", S["see"] + 0.9, S["jump"], y=460, size=90, fill=(255, 240, 140))
    for i in range(3):
        st = S["jump"] + i * 1.25
        cap("Hop!", st, st + 0.9, y=300 + i * 120, size=110, fill=(140, 230, 255))
    cap("Too high!", S["jump"] + 3.75, S["stretch"], y=520, size=110, fill=(255, 120, 120))
    cap("Streeeetch...", S["stretch"] + 0.4, S["stretch"] + 3.0, size=105)
    if S["stretch"] + 3.0 <= t < S["shake"]:
        p = t - (S["stretch"] + 3.0)
        burst(c, 760, 600, 150 * pop(p, 0.25), (0.6, 0.9, 1.0))
        draw_text(c, "BOING!", 760, 600, 90, scale=pop(p, 0.25), fill=(255, 255, 255))
    cap("Shake! Shake!", S["shake"] + 1.0, BONK_T, size=110, fill=(140, 230, 255))
    if BONK_T <= t < BONK_T + 1.6:
        p = t - BONK_T
        burst(c, 540, 450, 230 * pop(p, 0.2), (1, 0.85, 0.2))
        draw_text(c, "BONK!", 540, 450, 150, scale=pop(p, 0.2), fill=(255, 80, 80), sw=14)
    cap("Ouch...", BONK_T + 1.6, S["dizzy"] + 2.2, size=100)
    cap("Yay! My banana!", S["dizzy"] + 2.3, S["eat"], size=100, fill=(255, 210, 40))
    cap("Yum yum yum!", S["eat"] + 0.3, S["eat"] + 3.4, size=110, fill=(255, 240, 140))
    cap("La la la...", S["slip"] + 0.2, S["slip"] + 2.0, size=100, fill=(140, 230, 255))
    if S["slip"] + 2.0 <= t < S["slip"] + 3.5:
        p = t - (S["slip"] + 2.0)
        draw_text(c, "WHOAAA!", W / 2, 380, 150, scale=pop(p, 0.25), fill=(255, 120, 120), sw=14)
    if S["slip"] + 2.55 <= t < S["end"]:
        p = t - (S["slip"] + 2.55)
        burst(c, 700, 1380, 130 * pop(p, 0.2))
        draw_text(c, "THUD!", 700, 1380, 80, scale=pop(p, 0.2), fill=(255, 140, 60))
    cap("Ha ha ha! Oops!", S["end"] + 0.2, S["end"] + 3.0, size=105, fill=(255, 210, 40))
    if t >= S["end"] + 3.0:
        p = t - (S["end"] + 3.0)
        draw_text(c, "Peels go in the bin!", W / 2, 330, 90, scale=pop(p, 0.35), fill=(140, 255, 160))
        draw_text(c, "Subscribe for more", W / 2, 560, 80, scale=pop(p - 1.0, 0.35))
        draw_text(c, "Zuba Stories!", W / 2, 670, 90, scale=pop(p - 1.2, 0.35), fill=(255, 200, 40))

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
