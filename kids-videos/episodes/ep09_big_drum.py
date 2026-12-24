"""Zuba Stories Ep 9 - Bakame and the Big Drum (our own Bakame trickster story).
A hot, sleepy day. Bakame hops in with a BIG drum (ingoma): "Dance party?" - "No!"
Lion is too sleepy, Hyena too hot, Kobe too slow. Bakame has an idea: "This is a MAGIC
drum! When it goes BOOM, you MUST dance!" - "Ha! No such thing!". Rimwe, Kabiri, Gatatu...
BOOM! Lion's foot taps, Hyena's tail wiggles, Kobe spins - DANCE PARTY! Bakame stops
drumming... but everyone keeps dancing! "It's not magic - you just LOVE to dance!"
Lesson: try something new - it might be FUN!"""
import math, subprocess, sys, os
import numpy as np
import cairocffi as cairo
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as M
from common import W, H, FPS, INK, clamp, pop, ease_in_out, hare, hyena, lion, tortoise, BAKAME, BAKAME_SCARF
import ep01_last_banana as E1
from ep01_last_banana import zuba, burst, lerp
import ep02_tortoise_hare as E2
import ep03_bakame_hyena as E3

def draw_text(c, txt, cx, cy, size, scale=1.0, alpha=1.0, maxw=1010, **kw):
    """common.draw_text, shrunk to fit the 1080 px width"""
    w = M.text_surface(txt, size, **kw)[1]
    M.draw_text(c, txt, cx, cy, size, scale=scale * min(1.0, maxw / w), alpha=alpha, **kw)

# ---------------- timeline ----------------
S = dict(title=0.0, hot=3.5, bakame=8.0, no=12.5, think=16.5, magic=19.5, count=23.5, boom=26.0,
         party=30.3, stop=37.0, reveal=39.5, lesson=43.0)
TOTAL = 49.0
SETDOWN_T = 9.3                    # Bakame puts the drum down
COUNT_T = (23.6, 24.4, 25.2)       # Rimwe, Kabiri, Gatatu
BOOMS = [26.0, 27.5, 29.0]         # the three first "magic" booms
PARTY_BEAT = 0.5                   # 120 bpm
RESUME_T = 42.8                    # drumming again after the reveal

def booms():
    b = list(BOOMS)
    t = S["party"]
    while t < S["stop"] - 0.01:
        b.append(round(t, 3)); t += PARTY_BEAT
    t = RESUME_T
    while t < TOTAL - 1.0:
        b.append(round(t, 3)); t += PARTY_BEAT
    return b
BOOM_LIST = booms()

def last_boom(t):
    prev = [b for b in BOOM_LIST if b <= t]
    return t - prev[-1] if prev else 99.0

# ---------------- layout ----------------
BACK_FY, BACK_S = 1330, 0.8
FRONT_FY, FRONT_S = 1760, 0.95
LION_X, HY_X = 290, 745
ZUBA_X, KOBE_X, BAK_X = 150, 470, 885
DRUM_X = BAK_X - 10
KOBE_S = 0.82

def scaled(c, x, feet, s):
    c.save(); c.translate(x, feet); c.scale(s, s); c.translate(-x, -feet)

def dancing(t):
    return (S["party"] <= t < S["reveal"] + 0.6) or t >= RESUME_T - 0.3

# ---------------- background ----------------
def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, 1250)
    g.add_color_stop_rgb(0, 0.45, 0.78, 1.0); g.add_color_stop_rgb(1, 1.0, 0.93, 0.75)   # hot hazy sky
    c.set_source(g); c.paint()
    for (x, y, sc) in [(200, 800, 0.7), (560, 720, 0.5)]:
        c.set_source_rgb(1, 1, 1)
        for dx, dy, r in [(-60, 10, 45), (0, -15, 60), (60, 10, 45), (0, 20, 45)]:
            c.arc(x + dx * sc, y + dy * sc, r * sc, 0, 2 * math.pi); c.fill()
    s.flush(); return s

def make_fg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    cols = [(0.62, 0.78, 0.42), (0.56, 0.73, 0.38)]
    for i, x in enumerate(range(-400, W + 200, 420)):
        E2.hill(c, x, x + 760, 930 + (i * 53 % 90), 1230, cols[i % 2], (0.5, 0.66, 0.34))
    for i, x in enumerate(range(-300, W, 650)):
        E2.hill(c, x, x + 1000, 1080 + (i * 71 % 60), 1300, (0.5, 0.74, 0.3) if i % 2 else (0.46, 0.7, 0.28))
    c.set_source_rgb(0.47, 0.73, 0.27); c.rectangle(0, 1280, W, H - 1280); c.fill()
    E2.acacia(c, 110, 1320)
    # dusty dance circle in the front
    c.save(); c.translate(W / 2, 1770); c.scale(580, 125); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.86, 0.72, 0.48); c.fill()
    # bushes
    for bx, by in ((1020, 1320), (540, 1295)):
        for dx, dy, r in ((-50, 0, 50), (10, -28, 60), (70, 0, 45)):
            c.arc(bx + dx, by + dy, r, 0, 2 * math.pi); c.set_source_rgb(0.3, 0.6, 0.2); c.fill()
    # grass tufts
    c.set_source_rgb(0.3, 0.58, 0.18); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for gx in range(30, W, 90):
        for gy in (1370 + (gx * 37 % 60), 1890 + (gx * 13 % 20)):
            for a in (-0.4, 0, 0.4):
                c.move_to(gx, gy); c.line_to(gx + 28 * math.sin(a), gy - 28 * math.cos(a)); c.stroke()
    # flowers
    for i, (fx, fy) in enumerate([(40, 1560), (1040, 1520), (60, 1900), (1020, 1900), (560, 1905)]):
        c.set_source_rgb(*[(1, 0.4, 0.6), (1, 0.9, 0.2), (0.7, 0.5, 1.0)][i % 3])
        for k in range(5):
            a = k * 2 * math.pi / 5; c.arc(fx + 14 * math.cos(a), fy + 14 * math.sin(a), 10, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 0.85, 0.3); c.arc(fx, fy, 8, 0, 2 * math.pi); c.fill()
    s.flush(); return s

def heat_waves(c, t, alpha):
    if alpha <= 0.01: return
    c.set_source_rgba(1, 1, 1, 0.5 * alpha); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k, (x, y) in enumerate([(450, 1150), (620, 1110), (960, 1170)]):
        yy = y - (t * 40 + k * 30) % 60
        c.move_to(x, yy)
        for i in range(1, 9):
            c.line_to(x + 12 * math.sin(i * 1.4 + t * 5), yy - i * 14)
        c.stroke()

# ---------------- props ----------------
DRUM_H = 175
WOOD, WOOD_DARK, SKIN = (0.72, 0.42, 0.2), (0.5, 0.27, 0.12), (0.98, 0.92, 0.78)

def drum(c, x, base, sc=1.0, t=0.0, hit=99.0, rot=0.0):
    """Big wooden ingoma-style drum: wide top with laced cowhide skin, narrower bottom.
    (x, base) = bottom centre. hit = seconds since last BOOM (skin wobbles)."""
    c.save(); c.translate(x, base); c.rotate(rot); c.scale(sc, sc)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    Ht, Rt, Rb = DRUM_H, 105, 74
    sq = 1 + (0.06 * math.exp(-hit * 12) * math.cos(hit * 60) if hit < 0.4 else 0)
    c.scale(1 / sq ** 0.5, sq)
    # body
    c.move_to(-Rt, -Ht); c.curve_to(-Rt - 18, -Ht * 0.55, -Rb - 6, -40, -Rb, 0)
    c.curve_to(-Rb * 0.5, 14, Rb * 0.5, 14, Rb, 0)
    c.curve_to(Rb + 6, -40, Rt + 18, -Ht * 0.55, Rt, -Ht); c.close_path()
    c.set_source_rgb(*WOOD); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    # painted zig-zag band (red / white / black triangles)
    c.save()
    c.move_to(-Rt, -Ht); c.curve_to(-Rt - 18, -Ht * 0.55, -Rb - 6, -40, -Rb, 0)
    c.curve_to(-Rb * 0.5, 14, Rb * 0.5, 14, Rb, 0)
    c.curve_to(Rb + 6, -40, Rt + 18, -Ht * 0.55, Rt, -Ht); c.close_path(); c.clip()
    y0, y1 = -Ht * 0.62, -Ht * 0.38
    c.rectangle(-200, y0, 400, y1 - y0); c.set_source_rgb(0.95, 0.92, 0.85); c.fill()
    for k in range(-6, 7):
        xx = k * 36
        c.move_to(xx - 18, y1); c.line_to(xx, y0); c.line_to(xx + 18, y1); c.close_path()
        c.set_source_rgb(0.85, 0.2, 0.2) if k % 2 else c.set_source_rgb(*INK)
        c.fill()
    c.set_source_rgb(*WOOD_DARK); c.set_line_width(5)
    for yy in (y0, y1):
        c.move_to(-200, yy); c.line_to(200, yy); c.stroke()
    c.restore()
    # lacing cords from the skin down to the band
    c.set_source_rgb(*WOOD_DARK); c.set_line_width(5)
    for k in range(-4, 5):
        xa = k * Rt / 4.6; xb = (k + 0.5) * Rt / 4.9
        c.move_to(xa, -Ht + 4); c.line_to(xb, -Ht * 0.62); c.stroke()
    # skin top
    c.save(); c.translate(0, -Ht); c.scale(Rt + 6, 30); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*SKIN); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    if hit < 0.35:   # skin ripple
        a = 1 - hit / 0.35
        c.save(); c.translate(0, -Ht); c.scale((Rt - 10) * (0.3 + hit * 2), 22 * (0.3 + hit * 2))
        c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.6, 0.45, 0.3, a); c.set_line_width(4); c.stroke()
    c.restore()

def drum_top(x, base, sc):
    return (x, base - DRUM_H * sc)

def stick(c, hx, hy, tx, ty):
    """drum stick from the hand (hx,hy) to the tip (tx,ty)"""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(hx, hy); c.line_to(tx, ty)
    c.set_source_rgb(*INK); c.set_line_width(20); c.stroke_preserve()
    c.set_source_rgb(0.92, 0.75, 0.45); c.set_line_width(10); c.stroke()
    c.arc(tx, ty, 14, 0, 2 * math.pi); c.set_source_rgb(0.95, 0.85, 0.6); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()

def sound_rings(c, x, y, hit, big=1.0):
    if hit > 0.6: return
    for k in range(3):
        ph = hit / 0.6 - k * 0.18
        if ph <= 0: continue
        r = (60 + 380 * ph) * big
        c.save(); c.translate(x, y); c.scale(1, 0.55)
        c.arc(0, 0, r, math.pi * 1.05, math.pi * 1.95); c.restore()
        c.set_source_rgba(1, 1, 1, 0.85 * (1 - ph)); c.set_line_width(10); c.stroke()

def music_note(c, x, y, sc, col, alpha=1.0):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.save(); c.translate(0, 0); c.rotate(-0.4); c.scale(1.35, 1); c.arc(0, 0, 18, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*col, alpha); c.fill_preserve(); c.set_source_rgba(*INK, alpha); c.set_line_width(5); c.stroke()
    c.move_to(20, -6); c.line_to(20, -80); c.curve_to(40, -60, 55, -50, 50, -30)
    c.set_source_rgba(*INK, alpha); c.set_line_width(7); c.stroke()
    c.restore()

def floating_notes(c, t, t0):
    cols = [(1, 0.35, 0.45), (1, 0.85, 0.15), (0.35, 0.65, 1), (0.6, 0.9, 0.3), (0.8, 0.45, 1)]
    for k in range(8):
        ph = ((t - t0) * 0.45 + k / 8) % 1
        x = 80 + (k * 137) % 920 + 40 * math.sin((t - t0) * 2 + k)
        y = 1250 - 600 * ph
        a = math.sin(math.pi * ph)
        music_note(c, x, y, 0.9 + 0.3 * (k % 2), cols[k % 5], a)

def tap_marks(c, x, y, t):
    """little motion lines next to a tapping foot"""
    c.set_source_rgb(*INK); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k, a in enumerate((-0.6, 0, 0.6)):
        d = 28 + 6 * math.sin(t * 30)
        c.move_to(x + d * math.sin(a), y - d * math.cos(a)); c.line_to(x + (d + 22) * math.sin(a), y - (d + 22) * math.cos(a))
        c.stroke()

# ---------------- dance poses ----------------
def biped_dance(t, ph=0.0, arm=120, hip=150, foot=55):
    k = math.sin(2 * math.pi * t + ph)
    return dict(jump=35 * abs(math.sin(2 * math.pi * t + ph)),
                lh=(-arm, -60 - 90 * k), rh=(arm, -60 + 90 * k),
                lf=(-foot - 15 * k, hip), rf=(foot - 15 * k, hip - max(0, 30 * k)))

def hare_dance(t, ph=0.0):
    k = math.sin(2 * math.pi * t + ph)
    return dict(jump=40 * abs(math.sin(2 * math.pi * t + ph)),
                lh=(-95, -40 - 80 * k), rh=(95, -40 + 80 * k),
                lf=(-40 - 12 * k, 120), rf=(40 - 12 * k, 120 - max(0, 26 * k)))

def freeze_pose(kind):
    """silly frozen pose when everyone notices the drum stopped"""
    return dict(lh=(-130, -170), rh=(120, 40)) if kind == 0 else dict(lh=(-110, 30), rh=(130, -170))

# ---------------- characters ----------------
def draw_lion(c, t):
    s = S
    scaled(c, LION_X, BACK_FY, BACK_S)
    hit = last_boom(t)
    if t < s["boom"]:
        talk = s["no"] <= t < s["no"] + 1.3
        laugh = s["magic"] + 2.0 <= t < s["count"]
        if laugh:
            lion(c, t, LION_X, BACK_FY, sit=True, expr="laugh", talk=True, rot=0.03 * math.sin(t * 20))
        else:
            lion(c, t, LION_X, BACK_FY, sit=True, expr="sleep", talk=talk, rot=-0.04,
                 brow="sad" if talk else None)
            if not talk:
                E2.zzz(c, LION_X + 90, BACK_FY - 330, t)
    elif t < s["party"]:
        lt = t - s["boom"]
        if lt < 0.4:   # BOOM wakes him
            lion(c, t, LION_X, BACK_FY, sit=True, expr="surprised", jump=60 * math.sin(math.pi * lt / 0.4),
                 lh=(-110, -120), rh=(110, -120))
        else:
            tapping = (t * 4) % 1 < 0.5
            rf = (125, 10) if tapping else (125, 45)
            lion(c, t, LION_X, BACK_FY, sit=True, expr="surprised" if lt < 1.6 else "laugh", look=(1, 0.6),
                 rf=rf, lh=(-60, 90), rh=(70, 60), talk=lt < 1.6)
            c.restore(); scaled(c, LION_X, BACK_FY, BACK_S)
            tap_marks(c, LION_X + 150, BACK_FY - 40, t)
    elif t < s["stop"] + 1.6 or t >= RESUME_T - 0.3:
        lt = t - s["party"]
        if lt < 0.4:   # jumps up
            lion(c, t, LION_X, BACK_FY, expr="laugh", jump=120 * math.sin(math.pi * lt / 0.4), lh=(-120, -160), rh=(120, -160))
        else:
            d = biped_dance(t, 0.5)
            lion(c, t, LION_X, BACK_FY, expr="laugh", mane_shake=1, rot=0.08 * math.sin(2 * math.pi * t * 0.5), **d)
    elif t < s["reveal"]:   # frozen
        lion(c, t, LION_X, BACK_FY, expr="surprised", look=(1, 0.3), **freeze_pose(0), lf=(-90, 150), rf=(40, 110))
    else:                  # laughs
        k = math.sin(t * 20)
        lion(c, t, LION_X, BACK_FY + 3 * k, expr="laugh", talk=True, lh=(-60, 40), rh=(60, 40), rot=0.04 * k)
    c.restore()

def draw_hyena(c, t):
    s = S
    scaled(c, HY_X, BACK_FY, BACK_S)
    if t < s["boom"]:
        yawn = s["hot"] + 2.3 <= t < s["hot"] + 3.8
        talk = s["no"] + 1.3 <= t < s["no"] + 2.6
        laugh = s["magic"] + 2.0 <= t < s["count"]
        fan = math.sin(t * 14) * 30
        if laugh:
            hyena(c, t, HY_X, BACK_FY, expr="laugh", talk=True, jump=20 * abs(math.sin(t * 9)),
                  lh=(-60, 60), rh=(70, 20), facing=-1)
        elif yawn:
            hyena(c, t, HY_X, BACK_FY, expr="surprised", ears=1.0, lh=(-110, -150), rh=(110, -150), facing=-1)
        else:
            hyena(c, t, HY_X, BACK_FY, expr="sad", brow="sad", ears=1.0, talk=talk, facing=-1,
                  rh=(90, -60 + fan) if not talk else (85, 105),
                  look=(-1, 0) if t > s["bakame"] else (0, 0.5))
            if t < s["bakame"]:
                E3.drops(c, HY_X, BACK_FY - 470, t, n=3, spread=120)
    elif t < s["party"]:
        lt = t - s["boom"]
        if t < BOOMS[1]:
            j = 40 * math.sin(math.pi * clamp(lt / 0.35))
            hyena(c, t, HY_X, BACK_FY, expr="surprised", jump=j, facing=-1, look=(-1, 0))
        else:
            q = t - BOOMS[1]
            w = math.sin(t * 22)
            hyena(c, t, HY_X + 14 * w, BACK_FY, expr="surprised" if q < 1.0 else "laugh", facing=-1,
                  rot=0.1 * w, talk=q < 1.5, lh=(-90, 40), rh=(90, 40), look=(1, 0.5))
    elif t < s["stop"] + 1.6 or t >= RESUME_T - 0.3:
        d = biped_dance(t, 1.6)
        hyena(c, t, HY_X, BACK_FY, expr="laugh", facing=-1 if (t * 2) % 2 < 1 else 1, **d)
    elif t < s["reveal"]:
        hyena(c, t, HY_X, BACK_FY, expr="surprised", facing=-1, **freeze_pose(1), lf=(-40, 110), rf=(80, 150))
    else:
        k = math.sin(t * 22)
        hyena(c, t, HY_X, BACK_FY + 3 * k, expr="laugh", talk=True, facing=-1, lh=(-60, 30), rh=(60, 30))
    c.restore()

def draw_kobe(c, t):
    s = S
    scaled(c, KOBE_X, FRONT_FY, KOBE_S)
    if t < s["boom"]:
        talk = s["no"] + 2.6 <= t < s["no"] + 3.9
        laugh = s["magic"] + 2.0 <= t < s["count"]
        expr = "laugh" if laugh else ("happy" if t > s["think"] else "sleep")
        if s["bakame"] <= t < s["no"]: expr = "surprised" if t < s["bakame"] + 1.3 else "happy"
        tortoise(c, t, KOBE_X, FRONT_FY, expr=expr if not talk else "sleep", talk=talk or laugh,
                 neck=0.35 if t < s["bakame"] or talk else 1.0, look=(1, -0.3))
    elif t < BOOMS[2]:
        tortoise(c, t, KOBE_X, FRONT_FY, expr="surprised", look=(1, -0.3), jump=30 * math.sin(math.pi * clamp(last_boom(t) / 0.35)))
    elif t < s["party"]:   # WHEEE! spins on his shell
        q = t - BOOMS[2]
        c.save(); c.translate(KOBE_X, FRONT_FY - 110); c.rotate(2 * math.pi * 2 * ease_in_out(clamp(q / 1.2)))
        c.translate(-KOBE_X, -(FRONT_FY - 110))
        tortoise(c, t, KOBE_X, FRONT_FY - 30 * math.sin(math.pi * clamp(q / 1.2)), expr="laugh", talk=True, walk=t * 2)
        c.restore()
    elif t < s["stop"] + 1.6 or t >= RESUME_T - 0.3:
        k = math.sin(2 * math.pi * t)
        tortoise(c, t, KOBE_X, FRONT_FY, expr="laugh", walk=t * 2, jump=30 * abs(k),
                 squash=0.15 * k, facing=1 if (t * 2 + 0.5) % 2 < 1 else -1, neck=1.0)
    elif t < s["reveal"]:
        tortoise(c, t, KOBE_X, FRONT_FY, expr="surprised", neck=1.3, look=(1, -0.5))
    else:
        tortoise(c, t, KOBE_X, FRONT_FY + 3 * math.sin(t * 20), expr="laugh", talk=True)
    c.restore()

def draw_zuba(c, t):
    s = S
    c.save(); c.translate(ZUBA_X, FRONT_FY); c.scale(FRONT_S, FRONT_S); c.translate(-ZUBA_X, -E1.FY)
    if t < s["hot"]:
        w = math.sin(t * 2 * math.pi * 2.5) * 40
        zuba(c, t, ZUBA_X, rh=(130 + w, -150), expr="happy")
    elif t < s["bakame"]:
        fan = math.sin(t * 16) * 35
        zuba(c, t, ZUBA_X, rh=(80, -110 + fan), lh=(-80, 100), expr="ouch" if t < s["hot"] + 2.3 else "happy", look=(1, 0))
        E3.drops(c, ZUBA_X - 40, E1.FY - 500, t, n=3, spread=100)
    elif t < s["no"]:
        lt = t - s["bakame"]
        if lt < 1.3:
            zuba(c, t, ZUBA_X, expr="surprised", look=(1, 0), jump=50 * math.sin(math.pi * clamp(lt / 0.4)),
                 lh=(-120, -130), rh=(120, -130))
        else:
            k = math.sin(t * 2 * math.pi * 2)
            zuba(c, t, ZUBA_X, expr="laugh", look=(1, 0), jump=25 * abs(k), lh=(-120, -150), rh=(120, -150 + 20 * k))
    elif t < s["boom"]:
        laugh = s["magic"] + 2.0 <= t < s["count"]
        zuba(c, t, ZUBA_X, expr="happy" if not laugh else "laugh", look=(1, 0) if t < s["think"] else (1, -0.2),
             lh=(-60, 90), rh=(60, 90))
    elif t < s["party"]:
        zuba(c, t, ZUBA_X, expr="laugh", look=(1, -0.4), jump=40 * math.sin(math.pi * clamp(last_boom(t) / 0.4)),
             lh=(-120, -150), rh=(120, -150))
    elif t < s["stop"] + 1.6 or t >= RESUME_T - 0.3:
        zuba(c, t, ZUBA_X, expr="laugh", **biped_dance(t, 3.0, arm=130))
    elif t < s["reveal"]:   # "Wait!" - points at the drum
        zuba(c, t, ZUBA_X, expr="surprised", look=(1, 0), lh=(-70, 80), rh=(190, -40 + 10 * math.sin(t * 14)))
    else:
        k = math.sin(t * 6)
        zuba(c, t, ZUBA_X, expr="laugh", jump=20 * abs(k), lh=(-110, -150), rh=(110, -150), look=(1, 0))
    c.restore()

def draw_bakame(c, t):
    """Bakame (facing left) + the big drum. All in front-row scaled space."""
    s = S
    hit = last_boom(t)
    sc = FRONT_S
    scaled(c, BAK_X, FRONT_FY, sc)
    F = FRONT_FY
    bx = BAK_X
    def bak(**kw):
        hare(c, t, kw.pop("x", bx), kw.pop("feet", F), fur=BAKAME, scarf=BAKAME_SCARF, facing=-1, **kw)
    # hand screen pos (local, before outer scale) for facing -1: x - (sh.x + h.x), y = F - 120 - jump + sh.y + h.y
    def hand(h, jump=0.0, x=bx):
        return (x - h[0], F - 120 - jump - 105 + h[1])
    DTX, DTY = drum_top(DRUM_X, F, 1.0)
    if t < s["hot"]:
        c.restore(); return
    if t < s["bakame"]:
        c.restore(); return
    if t < SETDOWN_T:      # hops in carrying the drum over his head
        p = clamp((t - s["bakame"]) / 1.0)
        x = lerp(W + 260, bx, ease_in_out(p))
        j = 60 * abs(math.sin(p * math.pi * 3)) if p < 1 else 0
        bak(x=x, jump=j, lh=(-55, -170), rh=(55, -170), expr="laugh", ears=0.2)
        drum(c, x, F - 120 - j - 105 - 170 + 40, 0.8, t, rot=0.12 * math.sin(t * 9))
        c.restore(); return
    if t < SETDOWN_T + 0.5:   # puts it down - THUMP
        p = clamp((t - SETDOWN_T) / 0.35)
        bak(lh=(-55, lerp(-170, 40, p)), rh=(55, lerp(-170, 40, p)), expr="happy")
        y0 = F - 120 - 105 - 170 + 40
        drum(c, DRUM_X, lerp(y0, F, ease_in_out(p)), lerp(0.8, 1.0, p), t)
        c.restore(); return
    # ---- drum is on the ground in front of Bakame ----
    pose = dict(lh=(-40, 20), rh=(60, 25))
    expr, talk, jump, ears, look, sticks_up = "happy", False, 0.0, 0.0, (-1, 0), False
    striking = None   # 0..1 progress of the stick coming down
    if t < s["no"]:
        talk = t < s["no"] - 0.2
        expr = "laugh"
        k = math.sin(t * 2 * math.pi * 2)
        jump = 20 * abs(k)
        pose = dict(lh=(-90, -150), rh=(90, -150 + 20 * k))
    elif t < s["think"]:
        q = t - s["no"]
        ears = clamp(q / 1.0) * 0.9
        expr = "surprised" if q < 0.5 else "happy"
        look = (-1, 0.5)
        pose = dict(lh=(-40, 60), rh=(40, 60))
    elif t < s["magic"]:
        q = t - s["think"]
        if q < 1.3:      # hmm... chin tap
            pose = dict(lh=(-30, 50), rh=(55, -40 + 12 * math.sin(t * 16))); look = (-0.5, -1)
        else:
            qq = q - 1.3
            jump = 70 * math.sin(math.pi * clamp(qq / 0.5)); expr = "laugh"
            pose = dict(lh=(-90, -100), rh=(70, -190))
    elif t < s["count"]:
        q = t - s["magic"]
        talk = q < 2.0; expr = "laugh" if q < 2.0 else "happy"
        pose = dict(lh=(-100, -140 + 10 * math.sin(t * 10)), rh=(100, -140 - 10 * math.sin(t * 10)))
        if q > 2.0: pose = dict(lh=(-40, 20), rh=(60, 25)); expr = "happy"; look = (1, -0.3)
    elif t < s["boom"]:   # sticks rise with each count
        n = sum(1 for ct in COUNT_T if t >= ct)
        expr = "happy"; look = (0, 0)
        pose = dict(lh=(-75, -20 - 50 * n), rh=(110, -20 - 50 * n))
        sticks_up = True
    elif t < s["stop"] or t >= RESUME_T:
        hb = hit
        expr = "laugh"
        if hb < 0.15: striking = 1.0
        else: striking = 1.0 - clamp((hb - 0.15) / 0.3)
        if t >= s["party"]: jump = 12 * abs(math.sin(2 * math.pi * t))
        alt = 1 if int(round((t - hb) * 2)) % 2 else 0
        up_l = -170 + 170 * (striking if alt else 0.3 * striking)
        up_r = -170 + 170 * (striking if not alt else 0.3 * striking)
        pose = dict(lh=(-75, min(25, up_l + 25)), rh=(110, min(25, up_r + 25)))
    elif t < s["reveal"]:  # stops, sticks up, sly grin
        expr = "happy"; look = (-1, -0.3)
        pose = dict(lh=(-75, -150), rh=(110, -150))
        sticks_up = True
    else:                  # "It's not magic... you just LOVE to dance!"
        q = t - s["reveal"]
        talk = q < 3.2; expr = "laugh"
        jump = 25 * abs(math.sin(t * 6)) if q > 1.5 else 0
        pose = dict(lh=(-75, -150 + 15 * math.sin(t * 8)), rh=(110, -150 - 15 * math.sin(t * 8)))
        sticks_up = True
    bak(jump=jump, expr=expr, talk=talk, ears=ears, look=look, **pose)
    drum(c, DRUM_X, F, 1.0, t, hit)
    # sticks
    for side, h in (("l", pose["lh"]), ("r", pose["rh"])):
        hx, hy = hand(h, jump)
        if sticks_up or hy < DTY - 60:
            tx, ty = hx - (25 if side == "l" else -10), hy - 95
            if not sticks_up:
                tx, ty = hx + (40 if side == "l" else -40), hy + 80
        else:
            tx, ty = DTX + (-35 if side == "r" else 35), DTY - 4
        if not sticks_up and hy < DTY - 60:   # mid-swing: pointing down at the drum
            ang = math.atan2(DTY - hy, (DTX + (-35 if side == "r" else 35)) - hx)
            tx, ty = hx + 95 * math.cos(ang), hy + 95 * math.sin(ang)
        stick(c, hx, hy, tx, ty)
    if hit < 0.6 and (s["boom"] <= t < s["stop"] + 0.3 or t >= RESUME_T):
        sound_rings(c, DTX, DTY - 40, hit, 1.0 if t < s["party"] else 0.6)
    c.restore()

def bulb_layer(c, t):
    q = t - (S["think"] + 1.3)
    if 0 <= q < S["magic"] - S["think"] - 1.3:
        E3.bulb(c, BAK_X + 70, FRONT_FY - 640, pop(q, 0.35) * 0.8)

def characters(c, t):
    draw_lion(c, t)
    draw_hyena(c, t)
    draw_zuba(c, t)
    draw_kobe(c, t)
    draw_bakame(c, t)
    bulb_layer(c, t)

# ---------------- text ----------------
ZUBA_COL = (255, 210, 40)
BAK_COL = (255, 215, 170)
HY_COL = (255, 150, 110)
LION_COL = (255, 190, 80)
KOBE_COL = (170, 255, 150)
WHITE = (255, 255, 255)

def text_layer(c, t):
    def cap(txt, start, end, y=330, size=100, fill=WHITE):
        if start <= t < end:
            draw_text(c, txt, W / 2, y, size, scale=pop(t - start, 0.35), fill=fill)
    s = S
    if t < s["hot"]:
        draw_text(c, "Zuba Stories", W / 2, 250, 140, scale=pop(t - 0.1, 0.5), fill=(255, 200, 40))
        draw_text(c, "Bakame and the", W / 2, 440, 100, scale=pop(t - 0.6, 0.4), fill=BAK_COL)
        draw_text(c, "BIG Drum!", W / 2, 580, 130, scale=pop(t - 0.8, 0.4) * (1 + 0.05 * math.sin(t * 12)), fill=(255, 120, 120))
        return
    h = s["hot"]
    cap("Such a HOT day...", h + 0.1, h + 2.3, size=104, fill=WHITE)
    cap("Yaaawn!", h + 2.3, s["bakame"], size=130, fill=HY_COL)
    b = s["bakame"]
    if SETDOWN_T <= t < SETDOWN_T + 0.7:
        p = t - SETDOWN_T
        burst(c, DRUM_X, 1450, 120 * pop(p, 0.2), (1, 0.85, 0.3))
        draw_text(c, "THUMP!", DRUM_X, 1450, 70, scale=pop(p, 0.2), sw=10)
    cap("Look! A BIG drum!", b + 1.4, s["no"], size=100, fill=BAK_COL)
    cap("Ingoma!", b + 1.7, b + 3.0, y=470, size=100, fill=(255, 240, 140))
    cap("Dance party?", b + 3.0, s["no"], y=470, size=100, fill=BAK_COL)
    n = s["no"]
    cap("No! Too sleepy...", n + 0.05, n + 1.3, size=100, fill=LION_COL)
    cap("No! Too hot...", n + 1.3, n + 2.6, size=100, fill=HY_COL)
    cap("No! Too slow...", n + 2.6, n + 3.9, size=100, fill=KOBE_COL)
    th = s["think"]
    cap("Hmm...", th + 0.1, th + 1.3, size=130, fill=BAK_COL)
    cap("I have an idea!", th + 1.3, s["magic"], size=104, fill=BAK_COL)
    m = s["magic"]
    cap("This is a MAGIC drum!", m + 0.05, m + 2.0, size=96, fill=BAK_COL)
    cap("When it goes BOOM...", m + 0.6, m + 2.0, y=460, size=84, fill=WHITE)
    cap("you MUST dance!", m + 1.1, m + 2.0, y=570, size=84, fill=WHITE)
    cap("Ha! No such thing!", m + 2.0, s["count"], size=100, fill=HY_COL)
    for i, (ct, word) in enumerate(zip(COUNT_T, ("Rimwe...", "Kabiri...", "Gatatu..."))):
        cap(word, ct, ct + 0.8, y=330 + 0 * i, size=130, fill=(255, 240, 140))
    for i, bt in enumerate(BOOMS):
        if bt <= t < bt + 0.7:
            p = t - bt
            burst(c, W / 2, 360, (260 - 40 * i) * pop(p, 0.2), (1, 0.55 + 0.1 * i, 0.3))
            draw_text(c, "BOOM!", W / 2, 360, 150 - 15 * i, scale=pop(p, 0.2), sw=14)
    cap("Hey! My foot!", BOOMS[0] + 0.7, BOOMS[1], size=100, fill=LION_COL)
    cap("My tail is dancing!", BOOMS[1] + 0.7, BOOMS[2], size=96, fill=HY_COL)
    cap("WHEEEE!", BOOMS[2] + 0.7, s["party"], size=140, fill=KOBE_COL)
    p_ = s["party"]
    cap("DANCE PARTY!", p_ + 0.05, p_ + 2.4, size=130, fill=(255, 120, 200))
    cap("Wiggle wiggle!", p_ + 2.4, p_ + 4.5, size=110, fill=ZUBA_COL)
    cap("Shake shake!", p_ + 4.5, s["stop"], size=110, fill=(140, 220, 255))
    st = s["stop"]
    cap("Wait...", st + 0.1, st + 1.2, size=120, fill=ZUBA_COL)
    cap("the drum STOPPED!", st + 0.6, s["reveal"], y=460, size=100, fill=ZUBA_COL)
    cap("Huh?!", st + 1.6, s["reveal"], y=600, size=110, fill=HY_COL)
    r = s["reveal"]
    cap("It's not magic...", r + 0.05, r + 1.5, size=104, fill=BAK_COL)
    cap("You just LOVE", r + 1.5, s["lesson"], size=110, fill=BAK_COL)
    cap("to dance!", r + 1.65, s["lesson"], y=460, size=110, fill=BAK_COL)
    cap("HA HA HA!", r + 2.4, RESUME_T, y=600, size=100, fill=(255, 240, 140))
    if t >= s["lesson"]:
        p = t - s["lesson"]
        draw_text(c, "Try something new...", W / 2, 280, 96, scale=pop(p, 0.35), fill=(140, 255, 160), sw=14)
        draw_text(c, "it might be FUN!", W / 2, 420, 116, scale=pop(p - 0.3, 0.35), fill=(140, 255, 160), sw=14)
        draw_text(c, "Subscribe for more", W / 2, 580, 74, scale=pop(p - 2.2, 0.35))
        draw_text(c, "Zuba Stories!", W / 2, 690, 88, scale=pop(p - 2.4, 0.35), fill=(255, 200, 40))

# ---------------- frame ----------------
BG = FG = None
def frame(t):
    global BG, FG
    if BG is None: BG, FG = make_bg(), make_fg()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    hit = last_boom(t)
    shake = 0.0
    if hit < 0.25 and t >= S["boom"]:
        shake = (14 if t < S["party"] else 5) * math.exp(-hit * 14) * math.sin(hit * 90)
    c.save(); c.translate(shake, -abs(shake) * 0.5)
    c.set_source_surface(BG); c.paint()
    if dancing(t):   # party glow in the sky
        a = 0.18 + 0.1 * math.sin(2 * math.pi * t * 2)
        g = cairo.RadialGradient(W / 2, 1100, 50, W / 2, 1100, 900)
        g.add_color_stop_rgba(0, 1, 0.5, 0.8, a); g.add_color_stop_rgba(1, 1, 0.5, 0.8, 0)
        c.set_source(g); c.paint()
    c.save(); c.translate(880, 720); c.scale(0.75, 0.75); c.translate(-930, -1000); M.sun(c, t); c.restore()
    c.set_source_surface(FG); c.paint()
    heat_waves(c, t, 1.0 if t < S["bakame"] else 1 - clamp((t - S["bakame"]) / 1.0))
    if dancing(t):
        floating_notes(c, t, S["party"])
    characters(c, t)
    c.restore()
    if t >= S["party"] and dancing(t):
        E2.confetti(c, t, S["party"])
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
