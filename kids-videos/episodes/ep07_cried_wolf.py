"""Zuba Stories Ep 7 - The Boy Who Cried Wolf (Aesop's fable, told in our own words on Rwandan hills).
Kami looks after his three goats. Bored, he shouts "WOLF! WOLF!" - Zuba and Pip rush in: just a joke!
Kobe arrives late ("Am I late?"). Kami tricks them AGAIN. Then a REAL (silly) wolf tiptoes in.
"WOLF! HELP!" - "Ha ha, not again, Kami!" Nobody comes. The wolf chases the goats round and round
until Big Goat headbutts him - BONK - and he flies away; but the goats run off and hide.
Kami is sad: "Nobody believed me..." His friends come, Kami says sorry and promises to tell the truth.
Together they find the goats: Rimwe, Kabiri, Gatatu! Kobe: "Am I late?" Lesson: always tell the truth."""
import math, subprocess, sys, os
import numpy as np
import cairocffi as cairo
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as M
from common import W, H, FPS, INK, clamp, pop, ease_in_out, hare, tortoise, kami, wolf, goat
from ep01_last_banana import zuba, burst, lerp, star
import ep02_tortoise_hare as E2
import ep03_bakame_hyena as E3

def draw_text(c, txt, cx, cy, size, scale=1.0, alpha=1.0, maxw=1010, **kw):
    """common.draw_text, shrunk to fit the 1080 px width"""
    w = M.text_surface(txt, size, **kw)[1]
    M.draw_text(c, txt, cx, cy, size, scale=scale * min(1.0, maxw / w), alpha=alpha, **kw)

# ---------------- timeline ----------------
TOTAL = 53.5
INTRO_T = 3.5
BORED_T = 8.0
IDEA_T = 9.2
CRY1_T = 10.0
RUSH1_T = 12.0
LOOK1_T = 14.3
JOKE1_T = 16.3
GRUMP1_T = 18.0
LEAVE1_T = 19.3
KOBE_T = 19.8        # Kobe plods in late
KOBE_OUT_T = 22.4
CRY2_T = 23.0
RUSH2_T = 24.3
JOKE2_T = 25.3
LEAVE2_T = 26.8
WOLF_T = 28.0        # the real wolf tiptoes in
SEE_T = 31.0
CRY3_T = 32.5
NOPE_T = 33.4
CHASE_T = 35.0
BACK_T = 36.7
BUTT_T = 38.0
SAD_T = 39.3
FRIENDS_T = 42.0
SORRY_T = 43.6
FIND_T = 45.6
COUNT_T = (45.8, 46.6, 47.4)
KOBE2_T = 46.0
LESSON_T = 49.0

FY = 1530
KX = 480                       # Kami's spot
ZX, PX = 740, 950              # Zuba / Pip spots
ZX_END, PX_END = 700, 900
GOATS = [  # (x, y, kind, scale, kid)
    (230, 1700, 0, 1.15, False),
    (420, 1785, 1, 1.0, False),
    (120, 1860, 2, 0.8, True),
]

# ---------------- background ----------------
def hut(c, x, base, s=1.0):
    c.save(); c.translate(x, base); c.scale(s, s)
    c.rectangle(-60, -80, 120, 80); c.set_source_rgb(0.85, 0.6, 0.38); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.rectangle(-16, -50, 32, 50); c.set_source_rgb(0.45, 0.28, 0.15); c.fill()
    c.move_to(-85, -70); c.line_to(0, -150); c.line_to(85, -70); c.close_path()
    c.set_source_rgb(0.9, 0.75, 0.35); c.fill_preserve(); c.set_source_rgb(*INK); c.stroke()
    c.restore()

def make_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, 1400)
    g.add_color_stop_rgb(0, 0.42, 0.76, 1.0); g.add_color_stop_rgb(1, 0.85, 0.95, 1.0)
    c.set_source(g); c.paint()
    for (x, y, sc) in [(560, 900, 0.8), (150, 760, 0.6), (640, 620, 0.5)]:
        c.set_source_rgb(1, 1, 1)
        for dx, dy, r in [(-60, 10, 45), (0, -15, 60), (60, 10, 45), (0, 20, 45)]:
            c.arc(x + dx * sc, y + dy * sc, r * sc, 0, 2 * math.pi); c.fill()
    s.flush(); return s

def make_fg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    cols = [(0.52, 0.78, 0.48), (0.45, 0.72, 0.42)]
    for i, x in enumerate(range(-400, W + 200, 420)):
        E2.hill(c, x, x + 760, 1040 + (i * 53 % 90), 1400, cols[i % 2], (0.4, 0.64, 0.36))
    hut(c, 640, 1175, 0.55); hut(c, 725, 1190, 0.45)
    for i, x in enumerate(range(-300, W, 650)):
        E2.hill(c, x, x + 1000, 1250 + (i * 71 % 60), 1470, (0.42, 0.74, 0.33) if i % 2 else (0.38, 0.69, 0.3))
    g = cairo.LinearGradient(0, 1440, 0, H)
    g.add_color_stop_rgb(0, 0.55, 0.8, 0.35); g.add_color_stop_rgb(1, 0.45, 0.72, 0.28)
    c.set_source(g); c.rectangle(0, 1440, W, H - 1440); c.fill()
    # small acacia on the right
    c.save(); c.translate(980, 1470); c.scale(0.8, 0.8); c.translate(-980, -1470); E2.acacia(c, 980, 1470); c.restore()
    # bush on the left (the wolf hides behind it)
    for dx, dy, r, col in ((-30, 0, 85, (0.27, 0.55, 0.2)), (70, -40, 90, (0.3, 0.6, 0.22)), (150, 0, 70, (0.27, 0.55, 0.2))):
        c.arc(dx, 1480 + dy, r, 0, 2 * math.pi); c.set_source_rgb(*col); c.fill()
    c.set_source_rgb(0.32, 0.58, 0.2); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for gx in range(30, W, 90):
        gy = 1600 + (gx * 37 % 260)
        for a in (-0.4, 0, 0.4):
            c.move_to(gx, gy); c.line_to(gx + 30 * math.sin(a), gy - 34 * math.cos(a)); c.stroke()
    for i, (fx, fy) in enumerate([(990, 1640), (560, 1880), (780, 1690), (640, 1600), (960, 1850)]):
        c.set_source_rgb(*[(1, 0.4, 0.6), (1, 0.9, 0.2), (0.7, 0.5, 1.0)][i % 3])
        for k in range(5):
            a = k * 2 * math.pi / 5; c.arc(fx + 14 * math.cos(a), fy + 14 * math.sin(a), 10, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 0.85, 0.3); c.arc(fx, fy, 8, 0, 2 * math.pi); c.fill()
    s.flush(); return s

# ---------------- helpers ----------------
def run(t, speed=9.0, amp=1.0):
    return E2.run_legs(t, speed, amp)

def walk(t, speed=10.0):
    k = math.sin(t * speed)
    return dict(lf=(-40 + 35 * k, 150), rf=(40 - 35 * k, 150), lh=(-90 - 20 * k, 100), rh=(90 + 20 * k, 100))

def shadow(c, x, y, w=60):
    c.save(); c.translate(x, y + 8); c.scale(w, 12); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(0, 0, 0, 0.15); c.fill()

def stars_ring(c, t, x, y, rx=110):
    for k in range(4):
        a = t * 4 + k * math.pi / 2
        star(c, x + rx * math.cos(a), y + 28 * math.sin(a), 24)

def stick_on_ground(c, x, y):
    c.move_to(x - 150, y); c.line_to(x + 150, y - 12)
    c.set_source_rgb(*INK); c.set_line_width(20); c.stroke_preserve()
    c.set_source_rgb(0.62, 0.42, 0.2); c.set_line_width(11); c.stroke()

CUP = dict(lh=(-118, -95), rh=(118, -95))       # hands cupped round the mouth (shouting)
CROSS = dict(lh=(55, 45), rh=(-55, 45))       # arms crossed (grumpy)
BELLY = dict(lh=(-30, 70), rh=(30, 70))       # holding belly laughing

# ---------------- characters ----------------
def kami_layer(c, t):
    if t < BORED_T:
        if t < INTRO_T:
            w = math.sin(t * 2 * math.pi * 2.2) * 40
            kami(c, t, KX, lh=(-150 - w * 0.3, -170 + w), stick=True, expr="happy")
        else:
            kami(c, t, KX, stick=True, expr="happy", look=(-1, 0.6), lh=(-90, 100))
        return
    if t < CRY1_T:
        lt = t - BORED_T
        if t < IDEA_T:   # leaning on the stick, yawning
            kami(c, t, KX, stick=True, expr="surprised" if (lt % 1.2) > 0.4 else "happy", rot=-0.06,
                 lh=(-40, -40), squash=0.05 * math.sin(lt * 3))
        else:
            kami(c, t, KX, stick=True, expr="laugh", lh=(-30, -90), jump=8 * abs(math.sin(t * 9)))
            E3.bulb(c, KX - 40, FY - 150 - 240 - 230, pop(t - IDEA_T, 0.4))
        return
    if t < RUSH1_T:
        j = 25 * abs(math.sin((t - CRY1_T) * 6))
        kami(c, t, KX, expr="surprised", jump=j, **CUP)
        return
    if t < JOKE1_T:
        kami(c, t, KX, expr="happy", look=(1, 0), rh=(70, -10), lh=(-90, 100))
        return
    if t < CRY2_T:
        if t < LEAVE1_T:   # rolls with laughter
            kami(c, t, KX, expr="laugh", rot=0.08 * math.sin(t * 10), jump=12 * abs(math.sin(t * 8)), **BELLY)
        else:
            kami(c, t, KX, expr="laugh", rot=0.05 * math.sin(t * 8), **BELLY, look=(1, 0))
        return
    if t < RUSH2_T:
        kami(c, t, KX, expr="surprised", jump=25 * abs(math.sin((t - CRY2_T) * 6)), **CUP)
        return
    if t < WOLF_T:
        kami(c, t, KX, expr="laugh", rot=0.08 * math.sin(t * 10), jump=12 * abs(math.sin(t * 8)), **BELLY)
        return
    if t < SEE_T:   # still giggling, doesn't see the wolf
        kami(c, t, KX, expr="laugh", look=(1, 0), **BELLY, rot=0.03 * math.sin(t * 6))
        return
    if t < CRY3_T:
        p = t - SEE_T
        j = 90 * math.sin(math.pi * clamp(p / 0.5)) if p < 0.5 else 0
        kami(c, t, KX, expr="surprised", look=(-1, 0), jump=j, lh=(-110, -150), rh=(110, -150))
        return
    if t < CHASE_T:
        kami(c, t, KX, expr="surprised", jump=30 * abs(math.sin((t - CRY3_T) * 7)), **CUP, look=(1, 0))
        return
    if t < SAD_T:
        # watching the chase, hands on head, hopping
        bt = t - BUTT_T
        if 0 <= bt < 1.2:
            kami(c, t, KX, expr="surprised", look=(1, -1), lh=(-100, -170), rh=(100, -170))
        else:
            lookx = 1 if t < BACK_T else -1
            kami(c, t, KX, expr="surprised", look=(lookx, 0.3), lh=(-70, -150), rh=(70, -150),
                 jump=15 * abs(math.sin(t * 9)))
        return
    if t < FIND_T:
        if t < SORRY_T:
            kami(c, t, KX, expr="sad", tear=True, look=(0, 0), lh=(-60, 80), rh=(60, 80), rot=0.03 * math.sin(t * 2))
        else:
            kami(c, t, KX, expr="sad", look=(1, 0), lh=(-40, -20), rh=(40, -20))
        return
    if t < LESSON_T:
        kami(c, t, KX, expr="laugh", lh=(-120, -160), rh=(120, -160), jump=30 * abs(math.sin(t * 5)), look=(-1, 0))
        return
    kami(c, t, KX, expr="laugh", lh=(-120, -160 + 20 * math.sin(t * 8)), rh=(120, -160 - 20 * math.sin(t * 8)),
         jump=20 * abs(math.sin(t * 6)))

def zuba_layer(c, t):
    if RUSH1_T <= t < KOBE_T:
        if t < LOOK1_T:
            p = clamp((t - RUSH1_T) / 1.6)
            x = lerp(1300, ZX, ease_in_out(p))
            if p < 1: zuba(c, t, x, expr="surprised", look=(-1, 0), jump=12 * abs(math.sin(t * 15)), **run(t, 10))
            else: zuba(c, t, x, expr="surprised", look=(-1, 0), lh=(-110, -60), rh=(110, -60))
        elif t < JOKE1_T:
            lk = -1 if math.sin((t - LOOK1_T) * 3.2) > 0 else 1
            zuba(c, t, ZX, expr="surprised", look=(lk, 0), rh=(60, -60), lh=(-100, 60))
        elif t < GRUMP1_T:
            zuba(c, t, ZX, expr="surprised", look=(-1, 0))
        elif t < LEAVE1_T:
            zuba(c, t, ZX, expr="ouch", **CROSS)
        else:
            p = clamp((t - LEAVE1_T) / 0.9)
            zuba(c, t, lerp(ZX, 1300, ease_in_out(p)), expr="ouch", **walk(t, 12))
        return
    if RUSH2_T <= t < WOLF_T:
        if t < JOKE2_T:
            p = clamp((t - RUSH2_T) / 0.8)
            x = lerp(1300, ZX, ease_in_out(p))
            if p < 1: zuba(c, t, x, expr="surprised", look=(-1, 0), jump=12 * abs(math.sin(t * 15)), **run(t, 11))
            else: zuba(c, t, x, expr="surprised", look=(-1, 0), lh=(-110, -60), rh=(110, -60))
        elif t < LEAVE2_T:
            zuba(c, t, ZX, expr="ouch", **CROSS)
        else:
            p = clamp((t - LEAVE2_T) / 0.9)
            zuba(c, t, lerp(ZX, 1300, ease_in_out(p)), expr="ouch", **walk(t, 12))
        return
    if NOPE_T <= t < CHASE_T:   # peeks in from the right, does not believe him
        p = clamp((t - NOPE_T) / 0.4) - clamp((t - (CHASE_T - 0.4)) / 0.4)
        zuba(c, t, lerp(1250, 930, ease_in_out(p)), expr="laugh", **CROSS, rot=-0.15)
        return
    if t >= FRIENDS_T:
        p = clamp((t - FRIENDS_T) / 1.0)
        x = lerp(1300, ZX_END, ease_in_out(p))
        if p < 1:
            zuba(c, t, x, expr="surprised", look=(-1, 0), jump=12 * abs(math.sin(t * 15)), **run(t, 10))
        elif t < FIND_T:
            zuba(c, t, x, expr="surprised", look=(-1, 0.3), lh=(-110, 30), rh=(90, 100))
        elif t < LESSON_T:
            zuba(c, t, x, expr="laugh", look=(-1, 0), lh=(-110, -150), rh=(110, -150), jump=20 * abs(math.sin(t * 6 + 1)))
        else:
            zuba(c, t, x, expr="laugh", lh=(-120, -150), rh=(120, -150), jump=20 * abs(math.sin(t * 6 + 1)))

def pip_layer(c, t):
    if RUSH1_T + 0.3 <= t < KOBE_T:
        if t < LOOK1_T + 0.3:
            p = clamp((t - RUSH1_T - 0.3) / 1.6)
            x = lerp(1350, PX, ease_in_out(p))
            if p < 1: hare(c, t, x, FY, facing=-1, jump=35 * abs(math.sin(t * 9)), expr="surprised", look=(1, 0), **run(t, 11))
            else: hare(c, t, x, FY, facing=-1, expr="surprised", look=(1, 0))
        elif t < JOKE1_T:
            lk = 1 if math.sin((t - LOOK1_T) * 3.2 + 1) > 0 else -1
            hare(c, t, PX, FY, facing=-1, expr="surprised", look=(lk, -0.3), rh=(100, -40))
        elif t < GRUMP1_T:
            hare(c, t, PX, FY, facing=-1, expr="surprised", look=(1, 0), ears=0.5)
        elif t < LEAVE1_T:
            hare(c, t, PX, FY, facing=-1, expr="happy", ears=1, lh=(55, 40), rh=(-55, 40), look=(1, 0))
        else:
            p = clamp((t - LEAVE1_T - 0.2) / 0.9)
            hare(c, t, lerp(PX, 1350, ease_in_out(p)), FY, facing=1, expr="happy", ears=1, jump=20 * abs(math.sin(t * 9)))
        return
    if RUSH2_T + 0.15 <= t < WOLF_T:
        if t < JOKE2_T:
            p = clamp((t - RUSH2_T - 0.15) / 0.8)
            x = lerp(1350, PX, ease_in_out(p))
            if p < 1: hare(c, t, x, FY, facing=-1, jump=35 * abs(math.sin(t * 9)), expr="surprised", look=(1, 0), **run(t, 11))
            else: hare(c, t, x, FY, facing=-1, expr="surprised", look=(1, 0))
        elif t < LEAVE2_T:
            hare(c, t, PX, FY, facing=-1, expr="happy", ears=1, lh=(55, 40), rh=(-55, 40), look=(1, 0))
        else:
            p = clamp((t - LEAVE2_T - 0.2) / 0.9)
            hare(c, t, lerp(PX, 1350, ease_in_out(p)), FY, facing=1, expr="happy", ears=1, jump=20 * abs(math.sin(t * 9)))
        return
    if NOPE_T + 0.15 <= t < CHASE_T:
        p = clamp((t - NOPE_T - 0.15) / 0.4) - clamp((t - (CHASE_T - 0.4)) / 0.4)
        hare(c, t, lerp(1300, 1060, ease_in_out(p)), FY, facing=-1, expr="laugh", lh=(55, 40), rh=(-55, 40), talk=True)
        return
    if t >= FRIENDS_T + 0.3:
        p = clamp((t - FRIENDS_T - 0.3) / 1.0)
        x = lerp(1350, PX_END, ease_in_out(p))
        if p < 1:
            hare(c, t, x, FY, facing=-1, jump=35 * abs(math.sin(t * 9)), expr="surprised", look=(1, 0), **run(t, 11))
        elif t < FIND_T:
            hare(c, t, x, FY, facing=-1, expr="happy", look=(1, 0.3), ears=0.4)
        else:
            hare(c, t, x, FY, facing=-1, expr="laugh", lh=(-80, -150), rh=(80, -150), jump=25 * abs(math.sin(t * 6 + 2)))

def kobe_layer(c, t):
    KY = 1800
    if KOBE_T <= t < CRY2_T:
        if t < KOBE_OUT_T:
            p = clamp((t - KOBE_T) / 1.6)
            x = lerp(1350, 880, p)
            tortoise(c, t, x, KY, facing=-1, walk=t * 1.8 if p < 1 else None, expr="happy" if p < 1 else "surprised",
                     look=(1, -0.3), talk=p >= 1)
        else:
            p = clamp((t - KOBE_OUT_T) / 0.6)
            tortoise(c, t, lerp(880, 1350, p), KY, facing=1, walk=t * 2.5, expr="happy")
        return
    if t >= KOBE2_T:
        p = clamp((t - KOBE2_T) / 1.8)
        x = lerp(1350, 890, p)
        tortoise(c, t, x, KY, facing=-1, walk=t * 1.8 if p < 1 else None, expr="happy" if p < 1 else "laugh",
                 look=(1, -0.3), talk=p >= 1 and t < LESSON_T + 1)

# --- wolf + goats ---
def wolf_state(t):
    """returns dict(x, feet, facing, ...) for the wolf, or None"""
    if t < WOLF_T or t >= SAD_T: return None
    if t < SEE_T:   # tiptoe in from behind the bush
        p = clamp((t - WOLF_T) / 2.4)
        k = math.sin((t - WOLF_T) * 6)
        return dict(x=lerp(-200, 170, p), facing=1, expr="sneaky", brow="angry",
                    lf=(-40 + 40 * k, 150 - 30 * max(0, k)), rf=(40 - 40 * k, 150 - 30 * max(0, -k)),
                    lh=(70, -40), rh=(110, -60), jump=10 * abs(k))
    if t < CHASE_T:
        p = t - SEE_T
        wave = 40 * math.sin(t * 14)
        if t < CRY3_T:
            return dict(x=170, facing=1, expr="happy", rh=(90 + wave * 0.3, -170 + wave), look=(1, 0))
        return dict(x=170, facing=1, expr="sneaky", brow="angry", lh=(70, -40), rh=(110, -60), look=(1, 0),
                    rot=0.04 * math.sin(t * 5))
    if t < BACK_T:
        p = clamp((t - CHASE_T - 0.2) / 1.3)
        return dict(x=lerp(170, 1400, ease_in_out(p) if p < 1 else 1), facing=1, expr="laugh",
                    jump=20 * abs(math.sin(t * 12)), **run(t, 12))
    if t < BUTT_T + 0.2:
        p = clamp((t - BACK_T - 0.3) / 1.0)
        return dict(x=lerp(1400, 820, p), facing=-1, expr="laugh", jump=20 * abs(math.sin(t * 12)), **run(t, 12))
    # BONK! flies away up and right, spinning
    p = clamp((t - BUTT_T - 0.2) / 1.0)
    return dict(x=lerp(820, 1350, p), jump=900 * p - 300 * p * p + 200 * math.sin(math.pi * p) * 0, facing=-1,
                expr="dizzy", rot=p * 9, lh=(-120, -60), rh=(120, -60), lf=(-90, 120), rf=(90, 120))

def goat_state(i, t):
    """(x, y, facing, kwargs) or None"""
    gx, gy, kind, sc, kid = GOATS[i]
    base = dict(kind=kind, sc=sc, kid=kid)
    if t < WOLF_T:
        graze = math.sin(t * 1.3 + i * 2) > -0.2
        bleat = (INTRO_T + 1.0 + i * 0.6 <= t < INTRO_T + 1.5 + i * 0.6) or (BORED_T + 0.5 <= t < BORED_T + 0.9 and i == 1)
        return (gx, gy, 1, dict(base, head_down=0.0 if bleat else (0.9 if graze else 0.2), chew=not bleat, bleat=bleat))
    if t < CHASE_T:
        p = t - WOLF_T
        scared = t > WOLF_T + 1.4
        trem = 3 * math.sin(t * 60) if scared else 0
        return (gx + trem, gy, -1 if scared else 1,
                dict(base, expr="scared" if scared else "happy", head_down=0.0 if scared else 0.8, chew=not scared,
                     look=(1, 0)))
    if t < BACK_T:   # run off to the right
        p = clamp((t - CHASE_T - i * 0.08) / 1.2)
        return (lerp(gx, 1350, ease_in_out(p) ** 0.8), gy, 1,
                dict(base, run=True, expr="scared", bleat=True, jump=18 * abs(math.sin(t * 14 + i))))
    if t < BUTT_T:   # run back to the left
        p = clamp((t - BACK_T - i * 0.1) / 1.2)
        tx = 640 if i == 0 else (300 - i * 80)
        return (lerp(1350, tx, p), gy, -1, dict(base, run=True, expr="scared", bleat=True, jump=18 * abs(math.sin(t * 14 + i))))
    if i == 0:   # Big Goat turns and headbutts the wolf
        bt = t - BUTT_T
        if bt < 0.15:
            return (640, gy, 1, dict(base, expr="angry", head_down=1.0))
        if bt < 0.3:
            return (lerp(640, 720, (bt - 0.15) / 0.15), gy, 1, dict(base, expr="angry", head_down=1.0, squash=-0.1))
        if bt < 0.9:
            return (720, gy, 1, dict(base, expr="laugh", head_down=0.0, bleat=True))
        p = clamp((bt - 0.9) / 0.6)
        return (lerp(720, -250, p), gy, -1, dict(base, run=True, expr="scared", jump=18 * abs(math.sin(t * 14))))
    p = clamp((t - BUTT_T) / 0.9)
    tx = 300 - i * 80
    if t < SAD_T:
        return (lerp(tx, -250, p), gy, -1, dict(base, run=True, expr="scared", jump=18 * abs(math.sin(t * 14 + i))))
    return None

def goat_found(i, t):
    """goats hop back in from the left during FIND"""
    gx, gy, kind, sc, kid = GOATS[i]
    t0 = COUNT_T[i] - 0.5
    if t < t0: return None
    p = clamp((t - t0) / 0.5)
    base = dict(kind=kind, sc=sc, kid=kid)
    j = 120 * math.sin(math.pi * p) if p < 1 else 25 * abs(math.sin((t - t0) * 6 + i))
    return (lerp(-200, gx, p), gy, 1, dict(base, expr="laugh" if p >= 1 else "happy", bleat=p >= 1 and (t - t0) % 1.6 < 0.4, jump=j))

def characters(c, t):
    ws = wolf_state(t)
    if ws:
        ws = dict(ws)
        x = ws.pop("x")
        if ws.get("rot", 0) < 0.5:
            shadow(c, x, FY, 70)
        wolf(c, t, x, FY, **ws)
    if CRY1_T <= t:
        stick_on_ground(c, KX - 130, FY + 40)
    kami_layer(c, t)
    zuba_layer(c, t)
    pip_layer(c, t)
    # goats (foreground, back to front)
    for i in range(3):
        gs = goat_state(i, t) if t < SAD_T else (goat_found(i, t) if t >= FIND_T else None)
        if gs:
            x, y, f, kw = gs
            shadow(c, x, y, 70 * kw.get("sc", 1))
            goat(c, t, x, y, facing=f, **kw)
    kobe_layer(c, t)
    # BONK effects
    if BUTT_T + 0.2 <= t < BUTT_T + 1.4:
        p = clamp((t - BUTT_T - 0.2) / 1.0)
        if p < 1:
            stars_ring(c, t, lerp(820, 1350, p), FY - 150 - 900 * p + 300 * p * p - 280, 90)

# ---------------- text ----------------
ZUBA_COL = (255, 210, 40)
PIP_COL = (215, 200, 255)
KOBE_COL = (170, 255, 140)
KAMI_COL = (130, 245, 225)
WOLF_COL = (210, 215, 235)
RED = (255, 110, 110)

def text_layer(c, t):
    def cap(txt, start, end, y=300, size=100, fill=(255, 255, 255), x=W / 2):
        if start <= t < end:
            draw_text(c, txt, x, y, size, scale=pop(t - start, 0.35), fill=fill)
    def boom(txt, t0, x, y, r, size, col=(1, 0.85, 0.3), dur=0.9, fill=(255, 255, 255)):
        if t0 <= t < t0 + dur:
            p = t - t0
            burst(c, x, y, r * pop(p, 0.2), col)
            draw_text(c, txt, x, y, size, scale=pop(p, 0.2), fill=fill, sw=12)
    if t < INTRO_T:
        draw_text(c, "Zuba Stories", W / 2, 230, 140, scale=pop(t - 0.1, 0.5), fill=(255, 200, 40))
        draw_text(c, "The Boy Who", W / 2, 410, 110, scale=pop(t - 0.6, 0.4))
        draw_text(c, "Cried Wolf!", W / 2, 545, 130, scale=pop(t - 0.8, 0.4), fill=RED)
        return
    cap("This is Kami!", INTRO_T + 0.1, INTRO_T + 2.0, size=115, fill=KAMI_COL)
    cap("He looks after", INTRO_T + 2.0, BORED_T, y=260, size=100)
    cap("his goats!", INTRO_T + 2.15, BORED_T, y=380, size=110, fill=KAMI_COL)
    cap("Ihene!", INTRO_T + 2.6, BORED_T, y=1560, size=90, fill=(255, 240, 140), x=260)
    cap("Meee!", INTRO_T + 1.0, INTRO_T + 2.6, y=1500, size=80, x=330)
    cap("Yaaawn...", BORED_T, IDEA_T, y=300, size=110, fill=KAMI_COL)
    cap("So boring!", BORED_T + 0.5, IDEA_T, y=430, size=95)
    cap("Hee hee!", IDEA_T + 0.2, CRY1_T, y=300, size=120, fill=KAMI_COL)
    for t0, t1 in ((CRY1_T, RUSH1_T), (CRY2_T, RUSH2_T)):
        if t0 <= t < t1:
            p = t - t0
            draw_text(c, "WOLF!", W / 2, 260, 150, scale=pop(p, 0.25) * (1 + 0.05 * math.sin(t * 20)), fill=RED, sw=14)
            draw_text(c, "WOLF!", W / 2, 420, 150, scale=pop(p - 0.5, 0.25) * (1 + 0.05 * math.sin(t * 20 + 1)), fill=RED, sw=14)
    cap("We're coming!", RUSH1_T + 0.3, LOOK1_T, size=110, fill=ZUBA_COL)
    cap("Where is", LOOK1_T, JOKE1_T, y=260, size=110, fill=ZUBA_COL)
    cap("the wolf?", LOOK1_T + 0.15, JOKE1_T, y=385, size=110, fill=ZUBA_COL)
    cap("Ha ha ha!", JOKE1_T, GRUMP1_T, y=260, size=125, fill=KAMI_COL)
    cap("Just a joke!", JOKE1_T + 0.4, GRUMP1_T, y=390, size=105, fill=KAMI_COL)
    cap("Not funny,", GRUMP1_T, LEAVE1_T + 0.6, y=260, size=110, fill=ZUBA_COL)
    cap("Kami!", GRUMP1_T + 0.15, LEAVE1_T + 0.6, y=385, size=120, fill=ZUBA_COL)
    cap("Am I late?", KOBE_T + 1.5, KOBE_OUT_T + 0.5, y=300, size=120, fill=KOBE_COL)
    cap("Again!", CRY2_T - 0.6, CRY2_T, y=320, size=120, fill=KAMI_COL)
    cap("Tricked you", JOKE2_T, LEAVE2_T + 0.3, y=260, size=110, fill=KAMI_COL)
    cap("AGAIN!", JOKE2_T + 0.15, LEAVE2_T + 0.3, y=390, size=125, fill=KAMI_COL)
    cap("Hmph!", LEAVE2_T + 0.3, WOLF_T, y=320, size=130, fill=ZUBA_COL)
    cap("Uh oh...", WOLF_T + 0.6, SEE_T, y=300, size=130, fill=(255, 255, 255))
    cap("A REAL wolf!", SEE_T + 0.1, CRY3_T, y=300, size=120, fill=RED)
    cap("Hello!", SEE_T + 0.5, CRY3_T, y=920, size=80, fill=WOLF_COL, x=230)
    cap("WOLF! HELP!", CRY3_T, NOPE_T + 0.3, y=300, size=125, fill=RED)
    cap("Ha ha! Not again,", NOPE_T + 0.3, CHASE_T, y=260, size=95, fill=ZUBA_COL)
    cap("Kami!", NOPE_T + 0.45, CHASE_T, y=380, size=110, fill=ZUBA_COL)
    cap("Nobody came...", CHASE_T, CHASE_T + 1.7, y=300, size=110)
    cap("Meee! Meee!", CHASE_T + 0.3, BUTT_T, y=430, size=95, fill=(255, 240, 140))
    boom("BONK!", BUTT_T + 0.2, 850, 1150, 170, 100, (1, 0.85, 0.2), fill=RED)
    cap("Yelp!", BUTT_T + 0.5, BUTT_T + 1.3, y=700, size=110, fill=WOLF_COL, x=900)
    cap("Oh no!", BUTT_T + 0.6, SAD_T, y=300, size=130, fill=KAMI_COL)
    cap("The goats ran away!", BUTT_T + 0.8, SAD_T + 0.3, y=430, size=90)
    cap("Nobody", SAD_T + 0.3, FRIENDS_T, y=260, size=110, fill=KAMI_COL)
    cap("believed me...", SAD_T + 0.5, FRIENDS_T, y=385, size=110, fill=KAMI_COL)
    cap("Kami? What", FRIENDS_T + 0.5, SORRY_T, y=260, size=105, fill=ZUBA_COL)
    cap("happened?", FRIENDS_T + 0.65, SORRY_T, y=380, size=105, fill=ZUBA_COL)
    cap("I'm sorry I fibbed!", SORRY_T, FIND_T - 0.1, y=260, size=95, fill=KAMI_COL)
    cap("I'll tell the truth!", SORRY_T + 0.5, FIND_T - 0.1, y=380, size=95, fill=KAMI_COL)
    words = ("Rimwe", "Kabiri", "Gatatu")
    cols = ((255, 255, 255), (255, 210, 160), (200, 200, 210))
    for i, ct in enumerate(COUNT_T):
        end = COUNT_T[i + 1] if i < 2 else LESSON_T
        if ct <= t < end:
            pt = t - ct
            draw_text(c, str(i + 1), W / 2, 270, 220, scale=pop(pt, 0.4), fill=(255, 210, 40), sw=14)
            draw_text(c, words[i], W / 2, 450, 115, scale=pop(pt - 0.15, 0.35), fill=(255, 240, 140))
    cap("Am I late?", KOBE2_T + 1.9, LESSON_T + 1.0, y=1450, size=80, fill=KOBE_COL, x=880)
    if t >= FIND_T:
        E2.confetti(c, t, FIND_T)
    if t >= LESSON_T:
        p = t - LESSON_T
        draw_text(c, "Always tell", W / 2, 240, 135, scale=pop(p, 0.35), fill=(140, 255, 160), sw=14)
        draw_text(c, "the truth!", W / 2, 380, 135, scale=pop(p - 0.2, 0.35), fill=(140, 255, 160), sw=14)
        draw_text(c, "Then friends believe you!", W / 2, 540, 78, scale=pop(p - 1.3, 0.35), fill=ZUBA_COL)
        draw_text(c, "Subscribe for more Zuba Stories!", W / 2, 680, 64, scale=pop(p - 2.6, 0.35))

# ---------------- frame ----------------
BG = FG = None
def frame(t):
    global BG, FG
    if BG is None: BG, FG = make_bg(), make_fg()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    sx = sy = 0
    if BUTT_T + 0.2 <= t < BUTT_T + 0.55:
        k = 1 - (t - BUTT_T - 0.2) / 0.35; sy = 18 * k * math.sin(t * 90); sx = 12 * k * math.cos(t * 70)
    c.translate(W / 2 + sx, H / 2 + sy)
    if sx or sy: c.scale(1.04, 1.04)
    c.translate(-W / 2, -H / 2)
    c.set_source_surface(BG); c.paint()
    c.save(); c.translate(930, 790); c.scale(0.6, 0.6); c.translate(-930, -1000); M.sun(c, t); c.restore()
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
