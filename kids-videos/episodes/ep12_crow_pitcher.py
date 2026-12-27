"""Zuba Stories Ep 12 - The Crow and the Pitcher (Aesop, told our own way).
A hot, hot day. Little Crow flaps in - "Phew! So HOT!" - "I'm SO thirsty!". A glass pitcher!
"Amazi!" (Water!) - but the water is way down at the bottom. Stre-e-etch... "Too DEEP!".
Push! Push! "Too HEAVY!". "I give up..." Zuba skips in: "Don't give up! Think, little crow!".
Hmm... IDEA! Pebbles! One by one she drops them in - PLOP! Rimwe, Kabiri, Gatatu, Kane, Gatanu -
and the water climbs up, up, UP! GULP GULP GULP... a round full tummy... BURP! Ha ha ha!
"Excuse me!" - "Clever crow!". Lesson: don't give up - keep trying!"""
import math, subprocess, sys, os
import numpy as np
import cairocffi as cairo
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as M
from common import W, H, FPS, INK, clamp, pop, ease_in_out, crow, pebble, PEBBLE_COLS
import ep01_last_banana as E1
from ep01_last_banana import zuba, burst, lerp, keys

FY = E1.FY       # 1530, Zuba's feet line
GY = 1565        # crow's ground line (a little in front)

def draw_text(c, txt, cx, cy, size, scale=1.0, alpha=1.0, maxw=1010, **kw):
    """common.draw_text, shrunk to fit the 1080 px width"""
    w = M.text_surface(txt, size, **kw)[1]
    M.draw_text(c, txt, cx, cy, size, scale=scale * min(1.0, maxw / w), alpha=alpha, **kw)

# ---------------- timeline ----------------
S = dict(title=0.0, hot=3.6, spot=7.6, reach=10.6, push=13.4, sad=16.0, zuba=18.0, think=21.4,
         pebbles=23.6, drink=33.6, laugh=38.4, lesson=41.8)
TOTAL = 47.5
LAND0 = 3.3                    # crow lands after flying in
HOP_UP = (8.5, 9.2)            # ground -> rim
HOP_DN = (13.4, 13.9)          # rim -> ground for pushing
IDEA = 22.9
TRIP = 2.0
PLOPS = [S["pebbles"] + k * TRIP + 1.45 for k in range(5)]
GULPS = (34.6, 35.3, 36.0)
BURP = 37.4
HOP_OFF = (40.9, 41.6)

PX, PB = 640, 1548             # pitcher centre x, base y
RIM = PB - 430
PERCH = (PX - 72, RIM + 4)     # crow's feet on the rim
PILE = (235, GY)               # pebble pile
CX0 = 400                      # crow's spot on the ground
ZX = 945                       # Zuba's spot
LEVELS = [80, 135, 190, 245, 300, 355]
SLOTS = [(-62, 40), (8, 36), (74, 44), (-28, 104), (44, 108)]

ZUBA_COL = (255, 210, 40)
CROW_COL = (190, 200, 255)
WHITE = (255, 255, 255)
SUN_COL = (255, 240, 140)
WATER_COL = (150, 210, 255)
HOT_COL = (255, 150, 70)

# ---------------- pitcher ----------------
_hs = np.linspace(0, 430, 216)
_w = np.interp(_hs, [0, 25, 90, 180, 260, 310, 380, 420, 430], [100, 120, 142, 138, 100, 70, 66, 74, 82])
_w = np.convolve(np.pad(_w, 6, mode="edge"), np.ones(13) / 13, mode="valid")

def pitcher_path(c, inset=0.0, top=430):
    pts = [(h, w - inset) for h, w in zip(_hs, _w) if h >= inset * 0.8 and h <= top]
    c.move_to(-pts[0][1], -pts[0][0])
    for h, w in pts: c.line_to(-w, -h)
    for h, w in reversed(pts): c.line_to(w, -h)
    c.close_path()

def wobble(t):
    if S["push"] + 0.6 <= t < S["sad"] - 0.4:
        return 0.025 * math.sin((t - S["push"]) * 22) * clamp((t - S["push"] - 0.6) / 0.3)
    return 0.0

def level(t):
    lv = LEVELS[0]
    for k, p in enumerate(PLOPS):
        if t >= p: lv = lerp(LEVELS[k], LEVELS[k + 1], ease_in_out(clamp((t - p) / 0.35)))
    for g in GULPS:
        if t >= g: lv -= 14 * ease_in_out(clamp((t - g) / 0.3))
    return lv

def ripple(t):
    a = 0.0
    for p in PLOPS + list(GULPS):
        if t >= p: a = max(a, 14 * math.exp(-(t - p) * 3))
    return a

def falling(t):
    """pebble on its way down inside the pitcher: (k, x, y) in pitcher coords or None"""
    for k, p in enumerate(PLOPS):
        t0 = p - 0.25
        if t0 <= t < p + 0.45:
            sx, sy = SLOTS[k]
            q = clamp((t - t0) / 0.25)
            if t < p:   # fall to the water
                return k, lerp(-10, sx, q), lerp(-412, -level(t) - 5, q * q)
            q = clamp((t - p) / 0.45)   # sink slowly to its slot
            return k, sx, lerp(-LEVELS[k] - 5, -sy, ease_in_out(q))
    return None

def pitcher_back(c, t):
    c.save(); c.translate(PX - 95, PB); c.rotate(wobble(t)); c.translate(95, 0)
    pitcher_path(c); c.set_source_rgba(0.85, 0.95, 1.0, 0.45); c.fill()
    c.save(); pitcher_path(c, inset=12); c.clip()
    f = falling(t)
    for k, (sx, sy) in enumerate(SLOTS):
        landed = t >= PLOPS[k] + 0.45
        if landed: pebble(c, sx, -sy, 40, PEBBLE_COLS[k], rot=0.3 * k)
    if f:
        k, fx, fy = f; pebble(c, fx, fy, 40 if fy > -300 else 32, PEBBLE_COLS[k], rot=0.3 * k)
    lv = level(t); rp = ripple(t)
    c.move_to(-200, -lv)
    for i in range(41):
        x = -200 + i * 10
        c.line_to(x, -lv + rp * math.sin(x * 0.06 - t * 12) + 3 * math.sin(x * 0.04 + t * 3))
    c.line_to(200, 20); c.line_to(-200, 20); c.close_path()
    c.set_source_rgba(0.3, 0.6, 1.0, 0.65); c.fill_preserve()
    c.set_source_rgba(0.15, 0.35, 0.8, 0.9); c.set_line_width(5); c.stroke()
    c.restore()
    c.restore()

def pitcher_front(c, t):
    c.save(); c.translate(PX - 95, PB); c.rotate(wobble(t)); c.translate(95, 0)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    # glass sheen
    pitcher_path(c); c.set_source_rgba(0.8, 0.92, 1.0, 0.18); c.fill()
    # handle
    c.move_to(-95, -330); c.curve_to(-230, -330, -230, -170, -128, -150)
    c.set_source_rgb(*INK); c.set_line_width(36); c.stroke_preserve()
    c.set_source_rgb(0.75, 0.9, 1.0); c.set_line_width(22); c.stroke()
    # outline
    pitcher_path(c); c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
    # spout + rim
    c.move_to(58, -424); c.curve_to(90, -428, 112, -440, 128, -452); c.curve_to(110, -420, 90, -408, 66, -404)
    c.close_path(); c.set_source_rgba(0.8, 0.92, 1.0, 0.8); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    c.save(); c.translate(0, -430); c.scale(84, 12); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    # highlights
    c.set_source_rgba(1, 1, 1, 0.75); c.set_line_width(14)
    c.move_to(-112, -60); c.curve_to(-128, -120, -126, -180, -100, -230); c.stroke()
    c.set_line_width(9); c.move_to(-50, -330); c.line_to(-50, -395); c.stroke()
    c.restore()

# ---------------- scenery ----------------
def heat(c, t):
    a = 1 - clamp((t - S["zuba"]) / 2.0)
    if a <= 0: return
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(7)
    for i in range(6):
        x0 = 90 + i * 180; ph = (t * 0.6 + i * 0.37) % 1
        y0 = 1500 - ph * 380
        c.move_to(x0, y0)
        for k in range(1, 10):
            c.line_to(x0 + 14 * math.sin(k * 1.3 + t * 4), y0 - k * 14)
        c.set_source_rgba(1, 0.6, 0.3, 0.5 * a * math.sin(math.pi * ph)); c.stroke()

def pile(c, t):
    extra = [(PILE[0] - 70, GY + 12, 30), (PILE[0] + 70, GY + 14, 28), (PILE[0] + 5, GY + 22, 32)]
    for k, (x, y, r) in enumerate(extra):
        pebble(c, x, y, r, PEBBLE_COLS[(k + 2) % 5], rot=k)
    spots = [(PILE[0] - 35, GY - 8), (PILE[0] + 38, GY - 6), (PILE[0], GY - 40), (PILE[0] - 60, GY - 30), (PILE[0] + 55, GY - 36)]
    for k in reversed(range(5)):
        picked = t >= S["pebbles"] + k * TRIP + 0.3
        if not picked:
            x, y = spots[k]; pebble(c, x, y, 34, PEBBLE_COLS[k], rot=0.3 * k)

def bulb(c, x, y, p):
    if p <= 0 or p > 1.4: return
    s = pop(p, 0.25)
    c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(8):
        a = k * math.pi / 4
        c.move_to(70 * math.cos(a), -20 + 70 * math.sin(a)); c.line_to(100 * math.cos(a), -20 + 100 * math.sin(a))
    c.set_source_rgb(1, 0.85, 0.2); c.set_line_width(10); c.stroke()
    c.arc(0, -20, 48, 0, 2 * math.pi); c.set_source_rgb(1, 0.95, 0.4); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.rectangle(-22, 22, 44, 30); c.set_source_rgb(0.65, 0.65, 0.72); c.fill_preserve()
    c.set_source_rgb(*INK); c.stroke()
    c.restore()

# ---------------- characters ----------------
def fly(t, t0, t1, a, b, h=200):
    """crow hop/flight from a=(x,y) to b=(x,y); returns x, feet_y, q"""
    q = clamp((t - t0) / (t1 - t0))
    e = ease_in_out(q)
    return lerp(a[0], b[0], e), lerp(a[1], b[1], e) - h * math.sin(math.pi * q), q

def crow_frame(c, t):
    """draws Little Crow; returns True if she is up on the rim (head inside the glass)"""
    s = S
    if t < LAND0:   # flies in over the hills
        q = clamp((t - 0.4) / (LAND0 - 0.4))
        x = lerp(-150, CX0, ease_in_out(q)); y = lerp(1000, GY, q * q) - 120 * math.sin(math.pi * q)
        crow(c, t, x, y, flap=True, expr="happy", rot=0.15 * (1 - q))
        return False
    if t < s["spot"]:
        q = t - LAND0
        if q < 0.3:
            crow(c, t, CX0, GY, squash=0.5 * (1 - q / 0.3), wing=0.6 * (1 - q / 0.3))
            return False
        pant = math.sin(t * 14)
        expr = "happy" if t < 5.5 else "sad"
        crow(c, t, CX0, GY, beak_open=0.5 + 0.5 * pant, sweat=True, expr=expr, wing=0.15 + 0.1 * pant,
             tilt=0.15 * math.sin(t * 2), squash=0.03 * pant)
        return False
    if t < HOP_UP[0]:
        crow(c, t, CX0, GY, expr="surprised", look=(1, 0.2), wing=0.5 + 0.3 * math.sin(t * 20), jump=30 * abs(math.sin(t * 8)))
        return False
    if t < HOP_UP[1]:
        x, y, q = fly(t, *HOP_UP, (CX0, GY), PERCH, 220)
        crow(c, t, x, y, flap=True, expr="happy", perch=q > 0.7)
        return False
    if t < s["reach"]:   # peek in
        q = clamp((t - 9.35) / 0.3)
        crow(c, t, *PERCH, perch=True, tilt=2.5 * ease_in_out(q), expr="surprised" if q >= 1 else "happy",
             look=(0, 1), wing=0.1)
        return True
    if t < HOP_DN[0]:   # stre-e-etch
        lt = t - s["reach"]
        nk = keys(lt, [(0, 0), (1.3, 1.0), (1.8, 1.0), (2.2, 0.0)])
        tl = keys(lt, [(0, 2.5), (1.3, 2.62), (1.8, 2.62), (2.2, 0.3)])
        shake = 0.03 * math.sin(t * 40) if 0.8 < lt < 1.8 else 0
        expr = "surprised" if lt > 1.75 else "happy"
        crow(c, t, *PERCH, perch=True, neck=nk, tilt=tl + shake, look=(0, 1), expr=expr,
             wing=0.4 + 0.4 * math.sin(t * 25) if lt > 1.0 else 0.1, beak_open=0.4 if lt > 1.75 else 0)
        return lt < 2.0
    if t < HOP_DN[1]:
        x, y, q = fly(t, *HOP_DN, PERCH, (PX - 190, GY), 120)
        crow(c, t, x, y, flap=True, expr="happy", perch=q < 0.3)
        return False
    if t < s["sad"]:   # push! push!
        lt = t - HOP_DN[1]
        k = math.sin(lt * 22)
        x = PX - 190 + 6 * k
        crow(c, t, x, GY, rot=0.22, wing=0.35 + 0.1 * k, tilt=0.6, expr="laugh" if lt < 0.9 else "surprised",
             squash=0.06 * k, beak_open=0.3 if lt > 1.1 else 0)
        return False
    if t < s["think"]:   # sad, sits down
        q = clamp((t - s["sad"]) / 0.4)
        x = lerp(PX - 190, CX0, ease_in_out(q))
        zl = t >= s["zuba"] + 1.0
        crow(c, t, x, GY + 10 * q, expr="sad" if not zl else "surprised", tilt=0.5 * q if not zl else 0.0,
             look=(1, 0) if zl else (0, 1), perch=True, wing=0.0)
        return False
    if t < IDEA:   # hmm...
        lt = t - s["think"]
        look = (-1, 0.7) if lt > 0.8 else (0.5, -1)
        crow(c, t, CX0, GY, think=True, tilt=0.15 * math.sin(t * 3), look=look, expr="happy" if lt < 0.8 else "surprised")
        return False
    if t < s["pebbles"]:
        q = clamp((t - IDEA - 0.2) / 0.5)
        x, y, qq = fly(t, IDEA + 0.2, s["pebbles"], (CX0, GY), (PILE[0] + 95, GY), 120)
        crow(c, t, x, y, facing=-1 if qq < 1 else 1, expr="laugh" if t < IDEA + 0.2 else "happy",
             flap=t > IDEA + 0.2, wing=0.9)
        return False
    if t < s["drink"]:   # pebble trips
        k = min(4, int((t - s["pebbles"]) // TRIP)); lt = t - s["pebbles"] - k * TRIP
        gx = PILE[0] + 95; col = PEBBLE_COLS[k]
        if lt < 0.35:
            pk = math.sin(math.pi * lt / 0.35)
            crow(c, t, gx, GY, tilt=1.7 * pk, beak_open=0.6 * pk, carry=col if lt > 0.25 else None, look=(0, 1))
            return False
        if lt < 1.05:
            x, y, q = fly(t, s["pebbles"] + k * TRIP + 0.35, s["pebbles"] + k * TRIP + 1.05, (gx, GY), PERCH, 260)
            crow(c, t, x, y, flap=True, carry=col, perch=q > 0.7, expr="happy")
            return False
        if lt < 1.5 or k == 4:
            q = clamp((lt - 1.05) / 0.12)
            rel = lt >= 1.2
            tl = 2.3 * ease_in_out(q) if lt < 1.4 or k < 4 else lerp(2.3, 0.2, clamp((lt - 1.4) / 0.25))
            crow(c, t, *PERCH, perch=True, tilt=tl, carry=None if rel else col, beak_open=0.6 if 1.15 < lt < 1.4 else 0,
                 look=(0, 1), expr="happy" if lt < 1.5 else "laugh")
            return True
        x, y, q = fly(t, s["pebbles"] + k * TRIP + 1.5, s["pebbles"] + (k + 1) * TRIP, PERCH, (gx, GY), 200)
        crow(c, t, x, y, flap=True, facing=-1, perch=q < 0.3)
        return False
    if t < s["laugh"]:   # drink!
        lt = t - s["drink"]
        bel = 0.0
        for g in GULPS: bel += 0.33 * ease_in_out(clamp((t - g) / 0.3))
        if t < 34.3:
            tl = keys(lt, [(0, 0.2), (0.6, 2.45)]); nk = 0.0
        elif t < 36.6:
            tl = 2.45; nk = 0.3
        else:
            tl = keys(t, [(36.6, 2.45), (37.0, 0.0)]); nk = 0.0
        gulp = any(g <= t < g + 0.3 for g in GULPS)
        if t >= BURP:
            q = t - BURP
            crow(c, t, *PERCH, perch=True, belly=bel, expr="surprised" if q < 0.5 else "laugh",
                 beak_open=1.0 if q < 0.5 else 0.3, jump=25 * math.sin(math.pi * clamp(q / 0.3)), wing=0.5 if q < 0.5 else 0.2)
            return False
        crow(c, t, *PERCH, perch=True, tilt=tl, neck=nk, belly=bel, beak_open=0.5 if gulp else 0.1,
             look=(0, 1), expr="happy", squash=0.08 if gulp else 0)
        return tl > 1.0
    if t < HOP_OFF[0]:
        bel = 1.0
        crow(c, t, *PERCH, perch=True, belly=bel, expr="laugh", jump=18 * abs(math.sin(t * 7)),
             wing=0.3 + 0.2 * math.sin(t * 14), beak_open=0.5 + 0.3 * math.sin(t * 14))
        return False
    if t < HOP_OFF[1]:
        x, y, q = fly(t, *HOP_OFF, PERCH, (zx(t) - 25, HEAD_TOP), 200)
        crow(c, t, x, y, flap=True, belly=1.0, expr="happy", perch=True, sc=0.85, facing=1 if q < 0.6 else -1)
        return False
    # sits on Zuba's head and dances along with her
    zj, zr = zuba_dance(t)
    x = zx(t) - 10 + 332 * math.sin(zr); y = HEAD_TOP - zj + 332 * (1 - math.cos(zr))
    crow(c, t, x - 15, y, facing=-1, belly=1.0, expr="laugh" if t < S["lesson"] or (t % 2) < 1 else "happy", rot=zr,
         wing=0.5 + 0.5 * math.sin(t * 10), perch=True, sc=0.8, squash=0.08 if t < HOP_OFF[1] + 0.25 else 0)
    return False

HEAD_TOP = FY - 150 - 240 - 92

def zx(t):
    """Zuba steps a little left before the crow hops onto her head"""
    return lerp(ZX, 850, ease_in_out(clamp((t - 40.2) / 0.6)))

def zuba_dance(t):
    if t < S["lesson"]: return 0.0, 0.0
    k = math.sin((t - S["lesson"]) * 2 * math.pi * 1.0)
    return 40 * abs(k), 0.1 * k

def walk(t, speed=2.2):
    k = math.sin(t * speed * 2 * math.pi)
    return dict(lf=(-35 + 30 * k, 150), rf=(35 - 30 * k, 150), jump=abs(k) * 10)

def zuba_frame(c, t):
    s = S
    if t < s["zuba"]: return
    if t < s["zuba"] + 1.0:
        x = lerp(1250, ZX, ease_in_out(clamp(t - s["zuba"])))
        zuba(c, t, x, expr="happy", look=(-1, 0), **walk(t))
        return
    if t < s["think"]:
        lt = t - s["zuba"] - 1.0
        zuba(c, t, ZX, expr="happy", look=(-1, 0.3), lh=(-130, -150 + 25 * math.sin(t * 9)),
             rh=(-30, -120) if lt > 1.2 else None, jump=35 * max(0, math.sin(math.pi * clamp(lt / 0.4))))
        return
    if t < s["pebbles"]:
        zuba(c, t, ZX, expr="surprised" if t > IDEA else "happy", look=(-1, 0.4),
             lh=(-100, -170) if t > IDEA else None, rh=(100, -170) if t > IDEA else None)
        return
    if t < s["drink"]:
        hop = 0; arms = None
        for p in PLOPS:
            if p <= t < p + 0.5:
                hop = 60 * math.sin(math.pi * (t - p) / 0.5); arms = True
        zuba(c, t, ZX, jump=hop, expr="laugh" if arms else "happy", look=(-1, -0.3),
             lh=(-110, -170) if arms else (-60, -20), rh=(110, -170) if arms else (60, -20))
        return
    if t < s["laugh"]:
        q = t - BURP
        if q < 0:
            zuba(c, t, ZX, expr="happy", look=(-1, -0.4), lh=(-120, -150) if t < 34.4 else None,
                 rh=(120, -150) if t < 34.4 else None)
        elif q < 0.6:
            zuba(c, t, ZX, expr="surprised", squash=0.2, look=(-1, -0.5))
        else:
            sh = 6 * math.sin(t * 30)
            zuba(c, t, ZX, expr="laugh", lh=(-110, -40 + sh), rh=(110, -40 + sh))
        return
    if t < s["lesson"]:
        lt = t - s["laugh"]
        sh = 6 * math.sin(t * 30)
        if lt < 2.0:
            zuba(c, t, zx(t), expr="laugh", lh=(-110, -40 + sh), rh=(110, -40 + sh), rot=0.05 * math.sin(t * 8))
        else:   # thumbs up
            zuba(c, t, zx(t), **(walk(t) if 40.2 < t < 40.8 else {}), expr="happy" if t < HOP_OFF[1] else "laugh", look=(-1, -0.3), lh=(-140, -160), rh=(90, 110),
                 squash=0.15 * max(0, 1 - abs(t - HOP_OFF[1] - 0.1) / 0.2))
        return
    k = math.sin((t - s["lesson"]) * 2 * math.pi * 1.0)
    zuba(c, t, zx(t), jump=40 * abs(k), lh=(-120, -170 if k > 0 else 40), rh=(120, 40 if k > 0 else -170),
         rot=0.1 * k, expr="laugh")

# ---------------- frame ----------------
BG = None

def frame(t):
    global BG
    if BG is None: BG = M.make_background()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    sy = 0
    if BURP <= t < BURP + 0.4:
        sy = 14 * (1 - (t - BURP) / 0.4) * math.sin(t * 90)
    c.translate(0, sy)
    c.set_source_surface(BG); c.paint()
    hotness = 1 - clamp((t - S["zuba"]) / 2.0)
    if hotness > 0:
        c.set_source_rgba(1, 0.55, 0.1, 0.12 * hotness); c.paint()
    c.save(); c.translate(-80, -280)
    sc = 1 + 0.25 * hotness + 0.04 * hotness * math.sin(t * 5)
    c.translate(930, 1000); c.scale(sc, sc); c.translate(-930, -1000)
    M.sun(c, t); c.restore()
    heat(c, t)
    pile(c, t)
    pitcher_back(c, t)
    zuba_frame(c, t)
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cc = cairo.Context(sf); cc.translate(0, sy)
    inside = crow_frame(cc, t)
    if inside:
        c.set_source_surface(sf, 0, -sy); c.paint()
        pitcher_front(c, t)
    else:
        pitcher_front(c, t)
        c.set_source_surface(sf, 0, -sy); c.paint()
    bulb(c, CX0 + 60, 1130, t - IDEA)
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
    if t < s["hot"]:
        draw_text(c, "Zuba Stories", W / 2, 260, 140, scale=pop(t - 0.1, 0.5), fill=(255, 200, 40))
        draw_text(c, "The Crow and", W / 2, 450, 110, scale=pop(t - 0.6, 0.4), fill=CROW_COL)
        draw_text(c, "the Pitcher!", W / 2, 585, 125, scale=pop(t - 0.8, 0.4) * (1 + 0.04 * math.sin(t * 12)), fill=WHITE)
        cap("Caw! Caw!", 1.6, s["hot"], y=760, size=90, fill=CROW_COL)
        return
    cap("Phew! So HOT!", s["hot"] + 0.2, 5.6, size=120, fill=HOT_COL)
    cap("I'm SO thirsty!", 5.6, s["spot"], size=110, fill=CROW_COL)
    cap("A pitcher!", s["spot"] + 0.1, 9.6, size=120, fill=CROW_COL)
    cap("Amazi!", 9.65, s["reach"], size=140, fill=WATER_COL)
    cap("(Water!)", 9.85, s["reach"], y=480, size=84)
    cap("Stre-e-e-etch...", s["reach"] + 0.1, 12.35, size=110, fill=CROW_COL)
    cap("Too DEEP!", 12.35, s["push"], size=140, fill=HOT_COL)
    cap("Push! Push!", 14.0, 15.1, size=120, fill=CROW_COL)
    cap("Too HEAVY!", 15.1, s["sad"], size=140, fill=HOT_COL)
    cap("I give up...", s["sad"] + 0.3, s["zuba"] + 0.9, size=110, fill=CROW_COL)
    cap("Don't give up!", s["zuba"] + 1.0, s["think"], size=110, fill=ZUBA_COL)
    cap("Think, little crow!", s["zuba"] + 2.2, s["think"], y=470, size=96, fill=ZUBA_COL)
    cap("Hmm...", s["think"] + 0.1, IDEA, size=130, fill=CROW_COL)
    boom("IDEA!", IDEA, W / 2, 360, 200, 130, (1, 0.9, 0.3), (255, 255, 255), 0.8)
    cap("Pebbles!", IDEA + 0.8, s["pebbles"] + 0.9, size=130, fill=CROW_COL)
    for k, (p, word) in enumerate(zip(PLOPS, ("Rimwe!", "Kabiri!", "Gatatu!", "Kane!", "Gatanu!"))):
        cap(word, p - 0.05, p + 1.4, size=130, fill=SUN_COL)
        boom("PLOP!", p, PX + 230, 980, 100, 70, (0.6, 0.85, 1.0), (255, 255, 255), 0.7)
    cap("Up, up, UP!", PLOPS[2] + 0.2, PLOPS[2] + 1.5, y=470, size=96, fill=WATER_COL)
    cap("Keep going!", PLOPS[3] + 0.2, PLOPS[3] + 1.5, y=470, size=96, fill=ZUBA_COL)
    cap("It worked!", s["drink"], GULPS[0] - 0.1, size=130, fill=ZUBA_COL)
    for g in GULPS:
        cap("GULP!", g, g + 0.6, y=330 + 40 * GULPS.index(g), size=120 + 10 * GULPS.index(g), fill=WATER_COL)
    cap("Ahhh!", 36.65, BURP, size=130, fill=CROW_COL)
    boom("BURP!", BURP, W / 2, 400, 260, 170, (1, 0.75, 0.9), (255, 255, 255), 1.0)
    cap("Ha ha ha!", s["laugh"], 40.3, size=130, fill=ZUBA_COL)
    cap("Oops! Excuse me!", s["laugh"] + 0.4, 40.3, y=470, size=96, fill=CROW_COL)
    cap("Clever crow!", 40.3, s["lesson"], size=120, fill=ZUBA_COL)
    cap("Murakoze, Zuba!", 40.6, s["lesson"], y=470, size=96, fill=CROW_COL)
    if t >= s["lesson"]:
        p = t - s["lesson"]
        draw_text(c, "Don't give up!", W / 2, 280, 110, scale=pop(p, 0.35), fill=(140, 255, 160), sw=14)
        draw_text(c, "Keep trying!", W / 2, 420, 120, scale=pop(p - 0.3, 0.35), fill=(140, 255, 160), sw=14)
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
