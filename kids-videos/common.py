import math, subprocess, sys, os
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Fredoka.ttf")

# ---------- timeline ----------
T_TITLE = 4.0
T_INTRO = 4.5
T_COUNT = 3.6
N = 10
T_END = 6.0
COUNT_START = T_TITLE + T_INTRO
END_START = COUNT_START + N * T_COUNT
TOTAL = END_START + T_END
FALL = 0.8  # seconds for banana to fall

NUMS = [("One", "Rimwe"), ("Two", "Kabiri"), ("Three", "Gatatu"), ("Four", "Kane"),
        ("Five", "Gatanu"), ("Six", "Gatandatu"), ("Seven", "Karindwi"),
        ("Eight", "Umunani"), ("Nine", "Icyenda"), ("Ten", "Icumi")]

ORANGE = (1.0, 0.55, 0.1)
INK = (0.18, 0.12, 0.25)

# ---------- text helpers (Pillow -> cairo surface) ----------
_cache = {}
def text_surface(txt, size, fill=(255, 255, 255), stroke=(46, 31, 64), sw=10, weight=700):
    key = (txt, size, fill, stroke, sw, weight)
    if key in _cache:
        return _cache[key]
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([100, weight])
    except Exception:
        pass
    l, t, r, b = f.getbbox(txt, stroke_width=sw)
    im = Image.new("RGBA", (r - l + 8, b - t + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((4 - l, 4 - t), txt, font=f, fill=fill + (255,), stroke_width=sw, stroke_fill=stroke + (255,))
    a = np.asarray(im).astype(np.uint16)
    al = a[..., 3:4]
    pm = (a[..., :3] * al // 255).astype(np.uint8)
    bgra = np.dstack([pm[..., 2], pm[..., 1], pm[..., 0], a[..., 3].astype(np.uint8)])
    bgra = np.ascontiguousarray(bgra)
    h, w = bgra.shape[:2]
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    buf = np.zeros((h, stride // 4, 4), np.uint8)
    buf[:, :w] = bgra
    surf = cairo.ImageSurface.create_for_data(memoryview(buf.reshape(-1)), cairo.FORMAT_ARGB32, w, h, stride)
    _cache[key] = (surf, w, h, buf)
    return _cache[key]

def draw_text(ctx, txt, cx, cy, size, scale=1.0, alpha=1.0, **kw):
    if scale <= 0.01 or alpha <= 0.01:
        return
    surf, w, h, _ = text_surface(txt, size, **kw)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    ctx.set_source_surface(surf, -w / 2, -h / 2)
    ctx.paint_with_alpha(alpha)
    ctx.restore()

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out_back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ease_in_out(x):
    x = clamp(x); return x * x * (3 - 2 * x)
def pop(t, dur=0.35):
    return ease_out_back(t / dur) if t > 0 else 0.0

# ---------- static background ----------
def make_background():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, 1500)
    g.add_color_stop_rgb(0, 0.45, 0.78, 1.0)
    g.add_color_stop_rgb(1, 0.82, 0.94, 1.0)
    c.set_source(g); c.paint()
    # clouds
    for (x, y, sc) in [(820, 820, 1.0), (180, 1120, 0.7), (900, 1180, 0.6)]:
        c.set_source_rgb(1, 1, 1)
        for dx, dy, r in [(-60, 10, 45), (0, -15, 60), (60, 10, 45), (0, 20, 45)]:
            c.arc(x + dx * sc, y + dy * sc, r * sc, 0, 2 * math.pi); c.fill()
    # back hill
    c.set_source_rgb(0.47, 0.8, 0.35)
    c.move_to(0, 1380); c.curve_to(300, 1250, 700, 1300, 1080, 1220); c.line_to(1080, H); c.line_to(0, H); c.fill()
    # front ground
    c.set_source_rgb(0.33, 0.7, 0.25)
    c.move_to(0, 1500); c.curve_to(350, 1460, 750, 1480, 1080, 1450); c.line_to(1080, H); c.line_to(0, H); c.fill()
    # grass tufts
    c.set_source_rgb(0.25, 0.58, 0.18); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for gx in range(40, 1080, 95):
        gy = 1560 + (gx * 37 % 60)
        for a in (-0.4, 0, 0.4):
            c.move_to(gx, gy); c.line_to(gx + 30 * math.sin(a), gy - 30 * math.cos(a)); c.stroke()
    # little flowers
    for i, fx in enumerate(range(90, 1080, 210)):
        fy = 1640 + (i * 53 % 80)
        col = [(1, 0.4, 0.6), (1, 0.9, 0.2), (0.7, 0.5, 1.0)][i % 3]
        c.set_source_rgb(*col)
        for k in range(5):
            a = k * 2 * math.pi / 5
            c.arc(fx + 14 * math.cos(a), fy + 14 * math.sin(a), 10, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 0.85, 0.3); c.arc(fx, fy, 8, 0, 2 * math.pi); c.fill()
    # banana tree trunk
    c.set_source_rgb(0.55, 0.42, 0.22)
    c.move_to(230, 1520); c.curve_to(240, 1250, 260, 1050, 275, 860)
    c.line_to(345, 860); c.curve_to(340, 1050, 330, 1250, 330, 1520); c.close_path(); c.fill()
    c.set_source_rgb(0.45, 0.33, 0.16); c.set_line_width(5)
    for yy in range(920, 1500, 70):
        c.move_to(250, yy); c.curve_to(280, yy + 15, 300, yy + 15, 330, yy); c.stroke()
    # leaves
    def leaf(ang, length, col):
        c.save(); c.translate(310, 870); c.rotate(ang)
        c.set_source_rgb(*col)
        c.move_to(0, 0); c.curve_to(length * 0.3, -110, length * 0.8, -90, length, 10)
        c.curve_to(length * 0.7, 40, length * 0.3, 40, 0, 0); c.fill()
        c.set_source_rgb(0.15, 0.45, 0.12); c.set_line_width(5)
        c.move_to(0, 0); c.curve_to(length * 0.4, -40, length * 0.7, -30, length, 10); c.stroke()
        c.restore()
    for ang, ln, col in [(-2.6, 330, (0.2, 0.62, 0.2)), (-0.5, 340, (0.2, 0.62, 0.2)),
                         (-1.9, 300, (0.28, 0.72, 0.25)), (-1.2, 310, (0.28, 0.72, 0.25)),
                         (-3.0, 260, (0.24, 0.66, 0.22)), (-0.1, 260, (0.24, 0.66, 0.22))]:
        leaf(ang, ln, col)
    # banana stalk
    s.flush()
    return s

# ---------- shapes ----------
def banana(c, x, y, ang=0.0, sc=1.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(sc, sc)
    c.move_to(-55, -10)
    c.curve_to(-30, 40, 30, 40, 55, -10)
    c.curve_to(30, 15, -30, 15, -55, -10)
    c.close_path()
    c.set_source_rgb(1.0, 0.86, 0.15); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(5); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    c.set_source_rgb(0.4, 0.3, 0.1)
    c.arc(-55, -10, 6, 0, 2 * math.pi); c.fill()
    c.arc(55, -10, 6, 0, 2 * math.pi); c.fill()
    c.restore()

# bunch positions on tree (relative to tree), basket stack positions
BUNCH = [(400 + ((i % 2) * 2 - 1) * 45, 960 + (i // 2) * 34, ((i % 2) * 2 - 1) * 0.5) for i in range(N)]
BASKET_X, BASKET_Y = 790, 1440
STACK = []
for i in range(N):
    row = i // 4 if i < 8 else 2
    col = i % 4 if i < 8 else i - 8
    per = 4 if i < 8 else 2
    sx = BASKET_X + (col - (per - 1) / 2) * 62
    sy = BASKET_Y - 40 - row * 32
    STACK.append((sx, sy, -0.15 + 0.1 * col))

def basket_back(c):
    c.set_source_rgb(0.62, 0.38, 0.15)
    c.save(); c.translate(BASKET_X, BASKET_Y - 40); c.scale(1, 0.3)
    c.arc(0, 0, 150, 0, 2 * math.pi); c.restore(); c.fill()

def basket_front(c):
    x, y = BASKET_X, BASKET_Y
    c.move_to(x - 155, y - 40); c.line_to(x + 155, y - 40); c.line_to(x + 120, y + 70)
    c.line_to(x - 120, y + 70); c.close_path()
    c.set_source_rgb(0.82, 0.55, 0.25); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.set_source_rgb(0.65, 0.4, 0.15); c.set_line_width(5)
    for k in range(1, 3):
        yy = y - 40 + k * 37
        c.move_to(x - 155 + k * 12, yy); c.line_to(x + 155 - k * 12, yy); c.stroke()
    c.set_source_rgb(0.9, 0.62, 0.3)
    c.save(); c.translate(x, y - 40); c.scale(1, 0.18)
    c.arc(0, 0, 158, math.pi, 2 * math.pi); c.restore()
    c.set_line_width(14); c.stroke()

def zuba(c, x, feet_y, t, pose="stand", jump=0.0, look=0.0):
    """Chubby colourful stickman. pose: stand, wave, cheer, dance"""
    c.save()
    bob = math.sin(t * 2 * math.pi * 1.2) * 4
    y = feet_y - jump
    hip = (x, y - 150)
    neck = (x, y - 300 + bob)
    head_c = (x, y - 390 + bob)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    def limb(pts, col=ORANGE):
        c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.set_source_rgb(*INK); c.set_line_width(34); c.stroke_preserve()
        c.set_source_rgb(*col); c.set_line_width(22); c.stroke()
    # legs
    if pose == "dance":
        k = math.sin(t * 2 * math.pi * 2)
        lfoot = (x - 60 - 20 * k, y); rfoot = (x + 60 - 20 * k, y - max(0, 30 * k))
    elif jump > 1:
        lfoot = (x - 50, y - 20); rfoot = (x + 50, y - 20)
    else:
        lfoot = (x - 55, y); rfoot = (x + 55, y)
    limb([lfoot, ((lfoot[0] + hip[0]) / 2 - 5, (lfoot[1] + hip[1]) / 2), hip])
    limb([rfoot, ((rfoot[0] + hip[0]) / 2 + 5, (rfoot[1] + hip[1]) / 2), hip])
    # shoes
    c.set_source_rgb(0.2, 0.45, 0.95)
    for f, d in ((lfoot, -1), (rfoot, 1)):
        c.save(); c.translate(f[0] + d * 12, f[1] + 4); c.scale(1.5, 1)
        c.arc(0, 0, 17, 0, 2 * math.pi); c.restore(); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(4); c.stroke(); c.set_source_rgb(0.2, 0.45, 0.95)
    # body (thick)
    c.move_to(*hip); c.line_to(*neck)
    c.set_source_rgb(*INK); c.set_line_width(64); c.stroke_preserve()
    c.set_source_rgb(*ORANGE); c.set_line_width(50); c.stroke()
    # arms
    sh = (x, neck[1] + 30)
    if pose == "wave":
        w = math.sin(t * 2 * math.pi * 2.5) * 0.5
        rhand = (sh[0] + 120 + 50 * math.sin(w), sh[1] - 140)
        relb = (sh[0] + 100, sh[1] - 40)
        lhand = (sh[0] - 90, sh[1] + 110); lelb = (sh[0] - 70, sh[1] + 50)
    elif pose == "cheer":
        w = math.sin(t * 2 * math.pi * 3) * 15
        rhand = (sh[0] + 110 + w, sh[1] - 160); relb = (sh[0] + 90, sh[1] - 60)
        lhand = (sh[0] - 110 - w, sh[1] - 160); lelb = (sh[0] - 90, sh[1] - 60)
    elif pose == "dance":
        k = math.sin(t * 2 * math.pi * 2)
        rhand = (sh[0] + 130, sh[1] - 60 - 90 * k); relb = (sh[0] + 80, sh[1] - 10)
        lhand = (sh[0] - 130, sh[1] - 60 + 90 * k); lelb = (sh[0] - 80, sh[1] - 10)
    elif pose == "point":
        rhand = (sh[0] + 150, sh[1] - 120); relb = (sh[0] + 85, sh[1] - 50)
        lhand = (sh[0] - 90, sh[1] + 110); lelb = (sh[0] - 70, sh[1] + 50)
    else:
        rhand = (sh[0] + 90, sh[1] + 110); relb = (sh[0] + 70, sh[1] + 50)
        lhand = (sh[0] - 90, sh[1] + 110); lelb = (sh[0] - 70, sh[1] + 50)
    limb([sh, lelb, lhand]); limb([sh, relb, rhand])
    for hnd in (lhand, rhand):
        c.arc(*hnd, 20, 0, 2 * math.pi); c.set_source_rgb(*ORANGE); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    # head
    hx, hy = head_c
    c.arc(hx, hy, 105, 0, 2 * math.pi)
    c.set_source_rgb(1.0, 0.72, 0.35); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
    # hair puffs
    c.set_source_rgb(0.25, 0.15, 0.1)
    for ang in (-2.2, -1.57, -0.95):
        c.arc(hx + 95 * math.cos(ang), hy + 95 * math.sin(ang), 34, 0, 2 * math.pi); c.fill()
    # cheeks
    c.set_source_rgba(1, 0.4, 0.4, 0.5)
    c.arc(hx - 58, hy + 30, 18, 0, 2 * math.pi); c.fill()
    c.arc(hx + 58, hy + 30, 18, 0, 2 * math.pi); c.fill()
    # eyes (blink)
    blink = (t % 3.3) < 0.12
    ex = look * 10
    for d in (-1, 1):
        if blink:
            c.set_source_rgb(*INK); c.set_line_width(7)
            c.move_to(hx + d * 38 - 16, hy - 10); c.line_to(hx + d * 38 + 16, hy - 10); c.stroke()
        else:
            c.set_source_rgb(1, 1, 1); c.arc(hx + d * 38, hy - 12, 24, 0, 2 * math.pi); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
            c.arc(hx + d * 38 + ex, hy - 8, 13, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(1, 1, 1); c.arc(hx + d * 38 + ex + 5, hy - 13, 4.5, 0, 2 * math.pi); c.fill()
    # mouth: big smile
    c.set_source_rgb(0.75, 0.15, 0.2)
    c.move_to(hx - 42, hy + 30); c.curve_to(hx - 30, hy + 85, hx + 30, hy + 85, hx + 42, hy + 30)
    c.close_path(); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.restore()

def sun(c, t):
    x, y = 930, 1000
    c.save(); c.translate(x, y); c.rotate(t * 0.4)
    c.set_source_rgb(1.0, 0.8, 0.1); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(10):
        a = k * 2 * math.pi / 10
        c.move_to(95 * math.cos(a), 95 * math.sin(a)); c.line_to(135 * math.cos(a), 135 * math.sin(a)); c.stroke()
    c.restore()
    c.arc(x, y, 80, 0, 2 * math.pi); c.set_source_rgb(1.0, 0.85, 0.2); c.fill()
    c.set_source_rgb(*INK); c.set_line_width(5)
    c.arc(x - 25, y - 10, 7, 0, 2 * math.pi); c.fill(); c.arc(x + 25, y - 10, 7, 0, 2 * math.pi); c.fill()
    c.arc(x, y + 10, 30, 0.3, math.pi - 0.3); c.stroke()

def confetti(c, t, t0):
    rng = np.random.default_rng(7)
    cols = [(1, 0.3, 0.4), (1, 0.85, 0.1), (0.3, 0.6, 1), (0.5, 0.85, 0.3), (0.8, 0.4, 1)]
    dt = t - t0
    for i in range(70):
        x0 = rng.uniform(0, W); sp = rng.uniform(250, 500); ph = rng.uniform(0, 6)
        yy = -50 + ((dt * sp + rng.uniform(0, 1900)) % 2000) - 50
        xx = x0 + 40 * math.sin(dt * 2 + ph)
        c.save(); c.translate(xx, yy); c.rotate(dt * 3 + ph)
        c.set_source_rgb(*cols[i % 5]); c.rectangle(-10, -6, 20, 12); c.fill(); c.restore()

# ---------- frame ----------
BG = None
def frame(t):
    global BG
    if BG is None: BG = make_background()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_source_surface(BG); c.paint()
    sun(c, t)

    # how many bananas fallen / falling
    landed = 0; falling = None
    if t >= COUNT_START:
        k = int((t - COUNT_START) // T_COUNT)
        lt = (t - COUNT_START) - k * T_COUNT
        if k >= N: landed = N
        else:
            landed = k + (1 if lt >= FALL else 0)
            if lt < FALL: falling = (k, lt / FALL)
    # bananas still on tree
    for i in range(N):
        if i < landed or (falling and falling[0] == i): continue
        bx, by, ba = BUNCH[i]
        wig = 0.04 * math.sin(t * 2 + i)
        banana(c, bx, by, ba + 1.57 + wig, 0.8)
    basket_back(c)
    for i in range(landed):
        sx, sy, sa = STACK[i]
        banana(c, sx, sy, sa, 0.9)
    if falling:
        i, p = falling
        bx, by, ba = BUNCH[i]; sx, sy, sa = STACK[i]
        # arc
        x = bx + (sx - bx) * p
        y = by + (sy - by) * (p * p) - 260 * math.sin(math.pi * p) * 0.6
        banana(c, x, y, (ba + 1.57) * (1 - p) + sa * p + 6.28 * p, 0.8 + 0.1 * p)
    basket_front(c)

    # Zuba
    zx = 560
    if t < T_TITLE:
        zuba(c, zx, 1530, t, "wave")
    elif t < COUNT_START:
        zuba(c, zx, 1530, t, "point" if (t - T_TITLE) > 2.2 else "wave", look=-1 if (t - T_TITLE) > 2.2 else 0)
    elif t < END_START:
        lt = (t - COUNT_START) % T_COUNT
        j = 0.0
        if FALL <= lt < FALL + 0.5:
            j = 90 * math.sin(math.pi * (lt - FALL) / 0.5)
        zuba(c, zx, 1530, t, "cheer" if FALL <= lt < FALL + 1.2 else "stand", jump=j,
             look=1 if lt < FALL else 0)
    else:
        zuba(c, zx, 1530, t, "dance")

    # ---- text layer ----
    if t < T_TITLE:
        a = clamp(t / 0.3)
        draw_text(c, "Zuba Stories", W / 2, 300, 150, scale=pop(t - 0.1, 0.5), fill=(255, 200, 40))
        draw_text(c, "Zuba Counts", W / 2, 520, 110, scale=pop(t - 0.6, 0.4))
        draw_text(c, "the Bananas!", W / 2, 650, 110, scale=pop(t - 0.8, 0.4))
        draw_text(c, "Zuba abara ibitoki", W / 2, 800, 72, scale=pop(t - 1.2, 0.4), fill=(255, 240, 140))
    elif t < COUNT_START:
        lt = t - T_TITLE
        if lt < 2.2:
            draw_text(c, "Hello! I'm Zuba!", W / 2, 330, 100, scale=pop(lt, 0.35))
            draw_text(c, "Muraho! Ndi Zuba!", W / 2, 470, 78, scale=pop(lt - 0.2, 0.35), fill=(255, 240, 140))
        else:
            draw_text(c, "Let's count bananas!", W / 2, 330, 92, scale=pop(lt - 2.2, 0.35))
            draw_text(c, "Reka tubare ibitoki!", W / 2, 470, 78, scale=pop(lt - 2.4, 0.35), fill=(255, 240, 140))
    elif t < END_START:
        k = int((t - COUNT_START) // T_COUNT)
        lt = (t - COUNT_START) - k * T_COUNT
        en, rw = NUMS[k]
        if lt >= FALL:
            pt = lt - FALL
            fade = 1 - clamp((lt - (T_COUNT - 0.25)) / 0.25)
            draw_text(c, str(k + 1), W / 2, 330, 300, scale=pop(pt, 0.4) * fade, fill=(255, 210, 40), sw=16)
            draw_text(c, en, W / 2, 560, 120, scale=pop(pt - 0.25, 0.35) * fade)
            draw_text(c, rw, W / 2, 700, 110, scale=pop(pt - 0.5, 0.35) * fade, fill=(255, 240, 140))
        # small counter tracker
        cnt = k + (1 if lt >= FALL else 0)
        if cnt > 0:
            draw_text(c, f"{cnt} / 10", 820, 1280, 60, fill=(255, 255, 255), sw=8)
    else:
        lt = t - END_START
        confetti(c, t, END_START)
        draw_text(c, "Yay! 10 bananas!", W / 2, 300, 100, scale=pop(lt, 0.4), fill=(255, 210, 40))
        draw_text(c, "Yego! Ibitoki icumi!", W / 2, 430, 80, scale=pop(lt - 0.25, 0.4), fill=(255, 240, 140))
        draw_text(c, "Count again with Zuba!", W / 2, 620, 70, scale=pop(lt - 2.0, 0.4))
        draw_text(c, "Subscribe for more!", W / 2, 740, 70, scale=pop(lt - 2.4, 0.4), fill=(140, 230, 255))

    # fade in/out
    if t < 0.3:
        c.set_source_rgba(1, 1, 1, 1 - t / 0.3); c.paint()
    if t > TOTAL - 0.5:
        c.set_source_rgba(1, 1, 1, clamp((t - (TOTAL - 0.5)) / 0.5)); c.paint()
    s.flush()
    buf = np.frombuffer(s.get_data(), np.uint8).reshape(H, W, 4)
    return buf

def render_scene(name, t0, t1):
    tmp = f"{name}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "19",
                          "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    n0 = round(t0 * FPS); n1 = round(t1 * FPS)
    for n in range(n0, n1):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, f"{name}.mp4")
    else:
        sys.exit("ffmpeg failed " + name)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        for tt in [float(x) for x in sys.argv[2:]]:
            buf = frame(tt)
            im = Image.fromarray(buf[..., [2, 1, 0]].copy())
            im.save(f"still_{tt:.1f}.png")
    elif mode == "scene":
        render_scene(sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))
    elif mode == "info":
        print(TOTAL, COUNT_START, END_START)


# =====================================================================
# Recurring cast added in Ep 2: Hare (Pip) and Tortoise (Kobe).
# Keep these looking the same in later episodes.
# =====================================================================
HARE_DEF = (0.80, 0.76, 0.90)   # Pip: soft lavender-grey fur
BAKAME = (0.86, 0.62, 0.38)     # Bakame (Ep 3): caramel-brown fur
BAKAME_SCARF = (0.2, 0.65, 0.95)  # Bakame's sky-blue scarf
HARE_DARK = (0.64, 0.59, 0.76)
PINK = (1.0, 0.62, 0.74)
SHELL = (0.36, 0.64, 0.26)
SHELL_DARK = (0.22, 0.46, 0.16)
TSKIN = (0.66, 0.88, 0.42)

def thick(c, pts, col, w=22):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.set_source_rgb(*INK); c.set_line_width(w + 12); c.stroke_preserve()
    c.set_source_rgb(*col); c.set_line_width(w); c.stroke()

def bend_pt(a, b, bend):
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1
    return (mx - dy / L * bend, my + dx / L * bend)

def cartoon_eyes(c, hx, hy, t, expr, look=(0, 0), sep=34, r=22):
    lx, ly = look
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(*INK); c.set_line_width(7)
    if expr == "sleep":
        for d in (-1, 1):
            c.new_sub_path(); c.arc(hx + d * sep, hy - 14, r * 0.7, 0.15 * math.pi, 0.85 * math.pi); c.stroke()
        return
    if expr in ("laugh", "proud"):
        for d in (-1, 1):
            c.new_sub_path(); c.arc(hx + d * sep, hy - 4, r * 0.75, 1.1 * math.pi, 1.9 * math.pi); c.stroke()
        return
    if expr == "dizzy":
        c.set_line_width(5)
        for d in (-1, 1):
            cx, cy = hx + d * sep, hy - 10
            for k in range(26):
                a = k * 0.45 + t * 8 * d; rr = 2 + k * r / 30
                (c.move_to if k == 0 else c.line_to)(cx + rr * math.cos(a), cy + rr * math.sin(a))
            c.stroke()
        return
    blink = (t % 3.1) < 0.12 and expr != "surprised"
    er = r * 1.3 if expr == "surprised" else r
    for d in (-1, 1):
        if blink:
            c.set_source_rgb(*INK); c.set_line_width(7)
            c.move_to(hx + d * sep - 14, hy - 10); c.line_to(hx + d * sep + 14, hy - 10); c.stroke()
        else:
            c.set_source_rgb(1, 1, 1); c.arc(hx + d * sep, hy - 10, er, 0, 2 * math.pi); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
            pr = er * 0.52
            c.arc(hx + d * sep + lx * er * 0.4, hy - 8 + ly * er * 0.4, pr, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(1, 1, 1)
            c.arc(hx + d * sep + lx * er * 0.4 + pr * 0.4, hy - 12 + ly * er * 0.4, pr * 0.35, 0, 2 * math.pi); c.fill()

def hare(c, t, x, feet_y, facing=1, jump=0.0, rot=0.0, drop=0.0, lh=None, rh=None, lf=None, rf=None,
         expr="happy", look=(0, 0), squash=0.0, ears=0.0, talk=False, fur=None, scarf=None):
    """Pip the hare: chubby lavender stickman-hare. Offsets are for facing right.
    ears: 0 = up, 1 = floppy/droopy. fur/scarf: recolour (Bakame = BAKAME fur + BAKAME_SCARF)."""
    HARE = fur or HARE_DEF
    c.save()
    c.translate(x, feet_y - 120 - jump + drop)
    c.rotate(rot)
    c.scale(facing * (1 + squash * 0.25), 1 - squash * 0.25)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    bob = math.sin(t * 2 * math.pi * 1.3) * 4
    neck = (0, -130 + bob); sh = (0, -105 + bob); head = (8, -215 + bob)
    lf = lf or (-40, 120); rf = rf or (40, 120)
    lh = lh or (-75, 95); rh = rh or (75, 95)
    # tail
    c.set_source_rgb(1, 1, 1); c.arc(-42, -8, 26, 0, 2 * math.pi); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    # legs + long feet
    for f, b in ((lf, -10), (rf, 10)):
        thick(c, [(0, 0), bend_pt((0, 0), f, b), f], HARE)
    for f in (lf, rf):
        c.save(); c.translate(f[0] + 22, f[1] + 2); c.scale(2.0, 0.9)
        c.arc(0, 0, 19, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*HARE); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    # body
    c.move_to(0, 0); c.line_to(*neck)
    c.set_source_rgb(*INK); c.set_line_width(72); c.stroke_preserve()
    c.set_source_rgb(*HARE); c.set_line_width(58); c.stroke()
    c.save(); c.translate(8, -62); c.scale(0.7, 1.15); c.arc(0, 0, 30, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(1, 1, 1); c.fill()
    # arms
    LH = (sh[0] + lh[0], sh[1] + lh[1]); RH = (sh[0] + rh[0], sh[1] + rh[1])
    thick(c, [sh, bend_pt(sh, LH, 22), LH], HARE, 20); thick(c, [sh, bend_pt(sh, RH, -22), RH], HARE, 20)
    for hnd in (LH, RH):
        c.arc(*hnd, 18, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    if scarf:
        c.save(); c.translate(0, -128 + bob); c.scale(1, 0.45); c.arc(0, 0, 44, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*scarf); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        sw = math.sin(t * 7) * 8
        c.move_to(-20, -125 + bob); c.line_to(-62, -95 + bob + sw); c.line_to(-40, -82 + bob + sw); c.close_path()
        c.set_source_rgb(*scarf); c.fill_preserve(); c.set_source_rgb(*INK); c.stroke()
    hx, hy = head
    # ears
    for k, base in ((-1, -0.35), (1, 0.15)):
        wob = math.sin(t * 5 + k) * 0.05
        a = base + wob + ears * (1.5 if k < 0 else 1.1) * (-1 if k < 0 else 1)
        c.save(); c.translate(hx + k * 30, hy - 60); c.rotate(a)
        c.save(); c.scale(0.38, 1); c.arc(0, -95, 100, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*HARE); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
        c.save(); c.scale(0.2, 1); c.arc(0, -95, 75, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*PINK); c.fill(); c.restore()
    # head
    c.arc(hx, hy, 88, 0, 2 * math.pi)
    c.set_source_rgb(*HARE); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    fx = hx + 14
    c.set_source_rgba(1, 0.45, 0.55, 0.5)
    c.arc(fx - 52, hy + 28, 15, 0, 2 * math.pi); c.fill(); c.arc(fx + 52, hy + 28, 15, 0, 2 * math.pi); c.fill()
    cartoon_eyes(c, fx, hy - 8, t, expr, look, sep=32, r=21)
    # muzzle: nose, teeth, mouth, whiskers
    my = hy + 28
    c.set_source_rgb(*INK); c.set_line_width(3)
    for d in (-1, 1):
        for k in (-1, 0, 1):
            c.move_to(fx + d * 30, my + k * 8); c.line_to(fx + d * 75, my + k * 16); c.stroke()
    if expr in ("surprised",) or (talk and (t * 7) % 2 < 1):
        c.set_source_rgb(0.75, 0.15, 0.2); c.save(); c.translate(fx, my + 30); c.scale(1, 1.25)
        c.arc(0, 0, 18, 0, 2 * math.pi); c.restore(); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    elif expr == "sleep":
        c.set_source_rgb(*INK); c.set_line_width(5)
        c.arc(fx, my + 22, 10, 0, 2 * math.pi); c.stroke()
    else:
        c.set_source_rgb(1, 1, 1)
        c.rectangle(fx - 13, my + 10, 12, 20); c.rectangle(fx + 1, my + 10, 12, 20); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
        c.set_line_width(5)
        c.move_to(fx - 30, my + 8); c.curve_to(fx - 15, my + 22, fx - 5, my + 14, fx, my + 8)
        c.curve_to(fx + 5, my + 14, fx + 15, my + 22, fx + 30, my + 8); c.stroke()
    c.move_to(fx - 11, my - 2); c.line_to(fx + 11, my - 2); c.line_to(fx, my + 10); c.close_path()
    c.set_source_rgb(*PINK); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.restore()

def tortoise(c, t, x, feet_y, facing=1, walk=None, expr="happy", look=(0, 0), squash=0.0, jump=0.0,
             talk=False, neck=1.0):
    """Kobe the tortoise: round green shell, red headband. walk = phase (seconds) or None."""
    c.save()
    c.translate(x, feet_y - jump)
    c.scale(facing * (1 + squash * 0.2), 1 - squash * 0.2)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    ph = walk if walk is not None else None
    bob = 4 * abs(math.sin(ph * math.pi * 2)) if ph is not None else 0
    def leg(lx, k, col):
        lift = 0
        if ph is not None:
            s = math.sin(ph * 2 * math.pi + k)
            lift = max(0, s) * 26; lx += math.cos(ph * 2 * math.pi + k) * 14
        c.save(); c.translate(lx, -40 - lift)
        c.move_to(-26, 0); c.line_to(-24, 36); c.curve_to(-24, 46, 24, 46, 24, 36); c.line_to(26, 0); c.close_path()
        c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
        c.restore()
    dark = (TSKIN[0] * 0.8, TSKIN[1] * 0.8, TSKIN[2] * 0.8)
    leg(-95, math.pi, dark); leg(75, 0, dark)
    c.translate(0, -bob)
    # tail
    c.move_to(-150, -70); c.line_to(-195, -55); c.line_to(-148, -45); c.close_path()
    c.set_source_rgb(*TSKIN); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    # neck + head
    hx, hy = 150 + 45 * neck, -110 - 20 * neck
    thick(c, [(110, -70), (hx - 30, hy + 20)], TSKIN, 40)
    c.translate(0, bob)
    leg(-60, 0, TSKIN); leg(110, math.pi, TSKIN)
    c.translate(0, -bob)
    # shell
    c.save(); c.translate(0, -62); c.scale(1.0, 0.95)
    c.move_to(-160, 0); c.curve_to(-160, -190, 160, -190, 160, 0); c.close_path(); c.restore()
    c.set_source_rgb(*SHELL); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    # shell pattern
    c.set_source_rgb(*SHELL_DARK)
    for px, py, r in [(0, -150, 34), (-80, -112, 28), (80, -112, 28), (-40, -95, 0), (0, -90, 0)]:
        if r == 0: continue
        c.move_to(px + r, py)
        for k in range(1, 6):
            a = k * math.pi / 3; c.line_to(px + r * math.cos(a), py + r * 0.85 * math.sin(a))
        c.close_path(); c.fill()
    # shell rim
    c.rectangle(-168, -72, 336, 22)
    c.set_source_rgb(0.95, 0.78, 0.3); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    # head
    c.arc(hx, hy, 56, 0, 2 * math.pi)
    c.set_source_rgb(*TSKIN); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    # red headband
    c.save(); c.arc(hx, hy, 56, 0, 2 * math.pi); c.clip()
    c.rectangle(hx - 60, hy - 50, 120, 20); c.set_source_rgb(0.92, 0.2, 0.25); c.fill(); c.restore()
    c.set_source_rgb(0.92, 0.2, 0.25); c.set_line_width(9)
    sw_ = math.sin(t * 6) * 8
    c.move_to(hx - 50, hy - 40); c.line_to(hx - 85, hy - 55 + sw_); c.stroke()
    c.move_to(hx - 50, hy - 40); c.line_to(hx - 80, hy - 25 + sw_); c.stroke()
    c.set_source_rgba(1, 0.45, 0.5, 0.5); c.arc(hx + 28, hy + 18, 11, 0, 2 * math.pi); c.fill()
    cartoon_eyes(c, hx + 8, hy - 2, t, expr, look, sep=20, r=15)
    if expr == "surprised" or (talk and (t * 6) % 2 < 1):
        c.set_source_rgb(0.75, 0.15, 0.2); c.arc(hx + 12, hy + 28, 11, 0, 2 * math.pi); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    elif expr == "shh":
        c.set_source_rgb(*INK); c.set_line_width(5)
        c.save(); c.translate(hx + 12, hy + 28); c.scale(1, 0.7); c.arc(0, 0, 8, 0, 2 * math.pi); c.restore(); c.stroke()
    else:
        c.set_source_rgb(*INK); c.set_line_width(5)
        c.new_sub_path(); c.arc(hx + 10, hy + 14, 20, 0.2 * math.pi, 0.85 * math.pi); c.stroke()
    c.restore()


# =====================================================================
# Added in Ep 3: Fisi the hyena (sandy fur, brown spots, spiky mane).
# =====================================================================
HY = (0.93, 0.78, 0.45)
HY_DARK = (0.50, 0.33, 0.20)
HY_SNOUT = (0.99, 0.89, 0.64)

def hyena(c, t, x, feet_y, facing=1, jump=0.0, rot=0.0, drop=0.0, lh=None, rh=None, lf=None, rf=None,
          expr="happy", look=(0, 0), squash=0.0, talk=False, brow=None, ears=0.0):
    """Fisi the hyena. expr: happy, grin, laugh, surprised, sad, eat, dizzy, sleep.
    brow: None / 'angry' / 'sad'. ears: 0 up, 1 droopy. Offsets for facing right."""
    c.save()
    c.translate(x, feet_y - 150 - jump + drop)
    c.rotate(rot)
    c.scale(facing * (1 + squash * 0.25), 1 - squash * 0.25)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    bob = math.sin(t * 2 * math.pi * 1.4) * 4
    neck = (0, -150 + bob); sh = (0, -120 + bob); hx, hy = (12, -255 + bob)
    lf = lf or (-55, 150); rf = rf or (55, 150)
    lh = lh or (-85, 105); rh = rh or (85, 105)
    # bushy tail
    sw = math.sin(t * 6) * 6
    for k, r in enumerate((22, 26, 30)):
        c.arc(-30 - k * 26, -5 - k * 14 + sw * k / 2, r, 0, 2 * math.pi)
        c.set_source_rgb(*INK); c.fill()
    for k, r in enumerate((16, 20, 24)):
        c.arc(-30 - k * 26, -5 - k * 14 + sw * k / 2, r, 0, 2 * math.pi)
        c.set_source_rgb(*HY_DARK); c.fill()
    # legs + paws
    for f, b in ((lf, -10), (rf, 10)):
        thick(c, [(0, 0), bend_pt((0, 0), f, b), f], HY)
    for f in (lf, rf):
        c.save(); c.translate(f[0] + 10, f[1] + 4); c.scale(1.6, 1); c.arc(0, 0, 18, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*HY_DARK); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    # body
    c.move_to(0, 0); c.line_to(*neck)
    c.set_source_rgb(*INK); c.set_line_width(74); c.stroke_preserve()
    c.set_source_rgb(*HY); c.set_line_width(60); c.stroke()
    c.set_source_rgb(*HY_DARK)
    for px, py in ((-10, -30), (12, -70), (-12, -105), (14, -128)):
        c.arc(px, py + bob * 0.5, 9, 0, 2 * math.pi); c.fill()
    # arms
    LH = (sh[0] + lh[0], sh[1] + lh[1]); RH = (sh[0] + rh[0], sh[1] + rh[1])
    thick(c, [sh, bend_pt(sh, LH, 22), LH], HY, 20); thick(c, [sh, bend_pt(sh, RH, -22), RH], HY, 20)
    for hnd in (LH, RH):
        c.arc(*hnd, 19, 0, 2 * math.pi); c.set_source_rgb(*HY_DARK); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    # spiky mane (behind head)
    c.set_source_rgb(*HY_DARK)
    pts = []
    for k in range(9):
        a = -1.2 - k * 0.24
        rr = 138 if k % 2 == 0 else 96
        pts.append((hx + rr * math.cos(a), hy + rr * math.sin(a)))
    c.move_to(hx, hy)
    for p in pts: c.line_to(*p)
    c.line_to(-20, -140 + bob); c.close_path()
    c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    # round ears
    for ex, ey, d in ((hx - 50, hy - 78, -1), (hx + 30, hy - 88, 1)):
        a = ears * 0.9 * d
        c.save(); c.translate(ex, ey); c.rotate(a); c.translate(0, ears * 18)
        c.arc(0, 0, 34, 0, 2 * math.pi); c.set_source_rgb(*HY_DARK); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
        c.arc(0, 2, 17, 0, 2 * math.pi); c.set_source_rgb(1.0, 0.65, 0.7); c.fill(); c.restore()
    # head
    c.arc(hx, hy, 92, 0, 2 * math.pi)
    c.set_source_rgb(*HY); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    c.set_source_rgb(*HY_DARK)
    for px, py, r in ((hx - 40, hy - 55, 10), (hx - 62, hy - 20, 8), (hx - 15, hy - 70, 7)):
        c.arc(px, py, r, 0, 2 * math.pi); c.fill()
    # snout
    sx, sy = hx + 78, hy + 28
    c.save(); c.translate(sx, sy); c.scale(66, 44); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*HY_SNOUT); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.save(); c.translate(sx + 56, sy - 18); c.scale(19, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*INK); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(sx + 51, sy - 23, 4, 0, 2 * math.pi); c.fill()
    # eyes + brows
    eexpr = expr if expr in ("happy", "laugh", "surprised", "sleep", "dizzy") else ("laugh" if expr == "eat" else "happy")
    cartoon_eyes(c, hx + 8, hy - 22, t, eexpr, look, sep=32, r=22)
    if brow:
        c.set_source_rgb(*INK); c.set_line_width(9)
        for d in (-1, 1):
            ox = hx + 8 + d * 32
            if brow == "angry":   # inner ends low
                c.move_to(ox - 22, hy - 60 + 10 * d); c.line_to(ox + 22, hy - 60 - 10 * d)
            else:                 # sad: inner ends high
                c.move_to(ox - 22, hy - 60 - 10 * d); c.line_to(ox + 22, hy - 60 + 10 * d)
            c.stroke()
    # mouth
    mx, my = sx + 6, sy + 30
    open_ = expr in ("laugh", "surprised") or (talk and (t * 7) % 2 < 1)
    if expr == "surprised":
        c.save(); c.translate(mx, my + 8); c.scale(1, 1.3); c.arc(0, 0, 16, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.75, 0.15, 0.2); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    elif open_:
        c.move_to(mx - 58, my - 10); c.curve_to(mx - 40, my + 50, mx + 40, my + 50, mx + 50, my - 14); c.close_path()
        c.set_source_rgb(0.75, 0.15, 0.2); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        c.set_source_rgb(1, 1, 1)
        for k in range(5):
            tx = mx - 48 + k * 20
            c.move_to(tx, my - 11); c.line_to(tx + 16, my - 12); c.line_to(tx + 8, my + 4); c.close_path()
        c.fill()
    elif expr == "sad":
        c.set_source_rgb(*INK); c.set_line_width(6)
        c.move_to(mx - 40, my + 18); c.curve_to(mx - 20, my - 4, mx + 20, my - 4, mx + 40, my + 18); c.stroke()
    elif expr == "eat":
        k = abs(math.sin(t * 14))
        c.set_source_rgb(*INK); c.set_line_width(6)
        c.move_to(mx - 40, my); c.curve_to(mx - 15, my + 14 + 10 * k, mx + 15, my + 14 + 10 * k, mx + 40, my); c.stroke()
    else:  # happy / grin: toothy grin
        c.move_to(mx - 52, my - 6); c.curve_to(mx - 30, my + 26, mx + 30, my + 26, mx + 48, my - 10); c.close_path()
        c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        c.set_line_width(3)
        for k in range(1, 5):
            tx = mx - 52 + k * 20
            c.move_to(tx, my - 7); c.line_to(tx, my + 14); c.stroke()
    c.restore()


# =====================================================================
# Added in Ep 5: the Lion (golden fur, big orange scalloped mane) and the
# little Mouse (grey, pink ears, long pink tail). Keep them looking the same.
# =====================================================================
LION = (0.98, 0.78, 0.32)
LION_DARK = (0.86, 0.6, 0.2)
MANE = (0.88, 0.42, 0.12)
MANE_DARK = (0.72, 0.3, 0.08)
LION_MUZ = (1.0, 0.93, 0.72)
MOUSE = (0.7, 0.69, 0.76)
MOUSE_BELLY = (0.88, 0.87, 0.92)

def lion(c, t, x, feet_y, facing=1, jump=0.0, rot=0.0, drop=0.0, lh=None, rh=None, lf=None, rf=None,
         expr="happy", look=(0, 0), squash=0.0, talk=False, brow=None, ears=0.0, sit=False, roar=0.0,
         mane_shake=0, nose_wiggle=0.0):
    """Lion. sit=True: sitting on the ground, legs forward. roar 0..1 opens the big mouth.
    expr: happy, laugh, surprised, sleep, dizzy. brow: None/'angry'/'sad'. Offsets for facing right."""
    hip_h = 50 if sit else 150
    c.save()
    c.translate(x, feet_y - hip_h - jump + drop)
    c.rotate(rot)
    c.scale(facing * (1 + squash * 0.25), 1 - squash * 0.25)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    bob = math.sin(t * 2 * math.pi * 1.2) * 4
    neck = (0, -150 + bob); sh = (0, -120 + bob); hx, hy = (18, -262 + bob)
    if sit:
        lf = lf or (70, 45); rf = rf or (125, 45)
    else:
        lf = lf or (-55, 150); rf = rf or (55, 150)
    lh = lh or (-85, 105); rh = rh or (85, 105)
    # tail with tuft
    wag = math.sin(t * 3) * 12
    c.move_to(-20, -10); c.curve_to(-110, 20, -150, -30, -150 + wag, -100)
    c.set_source_rgb(*INK); c.set_line_width(22); c.stroke_preserve()
    c.set_source_rgb(*LION); c.set_line_width(12); c.stroke()
    c.arc(-150 + wag, -112, 26, 0, 2 * math.pi); c.set_source_rgb(*MANE); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    # legs + paws
    for f, b in ((lf, -12), (rf, 12)):
        thick(c, [(0, 0), bend_pt((0, 0), f, b), f], LION, 26)
    for f in (lf, rf):
        c.save(); c.translate(f[0] + 12, f[1] + 2); c.scale(1.6, 1); c.arc(0, 0, 21, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*LION); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        c.set_line_width(3)
        for d in (-10, 6, 22):
            c.move_to(f[0] + 12 + d, f[1] + 10); c.line_to(f[0] + 12 + d, f[1] - 4); c.stroke()
    # body
    c.move_to(0, 0); c.line_to(*neck)
    c.set_source_rgb(*INK); c.set_line_width(86); c.stroke_preserve()
    c.set_source_rgb(*LION); c.set_line_width(72); c.stroke()
    c.save(); c.translate(10, -65 + bob * 0.5); c.scale(0.75, 1.2); c.arc(0, 0, 30, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*LION_MUZ); c.fill()
    # mane (scalloped, behind head)
    sh_ = 6 * math.sin(t * 45) if mane_shake else 0
    n = 14
    for col, extra in ((INK, 6), (MANE, 0)):
        c.set_source_rgb(*col)
        for k in range(n):
            a = k * 2 * math.pi / n + 0.1
            rr = 120 + (sh_ if k % 2 else -sh_)
            c.arc(hx + rr * math.cos(a), hy + rr * math.sin(a), 46 + extra, 0, 2 * math.pi); c.fill()
        c.arc(hx, hy, 125 + extra, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*MANE_DARK); c.set_line_width(6)
    for k in range(n):
        a = k * 2 * math.pi / n + 0.1 + math.pi / n
        c.move_to(hx + 100 * math.cos(a), hy + 100 * math.sin(a)); c.line_to(hx + 140 * math.cos(a), hy + 140 * math.sin(a)); c.stroke()
    # arms + paws (in front of body, behind head? keep in front of mane)
    LH = (sh[0] + lh[0], sh[1] + lh[1]); RH = (sh[0] + rh[0], sh[1] + rh[1])
    # ears
    for ex, ey, d in ((hx - 58, hy - 70, -1), (hx + 58, hy - 72, 1)):
        a = ears * 0.8 * d
        c.save(); c.translate(ex, ey); c.rotate(a); c.translate(0, ears * 14)
        c.arc(0, 0, 28, 0, 2 * math.pi); c.set_source_rgb(*LION); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
        c.arc(0, 3, 14, 0, 2 * math.pi); c.set_source_rgb(1.0, 0.65, 0.7); c.fill(); c.restore()
    # head
    c.arc(hx, hy, 92, 0, 2 * math.pi)
    c.set_source_rgb(*LION); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    fx = hx + 14
    c.set_source_rgba(1, 0.45, 0.4, 0.45)
    c.arc(fx - 58, hy + 22, 16, 0, 2 * math.pi); c.fill(); c.arc(fx + 58, hy + 22, 16, 0, 2 * math.pi); c.fill()
    cartoon_eyes(c, fx, hy - 22, t, expr if expr in ("happy", "laugh", "surprised", "sleep", "dizzy") else "happy",
                 look, sep=36, r=23)
    if brow:
        c.set_source_rgb(*INK); c.set_line_width(10)
        for d in (-1, 1):
            ox = fx + d * 36
            if brow == "angry": c.move_to(ox - 24, hy - 72 + 10 * d); c.line_to(ox + 24, hy - 72 - 10 * d)
            else: c.move_to(ox - 24, hy - 72 - 10 * d); c.line_to(ox + 24, hy - 72 + 10 * d)
            c.stroke()
    # mouth (under the muzzle)
    my = hy + 52
    if roar > 0.02:
        my += 18 * roar
        c.save(); c.translate(fx, my + 22 * roar); c.scale(50 * roar + 8, 50 * roar + 6); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.65, 0.1, 0.15); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
        c.set_source_rgb(1.0, 0.5, 0.6)
        c.save(); c.translate(fx, my + 50 * roar); c.scale(26 * roar + 2, 14 * roar + 2); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
        c.set_source_rgb(1, 1, 1)
        for d in (-1, 1):
            c.move_to(fx + d * 30 * roar, my - 14 * roar); c.line_to(fx + d * 18 * roar, my + 8 * roar)
            c.line_to(fx + d * 42 * roar, my - 8 * roar); c.close_path(); c.fill()
    elif expr == "laugh" or (talk and (t * 7) % 2 < 1):
        c.move_to(fx - 34, my - 4); c.curve_to(fx - 26, my + 48, fx + 26, my + 48, fx + 34, my - 4); c.close_path()
        c.set_source_rgb(0.75, 0.15, 0.2); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    elif expr == "surprised":
        c.save(); c.translate(fx, my + 14); c.scale(1, 1.25); c.arc(0, 0, 17, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.75, 0.15, 0.2); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    elif expr == "sleep":
        c.arc(fx, my + 8, 9 + 3 * math.sin(t * 2.5), 0, 2 * math.pi)
        c.set_source_rgb(0.75, 0.15, 0.2); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    else:
        c.set_source_rgb(*INK); c.set_line_width(5)
        c.move_to(fx - 26, my); c.curve_to(fx - 12, my + 20, fx + 12, my + 20, fx + 26, my); c.stroke()
    # muzzle puffs + nose
    for d in (-1, 1):
        c.save(); c.translate(fx + d * 24, hy + 30); c.scale(1.15, 0.9); c.arc(0, 0, 27, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*LION_MUZ); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.set_source_rgb(*INK)
    for d in (-1, 1):
        for px, py in ((16, 26), (28, 36), (34, 22)):
            c.arc(fx + d * px, hy + py, 3.2, 0, 2 * math.pi); c.fill()
    nw = nose_wiggle * 40
    c.save(); c.translate(fx, hy + 8); c.rotate(nw * 0.02)
    c.move_to(-20, -8); c.line_to(20, -8); c.curve_to(14, 10, 4, 16, 0, 16); c.curve_to(-4, 16, -14, 10, -20, -8); c.close_path()
    c.set_source_rgb(0.5, 0.25, 0.22); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.set_source_rgb(1, 1, 1); c.arc(-7, -2, 4, 0, 2 * math.pi); c.fill()
    c.restore()
    # arms on top
    thick(c, [sh, bend_pt(sh, LH, 22), LH], LION, 24); thick(c, [sh, bend_pt(sh, RH, -22), RH], LION, 24)
    for hnd in (LH, RH):
        c.arc(*hnd, 23, 0, 2 * math.pi); c.set_source_rgb(*LION); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.restore()


def mouse(c, t, x, y, facing=1, sc=1.25, rot=0.0, expr="happy", run=False, talk=False, jump=0.0,
          pivot_tail=False, arms_up=False, squash=0.0, look=(0, 0)):
    """Little grey mouse, side view facing right. (x, y) = feet on the ground.
    pivot_tail=True: (x, y) is the tail tip instead (rot=pi/2 -> dangling upside-down).
    expr: happy, laugh, surprised, scared, chew."""
    c.save()
    c.translate(x, y - jump)
    c.rotate(rot)
    c.scale(facing * sc * (1 + squash * 0.3), sc * (1 - squash * 0.3))
    if pivot_tail:
        c.translate(140, 20)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    # tail
    c.move_to(-44, -30); c.curve_to(-95, -24, -100, -75, -140, -20)
    c.set_source_rgb(*INK); c.set_line_width(10); c.stroke_preserve()
    c.set_source_rgb(1.0, 0.68, 0.76); c.set_line_width(5); c.stroke()
    # feet
    k = math.sin(t * 32) if run else 0
    for fx in (-22 + 14 * k, 24 - 14 * k):
        c.save(); c.translate(fx + 6, -3 - (6 * abs(k) if run else 0)); c.scale(1.6, 1); c.arc(0, 0, 8, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(1.0, 0.68, 0.76); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke()
    # back ear
    c.arc(26, -102, 23, 0, 2 * math.pi); c.set_source_rgb(*MOUSE); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.arc(26, -102, 13, 0, 2 * math.pi); c.set_source_rgb(1.0, 0.68, 0.76); c.fill()
    # body
    c.save(); c.translate(0, -38); c.scale(50, 36); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*MOUSE); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4.5); c.stroke()
    c.save(); c.translate(12, -28); c.scale(28, 20); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*MOUSE_BELLY); c.fill()
    # head + snout
    hx, hy = 48, -70
    c.save(); c.translate(hx + 30, hy + 8); c.scale(28, 17); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*MOUSE); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.arc(hx, hy, 31, 0, 2 * math.pi); c.set_source_rgb(*MOUSE); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(4.5); c.stroke()
    c.arc(hx + 30, hy + 8, 16, -1.0, 1.4); c.set_source_rgb(*MOUSE); c.fill()   # hide seam
    # front ear
    c.arc(hx + 2, hy - 34, 21, 0, 2 * math.pi); c.set_source_rgb(*MOUSE); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.arc(hx + 2, hy - 34, 12, 0, 2 * math.pi); c.set_source_rgb(1.0, 0.68, 0.76); c.fill()
    # nose
    c.arc(hx + 57, hy + 6, 8, 0, 2 * math.pi); c.set_source_rgb(1.0, 0.45, 0.6); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    # whiskers
    c.set_line_width(2.5)
    for d in (-1, 0, 1):
        c.move_to(hx + 44, hy + 10); c.line_to(hx + 78, hy + 6 + d * 12); c.stroke()
    # cheek
    c.set_source_rgba(1, 0.45, 0.55, 0.55); c.arc(hx + 14, hy + 14, 7, 0, 2 * math.pi); c.fill()
    # eye
    ex, ey = hx + 16, hy - 6
    if expr == "laugh":
        c.set_source_rgb(*INK); c.set_line_width(4); c.arc(ex, ey + 3, 8, 1.1 * math.pi, 1.9 * math.pi); c.stroke()
    elif expr == "chew":
        c.set_source_rgb(*INK); c.set_line_width(4); c.move_to(ex - 8, ey); c.line_to(ex + 8, ey); c.stroke()
    else:
        er = 13 if expr in ("surprised", "scared") else 10
        blink = (t % 2.7) < 0.1 and expr == "happy"
        if blink:
            c.set_source_rgb(*INK); c.set_line_width(4); c.move_to(ex - 8, ey); c.line_to(ex + 8, ey); c.stroke()
        else:
            c.arc(ex, ey, er, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
            c.arc(ex + 2 + look[0] * 3, ey + 1 + look[1] * 3, er * 0.55, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(1, 1, 1); c.arc(ex + 4, ey - 2, 2.2, 0, 2 * math.pi); c.fill()
    if expr == "scared":    # sweat drop
        c.save(); c.translate(hx - 30, hy - 10)
        c.move_to(0, -12); c.curve_to(8, -2, 8, 6, 0, 8); c.curve_to(-8, 6, -8, -2, 0, -12); c.close_path(); c.restore()
        c.set_source_rgb(0.5, 0.8, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
    # mouth
    mx, my = hx + 36, hy + 20
    if expr in ("surprised", "scared") or (talk and (t * 8) % 2 < 1) or expr == "laugh":
        c.save(); c.translate(mx, my + 2); c.scale(1, 1.2); c.arc(0, 0, 7, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.75, 0.15, 0.2); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    elif expr == "chew":
        k2 = abs(math.sin(t * 30))
        c.set_source_rgb(1, 1, 1); c.rectangle(mx - 2, my - 2, 9, 8 + 4 * k2); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
    else:
        c.set_source_rgb(*INK); c.set_line_width(3.5)
        c.arc(mx - 2, my - 4, 8, 0.2 * math.pi, 0.85 * math.pi); c.stroke()
    # arm
    if arms_up:
        w = math.sin(t * 14) * 10
        pts = [(-6, -55), (-30, -88), (-20 + w, -122)]
    else:
        pts = [(18, -48), (34, -38), (48, -36)]
    c.move_to(*pts[0]); c.line_to(*pts[1]); c.line_to(*pts[2])
    c.set_source_rgb(*INK); c.set_line_width(13); c.stroke_preserve()
    c.set_source_rgb(*MOUSE); c.set_line_width(7); c.stroke()
    c.arc(*pts[2], 7, 0, 2 * math.pi); c.set_source_rgb(1.0, 0.68, 0.76); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
    c.restore()


# =====================================================================
# Added in Ep 7: Kami (Zuba's friend, a goat-herder boy: teal shirt, short
# black hair, red shoes, wooden herding stick), the silly grey Wolf, and the
# goats (goat()). Keep them looking the same in later episodes.
# =====================================================================
KAMI = (0.12, 0.68, 0.6)
KAMI_SKIN = (0.72, 0.47, 0.28)
KAMI_SHOE = (0.9, 0.22, 0.25)
WOLF = (0.6, 0.63, 0.72)
WOLF_DARK = (0.4, 0.42, 0.52)
WOLF_LIGHT = (0.9, 0.91, 0.95)

def kami(c, t, x, feet_y=1530, jump=0.0, rot=0.0, drop=0.0, lh=None, rh=None, lf=None, rf=None,
         expr="happy", look=(0, 0), stars=False, squash=0.0, stick=False, tear=False):
    """Kami: same chubby stickman build as Zuba (ep01 zuba). expr as Zuba's face():
    happy, laugh, surprised, ouch, dizzy, yum. stick=True: herding stick in right hand."""
    import ep01_last_banana as _E1
    c.save()
    c.translate(x, feet_y - 150 - jump + drop)
    c.rotate(rot)
    c.scale(1 + squash * 0.25, 1 - squash * 0.25)
    bob = math.sin(t * 2 * math.pi * 1.1 + 1) * 4
    neck = (0, -150 + bob); sh = (0, -120 + bob); hx, hy = (0, -240 + bob)
    lf = lf or (-55, 150); rf = rf or (55, 150)
    lh = lh or (-90, 110); rh = rh or (90, 110)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for f, b in ((lf, -10), (rf, 10)):
        thick(c, [(0, 0), bend_pt((0, 0), f, b), f], KAMI)
    for f, d in ((lf, -1), (rf, 1)):
        c.save(); c.translate(f[0] + d * 12, f[1] + 4); c.scale(1.5, 1)
        c.arc(0, 0, 17, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*KAMI_SHOE); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.move_to(0, 0); c.line_to(*neck)
    c.set_source_rgb(*INK); c.set_line_width(64); c.stroke_preserve()
    c.set_source_rgb(*KAMI); c.set_line_width(50); c.stroke()
    # yellow stripe on the shirt
    c.move_to(-25, -80 + bob * 0.5); c.line_to(25, -80 + bob * 0.5)
    c.set_source_rgb(1.0, 0.85, 0.2); c.set_line_width(12); c.stroke()
    LH = (sh[0] + lh[0], sh[1] + lh[1]); RH = (sh[0] + rh[0], sh[1] + rh[1])
    if stick:
        c.move_to(RH[0] + 6, RH[1] - 150); c.line_to(RH[0] - 4, RH[1] + 150)
        c.set_source_rgb(*INK); c.set_line_width(20); c.stroke_preserve()
        c.set_source_rgb(0.62, 0.42, 0.2); c.set_line_width(11); c.stroke()
    thick(c, [sh, bend_pt(sh, LH, 25), LH], KAMI); thick(c, [sh, bend_pt(sh, RH, -25), RH], KAMI)
    for hnd in (LH, RH):
        c.arc(*hnd, 20, 0, 2 * math.pi); c.set_source_rgb(*KAMI_SKIN); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    # head + short hair
    c.arc(hx, hy, 105, 0, 2 * math.pi)
    c.set_source_rgb(*KAMI_SKIN); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
    c.save(); c.arc(hx, hy, 106, 0, 2 * math.pi); c.clip()
    c.move_to(hx - 110, hy - 40); c.curve_to(hx - 90, hy - 70, hx + 90, hy - 70, hx + 110, hy - 40)
    c.line_to(hx + 110, hy - 120); c.line_to(hx - 110, hy - 120); c.close_path()
    c.set_source_rgb(0.12, 0.08, 0.06); c.fill(); c.restore()
    c.set_source_rgb(0.12, 0.08, 0.06)
    for k in range(7):   # curly hair bumps on top
        a = math.pi + 0.35 + k * (math.pi - 0.7) / 6
        c.arc(hx + 100 * math.cos(a), hy + 100 * math.sin(a), 16, 0, 2 * math.pi); c.fill()
    # ears
    for d in (-1, 1):
        c.arc(hx + d * 104, hy + 5, 18, 0, 2 * math.pi); c.set_source_rgb(*KAMI_SKIN); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    if expr == "sad":
        c.set_source_rgba(1, 0.4, 0.4, 0.4)
        c.arc(hx - 58, hy + 30, 18, 0, 2 * math.pi); c.fill(); c.arc(hx + 58, hy + 30, 18, 0, 2 * math.pi); c.fill()
        for d in (-1, 1):
            c.set_source_rgb(1, 1, 1); c.arc(hx + d * 38, hy - 12, 24, 0, 2 * math.pi); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
            c.arc(hx + d * 38 + look[0] * 10, hy - 4, 13, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(1, 1, 1); c.arc(hx + d * 38 + look[0] * 10 + 5, hy - 9, 4.5, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(*INK); c.set_line_width(8)
            c.move_to(hx + d * 38 - 22 * d, hy - 52); c.line_to(hx + d * 38 + 22 * d, hy - 42); c.stroke()
        c.set_line_width(7)
        c.move_to(hx - 32, hy + 62); c.curve_to(hx - 14, hy + 40, hx + 14, hy + 40, hx + 32, hy + 62); c.stroke()
    else:
        _E1.face(c, hx, hy, t, expr, look)
    if tear:
        for d in (-1, 1):
            ty = hy + 20 + ((t * 1.2 + (0.5 if d > 0 else 0)) % 1) * 60
            c.save(); c.translate(hx + d * 45, ty)
            c.move_to(0, -14); c.curve_to(10, 0, 10, 10, 0, 12); c.curve_to(-10, 10, -10, 0, 0, -14); c.close_path(); c.restore()
            c.set_source_rgb(0.45, 0.78, 1.0); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    if stars:
        import ep01_last_banana as _E1b
        for k in range(4):
            a = t * 4 + k * math.pi / 2
            _E1b.star(c, hx + 130 * math.cos(a), hy - 120 + 30 * math.sin(a), 26)
    c.restore()


def wolf(c, t, x, feet_y, facing=1, jump=0.0, rot=0.0, drop=0.0, lh=None, rh=None, lf=None, rf=None,
         expr="happy", look=(0, 0), squash=0.0, talk=False, brow=None, ears=0.0):
    """Silly grey Wolf (goofy, never scary). expr: happy, laugh, surprised, dizzy, sneaky, sad.
    brow: None/'angry'/'sad'. ears: 0 up, 1 droopy. Offsets for facing right."""
    c.save()
    c.translate(x, feet_y - 150 - jump + drop)
    c.rotate(rot)
    c.scale(facing * (1 + squash * 0.25), 1 - squash * 0.25)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    bob = math.sin(t * 2 * math.pi * 1.3) * 4
    neck = (0, -150 + bob); sh = (0, -120 + bob); hx, hy = (12, -255 + bob)
    lf = lf or (-55, 150); rf = rf or (55, 150)
    lh = lh or (-85, 105); rh = rh or (85, 105)
    # big bushy tail
    sw = math.sin(t * 5) * 0.15
    c.save(); c.translate(-25, -20); c.rotate(-0.6 + sw)
    c.move_to(0, 0); c.curve_to(-60, -30, -150, -20, -170, 10); c.curve_to(-140, 40, -60, 50, 0, 0); c.close_path()
    c.set_source_rgb(*WOLF); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.move_to(-130, 0); c.curve_to(-150, -14, -165, -5, -170, 10); c.curve_to(-160, 26, -140, 26, -130, 0); c.close_path()
    c.set_source_rgb(*WOLF_LIGHT); c.fill(); c.restore()
    for f, b in ((lf, -10), (rf, 10)):
        thick(c, [(0, 0), bend_pt((0, 0), f, b), f], WOLF)
    for f in (lf, rf):
        c.save(); c.translate(f[0] + 10, f[1] + 4); c.scale(1.6, 1); c.arc(0, 0, 18, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*WOLF_DARK); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.move_to(0, 0); c.line_to(*neck)
    c.set_source_rgb(*INK); c.set_line_width(74); c.stroke_preserve()
    c.set_source_rgb(*WOLF); c.set_line_width(60); c.stroke()
    c.save(); c.translate(10, -70 + bob * 0.5); c.scale(0.7, 1.3); c.arc(0, 0, 28, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*WOLF_LIGHT); c.fill()
    LH = (sh[0] + lh[0], sh[1] + lh[1]); RH = (sh[0] + rh[0], sh[1] + rh[1])
    thick(c, [sh, bend_pt(sh, LH, 22), LH], WOLF, 20); thick(c, [sh, bend_pt(sh, RH, -22), RH], WOLF, 20)
    for hnd in (LH, RH):
        c.arc(*hnd, 19, 0, 2 * math.pi); c.set_source_rgb(*WOLF_DARK); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    # pointy ears
    for ex, ey, d in ((hx - 45, hy - 70, -1), (hx + 35, hy - 78, 1)):
        a = ears * 1.0 * d + d * 0.12
        c.save(); c.translate(ex, ey); c.rotate(a)
        c.move_to(-30, 15); c.line_to(0, -75); c.line_to(30, 15); c.close_path()
        c.set_source_rgb(*WOLF); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
        c.move_to(-15, 8); c.line_to(0, -45); c.line_to(15, 8); c.close_path()
        c.set_source_rgb(1.0, 0.68, 0.74); c.fill(); c.restore()
    # head
    c.arc(hx, hy, 90, 0, 2 * math.pi)
    c.set_source_rgb(*WOLF); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    # fluffy cheek tufts
    c.move_to(hx - 70, hy + 30); c.line_to(hx - 100, hy + 50); c.line_to(hx - 72, hy + 58); c.line_to(hx - 88, hy + 78)
    c.line_to(hx - 50, hy + 72); c.close_path()
    c.set_source_rgb(*WOLF_LIGHT); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    # long snout
    sx, sy = hx + 80, hy + 26
    c.save(); c.translate(sx, sy); c.scale(72, 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*WOLF_LIGHT); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.save(); c.translate(sx + 64, sy - 16); c.scale(20, 15); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*INK); c.fill()
    c.set_source_rgb(1, 1, 1); c.arc(sx + 58, sy - 21, 4.5, 0, 2 * math.pi); c.fill()
    # eyes
    eexpr = expr if expr in ("happy", "laugh", "surprised", "dizzy") else "happy"
    cartoon_eyes(c, hx + 10, hy - 24, t, eexpr, look, sep=32, r=22)
    if expr == "sneaky":   # sly half-closed lids
        for d in (-1, 1):
            ox, oy = hx + 10 + d * 32, hy - 34
            c.save(); c.arc(ox, oy, 23, 0, 2 * math.pi); c.clip()
            c.rectangle(ox - 30, oy - 30, 60, 30); c.set_source_rgb(*WOLF); c.fill(); c.restore()
            c.move_to(ox - 23, oy); c.line_to(ox + 23, oy); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    if brow:
        c.set_source_rgb(*INK); c.set_line_width(9)
        for d in (-1, 1):
            ox = hx + 10 + d * 32
            if brow == "angry": c.move_to(ox - 22, hy - 64 + 9 * d); c.line_to(ox + 22, hy - 64 - 9 * d)
            else: c.move_to(ox - 22, hy - 64 - 9 * d); c.line_to(ox + 22, hy - 64 + 9 * d)
            c.stroke()
    # mouth
    mx, my = sx + 4, sy + 26
    if expr == "surprised":
        c.save(); c.translate(mx, my + 8); c.scale(1, 1.3); c.arc(0, 0, 16, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.75, 0.15, 0.2); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    elif expr == "laugh" or (talk and (t * 7) % 2 < 1):
        c.move_to(mx - 50, my - 8); c.curve_to(mx - 34, my + 44, mx + 34, my + 44, mx + 46, my - 12); c.close_path()
        c.set_source_rgb(0.75, 0.15, 0.2); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        c.set_source_rgb(1.0, 0.5, 0.6); c.save(); c.translate(mx, my + 20); c.scale(20, 9); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    elif expr in ("sad", "dizzy"):
        c.set_source_rgb(*INK); c.set_line_width(6)
        c.move_to(mx - 34, my + 16); c.curve_to(mx - 16, my - 4, mx + 16, my - 4, mx + 34, my + 16); c.stroke()
    else:   # happy / sneaky: goofy grin with two little fangs
        c.set_source_rgb(*INK); c.set_line_width(6)
        c.move_to(mx - 48, my - 6); c.curve_to(mx - 25, my + 22, mx + 25, my + 22, mx + 46, my - 10); c.stroke()
        c.set_source_rgb(1, 1, 1)
        for fx in (mx - 22, mx + 18):
            c.move_to(fx - 8, my + 8); c.line_to(fx + 8, my + 8); c.line_to(fx, my + 24); c.close_path()
            c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke(); c.set_source_rgb(1, 1, 1)
    c.restore()


GOAT_COLS = [((0.98, 0.97, 0.93), (0.55, 0.36, 0.2)),   # white with brown patch
             ((0.62, 0.42, 0.25), (0.95, 0.92, 0.85)),  # brown with white patch
             ((0.3, 0.27, 0.27), (0.98, 0.97, 0.93))]   # black with white patch

def goat(c, t, x, y, facing=1, sc=1.0, kind=0, expr="happy", run=False, jump=0.0, rot=0.0,
         chew=False, bleat=False, look=(0, 0), squash=0.0, head_down=0.0, kid=False):
    """Chubby goat, side view facing right. (x, y) = hooves on ground. kind 0/1/2 = colour.
    head_down 0..1 lowers the head (grazing / headbutt). kid=True: little goat, no beard."""
    body, patch = GOAT_COLS[kind]
    c.save()
    c.translate(x, y - jump); c.rotate(rot)
    c.scale(facing * sc * (1 + squash * 0.25), sc * (1 - squash * 0.25))
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    ph = t * 18 if run else 0
    # legs
    for i, lx in enumerate((-48, -22, 30, 55)):
        k = math.sin(ph + i * 1.6) if run else 0
        fx = lx + 18 * k; fy = -6 * max(0, k)
        c.move_to(lx, -55); c.line_to(fx, fy - 4)
        c.set_source_rgb(*INK); c.set_line_width(22); c.stroke_preserve()
        c.set_source_rgb(*(body if i % 2 else (body[0] * 0.88, body[1] * 0.88, body[2] * 0.88))); c.set_line_width(12); c.stroke()
        c.rectangle(fx - 9, fy - 12, 18, 12); c.set_source_rgb(0.25, 0.2, 0.18); c.fill()
    # tail (perky)
    tw = math.sin(t * 9) * 0.3
    c.save(); c.translate(-72, -100); c.rotate(-0.8 + tw)
    c.move_to(0, 0); c.curve_to(-6, -20, -2, -34, 6, -38); c.curve_to(10, -24, 8, -8, 0, 0); c.close_path()
    c.set_source_rgb(*body); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke(); c.restore()
    # body
    c.save(); c.translate(0, -88); c.scale(82, 46); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*body); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.save(); c.translate(0, -88); c.scale(82, 46); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.save(); c.clip()
    c.save(); c.translate(-28, -110); c.scale(32, 22); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*patch); c.fill(); c.restore()
    # neck + head
    hd = head_down
    hx, hy = 82 + 18 * hd, -150 + 90 * hd
    c.move_to(55, -100); c.line_to(hx - 10, hy + 12)
    c.set_source_rgb(*INK); c.set_line_width(44); c.stroke_preserve()
    c.set_source_rgb(*body); c.set_line_width(32); c.stroke()
    c.save(); c.translate(hx, hy); c.rotate(0.35 + 0.4 * hd)
    # horns
    if not kid:
        for dx, col in ((-14, (0.75, 0.68, 0.55)), (2, (0.85, 0.78, 0.62))):
            c.move_to(dx, -30); c.curve_to(dx - 10, -62, dx - 34, -72, dx - 46, -56)
            c.set_source_rgb(*INK); c.set_line_width(16); c.stroke_preserve()
            c.set_source_rgb(*col); c.set_line_width(9); c.stroke()
    else:
        for dx in (-12, 6):
            c.arc(dx, -36, 7, 0, 2 * math.pi); c.set_source_rgb(0.85, 0.78, 0.62); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    # floppy ear (back)
    c.save(); c.translate(-26, -14); c.rotate(0.5 + 0.1 * math.sin(t * 4))
    c.save(); c.scale(30, 13); c.arc(-0.8, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*patch); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke(); c.restore()
    # head shape (long face)
    c.save(); c.scale(1, 0.82); c.arc(0, 0, 40, 0, 2 * math.pi); c.restore()
    c.save(); c.translate(34, 8); c.scale(30, 24); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*body)
    c.save(); c.scale(1, 0.82); c.arc(0, 0, 40, 0, 2 * math.pi); c.restore(); c.fill()
    c.save(); c.translate(34, 8); c.scale(30, 24); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.save(); c.scale(1, 0.82); c.arc(0, 0, 40, 2.2, 5.8); c.restore(); c.stroke()
    # beard
    if not kid:
        c.move_to(30, 26); c.line_to(22, 58); c.line_to(42, 30); c.close_path()
        c.set_source_rgb(*patch); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    # nostril + eye
    c.set_source_rgb(*INK); c.arc(56, 2, 4, 0, 2 * math.pi); c.fill()
    ex, ey = 4, -8
    if expr == "laugh":
        c.set_line_width(4); c.arc(ex, ey + 3, 9, 1.1 * math.pi, 1.9 * math.pi); c.stroke()
    elif expr == "sleep":
        c.set_line_width(4); c.arc(ex, ey - 2, 9, 0.15 * math.pi, 0.85 * math.pi); c.stroke()
    else:
        er = 15 if expr in ("surprised", "scared") else 12
        blink = (t % 2.9 + kind * 0.7) % 2.9 < 0.1 and expr == "happy"
        if blink:
            c.set_line_width(4); c.move_to(ex - 9, ey); c.line_to(ex + 9, ey); c.stroke()
        else:
            c.arc(ex, ey, er, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
            c.arc(ex + 3 + look[0] * 4, ey + 1 + look[1] * 4, er * 0.55, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(1, 1, 1); c.arc(ex + 5, ey - 3, 2.5, 0, 2 * math.pi); c.fill()
        if expr == "angry":
            c.set_source_rgb(*INK); c.set_line_width(6)
            c.move_to(ex - 14, ey - 22); c.line_to(ex + 14, ey - 12); c.stroke()
    # mouth
    mx, my = 44, 20
    c.set_source_rgb(*INK); c.set_line_width(4)
    if bleat or expr in ("surprised", "scared"):
        c.save(); c.translate(mx, my + 2); c.scale(1, 0.8); c.arc(0, 0, 9, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(0.75, 0.15, 0.2); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    elif chew:
        k = math.sin(t * 16) * 4
        c.move_to(mx - 12, my + k * 0.3); c.curve_to(mx - 4, my + 6 + k, mx + 4, my + 6 + k, mx + 12, my); c.stroke()
    else:
        c.arc(mx - 2, my - 6, 10, 0.25 * math.pi, 0.8 * math.pi); c.stroke()
    # cheek
    c.set_source_rgba(1, 0.45, 0.55, 0.5); c.arc(18, 14, 8, 0, 2 * math.pi); c.fill()
    c.restore()
    c.restore()

# ---------- Ep 10: Little Ant + Grasshopper (bug world) ----------
ANT = (0.9, 0.3, 0.24)
ANT_DARK = (0.62, 0.16, 0.14)
ANT_BAND = (1.0, 0.82, 0.2)       # her yellow headband
GH = (0.45, 0.82, 0.3)            # Grasshopper green
GH_DARK = (0.27, 0.6, 0.17)
GH_BELLY = (0.78, 0.94, 0.5)
GH_TIE = (0.95, 0.25, 0.45)       # his pink bow tie
FIDDLE = (0.78, 0.42, 0.16)
FIDDLE_DARK = (0.5, 0.25, 0.08)
SEED = (0.95, 0.78, 0.45)
SEED_DARK = (0.75, 0.55, 0.25)

def _mouth(c, fx, my, t, expr, talk, w=26):
    if expr == "surprised" or (talk and (t * 7) % 2 < 1):
        c.set_source_rgb(0.75, 0.15, 0.2); c.save(); c.translate(fx, my + 6); c.scale(1, 1.2)
        c.arc(0, 0, w * 0.6, 0, 2 * math.pi); c.restore(); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    elif expr == "sad":
        c.set_source_rgb(*INK); c.set_line_width(6)
        c.move_to(fx - w * 0.8, my + 14); c.curve_to(fx - 10, my - 4, fx + 10, my - 4, fx + w * 0.8, my + 14); c.stroke()
    elif expr == "yum":
        chew = math.sin(t * 2 * math.pi * 4)
        c.set_source_rgb(*INK); c.set_line_width(6)
        c.move_to(fx - w, my); c.curve_to(fx - 10, my + 12 + 8 * chew, fx + 10, my + 12 + 8 * chew, fx + w, my); c.stroke()
    elif expr == "shiver":
        c.set_source_rgb(*INK); c.set_line_width(5)
        c.move_to(fx - w, my + 4)
        for k in range(1, 9): c.line_to(fx - w + k * w / 4, my + 4 + (6 if k % 2 else -6))
        c.stroke()
    else:
        op = 1.4 if expr == "laugh" else 1.0
        c.set_source_rgb(0.75, 0.15, 0.2)
        c.move_to(fx - w, my - 4); c.curve_to(fx - w * 0.7, my + 26 * op, fx + w * 0.7, my + 26 * op, fx + w, my - 4)
        c.close_path(); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()

def seed(c, x, y, sc=1.0, rot=0.0):
    """a big shiny seed / grain (x,y = centre)"""
    if sc <= 0.01: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.move_to(0, -62); c.curve_to(48, -50, 50, 40, 0, 58); c.curve_to(-50, 40, -48, -50, 0, -62); c.close_path()
    c.set_source_rgb(*SEED); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.move_to(0, -48); c.curve_to(10, -10, 10, 20, 0, 44); c.set_source_rgb(*SEED_DARK); c.set_line_width(5); c.stroke()
    c.save(); c.translate(-18, -20); c.rotate(0.3); c.scale(0.4, 1); c.arc(0, 0, 18, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(1, 1, 1, 0.6); c.fill()
    c.restore()

def ant(c, t, x, feet_y, facing=1, jump=0.0, rot=0.0, lh=None, rh=None, lh2=None, rh2=None, lf=None, rf=None,
        expr="happy", look=(0, 0), talk=False, squash=0.0, sc=1.0):
    """Little Ant: chubby red stickman-ant with a yellow headband, round bottom, two legs and
    FOUR arms (upper pair lh/rh, lower pair lh2/rh2 - offsets from their shoulders, facing right)."""
    c.save()
    c.translate(x, feet_y); c.scale(sc, sc); c.translate(0, -100 - jump)
    c.rotate(rot)
    c.scale(facing * (1 + squash * 0.25), 1 - squash * 0.25)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    bob = math.sin(t * 2 * math.pi * 1.4) * 3
    neck = (0, -95 + bob); sh = (0, -80 + bob); sh2 = (0, -42 + bob); head = (8, -165 + bob)
    lf = lf or (-35, 100); rf = rf or (35, 100)
    lh = lh or (-70, 50); rh = rh or (70, 50)
    lh2 = lh2 or (-55, 45); rh2 = rh2 or (55, 45)
    # round bottom (abdomen)
    c.save(); c.translate(-58, -20); c.rotate(-0.25); c.scale(1.15, 1); c.arc(0, 0, 50, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*ANT); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.set_source_rgb(*ANT_DARK); c.set_line_width(7)
    c.move_to(-82, -58); c.curve_to(-70, -30, -70, 0, -84, 22); c.stroke()
    # legs + boots
    for f, b in ((lf, -8), (rf, 8)):
        thick(c, [(0, 0), bend_pt((0, 0), f, b), f], ANT, 16)
    for f in (lf, rf):
        c.save(); c.translate(f[0] + 10, f[1] + 2); c.scale(1.6, 0.9); c.arc(0, 0, 15, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*INK); c.fill()
    # body
    c.move_to(0, 0); c.line_to(*neck)
    c.set_source_rgb(*INK); c.set_line_width(58); c.stroke_preserve()
    c.set_source_rgb(*ANT); c.set_line_width(46); c.stroke()
    # arms (lower pair first)
    for s0, a, b in ((sh2, lh2, rh2), (sh, lh, rh)):
        A = (s0[0] + a[0], s0[1] + a[1]); B = (s0[0] + b[0], s0[1] + b[1])
        thick(c, [s0, bend_pt(s0, A, 16), A], ANT, 14); thick(c, [s0, bend_pt(s0, B, -16), B], ANT, 14)
        for hnd in (A, B):
            c.arc(*hnd, 14, 0, 2 * math.pi); c.set_source_rgb(*ANT); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    hx, hy = head
    # antennae
    for k in (-1, 1):
        wob = math.sin(t * 6 + k) * 8
        bx, by = hx + k * 26, hy - 60
        ex, ey = hx + k * 70 + wob, hy - 150
        c.move_to(bx, by); c.curve_to(bx + k * 5, by - 60, ex - k * 30, ey + 10, ex, ey)
        c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
        c.arc(ex, ey, 14, 0, 2 * math.pi); c.set_source_rgb(*ANT); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    # head
    c.arc(hx, hy, 72, 0, 2 * math.pi)
    c.set_source_rgb(*ANT); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    # headband
    c.save(); c.arc(hx, hy, 72, 0, 2 * math.pi); c.clip()
    c.rectangle(hx - 80, hy - 62, 160, 20); c.set_source_rgb(*ANT_BAND); c.fill(); c.restore()
    c.set_source_rgb(*ANT_BAND)
    c.move_to(hx - 66, hy - 50); c.line_to(hx - 100, hy - 66 + math.sin(t * 8) * 6); c.line_to(hx - 96, hy - 38); c.close_path()
    c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    fx = hx + 10
    c.set_source_rgba(1, 0.6, 0.65, 0.6)
    c.arc(fx - 46, hy + 22, 13, 0, 2 * math.pi); c.fill(); c.arc(fx + 46, hy + 22, 13, 0, 2 * math.pi); c.fill()
    cartoon_eyes(c, fx, hy + 2, t, expr if expr not in ("sad", "yum", "shiver") else "happy", look, sep=27, r=18)
    if expr == "sad":
        c.set_source_rgb(*INK); c.set_line_width(5)
        for d in (-1, 1):
            c.move_to(fx + d * 14, hy - 26); c.line_to(fx + d * 40, hy - 36 + 6); c.stroke()
    _mouth(c, fx, hy + 36, t, expr, talk, 20)
    c.restore()

def fiddle(c, x, y, rot=0.0, sc=1.0):
    """little violin, (x,y) = body centre, neck points to +x"""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    # neck + scroll
    c.rectangle(30, -9, 105, 18); c.set_source_rgb(*INK); c.fill()
    c.arc(142, 0, 13, 0, 2 * math.pi); c.set_source_rgb(*FIDDLE_DARK); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    # body: two lobes
    c.move_to(-62, 0)
    c.curve_to(-62, -48, -22, -46, -12, -28); c.curve_to(-4, -20, 6, -20, 14, -30)
    c.curve_to(26, -46, 50, -40, 50, 0); c.curve_to(50, 40, 26, 46, 14, 30)
    c.curve_to(6, 20, -4, 20, -12, 28); c.curve_to(-22, 46, -62, 48, -62, 0); c.close_path()
    c.set_source_rgb(*FIDDLE); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    for sy in (-1, 1):   # f-holes
        c.move_to(-8, sy * 14); c.curve_to(-2, sy * 8, 4, sy * 20, 10, sy * 14)
        c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    c.set_source_rgb(1, 0.95, 0.8); c.set_line_width(2)
    for sy in (-4, 4):
        c.move_to(-50, sy); c.line_to(140, sy * 0.5); c.stroke()
    c.restore()

def bow_stick(c, hx, hy, ang, L=190):
    ex, ey = hx + L * math.cos(ang), hy + L * math.sin(ang)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(hx, hy); c.line_to(ex, ey); c.set_source_rgb(*INK); c.set_line_width(9); c.stroke()
    nx, ny = -math.sin(ang) * 10, math.cos(ang) * 10
    c.move_to(hx + nx, hy + ny); c.line_to(ex + nx, ey + ny); c.set_source_rgb(1, 0.97, 0.88); c.set_line_width(3); c.stroke()

def grasshopper(c, t, x, feet_y, facing=1, jump=0.0, rot=0.0, lh=None, rh=None, lf=None, rf=None,
                expr="happy", look=(0, 0), talk=False, squash=0.0, play=None, wet=0.0, sc=1.0):
    """Grasshopper: tall green chubby stickman-grasshopper, big zig-zag back legs, long antennae,
    pink bow tie. play = bow phase (radians) -> holds + plays his fiddle. wet: 0..1 droopy antennae."""
    c.save()
    c.translate(x, feet_y); c.scale(sc, sc); c.translate(0, -150 - jump)
    c.rotate(rot)
    c.scale(facing * (1 + squash * 0.25), 1 - squash * 0.25)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    bob = math.sin(t * 2 * math.pi * 1.2) * 4
    neck = (0, -150 + bob); sh = (0, -122 + bob); head = (16, -238 + bob)
    lf = lf or (-30, 150); rf = rf or (40, 150)
    if play is not None:
        lh = (140, -82); rh = (-40 + 40 * math.sin(play), 0)
    lh = lh or (-80, 105); rh = rh or (80, 105)
    # zig-zag legs: thigh back to a high knee, shin down to the foot
    for f, dk in ((lf, -1), (rf, 1)):
        knee = (f[0] * 0.4 - 78 + dk * 8, f[1] * 0.25 - 40)
        thick(c, [(0, 0), knee], GH, 30)
        thick(c, [knee, f], GH, 16)
        c.arc(*knee, 16, 0, 2 * math.pi); c.set_source_rgb(*GH_DARK); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        c.save(); c.translate(f[0] + 14, f[1] + 3); c.scale(1.7, 0.85); c.arc(0, 0, 15, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*GH_DARK); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    # body
    c.move_to(0, 0); c.line_to(*neck)
    c.set_source_rgb(*INK); c.set_line_width(66); c.stroke_preserve()
    c.set_source_rgb(*GH); c.set_line_width(52); c.stroke()
    c.save(); c.translate(10, -70); c.scale(0.62, 1.25); c.arc(0, 0, 32, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*GH_BELLY); c.fill()
    c.set_source_rgb(*GH_DARK); c.set_line_width(4)
    for yy in (-100, -72, -44):
        c.move_to(-6, yy); c.curve_to(4, yy + 6, 18, yy + 6, 28, yy); c.stroke()
    # bow tie
    ty = -140 + bob
    for d in (-1, 1):
        c.move_to(0, ty); c.line_to(d * 34, ty - 18); c.line_to(d * 34, ty + 18); c.close_path()
        c.set_source_rgb(*GH_TIE); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.arc(0, ty, 9, 0, 2 * math.pi); c.set_source_rgb(*GH_TIE); c.fill_preserve(); c.set_source_rgb(*INK); c.stroke()
    # fiddle under the chin (behind arms)
    if play is not None:
        fiddle(c, 42, -168 + bob, -0.35, 1.0)
    LH = (sh[0] + lh[0], sh[1] + lh[1]); RH = (sh[0] + rh[0], sh[1] + rh[1])
    thick(c, [sh, bend_pt(sh, LH, 24), LH], GH, 16); thick(c, [sh, bend_pt(sh, RH, -24), RH], GH, 16)
    for hnd in (LH, RH):
        c.arc(*hnd, 16, 0, 2 * math.pi); c.set_source_rgb(*GH); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    if play is not None:
        bow_stick(c, RH[0] - 10, RH[1] + 10, -0.95, 210)
    hx, hy = head
    # antennae (long, swept back; droop when wet)
    for k in (-1, 1):
        wob = math.sin(t * 4 + k * 2) * 10
        bx, by = hx - 10 + k * 22, hy - 62
        droop = wet * 170
        ex, ey = bx - 150 + k * 30 + wob, by - 170 + droop + k * 10
        c.move_to(bx, by); c.curve_to(bx - 10, by - 90 + droop * 0.3, ex + 70, ey - 20, ex, ey)
        c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
        c.arc(ex, ey, 9, 0, 2 * math.pi); c.set_source_rgb(*GH_DARK); c.fill()
    # head: wide oval
    c.save(); c.translate(hx, hy); c.scale(1.12, 0.92); c.arc(0, 0, 82, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*GH); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    fx = hx + 14
    c.set_source_rgba(1, 0.5, 0.55, 0.45)
    c.arc(fx - 58, hy + 22, 14, 0, 2 * math.pi); c.fill(); c.arc(fx + 62, hy + 22, 14, 0, 2 * math.pi); c.fill()
    e = expr if expr not in ("sad", "yum", "shiver") else ("happy" if expr != "shiver" else "surprised")
    cartoon_eyes(c, fx, hy - 14, t, e, look, sep=36, r=25)
    if expr in ("sad", "shiver"):
        c.set_source_rgb(*INK); c.set_line_width(6)
        for d in (-1, 1):
            c.move_to(fx + d * 18, hy - 50); c.line_to(fx + d * 52, hy - 42); c.stroke()
    _mouth(c, fx + 4, hy + 32, t, expr, talk, 28)
    c.restore()


# ---------- Ep 11: Little Frog (Zuba's rainy-day friend) ----------
FROG = (0.42, 0.8, 0.3)
FROG_DARK = (0.26, 0.58, 0.18)
FROG_BELLY = (0.85, 0.96, 0.6)

def frog(c, t, x, feet_y, sc=1.0, facing=1, jump=0.0, rot=0.0, expr="happy", look=(0, 0),
         croak=0.0, leap=0.0, squash=0.0):
    """Little Frog. feet_y = ground line. leap 0..1 stretches the back legs (mid-jump).
    expr: happy / laugh / surprised.  croak 0..1 puffs the throat bubble."""
    c.save()
    c.translate(x, feet_y - jump); c.rotate(rot)
    c.scale(sc * facing * (1 + squash * 0.25), sc * (1 - squash * 0.25))
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    def blob(cx, cy, rx, ry, col, lw=6):
        c.save(); c.translate(cx, cy); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw); c.stroke()
    # back legs
    if leap > 0.05:
        for d in (-1, 1):
            c.move_to(d * 45, -45); c.line_to(d * (55 + 30 * leap), -10 + 50 * leap); c.line_to(d * (40 + 50 * leap), 20 + 70 * leap)
            c.set_source_rgb(*INK); c.set_line_width(34); c.stroke_preserve()
            c.set_source_rgb(*FROG_DARK); c.set_line_width(22); c.stroke()
            blob(d * (52 + 50 * leap), 24 + 70 * leap, 26, 12, FROG_DARK, 5)
    else:
        for d in (-1, 1):
            blob(d * 68, -32, 44, 30, FROG_DARK)
            blob(d * 92, -4, 30, 11, FROG_DARK, 5)
    # body
    blob(0, -78, 88, 66, FROG, 7)
    blob(0, -56, 52, 34, FROG_BELLY, 0.01)
    c.set_source_rgb(*FROG_DARK)
    for (sx, sy, r) in [(-55, -105, 9), (60, -92, 7), (-30, -125, 6)]:
        c.arc(sx, sy, r, 0, 2 * math.pi); c.fill()
    # front feet
    for d in (-1, 1):
        blob(d * 34, -6, 22, 10, FROG, 5)
    # throat bubble
    if croak > 0.02:
        blob(0, -40, 36 * croak + 6, 26 * croak + 4, (1.0, 0.75, 0.8), 5)
    # cheeks
    c.set_source_rgba(1, 0.45, 0.5, 0.45)
    c.arc(-58, -78, 13, 0, 2 * math.pi); c.fill(); c.arc(58, -78, 13, 0, 2 * math.pi); c.fill()
    # eyes on top
    lx, ly = look
    blink = (t % 2.9) < 0.12 and expr == "happy"
    for d in (-1, 1):
        ex, ey = d * 42, -140
        blob(ex, ey, 34, 32, FROG, 6)
        if expr == "laugh":
            c.set_source_rgb(*INK); c.set_line_width(7)
            c.arc(ex, ey + 6, 14, math.pi * 1.1, math.pi * 1.9); c.stroke()
        elif blink:
            c.set_source_rgb(*INK); c.set_line_width(6); c.move_to(ex - 14, ey); c.line_to(ex + 14, ey); c.stroke()
        else:
            er = 26 if expr == "surprised" else 22
            c.arc(ex, ey, er, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
            c.arc(ex + lx * 8, ey + ly * 8, 11, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(1, 1, 1); c.arc(ex + lx * 8 + 4, ey + ly * 8 - 4, 4, 0, 2 * math.pi); c.fill()
    # mouth
    c.set_source_rgb(*INK); c.set_line_width(6)
    if expr in ("laugh", "surprised"):
        c.move_to(-46, -92); c.curve_to(-30, -45, 30, -45, 46, -92); c.close_path()
        c.set_source_rgb(0.8, 0.2, 0.3); c.fill_preserve(); c.set_source_rgb(*INK); c.stroke()
    else:
        c.move_to(-52, -94); c.curve_to(-25, -66, 25, -66, 52, -94); c.stroke()
    c.restore()

# ---------------- Ep 12: Little Crow + pebbles ----------------
CROW = (0.26, 0.28, 0.44)          # deep blue-black feathers
CROW_DARK = (0.17, 0.18, 0.3)
CROW_LIGHT = (0.42, 0.45, 0.64)
CROW_BEAK = (1.0, 0.68, 0.15)
CROW_SCARF = (0.95, 0.3, 0.32)     # her little red scarf
PEBBLE_COLS = [(0.66, 0.66, 0.7), (0.72, 0.6, 0.5), (0.55, 0.62, 0.72), (0.8, 0.76, 0.66), (0.6, 0.56, 0.62)]

def pebble(c, x, y, r=36, col=PEBBLE_COLS[0], rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(1.0, 0.78)
    c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.save(); c.translate(x - r * 0.35, y - r * 0.3); c.rotate(rot); c.scale(r * 0.3, r * 0.16)
    c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(1, 1, 1, 0.55); c.fill()

def crow(c, t, x, feet_y, sc=1.0, facing=1, jump=0.0, rot=0.0, expr="happy", look=(0, 0),
         wing=0.0, flap=False, tilt=0.0, neck=0.0, beak_open=0.0, carry=None, belly=0.0,
         sweat=False, think=False, squash=0.0, perch=False):
    """Little Crow (Ep 12). feet_y = ground line. tilt (rad) bends the head down (peck / peek),
    neck 0..1 stretches the neck, wing 0..1 raises the wing (flap=True flaps it), carry = pebble colour
    held in the beak, belly 0..1 = full tummy, expr: happy / laugh / surprised / sad / sleep."""
    c.save()
    c.translate(x, feet_y - jump); c.rotate(rot)
    c.scale(sc * facing * (1 + squash * 0.25), sc * (1 - squash * 0.25))
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    def blob(cx, cy, rx, ry, col, lw=6, ang=0.0):
        c.save(); c.translate(cx, cy); c.rotate(ang); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(lw); c.stroke()
    # legs + toes
    legs = 38 if perch else 62
    for d in (-1, 1):
        lx = d * 20
        c.move_to(lx, -legs - 10); c.line_to(lx, -6)
        c.set_source_rgb(*INK); c.set_line_width(16); c.stroke_preserve()
        c.set_source_rgb(*CROW_BEAK); c.set_line_width(8); c.stroke()
        for a in (-0.6, 0.0, 0.6):
            c.move_to(lx, -6); c.line_to(lx + 24 * math.sin(a + 0.5), -6 + 10 * math.cos(a))
            c.set_source_rgb(*INK); c.set_line_width(12); c.stroke_preserve()
            c.set_source_rgb(*CROW_BEAK); c.set_line_width(5); c.stroke()
    by = -legs - 70
    br = 74 * (1 + 0.5 * belly)
    # tail feathers
    for k, a in enumerate((-0.35, 0.0, 0.35)):
        c.save(); c.translate(-br * 0.8, by + 5); c.rotate(math.pi + a + 0.15)
        c.move_to(0, -16); c.curve_to(40, -26, 80, -16, 92, 0); c.curve_to(80, 16, 40, 26, 0, 16); c.close_path()
        c.set_source_rgb(*(CROW_DARK if k % 2 else CROW)); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(6); c.stroke(); c.restore()
    u = clamp((tilt - 1.0) / 1.5)    # leaning right down: neck grows from the front of the body
    sx, sy = 30 + 45 * u, by - 50 + 75 * u
    L = 70 + 120 * neck
    ang = -1.25 + tilt          # direction of neck (from +x axis)
    hx, hy = sx + L * math.cos(ang), sy + L * math.sin(ang)
    if u > 0.5:
        ang = -1.25 + tilt          # direction of neck (from +x axis)
        hx, hy = sx + L * math.cos(ang), sy + L * math.sin(ang)
        c.move_to(sx, sy); c.line_to(hx, hy)
        c.set_source_rgb(*INK); c.set_line_width(62); c.stroke_preserve()
        c.set_source_rgb(*CROW); c.set_line_width(48); c.stroke()
        # scarf
        blob(sx + 6, sy + 6, 52, 22, CROW_SCARF, 5, ang=0.25)
        c.move_to(sx - 30, sy + 10); c.line_to(sx - 70, sy + 40); c.line_to(sx - 40, sy + 48); c.close_path()
        c.set_source_rgb(*CROW_SCARF); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    # body + belly
    blob(0, by, br, 70 * (1 + 0.45 * belly), CROW, 7)
    blob(18, by + 18, br * 0.62, 42 * (1 + 0.4 * belly), CROW_LIGHT, 0.01)
    # wing (pivot on the shoulder)
    wa = wing
    if flap: wa = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 3.2)
    if think: wa = 0.0
    c.save(); c.translate(-5, by - 25)
    if think:   # wing tip on the chin, like "hmm"
        c.rotate(-1.0)
    else:
        c.rotate(0.35 - 2.1 * wa)
    c.move_to(0, -12)
    c.curve_to(40, -40, 110, -30, 140, 10); c.curve_to(120, 20, 110, 30, 96, 26)
    c.curve_to(90, 40, 70, 40, 62, 32); c.curve_to(40, 34, 10, 30, 0, 12); c.close_path()
    c.set_source_rgb(*CROW_DARK); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.restore()
    # neck + head
    if u <= 0.5:
        ang = -1.25 + tilt          # direction of neck (from +x axis)
        hx, hy = sx + L * math.cos(ang), sy + L * math.sin(ang)
        c.move_to(sx, sy); c.line_to(hx, hy)
        c.set_source_rgb(*INK); c.set_line_width(62); c.stroke_preserve()
        c.set_source_rgb(*CROW); c.set_line_width(48); c.stroke()
        # scarf
        blob(sx + 6, sy + 6, 52, 22, CROW_SCARF, 5, ang=0.25)
        c.move_to(sx - 30, sy + 10); c.line_to(sx - 70, sy + 40); c.line_to(sx - 40, sy + 48); c.close_path()
        c.set_source_rgb(*CROW_SCARF); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.save(); c.translate(hx, hy); c.rotate(tilt * 0.7)
    c.arc(0, 0, 60, 0, 2 * math.pi); c.set_source_rgb(*CROW); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    # head tuft
    for a in (-0.5, -0.1, 0.3):
        c.move_to(-10 + 30 * a, -55); c.curve_to(-20 + 40 * a, -95, 10 + 40 * a, -95, 5 + 40 * a, -70)
        c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    # beak
    bo = 0.35 * beak_open
    c.save(); c.translate(48, 4)
    c.save(); c.rotate(-bo)
    c.move_to(-6, -22); c.curve_to(30, -24, 60, -14, 82, 4); c.line_to(-6, 4); c.close_path()
    c.set_source_rgb(*CROW_BEAK); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.restore()
    c.save(); c.rotate(bo)
    c.move_to(-6, 4); c.line_to(76, 6); c.curve_to(50, 22, 20, 24, -6, 20); c.close_path()
    c.set_source_rgb(0.95, 0.55, 0.1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.restore()
    if carry is not None:
        pebble(c, 74, 10, 30, carry)
    c.restore()
    # cheek
    c.set_source_rgba(1, 0.45, 0.55, 0.5); c.arc(20, 26, 13, 0, 2 * math.pi); c.fill()
    # eyes
    lx, ly = look
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for (ex, ey, r) in ((-2, -14, 19), (30, -16, 21)):
        if expr == "laugh":
            c.set_source_rgb(1, 1, 1); c.set_line_width(7)
            c.new_sub_path(); c.arc(ex, ey + 4, r * 0.7, 1.1 * math.pi, 1.9 * math.pi); c.stroke()
        elif expr == "sleep" or ((t % 3.3) < 0.12 and expr == "happy"):
            c.set_source_rgb(1, 1, 1); c.set_line_width(6); c.move_to(ex - 12, ey); c.line_to(ex + 12, ey); c.stroke()
        else:
            er = r * (1.25 if expr == "surprised" else 1.0)
            c.arc(ex, ey, er, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
            pr = er * 0.5
            c.arc(ex + lx * er * 0.4, ey + ly * er * 0.4, pr, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(1, 1, 1)
            c.arc(ex + lx * er * 0.4 + pr * 0.4, ey + ly * er * 0.4 - pr * 0.4, pr * 0.35, 0, 2 * math.pi); c.fill()
            if expr == "sad":   # droopy brows
                c.set_source_rgb(1, 1, 1); c.set_line_width(5)
                c.move_to(ex - 14, ey - r - 4); c.line_to(ex + 12, ey - r - 14 + (ex > 10) * 4); c.stroke()
    if sweat:
        ph = (t * 1.6) % 1
        c.save(); c.translate(-40, -30 + 40 * ph); c.scale(1, 1.4); c.arc(0, 0, 10, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.55, 0.82, 1.0, 1 - ph); c.fill_preserve()
        c.set_source_rgba(0.2, 0.35, 0.7, 1 - ph); c.set_line_width(3); c.stroke()
    c.restore()
    c.restore()
