"""Survival Odds, episode 1: your car goes into a lake.

Every scene, caption and HUD change is anchored to a word in the narration
(words.json, from Whisper word timestamps), so re-recording the voice
re-times the whole video.
"""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent
sys.path.insert(0, str(EP.parents[2] / "scripts"))   # the skill's engine.py and sfx.py
from engine import *  # noqa: E402,F403  (engine also defines HERE, so the episode uses EP)

WORDS = [Word(**w) for w in json.loads((EP / "words.json").read_text())]
VOICE_END = WORDS[-1].end
END_CARD = 2.2
DURATION = VOICE_END + 0.6 + END_CARD


def norm(s: str) -> str:
    return "".join(ch for ch in s.lower() if ch.isalnum() or ch == "'").strip("'")


def cue(word: str, n: int = 1, after: float = -1.0) -> float:
    """Start time of the n-th occurrence of `word` after time `after`."""
    k = 0
    for w in WORDS:
        if w.start > after and norm(w.text) == word:
            k += 1
            if k == n:
                return w.start
    raise KeyError(f"cue word not found: {word} #{n} after {after}")


def cue_end(word: str, n: int = 1, after: float = -1.0) -> float:
    k = 0
    for w in WORDS:
        if w.start > after and norm(w.text) == word:
            k += 1
            if k == n:
                return w.end
    raise KeyError(word)


# ------------------------------------------------------------ timeline

T = {}
T["crash"] = 0.0
T["sink"] = cue("you", 1)                    # "You have about sixty seconds" ("Your" does not count)
T["sixty"] = cue("sixty")
T["phone"] = cue("most")
T["help"] = cue("help")
T["calling"] = cue("but", 1)
T["underwater"] = cue("underwater")
T["door"] = cue("so", 1)
T["wont"] = cue("won't")
T["pressure"] = cue("lake", 2)
T["weight"] = cue("weight")
T["myth"] = cue("some")
T["fill"] = cue("fill")
T["itwill"] = cue("it", 1, after=T["fill"])
T["breath"] = cue("breath")
T["dark"] = cue("dark")
T["works"] = cue("here's")
T["seatbelt"] = cue("seatbelt") if any(norm(w.text) == "seatbelt" for w in WORDS) else cue("seat")
T["window"] = cue("window", 1)
T["stuck"] = cue("if", 1, after=T["window"])
T["break"] = cue("break")
T["hard"] = cue("hard")
T["never"] = cue("never")
T["shatter"] = cue("shatter")
T["kids"] = cue("kids") if any(norm(w.text) == "kids" for w in WORDS) else cue("kid's")
T["thenyou"] = cue("then", 1, after=T["kids"])
T["light"] = cue("light")
T["surface"] = cue("whole")
T["people"] = cue("people", 1, after=T["surface"])   # not "Most people grab"
T["endcard"] = VOICE_END + 0.6

SCENES = [  # (start key, function name)
    ("crash", "s_bridge"), ("sink", "s_sinking"), ("phone", "s_call"), ("calling", "s_phone"),
    ("door", "s_door"), ("pressure", "s_pressure"), ("myth", "s_myth"), ("works", "s_title"),
    ("seatbelt", "s_seatbelt"), ("window", "s_window"), ("stuck", "s_break"), ("never", "s_windshield"),
    ("kids", "s_escape"), ("surface", "s_surface"), ("people", "s_phone_sinking"), ("endcard", "s_end"),
]

ODDS = [  # (time, value)
    (0.35, 50), (T["help"], 20), (T["weight"], 10), (T["dark"], 5), (T["seatbelt"], 30),
    (T["window"] + 0.4, 60), (T["shatter"], 75), (T["light"], 90),
]
TIMER_STOP = T["surface"]

HOT = {  # caption words to colour: word -> colour
    "sixty": "#F5C518", "seconds": "#F5C518", "underwater": "#E8463C", "door": "#F5C518",
    "won't": "#E8463C", "move": "#E8463C", "car": "#F5C518", "wait": "#F5C518", "minute": "#E8463C",
    "dark": "#E8463C", "actually": "#F5C518", "seatbelt": "#5BD46A", "window": "#5BD46A",
    "corner": "#5BD46A", "never": "#E8463C", "windshield": "#E8463C", "shatter": "#E8463C",
    "kids": "#5BD46A", "light": "#5BD46A", "phone": "#E8463C", "lake": "#F5C518", "help": "#F5C518",
    "breath": "#E8463C", "break": "#5BD46A", "hard": "#5BD46A", "first": "#5BD46A",
}


WEAK = {"a", "an", "the", "of", "to", "into", "is", "with", "under", "your", "and", "but", "on", "in",
        "by", "that", "you", "it", "for", "so", "off", "about"}


def build_captions() -> list[Caption]:
    caps, cur = [], []
    for i, w in enumerate(WORDS):
        cur.append(w)
        nxt = WORDS[i + 1] if i + 1 < len(WORDS) else None
        punct = w.text.rstrip()[-1:] in ".,?!"
        gap = nxt is not None and nxt.start - w.end > 0.25
        full = len(cur) == 3 or (len(cur) == 2 and len(w.text) > 8)
        if full and not punct and not gap and nxt is not None and norm(w.text) in WEAK and len(cur) > 1:
            cur.pop()                                   # carry the weak word into the next chunk
            hot = {j for j, x in enumerate(cur) if norm(x.text) in HOT}
            caps.append(Caption(cur, hot, HOT[norm(cur[min(hot)].text)] if hot else "#F5C518"))
            cur = [w]
            continue
        if full or punct or gap or nxt is None:
            hot = {j for j, x in enumerate(cur) if norm(x.text) in HOT}
            color = HOT[norm(cur[min(hot)].text)] if hot else "#F5C518"
            caps.append(Caption(cur, hot, color))
            cur = []
    return caps


CAPTIONS = build_captions()


# ------------------------------------------------------------ props

SKY = ["#6EC6F0", "#BDE8FA"]
WATER_TOP, WATER_DEEP = "#1F9BB5", "#0B3550"
CAR, CAR_DARK = "#E5533D", "#B93A28"


def car_side(c, x, y, s=1.0, angle=0.0, window_open=False, tint=0.0):
    """Side view sedan centred on (x, y), facing right."""
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    c.scale(s, s)
    body = skia.Path()
    body.moveTo(-260, 40)
    body.lineTo(-262, -10)
    body.quadTo(-258, -40, -220, -46)
    body.lineTo(-150, -52)
    body.quadTo(-110, -118, -40, -122)
    body.lineTo(70, -122)
    body.quadTo(120, -118, 160, -60)
    body.lineTo(235, -48)
    body.quadTo(266, -40, 266, -8)
    body.lineTo(264, 40)
    body.close()
    c.drawPath(body, paint(mix(CAR, WATER_DEEP, tint)))
    rrect(c, -262, 10, 528, 34, 14, paint(mix(CAR_DARK, WATER_DEEP, tint)))
    glass = mix("#BFE6F5", WATER_TOP, tint)
    win = skia.Path()
    win.moveTo(-128, -56)
    win.quadTo(-96, -108, -40, -110)
    win.lineTo(-4, -110)
    win.lineTo(-4, -56)
    win.close()
    c.drawPath(win, paint(glass))
    win2 = skia.Path()
    win2.moveTo(10, -110)
    win2.lineTo(64, -110)
    win2.quadTo(108, -106, 140, -58)
    win2.lineTo(10, -56)
    win2.close()
    c.drawPath(win2, paint("#0B2236" if window_open else glass, 0.9 if window_open else 1.0))
    c.drawLine(2, -116, 2, 34, paint(mix(CAR_DARK, WATER_DEEP, tint), stroke=6))
    rrect(c, 40, -34, 34, 9, 4, paint("#2A2A30"))                     # door handle
    rrect(c, -90, -34, 34, 9, 4, paint("#2A2A30"))
    c.drawOval(skia.Rect.MakeXYWH(236, -34, 26, 18), paint("#FFF4C2"))  # headlight
    for wx in (-160, 160):
        c.drawCircle(wx, 44, 50, paint("#1E1E24"))
        c.drawCircle(wx, 44, 24, paint("#9AA3AD"))
    c.restore()


def bubbles(c, t, seed, n, x0, x1, y0, y1, size=14, speed=160, alpha=0.6):
    rnd = random.Random(seed)
    for i in range(n):
        bx = rnd.uniform(x0, x1)
        ph = rnd.uniform(0, 1)
        r = rnd.uniform(0.4, 1.0) * size
        span = y1 - y0
        by = y1 - ((t * speed * rnd.uniform(0.7, 1.3) + ph * span) % span)
        bx += math.sin(t * 3 + i) * 10
        c.drawCircle(bx, by, r, paint("#E8FBFF", alpha * 0.25))
        c.drawCircle(bx, by, r, paint("#E8FBFF", alpha, stroke=3))


def underwater_bg(c, t, dark=0.0):
    c.drawRect(skia.Rect.MakeWH(W, H), linear(0, 0, 0, H, [mix(WATER_TOP, "#000000", dark), mix(WATER_DEEP, "#000000", dark)]))
    for i in range(5):                                     # light rays
        x = 120 + i * 220 + math.sin(t * 0.6 + i) * 40
        p = skia.Path()
        p.moveTo(x - 40, 0)
        p.lineTo(x + 40, 0)
        p.lineTo(x + 160, H * 0.8)
        p.lineTo(x - 20, H * 0.8)
        p.close()
        c.drawPath(p, linear(0, 0, 0, H * 0.8, ["#FFFFFF", "#FFFFFF"], alpha=0.0) if False else
                   paint("#FFFFFF", 0.05 * (1 - dark)))
    rnd = random.Random(3)
    for i in range(60):                                    # floating specks
        px = (rnd.uniform(0, W) + t * 8) % W
        py = (rnd.uniform(0, H) - t * 12) % H
        c.drawCircle(px, py, rnd.uniform(2, 5), paint("#D9F6FF", 0.25 * (1 - dark)))


def interior(c, t, level: float, kid_pose: Pose | None = None, you_pose: Pose | None = None,
             outside_water=True, dark=0.0):
    """Looking at the driver through the windshield. level: water line 0 (none) .. 1 (roof)."""
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#2B3440"))
    # side windows with lake outside
    for x in (40, W - 300):
        rrect(c, x, 360, 260, 520, 40, paint(WATER_TOP if outside_water else SKY[1]))
        bubbles(c, t, int(x), 6, x + 20, x + 240, 380, 860, size=10, speed=90)
        rrect(c, x, 360, 260, 520, 40, paint("#1A2129", stroke=16))
    # back seat + kid
    rrect(c, 160, 600, 860, 440, 60, paint("#4A5463"))
    if kid_pose is not None:                                   # kid in the back, beside the headrest
        draw_person(c, W / 2 + 290, 1090, 0.62, kid_pose, KID, legs=False)
    # driver seat
    rrect(c, 330, 860, 420, 640, 90, paint("#5A6576"))
    rrect(c, 410, 690, 260, 150, 50, paint("#5A6576"))       # headrest, behind the head
    draw_person(c, W / 2, 1270, 1.15, you_pose or Pose(face="worried"), YOU, legs=False)
    # dashboard + wheel
    c.drawRect(skia.Rect.MakeXYWH(0, 1440, W, 480), paint("#1E252E"))
    rrect(c, -40, 1400, W + 80, 90, 40, paint("#2B333D"))
    c.drawCircle(W / 2, 1520, 170, paint("#15191F", stroke=34))
    capsule(c, W / 2 - 150, 1520, W / 2 + 150, 1520, 30, paint("#15191F"))
    # water inside the car
    if level > 0:
        wy = lerp(1900, 280, level)
        p = skia.Path()
        p.moveTo(0, wy)
        for i in range(0, W + 40, 40):
            p.lineTo(i, wy + math.sin(i / 70 + t * 4) * 12)
        p.lineTo(W, H)
        p.lineTo(0, H)
        p.close()
        c.drawPath(p, paint("#2AA7C9", 0.45))
        c.drawPath(p, paint("#BDF3FF", 0.6, stroke=6))
    if dark:
        c.drawRect(skia.Rect.MakeWH(W, H), paint("#020814", dark))


def phone_ui(c, cx, cy, s, t, label="CALLING 911", dots=True, glow=1.0):
    c.save()
    c.translate(cx, cy)
    c.scale(s, s)
    c.drawRect(skia.Rect.MakeXYWH(-330, -560, 660, 1120), paint("#7FE7FF", 0.12 * glow, blur=60))
    rrect(c, -230, -460, 460, 920, 70, paint("#111318"))
    rrect(c, -205, -430, 410, 860, 52, linear(0, -430, 0, 430, ["#1F3A5C", "#0D1626"]))
    c.drawCircle(0, -170, 90, paint("#2E4D73"))
    draw_person(c, 0, -40, 0.26, Pose(face="neutral"), Look(top="#2E6FD8", top_shade="#2459AE"), legs=False)
    text(c, label, 0, 20, 64, "#FFFFFF", align="center")
    if dots:
        n = int(t * 3) % 4
        text(c, "." * n, 0, 90, 64, "#9FB0C8", align="center")
    c.drawCircle(0, 300, 62, paint("#E8463C"))
    capsule(c, -28, 300, 28, 300, 18, paint("#FFFFFF"))
    c.restore()


# ------------------------------------------------------------ scenes

def s_bridge(c, t, lt, dur):
    c.drawRect(skia.Rect.MakeWH(W, H), linear(0, 0, 0, 1000, SKY))
    c.drawRect(skia.Rect.MakeXYWH(0, 1000, W, 920), linear(0, 1000, 0, H, [WATER_TOP, WATER_DEEP]))
    for i in range(6):                                                  # lake ripples
        y = 1060 + i * 90
        c.drawLine(80 + (i * 137) % 400, y, 300 + (i * 137) % 400, y, paint("#FFFFFF", 0.25, stroke=6))
    c.drawRect(skia.Rect.MakeXYWH(0, 780, W, 60), paint("#8C96A3"))  # bridge deck
    for px in range(0, W, 220):
        c.drawRect(skia.Rect.MakeXYWH(px + 60, 840, 50, 160), paint("#6F7A88"))
    brk = 0.9                                                           # railing breaks here
    for i in range(12):
        x = i * 95
        if lt > brk and 520 < x < 760:
            continue
        c.drawRect(skia.Rect.MakeXYWH(x, 700, 14, 80), paint("#C9D0D8"))
    c.drawRect(skia.Rect.MakeXYWH(0, 700, 520, 14, ), paint("#C9D0D8"))
    c.drawRect(skia.Rect.MakeXYWH(760, 700, W - 760, 14), paint("#C9D0D8"))
    if lt <= brk:
        c.drawRect(skia.Rect.MakeXYWH(520, 700, 240, 14), paint("#C9D0D8"))
    # car: drive in, burst through, fall, splash
    splash_t = cue("lake") - 0.05
    if lt < brk:
        k = lt / brk
        car_side(c, lerp(-300, 560, ease_in_out(k) ** 0.8), 690, 0.8, 0)
    else:
        k = clamp((lt - brk) / max(0.2, splash_t - brk))
        x = lerp(560, 720, k)
        y = lerp(690, 1180, k ** 2)
        if k < 1:
            car_side(c, x, y, 0.8, lerp(0, 55, k))
        else:
            car_side(c, 720, lerp(1180, 1330, prog(lt, splash_t, 1.2)), 0.8, 60, tint=0.5)
    sp = prog(lt, splash_t, 0.9)
    if 0 < sp < 1:                                                       # splash
        rnd = random.Random(7)
        for i in range(26):
            a = rnd.uniform(-2.6, -0.5)
            v = rnd.uniform(500, 1100)
            px = 720 + math.cos(a) * v * sp
            py = 1060 + math.sin(a) * v * sp + 1600 * sp * sp
            c.drawCircle(px, py, rnd.uniform(10, 26) * (1 - sp * 0.6), paint("#E8FBFF", 0.9 * (1 - sp)))
    for dx, dy in [(0, 0)]:
        pass


def s_sinking(c, t, lt, dur):
    underwater_bg(c, t)
    y = lerp(500, 1150, ease_out(prog(lt, 0, dur + 1)))
    car_side(c, W / 2, y, 1.25, 38 + math.sin(t * 1.5) * 2, tint=0.35)
    bubbles(c, t, 11, 22, 360, 760, 0, y, size=18, speed=260)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 90), paint("#BDF3FF", 0.35))  # surface line
    pill(c, W / 2, 560 if y > 900 else 1650, "SINKING NOSE FIRST", "#F5C518", appear=prog(lt, 0.5, 0.3))


def s_call(c, t, lt, dur):
    level = lerp(0.05, 0.12, prog(lt, 0, dur))
    ring = lt > 0.4
    you = Pose(arm_r=150 if ring else 20, face="worried", look=(0.6, -0.2))
    if lt > T["help"] - T["phone"]:
        you.face = "scared"
    interior(c, t, level, kid_pose=Pose(face="scared", arm_l=40, arm_r=40), you_pose=you)
    if ring:                                                       # phone at ear
        c.save()
        c.translate(W / 2 + 140, 900)                              # in the raised right hand
        c.rotate(-15)
        rrect(c, -26, -60, 52, 110, 12, paint("#111318"))
        rrect(c, -20, -52, 40, 94, 8, paint("#7FE7FF", 0.8))
        c.restore()
    pill(c, W / 2, 330, "CALLING FOR HELP", "#E8463C", appear=prog(lt, 0.5, 0.3))


def s_phone(c, t, lt, dur):
    underwater_bg(c, t, dark=0.3)
    phone_ui(c, W / 2, 900, 1.0 + 0.05 * prog(lt, 0, dur), t)
    rise = prog(t, T["underwater"] - 0.6, 1.2)
    wy = lerp(H + 40, 520, ease_in_out(rise))
    p = skia.Path()
    p.moveTo(0, wy)
    for i in range(0, W + 40, 40):
        p.lineTo(i, wy + math.sin(i / 60 + t * 5) * 14)
    p.lineTo(W, H)
    p.lineTo(0, H)
    p.close()
    c.drawPath(p, paint("#2AA7C9", 0.55))
    c.drawPath(p, paint("#BDF3FF", 0.7, stroke=7))
    if rise > 0:
        bubbles(c, t, 5, 18, 100, 980, wy, H, size=16, speed=220)


def s_door(c, t, lt, dur):
    push = lt > 0.1
    jig = math.sin(t * 40) * 10 if push and lt < (T["wont"] - T["door"]) + 0.6 else 0
    you = Pose(arm_l=95, arm_r=60, tilt=-8 + jig * 0.2, face="determined" if t < T["wont"] else "scared",
               look=(-0.8, 0))
    interior(c, t, lerp(0.14, 0.2, prog(lt, 0, dur)), kid_pose=Pose(face="scared"), you_pose=you)
    rrect(c, 30 + jig, 360, 280, 540, 40, paint("#E8463C", 0.0 if not push else 0.0))
    c.drawLine(60 + jig, 900, 280 + jig, 900, paint("#C9D0D8", stroke=14))      # door edge/handle
    if t > T["wont"]:
        pill(c, W / 2, 330, "WON'T BUDGE", "#E8463C", appear=prog(t, T["wont"], 0.3))


def s_pressure(c, t, lt, dur):
    c.drawRect(skia.Rect.MakeWH(W, H), linear(0, 0, 0, H, [WATER_TOP, WATER_DEEP]))
    # cutaway of the door seen from the front: water on the left pushing on it
    rrect(c, 500, 420, 260, 900, 40, paint("#C9D0D8"))
    rrect(c, 525, 470, 210, 330, 24, paint("#BFE6F5"))
    rrect(c, 560, 880, 120, 26, 10, paint("#2A2A30"))
    c.drawRect(skia.Rect.MakeXYWH(760, 0, W - 760, H), paint("#2B3440"))         # inside the car, dry
    draw_person(c, 900, 1330, 0.6, Pose(arm_l=95, arm_r=30, face="scared", look=(-0.8, 0)), YOU)
    pulse = 0.5 + 0.5 * math.sin(t * 9)
    for i in range(6):                                                          # pressure arrows
        y = 520 + i * 140
        x0 = lerp(60, 160, pulse) + (i % 2) * 40
        capsule(c, x0, y, 440, y, 28, paint("#FFFFFF", 0.85))
        a = skia.Path()
        a.moveTo(485, y)
        a.lineTo(435, y - 40)
        a.lineTo(435, y + 40)
        a.close()
        c.drawPath(a, paint("#FFFFFF", 0.85))
    w = prog(t, T["weight"] - 0.1, 0.4)                                         # car-shaped weight slams
    if w > 0:
        c.save()
        c.translate(250, lerp(-200, 420, back_out(w)))           # lands on top of the arrows
        car_side(c, 0, 0, 0.55, 0)
        c.restore()
        pill(c, W / 2, 330, "WEIGHT OF A SMALL CAR", "#F5C518", appear=w)


def s_myth(c, t, lt, dur):
    fill = ease_in_out(prog(t, T["fill"] - 0.3, max(0.6, T["itwill"] - T["fill"])))
    holding = t > T["itwill"]
    you = Pose(face="calm" if holding else "worried", hold_breath=holding, arm_l=20, arm_r=20, look=(0, -0.4))
    dark = 0.55 * prog(t, T["dark"] - 0.3, 0.6)
    interior(c, t, lerp(0.22, 1.0, fill), kid_pose=Pose(face="calm", hold_breath=holding), you_pose=you, dark=dark)
    if holding:
        air = 1 - prog(t, T["itwill"], max(1.0, T["works"] - T["itwill"]))
        hud_box(c, W / 2 - 230, 1500, 460, 170, "AIR LEFT", f"{int(air * 100)}%", odds_color(air * 100),
                bar=air, bar_color=odds_color(air * 100))
    pill(c, W / 2, 330, "MYTH: WAIT FOR IT TO FILL", "#F5C518", appear=prog(lt, 0.1, 0.3))


def s_title(c, t, lt, dur):
    c.drawRect(skia.Rect.MakeWH(W, H), linear(0, 0, 0, H, ["#0E1A2B", "#050A12"]))
    a = prog(lt, 0.05, 0.25)
    b = prog(lt, 0.35, 0.25)
    c.save()
    c.translate(W / 2, 880)
    c.scale(lerp(1.4, 1, ease_out(a)), lerp(1.4, 1, ease_out(a)))
    text(c, "HERE'S WHAT", 0, 0, 130, "#FFFFFF", align="center", outline=14, shadow=True, alpha=a)
    c.restore()
    c.save()
    c.translate(W / 2, 1070)
    c.scale(lerp(1.5, 1, back_out(b)), lerp(1.5, 1, back_out(b)))
    text(c, "ACTUALLY WORKS", 0, 0, 150, "#F5C518", align="center", outline=16, shadow=True, alpha=b)
    c.restore()


def step_tag(c, t, start, n, label):
    pill(c, W / 2, 330, f"STEP {n} · {label}", "#5BD46A", appear=prog(t, start, 0.3))


def s_seatbelt(c, t, lt, dur):
    c.drawRect(skia.Rect.MakeWH(W, H), linear(0, 0, 0, H, ["#3A4554", "#1E252E"]))
    click = prog(lt, 0.25, 0.15)
    c.save()
    c.translate(W / 2, 1000)
    c.rotate(-12)
    rrect(c, -150, -120, 300, 240, 50, paint("#1B1F26"))                        # buckle
    rrect(c, -70, -150 + click * 14, 140, 60, 18, paint("#E8463C"))              # red button pressed
    tongue_y = lerp(-140, -420, ease_out(prog(lt, 0.35, 0.3)))
    rrect(c, -60, tongue_y - 160, 120, 190, 14, paint("#C9D0D8"))                 # metal tongue
    c.drawRect(skia.Rect.MakeXYWH(-90, tongue_y - 700, 180, 560), paint("#2C3440"))  # belt strap
    c.restore()
    if click > 0:
        text(c, "CLICK", W / 2 + 260, 830, 90, "#F5C518", outline=12, shadow=True, alpha=1 - prog(lt, 0.6, 0.4))
    step_tag(c, t, T["seatbelt"], 1, "SEATBELT OFF")


def s_window(c, t, lt, dur):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#2B3440"))
    # window frame with lake outside, glass sliding down
    rrect(c, 140, 260, 800, 900, 60, paint(WATER_TOP))
    underwater_clip = skia.Path()
    underwater_clip.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(140, 260, 800, 900), 60, 60))
    c.save()
    c.clipPath(underwater_clip, doAntiAlias=True)
    bubbles(c, t, 9, 14, 160, 920, 260, 1160, size=14, speed=120)
    down = ease_in_out(prog(lt, 0.45, 1.2))
    rrect(c, 150, 270 + down * 880, 780, 880, 50, paint("#BFE6F5", 0.75))
    c.drawLine(220, 330 + down * 880, 420, 330 + down * 880, paint("#FFFFFF", 0.6, stroke=10))
    c.restore()
    rrect(c, 140, 260, 800, 900, 60, paint("#1A2129", stroke=26))
    # door panel + switch + finger
    rrect(c, 60, 1220, 960, 600, 60, paint("#3A4554"))
    rrect(c, 380, 1360, 320, 160, 40, paint("#1B1F26"))
    press = prog(lt, 0.25, 0.15)
    rrect(c, 430, 1390 + press * 14, 220, 90, 26, paint("#5A6576"))
    capsule(c, 540, 1900, 560, 1480 + press * 14, 90, paint(YOU.skin))
    c.drawCircle(560, 1470 + press * 14, 45, paint(YOU.skin))
    step_tag(c, t, T["window"], 2, "WINDOW DOWN")
    if t > T["window"] + 0.9:
        pill(c, W / 2, 1640, "WHILE THE ELECTRICS WORK", "#F5C518", appear=prog(t, T["window"] + 0.9, 0.3))


def s_break(c, t, lt, dur):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#2B3440"))
    rrect(c, 140, 300, 800, 900, 60, paint(WATER_TOP))
    hit = T["hard"] - 0.15
    shattered = t > hit + 0.25
    if not shattered:
        rrect(c, 150, 310, 780, 880, 50, paint("#BFE6F5", 0.75))
    cx, cy = 850, 1100                                                           # bottom-right corner
    if t > T["break"]:
        rnd = random.Random(4)
        n = int(lerp(3, 16, prog(t, T["break"], max(0.3, hit - T["break"]))))
        for i in range(n):
            a = rnd.uniform(math.pi * 0.9, math.pi * 1.6)
            ln = rnd.uniform(200, 700)
            c.drawLine(cx, cy, cx + math.cos(a) * ln, cy + math.sin(a) * ln, paint("#FFFFFF", 0.9, stroke=5))
    if shattered:
        k = prog(t, hit + 0.25, 1.0)
        rnd = random.Random(8)
        for i in range(60):
            gx, gy = rnd.uniform(160, 920), rnd.uniform(320, 1180)
            c.drawRect(skia.Rect.MakeXYWH(gx + rnd.uniform(-80, 80) * k, gy + 900 * k * k, 26, 22),
                       paint("#DFF6FF", 0.8 * (1 - k)))
        bubbles(c, t, 12, 20, 160, 920, 300, 1200, size=16, speed=240)
    rrect(c, 140, 300, 800, 900, 60, paint("#1A2129", stroke=26))
    # window breaker swings twice: once at "break it" (cracks), once at "hard" (shatters)
    def swing(at):
        k = prog(t, at - 0.22, 0.22)          # in
        back = prog(t, at + 0.05, 0.3)        # and out again
        return ease_in_out(k) * (1 - ease_in_out(back))
    sw = max(swing(T["break"]), swing(hit) if not shattered else 0)
    c.save()
    c.translate(lerp(1100, cx + 30, sw), lerp(1500, cy + 40, sw))
    c.rotate(-35)
    rrect(c, -40, 0, 80, 260, 20, paint("#E8463C"))
    rrect(c, -90, -70, 180, 80, 20, paint("#2A2A30"))
    c.restore()
    pill(c, W / 2, 1450, "HIT THE CORNER", "#5BD46A", appear=prog(t, T["break"], 0.3))
    if shattered:
        pill(c, W / 2, 330, "SIDE WINDOW", "#5BD46A", appear=prog(t, hit + 0.25, 0.3))


def s_windshield(c, t, lt, dur):
    c.drawRect(skia.Rect.MakeWH(W, H), linear(0, 0, 0, H, [WATER_TOP, WATER_DEEP]))
    p = skia.Path()
    p.moveTo(150, 1200)
    p.lineTo(260, 560)
    p.quadTo(540, 480, 820, 560)
    p.lineTo(930, 1200)
    p.close()
    c.drawPath(p, paint("#BFE6F5", 0.8))
    c.drawPath(p, paint("#1A2129", stroke=30))
    rnd = random.Random(2)
    if lt > 0.3:                                    # a hit only spider-webs, it stays in one piece
        for i in range(10):
            a = rnd.uniform(0, math.tau)
            c.drawLine(540, 860, 540 + math.cos(a) * 160, 860 + math.sin(a) * 120, paint("#FFFFFF", 0.7, stroke=4))
    x = prog(t, T["never"] + 0.1, 0.25)
    if x > 0:
        s = back_out(x)
        c.save()
        c.translate(540, 870)
        c.scale(s, s)
        capsule(c, -300, -300, 300, 300, 60, paint("#E8463C"))
        capsule(c, 300, -300, -300, 300, 60, paint("#E8463C"))
        c.restore()
    pill(c, W / 2, 330, "NEVER THE WINDSHIELD", "#E8463C", appear=prog(t, T["never"], 0.3))
    pill(c, W / 2, 1450, "BUILT NOT TO SHATTER", "#F5C518", appear=prog(t, T["shatter"] - 0.5, 0.3))


def s_escape(c, t, lt, dur):
    underwater_bg(c, t)
    car_side(c, W / 2 + 60, 1450, 1.3, 8, window_open=True, tint=0.35)
    kid_k = ease_out(prog(t, T["kids"] + 0.1, 1.6))
    you_k = ease_out(prog(t, T["thenyou"], max(1.2, T["light"] - T["thenyou"] + 0.6)))
    draw_person(c, lerp(W / 2 + 110, 380, kid_k), lerp(1400, 560, kid_k), 0.5,
                Pose(arm_l=150, arm_r=150, face="calm", hold_breath=True, leg_l=15, leg_r=-5), KID)
    if t > T["thenyou"] - 0.2:
        draw_person(c, lerp(W / 2 + 110, 640, you_k), lerp(1420, 780, you_k), 0.62,
                    Pose(arm_l=150 + math.sin(t * 8) * 20, arm_r=150 - math.sin(t * 8) * 20, face="calm",
                         hold_breath=True, leg_l=20 * math.sin(t * 8), leg_r=-20 * math.sin(t * 8)), YOU)
    bubbles(c, t, 21, 16, 300, 800, 300, 1400, size=14, speed=200)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 200), linear(0, 0, 0, 200, ["#FFFFFF", WATER_TOP], alpha=0.6))
    step_tag(c, t, T["kids"], 3, "KIDS OUT FIRST")
    if t > T["thenyou"]:
        pill(c, W / 2, 1750, "SWIM UP TO THE LIGHT", "#5BD46A", appear=prog(t, T["light"] - 0.3, 0.3))


def s_surface(c, t, lt, dur):
    c.drawRect(skia.Rect.MakeWH(W, H), linear(0, 0, 0, 1000, SKY))
    c.drawCircle(860, 280, 110, paint("#FFF2A8"))
    bob = math.sin(t * 3) * 10
    draw_person(c, 420, 1230 + bob, 0.85, Pose(arm_l=130, arm_r=40, face="gasp", look=(0.3, -0.3)), YOU)
    draw_person(c, 720, 1130 - bob, 0.55, Pose(arm_l=40, arm_r=130, face="gasp", look=(-0.3, -0.3)), KID)
    c.drawRect(skia.Rect.MakeXYWH(0, 1000, W, 920), linear(0, 1000, 0, H, [WATER_TOP, WATER_DEEP], alpha=0.92))
    for i in range(8):
        y = 1030 + i * 30
        c.drawLine(0, y + math.sin(t * 2 + i) * 6, W, y + math.sin(t * 2 + i + 1) * 6, paint("#FFFFFF", 0.12, stroke=4))
    sp = prog(lt, 0, 0.7)
    if sp < 1:
        rnd = random.Random(5)
        for i in range(30):
            a = rnd.uniform(-2.9, -0.2)
            v = rnd.uniform(300, 800)
            c.drawCircle(560 + math.cos(a) * v * sp, 1000 + math.sin(a) * v * sp + 1300 * sp * sp,
                         rnd.uniform(8, 20), paint("#E8FBFF", 0.9 * (1 - sp)))
    pill(c, W / 2, 1560, "UNDER ONE MINUTE", "#5BD46A", appear=prog(lt, 0.3, 0.3))


def s_phone_sinking(c, t, lt, dur):
    c.drawRect(skia.Rect.MakeWH(W, H), linear(0, 0, 0, H, ["#06121F", "#010409"]))
    sink = prog(lt, 0, dur + 1)
    phone_ui(c, W / 2, lerp(820, 1000, sink), lerp(0.85, 0.95, sink), t, label="CALLING...", glow=1.4)
    bubbles(c, t, 31, 10, 300, 780, 0, 1600, size=10, speed=60, alpha=0.35)
    vignette(c, 0.8)


def s_end(c, t, lt, dur):
    c.drawRect(skia.Rect.MakeWH(W, H), linear(0, 0, 0, H, ["#0E1A2B", "#050A12"]))
    a = prog(lt, 0.0, 0.25)
    b = prog(lt, 0.25, 0.3)
    text(c, "SURVIVAL ODDS", W / 2, 560, 44, "#9FB0C8", font=OSWALD, align="center", alpha=a)
    c.save()
    c.translate(W / 2, 760)
    c.scale(lerp(1.4, 1, back_out(a)), lerp(1.4, 1, back_out(a)))
    text(c, "FOLLOW", 0, 0, 210, "#E8463C", align="center", outline=18, shadow=True, alpha=a)
    c.restore()
    text(c, "TO SURVIVE THE NEXT ONE", W / 2, 900, 92, "#FFFFFF", align="center", outline=12, shadow=True, alpha=b)
    wave = math.sin(t * 9) * 25
    draw_person(c, W / 2, 1640, 0.95, Pose(arm_r=140 + wave, face="neutral", look=(0, 0)), YOU)
    pill(c, W / 2, 1760, "FOLLOW", "#E8463C", appear=prog(lt, 0.5, 0.3))


# ------------------------------------------------------------ frame

_HIDE_CAPTIONS = {"s_title", "s_end"}
_HIDE_HUD = {"s_title", "s_phone_sinking", "s_end"}


def scene_at(t):
    cur = SCENES[0]
    for key, fn in SCENES:
        if t >= T[key]:
            cur = (key, fn)
    i = SCENES.index(cur)
    end = T[SCENES[i + 1][0]] if i + 1 < len(SCENES) else DURATION
    return cur[1], T[cur[0]], end


def odds_at(t):
    v, changed = None, -9.0
    for kt, kv in ODDS:
        if t >= kt:
            prev, v, changed = v, kv, kt
    return v, changed


def draw_frame(c, t):
    fn, start, end = scene_at(t)
    lt = t - start
    zoom = 1.0 + 0.05 * prog(lt, 0, max(1.0, end - start))          # slow push-in
    sx, sy = 0.0, 0.0
    for key in ("crash", "weight", "hard", "help"):
        dx, dy = shake(t, cue("lake") - 0.05 if key == "crash" else T[key])
        sx, sy = sx + dx, sy + dy
    c.save()
    c.translate(W / 2 + sx, H / 2 + sy)
    c.scale(zoom, zoom)
    c.translate(-W / 2, -H / 2)
    globals()[fn](c, t, lt, end - start)
    c.restore()
    if fn not in ("s_title", "s_end", "s_phone_sinking"):
        vignette(c, 0.35)

    if fn not in _HIDE_HUD:
        v, changed = odds_at(t)
        if v is not None:
            k = prog(t, changed, 0.5)
            pulse = (1 - k) if k < 1 else 0
            shown = v
            hud_box(c, 690, 70, 350, 170, "SURVIVAL ODDS", f"{shown}%", odds_color(shown), pulse=pulse,
                    bar=shown / 100, bar_color=odds_color(shown))
        if t >= T["sixty"]:
            left = 60 - (min(t, TIMER_STOP) - T["sixty"])
            stopped = t >= TIMER_STOP
            secs = max(0, int(math.ceil(left - 1e-6)))
            hud_box(c, 40, 70, 300, 150, "TIME LEFT", "1:00" if secs >= 60 else f"0:{secs:02d}",
                    "#5BD46A" if stopped else ("#E8463C" if left < 25 else "#FFFFFF"),
                    pulse=prog(t, T["sixty"], 0.3) and (1 - prog(t, T["sixty"], 0.3)))

    if fn not in _HIDE_CAPTIONS:
        for cap in CAPTIONS:
            if cap.start - 0.03 <= t < cap.end + 0.12:
                draw_caption(c, cap, t)
                break

    flash(c, t, cue("lake") - 0.05, 0.2)
    for key in ("works", "surface", "endcard"):
        flash(c, t, T[key], 0.14, peak=0.6)


# ------------------------------------------------------------ sound

def sound_cues():
    """(time, sfx function name or array, gain)."""
    import sfx
    out = [
        (0.9, "metal_crash", 0.9), (cue("lake") - 0.05, "splash", 1.0),
        (T["sink"], sfx.rumble(T["phone"] - T["sink"]), 0.25),
        (T["calling"], "ring_tone", 0.5), (T["calling"] + 1.6, "ring_tone", 0.5),
        (T["works"] - 0.25, "whoosh", 0.7), (T["works"] + 0.05, "impact", 0.8),
        (T["seatbelt"] + 0.25, "click", 1.0), (T["window"] + 0.25, "click", 0.7),
        (T["window"] + 0.45, "whir", 1.0), (T["break"], "crack", 0.8), (T["hard"] - 0.15, "crack", 0.9),
        (T["hard"] + 0.1, "shatter", 1.0), (T["surface"], "splash", 0.9),
        (T["people"], sfx.rumble(T["endcard"] - T["people"]), 0.3),
        (T["endcard"] - 0.3, "whoosh", 0.6), (T["endcard"], "impact", 0.6),
        (T["weight"] - 0.1, "impact", 1.0),
    ]
    for i in range(3):                                            # door shoves
        out.append((T["door"] + 0.15 + i * 0.22, "thud", 0.8))
    for kt, kv in ODDS[1:]:                                       # odds change tones
        prev = [v for tt, v in ODDS if tt < kt][-1]
        out.append((kt, "drop_tone" if kv < prev else "rise_tone", 0.7))
    beat = T["breath"]
    while beat < T["works"] - 0.4:                                # heartbeat while holding breath
        out.append((beat, "heartbeat", 0.55))
        beat += 0.85
    sec = T["sixty"] + 1
    while sec < TIMER_STOP:                                       # countdown ticks
        out.append((sec, "tick", 0.5))
        sec += 1
    rnd = random.Random(9)
    for start, end in ((T["sink"], T["phone"]), (T["kids"], T["surface"]), (T["calling"], T["door"])):
        tt = start
        while tt < end:
            out.append((tt, sfx.bubble(f0=rnd.uniform(350, 800)), 0.5))
            tt += rnd.uniform(0.12, 0.4)
    return out


def music_gain(t):
    """Music multiplier over time: out for the title beat and the gut punch."""
    import numpy as np
    g = np.ones_like(t)
    g[(t > T["works"] - 0.3) & (t < T["seatbelt"])] = 0.0
    g[t > T["people"]] = 0.35
    return g
