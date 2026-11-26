# Animation, sound and rendering

Everything is drawn in code with skia-python on a 1080x1920 canvas at 30 fps and piped to ffmpeg. Nothing is
hand-animated: a shot is a function of time.

## Two looks

| Look | Kit | When | Example |
|---|---|---|---|
| **Story**: flat vector, dark outlines, muted warm palette, chest-up characters facing camera, evidence inserts, small white captions | `kit.py` + `render.py` | serialized drama, horror, mystery | `examples/30-days` |
| **Explainer**: bright chibi full-body character, HUD boxes (TIME LEFT, SURVIVAL ODDS), big Anton captions with one coloured word | `engine.py` + example `render.py` | standalone "would you survive" / how-it-works Shorts | `examples/survival-odds` |

## Writing a shot (story look)

```python
from kit import YOU, Face, bust_at, label, box, shape, line, oval, poly, dim, paint, W, H

def s_you_think(c, x):
    bg_living_room(c, night=0.6)                       # backgrounds are plain functions too
    face = Face(brows="worried", look=(0.3, 0), mouth=x.talk("YOU"))
    bust_at(c, YOU, face, x.t, head_y=820)
    k = x.kw("thirty", 0.3)                            # 0..1, eased, starting when "thirty" is said
    label(c, "30 DAYS?", W / 2, 400, 90, a=k)

SHOTS = {"you_think": s_you_think}
```

`x` (the shot context) gives you:

| | |
|---|---|
| `x.t` | episode time (use for idle motion: blinks, sway, flicker) |
| `x.lt`, `x.dur` | seconds into this shot, and its length |
| `x.n` | index of the script line now playing inside this shot (0, 1, ...) |
| `x.kw(word, dur=0.25, nth=0, lead=0)` | **eased 0..1 from the moment `word` is said** (prefix match, lower case). Use it for every effect that matches the narration. |
| `x.word(word)` | seconds into the shot when `word` starts (1e9 if never) |
| `x.k(start, dur)` | eased 0..1 on the shot's own clock (runs at 60% of written timing) |
| `x.talk(NAME)` | mouth openness 0..1 when NAME is speaking (lip-sync from the voice) |
| `x.seg_is(name)` | is this shot `name` (lets two shots share one function) |
| `x.close` | true during the close framing of a sub-cut; hide edge details then |

Kit pieces (`kit.py`): `Look(...)` (skin, hair_style, outfit, colours: one fixed look per character),
`Face(mouth, smile, brows, eyes, blink, tears, pale, look)`, `bust_at(c, look, face, t, cx, head_y, s)`,
`blink_at(t, seed)`, `shape/line/oval/box/poly`, `label(text, x, y, size, weight, font=HAND)`,
`dim`, `soft_vignette`, `caption`, `title_band`, `end_card`. Fonts are Inter (UI), Cinzel (title), Caveat (handwriting)
and Anton/Oswald (explainer), all SIL Open Font License.

Bigger reusable pieces live in the example and can be copied into a new series. `examples/30-days/store.py` has
`aisle_bg` (a one-point-perspective aisle with shelves, products, lights and a hanging sign), `walker` (a full-body
character pushing a cart, walking, reaching), `_item` (jug, can, bag, jar, box, bottle, pizza, bread, milk, meat,
battery, radio, aid), `big_x` (a two-stroke X that draws on) and `shelf_front`. `examples/30-days/shots.py` has
houses, doors that swing on a hinge, kitchens, phones, news desks, maps, notes that write on line by line, and
calendars.

**Drawing rules that came from mistakes:**
- Fills with an alpha colour like `"#00000000"` passed to `shape` come out opaque. Draw strokes with
  `paint(INK, stroke=...)`.
- Characters must be in scale with the set (shoppers were taller than the shelves).
- Move a whole figure, never just its head (`bust_at` translates the whole bust).
- Keep everything that matters above y≈1440: the caption band and the Shorts UI sit below it.
- Background text clipped at the frame edge in close framing looks broken. Keep signs inward.

## Series tables in shots.py (sound and camera)

render.py reads these optional tables from the series' `shots.py`:

```python
AMBIENCE = {"store": "store", "knock": "tv", "water": "tap", "parking": "wind"}   # bed under the voice per shot
WALKING  = {"you_cart", "walk_out"}          # footsteps under these shots
QUIET    = {"night_door", "behind_you"}      # music bed drops to almost nothing: silence on purpose
SCARE    = {"parking_turn", "night_door"}    # shake + white flash on the cut
LINGER   = {"cart_bad", "kit_bad"}           # hold the shot 0.6 s into the next line (let an X be read)
CLOSE_Z  = {"report": 1.15}                  # gentler close zoom for shots with text edge to edge
CUES     = {"keys": [(0.0, "jingle", 0.8)], "door_close": [(0.3, "creak_short", 0.4), (1.4, "thud", 0.6)]}
WORD_SFX = {"cart_bad": [("work", "x")], "knock": [("knock", "knocks")], "drive": [("lock", "click")]}
```

`CUES` entries are (seconds into the shot, sound name, gain). `WORD_SFX` fires a sound when a word is said.
Sound names come from `sfx.SOUNDS`: alert, alert_short, ring, jingle, drop, rise, tick, knocks, knocks_slow,
rumble, creak, creak_short, thud, impact, x, pop, click, whir, crack, shatter, splash, heartbeat, bubble, metal.
Ambience kinds: store, tv, wind, tap. Add new ones to `sfx.py`; everything is synthesized, so no files or
licences are needed.

Every cut gets a whoosh, and a low minor drone sits about 16 dB under the voice and ducks while anyone speaks.

## Camera and pacing (automatic)

- A shot longer than 1.8 s is split into pieces that alternate wide (1.0) and close (1.32, or `CLOSE_Z`), each
  slowly pushing in, with a small snap on every cut.
- Title band ("SERIES / DAY N") for the first 1.9 s, over the story.
- Captions: 2-4 words, white, bottom (y=1590) over a dark gradient band.
- End card: the question, then A and B appear and glow as each is read, both pulse on "Comment A or B",
  a "+ FOLLOW" pill.

## render.py

```
render.py SERIES/EP                  full MP4 -> SERIES/EP/render.mp4
render.py SERIES/EP --still 12.5     one PNG (fast checks)
render.py SERIES/EP --from 18 --to 26 --out slice.mp4
```

About 45-90 s to render a 90 s episode on an M-series laptop.
