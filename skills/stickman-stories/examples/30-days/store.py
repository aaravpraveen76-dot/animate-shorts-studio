"""Store scenes for 30 DAYS (Day 1A): a perspective grocery aisle, a full-body walker pushing a cart,
shelf close-ups, and effects timed to the narrator's words.

Word timing: x.word("work") is the second (inside the shot) the narrator starts that word, and
x.kw("work") eases 0..1 from that moment, so an X lands exactly on "won't work".
WORD_SFX lists the sound each timed effect makes; render.py places them.
"""
from __future__ import annotations

import math

import skia

from kit import (GOLD, H, HAND, INK, TOM, W, YOU, Face, blink_at, box, bust_at, clamp, dim, draw_bust, ease_in_out,
                   ease_out, label, lerp, line, linear, mix, oval, paint, poly, radial, rrect, shape, soft_vignette)

VX, VY, F = 540.0, 720.0, 900.0
HALF, FLOOR, TOP, CEIL = 620.0, 560.0, -700.0, -980.0
NEAR, FAR = 240.0, 7200.0
FOG = "#DCE3E5"
LEVELS = (440.0, 180.0, -80.0, -340.0, -600.0)          # shelf surfaces, bottom to top (world Y, down is +)
THEMES = {
    "general": ["#D9534F", "#E9B949", "#5B8DB8", "#6AA56A", "#E07F3C", "#8E6BB8", "#F3F1EC"],
    "snacks": ["#E07F3C", "#D9534F", "#E9B949", "#C8463C", "#F2A93B", "#6AA56A"],
    "water": ["#CFE8F4", "#A8D3EA", "#BFE0F0", "#5B8DB8"],
    "cans": ["#C9564A", "#B5383A", "#D9D4C7", "#5B8DB8", "#E9B949"],
    "dry": ["#F3F1EC", "#C9564A", "#B5793E", "#5B8DB8", "#E9B949", "#8A5A3C"],
    "tech": ["#2A3242", "#E9B949", "#4F6487", "#D9534F", "#F3F1EC"],
}
WORD_SFX = {
    "cart_bad": [("chips", "pop"), ("soda", "pop"), ("pizza", "pop"), ("work", "x")],
    "water_aisle": [("water", "pop"), ("gallon", "pop"), ("thirty", "pop")],
    "water": [("bottle", "pop"), ("pot", "pop"), ("bathtub", "pop")],
    "food_bad": [("bread", "pop"), ("milk", "pop"), ("meat", "pop"), ("last", "x")],
    "food_grab": [("rice", "pop"), ("beans", "pop"), ("fish", "pop"), ("peanut", "pop"), ("oats", "pop")],
    "kit_bad": [("work", "x")],
    "kit": [("batteries", "pop"), ("radio", "pop"), ("first", "pop")],
    "cash": [("work", "x"), ("cash", "pop")],
}


def rnd(*k):
    v = math.sin(sum(a * b for a, b in zip(k, (12.9898, 78.233, 37.719, 4.1414)))) * 43758.5453
    return v - math.floor(v)


def proj(X, Y, d):
    return VX + F * X / d, VY + F * Y / d


def fogged(col, d):
    return mix(col, FOG, clamp((d - 1400) / 5800) * 0.75)


def plane_quad(c, pts3, col, d_for_fog, outline=False):
    pts = [proj(*p) for p in pts3]
    c.drawPath(poly(*pts), paint(fogged(col, d_for_fog)))
    if outline:
        c.drawPath(poly(*pts), paint(INK, 0.55 * (1 - clamp((d_for_fog - 1400) / 4000)),
                                     stroke=max(0.6, min(4.0, F * 3 / d_for_fog))))


# ---------------------------------------------------------------- the aisle


def aisle_bg(c, cz=0.0, theme="general", theme_r=None, sign="AISLE 4", gaps=0.2, exit_sign=False):
    """A grocery aisle seen down its length. cz is the camera's depth: lower it over time to dolly back."""
    c.drawRect(skia.Rect.MakeWH(W, H), paint(FOG))
    # back wall, ceiling, floor, the wall above the shelves
    bl, bt = proj(-HALF, CEIL, FAR)
    br, bb = proj(HALF, FLOOR, FAR)
    c.drawRect(skia.Rect.MakeLTRB(bl, bt, br, bb), paint(mix("#C9D2D4", FOG, 0.6)))
    if exit_sign:
        ex, ey = proj(0, 120, FAR)
        dw = F * 260 / FAR
        c.drawRect(skia.Rect.MakeLTRB(ex - dw, ey - dw * 2.6, ex + dw, ey + F * 440 / FAR), paint("#FFFFFF"))
        c.drawCircle(ex, ey - dw * 1.2, dw * 2.4, paint("#FFFFFF", 0.35, blur=12))
    plane_quad(c, [(-HALF, CEIL, NEAR), (HALF, CEIL, NEAR), (HALF, CEIL, FAR), (-HALF, CEIL, FAR)], "#F1F3F2", 600)
    plane_quad(c, [(-HALF, FLOOR, NEAR), (HALF, FLOOR, NEAR), (HALF, FLOOR, FAR), (-HALF, FLOOR, FAR)], "#C4CBCB", 600)
    for s in (-1, 1):
        plane_quad(c, [(s * HALF, CEIL, NEAR), (s * HALF, CEIL, FAR), (s * HALF, TOP, FAR), (s * HALF, TOP, NEAR)],
                   "#E3E7E6", 600)
    # floor: tile seams that scroll with the camera, and the lights' reflections
    for j in range(-3, 4):
        a, b = proj(j * HALF / 3.5, FLOOR, NEAR), proj(j * HALF / 3.5, FLOOR, FAR)
        line(c, a[0], a[1], b[0], b[1], lw=2, color="#AEB6B7", a=0.7)
    k0 = math.floor((cz + NEAR) / 340)
    for k in range(k0, k0 + 26):
        d = k * 340 - cz
        if NEAR < d < FAR:
            a, b = proj(-HALF, FLOOR, d), proj(HALF, FLOOR, d)
            line(c, a[0], a[1], b[0], b[1], lw=max(1, F * 3 / d), color="#AEB6B7", a=0.8 * (1 - d / FAR))
    k0 = math.floor((cz + NEAR) / 760)
    for k in range(k0 + 12, k0 - 1, -1):                 # ceiling lights, far to near, and their floor shine
        d = k * 760 - cz
        if not NEAR + 40 < d < FAR:
            continue
        p = [proj(-170, CEIL + 2, d), proj(170, CEIL + 2, d), proj(170, CEIL + 2, d + 280), proj(-170, CEIL + 2, d + 280)]
        c.drawPath(poly(*p), paint("#FFFFFF", 0.5, blur=max(2, F * 30 / d)))
        c.drawPath(poly(*p), paint("#FFFFFF"))
        fx, fy = proj(0, FLOOR, d + 140)
        c.drawPath(oval(fx, fy, F * 190 / d, F * 34 / d), paint("#FFFFFF", 0.32 * (1 - d / FAR), blur=6))
    for s in (-1, 1):
        _shelves(c, s, cz, THEMES[theme if s < 0 or theme_r is None else theme_r], gaps)
    if sign:
        _hanging_sign(c, sign, 2200, cz)
    c.drawRect(skia.Rect.MakeWH(W, H), radial(VX, VY, 900, ["#FFFFFF", "#FFFFFF"], [0.22, 0.0]))   # glow down the aisle


def _shelves(c, s, cz, colors, gaps):
    X = s * HALF
    # back panel of the shelving (shows through the gaps), then the kick plate
    plane_quad(c, [(X, FLOOR, NEAR), (X, FLOOR, FAR), (X, TOP, FAR), (X, TOP, NEAR)], "#A9B3B6", 900)
    plane_quad(c, [(X, FLOOR, NEAR), (X, FLOOR, FAR), (X, FLOOR - 70, FAR), (X, FLOOR - 70, NEAR)], "#59646A", 900)
    slot = 120.0
    k0 = math.floor((cz + NEAR) / slot)
    kn = math.ceil((cz + FAR) / slot)
    for li, yb in enumerate(LEVELS):
        for k in range(kn, k0 - 1, -1):                 # far to near
            zw = k * slot
            d = zw - cz
            if d < NEAR + 10 or d > FAR:
                continue
            if rnd(li, k, s) < gaps:
                continue
            col = colors[int(rnd(k, li, s, 2) * len(colors)) % len(colors)]
            h = 130 + rnd(k, li, s, 3) * 100
            dz = 86 + rnd(k, li, s, 4) * 18
            xf = X - s * 8
            face = [(xf, yb, d), (xf, yb, d + dz), (xf, yb - h, d + dz), (xf, yb - h, d)]
            plane_quad(c, face, col, d, outline=d < 2600)
            band = [(xf, yb - h * 0.62, d), (xf, yb - h * 0.62, d + dz), (xf, yb - h * 0.38, d + dz), (xf, yb - h * 0.38, d)]
            plane_quad(c, band, mix(col, "#FFFFFF", 0.55), d)
            if yb - h > 0:                               # below eye level: the box's top shows
                top = [(xf, yb - h, d), (xf, yb - h, d + dz), (xf - s * 70, yb - h, d + dz), (xf - s * 70, yb - h, d)]
                plane_quad(c, top, mix(col, "#FFFFFF", 0.25), d)
        # shelf lip with price tags
        plane_quad(c, [(X - s * 4, yb, NEAR), (X - s * 4, yb, FAR), (X - s * 4, yb + 34, FAR), (X - s * 4, yb + 34, NEAR)],
                   "#8E9A9E", 900)
        for k in range(kn, k0 - 1, -1):
            d = k * slot * 2 - cz
            if NEAR + 10 < d < FAR and rnd(k, li, s, 9) > 0.35:
                plane_quad(c, [(X - s * 6, yb + 6, d), (X - s * 6, yb + 6, d + 50), (X - s * 6, yb + 28, d + 50),
                               (X - s * 6, yb + 28, d)], "#F7F4EC", d)


def _hanging_sign(c, text, zw, cz):
    d = zw - cz
    if d < NEAR + 50:
        return
    sc = F / d
    cx, cy = proj(0, CEIL + 330, d)
    w, h = 560 * sc, 130 * sc
    for sx in (-1, 1):
        a = proj(sx * 200, CEIL, d)
        line(c, a[0], a[1], cx + sx * 200 * sc, cy - h / 2, lw=max(1, 3 * sc), color="#7A8488")
    rrect(c, cx - w / 2, cy - h / 2, w, h, 14 * sc, paint(fogged("#2F5D4A", d)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h), 14 * sc, 14 * sc),
                paint(INK, stroke=max(1, 5 * sc)))
    label(c, text, cx, cy + 22 * sc, 64 * sc, color="#FFFFFF", weight=800)


def shopper(c, X, zw, cz, col, hair, t=0.0, seed=0.0, walking=0.0):
    """A shopper seen from behind, standing in the aisle at world X, depth zw."""
    d = zw - cz
    if d < NEAR + 120 or d > FAR:
        return
    sc = F / d * 0.72                                    # people stand a little lower than the top shelf
    fx, fy = proj(X, FLOOR, d)
    bob = abs(math.sin(t * 6 + seed)) * 8 * walking
    col, hair = fogged(col, d), fogged(hair, d)
    lw = max(1.0, 5 * sc)
    for sgn in (-1, 1):
        lift = max(0.0, math.sin(t * 6 + seed) * sgn) * 40 * walking
        shape(c, box(fx + sgn * 60 * sc - 40 * sc, fy - 620 * sc - lift * sc, 80 * sc, 620 * sc, 30 * sc),
              fogged("#3A3F4A", d), lw=lw)
    shape(c, box(fx - 190 * sc, fy - 1330 * sc - bob * sc, 380 * sc, 760 * sc, 120 * sc), col, lw=lw)
    shape(c, oval(fx, fy - 1450 * sc - bob * sc, 130 * sc, 150 * sc), hair, lw=lw)


# ---------------------------------------------------------------- the walker


def walker(c, x, look=YOU, cx=540, feet_y=1800, s=0.42, walking=True, cart=True, items=(), reach=0, reach_k=0.0,
           face=None):
    """Our character, full body, facing camera, pushing a cart. Drawn in the bust rig's space (head centre
    y=905, hips y=1960, feet y=3000) and scaled so the feet land on feet_y."""
    t = x.t
    ph = t * math.tau * 1.45 if walking else 0.0
    bob = -abs(math.sin(ph)) * 22 if walking else 0.0
    c.save()
    c.translate(cx, feet_y)
    c.scale(s, s)
    c.translate(-540, -3000)
    # legs: white sweatpants, black shoes; the lifted foot rises and tucks
    for sgn in (-1, 1):
        lift = max(0.0, math.sin(ph) * sgn) * 90 if walking else 0.0
        top, foot = 1930 + bob, 2960 - lift
        shape(c, box(540 + sgn * 150 - 95, top, 190, foot - top, 70), "#F1F1EE")
        line(c, 540 + sgn * 150, top + 80, 540 + sgn * 150 + sgn * 6, foot - 60, lw=4, color="#D4D4CE")
        shape(c, oval(540 + sgn * 160, foot + 10, 120, 52), "#202024")
        c.drawPath(oval(540 + sgn * 160, foot - 6, 90, 14), paint("#FFFFFF", 0.5))
    c.save()
    c.translate(0, bob)
    f = face or Face(look=(0, 0.1))
    f.blink = max(f.blink, blink_at(t, 0.3))
    draw_bust(c, look, f, t, cx=540, cy=905, s=1.0, seed=0.3)
    shape(c, box(540 - 425, 1880, 850, 120, 44), look.top)          # hoodie hem
    line(c, 540 - 380, 1930, 540 + 380, 1930, lw=5, color=mix(look.top, "#000000", 0.35))
    # arms: to the cart handle, or one reaching out to a shelf
    for sgn in (-1, 1):
        sh = (540 + sgn * 360, 1330)
        hand = (540 + sgn * 250, 2080) if cart else (540 + sgn * 420, 1980)
        if reach == sgn and reach_k > 0:
            hand = (lerp(hand[0], 540 + sgn * 1150, reach_k), lerp(hand[1], 1600, reach_k))
        line(c, sh[0], sh[1], hand[0], hand[1], lw=170, color=INK)
        line(c, sh[0], sh[1], hand[0], hand[1], lw=154, color=look.top)
        shape(c, oval(hand[0], hand[1], 70, 62), look.skin)
    c.restore()
    if cart:
        _cart(c, items, bob)
    c.restore()


def _cart(c, items, bob):
    # handle, basket, items, wire, frame, wheels; a quarter bigger than life: it is nearer the camera
    c.save()
    c.translate(540, 2080 + bob)
    c.scale(1.25, 1.25)
    c.translate(-540, -2080 - bob)
    line(c, 200, 2080 + bob, 880, 2080 + bob, lw=40, color=INK)
    line(c, 200, 2080 + bob, 880, 2080 + bob, lw=26, color="#D9534F")
    basket = poly((90, 2160), (990, 2160), (900, 2660), (180, 2660))
    c.drawPath(basket, paint("#B8C2C6", 0.55))
    for j, (kind, col, k) in enumerate(items):
        if k <= 0:
            continue
        ix = 200 + (j % 5) * 170 + (j // 5) * 60
        iy = 2150 - (j // 5) * 90 - 320 * (1 - ease_out(k))
        _item(c, kind, col, ix, iy, 1.0, a=clamp(k * 3))
    for k in range(9):
        xa = lerp(90, 990, k / 8)
        xb = lerp(180, 900, k / 8)
        line(c, xa, 2160, xb, 2660, lw=6, color="#7F8A8E")
    for k in range(4):
        y = lerp(2160, 2660, k / 3)
        line(c, lerp(90, 180, k / 3), y, lerp(990, 900, k / 3), y, lw=6, color="#7F8A8E")
    c.drawPath(basket, paint(INK, stroke=10))
    for sgn in (-1, 1):
        line(c, 540 + sgn * 330, 2660, 540 + sgn * 300, 2940, lw=12, color="#7F8A8E")
        shape(c, oval(540 + sgn * 300, 2960, 50, 42), "#1E1E22")
    c.restore()


def _item(c, kind, col, cx, cy, s=1.0, a=1.0):
    """A grocery item standing on its base at (cx, cy)."""
    if kind == "jug":
        shape(c, box(cx - 70 * s, cy - 210 * s, 140 * s, 210 * s, 30 * s), "#CFE8F4", a=a)
        c.drawRect(skia.Rect.MakeXYWH(cx - 58 * s, cy - 110 * s, 116 * s, 96 * s), paint("#8CC4E2", 0.8 * a))
        shape(c, box(cx - 28 * s, cy - 250 * s, 56 * s, 44 * s, 8 * s), "#5B8DB8", a=a)
    elif kind == "can":
        shape(c, box(cx - 60 * s, cy - 150 * s, 120 * s, 150 * s, 14 * s), col, a=a)
        c.drawRect(skia.Rect.MakeXYWH(cx - 60 * s, cy - 110 * s, 120 * s, 60 * s), paint("#F3F1EC", 0.85 * a))
    elif kind == "bag":
        shape(c, poly((cx - 85 * s, cy), (cx + 85 * s, cy), (cx + 70 * s, cy - 230 * s), (cx - 70 * s, cy - 230 * s)), col, a=a)
        c.drawRect(skia.Rect.MakeXYWH(cx - 60 * s, cy - 150 * s, 120 * s, 60 * s), paint("#FFFFFF", 0.8 * a))
    elif kind == "jar":
        shape(c, box(cx - 65 * s, cy - 170 * s, 130 * s, 170 * s, 30 * s), col, a=a)
        shape(c, box(cx - 55 * s, cy - 200 * s, 110 * s, 40 * s, 8 * s), "#D9534F", a=a)
    elif kind == "box":
        shape(c, box(cx - 75 * s, cy - 240 * s, 150 * s, 240 * s, 10 * s), col, a=a)
        c.drawRect(skia.Rect.MakeXYWH(cx - 60 * s, cy - 170 * s, 120 * s, 70 * s), paint("#FFFFFF", 0.75 * a))
    elif kind == "bottle":
        shape(c, poly((cx - 50 * s, cy), (cx + 50 * s, cy), (cx + 50 * s, cy - 170 * s), (cx + 22 * s, cy - 230 * s),
                      (cx + 22 * s, cy - 270 * s), (cx - 22 * s, cy - 270 * s), (cx - 22 * s, cy - 230 * s),
                      (cx - 50 * s, cy - 170 * s)), col, a=a)
        c.drawRect(skia.Rect.MakeXYWH(cx - 50 * s, cy - 130 * s, 100 * s, 60 * s), paint("#FFFFFF", 0.8 * a))
    elif kind == "pizza":
        shape(c, box(cx - 120 * s, cy - 60 * s, 240 * s, 60 * s, 8 * s), col, a=a)
        c.drawCircle(cx, cy - 30 * s, 22 * s, paint("#E9B949", a))
    elif kind == "bread":
        shape(c, box(cx - 120 * s, cy - 120 * s, 240 * s, 120 * s, 60 * s), "#D9A066", a=a)
        for k in range(3):
            line(c, cx - 60 * s + k * 50 * s, cy - 110 * s, cx - 40 * s + k * 50 * s, cy - 70 * s, lw=6 * s, a=a)
    elif kind == "milk":
        shape(c, poly((cx - 65 * s, cy), (cx + 65 * s, cy), (cx + 65 * s, cy - 200 * s), (cx, cy - 260 * s),
                      (cx - 65 * s, cy - 200 * s)), "#F7F7F2", a=a)
        c.drawRect(skia.Rect.MakeXYWH(cx - 65 * s, cy - 140 * s, 130 * s, 60 * s), paint("#5B8DB8", a))
    elif kind == "meat":
        shape(c, box(cx - 120 * s, cy - 50 * s, 240 * s, 50 * s, 10 * s), "#F3F1EC", a=a)
        shape(c, oval(cx, cy - 50 * s, 90 * s, 34 * s), "#C9564A", a=a)
    elif kind == "battery":
        for k in range(3):
            shape(c, box(cx - 75 * s + k * 52 * s, cy - 160 * s, 44 * s, 160 * s, 8 * s), "#E9B949", a=a)
            c.drawRect(skia.Rect.MakeXYWH(cx - 75 * s + k * 52 * s, cy - 160 * s, 44 * s, 46 * s), paint("#2A2320", a))
    elif kind == "radio":
        shape(c, box(cx - 130 * s, cy - 150 * s, 260 * s, 150 * s, 24 * s), "#4F6487", a=a)
        c.drawCircle(cx - 60 * s, cy - 75 * s, 42 * s, paint("#2A3242", a))
        for k in range(4):
            line(c, cx + 10 * s, cy - 115 * s + k * 26 * s, cx + 100 * s, cy - 115 * s + k * 26 * s, lw=6 * s,
                 color="#2A3242", a=a)
        line(c, cx + 100 * s, cy - 150 * s, cx + 150 * s, cy - 230 * s, lw=8 * s, a=a)
    elif kind == "aid":
        shape(c, box(cx - 110 * s, cy - 160 * s, 220 * s, 160 * s, 20 * s), "#F3F1EC", a=a)
        c.drawRect(skia.Rect.MakeXYWH(cx - 20 * s, cy - 130 * s, 40 * s, 100 * s), paint("#C0392B", a))
        c.drawRect(skia.Rect.MakeXYWH(cx - 50 * s, cy - 100 * s, 100 * s, 40 * s), paint("#C0392B", a))


def big_x(c, cx, cy, size, k, a=1.0):
    """A red X drawn as two fast strokes: k 0..1 over its draw-on."""
    for j, (x0, y0, x1, y1) in enumerate(((-1, -1, 1, 1), (1, -1, -1, 1))):
        kk = clamp(k * 2 - j)
        if kk <= 0:
            continue
        ex, ey = lerp(x0, x1, ease_out(kk)), lerp(y0, y1, ease_out(kk))
        for lw, col in ((size * 0.2, "#FFFFFF"), (size * 0.14, "#D23A30")):
            line(c, cx + x0 * size, cy + y0 * size, cx + ex * size, cy + ey * size, lw=lw, color=col, a=a)


def shelf_front(c, theme="general", y0=260, rows=5, seed=1, gaps=0.15, blur=0.0):
    """A shelf unit seen straight on, filling the frame: for close-ups and as a blurred backdrop."""
    if blur:
        c.saveLayer(None, skia.Paint(ImageFilter=skia.ImageFilters.Blur(blur, blur)))
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#A9B3B6"))
    colors = THEMES[theme]
    rowh = (H - y0 - 200) / rows
    for r in range(rows):
        yb = y0 + (r + 1) * rowh
        x = 20.0
        k = 0
        while x < W:
            w = 110 + rnd(seed, r, k) * 70
            if rnd(seed, r, k, 5) > gaps:
                col = colors[int(rnd(seed, r, k, 2) * len(colors)) % len(colors)]
                h = rowh * (0.55 + rnd(seed, r, k, 3) * 0.32)
                shape(c, box(x, yb - h, w - 14, h, 10), col)
                c.drawRect(skia.Rect.MakeXYWH(x, yb - h * 0.62, w - 14, h * 0.24), paint("#FFFFFF", 0.55))
            x += w
            k += 1
        shape(c, box(-20, yb, W + 40, 42, 0), "#8E9A9E")
        for j in range(5):
            shape(c, box(60 + j * 220, yb + 8, 90, 26, 4), "#F7F4EC", lw=3)
    shape(c, box(-20, H - 200, W + 40, 220, 0), "#59646A")
    if blur:
        c.restore()


# ---------------------------------------------------------------- shots


CROWD = [(-330, 1500, "#5B6C8A", "#2A2320"), (260, 1900, "#8A5A5A", "#6B4A2A"), (-120, 2600, "#6A8A6A", "#D9B66A"),
         (380, 3100, "#8A7A5A", "#2A2320"), (-420, 3600, "#5A5A6A", "#6B4A2A"), (90, 4200, "#7A4E6E", "#2A2320"),
         (-260, 4800, "#4F6487", "#D9B66A"), (330, 5400, "#8A5A5A", "#2A2320"), (0, 1100, "#6B7FA3", "#2A2320")]


def s_store(c, x):
    cz = -x.lt * 80
    aisle_bg(c, cz, "general", "snacks", sign="AISLE 4  ·  GROCERY", gaps=0.35)
    for j, (X, z, col, hair) in enumerate(sorted(CROWD, key=lambda p: -p[1])):
        shopper(c, X + math.sin(x.t * 0.7 + j) * 30, z + (j % 3) * x.lt * 120, cz, col, hair, x.t, j, walking=j % 2)
    rrect(c, 380, 150, 320, 96, 16, paint("#2F5D4A"))
    label(c, "6:00 AM", 540, 216, 56, color="#FFFFFF", weight=800)


def s_you_cart(c, x):
    cz = -x.lt * 420
    aisle_bg(c, cz, "general", "dry", sign="AISLE 2  ·  ESSENTIALS")
    shopper(c, -360, 3200, cz - x.lt * 200, "#8A5A5A", "#2A2320", x.t, 1, walking=1)
    shopper(c, 380, 4400, cz, "#5A5A6A", "#6B4A2A", x.t, 2)
    walker(c, x)


def s_cart_bad(c, x):
    shelf_front(c, "snacks", blur=10)
    dim(c, 0.2)
    shape(c, poly((120, 860), (960, 860), (880, 1360), (200, 1360)), "#B8C2C6", lw=8)   # a cart, close
    items = [("bag", "#E07F3C", "chips"), ("bottle", "#D9534F", "soda"), ("pizza", "#5B8DB8", "pizza"),
             ("bag", "#E9B949", "chips"), ("bottle", "#6AA56A", "soda")]
    xk = x.kw("work", 0.22)
    for j, (kind, col, w) in enumerate(items):
        k = x.kw(w, 0.25, lead=0.05)
        if k <= 0:
            continue
        ix, iy = 250 + j * 145, 980 - 260 * (1 - k) + (j % 2) * 30
        _item(c, kind, col, ix, iy + 160, 1.25, a=clamp(k * 3))
    for k in range(7):
        line(c, 200 + k * 115, 1000, 250 + k * 100, 1360, lw=5, color="#7F8A8E")
    line(c, 120, 1000, 960, 1000, lw=10, color="#7F8A8E")
    for wx in (300, 780):
        shape(c, oval(wx, 1450, 46, 40), "#1E1E22")
    if xk > 0:
        dim(c, 0.25 * xk)
        big_x(c, 540, 1060, 330, xk)


def s_water_aisle(c, x):
    cz = -x.lt * 380
    aisle_bg(c, cz, "water", "water", sign="AISLE 6  ·  WATER", gaps=0.1)
    words = [("water", 0), ("gallon", 0), ("thirty", 0), ("thirty", 1)]
    items = []
    for j, (w, n) in enumerate(words):
        k = x.kw(w, 0.3, nth=n)
        items += [("jug", None, k), ("jug", None, k)]
    reach_k = max(math.exp(-((x.lt - x.word("water")) / 0.25) ** 2), math.exp(-((x.lt - x.word("gallon")) / 0.25) ** 2))
    walker(c, x, items=items, reach=1, reach_k=reach_k)
    a = x.kw("thirty", 0.3)
    if a > 0:
        rrect(c, 150, 330, 780, 120, 60, paint("#2A2320", a))
        label(c, "1 GAL × 30 DAYS = 30 GAL", W / 2, 410, 52, color=GOLD, weight=800, a=a)


def bathroom(c):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#E4EEF0"))
    for yy in range(0, 1240, 110):
        line(c, 0, yy, W, yy, lw=3, color="#C9D7DA")
    for xx in range(0, W, 110):
        line(c, xx, 0, xx, 1240, lw=3, color="#C9D7DA")
    shape(c, box(-20, 1240, W + 40, 700), "#9FB0B4")
    for xx in range(-40, W, 160):
        line(c, xx, 1240, xx - 120, H, lw=3, color="#8A9BA0")
    shape(c, box(700, 220, 280, 340, 20), "#CFE0E6")              # mirror
    c.drawPath(poly((740, 260), (820, 260), (760, 380)), paint("#FFFFFF", 0.5))


def s_water(c, x):
    bathroom(c)
    shape(c, box(90, 820, 900, 420, 140), "#F7F7F2")              # the tub
    fill = 0.15 + 0.7 * x.kw("bathtub", max(0.5, x.dur - x.word("bathtub")))
    c.save()
    c.clipPath(box(110, 840, 860, 380, 130), doAntiAlias=True)
    c.drawRect(skia.Rect.MakeXYWH(90, 1220 - 380 * fill, 900, 420), paint("#8CC4E2"))
    c.restore()
    line(c, 860, 820, 860, 690, lw=18)
    line(c, 860, 690, 760, 690, lw=18)
    if x.lt > x.word("bathtub"):
        c.drawRect(skia.Rect.MakeXYWH(752, 700, 16, 140 + 300 * fill), paint("#8CC4E2", 0.8))
    kb, kp = x.kw("bottle", 0.3), x.kw("pot", 0.3)
    for j in range(4):
        _item(c, "bottle", "#8CC4E2", 170 + j * 120, 1420, 0.9, a=kb)
    if kp > 0:
        shape(c, box(700, 1300, 260, 150, 30), "#7F8A8E", a=kp)
        c.drawRect(skia.Rect.MakeXYWH(720, 1310, 220, 40), paint("#8CC4E2", kp))
    for j, (w, txt, col) in enumerate((("washing", "WASHING", "#5B8DB8"), ("flushing", "FLUSHING", "#5B8DB8"))):
        k = x.kw(w, 0.25)
        if k > 0:
            rrect(c, 150 + j * 410, 560 - 30 * (1 - k), 370, 96, 48, paint(col, k))
            label(c, txt, 335 + j * 410, 625 - 30 * (1 - k), 46, color="#FFFFFF", weight=800, a=k)
    k = x.kw("flushing", 0.3, lead=-0.4)
    if k > 0:
        label(c, "not for drinking", W / 2, 740, 54, color="#C0392B", font=HAND, a=k)


def s_food_bad(c, x):
    shelf_front(c, "general", blur=10)
    shape(c, box(-20, 0, W + 40, 260, 0), "#2F5D4A")
    label(c, "FRESH", 540, 175, 90, color="#FFFFFF", weight=800, spacing=0.2)
    dim(c, 0.15)
    shape(c, box(80, 1180, 920, 60, 10), "#E9E6DC")
    for j, (kind, w) in enumerate((("bread", "bread"), ("milk", "milk"), ("meat", "meat"))):
        k = x.kw(w, 0.25, lead=0.05)
        if k > 0:
            _item(c, kind, None, 250 + j * 290, 1180 - 120 * (1 - k), 1.3, a=clamp(k * 3))
    xk = x.kw("last", 0.22)
    if xk > 0:
        dim(c, 0.25 * xk)
        big_x(c, 540, 1000, 330, xk)


def s_food_grab(c, x):
    cz = -x.lt * 360
    aisle_bg(c, cz, "dry", "cans", sign="AISLE 7  ·  CANNED & DRY")
    grabs = [("rice", "bag", "#F3F1EC"), ("beans", "can", "#C9564A"), ("fish", "can", "#5B8DB8"),
             ("peanut", "jar", "#B5793E"), ("oats", "box", "#E9B949")]
    items, reach, reach_k = [("jug", None, 1.0)] * 8, 0, 0.0    # the water from aisle 6 is still in the cart
    for j, (w, kind, col) in enumerate(grabs):
        tw = x.word(w)
        items.append((kind, col, x.kw(w, 0.3, lead=-0.1)))
        bump = math.exp(-((x.lt - tw + 0.05) / 0.22) ** 2)
        if bump > reach_k:
            reach_k, reach = bump, (1 if j % 2 == 0 else -1)
    walker(c, x, items=items, reach=reach, reach_k=reach_k)


def s_kit_bad(c, x):
    shelf_front(c, "tech", blur=12)
    dim(c, 0.35)
    shape(c, box(300, 420, 480, 920, 64), "#1B1D22", lw=8)
    rrect(c, 322, 442, 436, 876, 48, paint("#16202E"))
    for j in range(4):
        rrect(c, 560 + j * 40, 520 - j * 14, 26, 30 + j * 14, 4, paint("#FFFFFF", 0.2))
    label(c, "No Service", 540, 760, 64, color="#FFFFFF", weight=800)
    label(c, "Searching...", 540, 830, 40, color="#8FA0B6", weight=600, a=0.6 + 0.4 * math.sin(x.t * 5))
    xk = x.kw("work", 0.22)
    if xk > 0:
        big_x(c, 540, 880, 300, xk)


def s_kit(c, x):
    shelf_front(c, "tech", blur=10)
    dim(c, 0.2)
    shape(c, box(60, 1150, 960, 70, 12), "#E9E6DC")
    for j, (kind, w, cx) in enumerate((("battery", "batteries", 250), ("radio", "radio", 560), ("aid", "first", 860))):
        k = x.kw(w, 0.25, lead=0.05)
        if k > 0:
            _item(c, kind, None, cx, 1150 - 160 * (1 - k), 1.35, a=clamp(k * 3))


def s_cash(c, x):
    shelf_front(c, "general", blur=12)
    dim(c, 0.45)
    shape(c, box(300, 420, 480, 720, 40), "#1B1D22")                 # card machine
    rrect(c, 340, 470, 400, 230, 16, paint("#3A4558"))
    label(c, "OFFLINE", 540, 605, 64, color="#E5483E", weight=800, a=0.7 + 0.3 * math.sin(x.t * 6))
    for r in range(3):
        for q in range(3):
            rrect(c, 360 + q * 130, 760 + r * 110, 100, 80, 12, paint("#2A303A"))
    ck = x.kw("card", 0.3)
    shape(c, box(lerp(1100, 610, ck), 980, 360, 220, 20), "#5B8DB8")
    xk = x.kw("work", 0.22)
    if xk > 0:
        big_x(c, 790, 1090, 170, xk)
    mk = x.kw("cash", 0.35)
    if mk > 0:
        for j in range(3):
            c.save()
            c.rotate(-8 + j * 6, 300, 1350)
            shape(c, box(lerp(-500, 120, mk), 1260 + j * 26, 380, 180, 12), "#9CC48C")
            c.drawCircle(lerp(-500, 120, mk) + 190, 1350 + j * 26, 46, paint("#7DA86B"))
            c.restore()


def s_aisle_tom(c, x):
    shelf_front(c, "cans", y0=200, gaps=0.85, seed=4)
    rowy = 1160
    shape(c, box(-20, rowy, W + 40, 42, 0), "#8E9A9E")
    loop = 1.3
    n = int(x.lt / loop)
    ph = (x.lt % loop) / loop
    for j in range(min(n, 6)):
        _item(c, "can", "#C9564A", 560 + j * 95, rowy, 0.75)
    bust_at(c, TOM, Face(eyes="half", look=(0.8, 0.3)), x.t, cx=290, head_y=830, s=0.8, seed=3.1)
    hx = lerp(380, 560 + min(n, 6) * 95, ease_in_out(clamp(ph * 1.6)))
    hy = lerp(1500, rowy - 60, ease_in_out(clamp(ph * 1.6)))
    _item(c, "can", "#C9564A", hx, hy + 60, 0.75)
    line(c, 300 + 120, 1500, hx - 20, hy + 10, lw=96, color=INK)
    line(c, 300 + 120, 1500, hx - 20, hy + 10, lw=84, color=TOM.top)
    shape(c, oval(hx - 10, hy, 46, 40), TOM.skin)
    shape(c, box(-20, 1540, W + 40, 60, 0), "#8E9A9E")              # the shelf he stands behind
    shape(c, box(-20, 1600, W + 40, 340, 0), "#59646A")
    for j in range(9):
        _item(c, "can", "#C9564A" if j % 3 else "#5B8DB8", 70 + j * 118, 1540, 0.8)
    rrect(c, 430, 90, 220, 160, 16, paint("#2F5D4A"))
    label(c, "9", 540, 215, 120, color="#FFFFFF", weight=800)


def s_tom(c, x):
    aisle_bg(c, 0.0, "cans", "cans", sign="AISLE 9  ·  CANNED GOODS")
    dim(c, 0.15)
    from shots import bust
    bust(c, x, TOM, "TOM", Face(brows="worried", eyes="open", look=(0.3, 0.1), smile=0.1), seed=3.1)


def s_walk_out(c, x):
    cz = -x.lt * 420
    aisle_bg(c, cz, "general", "snacks", sign="EXIT  →", exit_sign=True)
    full = [("jug", None, 1)] * 6 + [("bag", "#F3F1EC", 1), ("can", "#C9564A", 1), ("can", "#5B8DB8", 1),
            ("jar", "#B5793E", 1), ("box", "#E9B949", 1), ("radio", None, 1), ("aid", None, 1), ("battery", None, 1)]
    walker(c, x, items=full, face=Face(brows="worried", look=(0, 0)))


SHOTS = {"store": s_store, "you_cart": s_you_cart, "cart_bad": s_cart_bad, "water_aisle": s_water_aisle,
         "water": s_water, "food_bad": s_food_bad, "food_grab": s_food_grab, "kit_bad": s_kit_bad, "kit": s_kit,
         "cash": s_cash, "aisle_tom": s_aisle_tom, "tom": s_tom, "walk_out": s_walk_out}
