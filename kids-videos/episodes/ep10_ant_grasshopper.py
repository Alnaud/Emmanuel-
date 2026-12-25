"""Zuba Stories Ep 10 - The Ant and the Grasshopper (Aesop's fable, told our own way).
Zuba peeks into the grass with her magnifying glass ("Muraho!"). Down in the bug world it's
sunny: Grasshopper fiddles and dances ("Summer is FUN!"). Little Ant puffs past with a BIG seed -
"Come and play!" - "No thanks! I'm saving food for the rainy days!" - "Ha ha! That's SO far away!"
Ant zooms back and forth (Rimwe, Kabiri, Gatatu seeds), Grasshopper naps in his leaf hammock.
RUMBLE! Rain! PLOP into a puddle - "Brrr! So WET!" - GRUMBLE - "...and so HUNGRY!" - no food.
KNOCK KNOCK. Ant opens: "Come in, friend! Let's share!" MUNCH MUNCH - "Murakoze!".
The sun and a rainbow come back: "Next time I'll help too!" - he carries a wobbly seed tower,
then they play together. Lesson: work first, play later!"""
import math, subprocess, sys, os
import numpy as np
import cairocffi as cairo
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as M
from common import W, H, FPS, INK, clamp, pop, ease_in_out, ant, grasshopper, seed
import ep01_last_banana as E1
from ep01_last_banana import zuba, burst, lerp
import ep02_tortoise_hare as E2
import ep03_bakame_hyena as E3
import ep09_big_drum as E9

def draw_text(c, txt, cx, cy, size, scale=1.0, alpha=1.0, maxw=1010, **kw):
    """common.draw_text, shrunk to fit the 1080 px width"""
    w = M.text_surface(txt, size, **kw)[1]
    M.draw_text(c, txt, cx, cy, size, scale=scale * min(1.0, maxw / w), alpha=alpha, **kw)

# ---------------- timeline ----------------
S = dict(title=0.0, peek=3.5, zoom=5.6, summer=6.6, ant=11.0, no=14.5, work=18.5, nap=23.0,
         rain=24.5, knock=31.0, share=33.0, sun=38.5, together=40.5, play=42.5, lesson=44.5)
TOTAL = 50.5
ZOOM_D = 1.0
DROPS = (20.0, 21.4, 22.8)          # Rimwe, Kabiri, Gatatu - seeds land on the pile
THUNDER = 25.2
WAKE = 25.6                         # rain wakes Grasshopper, he tumbles out
PLOP_T = 26.1
KNOCKS = (32.0, 32.45)
SEED_GIVE = 35.0

# ---------------- layout (bug world) ----------------
FEET = 1720
HILL_X, DOOR_X, DOOR_Y = 190, 255, 1655
PILE_X = 420
GH_X = 640
ANT_STOP = 880
HAM_L, HAM_R, HAM_Y = 700, 1060, 1170
ZUBA_X = 360
LIE_X, LIE_FEET = HAM_R - 110, HAM_Y + 95 + 150 * 0.85   # Grasshopper lying in the hammock
LENS = (690, 1430, 100)             # magnifying glass lens centre + radius (Zuba scene)

def walk_legs(t, speed=3.0, amp=1.0, w=35, h=100):
    k = math.sin(t * speed * 2 * math.pi)
    return dict(lf=(-w + 28 * k * amp, h - 18 * max(0, k) * amp),
                rf=(w - 28 * k * amp, h - 18 * max(0, -k) * amp))

def darkness(t):
    if t < S["rain"]: return 0.0
    if t < S["sun"]: return clamp((t - S["rain"]) / 0.7)
    return 1 - clamp((t - S["sun"]) / 1.0)

def raining(t):
    return THUNDER + 0.2 <= t < S["sun"] + 0.6

# ---------------- backgrounds ----------------
def make_sky():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, 1400)
    g.add_color_stop_rgb(0, 0.42, 0.78, 1.0); g.add_color_stop_rgb(1, 0.85, 0.96, 1.0)
    c.set_source(g); c.paint()
    s.flush(); return s

def blade(c, x, base, top, w, lean, col):
    c.move_to(x - w, base); c.curve_to(x - w * 0.6, (base + top) / 2, x + lean * 0.5 - 4, top + 120, x + lean, top)
    c.curve_to(x + lean * 0.5 + 6, top + 140, x + w * 0.7, (base + top) / 2, x + w, base); c.close_path()
    c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()

def daisy(c, x, y, r, base, col=(1, 1, 1)):
    c.move_to(x, base); c.curve_to(x + 10, (base + y) / 2, x - 10, (base + y) / 2, x, y)
    c.set_source_rgb(*INK); c.set_line_width(22); c.stroke_preserve()
    c.set_source_rgb(0.35, 0.65, 0.22); c.set_line_width(14); c.stroke()
    for k in range(12):
        a = k * 2 * math.pi / 12
        c.save(); c.translate(x + r * 0.95 * math.cos(a), y + r * 0.95 * math.sin(a)); c.rotate(a)
        c.scale(1, 0.45); c.arc(0, 0, r * 0.6, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.arc(x, y, r * 0.55, 0, 2 * math.pi); c.set_source_rgb(1, 0.8, 0.15); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()

def make_fg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    # giant flowers far behind
    daisy(c, 120, 900, 110, 1600, (1, 0.75, 0.85))
    daisy(c, 880, 760, 130, 1600)
    daisy(c, 560, 1010, 80, 1600, (0.85, 0.75, 1.0))
    # giant grass blades
    cols = [(0.42, 0.72, 0.28), (0.5, 0.8, 0.32), (0.36, 0.66, 0.24)]
    for i, x in enumerate(range(-40, W + 80, 95)):
        top = 1050 + (i * 137) % 260
        blade(c, x, 1620, top, 34, ((i * 53) % 120) - 60, cols[i % 3])
    # ground
    c.set_source_rgb(0.56, 0.8, 0.34); c.rectangle(0, 1560, W, H - 1560); c.fill()
    c.move_to(0, 1560)
    for x in range(0, W + 40, 40): c.line_to(x, 1560 - (14 if (x // 40) % 2 else 0))
    c.line_to(W, 1600); c.line_to(0, 1600); c.close_path(); c.fill()
    c.set_source_rgb(0.72, 0.52, 0.32); c.rectangle(0, 1790, W, H - 1790); c.fill()
    c.set_source_rgb(0.6, 0.42, 0.24)
    for k in range(14):
        c.save(); c.translate((k * 173) % W + 30, 1830 + (k * 37) % 70); c.scale(1.6, 1)
        c.arc(0, 0, 10 + k % 3 * 4, 0, 2 * math.pi); c.restore(); c.fill()
    # pebbles on the path
    for (px, py, r) in [(80, 1760, 22), (980, 1770, 26), (560, 1785, 16), (760, 1640, 18)]:
        c.save(); c.translate(px, py); c.scale(1.4, 1); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.75, 0.74, 0.8); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    # hammock stalks
    for x in (HAM_L, HAM_R):
        c.move_to(x, 1640); c.line_to(x + (8 if x == HAM_L else -8), HAM_Y - 140)
        c.set_source_rgb(*INK); c.set_line_width(30); c.stroke_preserve()
        c.set_source_rgb(0.38, 0.62, 0.2); c.set_line_width(20); c.stroke()
        seed(c, x + (8 if x == HAM_L else -8), HAM_Y - 175, 0.55)
    s.flush(); return s

def hammock(c, front=False, tilt=0.0):
    """leaf hammock between the two stalks; tilt 0..1 tips it over"""
    mid = (HAM_L + HAM_R) / 2
    sag = 150 - 40 * tilt
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    if not front:
        c.move_to(HAM_L + 8, HAM_Y); c.curve_to(HAM_L + 120, HAM_Y + sag * 1.2, HAM_R - 120, HAM_Y + sag * 1.2, HAM_R - 8, HAM_Y)
        c.curve_to(HAM_R - 140, HAM_Y + sag * 0.5, HAM_L + 140, HAM_Y + sag * 0.5, HAM_L + 8, HAM_Y)
        c.set_source_rgb(0.3, 0.62, 0.2); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    else:
        c.move_to(HAM_L + 8, HAM_Y); c.curve_to(HAM_L + 120, HAM_Y + sag * 1.2, HAM_R - 120, HAM_Y + sag * 1.2, HAM_R - 8, HAM_Y)
        c.curve_to(HAM_R - 140, HAM_Y + sag * 0.95, HAM_L + 140, HAM_Y + sag * 0.95, HAM_L + 8, HAM_Y)
        c.set_source_rgb(0.42, 0.78, 0.3); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
        c.move_to(HAM_L + 40, HAM_Y + 30); c.curve_to(mid - 100, HAM_Y + sag * 1.05, mid + 100, HAM_Y + sag * 1.05, HAM_R - 40, HAM_Y + 30)
        c.set_source_rgb(0.28, 0.55, 0.18); c.set_line_width(4); c.stroke()

def anthill(c, t, door_open=0.0):
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    x, b = HILL_X, FEET + 20
    c.move_to(x - 230, b); c.curve_to(x - 190, b - 220, x - 70, b - 330, x + 10, b - 330)
    c.curve_to(x + 90, b - 330, x + 200, b - 220, x + 250, b); c.close_path()
    c.set_source_rgb(0.78, 0.55, 0.32); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    c.set_source_rgb(0.66, 0.45, 0.25)
    for (dx, dy) in [(-120, -60), (-60, -200), (40, -260), (130, -120), (-150, -150), (-10, -110), (170, -40)]:
        c.save(); c.translate(x + dx, b + dy); c.scale(1.5, 1); c.arc(0, 0, 9, 0, 2 * math.pi); c.restore(); c.fill()
    # little flag on top
    c.move_to(x + 10, b - 330); c.line_to(x + 10, b - 430); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    wav = math.sin(t * 6) * 8
    c.move_to(x + 10, b - 430); c.line_to(x + 80, b - 410 + wav); c.line_to(x + 10, b - 390); c.close_path()
    c.set_source_rgb(*M.ANT_BAND); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    # doorway
    dx, dy, dr = DOOR_X, DOOR_Y, 62
    c.move_to(dx - dr, FEET + 5); c.line_to(dx - dr, dy); c.arc(dx, dy, dr, math.pi, 2 * math.pi); c.line_to(dx + dr, FEET + 5); c.close_path()
    c.set_source_rgb(1.0, 0.82, 0.4) if door_open > 0 else c.set_source_rgb(0.3, 0.18, 0.1)
    c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    if door_open > 0:   # warm cosy room: a little lamp glow + seeds inside
        g = cairo.RadialGradient(dx, dy + 10, 5, dx, dy + 10, 90)
        g.add_color_stop_rgba(0, 1, 1, 0.8, 0.9); g.add_color_stop_rgba(1, 1, 0.8, 0.4, 0)
        c.set_source(g); c.arc(dx, dy + 10, 90, 0, 2 * math.pi); c.fill()
        seed(c, dx + 25, FEET - 22, 0.32, 1.3); seed(c, dx - 5, FEET - 20, 0.32, 1.7)
    # wooden door swings open (squashes toward the left hinge)
    w = 1 - door_open
    if w > 0.02:
        c.save(); c.translate(dx - dr, 0); c.scale(w, 1); c.translate(-(dx - dr), 0)
        c.move_to(dx - dr + 6, FEET + 2); c.line_to(dx - dr + 6, dy); c.arc(dx, dy, dr - 6, math.pi, 2 * math.pi)
        c.line_to(dx + dr - 6, FEET + 2); c.close_path()
        c.set_source_rgb(0.62, 0.36, 0.16); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        c.set_source_rgb(0.45, 0.25, 0.1); c.set_line_width(4)
        for k in (-1, 0, 1):
            c.move_to(dx + k * 20, dy - 45 + abs(k) * 8); c.line_to(dx + k * 20, FEET); c.stroke()
        c.arc(dx + 36, dy + 30, 7, 0, 2 * math.pi); c.set_source_rgb(1, 0.85, 0.3); c.fill()
        c.restore()

def pile_count(t):
    n = sum(1 for d in DROPS if t >= d)
    return n if t < 23.4 else 0

def seed_pile(c, t):
    n = pile_count(t)
    if 23.4 <= t < 24.0:   # Ant rolls the pile inside
        p = clamp((t - 23.4) / 0.6)
        for k, (ox, oy, r) in enumerate([(0, 0, 0.3), (60, 0, -0.3), (30, -90, 0.1)]):
            x = lerp(PILE_X + ox, DOOR_X + 10, ease_in_out(p)); a = 1 - clamp((p - 0.6) / 0.4)
            if a > 0: seed(c, x, FEET - 55 + oy * (1 - p), 0.85 * (1 - 0.4 * p), r + p * 6)
        return
    spots = [(0, 0, 0.3), (60, 0, -0.3), (30, -90, 0.1)]
    for k in range(n):
        ox, oy, r = spots[k]
        sq = pop(t - DROPS[k], 0.3)
        seed(c, PILE_X + ox, FEET - 55 + oy, 0.85 * sq, r)

# ---------------- weather ----------------
def clouds(c, t):
    p = clamp((t - S["rain"]) / 0.8) * (1 - clamp((t - S["sun"]) / 1.2))
    if p <= 0: return
    for k, (x, y, sc, d) in enumerate([(220, 330, 1.4, -1), (760, 260, 1.6, 1), (480, 520, 1.2, -1), (950, 560, 1.1, 1)]):
        xx = x + d * (1 - p) * 900 + 15 * math.sin(t + k)
        c.save(); c.translate(xx, y); c.scale(sc, sc)
        blobs = [(-90, 20, 70), (0, -20, 95), (95, 15, 75), (0, 40, 70)]
        for dx, dy, r in blobs:
            c.arc(dx, dy, r + 5, 0, 2 * math.pi); c.set_source_rgb(0.3, 0.32, 0.42); c.fill()
        for dx, dy, r in blobs:
            c.arc(dx, dy, r, 0, 2 * math.pi); c.set_source_rgb(0.58, 0.61, 0.72); c.fill()
        c.restore()

def rain(c, t):
    if not raining(t): return
    a = clamp((t - THUNDER - 0.2) / 0.4) * (1 - clamp((t - S["sun"]) / 0.6))
    rng = np.random.default_rng(3)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(6)
    c.set_source_rgba(0.75, 0.88, 1.0, 0.8 * a)
    for i in range(110):
        x0 = rng.uniform(-200, W + 100); sp = rng.uniform(1500, 2100); ph = rng.uniform(0, 2000)
        y = (ph + t * sp) % 2100 - 100
        x = x0 + y * 0.18
        c.move_to(x, y); c.line_to(x + 12, y + 60); c.stroke()
    # splashes on the ground
    c.set_line_width(4)
    for i in range(16):
        ph = (t * 2.2 + i * 0.37) % 1
        x = (i * 211) % W; y = 1620 + (i * 53) % 260
        r = 10 + 30 * ph
        c.save(); c.translate(x, y); c.scale(1, 0.35); c.arc(0, 0, r, math.pi, 2 * math.pi); c.restore()
        c.set_source_rgba(0.85, 0.93, 1, a * (1 - ph)); c.stroke()

def puddles(c, t):
    g = clamp((t - THUNDER - 0.4) / 1.5) * (1 - clamp((t - S["sun"] - 1.0) / 2.0))
    if g <= 0: return
    for (x, y, r) in [(GH_X + 10, FEET + 8, 150), (900, 1830, 90), (520, 1860, 70)]:
        c.save(); c.translate(x, y); c.scale(r * g, 26 * g); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.45, 0.65, 0.95, 0.75); c.fill()

def rainbow(c, t):
    a = clamp((t - S["sun"] - 0.4) / 1.2)
    if a <= 0: return
    cols = [(1, 0.3, 0.3), (1, 0.6, 0.2), (1, 0.9, 0.2), (0.4, 0.85, 0.3), (0.3, 0.6, 1), (0.6, 0.4, 0.95)]
    for k, col in enumerate(cols):
        c.arc(W / 2, 1400, 760 - k * 38, math.pi, 2 * math.pi)
        c.set_source_rgba(*col, 0.85 * a); c.set_line_width(40); c.stroke()

# ---------------- characters ----------------
def gh_hand(x, feet, facing, h, jump=0.0, sc=1.0):
    return (x + facing * h[0] * sc, feet - (150 + jump + 122 - h[1]) * sc)

def ant_hand(x, feet, facing, h, upper=True, jump=0.0):
    sy = -80 if upper else -42
    return (x + facing * h[0], feet - 100 - jump + sy + h[1])

def draw_grasshopper(c, t, layer):
    """layer: 'hammock' (inside the hammock) or 'main'"""
    s = S
    lying = s["nap"] + 0.3 <= t < WAKE
    if layer == "hammock":
        if lying:
            breath = math.sin(t * 2.5) * 0.03
            grasshopper(c, t, LIE_X, LIE_FEET, rot=-1.42 + breath, expr="sleep", sc=0.85,
                        lh=(60, 40), rh=(40, -40), lf=(-60, 150), rf=(20, 140))
        return
    if lying: return
    x = GH_X; f = 1
    if t < s["ant"]:                     # fiddling & dancing in the sun
        k = math.sin(2 * math.pi * t * 1.25)
        grasshopper(c, t, x, FEET, expr="laugh" if (t * 0.6) % 2 < 1.2 else "happy", play=t * 9,
                    jump=30 * abs(k), lf=(-30 - 20 * k, 150), rf=(40 - 20 * k, 150 - max(0, 40 * k)),
                    rot=0.06 * math.sin(math.pi * t * 1.25))
    elif t < s["no"]:
        q = t - s["ant"]
        if q < 1.8:
            grasshopper(c, t, x, FEET, expr="happy", play=t * 9, look=(1, 0))
        else:
            k = math.sin(t * 10)
            grasshopper(c, t, x, FEET, expr="happy", talk=True, look=(1, 0),
                        lh=(-60, 90), rh=(150, -170 + 25 * k))
    elif t < s["work"]:
        q = t - s["no"]
        if q < 2.7:
            grasshopper(c, t, x, FEET, expr="surprised" if q < 1.1 else "happy", look=(1, 0), lh=(-60, 90), rh=(60, 90))
        else:                            # Ha ha! SO far away!
            k = math.sin(t * 20)
            grasshopper(c, t, x, FEET + 3 * k, expr="laugh", talk=True, rot=-0.06 + 0.04 * k,
                        lh=(-60, 40), rh=(70, 30), jump=10 * abs(k))
    elif t < s["nap"]:                   # keeps on playing
        k = math.sin(2 * math.pi * t * 1.25)
        grasshopper(c, t, x, FEET, expr="laugh", play=t * 9, jump=25 * abs(k),
                    lf=(-30 - 20 * k, 150), rf=(40 - 20 * k, 150 - max(0, 40 * k)))
    elif t < s["nap"] + 0.3:             # hops into the hammock
        p = (t - s["nap"]) / 0.3
        grasshopper(c, t, lerp(x, LIE_X, p), lerp(FEET, LIE_FEET, p) - 200 * math.sin(math.pi * p), rot=-1.42 * p,
                    sc=lerp(1, 0.85, p),
                    expr="sleep", lh=(-80, -100), rh=(80, -100))
    elif t < PLOP_T:                     # rain wakes him - tumbles out
        p = clamp((t - WAKE) / (PLOP_T - WAKE))
        xx = lerp(HAM_L + 110, x, p); yy = lerp(HAM_Y + 210, FEET, p) - 160 * math.sin(math.pi * p)
        grasshopper(c, t, xx, yy, rot=1.42 * (1 - p) + 2 * math.pi * p, expr="surprised",
                    lh=(-120, -140), rh=(120, -140), lf=(-90, 120), rf=(90, 120))
    elif t < s["knock"]:                 # wet, cold, hungry
        q = t - PLOP_T
        shv = 6 * math.sin(t * 60)
        if q < 0.3:
            grasshopper(c, t, x, FEET, squash=0.4 * (1 - q / 0.3), expr="surprised", wet=1)
        elif t < 27.8:                   # Brrr!
            grasshopper(c, t, x + shv, FEET, expr="shiver", wet=1, lh=(40, 20), rh=(-30, 20))
        elif t < 29.5:                   # GRUMBLE - hands on tummy
            grasshopper(c, t, x + shv * 0.4, FEET, expr="surprised" if t < 28.4 else "sad", wet=1,
                        lh=(40, 60), rh=(-10, 70), look=(0, 1), talk=t >= 28.4)
        else:                            # looks around - no food!
            lk = math.sin((t - 29.5) * 4)
            grasshopper(c, t, x, FEET, expr="sad", wet=1, look=(lk, 0), lh=(-110, 40), rh=(110, 40),
                        facing=1 if lk > 0 else -1)
            if t > 30.2:
                E3.drops(c, x + 40, FEET - 420, t * 0.6, n=1, spread=10)
    elif t < s["share"]:                 # walks to the anthill and knocks
        p = clamp((t - s["knock"]) / 0.8)
        xx = lerp(x, 470, ease_in_out(p))
        if p < 1:
            grasshopper(c, t, xx, FEET, facing=-1, expr="sad", wet=1, **walk_legs(t, 2.5, 1, 30, 150))
        else:
            kk = min([abs(t - k) for k in KNOCKS])
            hit = 1 - clamp(kk / 0.12)
            grasshopper(c, t, xx, FEET, facing=-1, expr="sad", wet=1, lh=(-60, 80), rh=(150 + 30 * hit, -60))
    elif t < s["sun"]:
        xx = 470
        q = t - s["share"]
        if t < SEED_GIVE + 0.4:
            grasshopper(c, t, xx, FEET, facing=-1, expr="surprised" if q < 1.0 else "happy", wet=1 - clamp(q / 2),
                        lh=(-60, 80), rh=(60, 80), look=(1, 0))
        else:
            eat = clamp((t - 35.8) / 1.4)
            hand = (55, -80)
            yum = 35.8 <= t < 37.2
            grasshopper(c, t, xx, FEET, facing=-1, expr="yum" if yum else ("laugh" if t >= 37.2 else "happy"),
                        wet=0.2, lh=(-60, 80), rh=hand, talk=t >= 37.2)
            hx, hy = gh_hand(xx, FEET, -1, (hand[0], hand[1] - 0), 0)
            if eat < 1:
                seed(c, hx, hy - 25, 0.55 * (1 - 0.8 * eat), 0.4)
            if yum:   # crumbs
                for k in range(4):
                    ph = ((t - 35.8) * 2 + k / 4) % 1
                    c.arc(xx - 80 - 20 * k + 10 * ph, FEET - 370 + 220 * ph, 6, 0, 2 * math.pi)
                    c.set_source_rgba(*M.SEED, 1 - ph); c.fill()
    elif t < s["together"]:              # "Next time I'll help too!"
        k = math.sin(t * 8)
        grasshopper(c, t, 470, FEET, facing=-1, expr="laugh", talk=True, lh=(-90, -150 + 15 * k), rh=(90, -150 - 15 * k),
                    jump=15 * abs(k))
    elif t < s["play"]:                  # carries a wobbly seed tower
        p = (t - s["together"]) / 2.0
        xx = lerp(820, 520, ease_in_out(p))
        wob = 0.18 * math.sin(t * 7)
        legs = walk_legs(t, 2.0, 1, 30, 150)
        grasshopper(c, t, xx, FEET, facing=-1, expr="surprised" if abs(wob) > 0.14 else "happy",
                    lh=(-40, -190), rh=(40, -190), **legs)
        hx, hy = xx, FEET - 150 - 122 - 190
        c.save(); c.translate(hx, hy); c.rotate(wob)
        for i in range(3):
            seed(c, 12 * math.sin(t * 7 + i) * i, -40 - i * 95, 0.75, 1.57 + 0.2 * i)
        c.restore()
    else:                                # play time!
        k = math.sin(2 * math.pi * t * 1.25)
        grasshopper(c, t, 650, FEET, expr="laugh", play=t * 9, jump=30 * abs(k),
                    lf=(-30 - 20 * k, 150), rf=(40 - 20 * k, 150 - max(0, 40 * k)),
                    rot=0.06 * math.sin(math.pi * t * 1.25))

def draw_ant(c, t):
    s = S
    if t < s["ant"]: return
    up = dict(lh=(-40, -130), rh=(40, -130))
    def carry(x, facing, jump=0.0, expr="happy", **kw):
        ant(c, t, x, FEET, facing=facing, jump=jump, expr=expr, **up, **kw)
        seed(c, x + facing * 8, FEET - 100 - jump - 165 - 118, 0.85, 0.1)
    if t < s["no"]:                      # puffs in from the right
        p = clamp((t - s["ant"]) / 2.0)
        x = lerp(W + 150, ANT_STOP, ease_in_out(p))
        carry(x, -1, expr="happy" if p < 1 else "happy", look=(-1, 0), **(walk_legs(t, 2.4) if p < 1 else {}))
        E3.drops(c, x - 60, FEET - 640, t, n=2, spread=80)
    elif t < s["work"]:
        q = t - s["no"]
        k = math.sin(t * 10)
        if q < 2.7:   # "No thanks! I'm saving food..."
            carry(ANT_STOP, -1, expr="laugh" if q < 1.1 else "happy", talk=True, look=(-1, 0),
                  lh2=(-70 + 10 * k, 20), rh2=(70, -10 - 10 * k))
        else:
            carry(ANT_STOP, -1, expr="happy", look=(-1, -0.3))
    elif t < 24.2:                       # busy busy: zooming trips
        # trips: (start, end, from, to, carrying)
        trips = [(18.5, 20.0, ANT_STOP, PILE_X + 110, True)]
        for d0, d1 in ((DROPS[0], DROPS[1]), (DROPS[1], DROPS[2])):
            m = (d0 + d1) / 2
            trips += [(d0 + 0.05, m, PILE_X + 110, W + 150, False), (m, d1, W + 150, PILE_X + 110, True)]
        trips += [(DROPS[2] + 0.05, 23.4, PILE_X + 110, PILE_X + 140, False)]
        for (a, b, x0, x1, car) in trips:
            if a <= t < b:
                p = (t - a) / (b - a); x = lerp(x0, x1, ease_in_out(p) if a == 18.5 else p)
                facing = -1 if x1 < x0 else 1
                fast = a != 18.5 and abs(x1 - x0) > 100
                legs = walk_legs(t, 6.0 if fast else 2.6)
                if car: carry(x, facing, jump=12 * abs(math.sin(t * 15)) if fast else 0, **legs)
                else: ant(c, t, x, FEET, facing=facing, expr="laugh", jump=12 * abs(math.sin(t * 15)) if fast else 0, **legs,
                          lh=(-60, 60), rh=(60, 60))
                if fast:
                    c.save(); c.translate(x, 0); c.scale(facing, 1); c.translate(-x, 0)
                    E2.speed_lines(c, x + 60, FEET - 40, 0.8); c.restore()
                return
        if t >= 23.4:   # rolls the seeds inside
            p = clamp((t - 23.4) / 0.6)
            if t >= 24.0:   # waves bye and pops inside
                ant(c, t, DOOR_X + 30, FEET, facing=1, expr="laugh", rh=(90, -150 + 30 * math.sin(t * 20)), sc=1 - 0.3 * clamp((t - 24.0) / 0.2))
                return
            x = lerp(PILE_X + 140, DOOR_X + 30, p)
            ant(c, t, x, FEET, facing=-1, expr="laugh", lh=(-80, 0), rh=(-60, 30), lh2=(-75, 30), rh2=(-60, 40),
                **walk_legs(t, 2.5))
        else:
            ant(c, t, PILE_X + 110, FEET, facing=-1, expr="happy")
    elif t < s["share"]:                 # inside - door closed
        return
    elif t < s["sun"]:
        q = t - s["share"]
        xx = DOOR_X + 40
        if t < SEED_GIVE:
            k = math.sin(t * 10)
            ant(c, t, xx, FEET, facing=1, expr="happy", talk=True, look=(1, -0.5),
                lh=(-50, -120 + 10 * k), rh=(110, -60), lh2=(-50, 40), rh2=(60, 40))
        elif t < 35.8:   # holds out a seed
            ant(c, t, xx, FEET, facing=1, expr="laugh", look=(1, -0.5), rh=(90, -40), lh=(-50, 50), rh2=(60, -10))
            hx, hy = ant_hand(xx, FEET, 1, (90, -40))
            seed(c, hx + 20, hy - 25, 0.55, 0.4)
        else:
            k = math.sin(t * 10)
            ant(c, t, xx, FEET, facing=1, expr="laugh" if t > 37 else "happy", look=(1, -0.5),
                jump=15 * abs(k) if t > 37 else 0)
    elif t < s["play"]:                  # cheering with all four arms
        k = math.sin(t * 9)
        ant(c, t, DOOR_X + 40, FEET, facing=1, expr="laugh", jump=20 * abs(k), look=(1, -0.5),
            lh=(-70, -110 + 20 * k), rh=(70, -110 - 20 * k), lh2=(-80, -40 - 20 * k), rh2=(80, -40 + 20 * k))
    else:                                # dances!
        k = math.sin(2 * math.pi * t * 1.25)
        ant(c, t, 330, FEET, facing=1 if (t * 1.25) % 2 < 1 else -1, expr="laugh", jump=40 * abs(k),
            lh=(-80, -100 - 60 * k), rh=(80, -100 + 60 * k), lh2=(-80, 20 + 40 * k), rh2=(80, 20 - 40 * k),
            lf=(-35 - 12 * k, 100), rf=(35 - 12 * k, 100 - max(0, 25 * k)))

def door_open(t):
    if t < S["ant"]: return 0.0
    if t < 23.2: return 1.0
    if t < 24.2: return 1.0
    if t < 24.5: return 1 - clamp((t - 24.2) / 0.2)
    if t < S["share"]: return 0.0
    return clamp((t - S["share"]) / 0.35)

# ---------------- Zuba scene (opening) ----------------
def zuba_scene(c, t):
    c.set_source_surface(ZBG); c.paint()
    c.save(); c.translate(880, 720); c.scale(0.75, 0.75); c.translate(-930, -1000); M.sun(c, t); c.restore()
    c.set_source_surface(ZFG); c.paint()
    if t < S["peek"]:
        w = math.sin(t * 2 * math.pi * 2.2) * 40
        zuba(c, t, ZUBA_X, rh=(130 + w, -160), lh=(-60, 90), expr="laugh" if t > 1.2 else "happy",
             jump=20 * abs(math.sin(t * 5)) if t > 1.2 else 0)
    else:
        q = t - S["peek"]
        zuba(c, t, ZUBA_X, expr="surprised" if q < 0.9 else "happy", look=(1, 1),
             lh=(-50, 60) if q > 0.9 else (-20, -40), rh=(185, 55))
        bob = math.sin(t * 2 * math.pi * 1.2) * 4
        hx, hy = ZUBA_X + 185, E1.FY - 270 + 55 + bob
        lx, ly, lr = LENS
        ang = math.atan2(ly - hy, lx - hx)
        ex, ey = lx - (lr + 8) * math.cos(ang), ly - (lr + 8) * math.sin(ang)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(hx - 30 * math.cos(ang), hy - 30 * math.sin(ang)); c.line_to(ex, ey)
        c.set_source_rgb(*INK); c.set_line_width(34); c.stroke_preserve()
        c.set_source_rgb(0.85, 0.25, 0.3); c.set_line_width(22); c.stroke()
        if q < 0.9 or t < S["zoom"]:
            pass
        c.arc(lx, ly, lr + 12, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
        c.arc(lx, ly, lr + 6, 0, 2 * math.pi); c.set_source_rgb(0.75, 0.75, 0.8); c.fill()
        # re-draw the hand over the handle
        c.arc(hx, hy, 20, 0, 2 * math.pi); c.set_source_rgb(*M.ORANGE); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()

def lens_view(c, t, R, sc, cx, cy):
    c.save(); c.arc(cx, cy, R, 0, 2 * math.pi); c.clip()
    c.translate(cx, cy); c.scale(sc, sc); c.translate(-W / 2, -1450)
    # extend the world past its edges while it is still small
    for (y0, y1, col) in ((-3000, 1560, (0.6, 0.86, 1.0)), (1560, 1790, (0.56, 0.8, 0.34)), (1790, 5000, (0.72, 0.52, 0.32))):
        c.set_source_rgb(*col); c.rectangle(-3000, y0, W + 6000, y1 - y0); c.fill()
    bug_world(c, t)
    c.restore()

# ---------------- bug world ----------------
def bug_world(c, t):
    c.set_source_surface(SKY); c.paint()
    d = darkness(t)
    sun_a = 1 - d
    if sun_a > 0.02:
        c.save(); c.translate(870, 620); c.scale(0.8, 0.8); c.translate(-930, -1000); M.sun(c, t); c.restore()
    rainbow(c, t)
    clouds(c, t)
    c.set_source_surface(FG); c.paint()
    hammock(c, False)
    draw_grasshopper(c, t, "hammock")
    hammock(c, True)
    if S["nap"] + 0.3 <= t < WAKE:
        E2.zzz(c, HAM_L + 60, HAM_Y - 30, t)
    puddles(c, t)
    anthill(c, t, door_open(t))
    seed_pile(c, t)
    if (t < S["ant"] or t >= S["play"]):
        E9.floating_notes(c, t, 0)
    draw_ant(c, t)
    draw_grasshopper(c, t, "main")
    if d > 0:
        c.set_source_rgba(0.08, 0.1, 0.3, 0.42 * d); c.paint()
        if door_open(t) > 0:   # warm light spilling out of the door
            g = cairo.RadialGradient(DOOR_X, DOOR_Y + 20, 10, DOOR_X, DOOR_Y + 20, 330)
            g.add_color_stop_rgba(0, 1, 0.85, 0.4, 0.55 * d); g.add_color_stop_rgba(1, 1, 0.85, 0.4, 0)
            c.set_source(g); c.paint()
    if THUNDER <= t < THUNDER + 0.35:
        c.set_source_rgba(1, 1, 1, 0.7 * (1 - (t - THUNDER) / 0.35)); c.paint()
    rain(c, t)
    if t >= S["play"]:
        E2.confetti(c, t, S["play"])

# ---------------- text ----------------
ZUBA_COL = (255, 210, 40)
ANT_COL = (255, 170, 150)
GH_COL = (175, 255, 120)
WHITE = (255, 255, 255)
SUN_COL = (255, 240, 140)

def text_layer(c, t):
    def cap(txt, start, end, y=330, size=100, fill=WHITE):
        if start <= t < end:
            draw_text(c, txt, W / 2, y, size, scale=pop(t - start, 0.35), fill=fill)
    s = S
    if t < s["peek"]:
        draw_text(c, "Zuba Stories", W / 2, 250, 140, scale=pop(t - 0.1, 0.5), fill=(255, 200, 40))
        draw_text(c, "The Ant and", W / 2, 440, 110, scale=pop(t - 0.6, 0.4), fill=ANT_COL)
        draw_text(c, "the Grasshopper!", W / 2, 575, 110, scale=pop(t - 0.8, 0.4) * (1 + 0.04 * math.sin(t * 12)), fill=GH_COL)
        cap("Muraho!", 1.3, s["peek"], y=830, size=100, fill=ZUBA_COL)
        return
    cap("Shhh...", s["peek"] + 0.1, s["peek"] + 1.0, size=120, fill=ZUBA_COL)
    cap("Let's look in the grass!", s["peek"] + 1.0, s["zoom"] + 0.3, size=92, fill=ZUBA_COL)
    su = s["summer"]
    cap("La la la!", su + 0.3, su + 2.2, size=120, fill=GH_COL)
    cap("Summer is FUN!", su + 2.2, s["ant"], size=110, fill=GH_COL)
    a = s["ant"]
    cap("Puff... puff...", a + 0.4, a + 1.8, size=104, fill=ANT_COL)
    cap("Hey Ant!", a + 1.8, s["no"], size=110, fill=GH_COL)
    cap("Come and play!", a + 2.1, s["no"], y=470, size=100, fill=GH_COL)
    n = s["no"]
    cap("No thanks!", n + 0.05, n + 1.1, size=110, fill=ANT_COL)
    cap("I'm saving food", n + 1.1, n + 2.7, size=100, fill=ANT_COL)
    cap("for the rainy days!", n + 1.25, n + 2.7, y=460, size=96, fill=ANT_COL)
    cap("Ha ha!", n + 2.7, s["work"], size=120, fill=GH_COL)
    cap("That's SO far away!", n + 2.9, s["work"], y=470, size=96, fill=GH_COL)
    cap("Busy, busy Ant!", s["work"] + 0.1, DROPS[0], size=104, fill=WHITE)
    for i, (d, word) in enumerate(zip(DROPS, ("Rimwe!", "Kabiri!", "Gatatu!"))):
        cap(word, d, min(d + 1.2, s["nap"]), size=130, fill=SUN_COL)
        if d <= t < d + 0.5:
            burst(c, PILE_X + 30, FEET - 60 - 45 * i, 90 * pop(t - d, 0.2), (1, 0.9, 0.4))
    cap("Yaaawn... nap time!", s["nap"], s["rain"], size=96, fill=GH_COL)
    if THUNDER <= t < THUNDER + 1.0:
        p = t - THUNDER
        burst(c, W / 2, 360, 250 * pop(p, 0.2), (0.7, 0.75, 0.95))
        draw_text(c, "RUMBLE!", W / 2, 360, 140, scale=pop(p, 0.2), sw=14, fill=(230, 235, 255))
    cap("PLOP!", PLOP_T, PLOP_T + 0.7, y=1450, size=120, fill=(150, 200, 255))
    cap("Brrr! So WET!", PLOP_T + 0.3, 27.8, size=110, fill=GH_COL)
    if 27.8 <= t < 28.8:
        draw_text(c, "GRUMBLE!", GH_X + 20, FEET - 330, 80, scale=pop(t - 27.8, 0.25) * (1 + 0.08 * math.sin(t * 40)),
                  fill=(255, 200, 120))
    cap("...and so HUNGRY!", 28.4, 29.5, size=100, fill=GH_COL)
    cap("Oh no...", 29.5, s["knock"], size=110, fill=GH_COL)
    cap("I have NO food!", 29.8, s["knock"], y=470, size=100, fill=GH_COL)
    for kt in KNOCKS:
        if kt <= t < s["share"]:
            i = KNOCKS.index(kt)
            draw_text(c, "KNOCK!", W / 2 + (i * 2 - 1) * 210, 340 + i * 30, 104, scale=pop(t - kt, 0.2), fill=(255, 220, 160))
    sh = s["share"]
    cap("Come in, friend!", sh + 0.4, SEED_GIVE, size=104, fill=ANT_COL)
    cap("Let's share!", SEED_GIVE, 35.8, size=120, fill=ANT_COL)
    cap("MUNCH MUNCH!", 35.8, 37.2, size=120, fill=SUN_COL)
    cap("Murakoze!", 37.2, s["sun"], size=130, fill=GH_COL)
    cap("(Thank you!)", 37.4, s["sun"], y=470, size=80, fill=WHITE)
    su = s["sun"]
    cap("Next time...", su + 0.1, s["together"], size=110, fill=GH_COL)
    cap("I'll help too!", su + 0.5, s["together"], y=470, size=110, fill=GH_COL)
    cap("Wobble wobble!", s["together"] + 0.2, s["play"], size=110, fill=SUN_COL)
    cap("Work done!", s["play"], s["lesson"], size=110, fill=ANT_COL)
    cap("NOW we play!", s["play"] + 0.4, s["lesson"], y=470, size=110, fill=GH_COL)
    if t >= s["lesson"]:
        p = t - s["lesson"]
        draw_text(c, "Work first...", W / 2, 280, 110, scale=pop(p, 0.35), fill=(140, 255, 160), sw=14)
        draw_text(c, "play later!", W / 2, 420, 120, scale=pop(p - 0.3, 0.35), fill=(140, 255, 160), sw=14)
        draw_text(c, "Subscribe for more", W / 2, 580, 74, scale=pop(p - 2.2, 0.35))
        draw_text(c, "Zuba Stories!", W / 2, 690, 88, scale=pop(p - 2.4, 0.35), fill=(255, 200, 40))

# ---------------- frame ----------------
SKY = FG = ZBG = ZFG = None
def frame(t):
    global SKY, FG, ZBG, ZFG
    if SKY is None:
        SKY, FG = make_sky(), make_fg()
        ZBG, ZFG = E9.make_bg(), E9.make_fg()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    lx, ly, lr = LENS
    if t < S["zoom"]:
        zuba_scene(c, t)
        if t >= S["peek"]:
            lens_view(c, t, lr, 0.3, lx, ly)
            c.arc(lx - 35, ly - 35, 22, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.5); c.fill()
    elif t < S["zoom"] + ZOOM_D:
        p = ease_in_out((t - S["zoom"]) / ZOOM_D)
        zuba_scene(c, t)
        R = lerp(lr, 2300, p ** 1.6)
        lens_view(c, t, R, lerp(0.3, 1.0, p), lerp(lx, W / 2, p), lerp(ly, 1450, p))
    else:
        bug_world(c, t)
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
