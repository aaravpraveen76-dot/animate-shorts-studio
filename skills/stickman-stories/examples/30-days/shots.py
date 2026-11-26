"""Every [shot NAME] used by the 30 DAYS scripts.

Each shot is a function (c, x) -> None, where x is a Ctx: x.t global time, x.lt time since the shot
started, x.dur shot length, x.talk(NAME) mouth openness for a character who is speaking now,
x.k(start, dur) eased 0..1 progress inside the shot, x.n index of the current line inside the shot.
"""
from __future__ import annotations

import math

import skia

from kit import (ANCHOR, GOLD, H, HALE, HAND, INK, INTER, MOM, TOM, W, YOU, Face, blink_at, box, bust_at, clamp,
                   dim, draw_bust, ease_in_out, ease_out, label, lerp, line, linear, mix, oval, paint, poly,
                   radial, rrect, shape, soft_vignette, wrap)

# ---------------------------------------------------------------- backgrounds


def bg_living(c, night=0.0, tv=0.0):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#EFE4CD"))
    for k in range(0, W, 90):
        c.drawRect(skia.Rect.MakeXYWH(k, 0, 45, 1250), paint("#E6D9BE"))
    shape(c, box(-20, 1240, W + 40, 700), "#2E6B63")
    line(c, -20, 1300, W + 20, 1300, lw=5, color="#24564F")
    # window with red curtains
    shape(c, box(640, 170, 330, 420, 6), "#BFDDE6")
    c.drawPath(oval(760, 560, 260, 90), paint("#9CC48C"))
    line(c, 805, 170, 805, 590, lw=8)
    line(c, 640, 380, 970, 380, lw=8)
    for x0 in (590, 930):
        cur = poly((x0, 130), (x0 + 90, 130), (x0 + 80, 650), (x0 + 6, 650))
        shape(c, cur, "#C9564A")
    shape(c, box(560, 110, 480, 30, 12), "#8A5A3C")
    # framed picture and shelf
    shape(c, box(90, 260, 190, 230, 4), "#F6EEDC")
    c.drawCircle(185, 335, 34, paint("#E1A55B"))
    c.drawPath(poly((110, 470), (170, 400), (220, 440), (262, 410), (262, 470)), paint("#8DB07A"))
    shape(c, box(60, 600, 320, 22, 6), "#8A5A3C")
    shape(c, box(110, 540, 50, 60, 8), "#5E8F62")
    shape(c, box(250, 560, 70, 40, 6), "#E9E2D2")
    if tv:
        c.drawRect(skia.Rect.MakeWH(W, H), radial(W / 2, 1500, 1200, ["#7FB6FF", "#7FB6FF"], [0.0, 0.0]))
        c.drawRect(skia.Rect.MakeWH(W, H), paint("#6FA8FF", 0.10 * tv))
    dim(c, night * 0.62)


def bg_kitchen(c, night=0.0):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#DCE9E1"))
    for x in range(0, W, 120):
        line(c, x, 0, x, 1250, lw=3, color="#C3D6CB")
    for y in range(0, 1250, 120):
        line(c, 0, y, W, y, lw=3, color="#C3D6CB")
    for x0 in (40, 560):
        shape(c, box(x0, 60, 480, 330, 8), "#EDE3CF")
        line(c, x0 + 240, 60, x0 + 240, 390, lw=6)
        for dx in (205, 265):
            line(c, x0 + dx, 200, x0 + dx, 260, lw=8)
    shape(c, box(-20, 1240, W + 40, 700), "#8A5A3C")
    line(c, -20, 1250, W + 20, 1250, lw=6)
    dim(c, night * 0.62)


def bg_studio(c):
    c.drawRect(skia.Rect.MakeWH(W, H), linear(0, 0, 0, H, ["#1C2D4F", "#0F1A30"]))
    for k in range(5):
        shape(c, box(-60 + k * 250, 180, 200, 420, 10), "#2A4370", lw=5)
        c.drawRect(skia.Rect.MakeXYWH(-50 + k * 250, 190, 180, 400), paint("#5C8BD6", 0.18))
    c.drawPath(oval(W / 2, 700, 520, 300), paint("#4D7AC7", 0.25, blur=60))
    label(c, "CHANNEL 6", 900, 120, 46, color="#FFFFFF", weight=800, a=0.85)


def studio_desk(c, x=None):
    shape(c, box(-40, 1260, W + 80, 800, 0), "#1A2744")             # desk and ticker sit high: captions own the bottom
    c.drawRect(skia.Rect.MakeXYWH(-40, 1260, W + 80, 18), paint("#4D7AC7"))
    if x is not None and getattr(x, "close", False):
        return                                   # close framing would push the ticker into the captions
    rrect(c, 0, 1330, W, 110, 0, paint("#B5383A"))
    label(c, "BREAKING", 40, 1404, 50, color="#FFFFFF", weight=800, align="left")
    rrect(c, 300, 1330, W - 300, 110, 0, paint("#F3F1EC"))
    label(c, "ILLNESS IN HOLLOW CREEK", 330, 1402, 42, color="#1A2744", weight=800, align="left")


def bg_store(c):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#E8EDEE"))
    for k in range(4):
        rrect(c, 120 + k * 230, 40, 170, 26, 13, paint("#FFFFFF"))
    shape(c, box(-20, 1360, W + 40, 600), "#C9CFCF")
    for side in (0, 1):
        x0 = -40 if side == 0 else 700
        shape(c, box(x0, 200, 420, 1180, 6), "#D7DCDD")
        for r in range(6):
            y = 300 + r * 180
            line(c, x0, y, x0 + 420, y, lw=10, color="#9AA3A5")
            for j in range(5):
                if (r * 5 + j + side) % 3 == 0:
                    continue                      # half-empty shelves
                col = ["#D9534F", "#E9B949", "#5B8DB8", "#6AA56A", "#E07F3C"][(r + j) % 5]
                shape(c, box(x0 + 20 + j * 80, y - 110, 62, 105, 6), col, lw=5)


def bg_outdoor(c, night=0.0, dusk=0.0):
    sky = mix(mix("#BFDCEB", "#E8A77E", dusk), "#12192C", night)
    sky2 = mix(mix("#E4F0F2", "#F2C99A", dusk), "#1E2944", night)
    c.drawRect(skia.Rect.MakeWH(W, H), linear(0, 0, 0, 1200, [sky, sky2]))
    shape(c, box(-20, 1180, W + 40, 800), mix(mix("#8DB07A", "#7E8C5E", dusk), "#1F2B22", night))


def house_front(c, curtains_closed=True, night=0.0):
    shape(c, poly((140, 700), (540, 380), (940, 700)), "#4F6487")
    shape(c, box(190, 690, 700, 640, 4), "#EFE6D2")
    shape(c, box(470, 960, 140, 370, 6), "#2F5D4A")
    c.drawCircle(585, 1150, 9, paint(GOLD))
    for x0 in (250, 680):
        shape(c, box(x0, 800, 150, 170, 4), "#F6E7B8" if night else "#BFDDE6")
        if curtains_closed:
            shape(c, box(x0 + 6, 806, 69, 158, 2), "#B9C4C9", lw=4)
            shape(c, box(x0 + 75, 806, 69, 158, 2), "#B9C4C9", lw=4)
    shape(c, box(790, 470, 60, 120), "#8A5A3C")
    # mailbox stuffed with mail
    line(c, 90, 1360, 90, 1180, lw=14, color="#5A3E2B")
    shape(c, box(30, 1110, 140, 80, 30), "#3F5A78")
    shape(c, box(140, 1100, 50, 40, 4), "#F3F1EC", lw=4)
    dim(c, night * 0.55)


def phone(c, cx, cy, s=1.0, screen="#101826"):
    w, h = 470 * s, 900 * s
    shape(c, box(cx - w / 2, cy - h / 2, w, h, 62 * s), "#1B1D22", lw=8)
    rrect(c, cx - w / 2 + 22 * s, cy - h / 2 + 22 * s, w - 44 * s, h - 44 * s, 46 * s, paint(screen))
    rrect(c, cx - 60 * s, cy - h / 2 + 40 * s, 120 * s, 30 * s, 15 * s, paint("#000000"))
    return cx - w / 2 + 22 * s, cy - h / 2 + 22 * s, w - 44 * s, h - 44 * s


def paper(c, cx, cy, w, h, rot=0.0, color="#F6F1E4"):
    c.save()
    c.rotate(rot, cx, cy)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - w / 2 + 14, cy - h / 2 + 18, w, h), 8, 8),
                paint("#000000", 0.28, blur=14))
    shape(c, box(cx - w / 2, cy - h / 2, w, h, 8), color, lw=5)
    return cx - w / 2, cy - h / 2


def dark_bg(c, color="#151B26"):
    c.drawRect(skia.Rect.MakeWH(W, H), radial(W / 2, H * 0.45, H * 0.8, [mix(color, "#FFFFFF", 0.06), color]))


def bust(c, x, look, name, face=None, seed=0.0, **kw):
    f = face or Face()
    f.mouth = max(f.mouth, x.talk(name))
    f.blink = max(f.blink, blink_at(x.t, seed))
    draw_bust(c, look, f, x.t, seed=seed, **kw)


# ---------------------------------------------------------------- Day 0


def s_news(c, x):
    bg_studio(c)
    bust(c, x, ANCHOR, "ANCHOR", Face(brows="neutral" if x.n == 0 else "worried",
                                     eyes="open" if x.n == 0 else "wide", pale=0.0 if x.n == 0 else 0.5), seed=1.0)
    studio_desk(c, x)


def s_news_lost(c, x):
    bg_studio(c)
    bust(c, x, ANCHOR, "ANCHOR", Face(brows="scared", eyes="wide", pale=0.7, look=(0, 0.9), smile=-0.3), seed=1.0)
    studio_desk(c, x)
    shape(c, box(380, 1190, 320, 80, 8), "#E9E6DC", lw=5)
    label(c, "D. MARSH", 540, 1245, 40, color="#1A2744", weight=800)


def you_bust(c, x, face, night=0.0, tv=0.0, phone_up=False):
    bg_living(c, night=night, tv=tv)
    bust(c, x, YOU, "YOU", face, seed=0.3)
    if phone_up:
        line(c, 980, 1950, 830, 1080, lw=150, color=INK)
        line(c, 980, 1950, 830, 1080, lw=136, color=YOU.top)
        c.save()
        c.rotate(-8, 840, 1000)
        shape(c, box(760, 760, 150, 290, 26), "#1B1D22")
        c.restore()
        shape(c, oval(800, 1010, 80, 64), YOU.skin)


def s_you_couch(c, x):
    you_bust(c, x, Face(brows="worried", look=(0, 0.2)), tv=1.0)
    k = x.k(0.6, 0.2)
    if k > 0:                                         # every phone buzzes
        for j in range(3):
            r = 60 + ((x.lt * 300 + j * 90) % 260)
            c.drawCircle(860, 1500, r, paint("#D9534F", 0.6 * (1 - r / 320), stroke=6))


def s_alert(c, x):
    dark_bg(c, "#2A0F12")
    sx, sy, sw, sh = phone(c, W / 2, 960, 1.15)
    pulse = 0.5 + 0.5 * math.sin(x.lt * 7)
    rrect(c, sx + 20, sy + 120, sw - 40, 140, 24, paint("#C0392B", 0.85 + 0.15 * pulse))
    label(c, "⚠ EMERGENCY ALERT", W / 2, sy + 210, 40, color="#FFFFFF", weight=800)
    msg = "A fast-spreading illness has been confirmed in Hollow Creek. Projected arrival in Brookvale: 30 days. Prepare to shelter in place."
    for j, ln in enumerate(wrap(msg, 40, sw - 90, 600)):
        label(c, ln, sx + 45, sy + 340 + j * 56, 40, color="#E9ECF2", weight=600, align="left",
              a=clamp((x.lt - j * 0.6) / 0.4))
    rrect(c, sx + 40, sy + sh - 170, sw - 80, 100, 50, paint("#FFFFFF", 0.12))
    label(c, "OK", W / 2, sy + sh - 105, 40, color="#FFFFFF", weight=700)
    c.save()
    c.translate(math.sin(x.lt * 60) * 4 * (x.lt < 1.2), 0)
    c.restore()


def s_map(c, x):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#E9E0C8"))
    for k in range(14):
        line(c, 0, 120 + k * 130, W, 80 + k * 130, lw=3, color="#DCCFAE")
    river = skia.Path()
    river.moveTo(-20, 500)
    river.cubicTo(300, 650, 600, 300, 1100, 520)
    c.drawPath(river, paint("#9FC7D8", stroke=26))
    hx, hy, bx, by = 380, 520, 690, 1420
    spread = 60 + 300 * ease_out(x.k(0.3, x.dur * 0.8))
    c.drawCircle(hx, hy, spread, paint("#C0392B", 0.18))
    c.drawCircle(hx, hy, spread, paint("#C0392B", 0.6, stroke=5))
    k = x.k(0.2, 1.6)
    p = skia.Path()
    p.moveTo(hx, hy)
    p.lineTo(lerp(hx, bx, k), lerp(hy, by, k))
    q = paint(INK, stroke=7)
    q.setPathEffect(skia.DashPathEffect.Make([26, 20], 0))
    c.drawPath(p, q)
    for (px, py, name, col) in ((hx, hy, "HOLLOW CREEK", "#C0392B"), (bx, by, "BROOKVALE", "#2F5D4A")):
        c.drawCircle(px, py, 26, paint(col))
        c.drawCircle(px, py, 26, paint(INK, stroke=6))
        label(c, name, px, py - 50, 50, color=INK, weight=800)
    rrect(c, 560, 900, 260, 90, 45, paint("#2A2320"))
    label(c, "400 MI", 690, 962, 46, color=GOLD, weight=800, a=x.k(1.4, 0.4))
    if x.n == 0 and x.lt > 2.4 or x.n > 0:
        label(c, "POP. 12,000", hx - 60, hy + 100, 40, color="#5A4A3A", weight=700, align="right")


def s_halden(c, x):
    dark_bg(c, "#10151F")
    calls = ["HOLLOW CREEK POLICE", "HOLLOW CREEK HOSPITAL", "CITY HALL", "FIRE DEPARTMENT"]
    for j, name in enumerate(calls):
        a = x.k(0.3 + j * 0.45, 0.3)
        y = 420 + j * 300
        rrect(c, 120, y, 840, 230, 30, paint("#1E2636", a))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(120, y, 840, 230), 30, 30), paint("#33405A", a, stroke=4))
        label(c, name, 180, y + 95, 40, color="#E9ECF2", weight=800, align="left", a=a)
        label(c, "Calling... no answer", 180, y + 160, 36, color="#D9534F", weight=600, align="left", a=a)
        c.drawCircle(860, y + 115, 50, paint("#C0392B", a))
        line(c, 838, y + 93, 882, y + 137, lw=9, color="#FFFFFF", a=a)
        line(c, 882, y + 93, 838, y + 137, lw=9, color="#FFFFFF", a=a)


def s_report(c, x):
    dark_bg(c, "#1A1F24")
    px, py = paper(c, W / 2, 940, 800, 1080, rot=-2)
    rrect(c, px + 40, py + 50, 330, 64, 8, paint("#C0392B"))
    label(c, "LEAKED · INTERNAL", px + 205, py + 95, 32, color="#FFFFFF", weight=800)
    label(c, "PATIENT PROGRESSION", px + 40, py + 190, 44, color=INK, weight=800, align="left")
    for j, (n, t) in enumerate((("1", "Memory loss"), ("2", "Total silence"), ("3", "Vocal mimicry"))):
        y = py + 300 + j * 230
        a = x.k(0.8 + j * 0.6, 0.4)
        c.drawCircle(px + 100, y + 40, 50, paint("#2A2320", a))
        label(c, n, px + 100, y + 60, 56, color=GOLD, weight=800, a=a)
        label(c, t, px + 180, y + 60, 50, color=INK, weight=700, align="left", a=a)
        for r in range(2):
            rrect(c, px + 180, y + 95 + r * 34, 480 - r * 120, 16, 8, paint("#CFC6B2", a))
    c.restore()


def stage_card(c, x, n, word, color):
    dark_bg(c, "#141922")
    label(c, f"STAGE {n}", W / 2, 300, 44, color=color, weight=800, spacing=0.3)
    label(c, word, W / 2, 420, 110, color="#FFFFFF", font=None, weight=800)


def blank_face(c, cx, head_y, s, skin, k):
    """Wipe a bust's features away: k 0 (normal) .. 1 (a blank face)."""
    if k > 0:
        c.drawPath(oval(cx, head_y + 40 * s, 215 * s, 190 * s), paint(skin, k))


def s_stage1(c, x):
    """Names, then faces, then yourself: each one disappears as it is named."""
    stage_card(c, x, 1, "FORGET", GOLD)
    tf, ty = x.word("faces"), x.word("yourself")
    if x.lt < tf - 0.1:                                   # a name, scratched out
        px, py = paper(c, W / 2, 920, 640, 420, rot=-4, color="#F3F1EC")
        rrect(c, px, py, 640, 130, 8, paint("#C0392B"))
        label(c, "HELLO", W / 2, py + 75, 56, color="#FFFFFF", weight=800)
        label(c, "my name is", W / 2, py + 118, 32, color="#FFFFFF", weight=600)
        k = x.kw("names", 0.6)
        label(c, "Sam", W / 2, py + 330, 150, color=INK, font=HAND, a=1 - k * 0.85)
        for j in range(3):
            kk = clamp(k * 3 - j)
            if kk > 0:
                line(c, px + 150, py + 270 + j * 30, px + 150 + 340 * kk, py + 300 + j * 30, lw=14, color="#2A2320")
        c.restore()
    elif x.lt < ty - 0.1:                                 # a photo of you and Mom, the faces fading
        px, py = paper(c, W / 2, 940, 720, 640, rot=2, color="#E8D9B8")
        rrect(c, px + 40, py + 40, 640, 480, 6, paint("#BFDDE6"))
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(px + 40, py + 40, 640, 480))
        k = x.kw("faces", 0.35)
        for (look, cx, hy) in ((MOM, px + 230, py + 260), (YOU, px + 490, py + 250)):
            bust_at(c, look, Face(smile=0.7), 0, cx=cx, head_y=hy, s=0.42)
            blank_face(c, cx, hy, 0.42, look.skin, k)
        c.restore()
        c.restore()
    else:                                                 # and then your own reflection
        shape(c, oval(W / 2, 960, 330, 420), "#8A5A3C", lw=10)
        c.save()
        c.clipPath(oval(W / 2, 960, 300, 390), doAntiAlias=True)
        c.drawRect(skia.Rect.MakeWH(W, H), paint("#CFE0E6"))
        bust_at(c, YOU, Face(look=(0, 0)), x.t, cx=W / 2, head_y=900, s=0.6, seed=0.3)
        blank_face(c, W / 2, 900, 0.6, YOU.skin, x.kw("yourself", 0.3))
        c.drawPath(poly((380, 640), (470, 640), (400, 800)), paint("#FFFFFF", 0.35))
        c.restore()


def s_stage2(c, x):
    stage_card(c, x, 2, "QUIET", "#8FB3D9")
    c.drawPath(oval(W / 2, 1000, 120, 200), paint("#2A3242"))      # a still figure, listening
    c.drawCircle(W / 2, 760, 95, paint("#2A3242"))
    talk = 1 - x.kw("stop", 0.5)                                    # its words trail off into nothing
    if talk > 0:
        shape(c, box(640, 520, 300, 170, 60), "#F3F1EC", a=talk)
        for j in range(3):
            c.drawCircle(720 + j * 70, 605, 16, paint(INK, talk * (0.5 + 0.5 * math.sin(x.t * 6 + j))))
    lis = x.kw("listen", 0.6)                                       # then it only listens
    for j in range(4):
        r = 140 + ((x.lt * (160 + 160 * lis) + j * 90) % 360)
        c.drawCircle(W / 2, 760, r, paint("#8FB3D9", (0.25 + 0.5 * lis) * (1 - r / 520), stroke=5 + 4 * lis))


def s_stage3(c, x):
    stage_card(c, x, 3, "ECHO", "#D9534F")
    shape(c, box(190, 640, 700, 520, 80), "#F3F1EC")
    shape(c, poly((330, 1150), (300, 1290), (450, 1150)), "#F3F1EC", lw=0)
    line(c, 330, 1152, 305, 1285, lw=7)
    line(c, 305, 1285, 452, 1152, lw=7)
    faces = [MOM, YOU, HALE]
    look = faces[int(x.lt / 0.9) % 3] if x.n > 0 else faces[0]
    c.save()
    c.clipPath(box(196, 646, 688, 508, 76), doAntiAlias=True)
    bust_at(c, look, Face(smile=0.5, mouth=0.4 * abs(math.sin(x.t * 9))), x.t, cx=540, head_y=860, s=0.5)
    c.restore()


def s_call_mom(c, x):
    you_bust(c, x, Face(look=(0.6, 0.5)))
    dim(c, 0.35)
    sx, sy, sw, sh = phone(c, W / 2, 960, 1.0, screen="#1F2A3A")
    c.drawCircle(W / 2, sy + 260, 110, paint("#C68B59"))
    label(c, "Mom", W / 2, sy + 470, 64, color="#FFFFFF", weight=700)
    label(c, "incoming call", W / 2, sy + 530, 34, color="#AFC0D6", weight=600)
    ring = 1 + 0.12 * abs(math.sin(x.lt * 9))
    c.drawCircle(sx + 110, sy + sh - 140, 60 * ring, paint("#2ECC71"))
    c.drawCircle(sx + sw - 110, sy + sh - 140, 60, paint("#C0392B"))


def s_mom(c, x):
    bg_kitchen(c)
    bust(c, x, MOM, "MOM", Face(smile=0.45 if x.n == 0 else 0.0, brows="neutral" if x.n == 0 else "worried"),
         seed=2.2)
    line(c, 100, 1950, 250, 1080, lw=150, color=INK)
    line(c, 100, 1950, 250, 1080, lw=136, color=MOM.top)
    c.save()
    c.rotate(10, 250, 1000)
    shape(c, box(180, 780, 150, 290, 26), "#1B1D22")
    c.restore()
    shape(c, oval(270, 1020, 80, 64), MOM.skin)


def s_you_phone(c, x):
    you_bust(c, x, Face(brows="worried", smile=-0.1), phone_up=True)


def s_calendar(c, x, number=30):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#EFE4CD"))
    px, py = paper(c, W / 2, 900, 700, 820, color="#FBF8F1")
    rrect(c, px, py, 700, 170, 8, paint("#C0392B"))
    label(c, "DAYS LEFT", W / 2, py + 110, 64, color="#FFFFFF", weight=800, spacing=0.12)
    flip = x.k(0.2, 0.5)
    label(c, str(number), W / 2, py + 600, 360, color=INK, weight=800, a=flip)
    c.restore()
    for j in range(2):
        c.drawCircle(px + 200 + j * 300, py, 22, paint("#555555"))


def s_calendar29(c, x):
    s_calendar(c, x, 29)


def s_hale_house(c, x):
    night = 0.0
    bg_outdoor(c, night=night)
    house_front(c, curtains_closed=True)
    shape(c, box(640, 1250, 380, 150, 40), "#7D8A99")                 # his car in the drive
    for wx in (720, 940):
        c.drawCircle(wx, 1400, 46, paint("#222222"))
    soft_vignette(c, 0.35)


# ---------------------------------------------------------------- Day 1A


def s_store(c, x):
    bg_store(c)
    for j in range(7):                                # crowd of shoppers, backs to us
        bx = 80 + j * 150 + (j % 2) * 30
        by = 1500 + (j % 3) * 60
        col = ["#5B6C8A", "#8A5A5A", "#6A8A6A", "#8A7A5A", "#5A5A6A"][j % 5]
        shape(c, oval(bx, by, 85, 150), col)
        shape(c, oval(bx, by - 190, 62, 70), ["#2A2320", "#6B4A2A", "#D9B66A"][j % 3])
    rrect(c, 360, 120, 360, 90, 12, paint("#2F5D4A"))
    label(c, "6:00 AM", 540, 182, 54, color="#FFFFFF", weight=800)


def s_cart_bad(c, x):
    bg_store(c)
    dim(c, 0.25, "#FFFFFF")
    shape(c, poly((180, 900), (900, 900), (840, 1350), (240, 1350)), "#B8C2C6", lw=8)
    for k in range(6):
        line(c, 200 + k * 120, 900, 260 + k * 100, 1350, lw=4, color="#7F8A8E")
    items = [("#E07F3C", "CHIPS"), ("#D9534F", "SODA"), ("#5B8DB8", "PIZZA"), ("#E9B949", "CHIPS"), ("#D9534F", "SODA")]
    for j, (col, name) in enumerate(items):
        a = x.k(0.3 + j * 0.35, 0.3)
        if a <= 0:
            continue
        bx, by = 250 + j * 120, 700 + (j % 2) * 60
        shape(c, box(bx, by, 150, 220, 14), col, a=a)
        label(c, name, bx + 75, by + 125, 30, color="#FFFFFF", weight=800, a=a)
    for wx in (300, 780):
        c.drawCircle(wx, 1420, 40, paint("#333333"))
    if x.lt > 2.6:
        line(c, 200, 600, 880, 1300, lw=26, color="#C0392B")
        line(c, 880, 600, 200, 1300, lw=26, color="#C0392B")


def s_list(c, x):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#8A5A3C"))
    px, py = paper(c, W / 2, 940, 720, 1100, rot=1.5, color="#FBF8F1")
    label(c, "DAY 1 LIST", px + 70, py + 120, 76, color=INK, font=HAND, align="left")
    items = ["Water", "Food (no fridge)", "First-aid kit", "Batteries", "Hand-crank radio", "Cash"]
    for j, it in enumerate(items):
        y = py + 240 + j * 130
        shape(c, box(px + 70, y - 45, 56, 56, 8), "#FFFFFF", lw=5)
        label(c, it, px + 160, y, 64, color=INK, font=HAND, align="left")
    if x.lt > 1.6:
        line(c, px + 78, py + 220, px + 98, py + 245, lw=9, color="#C0392B")
        line(c, px + 98, py + 245, px + 135, py + 180, lw=9, color="#C0392B")
    c.restore()


def jug(c, cx, cy, s=1.0, a=1.0):
    shape(c, box(cx - 70 * s, cy - 120 * s, 140 * s, 220 * s, 26 * s), "#CFE8F4", a=a)
    shape(c, box(cx - 30 * s, cy - 160 * s, 60 * s, 46 * s, 10 * s), "#5B8DB8", a=a)
    c.drawRect(skia.Rect.MakeXYWH(cx - 60 * s, cy - 20 * s, 120 * s, 110 * s), paint("#8CC4E2", 0.7 * a))


def s_water(c, x):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#E5EEF0"))
    if x.n == 0:
        n = min(30, int(x.lt / max(0.1, x.dur * 0.7) * 30) + 1)
        for j in range(n):
            jug(c, 190 + (j % 6) * 140, 430 + (j // 6) * 175, 0.5)
        rrect(c, 140, 1210, 800, 120, 30, paint("#2A2320"))
        label(c, "1 GAL × 30 DAYS = 30 GAL", W / 2, 1290, 52, color=GOLD, weight=800)
    else:                                             # fill everything, the bathtub too
        shape(c, box(150, 900, 780, 330, 120), "#F3F1EC")
        fill = 0.25 + 0.6 * x.k(0.3, x.dur * 0.8)
        c.save()
        c.clipPath(box(165, 915, 750, 300, 110), doAntiAlias=True)
        c.drawRect(skia.Rect.MakeXYWH(150, 1230 - 300 * fill, 780, 400), paint("#8CC4E2"))
        c.restore()
        line(c, 800, 900, 800, 760, lw=16)
        line(c, 800, 760, 700, 760, lw=16)
        c.drawRect(skia.Rect.MakeXYWH(690, 770, 20, 140), paint("#8CC4E2", 0.8))
        for j in range(3):
            jug(c, 260 + j * 280, 1360, 0.7)


def s_food(c, x):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#EFE4CD"))
    if x.n == 0:
        items = [("RICE", "#F3F1EC"), ("BEANS", "#C9564A"), ("PEANUT BUTTER", "#B5793E"), ("TUNA", "#5B8DB8"), ("OATS", "#E9B949")]
        for j, (name, col) in enumerate(items):
            a = x.k(0.4 + j * 0.7, 0.3)
            cx, cy = (300, 760) if j == 0 else (780, 760) if j == 1 else (300, 1240) if j == 2 else (780, 1240) if j == 3 else (540, 1000)
            shape(c, box(cx - 140, cy - 170, 280, 320, 30), col, a=a)
            for k, ln in enumerate(wrap(name, 40, 240, 800)):
                label(c, ln, cx, cy + k * 46, 40, color=INK, weight=800, a=a)
    else:
        label(c, "CALORIES,", W / 2, 900, 120, color=INK, weight=800)
        label(c, "NOT SNACKS.", W / 2, 1050, 120, color="#C0392B", weight=800, a=x.k(0.5, 0.3))


def s_kit(c, x):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#E5EEF0"))
    a1, a2, a3 = x.k(0.6, 0.3), x.k(2.4, 0.3), x.k(3.2, 0.3)
    shape(c, box(150, 520, 340, 260, 24), "#F3F1EC", a=a1)
    c.drawRect(skia.Rect.MakeXYWH(290, 580, 60, 140), paint("#C0392B", a1))
    c.drawRect(skia.Rect.MakeXYWH(250, 620, 140, 60), paint("#C0392B", a1))
    for j in range(3):
        shape(c, box(610 + j * 100, 540, 70, 220, 14), "#E9B949", a=a2)
        c.drawRect(skia.Rect.MakeXYWH(610 + j * 100, 540, 70, 60), paint("#2A2320", a2))
    shape(c, box(240, 1000, 600, 340, 40), "#4F6487", a=a3)
    c.drawCircle(400, 1170, 90, paint("#2A3242", a3))
    for j in range(5):
        line(c, 560, 1100 + j * 40, 780, 1100 + j * 40, lw=6, color="#2A3242", a=a3)
    line(c, 840, 1150, 940, 1080, lw=14, a=a3)


def s_cash(c, x):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#2A3242"))
    shape(c, box(560, 560, 360, 560, 40), "#1B1D22")
    rrect(c, 600, 620, 280, 180, 16, paint("#3A4558"))
    label(c, "OFFLINE", 740, 730, 46, color="#D9534F", weight=800, a=0.6 + 0.4 * math.sin(x.lt * 6))
    for j in range(3):
        c.save()
        c.rotate(-8 + j * 6, 340, 1100)
        shape(c, box(160, 980 + j * 30, 380, 180, 12), "#9CC48C")
        c.drawCircle(350, 1070 + j * 30, 48, paint("#7DA86B"))
        c.restore()


def s_aisle_tom(c, x):
    bg_store(c)
    rrect(c, 430, 90, 220, 160, 16, paint("#2F5D4A"))
    label(c, "9", 540, 215, 120, color="#FFFFFF", weight=800)
    shape(c, box(200, 900, 680, 26, 4), "#9AA3A5")
    n = int(x.lt * 1.5) % 6
    for j in range(n):
        shape(c, box(250 + j * 100, 790, 80, 110, 8), "#C9564A", lw=5)
    hand_x = 250 + n * 100 + 40
    shape(c, oval(hand_x, 760 - 30 * abs(math.sin(x.lt * 4.7)), 60, 48), TOM.skin)


def s_tom(c, x):
    bg_store(c)
    dim(c, 0.15)
    bust(c, x, TOM, "TOM", Face(brows="worried", eyes="open", look=(0.3, 0.1), smile=0.1), seed=3.1)


def s_nametag(c, x):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#C8463C"))
    c.save()
    c.rotate(-3, W / 2, 900)
    shape(c, box(190, 700, 700, 330, 26), "#F7F4EC", lw=9)
    label(c, "HELLO, I'M", W / 2, 800, 44, color="#7A6A5A", weight=700)
    label(c, "TOM", W / 2, 960, 170, color=INK, weight=800)
    c.restore()
    if x.n > 0 or x.lt > 1.5:
        label(c, "?", 870, 700, 200, color="#FFFFFF", font=HAND, a=x.k(1.5, 0.5))


def s_you_walk(c, x):
    bg_store(c)
    dim(c, 0.2)
    shape(c, box(-20, 1100, W + 40, 300, 0), "#5A4A3A")
    shape(c, box(560, 880, 300, 220, 20), "#2A2320")
    rrect(c, 590, 910, 240, 110, 10, paint("#4E9A6E"))
    label(c, "$64.20", 710, 985, 50, color="#FFFFFF", weight=800)
    k = x.k(2.0, 0.6)
    shape(c, box(lerp(-200, 260, k), 1150, 300, 140, 14), "#9CC48C")
    shape(c, oval(lerp(-120, 340, k), 1300, 100, 80), YOU.skin)


def parking_lot(c):
    """Dusk outside the store: the lit store front behind, parked cars, lamp posts, painted bays."""
    c.drawRect(skia.Rect.MakeWH(W, H), linear(0, 0, 0, 1000, ["#3B3F66", "#E8A77E"]))
    c.drawCircle(860, 760, 120, paint("#F6D7A0", 0.55, blur=40))
    shape(c, box(-40, 700, W + 80, 120, 0), "#5C5048")                    # roof line
    shape(c, box(-40, 800, W + 80, 380, 0), "#7B6B5E")                    # store front
    for k in range(6):                                                     # glass, lit from inside
        c.drawRect(skia.Rect.MakeXYWH(30 + k * 175, 900, 150, 270), paint("#FFF2C2"))
        c.drawRect(skia.Rect.MakeXYWH(30 + k * 175, 900, 150, 270), paint(INK, stroke=5))
        for r in range(3):
            c.drawRect(skia.Rect.MakeXYWH(42 + k * 175, 1000 + r * 50, 126, 10), paint("#E2C98E"))
    c.drawRect(skia.Rect.MakeXYWH(0, 900, W, 280), paint("#FFF2C2", 0.25, blur=30))
    rrect(c, 190, 728, 440, 80, 14, paint("#2F5D4A"))
    label(c, "FRESHWAY MARKET", 410, 783, 40, color="#FFF2C2", weight=800, spacing=0.06)
    shape(c, box(-20, 1180, W + 40, 800), "#4E525A")                       # asphalt
    for k in range(-3, 9):                                                  # bays in perspective
        line(c, 540 + (k - 3) * 140, 1190, 540 + (k - 3) * 330, 1920, lw=8, color="#D9D3BC", a=0.7)
    for j, (cx, col) in enumerate(((120, "#8A5A5A"), (1000, "#5A6A5A"))):  # other cars, far
        shape(c, box(cx - 120, 1130, 240, 90, 30), col)
        shape(c, poly((cx - 80, 1135), (cx - 50, 1080), (cx + 50, 1080), (cx + 80, 1135)), mix(col, "#FFFFFF", 0.3))
        for wx in (-75, 75):
            c.drawCircle(cx + wx, 1222, 22, paint("#1E1E22"))

def s_parking(c, x, turn=False):
    parking_lot(c)
    line(c, 900, 1250, 900, 420, lw=14, color="#2A2320")
    shape(c, box(860, 400, 140, 40, 10), "#2A2320")
    c.drawPath(poly((880, 440), (980, 440), (1140, 1250), (720, 1250)), paint("#FFF2C2", 0.22))
    shape(c, box(250, 1180, 520, 230, 60), "#6B7FA3")                   # your car
    shape(c, poly((340, 1190), (420, 1060), (620, 1060), (690, 1190)), "#8FA6C8")
    for wx in (350, 670):
        c.drawCircle(wx, 1410, 56, paint("#1E1E22"))
    # the woman, perfectly still, beside the car
    wx, wy = 820, 1240
    shape(c, poly((wx - 70, wy), (wx + 70, wy), (wx + 50, wy - 380), (wx - 50, wy - 380)), "#4A4E5C")
    shape(c, oval(wx, wy - 450, 62, 74), "#3B2E2A")
    if turn:
        k = x.k(0.2, 0.5)
        c.drawPath(oval(wx - 6 * k, wy - 440, 50 * k, 60 * k), paint("#C9C5BC"))
        for s in (-1, 1):
            c.drawCircle(wx - 6 * k + s * 20 * k, wy - 450, 8 * k, paint("#111111"))
    soft_vignette(c, 0.5)


def s_parking_turn(c, x):
    s_parking(c, x, turn=True)


def s_keys(c, x):
    c.drawRect(skia.Rect.MakeWH(W, H), radial(W / 2, 900, 1100, ["#6B5A6E", "#2A2430"]))
    shake = math.sin(x.lt * 40) * 10 * max(0, 1 - x.lt / 1.2)
    c.save()
    c.translate(shake, 0)
    c.drawCircle(540, 760, 80, paint(INK, stroke=14))
    for j, ang in enumerate((-30, 0, 35)):
        c.save()
        c.rotate(ang, 540, 840)
        shape(c, box(510, 840, 60, 320, 10), "#D8C38A" if j != 1 else "#BFC4C9")
        c.restore()
    c.restore()
    for j in range(3):
        r = 220 + ((x.lt * 300 + j * 80) % 240)
        c.drawArc(skia.Rect.MakeXYWH(540 - r, 880 - r, 2 * r, 2 * r), -40, 80, False,
                  paint("#FFFFFF", 0.5 * (1 - (r - 220) / 240), stroke=6))


def s_drive(c, x):
    """Inside your car pulling away: the road ahead at dusk, and her, still standing, in the mirror."""
    c.drawRect(skia.Rect.MakeWH(W, H), linear(0, 0, 0, H, ["#2A3550", "#11151F"]))
    c.save()
    c.clipPath(box(80, 160, 920, 900, 60), doAntiAlias=True)
    c.drawRect(skia.Rect.MakeXYWH(80, 160, 920, 900), linear(0, 160, 0, 620, ["#3B3F66", "#E8A77E"]))
    for k in range(9):                                                      # tree line on the horizon
        c.drawPath(oval(100 + k * 120, 610, 80, 40 + (k * 37) % 30), paint("#2A2F3E"))
    c.drawPath(poly((80, 1060), (1000, 1060), (600, 600), (480, 600)), paint("#4E525A"))
    for k in range(6):                                                      # lane dashes rushing at you
        z = ((k / 6 + x.lt * 0.9) % 1.0)
        y0, y1 = lerp(610, 1060, z ** 2), lerp(610, 1060, min(1, (z + 0.06) ** 2))
        c.drawPath(poly((540 - 4 - 20 * z, y0), (540 + 4 + 20 * z, y0), (540 + 6 + 26 * z, y1), (540 - 6 - 26 * z, y1)),
                   paint("#E8E2C8"))
    for k in range(2):                                                      # lamp posts passing
        z = ((k / 2 + x.lt * 0.5) % 1.0)
        px = lerp(640, 1100, z ** 2)
        line(c, px, lerp(610, 1060, z ** 2), px, lerp(560, 200, z ** 2), lw=4 + 12 * z, color="#2A2320")
    c.restore()
    c.drawPath(box(80, 160, 920, 900, 60), paint(INK, stroke=14))
    shape(c, box(300, 100, 480, 150, 30), "#1B1D22")                      # rear-view mirror
    c.save()
    c.clipPath(box(320, 118, 440, 114, 22), doAntiAlias=True)
    c.drawRect(skia.Rect.MakeXYWH(320, 118, 440, 114), linear(0, 118, 0, 232, ["#3B3F66", "#C7835E"]))
    c.drawRect(skia.Rect.MakeXYWH(320, 190, 440, 42), paint("#4E525A"))
    sc = 1.0 / (1 + x.lt * 0.5)                                             # she gets smaller, but she doesn't move
    c.drawPath(oval(560, 200 - 14 * sc, 8 * sc + 2, 26 * sc + 4), paint("#2A2320"))
    c.drawCircle(560, 200 - 46 * sc, 7 * sc + 2, paint("#C9C5BC"))
    c.restore()
    shape(c, box(-20, 1120, W + 40, 820, 0), "#1A1D24")                    # dashboard
    c.drawCircle(540, 1700, 330, paint("#3A3F4A", stroke=40))
    line(c, 210, 1700, 870, 1700, lw=30, color="#3A3F4A")
    k = x.kw("lock", 0.2)
    rrect(c, 760, 1180, 160, 90, 20, paint("#2ECC71", k))
    label(c, "LOCKED", 840, 1238, 30, color="#0D1014", weight=800, a=k)


def s_count(c, x):
    """That night, everything you bought laid out on the kitchen table, and the tally."""
    from store import _item
    bg_kitchen(c, night=0.55)
    c.drawCircle(540, 300, 520, paint("#FFE6A8", 0.18, blur=60))           # one warm lamp
    shape(c, box(30, 1150, 1020, 70, 12), "#8A5A3C")
    kw_, kf = 1.0, 1.0                                                     # everything is already on the table
    for j in range(9):
        _item(c, "jug", None, 110 + (j % 5) * 120 + (j // 5) * 60, 1150 - (j // 5) * 70, 0.62, a=kw_)
    food = [("bag", "#F3F1EC"), ("can", "#C9564A"), ("can", "#5B8DB8"), ("jar", "#B5793E"), ("box", "#E9B949"),
            ("can", "#C9564A")]
    for j, (kind, col) in enumerate(food):
        _item(c, kind, col, 720 + (j % 3) * 110, 1150 - (j // 3) * 60, 0.62, a=kf)
    rrect(c, 140, 260, 800, 260, 30, paint("#0D1014", 0.82 * max(kw_, kf)))
    for j, (name, have, col, w) in enumerate((("WATER", 9, "#8CC4E2", "nine"), ("FOOD", 12, "#E9B949", "twelve"))):
        y = 340 + j * 110
        k = x.kw(w, 0.6)
        label(c, name, 180, y + 10, 42, color="#FFFFFF", weight=800, align="left", a=max(kw_, kf))
        rrect(c, 360, y - 22, 440, 40, 20, paint("#FFFFFF", 0.12 * max(kw_, kf)))
        rrect(c, 360, y - 22, 440 * have / 30 * k, 40, 20, paint(col))
        label(c, f"{round(have * k)}/30", 900, y + 12, 38, color="#FFFFFF", weight=700, align="right", a=k)


def s_you_think(c, x):
    you_bust(c, x, Face(brows="worried", look=(-0.6, -0.2), smile=-0.2), night=0.55)


# ---------------------------------------------------------------- Day 1B


def s_hale_wave(c, x):
    bg_outdoor(c)
    house_front(c, curtains_closed=False)
    dim(c, 0.12, "#F2C99A")
    k = 0.5 + 0.5 * math.sin(x.lt * 6)
    c.save()
    c.rotate(-12 + 22 * k, 900, 1420)
    shape(c, box(850, 760, 120, 680, 56), HALE.shirt)
    shape(c, oval(910, 730, 74, 84), HALE.skin)
    c.restore()
    bust(c, x, HALE, "HALE", Face(smile=0.8), seed=4.4, cx=430)
    # a memory: warm sepia and a soft edge, so it reads as the past, not today
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#C9A46A", 0.38))
    soft_vignette(c, 0.55)


def door(c, open_k=0.0, color="#2F5D4A", inside="#14181F", glow=0.0):
    """A front door that swings inward on its left hinge: open_k 0 closed .. 1 open."""
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#EFE6D2"))
    shape(c, box(150, 90, 780, 1760, 10), "#D9CDB4", lw=8)                 # frame
    c.drawRect(skia.Rect.MakeXYWH(180, 120, 720, 1700), paint(inside))
    if glow:                                                               # the TV flickering inside
        c.drawRect(skia.Rect.MakeXYWH(180, 120, 720, 1700), paint("#6FA8FF", glow))
    w = 720 * (1 - 0.84 * open_k)
    pull = 70 * open_k
    panel = poly((180, 120), (180 + w, 120 + pull), (180 + w, 1820 - pull), (180, 1820))
    shape(c, panel, mix(color, "#000000", 0.25 * open_k), lw=10)
    if open_k < 0.6:
        for r in range(2):
            y0 = 220 + r * 780
            shape(c, poly((180 + 0.11 * w, y0 + pull * 0.2), (180 + 0.89 * w, y0 + pull * 0.6),
                          (180 + 0.89 * w, y0 + 640 - pull * 0.6), (180 + 0.11 * w, y0 + 640 - pull * 0.2)),
                  mix(color, "#000000", 0.12), lw=6)
        c.drawCircle(180 + 0.89 * w, 1000, 26, paint(GOLD))


def s_knock(c, x):
    tw = x.word("knock")
    door(c, 0.0, glow=0.0)
    # three knocks starting on the word "knock": the hand pulls back, then hits
    hit = 0.0
    for i in range(3):
        dt = x.lt - (tw + i * 0.28)
        if -0.12 < dt < 0.16:
            hit = max(hit, 1 - abs(dt) / 0.14)
    out = ease_in_out(clamp((x.lt - (tw + 2 * 0.28 + 0.45)) / 0.45))      # after the third knock, you pull back
    hx, hy = 470 - 30 * hit + 700 * out, 760 + 900 * out
    if out < 1:
        line(c, 1180, 2000, hx + 60, hy + 40, lw=190, color=INK)          # hoodie sleeve, from off screen
        line(c, 1180, 2000, hx + 60, hy + 40, lw=174, color=YOU.top)
        line(c, hx + 150, hy + 120, hx + 95, hy + 50, lw=150, color="#2A2A30")  # ribbed cuff
        c.save()
        c.rotate(-35, hx, hy)
        shape(c, box(hx - 95, hy - 70, 170, 140, 50), YOU.skin, lw=8)        # a fist, knuckles to the door
        for j in range(3):
            line(c, hx - 95 + 10, hy - 36 + j * 36, hx - 40, hy - 36 + j * 36, lw=7)
        shape(c, box(hx - 30, hy + 40, 90, 46, 23), YOU.skin, lw=7)          # thumb
        c.restore()
    if hit > 0.6:
        for j in range(3):
            line(c, 360 - j * 18, 640 + j * 110, 300 - j * 18, 600 + j * 110, lw=8)
    if x.lt > x.word("tv"):                                                # the TV glow under the door
        c.drawRect(skia.Rect.MakeXYWH(180, 1790, 720, 30), paint("#6FA8FF", 0.35 + 0.25 * math.sin(x.t * 12)))
        fl = clamp((x.lt - x.word("tv")) / 0.3) * (0.45 + 0.3 * math.sin(x.t * 11) + 0.15 * math.sin(x.t * 29))
        c.drawRect(skia.Rect.MakeXYWH(888, 120, 26, 1700), paint("#6FA8FF", fl, blur=10))   # light round the door
        c.drawRect(skia.Rect.MakeXYWH(166, 120, 20, 1700), paint("#6FA8FF", fl * 0.6, blur=10))


def s_door_open(c, x):
    door(c, ease_in_out(x.k(0.1, 1.2)), glow=0.10 + 0.06 * math.sin(x.t * 12))


def s_table(c, x):
    bg_kitchen(c)
    dim(c, 0.2)
    shape(c, box(60, 1100, 960, 60, 10), "#8A5A3C")
    shape(c, box(100, 1160, 50, 500), "#6F4A31")
    shape(c, box(930, 1160, 50, 500), "#6F4A31")
    for j, cx in enumerate((300, 780)):
        a = x.k(0.5 + j * 0.5, 0.3)
        shape(c, oval(cx, 1080, 170, 40), "#F3F1EC", a=a)
        shape(c, poly((cx + 110, 960), (cx + 200, 960), (cx + 190, 1080), (cx + 120, 1080)), "#F3F1EC", a=a)


def s_photo(c, x):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#3A2E28"))
    px, py = paper(c, W / 2, 920, 760, 900, rot=-2, color="#E8D9B8")
    rrect(c, px + 50, py + 50, 660, 700, 6, paint("#BFDDE6"))
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(px + 50, py + 50, 660, 700))
    bust_at(c, HALE, Face(smile=0.8), 0, cx=px + 230, head_y=py + 330, s=0.5)
    bust_at(c, MOM.__class__(skin="#EBC7A6", hair="#C9C4BC", hair_style="bun", outfit="cardigan", top="#5B8DB8",
                             top2="#4A7AA2"), Face(smile=0.8), 0, cx=px + 520, head_y=py + 350, s=0.48)
    c.restore()
    label(c, "Walter & June", W / 2, py + 840, 64, color=INK, font=HAND)
    c.restore()
    c.drawPath(poly((px + 600, py - 20), (px + 780, py - 20), (px + 780, py + 160)), paint("#111111"))


def s_hale_kitchen(c, x):
    bg_kitchen(c)
    bust(c, x, HALE, "HALE", Face(smile=0.5, look=(0.7, 0.4)), seed=4.4)
    shape(c, box(-20, 1500, W + 40, 500), "#8A5A3C")
    for j in range(3):
        cx = 280 + j * 260
        shape(c, poly((cx - 60, 1380), (cx + 60, 1380), (cx + 48, 1500), (cx - 48, 1500)), "#F3F1EC",
              a=1.0 if j < 2 else x.k(0.8, 0.4))


def s_you_talk(c, x):
    bg_kitchen(c)
    dim(c, 0.2)
    bust(c, x, YOU, "YOU", Face(brows="worried", smile=0.0), seed=0.3)


def s_hale(c, x):
    bg_kitchen(c)
    bust(c, x, HALE, "HALE", Face(smile=0.5, brows="raised"), seed=4.4)


def s_hale_smile(c, x):
    bg_kitchen(c)
    bust(c, x, HALE, "HALE", Face(smile=0.75, look=(0.9, -0.3), eyes="half"), seed=4.4)
    soft_vignette(c, 0.4)


def fridge_note(c, x, lines, rot, y, shaky=False, a=1.0, cues=None):
    """A sticky note; with cues (one word per line), each line writes itself on as the narrator reads it."""
    px, py = paper(c, W / 2, y, 760, 120 + 92 * len(lines), rot=rot, color=mix("#FFF6B8", "#FFFFFF", 1 - a))
    for j, ln in enumerate(lines):
        dx = math.sin(j * 7.3 + x.t * (8 if shaky else 0)) * (3 if shaky else 0)
        k = 1.0 if cues is None else x.kw(cues[j], 0.45, lead=0.15)
        if k <= 0:
            continue
        c.save()
        c.clipRect(skia.Rect.MakeXYWH(px, py + 110 + j * 92 - 80, 60 + 700 * k, 120))
        label(c, ln, px + 50 + dx, py + 110 + j * 92, 70 if not shaky else 66, color=INK if not shaky else "#3A2A6A",
              font=HAND, align="left", a=a)
        c.restore()
    c.restore()


def s_fridge(c, x):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#E9EEF0"))
    line(c, 0, 1500, W, 1500, lw=8, color="#B9C2C6")
    fridge_note(c, x, ["My name is Walter.", "I live here.", "Don't open the door", "at night."], -2, 700,
                cues=None if x.seg_is("fridge2") else ["name", "live", "open", "night"])


def s_fridge2(c, x):
    s_fridge(c, x)
    dim(c, 0.25)
    fridge_note(c, x, ["They know my", "voice now."], 4, 1130, shaky=True, a=max(0.01, x.kw("under", 0.4)),
                cues=["know", "voice"])


def s_ticket(c, x):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#8A5A3C"))
    px, py = paper(c, W / 2, 800, 860, 460, rot=-3, color="#F3EEDD")
    rrect(c, px, py, 860, 110, 8, paint("#2F5D4A"))
    label(c, "INTERCITY BUS", px + 40, py + 75, 46, color="#FFFFFF", weight=800, align="left")
    label(c, "HOLLOW CREEK  →  BROOKVALE", W / 2, py + 230, 46, color=INK, weight=800)
    label(c, "ONE WAY · SEAT 14", W / 2, py + 300, 36, color="#7A6A5A", weight=700)
    for k in range(10):
        line(c, px + 640, py + 130 + k * 32, px + 640, py + 146 + k * 32, lw=4, color="#7A6A5A")
    c.restore()
    a = x.kw("nineteen", 0.3, lead=0.05)
    rrect(c, 290, 1130, 500, 110, 55, paint("#C0392B", a))
    label(c, "19 DAYS AGO", W / 2, 1205, 54, color="#FFFFFF", weight=800, a=a)


def s_you_think_hale(c, x):
    """Still in Hale's kitchen, daytime, holding the ticket."""
    bg_kitchen(c)
    dim(c, 0.12)
    bust(c, x, YOU, "YOU", Face(brows="worried", look=(0.1, 0.7), smile=-0.2), seed=0.3)


def s_behind_you(c, x):
    """The audience sees it before you do: Hale, perfectly still, behind your shoulder."""
    bg_kitchen(c, night=0.25)
    turn = x.kw("listening", 1.2)                                   # slowly, his head turns toward you
    c.save()
    c.rotate(8 * turn, 290, 900)
    bust_at(c, HALE, Face(eyes="blank", pale=0.7, look=(0.6 + 0.4 * turn, 0.1 * turn)), x.t, cx=290, head_y=720, s=0.5,
            seed=4.4)
    c.restore()
    for j in range(3):
        r = 170 + ((x.lt * 120 + j * 70) % 220)
        c.drawCircle(290, 720, r, paint("#8FB3D9", 0.35 * (1 - (r - 170) / 220), stroke=4))
    dim(c, 0.18, "#0B1226")
    draw_bust(c, YOU, Face(brows="worried", look=(0.6, 0.6), blink=blink_at(x.t, 0.3)), x.t, cx=760, cy=905, s=1.0,
              seed=0.3)
    soft_vignette(c, 0.5)


def s_hale_still(c, x):
    bg_kitchen(c, night=0.5)
    bust(c, x, HALE, "HALE", Face(smile=0.0, eyes="blank", pale=0.7, look=(0, 0)), seed=4.4)
    dim(c, 0.35, "#0B1226")
    for j in range(3):
        r = 320 + ((x.lt * 140 + j * 110) % 330)
        c.drawCircle(W / 2, 900, r, paint("#8FB3D9", 0.35 * (1 - (r - 320) / 330), stroke=5))
    soft_vignette(c, 0.6)


def s_door_close(c, x):
    k = ease_in_out(x.k(0.2, x.dur * 0.8))
    door(c, 1 - k, glow=0.08)
    if k < 0.85:                                                           # he watches you go
        c.drawPath(oval(560, 820, 70, 90), paint("#C9C5BC", 0.7 * (1 - k)))
        for sgn in (-1, 1):
            c.drawCircle(560 + sgn * 24, 810, 7, paint("#111111", 1 - k))


def s_night_clock(c, x):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#07090E"))
    shape(c, box(190, 760, 700, 400, 40), "#14171E")
    on = 0.85 + 0.15 * math.sin(x.t * 2)
    label(c, "2:00", W / 2 - 40, 1040, 230, color="#E5483E", weight=800, a=on)
    label(c, "AM", 820, 1040, 60, color="#E5483E", weight=800, a=on)
    c.drawRect(skia.Rect.MakeWH(W, H), radial(W / 2, 960, 600, ["#E5483E", "#E5483E"], [0.08, 0.0]))


def s_night_door(c, x):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#0E121B"))
    shape(c, box(180, 120, 720, 1700, 10), "#1C2A2A", lw=10, ink="#05070A")
    c.drawCircle(820, 1000, 26, paint("#5A5440"))
    c.drawRect(skia.Rect.MakeXYWH(190, 1805, 700, 14), paint("#9DB4D6", 0.55))
    for fx in (430, 610):                                              # feet in the light under the door
        c.drawRect(skia.Rect.MakeXYWH(fx, 1805, 70, 14), paint("#05070A"))
    if (x.lt % 1.4) < 0.3:
        for j in range(3):
            line(c, 150, 760 + j * 60, 90, 740 + j * 60, lw=7, color="#9DB4D6")


def s_you_scared(c, x):
    bg_living(c, night=1.0)
    bust(c, x, YOU, "YOU", Face(eyes="wide", brows="scared", pale=0.8, mouth=0.25), seed=0.3)
    soft_vignette(c, 0.65)


SHOTS = {
    "news": (s_news, "ANCHOR"), "news_lost": (s_news_lost, None), "you_couch": (s_you_couch, None),
    "alert": (s_alert, None), "map": (s_map, None), "halden": (s_halden, None), "report": (s_report, None),
    "stage1": (s_stage1, None), "stage2": (s_stage2, None), "stage3": (s_stage3, None),
    "call_mom": (s_call_mom, None), "mom": (s_mom, "MOM"), "you_phone": (s_you_phone, None),
    "calendar": (s_calendar, None), "calendar29": (s_calendar29, None), "hale_house": (s_hale_house, None),
    "store": (s_store, None), "cart_bad": (s_cart_bad, None), "list": (s_list, None), "water": (s_water, None),
    "food": (s_food, None), "kit": (s_kit, None), "cash": (s_cash, None), "aisle_tom": (s_aisle_tom, None),
    "tom": (s_tom, "TOM"), "nametag": (s_nametag, None), "you_walk": (s_you_walk, None),
    "parking": (s_parking, None), "keys": (s_keys, None), "parking_turn": (s_parking_turn, None),
    "drive": (s_drive, None), "count": (s_count, None), "you_think": (s_you_think, None),
    "hale_wave": (s_hale_wave, None), "knock": (s_knock, None), "door_open": (s_door_open, None),
    "table": (s_table, None), "photo": (s_photo, None), "hale_kitchen": (s_hale_kitchen, None),
    "you_talk": (s_you_talk, "YOU"), "hale": (s_hale, "HALE"), "hale_smile": (s_hale_smile, None),
    "fridge": (s_fridge, None), "fridge2": (s_fridge2, None), "ticket": (s_ticket, None),
    "hale_still": (s_hale_still, None), "you_think_hale": (s_you_think_hale, None), "behind_you": (s_behind_you, None), "door_close": (s_door_close, None), "night_clock": (s_night_clock, None),
    "night_door": (s_night_door, None), "you_scared": (s_you_scared, None),
}


# ---------------------------------------------------------------- what render.py reads from this series

import store  # noqa: E402  (the Day 1A supermarket shots)

SHOTS = {k: v[0] if isinstance(v, tuple) else v for k, v in SHOTS.items()}
SHOTS.update(store.SHOTS)

AMBIENCE = {**{k: "store" for k in ("store", "you_cart", "water_aisle", "food_grab", "walk_out", "aisle_tom", "tom",
                                    "cart_bad", "food_bad", "kit_bad", "kit", "cash", "nametag")},
            **{k: "tv" for k in ("knock", "door_open", "table")},
            "water": "tap",
            **{k: "wind" for k in ("parking", "parking_turn", "keys", "hale_house", "hale_wave")}}
WALKING = {"you_cart", "water_aisle", "food_grab", "walk_out"}
QUIET = {"night_clock", "night_door", "you_scared", "behind_you", "hale_still"}
SCARE = {"parking_turn", "you_scared", "night_door", "hale_still", "news_lost"}
LINGER = {"cart_bad", "food_bad", "kit_bad"}
CLOSE_Z = {"count": 1.1, "halden": 1.12, "report": 1.15, "list": 1.2, "food": 1.12}
CUES = {"you_couch": [(0.5, "alert", 0.35)], "alert": [(0.0, "alert_short", 0.25)], "call_mom": [(0.0, "ring", 0.6)],
        "keys": [(0.0, "jingle", 0.8)], "parking_turn": [(0.15, "drop", 0.6)], "night_clock": [(0.0, "tick", 0.5)],
        "night_door": [(0.0, "knocks_slow", 1.0)], "news_lost": [(0.0, "rumble", 0.5)],
        "hale_still": [(0.0, "rumble", 0.5)], "door_open": [(0.1, "creak", 0.5)],
        "door_close": [(0.3, "creak_short", 0.4), (1.4, "thud", 0.6)], "endcard": [(0.0, "impact", 0.35)]}
WORD_SFX = dict(store.WORD_SFX, knock=[("knock", "knocks")], drive=[("lock", "click")])
