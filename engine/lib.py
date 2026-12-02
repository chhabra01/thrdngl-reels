import math, cairo

W, H = 1920, 1080
FPS = 30
GROUND = 950

BG = (0.953, 0.945, 0.925)
INK = (0.08, 0.08, 0.08)
GREY = (0.62, 0.62, 0.62)
WHITE = (1, 1, 1)
YELLOW = (0.976, 0.847, 0.369)
ORANGE = (0.910, 0.392, 0.173)
GREEN = (0.180, 0.620, 0.310)
RED = (0.878, 0.282, 0.282)
PURPLE = (0.416, 0.294, 0.769)
BLUE = (0.231, 0.435, 0.847)
COIN = (0.969, 0.788, 0.282)
PINK = (0.965, 0.745, 0.745)
PALE_GREEN = (0.800, 0.925, 0.800)
STICKY = (0.992, 0.902, 0.541)
BOX = (0.851, 0.627, 0.400)

FONT = "Mali"
MONO = "DejaVu Sans Mono"


# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def prog(t, t0, dur):
    return clamp((t - t0) / dur) if dur > 0 else (1.0 if t >= t0 else 0.0)

def ease_out(p):
    return 1 - (1 - p) ** 3

def ease_in_out(p):
    return 3 * p * p - 2 * p * p * p

def ease_back(p):
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2

def lerp(a, b, p):
    return a + (b - a) * p


# ---------- primitives ----------
def rgb(ctx, c, a=1.0):
    ctx.set_source_rgba(c[0], c[1], c[2], a)

def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()

def font(ctx, size, bold=True, face=FONT):
    ctx.select_font_face(face, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)

def text_w(ctx, s, size, bold=True, face=FONT):
    font(ctx, size, bold, face)
    return ctx.text_extents(s).x_advance

def text(ctx, s, x, y, size, color=INK, align="left", bold=True, face=FONT, alpha=1.0):
    ctx.new_path()
    font(ctx, size, bold, face)
    w = ctx.text_extents(s).x_advance
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    rgb(ctx, color, alpha)
    ctx.move_to(x, y)
    ctx.show_text(s)
    ctx.new_path()
    return w

def line(ctx, pts, width, color, alpha=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_width(width)
    rgb(ctx, color, alpha)
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.stroke()


def boxed(ctx, x, y, w, h, r, fill, outline=3.5, shadow=7, shadow_col=INK):
    """Rounded box with hard offset shadow and black outline (reference style)."""
    if shadow:
        rrect(ctx, x, y + shadow, w, h, r)
        rgb(ctx, shadow_col)
        ctx.fill()
    rrect(ctx, x, y, w, h, r)
    rgb(ctx, fill)
    ctx.fill_preserve()
    if outline:
        ctx.set_line_width(outline)
        rgb(ctx, INK)
        ctx.stroke()
    else:
        ctx.new_path()


def pill(ctx, cx, cy, s, size=34, fill=WHITE, fg=INK, padx=28, pady=16, shadow=6):
    w = text_w(ctx, s, size) + padx * 2
    h = size + pady * 2
    x, y = cx - w / 2, cy - h / 2
    boxed(ctx, x, y, w, h, h / 2, fill, shadow=shadow)
    text(ctx, s, cx, cy + size * 0.36, size, fg, align="center")
    return w, h


def bubble(ctx, x, y, s, size=30, tail_x=None, tail_dir=1):
    """Speech bubble; (x,y) = top-left. Tail drops from bottom."""
    w = text_w(ctx, s, size) + 56
    h = size + 40
    if tail_x is None:
        tail_x = x + 70
    # shadow
    rrect(ctx, x, y + 6, w, h, 18)
    rgb(ctx, INK, 0.18)
    ctx.fill()
    rrect(ctx, x, y, w, h, 18)
    rgb(ctx, WHITE)
    ctx.fill_preserve()
    ctx.set_line_width(3.5)
    rgb(ctx, INK)
    ctx.stroke()
    # tail
    ctx.move_to(tail_x - 14, y + h - 2)
    ctx.line_to(tail_x + 4 * tail_dir, y + h + 34)
    ctx.line_to(tail_x + 14, y + h - 2)
    rgb(ctx, WHITE)
    ctx.fill_preserve()
    rgb(ctx, INK)
    ctx.set_line_width(3.5)
    ctx.stroke()
    ctx.rectangle(tail_x - 12, y + h - 6, 24, 6)
    rgb(ctx, WHITE)
    ctx.fill()
    text(ctx, s, x + w / 2, y + h / 2 + size * 0.36, size, align="center")
    return w, h


def coin(ctx, cx, cy, r, label, size=None):
    ctx.arc(cx, cy + 8, r, 0, 2 * math.pi)
    rgb(ctx, INK)
    ctx.fill()
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    rgb(ctx, COIN)
    ctx.fill_preserve()
    ctx.set_line_width(4)
    rgb(ctx, INK)
    ctx.stroke()
    ctx.arc(cx, cy, r * 0.82, 0, 2 * math.pi)
    ctx.set_line_width(2.5)
    rgb(ctx, INK, 0.25)
    ctx.stroke()
    size = size or r * 0.5
    text(ctx, label, cx, cy + size * 0.36, size, align="center")


def sticky(ctx, cx, cy, w, h, angle, lines, size=40):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(angle)
    ctx.rectangle(-w / 2 + 8, -h / 2 + 10, w, h)
    rgb(ctx, INK, 0.15)
    ctx.fill()
    ctx.rectangle(-w / 2, -h / 2, w, h)
    rgb(ctx, STICKY)
    ctx.fill()
    # tape
    ctx.rectangle(-60, -h / 2 - 16, 120, 34)
    rgb(ctx, (0.85, 0.85, 0.8), 0.75)
    ctx.fill()
    n = len(lines)
    for i, (s, a) in enumerate(lines):
        y = (i - (n - 1) / 2) * size * 1.45 + size * 0.36
        text(ctx, s, 0, y, size, align="center", alpha=a)
    ctx.restore()


def arrow(ctx, p0, p1, p, color=INK, width=4.5, ctrl=None, head=18):
    """Arrow from p0 to p1 drawn up to progress p (0..1), optional quadratic ctrl."""
    if p <= 0:
        return
    pts = []
    n = 40
    for i in range(int(n * p) + 1):
        u = i / n
        if ctrl:
            x = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * ctrl[0] + u * u * p1[0]
            y = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * ctrl[1] + u * u * p1[1]
        else:
            x, y = lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u)
        pts.append((x, y))
    if len(pts) < 2:
        return
    line(ctx, pts, width, color)
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    ang = math.atan2(y2 - y1, x2 - x1)
    line(ctx, [(x2 - head * math.cos(ang - 0.5), y2 - head * math.sin(ang - 0.5)), (x2, y2),
               (x2 - head * math.cos(ang + 0.5), y2 - head * math.sin(ang + 0.5))], width, color)


def tee_path(ctx, cx, cy, w):
    pts = [(-0.14, -0.45), (0.0, -0.37), (0.14, -0.45), (0.31, -0.40), (0.52, -0.16),
           (0.41, -0.03), (0.31, -0.13), (0.31, 0.47), (-0.31, 0.47), (-0.31, -0.13),
           (-0.41, -0.03), (-0.52, -0.16), (-0.31, -0.40)]
    ctx.move_to(cx + pts[0][0] * w, cy + pts[0][1] * w)
    # collar curve
    ctx.curve_to(cx - 0.10 * w, cy - 0.38 * w, cx + 0.10 * w, cy - 0.38 * w, cx + 0.14 * w, cy - 0.45 * w)
    for x, y in pts[3:]:
        ctx.line_to(cx + x * w, cy + y * w)
    ctx.close_path()


def tee(ctx, cx, cy, w, color=INK, outline=True, fill_p=1.0):
    tee_path(ctx, cx, cy, w)
    rgb(ctx, WHITE)
    ctx.fill()
    if fill_p > 0:
        ctx.save()
        tee_path(ctx, cx, cy, w)
        ctx.clip()
        top = cy + 0.47 * w - (0.95 * w) * fill_p
        ctx.rectangle(cx - w, top, 2 * w, 2 * w)
        rgb(ctx, color)
        ctx.fill()
        ctx.restore()
    if outline:
        tee_path(ctx, cx, cy, w)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_width(max(3, w * 0.012))
        rgb(ctx, INK)
        ctx.stroke()


def figure(ctx, x, color=INK, pose="idle", t=0.0, face=1, s=1.0, label=None, label_col=None,
           g=GROUND, walk_phase=None):
    # ground shadow
    ctx.save()
    ctx.translate(x, g + 2)
    ctx.scale(1, 0.16)
    ctx.arc(0, 0, 55 * s, 0, 2 * math.pi)
    ctx.restore()
    rgb(ctx, INK, 0.08)
    ctx.fill()

    ctx.save()
    ctx.translate(x, g)
    ctx.scale(face * s, s)
    bob = math.sin(t * 2.4) * 2.5
    sh = (0, -248 + bob)
    hip = (0, -150)
    head = (0, -292 + bob)
    lw = 12
    if pose == "walk" or walk_phase is not None:
        ph = walk_phase if walk_phase is not None else t * 7
        a = math.sin(ph)
        ff = (a * 40, -max(0, math.cos(ph)) * 10)
        bf = (-a * 40, -max(0, -math.cos(ph)) * 10)
        legs_f = [hip, (a * 22 + 8, -75), ff]
        legs_b = [hip, (-a * 22 + 8, -75), bf]
        arm_f = [sh, (-a * 18 + 6, -190), (-a * 30 + 10, -135)]
        arm_b = [sh, (a * 18 + 6, -190), (a * 30 + 10, -135)]
    else:
        legs_f = [hip, (12, -75), (24, 0)]
        legs_b = [hip, (-6, -75), (-20, 0)]
        arm_b = [sh, (-14, -190), (-22, -134)]
        arm_f = [sh, (16, -190), (26, -134)]
        if pose == "point":
            arm_f = [sh, (60, -262), (112, -292)]
        elif pose == "cheer":
            w = math.sin(t * 9) * 6
            arm_f = [sh, (34, -306), (50 + w, -364)]
            arm_b = [sh, (-34, -306), (-50 - w, -364)]
        elif pose == "hold":
            arm_f = [sh, (26, -306), (16, -366)]
            arm_b = [sh, (-26, -306), (-16, -366)]
        elif pose == "shock":
            arm_f = [sh, (46, -268), (58, -322)]
            arm_b = [sh, (-46, -268), (-58, -322)]
        elif pose == "think":
            arm_f = [sh, (36, -196), (16, -272)]
        elif pose == "facepalm":
            arm_f = [sh, (40, -232), (14, -292)]
        elif pose == "wave":
            w = math.sin(t * 8) * 14
            arm_f = [sh, (50, -290), (70 + w, -350)]
        elif pose == "present":
            arm_f = [sh, (70, -218), (126, -228)]
    line(ctx, legs_b, lw, GREY)
    line(ctx, arm_b, lw, GREY)
    line(ctx, [sh, hip], lw, color)
    line(ctx, [(0, -268 + bob), sh], lw, color)
    line(ctx, legs_f, lw, color)
    line(ctx, arm_f, lw, color)
    ctx.arc(head[0], head[1], 26, 0, 2 * math.pi)
    rgb(ctx, color)
    ctx.fill()
    ctx.restore()
    if label:
        text(ctx, label, x, g + 40, 22, label_col or color, align="center")


def heading(ctx, t, s, x=110, y=124, size=66):
    w = text_w(ctx, s, size)
    p = ease_out(prog(t, 0.05, 0.5))
    if p > 0:
        rrect(ctx, x - 14, y - size * 0.36, (w + 30) * p, size * 0.5, 10)
        rgb(ctx, YELLOW)
        ctx.fill()
    a = ease_out(prog(t, 0.0, 0.35))
    ctx.save()
    ctx.translate(0, (1 - a) * 14)
    text(ctx, s, x, y, size, alpha=a)
    ctx.restore()


def pop(ctx, t, t0, cx, cy, fn, dur=0.42, out_t=None, out_dur=0.25):
    p = prog(t, t0, dur)
    if p <= 0:
        return
    a = clamp(p * 2.2)
    sc = lerp(0.55, 1.0, ease_back(p))
    if out_t is not None and t > out_t:
        q = prog(t, out_t, out_dur)
        if q >= 1:
            return
        a *= 1 - q
        sc *= lerp(1, 0.85, q)
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(sc, sc)
    ctx.translate(-cx, -cy)
    ctx.push_group()
    ctx.new_path()
    fn()
    ctx.new_path()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)
    ctx.restore()


def fade(ctx, a, fn):
    if a <= 0:
        return
    if a >= 1:
        fn()
        return
    ctx.push_group()
    ctx.new_path()
    fn()
    ctx.new_path()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(a)


def source_line(ctx, s):
    text(ctx, s, 60, 1046, 19, (0.55, 0.55, 0.55), bold=False, face="Mali Medium")


def rupee(n):
    s = str(int(round(n)))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts) + "," + tail
    return "₹" + s


# ---------- background ----------
def make_bg():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    rgb(ctx, BG)
    ctx.paint()
    # dot grid
    rgb(ctx, (0.84, 0.82, 0.78))
    for yy in range(18, H, 36):
        for xx in range(18, W, 36):
            ctx.arc(xx, yy, 1.7, 0, 2 * math.pi)
            ctx.fill()
    # faded skyline
    bcol = (0.905, 0.885, 0.845)
    wcol = (0.945, 0.935, 0.91)
    blds = [(40, 300, 210), (270, 190, 140), (430, 380, 170), (1180, 260, 190),
            (1390, 420, 150), (1560, 220, 230), (1810, 330, 130)]
    for bx, bh, bw in blds:
        ctx.rectangle(bx, GROUND - bh, bw, bh)
        rgb(ctx, bcol)
        ctx.fill()
        for wy in range(int(GROUND - bh + 26), GROUND - 50, 46):
            for wx in range(bx + 20, bx + bw - 30, 40):
                ctx.rectangle(wx, wy, 20, 26)
                rgb(ctx, wcol)
                ctx.fill()
    # crane
    rgb(ctx, bcol)
    ctx.rectangle(980, GROUND - 560, 16, 560)
    ctx.fill()
    ctx.rectangle(760, GROUND - 560, 420, 14)
    ctx.fill()
    ctx.set_line_width(3)
    ctx.move_to(1120, GROUND - 546)
    ctx.line_to(1120, GROUND - 440)
    ctx.stroke()
    # ground
    ctx.set_line_width(5)
    rgb(ctx, INK)
    ctx.move_to(0, GROUND)
    for xx in range(0, W + 40, 40):
        ctx.line_to(xx, GROUND + math.sin(xx * 0.013) * 1.4)
    ctx.stroke()
    # brand mark
    text(ctx, "ThrdAngl Studio", W - 60, 1040, 32, align="right")
    return surf
