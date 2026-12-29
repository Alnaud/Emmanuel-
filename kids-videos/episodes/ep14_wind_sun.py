"""Zuba Stories Ep 14 - The Wind and the Sun (Aesop's "The North Wind and the Sun", in our own words).
Zuba walks by in her cosy purple jacket: "Muraho!". Up in the sky, Wind and Sun argue: "I'm the STRONGEST!"
"No, I am!" Sun: "Whoever gets Zuba's jacket off WINS!" Wind: "Easy peasy!" - Rimwe: WHOOSH! "Brrr!",
Kabiri: WHOOOSH! "So COLD!", Gatatu: SUPER WHOOSH! Zuba spins in the air but holds on: "My jacket stays ON!"
Wind runs out of puff: "Huff... puff..." ...pfft. Sun: "My turn!" - shines softly. "Ahh... nice and warm!"
"Phew! So HOT!" - off comes the jacket, WHEEE! - and it lands on Wind's head. "Hey!" Ha ha ha!
Sun puts on sunglasses: "I WIN!" Wind: "Hmph!"... then sends a cool little breeze: "Ahh! Murakoze, Wind!"
Lesson: gentle and kind beats rough and tough!"""
import math, subprocess, sys, os
import numpy as np
import cairocffi as cairo
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as M
from common import W, H, FPS, INK, ORANGE, clamp, pop, ease_in_out
import ep01_last_banana as E1
from ep01_last_banana import burst, lerp, keys, elbow

FY = E1.FY       # 1530 ground line

def draw_text(c, txt, cx, cy, size, scale=1.0, alpha=1.0, maxw=1010, **kw):
    """common.draw_text, shrunk to fit the 1080 px width"""
    w = M.text_surface(txt, size, **kw)[1]
    M.draw_text(c, txt, cx, cy, size, scale=scale * min(1.0, maxw / w), alpha=alpha, **kw)

# ---------------- timeline ----------------
S = dict(title=0.0, walk=3.6, hello=5.4, argue=7.4, bet=11.6, easy=14.6, blow1=15.8, blow2=18.0, blow3=20.4,
         land=23.0, tired=24.6, turn=26.6, shine=28.0, hot=30.2, off=31.8, swing=32.6, toss=33.6, hat=34.3,
         win=35.8, breeze=37.6, lesson=41.6)
TOTAL = 47.0

ZX = 620                    # where Zuba stands
WX, WY = 250, 820           # Wind (cloud) home
SX, SY = 840, 800           # Sun home
PURPLE = (0.6, 0.32, 0.88)
PURPLE_D = (0.42, 0.2, 0.66)
BUTTON = (1.0, 0.85, 0.2)

ZUBA_COL = (255, 210, 40)
WIND_COL = (150, 225, 255)
SUN_COL = (255, 175, 60)
WHITE = (255, 255, 255)
GREEN_T = (140, 255, 160)

# ---------------- extra faces for Zuba: cold / hot ----------------
_face0 = E1.face
def _face(c, hx, hy, t, expr, look):
    if expr not in ("cold", "hot"):
        return _face0(c, hx, hy, t, expr, look)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if expr == "cold":
        c.set_source_rgba(0.5, 0.7, 1.0, 0.55)       # blue cheeks
        c.arc(hx - 58, hy + 30, 18, 0, 2 * math.pi); c.fill()
        c.arc(hx + 58, hy + 30, 18, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*INK); c.set_line_width(8)
        for d in (-1, 1):   # squeezed eyes > <
            cx, cy = hx + d * 38, hy - 12
            c.move_to(cx - 16 * d, cy - 14); c.line_to(cx + 14 * d, cy); c.line_to(cx - 16 * d, cy + 14); c.stroke()
        # chattering teeth
        ch = 4 * math.sin(t * 70)
        c.rectangle(hx - 34, hy + 40 + ch * 0.3, 68, 26); c.set_source_rgb(1, 1, 1); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        c.move_to(hx - 34, hy + 53 + ch); c.line_to(hx + 34, hy + 53 - ch); c.stroke()
        for k in (-17, 0, 17):
            c.move_to(hx + k, hy + 40); c.line_to(hx + k, hy + 66); c.stroke()
        return
    # hot: red cheeks, happy-squint eyes, tongue out panting
    c.set_source_rgba(1, 0.25, 0.25, 0.65)
    c.arc(hx - 58, hy + 30, 20, 0, 2 * math.pi); c.fill()
    c.arc(hx + 58, hy + 30, 20, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(8)
    for d in (-1, 1):
        c.arc(hx + d * 38, hy - 5, 18, math.pi * 1.1, math.pi * 1.9); c.stroke()
    pant = 6 * math.sin(t * 25)
    c.set_source_rgb(0.75, 0.15, 0.2)
    c.save(); c.translate(hx, hy + 52); c.scale(1.3, 1.0 + pant / 40); c.arc(0, 0, 24, 0, 2 * math.pi); c.restore()
    c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.save(); c.translate(hx, hy + 70 + pant * 0.5); c.scale(1, 1.2); c.arc(0, 0, 14, 0, math.pi); c.restore()
    c.set_source_rgb(1, 0.5, 0.6); c.fill()
E1.face = _face

# ---------------- Zuba with a jacket ----------------
def limb(c, pts, w=22, col=ORANGE):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.set_source_rgb(*INK); c.set_line_width(w + 12); c.stroke_preserve()
    c.set_source_rgb(*col); c.set_line_width(w); c.stroke()

def jacket_body(c, top, flap=0.0, flut=0.0):
    """jacket shape; top = y of the collar, bottom at y=+18 (hip = 0)"""
    bx = flap * 55 + flut * 10
    c.move_to(-44, top + 6)
    c.curve_to(-50, top + 60, -54, -40, -58 + bx, 18 - flap * 18)
    c.line_to(58 + bx * 1.3, 18 - flap * 30)
    c.curve_to(54, -40, 50, top + 60, 44, top + 6)
    c.close_path()
    c.set_source_rgb(*PURPLE); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    # zip line + pockets + buttons
    c.move_to(0, top + 10); c.line_to(bx * 0.5, 16 - flap * 22); c.set_source_rgb(*PURPLE_D); c.set_line_width(5); c.stroke()
    for k in range(3):
        y = top + 40 + k * 40
        c.arc(bx * 0.5 * (y - top) / (18 - top) + 0, y, 8, 0, 2 * math.pi)
        c.set_source_rgb(*BUTTON); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    # collar
    for d in (-1, 1):
        c.move_to(d * 6, top + 4); c.line_to(d * 46, top - 2); c.line_to(d * 26, top + 34); c.close_path()
        c.set_source_rgb(*PURPLE_D); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()

def jacket_item(c, x, y, rot=0.0, sc=1.0, flut=0.0):
    """jacket on its own (held, flying or on Wind's head); centre at (x, y)"""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for d in (-1, 1):   # floppy sleeves
        sw = 12 * math.sin(flut + d)
        limb(c, [(d * 40, -60), (d * 78, -10 + sw), (d * 86, 50 + sw)], 22, PURPLE)
    c.translate(0, 70)
    jacket_body(c, -140, 0.0, 0.0)
    c.restore()

def zuba(c, t, x, jump=0.0, rot=0.0, drop=0.0, lh=None, rh=None, lf=None, rf=None,
         expr="happy", look=(0, 0), stars=False, squash=0.0, jacket=True, flap=0.0, hair=0.0, sweat=0.0):
    """Ep01 Zuba + jacket. flap: jacket tails blown to the right; hair: puffs blown right; sweat: drops"""
    c.save()
    hipy0 = FY - 150
    c.translate(x, hipy0 - jump + drop)
    c.rotate(rot)
    c.scale(1 + squash * 0.25, 1 - squash * 0.25)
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
    flut = math.sin(t * 30) * flap
    if jacket:
        jacket_body(c, -152 + bob, flap, flut)
    LH = (sh[0] + lh[0], sh[1] + lh[1]); RH = (sh[0] + rh[0], sh[1] + rh[1])
    acol = PURPLE if jacket else ORANGE
    limb(c, [sh, elbow(sh, LH, 25), LH], col=acol); limb(c, [sh, elbow(sh, RH, -25), RH], col=acol)
    for hnd in (LH, RH):
        c.arc(*hnd, 20, 0, 2 * math.pi); c.set_source_rgb(*ORANGE); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    hx, hy = head
    # hair puffs (blown to the right by the wind)
    c.set_source_rgb(0.25, 0.15, 0.1)
    for k, ang in enumerate((-2.2, -1.57, -0.95)):
        hw = hair * (28 + 10 * k) + hair * 8 * math.sin(t * 40 + k)
        c.arc(hx + 95 * math.cos(ang) + hw, hy + 95 * math.sin(ang) + abs(hw) * 0.15, 34, 0, 2 * math.pi); c.fill()
    c.arc(hx, hy, 105, 0, 2 * math.pi)
    c.set_source_rgb(1.0, 0.72, 0.35); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
    E1.face(c, hx, hy, t, expr, look)
    if sweat > 0:
        for k, (dx, dy) in enumerate([(-112, -40), (112, -60), (-80, -110), (95, 20)]):
            if k >= int(sweat * 4 + 0.999): continue
            ph = (t * 1.3 + k * 0.37) % 1
            sx_, sy_ = hx + dx, hy + dy + 40 * ph
            c.move_to(sx_, sy_ - 30); c.curve_to(sx_ + 20, sy_, sx_ + 17, sy_ + 17, sx_, sy_ + 17)
            c.curve_to(sx_ - 17, sy_ + 17, sx_ - 20, sy_, sx_, sy_ - 30)
            c.set_source_rgba(0.45, 0.78, 1.0, 1 - ph * 0.6); c.fill_preserve()
            c.set_source_rgba(*INK, 0.8 - ph * 0.5); c.set_line_width(3); c.stroke()
    if stars:
        for k in range(4):
            a = t * 4 + k * math.pi / 2
            E1.star(c, hx + 130 * math.cos(a), hy - 120 + 30 * math.sin(a), 26)
    c.restore()

# ---------------- Wind (a puffy cloud) ----------------
CLOUD_BLOBS = [(-110, 20, 70), (-50, -45, 85), (40, -55, 90), (115, 0, 72), (60, 50, 70), (-40, 55, 72), (0, 0, 95)]

def wind(c, t, x, y, sc=1.0, blow=0.0, expr="happy", talk=False, rot=0.0, look=(1, 0)):
    """blow 0..1: cheeks puff up and the mouth makes an O (facing right)"""
    c.save(); c.translate(x, y); c.rotate(rot)
    puff = 1 + 0.12 * blow
    c.scale(sc * puff, sc * puff)
    for bx, by, r in CLOUD_BLOBS:
        c.arc(bx, by, r + 7, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
    for bx, by, r in CLOUD_BLOBS:
        c.arc(bx, by, r, 0, 2 * math.pi); c.set_source_rgb(0.86, 0.94, 1.0); c.fill()
    c.arc(-30, -60, 40, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.8); c.fill()
    fx, fy = 30, 5
    # cheeks
    cr = 22 + 26 * blow
    c.set_source_rgba(0.55, 0.7, 1.0, 0.55 + 0.3 * blow)
    for d in (-1, 1):
        c.arc(fx + d * 62, fy + 32, cr, 0, 2 * math.pi); c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    lx, ly = look
    if expr == "tired":
        c.set_source_rgb(*INK); c.set_line_width(7)
        for d in (-1, 1):
            c.arc(fx + d * 34, fy - 8, 16, 0.15 * math.pi, 0.85 * math.pi); c.stroke()   # droopy half-closed
            c.move_to(fx + d * 34 - 18, fy - 12); c.line_to(fx + d * 34 + 18, fy - 12); c.stroke()
    elif expr in ("laugh",):
        c.set_source_rgb(*INK); c.set_line_width(7)
        for d in (-1, 1):
            c.arc(fx + d * 34, fy - 2, 16, math.pi * 1.1, math.pi * 1.9); c.stroke()
    elif expr == "grumpy":
        for d in (-1, 1):
            c.set_source_rgb(1, 1, 1); c.arc(fx + d * 34, fy - 8, 20, 0, 2 * math.pi); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
            c.arc(fx + d * 34 + lx * 7, fy - 4, 10, 0, 2 * math.pi); c.fill()
            c.set_line_width(7); c.move_to(fx + d * 14, fy - 28); c.line_to(fx + d * 54, fy - 40); c.stroke()
    else:
        blink = (t % 2.9) < 0.12
        for d in (-1, 1):
            if blink:
                c.set_source_rgb(*INK); c.set_line_width(6)
                c.move_to(fx + d * 34 - 14, fy - 8); c.line_to(fx + d * 34 + 14, fy - 8); c.stroke()
                continue
            er = 22 if expr != "surprised" else 26
            c.set_source_rgb(1, 1, 1); c.arc(fx + d * 34, fy - 8, er, 0, 2 * math.pi); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
            c.arc(fx + d * 34 + lx * 8, fy - 6 + ly * 8, 11, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(1, 1, 1); c.arc(fx + d * 34 + lx * 8 + 4, fy - 10 + ly * 8, 4, 0, 2 * math.pi); c.fill()
            if expr == "proud":   # cocky brows
                c.set_source_rgb(*INK); c.set_line_width(7)
                c.move_to(fx + d * 16, fy - 40); c.line_to(fx + d * 52, fy - 46); c.stroke()
    # mouth
    my = fy + 48
    if blow > 0.15:
        r = 10 + 10 * blow
        c.save(); c.translate(fx + 4, my - 2); c.scale(0.85, 1.0); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.3, 0.2, 0.45); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    elif expr == "tired":
        o = 10 + 6 * abs(math.sin(t * 6))
        c.save(); c.translate(fx, my); c.scale(1.2, o / 14); c.arc(0, 0, 14, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.3, 0.2, 0.45); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    elif expr == "grumpy":
        c.set_source_rgb(*INK); c.set_line_width(7)
        c.move_to(fx - 24, my + 10); c.curve_to(fx - 8, my - 6, fx + 8, my - 6, fx + 24, my + 10); c.stroke()
    else:
        op = 26 if (expr == "laugh" or talk) else 14
        if talk: op = 14 + 16 * abs(math.sin(t * 14))
        c.move_to(fx - 30, my - 8); c.curve_to(fx - 20, my + op, fx + 20, my + op, fx + 30, my - 8); c.close_path()
        c.set_source_rgb(0.3, 0.2, 0.45); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.restore()

def air_streams(c, t, x0, y0, strength, n=9, speed=1.6, alpha=0.85, reach=1100, spread=1.0):
    """white curly wind lines flowing to the right from (x0, y0)"""
    if strength <= 0.01: return
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(n):
        u = (t * speed * (0.8 + 0.4 * ((k * 7) % 5) / 4) + k * 0.137) % 1
        px = x0 + u * reach
        ty = 950 + (k / max(1, n - 1)) * 520 * spread       # height where the line crosses Zuba
        py = y0 + (ty - y0) * min(1.0, u * reach / max(1, ZX - x0)) * 0.9 + 25 * math.sin(u * 7 + k)
        L = 120 + 80 * strength
        a = alpha * min(1.0, 0.45 + strength) * math.sin(math.pi * u)
        c.move_to(px - L, py)
        c.curve_to(px - L * 0.6, py - 22, px - L * 0.3, py + 22, px, py)
        if k % 3 == 0:   # little curl at the end
            c.curve_to(px + 30, py - 10, px + 20, py - 40, px, py - 30)
        c.set_source_rgba(*INK, a * 0.5); c.set_line_width(14 + 4 * strength); c.stroke_preserve()
        c.set_source_rgba(1, 1, 1, a); c.set_line_width(8 + 4 * strength); c.stroke()

def flying_leaves(c, t, strength, t0):
    if strength <= 0.05: return
    for k in range(8):
        u = ((t - t0) * (0.7 + 0.15 * k % 3) + k * 0.13) % 1
        x = -60 + u * 1250; y = 950 + (k * 97) % 520 + 60 * math.sin(u * 9 + k)
        c.save(); c.translate(x, y); c.rotate(u * 14 + k)
        c.move_to(-22, 0); c.curve_to(-8, -16, 8, -16, 22, 0); c.curve_to(8, 16, -8, 16, -22, 0)
        c.set_source_rgba(0.3, 0.72, 0.25, min(1, strength * 1.5)); c.fill_preserve()
        c.set_source_rgba(*INK, min(1, strength * 1.5)); c.set_line_width(3); c.stroke()
        c.restore()

# ---------------- Sun ----------------
def sun_char(c, t, x, y, sc=1.0, shine=0.0, expr="happy", talk=False, shades=0.0, look=(0, 0)):
    c.save(); c.translate(x, y); c.scale(sc, sc)
    if shine > 0:   # warm glow
        for k in range(4):
            r = 140 + k * 70 + 15 * math.sin(t * 3 + k)
            c.arc(0, 0, r, 0, 2 * math.pi); c.set_source_rgba(1, 0.8, 0.25, 0.10 * shine); c.fill()
    c.save(); c.rotate(t * 0.5)
    for k in range(12):
        a = k * 2 * math.pi / 12
        r1, r2 = 108, 150 + 10 * math.sin(t * 6 + k) + 25 * shine
        c.move_to(r1 * math.cos(a - 0.12), r1 * math.sin(a - 0.12))
        c.line_to(r2 * math.cos(a), r2 * math.sin(a))
        c.line_to(r1 * math.cos(a + 0.12), r1 * math.sin(a + 0.12)); c.close_path()
        c.set_source_rgb(1.0, 0.62, 0.12); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.restore()
    c.arc(0, 0, 100, 0, 2 * math.pi); c.set_source_rgb(1.0, 0.85, 0.2); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    c.set_source_rgba(1, 0.45, 0.3, 0.5)
    for d in (-1, 1):
        c.arc(d * 58, 30, 18, 0, 2 * math.pi); c.fill()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    lx, ly = look
    if expr == "laugh":
        c.set_source_rgb(*INK); c.set_line_width(7)
        for d in (-1, 1):
            c.arc(d * 34, -12, 16, math.pi * 1.1, math.pi * 1.9); c.stroke()
    else:
        blink = (t % 3.1) < 0.12
        for d in (-1, 1):
            if blink:
                c.set_source_rgb(*INK); c.set_line_width(6)
                c.move_to(d * 34 - 14, -16); c.line_to(d * 34 + 14, -16); c.stroke(); continue
            c.set_source_rgb(1, 1, 1); c.arc(d * 34, -16, 20, 0, 2 * math.pi); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
            c.arc(d * 34 + lx * 7, -14 + ly * 7, 10, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(1, 1, 1); c.arc(d * 34 + lx * 7 + 4, -18 + ly * 7, 3.5, 0, 2 * math.pi); c.fill()
            if expr == "proud":
                c.set_source_rgb(*INK); c.set_line_width(7)
                c.move_to(d * 16, -48); c.line_to(d * 52, -54); c.stroke()
    if talk or expr == "laugh":
        op = 34 if expr == "laugh" else 16 + 18 * abs(math.sin(t * 14))
        c.move_to(-34, 26); c.curve_to(-22, 26 + op, 22, 26 + op, 34, 26); c.close_path()
        c.set_source_rgb(0.75, 0.2, 0.15); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    else:
        c.set_source_rgb(*INK); c.set_line_width(7)
        c.arc(0, 18, 34, 0.35, math.pi - 0.35); c.stroke()
    if shades > 0:   # cool sunglasses drop in from above
        dy = -140 * (1 - ease_in_out(shades))
        c.save(); c.translate(0, dy)
        for d in (-1, 1):
            c.save(); c.translate(d * 36, -16); c.scale(1.25, 0.85); c.arc(0, 0, 26, 0, 2 * math.pi); c.restore()
            c.set_source_rgb(0.12, 0.1, 0.18); c.fill()
            c.arc(d * 36 - 10, -24, 6, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.7); c.fill()
        c.move_to(-8, -18); c.line_to(8, -18); c.set_source_rgb(0.12, 0.1, 0.18); c.set_line_width(7); c.stroke()
        for d in (-1, 1):
            c.move_to(d * 68, -20); c.line_to(d * 98, -30); c.stroke()
        c.restore()
    c.restore()

# ---------------- motion helpers ----------------
def walk(t, speed=2.2):
    k = math.sin(t * speed * 2 * math.pi)
    return dict(lf=(-35 + 30 * k, 150), rf=(35 - 30 * k, 150), lh=(-90 - 20 * k, 100), rh=(90 + 20 * k, 100),
                jump=abs(k) * 10)

def blow_strength(t):
    """(strength 0..1+, phase start) of the big blows"""
    s = S
    for t0, t1, st in ((s["blow1"] + 0.3, s["blow2"] - 0.2, 0.55), (s["blow2"] + 0.3, s["blow3"] - 0.2, 0.8),
                       (s["blow3"] + 0.3, s["land"] + 0.2, 1.15)):
        if t0 <= t < t1:
            q = (t - t0) / (t1 - t0)
            return st * min(1, q / 0.12) * min(1, (1 - q) / 0.15), t0
    return 0.0, 0.0

def zuba_x(t):
    s = S
    if t < s["walk"]: return -200
    if t < s["hello"]: return lerp(-150, ZX, ease_in_out((t - s["walk"]) / (s["hello"] - s["walk"])))
    if t < s["blow2"]: return ZX + keys(t, [(s["blow1"] + 0.3, 0), (s["blow2"] - 0.3, 40)])
    if t < s["blow3"]: return ZX + keys(t, [(s["blow2"], 40), (s["blow3"] - 0.3, 130)])
    if t < s["land"] + 0.3: return ZX + 130
    return ZX + 130 - 130 * ease_in_out(clamp((t - s["land"] - 0.4) / 1.0)) if t < s["off"] else ZX

def zuba_frame(c, t):
    s = S
    x = zuba_x(t)
    if t < s["walk"]:
        return
    if t < s["hello"]:
        zuba(c, t, x, **walk(t), expr="happy", look=(1, 0))
        return
    if t < s["argue"]:
        w = math.sin(t * 2 * math.pi * 2.5) * 40
        zuba(c, t, x, rh=(130 + w, -150), expr="happy")
        return
    if t < s["blow1"]:
        # looks up at the quarrel in the sky
        look = (-1, -1) if (t % 3.2) < 1.6 or t > s["bet"] else (1, -1)
        if t < s["bet"]: look = (-1, -1) if t < 9.0 else (1, -1)
        if 10.6 <= t < s["bet"]: look = (-1 if (t * 3) % 2 < 1 else 1, -1)
        e = "surprised" if t > s["bet"] + 0.5 else "happy"
        zuba(c, t, x, expr=e, look=look, lh=(-60, 60) if t > s["easy"] else None)
        return
    st, _ = blow_strength(t)
    if t < s["blow3"]:
        hug = (-30, 20), (30, 20)    # hugging the jacket shut
        lean = -0.08 - 0.12 * st
        zuba(c, t, x, rot=lean, lh=hug[0], rh=hug[1], expr="cold" if st > 0.1 else "surprised",
             flap=st, hair=st, look=(-1, 0), lf=(-80, 150) if st > 0.5 else None)
        return
    if t < s["land"]:
        lt = t - (s["blow3"] + 0.3)
        if lt < 0:
            zuba(c, t, x, rot=-0.1, lh=(-30, 20), rh=(30, 20), expr="surprised", look=(-1, -0.5))
            return
        lift = 420 * ease_in_out(clamp(lt / 0.6))
        spin = lt * 9 if lt > 0.4 else 0
        lift += 25 * math.sin(t * 12)
        zuba(c, t, x, jump=lift, rot=spin, lh=(-30, 20), rh=(30, 20), lf=(-80, 120), rf=(70, 140),
             expr="cold", flap=st, hair=st)
        return
    if t < s["tired"]:
        p = t - s["land"]
        if p < 0.4:   # drops back down, squash
            q = p / 0.4
            zuba(c, t, x, jump=420 * (1 - q * q), lh=(-30, 20), rh=(30, 20), expr="surprised",
                 squash=0.6 if q > 0.9 else 0)
            return
        sq = max(0, 0.5 - (p - 0.4) * 3)
        zuba(c, t, x, squash=sq, lh=(-110, -40), rh=(-30, 20), expr="happy", look=(-1, -1),
             rot=0.04 * math.sin(t * 8))
        return
    if t < s["shine"]:
        zuba(c, t, x, lh=(-30, 20), rh=(30, 20), expr="happy" if t > s["turn"] else "laugh", look=(1, -1) if t > s["turn"] else (-1, -1))
        return
    if t < s["hot"]:
        q = clamp((t - s["shine"]) / 1.0)
        zuba(c, t, x, lh=(lerp(-30, -110, q), lerp(20, 90, q)),
             rh=(lerp(30, 110, q), lerp(20, 90, q)), expr="laugh" if q > 0.5 else "happy", sweat=0)
        return
    if t < s["off"]:
        fan = 30 * math.sin(t * 30)
        zuba(c, t, x, rh=(165, -150 + fan), lh=(-90, 100), expr="hot", sweat=clamp((t - s["hot"]) / 0.8))
        return
    if t < s["swing"]:   # wriggles out of the jacket
        q = (t - s["off"]) / (s["swing"] - s["off"])
        if q < 0.6:
            wr = math.sin(q * 30) * 0.08
            zuba(c, t, x, rot=wr, lh=(-110, -60), rh=(110, -60), expr="surprised", jacket=True, sweat=1)
        else:
            zuba(c, t, x, rh=(120, -190), lh=(-90, 100), expr="laugh", jacket=False, sweat=1)
            jacket_item(c, x + 130, FY - 150 - 120 - 190 - 40, rot=0.3, sc=0.75, flut=t * 9)
        return
    if t < s["toss"]:   # swings it over her head
        a = (t - s["swing"]) * 2 * math.pi * 2.0
        hx, hy = 120 * math.cos(a), -200 + 40 * math.sin(a)
        zuba(c, t, x, rh=(hx * 0.6 + 40, hy), lh=(-110, -170), expr="laugh", jacket=False, sweat=0.5,
             jump=30 * abs(math.sin(t * 8)))
        jacket_item(c, x + hx * 0.6 + 40 + 30 * math.cos(a), FY - 150 - 120 + hy - 60, rot=a, sc=0.72, flut=t * 12)
        return
    if t < s["win"]:
        q = clamp((t - s["toss"]) / 0.3)
        e = "surprised" if t < s["hat"] + 0.3 else "laugh"
        sh = 6 * math.sin(t * 30) if e == "laugh" else 0
        zuba(c, t, x, rh=(lerp(80, 120, q), lerp(-200, -170, q)) if e != "laugh" else (110, -40 + sh),
             lh=(-90, 100) if e != "laugh" else (-110, -40 + sh), expr=e, jacket=False, look=(-1, -1))
        return
    if t < s["breeze"]:
        zuba(c, t, x, jacket=False, expr="laugh" if t < s["win"] + 0.8 else "happy", look=(1, -1),
             lh=(-120, -170) if t < s["win"] + 0.8 else None, rh=(120, -170) if t < s["win"] + 0.8 else None,
             jump=40 * abs(math.sin((t - s["win"]) * 6)) if t < s["win"] + 0.8 else 0)
        return
    if t < s["lesson"]:
        lt = t - s["breeze"]
        if lt < 2.0:
            zuba(c, t, x, jacket=False, expr="laugh", hair=0.3, lh=(-120, -60), rh=(120, -60), look=(-1, -1),
                 rot=-0.05)
        else:
            k = math.sin((lt - 2.0) * 2 * math.pi)
            zuba(c, t, x, jacket=False, expr="laugh", hair=0.2, jump=40 * abs(k),
                 lh=(-120, -170 if k > 0 else 40), rh=(120, 40 if k > 0 else -170), rot=0.1 * k)
        return
    lt = t - s["lesson"]
    k = math.sin(lt * 2 * math.pi)
    zuba(c, t, x, jacket=False, expr="laugh", jump=40 * abs(k), lh=(-120, -170 if k > 0 else 40),
         rh=(120, 40 if k > 0 else -170), rot=0.1 * k)

def wind_state(t):
    s = S
    x, y = WX, WY + 12 * math.sin(t * 1.5)
    if t < s["argue"]:
        return dict(x=x, y=y, look=(1, 1) if t > s["walk"] else (1, 0))
    if t < s["bet"]:
        talk = s["argue"] < t < 9.0 or 10.6 < t < 11.1
        return dict(x=x + (40 if talk else 0) * ease_in_out(clamp((t - s["argue"]) / 0.3)), y=y,
                    expr="proud" if t < 9.0 else ("grumpy" if t < 10.6 else "proud"), talk=talk,
                    sc=1.0 + (0.08 if talk else 0), look=(1, 0))
    if t < s["blow1"]:
        talk = s["easy"] < t < s["easy"] + 1.0
        return dict(x=x, y=y, expr="proud" if talk else "happy", talk=talk, look=(1, 0.5) if not talk else (1, 0))
    if t < s["tired"]:
        st, t0 = blow_strength(t)
        # breathe in before each blow
        inhale = 0
        for b in (s["blow1"], s["blow2"], s["blow3"]):
            if b <= t < b + 0.3: inhale = (t - b) / 0.3
        sc = 1.0 + 0.15 * inhale + 0.1 * st
        return dict(x=x, y=y, blow=min(1, st + inhale * 0.6), sc=sc, rot=-0.05 * st, look=(1, 1))
    if t < s["turn"]:
        p = t - s["tired"]
        sc = lerp(1.0, 0.62, ease_in_out(clamp(p / 1.2)))
        pff = 1.0 if 26.0 < t < 26.3 else 0.0
        return dict(x=x, y=y + 40 * ease_in_out(clamp(p / 1.2)), sc=sc, expr="tired", blow=pff * 0.5)
    if t < s["hat"]:
        sc = lerp(0.62, 1.0, ease_in_out(clamp((t - s["turn"]) / 1.0)))
        return dict(x=x, y=y + 40 * (1 - ease_in_out(clamp((t - s["turn"]) / 1.0))), sc=sc,
                    expr="happy" if t < s["shine"] else "surprised", look=(1, 0.5))
    if t < s["win"]:
        return dict(x=x, y=y, expr="surprised" if t < s["hat"] + 1.2 else "laugh", look=(0, -1))
    if t < s["breeze"]:
        return dict(x=x, y=y, expr="grumpy" if t > 36.6 else "surprised", look=(1, 0))
    if t < s["lesson"]:
        lt = t - s["breeze"]
        b = 0.45 if lt < 2.0 else 0.0
        return dict(x=x, y=y, blow=b, expr="laugh" if lt >= 2.0 else "happy", look=(1, 1))
    return dict(x=x, y=y, expr="laugh")

def sun_state(t):
    s = S
    x, y = SX, SY + 10 * math.sin(t * 1.3 + 1)
    if t < s["argue"]:
        return dict(x=x, y=y, look=(-1, 1) if t > s["walk"] else (0, 0))
    if t < s["bet"]:
        talk = 9.0 < t < 10.6 or 11.1 < t < 11.6
        return dict(x=x - (40 if talk else 0), y=y, expr="proud" if talk else "happy", talk=talk, look=(-1, 0),
                    sc=1.0 + (0.08 if talk else 0))
    if t < s["easy"]:
        return dict(x=x, y=y, talk=True, look=(-1, 1))
    if t < s["turn"]:
        if t < s["tired"]:
            st, _ = blow_strength(t)
            return dict(x=x + 10 * math.sin(t * 20) * st, y=y, expr="happy", look=(-1, 1))
        return dict(x=x, y=y, expr="laugh" if t > 25.6 else "happy", look=(-1, 0))
    if t < s["shine"]:
        return dict(x=x, y=y, talk=True, expr="proud", look=(-1, 1), sc=1.05)
    shine = clamp((t - s["shine"]) / 1.0)
    if t < s["win"]:
        return dict(x=x, y=y, shine=shine, sc=1.0 + 0.15 * shine, look=(-1, 1),
                    expr="laugh" if s["hat"] + 0.3 < t else "happy")
    if t < s["breeze"]:
        sh = clamp((t - s["win"]) / 0.5)
        return dict(x=x, y=y, shine=1.0 - 0.6 * sh, sc=1.15 - 0.1 * sh, shades=sh, talk=t < s["win"] + 1.0,
                    expr="proud")
    return dict(x=x, y=y, shine=0.4, sc=1.05, shades=1.0, expr="laugh" if t > s["breeze"] + 2.0 else "happy")

def jacket_flight(c, t):
    """the tossed jacket flying up onto Wind's head, then sitting there like a hat"""
    s = S
    if t < s["toss"]: return
    hat = (WX + 20, WY - 120)
    if t < s["hat"]:
        q = (t - s["toss"]) / (s["hat"] - s["toss"])
        x0, y0 = ZX + 60, FY - 150 - 120 - 260
        x = lerp(x0, hat[0], q); y = lerp(y0, hat[1], q) - 320 * math.sin(math.pi * q)
        jacket_item(c, x, y, rot=-q * 7, sc=0.72, flut=t * 14)
        return
    # on Wind's head: follow the cloud
    st = wind_state(t)
    p = t - s["hat"]
    sq = 1 + 0.25 * math.exp(-p * 6) * math.sin(p * 30)
    sc = st.get("sc", 1.0)
    jacket_item(c, st["x"] + 20 * sc, st["y"] - 135 * sc, rot=-0.15, sc=0.66 * sc * sq, flut=t * 4 if t > s["breeze"] else 0)

# ---------------- frame ----------------
BG = None
def frame(t):
    global BG
    if BG is None: BG = M.make_background()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    st, t0 = blow_strength(t)
    sx = sy = 0
    if t >= S["blow3"] + 0.3 and t < S["land"]:
        sx = 7 * math.sin(t * 50)
    if S["land"] + 0.36 <= t < S["land"] + 0.7:
        sy = 14 * (1 - (t - S["land"] - 0.36) / 0.34) * math.sin(t * 90)
    c.translate(sx, sy)
    c.set_source_surface(BG); c.paint()
    # warm tint while the Sun shines
    warm = 0.0
    if S["shine"] <= t < S["breeze"]:
        warm = clamp((t - S["shine"]) / 1.0) * (1 - clamp((t - S["win"]) / 1.0) * 0.6)
    elif t >= S["breeze"]:
        warm = 0.4 * (1 - clamp((t - S["breeze"]) / 1.0))
    if warm > 0:
        c.set_source_rgba(1.0, 0.82, 0.3, 0.13 * warm); c.paint()
    if t < S["tired"]:
        c.set_source_rgba(0.55, 0.65, 0.85, 0.12 * st); c.paint()    # chilly blue tint
    sun_char(c, t, **{k: v for k, v in sun_state(t).items() if k not in ("x", "y")}, x=sun_state(t)["x"], y=sun_state(t)["y"])
    ws = wind_state(t)
    wind(c, t, **ws)
    jacket_flight(c, t)
    # wind blowing
    if st > 0:
        air_streams(c, t, ws["x"] + 140, ws["y"] + 50, st, n=11, speed=1.2 + st, alpha=0.9)
    if 26.0 < t < 26.6:   # the tiny tired "pfft"
        p = (t - 26.0) / 0.6
        ws_ = wind_state(t)
        c.arc(ws_["x"] + 60 + 120 * p, ws_["y"] + 40, 10 + 14 * p, 0, 2 * math.pi)
        c.set_source_rgba(1, 1, 1, 0.9 * (1 - p)); c.fill()
    zuba_frame(c, t)
    flying_leaves(c, t, st, S["blow1"])
    if S["breeze"] <= t < S["breeze"] + 2.0:
        q = (t - S["breeze"]) / 2.0
        air_streams(c, t, ws["x"] + 140, ws["y"] + 50, 0.45 * math.sin(math.pi * q), n=6, speed=0.8, alpha=0.8,
                    reach=700, spread=0.8)
        # little hearts drifting with the breeze
        for k in range(3):
            u = clamp(q * 1.4 - k * 0.2)
            if 0 < u < 1:
                hx, hy = lerp(ws["x"] + 160, ZX + 40, u), lerp(ws["y"] + 60, FY - 480, u) - 60 * math.sin(math.pi * u) + k * 30
                heart(c, hx, hy, 22, 1 - u * 0.5)
    text_layer(c, t)
    if t < 0.3:
        c.set_source_rgba(1, 1, 1, 1 - t / 0.3); c.paint()
    if t > TOTAL - 0.5:
        c.set_source_rgba(1, 1, 1, clamp((t - (TOTAL - 0.5)) / 0.5)); c.paint()
    s.flush()
    return np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4).copy()

def heart(c, x, y, r, a=1.0):
    c.move_to(x, y + r)
    c.curve_to(x - r * 1.6, y - r * 0.2, x - r * 0.6, y - r * 1.4, x, y - r * 0.4)
    c.curve_to(x + r * 0.6, y - r * 1.4, x + r * 1.6, y - r * 0.2, x, y + r)
    c.set_source_rgba(1, 0.4, 0.6, a); c.fill_preserve(); c.set_source_rgba(*INK, a); c.set_line_width(4); c.stroke()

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
    if t < s["walk"]:
        draw_text(c, "Zuba Stories", W / 2, 260, 140, scale=pop(t - 0.1, 0.5), fill=(255, 200, 40))
        draw_text(c, "The Wind", W / 2, 450, 125, scale=pop(t - 0.6, 0.4), fill=WIND_COL)
        draw_text(c, "and the Sun!", W / 2, 585, 125, scale=pop(t - 0.8, 0.4) * (1 + 0.04 * math.sin(t * 12)), fill=SUN_COL)
        return
    cap("La la la...", s["walk"] + 0.2, s["hello"], size=110, fill=ZUBA_COL)
    cap("Muraho!", s["hello"], s["argue"], size=150, fill=ZUBA_COL)
    cap("Izuba!", 6.2, s["argue"], y=480, size=100, fill=SUN_COL)
    cap("(Sun!)", 6.4, s["argue"], y=580, size=75)
    cap("I'm the", s["argue"], 9.0, size=110, fill=WIND_COL)
    cap("STRONGEST!", s["argue"] + 0.2, 9.0, y=460, size=135, fill=WIND_COL)
    cap("No, I am!", 9.0, 10.6, size=135, fill=SUN_COL)
    cap("I AM!", 10.6, 11.1, size=150, fill=WIND_COL)
    cap("I AM!", 11.1, s["bet"], y=470, size=150, fill=SUN_COL)
    cap("Let's see who can get", s["bet"], s["easy"], size=88, fill=SUN_COL)
    cap("Zuba's jacket OFF!", s["bet"] + 0.4, s["easy"], y=450, size=100, fill=SUN_COL)
    cap("Easy peasy!", s["easy"], s["blow1"], size=130, fill=WIND_COL)
    for t0, word in ((s["blow1"], "Rimwe!"), (s["blow2"], "Kabiri!"), (s["blow3"], "Gatatu!")):
        cap(word, t0, t0 + 0.9, size=130, fill=(255, 240, 140))
    cap("WHOOSH!", s["blow1"] + 0.4, s["blow2"], y=470, size=130, fill=WIND_COL)
    cap("Brrr!", s["blow1"] + 0.9, s["blow2"], y=330, size=130, fill=ZUBA_COL)
    cap("WHOOOOSH!", s["blow2"] + 0.4, s["blow3"], y=470, size=130, fill=WIND_COL)
    cap("So COLD!", s["blow2"] + 0.9, s["blow3"], y=330, size=130, fill=ZUBA_COL)
    cap("SUPER", s["blow3"] + 0.9, s["land"], y=330, size=130, fill=WIND_COL)
    cap("WHOOOOSH!", s["blow3"] + 0.4, s["land"], y=470, size=140, fill=WIND_COL)
    cap("My jacket", s["land"] + 0.3, s["tired"], size=115, fill=ZUBA_COL)
    cap("stays ON!", s["land"] + 0.5, s["tired"], y=460, size=125, fill=ZUBA_COL)
    cap("Huff... puff...", s["tired"] + 0.1, 26.0, size=110, fill=WIND_COL)
    cap("...pfft.", 26.0, s["turn"], size=110, fill=WIND_COL)
    cap("My turn!", s["turn"], s["shine"] + 0.3, size=150, fill=SUN_COL)
    cap("Ahh...", s["shine"] + 0.3, s["hot"], size=130, fill=ZUBA_COL)
    cap("nice and warm!", s["shine"] + 0.6, s["hot"], y=460, size=110, fill=ZUBA_COL)
    cap("Phew!", s["hot"], s["off"], size=140, fill=ZUBA_COL)
    cap("So HOT!", s["hot"] + 0.3, s["off"], y=470, size=130, fill=(255, 130, 90))
    cap("Jacket OFF!", s["off"], s["swing"], size=130, fill=ZUBA_COL)
    cap("WHEEE!", s["swing"], s["toss"] + 0.4, size=150, fill=ZUBA_COL)
    boom("FLOP!", s["hat"], 330, 560, 150, 100, (0.75, 0.6, 1.0), WHITE, 0.7)
    cap("Hey!", s["hat"] + 0.3, s["hat"] + 1.2, size=150, fill=WIND_COL)
    cap("Ha ha ha!", s["hat"] + 1.2, s["win"], size=135, fill=ZUBA_COL)
    cap("I WIN!", s["win"] + 0.3, 36.6, size=160, fill=SUN_COL)
    cap("Hmph!", 36.6, s["breeze"], size=150, fill=WIND_COL)
    cap("Ahh... a cool breeze!", s["breeze"] + 0.3, s["breeze"] + 2.0, size=100, fill=ZUBA_COL)
    cap("Murakoze,", s["breeze"] + 2.0, s["lesson"], size=120, fill=ZUBA_COL)
    cap("Wind!", s["breeze"] + 2.2, s["lesson"], y=460, size=130, fill=WIND_COL)
    if t >= s["lesson"]:
        p = t - s["lesson"]
        draw_text(c, "Gentle and kind", W / 2, 280, 115, scale=pop(p, 0.35), fill=GREEN_T, sw=14)
        draw_text(c, "beats rough and tough!", W / 2, 410, 95, scale=pop(p - 0.3, 0.35), fill=GREEN_T, sw=14)
        draw_text(c, "Subscribe for more", W / 2, 570, 74, scale=pop(p - 2.2, 0.35))
        draw_text(c, "Zuba Stories!", W / 2, 680, 88, scale=pop(p - 2.4, 0.35), fill=(255, 200, 40))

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
