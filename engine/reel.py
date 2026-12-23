"""ThrdAngl 9:16 explainer Reel engine.

Usage:
  python3 reel.py SPEC.json VO.mp3 OUT_DIR            # full render
  python3 reel.py SPEC.json VO.mp3 OUT_DIR --preview  # key frames only
Spec: see SPEC.md.
"""
import json, math, os, re, subprocess, sys, wave
from multiprocessing import Pool
import cairo
import lib
from lib import (rgb, rrect, font, text_w, text, line, boxed, pill, bubble, coin, sticky, arrow, tee,
                 figure, pop, fade, prog, ease_out, ease_in_out, ease_back, lerp, clamp, rupee,
                 INK, GREY, WHITE, YELLOW, ORANGE, GREEN, RED, PURPLE, BLUE, COIN, PINK, BOX, MONO)
import align

W, H, FPS = 1080, 1920, 30
G = 1390                     # ground line
TEE_COL = (0.14, 0.14, 0.16)
OWNER = ORANGE
HANDLE = "@thrdngl.explains"
COLORS = {"white": WHITE, "red": RED, "green": GREEN, "orange": ORANGE, "yellow": YELLOW,
          "purple": PURPLE, "blue": BLUE, "ink": INK}
FG = {"white": INK, "yellow": INK}


def col(name):
    return COLORS.get(name or "white", WHITE)


def fgc(name):
    return FG.get(name or "white", WHITE)


# ---------------------------------------------------------------- text helpers
def wrap(ctx, s, size, maxw, bold=True, face=lib.FONT):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if text_w(ctx, t, size, bold, face) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def heading(ctx, t, s, instant=False):
    size = 66
    lines = wrap(ctx, s, size, 930)
    if len(lines) > 2:
        size = 56
        lines = wrap(ctx, s, size, 940)
    y = 330
    for i, ln in enumerate(lines):
        w_ = text_w(ctx, ln, size)
        p = 1 if instant else ease_out(prog(t, 0.05 + i * 0.08, 0.45))
        rrect(ctx, 62, y - size * 0.36, (w_ + 30) * p, size * 0.5, 10)
        rgb(ctx, YELLOW)
        ctx.fill()
        a = 1 if instant else ease_out(prog(t, i * 0.08, 0.3))
        text(ctx, ln, 76, y, size, alpha=a)
        y += size * 1.25
    return y


def mpill(ctx, t, t0, cx, cy, s, size=34, color="white", out_t=None, padx=28, pady=16, maxw=960):
    w_ = text_w(ctx, s, size) + padx * 2
    if w_ > maxw:
        size = size * maxw / w_
        w_ = maxw
    cx = min(max(cx, w_ / 2 + 30), W - w_ / 2 - 30)
    pop(ctx, t, t0, cx, cy, lambda: pill(ctx, cx, cy, s, size, col(color), fgc(color), padx=padx, pady=pady),
        out_t=out_t)
    return w_


# ---------------------------------------------------------------- icons (drawn in a ~200x180 box at cx,cy)
def icon(ctx, kind, cx, cy, s=1.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(s, s)
    if kind == "box":
        bw, bh = 170, 130
        x, by = -bw / 2 - 12, bh / 2 + 10
        ctx.move_to(x, by - bh); ctx.line_to(x + 28, by - bh - 30); ctx.line_to(x + bw + 28, by - bh - 30); ctx.line_to(x + bw, by - bh); ctx.close_path()
        rgb(ctx, (0.93, 0.74, 0.52)); ctx.fill_preserve(); ctx.set_line_width(3.5); rgb(ctx, INK); ctx.stroke()
        ctx.move_to(x + bw, by - bh); ctx.line_to(x + bw + 28, by - bh - 30); ctx.line_to(x + bw + 28, by - 30); ctx.line_to(x + bw, by); ctx.close_path()
        rgb(ctx, (0.75, 0.53, 0.33)); ctx.fill_preserve(); rgb(ctx, INK); ctx.stroke()
        ctx.rectangle(x, by - bh, bw, bh); rgb(ctx, BOX); ctx.fill_preserve(); rgb(ctx, INK); ctx.stroke()
        ctx.rectangle(x + bw / 2 - 15, by - bh, 30, bh * 0.45); rgb(ctx, (0.96, 0.9, 0.78)); ctx.fill()
    elif kind == "card":
        boxed(ctx, -120, -76, 240, 152, 18, BLUE)
        ctx.rectangle(-118, -40, 236, 28); rgb(ctx, INK); ctx.fill()
        boxed(ctx, -94, 6, 46, 34, 6, COIN, outline=2.5, shadow=0)
        text(ctx, "•••• 4417", 96, 34, 20, WHITE, align="right", face=MONO)
    elif kind in ("ad", "reel"):
        boxed(ctx, -80, -110, 160, 220, 16, WHITE)
        ctx.rectangle(-68, -80, 136, 140); rgb(ctx, (0.93, 0.91, 0.87)); ctx.fill()
        tee(ctx, 0, -6, 92, TEE_COL)
        ctx.arc(0, -4, 20, 0, 6.283); rgb(ctx, WHITE, 0.9); ctx.fill()
        ctx.move_to(-6, -14); ctx.line_to(10, -4); ctx.line_to(-6, 6); ctx.close_path(); rgb(ctx, INK); ctx.fill()
        rrect(ctx, -68, 72, 136, 26, 7); rgb(ctx, BLUE); ctx.fill()
    elif kind == "tee":
        tee(ctx, 0, 0, 200, TEE_COL)
    elif kind == "phone":
        boxed(ctx, -70, -120, 140, 240, 22, (0.16, 0.16, 0.17))
        rrect(ctx, -60, -104, 120, 208, 12); rgb(ctx, WHITE); ctx.fill()
        tee(ctx, 0, -30, 80, TEE_COL)
    elif kind == "calendar":
        boxed(ctx, -100, -90, 200, 180, 14, WHITE)
        ctx.rectangle(-98, -88, 196, 40); rgb(ctx, RED); ctx.fill()
        for r in range(3):
            for c in range(5):
                ctx.rectangle(-84 + c * 35, -34 + r * 38, 26, 28)
                rgb(ctx, GREEN if (r * 5 + c) % 3 else (0.85, 0.85, 0.85)); ctx.fill()
    elif kind == "camera":
        boxed(ctx, -110, -60, 220, 140, 18, (0.2, 0.2, 0.22))
        boxed(ctx, -40, -84, 80, 30, 6, (0.2, 0.2, 0.22), shadow=0)
        ctx.arc(0, 10, 48, 0, 6.283); rgb(ctx, WHITE); ctx.fill_preserve(); ctx.set_line_width(4); rgb(ctx, INK); ctx.stroke()
        ctx.arc(0, 10, 28, 0, 6.283); rgb(ctx, BLUE); ctx.fill()
        ctx.arc(80, -34, 9, 0, 6.283); rgb(ctx, RED); ctx.fill()
    elif kind == "chart":
        boxed(ctx, -110, -90, 220, 180, 14, WHITE)
        for i, h_ in enumerate([40, 70, 55, 110]):
            ctx.rectangle(-80 + i * 44, 70 - h_, 30, h_); rgb(ctx, GREEN if i == 3 else (0.8, 0.78, 0.72)); ctx.fill()
        arrow(ctx, (-80, 40), (70, -60), 1.0, RED, 5, head=16)
    elif kind == "bank":
        ctx.move_to(-110, -40); ctx.line_to(0, -100); ctx.line_to(110, -40); ctx.close_path()
        rgb(ctx, WHITE); ctx.fill_preserve(); ctx.set_line_width(3.5); rgb(ctx, INK); ctx.stroke()
        for i in range(4):
            ctx.rectangle(-90 + i * 52, -32, 24, 100); rgb(ctx, WHITE); ctx.fill_preserve(); rgb(ctx, INK); ctx.stroke()
        ctx.rectangle(-115, 70, 230, 22); rgb(ctx, WHITE); ctx.fill_preserve(); rgb(ctx, INK); ctx.stroke()
    elif kind == "people":
        for i, dx in enumerate([-60, 0, 60]):
            c = [ORANGE, INK, BLUE][i]
            ctx.arc(dx, -40, 22, 0, 6.283); rgb(ctx, c); ctx.fill()
            rrect(ctx, dx - 28, -12, 56, 80, 26); rgb(ctx, c); ctx.fill()
    elif kind == "clock":
        ctx.arc(0, 0, 80, 0, 6.283); rgb(ctx, WHITE); ctx.fill_preserve(); ctx.set_line_width(5); rgb(ctx, INK); ctx.stroke()
        line(ctx, [(0, 0), (0, -52)], 6, INK); line(ctx, [(0, 0), (38, 18)], 6, INK)
    elif kind == "megaphone":
        ctx.move_to(-90, -30); ctx.line_to(40, -80); ctx.line_to(40, 80); ctx.line_to(-90, 30); ctx.close_path()
        rgb(ctx, ORANGE); ctx.fill_preserve(); ctx.set_line_width(3.5); rgb(ctx, INK); ctx.stroke()
        ctx.rectangle(40, -30, 30, 60); rgb(ctx, INK); ctx.fill()
    elif kind == "money":
        boxed(ctx, -110, -60, 220, 120, 12, GREEN)
        ctx.arc(0, 0, 34, 0, 6.283); rgb(ctx, (0.85, 0.95, 0.85)); ctx.fill()
        text(ctx, "₹", 0, 16, 44, INK, align="center")
    elif kind == "store":
        boxed(ctx, -110, -40, 220, 130, 8, WHITE)
        for i in range(5):
            ctx.rectangle(-110 + i * 44, -80, 44, 40); rgb(ctx, RED if i % 2 == 0 else WHITE); ctx.fill_preserve(); ctx.set_line_width(3); rgb(ctx, INK); ctx.stroke()
        ctx.rectangle(-30, 20, 60, 70); rgb(ctx, BLUE); ctx.fill()
    else:
        ctx.arc(0, 0, 70, 0, 6.283); rgb(ctx, YELLOW); ctx.fill_preserve(); ctx.set_line_width(4); rgb(ctx, INK); ctx.stroke()
        text(ctx, kind[:2].upper(), 0, 16, 44, align="center")
    ctx.restore()


def phone_post(ctx, x, y, price, product):
    boxed(ctx, x, y, 320, 640, 44, (0.16, 0.16, 0.17))
    rrect(ctx, x + 18, y + 30, 284, 580, 26); rgb(ctx, WHITE); ctx.fill()
    ctx.arc(x + 48, y + 66, 16, 0, 6.283); rgb(ctx, ORANGE); ctx.fill()
    text(ctx, "@streetlabel", x + 74, y + 74, 21)
    ctx.rectangle(x + 18, y + 100, 284, 284); rgb(ctx, (0.93, 0.91, 0.87)); ctx.fill()
    tee(ctx, x + 160, y + 248, 200, TEE_COL)
    ctx.arc(x + 160, y + 215, 16, 0, 6.283); rgb(ctx, YELLOW); ctx.fill()
    hx, hy = x + 46, y + 420
    ctx.move_to(hx, hy + 10); ctx.curve_to(hx - 26, hy - 8, hx - 10, hy - 26, hx, hy - 12)
    ctx.curve_to(hx + 10, hy - 26, hx + 26, hy - 8, hx, hy + 10); rgb(ctx, RED); ctx.fill()
    text(ctx, price, x + 38, y + 490, 38)
    text(ctx, product, x + 38, y + 530, 20, (0.45, 0.45, 0.45), face="Mali Medium", bold=False)


def ad_tile(ctx, x, y, w, h, style, label):
    boxed(ctx, x, y, w, h, 24, WHITE)
    ctx.arc(x + 32, y + 34, 13, 0, 6.283); rgb(ctx, ORANGE); ctx.fill()
    text(ctx, label, x + 54, y + 42, 22, (0.45, 0.45, 0.45))
    ix, iy, iw, ih = x + 16, y + 66, w - 32, h - 140
    if style == "boring":
        ctx.rectangle(ix, iy, iw, ih); rgb(ctx, (0.86, 0.86, 0.86)); ctx.fill()
        text(ctx, "LOGO", ix + iw / 2, iy + ih / 2 + 18, 54, (0.68, 0.68, 0.68), align="center")
        text(ctx, "slow logo intro", ix + iw / 2, iy + ih - 24, 20, (0.6, 0.6, 0.6), align="center", face="Mali Medium", bold=False)
    else:
        ctx.rectangle(ix, iy, iw, ih); rgb(ctx, YELLOW); ctx.fill()
        tee(ctx, ix + iw / 2, iy + ih / 2 + 30, iw * 0.62, TEE_COL)
        text(ctx, "WAIT.", ix + iw / 2, iy + 62, 50, INK, align="center")
    rrect(ctx, x + 16, y + h - 60, w - 32, 40, 10)
    rgb(ctx, BLUE if style != "boring" else (0.7, 0.7, 0.7)); ctx.fill()
    text(ctx, "Shop now", x + w / 2, y + h - 32, 22, WHITE, align="center")


# ---------------------------------------------------------------- layouts
# each layout: draw(ctx, t, P, A) and sfx(P, A) -> [(t, name)]
# A(x) resolves an anchor (phrase or seconds) to scene-local time.

def L_phone(ctx, t, P, A, fig):
    pop(ctx, t, A(P.get("phone_at", 0.15)), 280, 790, lambda: phone_post(ctx, 120, 470, P["price"], P.get("product", "Oversized tee")))
    if "price_at" in P:
        mpill(ctx, t, A(P["price_at"]), 760, 560, P["price"], 50, "orange")
        arrow(ctx, (640, 585), (335, 950), ease_out(prog(t, A(P["price_at"]) + 0.3, 0.5)), ctrl=(430, 620))
    for i, p in enumerate(P.get("pills", [])):
        mpill(ctx, t, A(p["at"]), 770, 740 + i * 110, p["text"], p.get("size", 38), p.get("color", "white"))
    if P.get("bubbles"):
        fig["bubbles"] = P["bubbles"]


def S_phone(P, A):
    e = [(A(P.get("phone_at", 0.15)), "bigpop")]
    if "price_at" in P:
        e += [(A(P["price_at"]), "pop"), (A(P["price_at"]) + 0.3, "swish")]
    e += [(A(p["at"]), "hit" if p.get("color") == "red" else "pop") for p in P.get("pills", [])]
    return e


def L_receipt(ctx, t, P, A, fig):
    rows = P["rows"]
    h = 150 + len(rows) * 96 + (150 if "total" in P else 40)
    y0 = 480
    pop(ctx, t, A(P.get("card_at", 0.2)), 540, y0 + h / 2, lambda: (
        boxed(ctx, 80, y0, 920, h, 16, WHITE, outline=2.5, shadow=8, shadow_col=(0.82, 0.80, 0.75)),
        text(ctx, P.get("title", "KHARCHA"), 130, y0 + 70, 30, face=MONO),
        line(ctx, [(130, y0 + 96), (950, y0 + 96)], 2, (0.75, 0.75, 0.75))))
    for i, r in enumerate(rows):
        p = ease_out(prog(t, A(r["at"]), 0.35))
        if p <= 0:
            continue
        y = y0 + 180 + i * 96
        ctx.save(); ctx.translate((1 - p) * 24, 0)
        text(ctx, r["label"], 130, y, 40, face=MONO, bold=False, alpha=p)
        text(ctx, r["value"], 950, y, 40, face=MONO, align="right", alpha=p)
        ctx.restore()
    if "total" in P:
        ty = y0 + 180 + len(rows) * 96
        lp = ease_out(prog(t, A(P["total"]["at"]) - 0.4, 0.35))
        if lp > 0:
            line(ctx, [(130, ty - 40), (130 + 820 * lp, ty - 40)], 3, INK)
            text(ctx, P["total"].get("label", "TOTAL"), 130, ty + 40, 42, face=MONO, alpha=lp)
        mpill(ctx, t, A(P["total"]["at"]), 840, ty + 26, P["total"]["value"], 44, P["total"].get("color", "red"))
    if "note" in P:
        mpill(ctx, t, A(P["note"]["at"]), 540, y0 + h + 110, P["note"]["text"], 34, P["note"].get("color", "yellow"))
    fig["hide"] = True


def S_receipt(P, A):
    e = [(A(P.get("card_at", 0.2)), "pop")] + [(A(r["at"]), "key") for r in P["rows"]]
    if "total" in P:
        e += [(A(P["total"]["at"]) - 0.4, "swish"), (A(P["total"]["at"]), "chaching")]
    if "note" in P:
        e.append((A(P["note"]["at"]), "pop"))
    return e


def L_icons(ctx, t, P, A, fig):
    items = P["items"]
    n = len(items)
    step = 230 if n <= 3 else 190
    for i, it in enumerate(items):
        y = 560 + i * step
        pop(ctx, t, A(it["at"]), 230, y, lambda it=it, y=y: icon(ctx, it["icon"], 230, y, 0.9 if n > 3 else 1.0))
        mpill(ctx, t, A(it["at"]) + 0.25, 680, y, it["text"], it.get("size", 36), it.get("color", "white"))
    if "highlight" in P:
        hl = P["highlight"]
        cy = 560 + n * step + 20
        def big():
            pulse = 1 + 0.035 * math.sin((t - A(hl["at"]) - 0.5) * 7) if t > A(hl["at"]) + 0.5 else 1
            ctx.save(); ctx.translate(540, cy); ctx.scale(pulse, pulse); ctx.translate(-540, -cy)
            w_ = text_w(ctx, hl["text"], 46) + 56
            pill(ctx, 540, cy, hl["text"], 46 if w_ < 960 else 46 * 960 / w_, col(hl.get("color", "red")), fgc(hl.get("color", "red")))
            ctx.restore()
        pop(ctx, t, A(hl["at"]), 540, cy, big)


def S_icons(P, A):
    e = []
    for it in P["items"]:
        e += [(A(it["at"]), "pop"), (A(it["at"]) + 0.25, "pop")]
    if "highlight" in P:
        e.append((A(P["highlight"]["at"]), "hit"))
    return e


def L_equation(ctx, t, P, A, fig):
    st = P["start"]
    def lp(x, cy, s, size, color, t0):
        w_ = text_w(ctx, s, size) + 56
        pop(ctx, t, t0, x + w_ / 2, cy, lambda: pill(ctx, x + w_ / 2, cy, s, size, col(color), fgc(color)))
    lp(70, 520, f"{st['label']} {rupee(st['value'])}", 40, "green", A(st["at"]))
    bal = st["value"]
    for i, m in enumerate(P["minus"]):
        lp(100, 625 + i * 100, f"− {rupee(m['value'])}  {m['label']}", 34, "white", A(m["at"]))
        bal -= m["value"] * ease_in_out(prog(t, A(m["at"]) + 0.2, 0.55))
    res = P.get("result", {})
    done_t = A(res["at"]) if "at" in res else 1e9
    def c():
        bump = 1 + 0.08 * math.sin(prog(t, done_t, 0.4) * math.pi)
        ctx.save(); ctx.translate(800, 930); ctx.scale(bump, bump); ctx.translate(-800, -930)
        done = t > done_t
        lab = res.get("display", rupee(bal)) if done else rupee(bal)
        coin(ctx, 800, 930, 145, lab, 62)
        if done and res.get("small"):
            text(ctx, res["small"], 800, 880, 24, (0.35, 0.3, 0.1), align="center")
        ctx.restore()
    pop(ctx, t, A(P.get("coin_at", st["at"])), 800, 930, c)
    fig["pose"] = fig.get("pose") or "hold"
    fig["x"] = 800
    if "note" in P:
        mpill(ctx, t, A(P["note"]["at"]), 800, 690, P["note"]["text"], 36, P["note"].get("color", "yellow"))


def S_equation(P, A):
    e = [(A(P["start"]["at"]), "pop"), (A(P.get("coin_at", P["start"]["at"])), "bigpop")]
    for m in P["minus"]:
        e.append((A(m["at"]), "pop"))
        e += [(A(m["at"]) + 0.2 + k * 0.07, "coin") for k in range(7)]
    if "at" in P.get("result", {}):
        e.append((A(P["result"]["at"]), "ding"))
    if "note" in P:
        e.append((A(P["note"]["at"]), "pop"))
    return e


def L_bars(ctx, t, P, A, fig):
    bars = P["bars"]
    n = len(bars)
    bw = min(130, 880 / n - 30)
    gap = (960 - n * bw) / max(1, n - 1) if n > 1 else 0
    vmax = max(b["value"] for b in bars)
    k = 640 / vmax
    t0 = A(P.get("grow_at", 0.3))
    hl = P.get("highlight")
    for i, b in enumerate(bars):
        x = 60 + i * (bw + gap)
        p = ease_out(prog(t, t0 + i * 0.18, 0.5))
        if p <= 0:
            continue
        h = b["value"] * k * p
        c = col(b["color"]) if b.get("color") else (0.86, 0.83, 0.77)
        if hl and hl["index"] == i and t > A(hl["at"]):
            c = col(hl.get("color", "red"))
        boxed(ctx, x, G - h, bw, h, 8, c, outline=3.5, shadow=0)
        text(ctx, b.get("show", f"₹{b['value']}"), x + bw / 2, G - h - 18, 30, align="center", alpha=p)
        text(ctx, b["label"], x + bw / 2, G + 42, 24, align="center", alpha=p)
    if hl:
        i = hl["index"]
        x = 60 + i * (bw + gap) + bw / 2
        top = G - bars[i]["value"] * k
        mpill(ctx, t, A(hl["at"]), x, top - 140, hl["text"], 34, hl.get("color", "red"))
        arrow(ctx, (x, top - 100), (x, top - 60), ease_out(prog(t, A(hl["at"]) + 0.3, 0.3)), col(hl.get("color", "red")))
    fig["hide"] = True


def S_bars(P, A):
    t0 = A(P.get("grow_at", 0.3))
    e = [(t0 + i * 0.18, "tick") for i in range(len(P["bars"]))]
    if P.get("highlight"):
        e += [(A(P["highlight"]["at"]), "hit"), (A(P["highlight"]["at"]), "pop")]
    return e


def L_compare(ctx, t, P, A, fig):
    a, b = P["a"], P["b"]
    pop(ctx, t, A(a["at"]), 280, 820, lambda: ad_tile(ctx, 70, 500, 420, 640, a.get("style", "boring"), a.get("label", "Ad A")))
    pop(ctx, t, A(b["at"]), 800, 820, lambda: ad_tile(ctx, 590, 500, 420, 640, b.get("style", "hook"), b.get("label", "Ad B")))
    if "tag" in b:
        mpill(ctx, t, A(b["tag"]["at"]), 800, 450, b["tag"]["text"], 28, "green")
    if "price" in a:
        mpill(ctx, t, A(a["price"]["at"]), 280, 1220, a["price"]["text"], 36, a["price"].get("color", "red"))
    if "old" in b:
        oa = A(b["old"]["at"])
        na = A(b["new"]["at"]) if "new" in b else 1e9
        def old():
            pill(ctx, 800, 1220, b["old"]["text"], 36, RED, WHITE)
            sp = ease_out(prog(t, na - 0.5, 0.35))
            if sp > 0:
                line(ctx, [(680, 1242), (680 + 240 * sp, 1198)], 7, INK)
        pop(ctx, t, oa, 800, 1220, old, out_t=na - 0.1)
    if "new" in b:
        mpill(ctx, t, A(b["new"]["at"]), 800, 1220, b["new"]["text"], 38, b["new"].get("color", "green"))
    if "result" in P:
        mpill(ctx, t, A(P["result"]["at"]), 540, 1320, P["result"]["text"], 40, P["result"].get("color", "green"))
    fig["hide"] = True


def S_compare(P, A):
    a, b = P["a"], P["b"]
    e = [(A(a["at"]), "pop"), (A(b["at"]), "pop")]
    if "tag" in b: e.append((A(b["tag"]["at"]), "pop"))
    if "price" in a: e.append((A(a["price"]["at"]), "pop"))
    if "old" in b: e.append((A(b["old"]["at"]), "pop"))
    if "new" in b: e += [(A(b["new"]["at"]) - 0.5, "scratch"), (A(b["new"]["at"]), "pop")]
    if "result" in P: e.append((A(P["result"]["at"]), "chaching"))
    return e


def L_boxes(ctx, t, P, A, fig):
    n = P.get("n", 10)
    bad = set(P.get("bad", []))
    per = 5
    lift_t = A(P["lift_at"]) if "lift_at" in P else 1e9
    for i in range(n):
        r, c = divmod(i, per)
        x = 150 + c * 195
        by = G - 4 if r == 0 else G - 4 - 96
        if i in bad:
            lift = ease_back(prog(t, lift_t + 0.12 * (i % 3), 0.55))
            by -= lift * 250
        red = i in bad and t > lift_t
        def draw(x=x, by=by, red=red):
            boxed(ctx, x - 60, by - 96, 120, 96, 8, PINK if red else BOX, outline=3, shadow=0)
            ctx.rectangle(x - 11, by - 96, 22, 43); rgb(ctx, (0.96, 0.9, 0.78)); ctx.fill()
        pop(ctx, t, A(P.get("boxes_at", 0.2)) + i * 0.08, x, by - 48, draw)
    if "top" in P:
        mpill(ctx, t, A(P["top"]["at"]), 540, 560, P["top"]["text"], 40, P["top"].get("color", "white"))
    for i, lab in enumerate(P.get("labels", [])):
        mpill(ctx, t, A(lab["at"]), 300 + i * 480, 900 + (i % 2) * 0, lab["text"], 30, lab.get("color", "white"))
    if "bottom" in P:
        mpill(ctx, t, A(P["bottom"]["at"]), 540, 700, P["bottom"]["text"], 42, P["bottom"].get("color", "red"))
    fig["hide"] = True


def S_boxes(P, A):
    e = [(A(P.get("boxes_at", 0.2)) + i * 0.08, "tick") for i in range(P.get("n", 10))]
    if "lift_at" in P: e += [(A(P["lift_at"]), "boing"), (A(P["lift_at"]) + 0.15, "boing")]
    if "top" in P: e.append((A(P["top"]["at"]), "pop"))
    e += [(A(l["at"]), "pop") for l in P.get("labels", [])]
    if "bottom" in P: e.append((A(P["bottom"]["at"]), "hit"))
    return e


def L_checklist(ctx, t, P, A, fig):
    items = P["items"]
    y = 540
    for it in items:
        lines = wrap(ctx, it["text"], 40, 780)
        hh = max(110, 56 * len(lines) + 40)
        p = prog(t, A(it["at"]), 0.4)
        if p > 0:
            a = clamp(p * 2.2)
            def row(it=it, y=y, lines=lines, hh=hh):
                boxed(ctx, 60, y, 960, hh, 22, WHITE, outline=3, shadow=6)
                cx, cy = 125, y + hh / 2
                good = it.get("kind", "check") == "check"
                ctx.arc(cx, cy, 34, 0, 6.283); rgb(ctx, GREEN if good else RED); ctx.fill()
                if good:
                    line(ctx, [(cx - 16, cy + 2), (cx - 4, cy + 14), (cx + 18, cy - 12)], 7, WHITE)
                else:
                    line(ctx, [(cx - 13, cy - 13), (cx + 13, cy + 13)], 7, WHITE)
                    line(ctx, [(cx - 13, cy + 13), (cx + 13, cy - 13)], 7, WHITE)
                for j, ln in enumerate(lines):
                    text(ctx, ln, 190, y + hh / 2 - (len(lines) - 1) * 28 + j * 56 + 14, 40)
            ctx.save(); ctx.translate((1 - ease_out(p)) * 60, 0)
            fade(ctx, a, row)
            ctx.restore()
        y += hh + 34
    fig["hide"] = True


def S_checklist(P, A):
    return [(A(it["at"]), "pop") for it in P["items"]]


def L_steps(ctx, t, P, A, fig):
    steps = P["steps"]
    n = len(steps)
    y0, y1 = 540, 1290
    sp = (y1 - y0) / max(1, n - 1)
    first = A(steps[0]["at"])
    last = A(steps[-1]["at"])
    lp_ = ease_in_out(prog(t, first, max(0.5, last - first)))
    line(ctx, [(140, y0), (140, y0 + (y1 - y0) * lp_)], 8, (0.75, 0.72, 0.66))
    for i, s in enumerate(steps):
        y = y0 + i * sp
        def node(i=i, y=y, s=s):
            ctx.arc(140, y, 42, 0, 6.283); rgb(ctx, col(s.get("color", "orange"))); ctx.fill_preserve()
            ctx.set_line_width(4); rgb(ctx, INK); ctx.stroke()
            text(ctx, s.get("num", str(i + 1)), 140, y + 16, 40, WHITE, align="center")
            text(ctx, s["title"], 215, y + 2, 44)
            if s.get("sub"):
                text(ctx, s["sub"], 215, y + 50, 30, (0.4, 0.4, 0.4), face="Mali Medium", bold=False)
        pop(ctx, t, A(s["at"]), 140, y, node)
    fig["hide"] = True


def S_steps(P, A):
    return [(A(s["at"]), "pop") for s in P["steps"]]


def L_sticky(ctx, t, P, A, fig):
    ls = P["lines"]
    lines = []
    for l in ls:
        for j, w_ in enumerate(wrap(ctx, l["text"], 54, 780)):
            lines.append((w_, ease_out(prog(t, A(l["at"]), 0.4))))
    h = max(380, len(lines) * 80 + 160)
    pop(ctx, t, A(P.get("at", 0.2)), 540, 820, lambda: sticky(ctx, 540, 820, 900, h, -0.03, lines, 54))


def S_sticky(P, A):
    return [(A(P.get("at", 0.2)), "bigpop")] + [(A(l["at"]), "tick") for l in P["lines"]]


def L_versus(ctx, t, P, A, fig):
    for k, side, x in (("left", P["left"], 70), ("right", P["right"], 570)):
        def card(side=side, x=x):
            boxed(ctx, x, 520, 440, 520, 26, WHITE)
            for j, ln in enumerate(wrap(ctx, side["title"], 36, 380)):
                text(ctx, ln, x + 220, 590 + j * 46, 36, align="center")
            text(ctx, side["value"], x + 220, 800, 92, col(side.get("color", "ink")) if side.get("color") else INK, align="center")
            for j, ln in enumerate(wrap(ctx, side.get("sub", ""), 28, 380)):
                text(ctx, ln, x + 220, 900 + j * 38, 28, (0.4, 0.4, 0.4), align="center", face="Mali Medium", bold=False)
        pop(ctx, t, A(side["at"]), x + 220, 780, card)
    pop(ctx, t, A(P["right"]["at"]) + 0.2, 540, 780, lambda: (
        ctx.new_path(), ctx.arc(540, 780, 50, 0, 6.283), rgb(ctx, YELLOW), ctx.fill_preserve(), ctx.set_line_width(4), rgb(ctx, INK), ctx.stroke(),
        text(ctx, "VS", 540, 796, 40, align="center")))
    if "result" in P:
        mpill(ctx, t, A(P["result"]["at"]), 540, 1170, P["result"]["text"], 40, P["result"].get("color", "green"))
    fig["hide"] = True


def S_versus(P, A):
    e = [(A(P["left"]["at"]), "pop"), (A(P["right"]["at"]), "pop")]
    if "result" in P: e.append((A(P["result"]["at"]), "ding"))
    return e


def L_stat(ctx, t, P, A, fig):
    t0 = A(P["at"])
    fr, to = P.get("from", 0), P["to"]
    v = lerp(fr, to, ease_in_out(prog(t, t0 + 0.3, P.get("count_dur", 1.0))))
    label = P.get("prefix", "") + (f"{int(round(v)):,}" if not P.get("rupee") else rupee(v)[1:]) + P.get("suffix", "")
    if P.get("rupee"):
        label = "₹" + label
    pop(ctx, t, t0, 540, 760, lambda: coin(ctx, 540, 760, 230, label, 92 if len(label) < 7 else 70))
    if P.get("label"):
        fade(ctx, ease_out(prog(t, t0 + 0.4, 0.3)), lambda: text(ctx, P["label"], 540, 1060, 38, align="center"))
    for i, p in enumerate(P.get("pills", [])):
        mpill(ctx, t, A(p["at"]), 540, 1160 + i * 100, p["text"], 34, p.get("color", "white"))
    fig["hide"] = True


def S_stat(P, A):
    t0 = A(P["at"])
    e = [(t0, "bigpop")] + [(t0 + 0.3 + k * 0.1, "coin") for k in range(int(P.get("count_dur", 1.0) * 10))]
    e += [(A(p["at"]), "pop") for p in P.get("pills", [])]
    return e


def L_cta(ctx, t, P, A, fig):
    fig["x"] = 230
    fig["face"] = 1
    fig["pose"] = "wave"
    fig["label"] = "THRDANGL"
    mpill(ctx, t, A(P.get("follow_at", 0.6)), 600, 640, P.get("follow", f"Follow {HANDLE}"), 46, "orange", padx=40, pady=22)
    for i, s in enumerate(P.get("lines", [])):
        fade(ctx, ease_out(prog(t, A(s["at"]), 0.4)), lambda s=s, i=i: text(ctx, s["text"], 600, 790 + i * 60, 34, (0.25, 0.25, 0.25), align="center"))
    if "dm" in P:
        mpill(ctx, t, A(P["dm"]["at"]), 600, 960, P["dm"]["text"], 38, "green")


def S_cta(P, A):
    e = [(A(P.get("follow_at", 0.6)), "bigpop"), (A(P.get("follow_at", 0.6)) + 0.15, "ding")]
    if "dm" in P: e.append((A(P["dm"]["at"]), "pop"))
    return e


LAYOUTS = {"phone": (L_phone, S_phone), "receipt": (L_receipt, S_receipt), "icons": (L_icons, S_icons),
           "equation": (L_equation, S_equation), "bars": (L_bars, S_bars), "compare": (L_compare, S_compare),
           "boxes": (L_boxes, S_boxes), "checklist": (L_checklist, S_checklist), "steps": (L_steps, S_steps),
           "sticky": (L_sticky, S_sticky), "versus": (L_versus, S_versus), "stat": (L_stat, S_stat),
           "cta": (L_cta, S_cta)}


# ---------------------------------------------------------------- background
def make_bg():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    rgb(ctx, lib.BG); ctx.paint()
    rgb(ctx, (0.84, 0.82, 0.78))
    for yy in range(18, H, 36):
        for xx in range(18, W, 36):
            ctx.arc(xx, yy, 1.7, 0, 6.283); ctx.fill()
    bcol, wcol = (0.905, 0.885, 0.845), (0.945, 0.935, 0.91)
    for bx, bh, bw in [(20, 330, 190), (230, 220, 130), (380, 420, 160), (570, 280, 170), (760, 460, 140), (920, 300, 150)]:
        ctx.rectangle(bx, G - bh, bw, bh); rgb(ctx, bcol); ctx.fill()
        for wy in range(int(G - bh + 26), G - 50, 46):
            for wx in range(bx + 18, bx + bw - 28, 40):
                ctx.rectangle(wx, wy, 20, 26); rgb(ctx, wcol); ctx.fill()
    ctx.set_line_width(5); rgb(ctx, INK)
    ctx.move_to(0, G)
    for xx in range(0, W + 40, 40):
        ctx.line_to(xx, G + math.sin(xx * 0.013) * 1.4)
    ctx.stroke()
    text(ctx, HANDLE, 76, 228, 28, (0.35, 0.35, 0.35))
    return surf


# ---------------------------------------------------------------- timing
def phrase_split(s):
    parts = re.split(r'(?<=[.?!:,])\s+', s.strip())
    out, cur = [], ""
    for p in parts:
        if len((cur + " " + p).split()) <= 7 and not re.search(r'[.?!]$', cur):
            cur = (cur + " " + p).strip()
        else:
            if cur: out.append(cur)
            cur = p
    if cur: out.append(cur)
    return out


class Timing:
    def __init__(self, spec, wav):
        texts = [sc["say"] for sc in spec["scenes"]]
        self.bounds, gaps = align.refined_bounds(wav, texts)
        self.gaps = gaps
        self.total_audio = align.duration(wav)
        lead = 0.25
        starts = [0.0] + [b[0] - lead for b in self.bounds[1:]]
        ends = starts[1:] + [self.bounds[-1][1] + 1.6]
        self.starts, self.durs = starts, [e - s for s, e in zip(starts, ends)]
        self.texts = texts

    def speech_map(self, k):
        """Map char fraction -> absolute time over speech-only portions of scene k."""
        s0, s1 = self.bounds[k]
        segs, cur = [], s0
        for a, b in self.gaps:
            if a > s0 and b < s1:
                if a > cur: segs.append((cur, a))
                cur = b
        segs.append((cur, s1))
        tot = sum(b - a for a, b in segs)
        def f(frac):
            x = frac * tot
            for a, b in segs:
                if x <= b - a:
                    return a + x
                x -= b - a
            return s1
        return f

    def anchor_fn(self, k):
        txt = self.texts[k].lower()
        f = self.speech_map(k)
        st = self.starts[k]
        def A(x):
            if isinstance(x, (int, float)):
                return float(x)
            s = str(x)
            off = 0.0
            m = re.match(r'^(.*?)([+-]\d+(\.\d+)?)$', s)
            if m and m.group(1).strip():
                s, off = m.group(1).strip(), float(m.group(2))
            i = txt.find(s.lower())
            if i < 0:
                print(f"  ! anchor not found in scene {k+1}: {s!r}", file=sys.stderr)
                return 0.5
            return max(0.0, f(i / max(1, len(txt))) - st + off)
        return A

    def subtitles(self, k, sc=None):
        A = self.anchor_fn(k)
        end = self.bounds[k][1] - self.starts[k] + 0.2
        if sc and sc.get("subs"):
            ss = sc["subs"]
            ts = [A(x["at"]) if i else min(A(x["at"]), 0.3) for i, x in enumerate(ss)]
            return [(ts[i], ts[i + 1] if i + 1 < len(ss) else end, ss[i]["text"]) for i in range(len(ss))]
        ph = phrase_split(self.texts[k])
        times = [A(p[:max(3, min(18, len(p)))]) for p in ph]
        out = []
        for i, p in enumerate(ph):
            t1 = times[i + 1] if i + 1 < len(ph) else self.bounds[k][1] - self.starts[k] + 0.2
            out.append((times[i], t1, p))
        return out


# ---------------------------------------------------------------- frame
def draw_subtitle(ctx, t, subs, disp):
    for t0, t1, p in subs:
        if t0 - 0.05 <= t < t1:
            s = disp.get(p, p)
            lines = wrap(ctx, s, 40, 900)[:2]
            y = 1500 - (len(lines) - 1) * 26
            for j, ln in enumerate(lines):
                w_ = text_w(ctx, ln, 40)
                rrect(ctx, 540 - w_ / 2 - 18, y - 40 + j * 54, w_ + 36, 54, 12)
                rgb(ctx, WHITE, 0.92); ctx.fill()
                text(ctx, ln, 540, y + j * 54, 40, align="center")
            return


def draw_scene(ctx, t, k, sc, A, subs, show_subs):
    first = k == 0
    heading(ctx, t, sc["heading"], instant=first)
    if sc.get("source"):
        text(ctx, sc["source"], 76, 1555, 20, (0.55, 0.55, 0.55), bold=False, face="Mali Medium")
    fig = dict(sc.get("figure", {}))
    L, _ = LAYOUTS[sc["layout"]]
    L(ctx, t, sc.get("params", {}), A, fig)
    if not fig.get("hide") and not sc.get("no_figure"):
        pose = fig.get("pose", "idle")
        for at, ps in fig.get("poses", []):
            if t >= A(at):
                pose = ps
        x = fig.get("x", 860)
        lab = fig.get("label", "BRAND")
        figure(ctx, x, OWNER if fig.get("color", "orange") == "orange" else INK, pose, t, face=fig.get("face", -1),
               s=0.85, g=G, label=None)
        if lab:
            text(ctx, lab, x, G + 30, 20, OWNER, align="center")
        for b in fig.get("bubbles", []):
            t0 = A(b["at"]); t1 = A(b["until"]) if "until" in b else None
            bw = text_w(ctx, b["text"], 30) + 56
            bx = min(max(40, x - bw / 2 - 60), W - bw - 40)
            pop(ctx, t, t0, bx + bw / 2, 1010, lambda b=b, bx=bx: bubble(ctx, bx, 975, b["text"], 30, tail_x=min(max(bx + 40, x - 10), bx + bw - 40)),
                out_t=t1)
    if show_subs:
        draw_subtitle(ctx, t, subs, sc.get("sub_display", {}))


_G = {}


def _init(spec_path, wav):
    spec = json.load(open(spec_path))
    tm = Timing(spec, wav)
    _G.update(spec=spec, tm=tm, bg=make_bg())


def render_scene(args):
    k, out = args
    spec, tm, bg = _G["spec"], _G["tm"], _G["bg"]
    sc = spec["scenes"][k]
    A = tm.anchor_fn(k)
    subs = tm.subtitles(k, sc)
    dur = tm.durs[k]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    tmp = f"{out}/s{k+1:02d}.tmp.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", tmp],
                          stdin=subprocess.PIPE)
    n = int(round(dur * FPS))
    for f in range(n):
        t = f / FPS
        ctx.set_source_surface(bg, 0, 0); ctx.paint()
        a_in = 1.0 if k == 0 else clamp(t / 0.2)
        a = min(a_in, clamp((dur - t) / 0.2)) if k < len(spec["scenes"]) - 1 else a_in
        ctx.push_group()
        draw_scene(ctx, t, k, sc, A, subs, spec.get("subtitles", True))
        ctx.pop_group_to_source()
        ctx.paint_with_alpha(a)
        surf.flush()
        pr.stdin.write(bytes(surf.get_data()))
    pr.stdin.close()
    ok = pr.wait() == 0
    if ok:
        os.replace(tmp, f"{out}/s{k+1:02d}.mp4")
    return k, ok


def preview(spec_path, wav, out, at_frac=0.92):
    _init(spec_path, wav)
    spec, tm, bg = _G["spec"], _G["tm"], _G["bg"]
    paths = []
    for k, sc in enumerate(spec["scenes"]):
        A = tm.anchor_fn(k)
        t = tm.durs[k] * at_frac
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(surf)
        ctx.set_source_surface(bg, 0, 0); ctx.paint()
        draw_scene(ctx, t, k, sc, A, tm.subtitles(k, sc), spec.get("subtitles", True))
        p = f"{out}/prev_{k+1:02d}.png"
        surf.write_to_png(p)
        paths.append(p)
    return paths


def build(spec_path, vo_mp3, out):
    os.makedirs(out, exist_ok=True)
    wav = f"{out}/vo16.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vo_mp3, "-ac", "1", "-ar", "16000", wav], check=True)
    if "--preview" in sys.argv:
        for p in preview(spec_path, wav, out):
            print(p)
        return
    _init(spec_path, wav)
    spec, tm = _G["spec"], _G["tm"]
    print("scene starts:", [round(s, 2) for s in tm.starts], "durs:", [round(d, 2) for d in tm.durs])
    with Pool(2, initializer=_init, initargs=(spec_path, wav)) as p:
        for r in p.imap_unordered(render_scene, [(k, out) for k in range(len(spec["scenes"]))]):
            print(r, flush=True)
    with open(f"{out}/list.txt", "w") as f:
        for k in range(len(spec["scenes"])):
            f.write(f"file 's{k+1:02d}.mp4'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{out}/list.txt", "-c", "copy", f"{out}/joined.mp4"], check=True)
    # sound
    import sfx
    E = {}
    for k, sc in enumerate(spec["scenes"]):
        A = tm.anchor_fn(k)
        ev = [(0.0, "whoosh")] if k > 0 else []
        _, S = LAYOUTS[sc["layout"]]
        ev += S(sc.get("params", {}), A)
        for b in sc.get("figure", {}).get("bubbles", []) + sc.get("params", {}).get("bubbles", []):
            ev.append((A(b["at"]), "pop"))
        E[k] = [(max(0, t_), n_) for t_, n_ in ev]
    total = sum(tm.durs)
    sfx.stems(tm.durs, E, total + 0.2, f"{out}/sfx.wav", f"{out}/music.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vo_mp3, "-i", f"{out}/sfx.wav", "-i", f"{out}/music.wav", "-filter_complex",
                    "[0:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=11,asplit=2[vo][key];"
                    "[2:a]volume=0.22[mus];[mus][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[duck];"
                    "[1:a]volume=0.32[fx];[vo][fx][duck]amix=inputs=3:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
                    "-map", "[a]", "-ar", "48000", f"{out}/mix.wav"], check=True)
    final = f"{out}/{spec.get('slug', 'reel')}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/joined.mp4", "-i", f"{out}/mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final], check=True)
    print("FINAL", final, round(total, 2))


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], sys.argv[3])


def story_frame(spec_path, out_png, cta="Tap the link to work with us"):
    """1080x1920 story image that points to the day's Reel.
    cta should match where the story link sticker points."""
    spec = json.load(open(spec_path))
    surf = make_bg()
    ctx = cairo.Context(surf)
    hook = spec["scenes"][0]["heading"]
    text(ctx, "NAYA REEL", 540, 470, 40, ORANGE, align="center")
    y = 600
    lines = spec.get("story", {}).get("lines") or wrap(ctx, hook, 76, 900)
    for ln in lines:
        w_ = text_w(ctx, ln, 76)
        rrect(ctx, 540 - w_ / 2 - 16, y - 30, w_ + 32, 40, 10); rgb(ctx, YELLOW); ctx.fill()
        text(ctx, ln, 540, y, 76, align="center")
        y += 100
    coin(ctx, 540, y + 200, 120, "▶", 90)
    text(ctx, cta, 540, y + 420, 34, (0.3, 0.3, 0.3), align="center")
    surf.write_to_png(out_png)
