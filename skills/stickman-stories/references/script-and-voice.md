# Script, voice and captions

## script.txt

```
[shot night_door]
[act Warm and tender, a mother talking through a door.]
MOM: Sweetie? It's Mom. [pause 0.08] Open the door.
[shot you_think]
In thirty days, that won't be your mom.
```

| Syntax | Meaning |
|---|---|
| plain line | the NARRATOR says it; one thought per line; a new line is a breath |
| `NAME: text` | a character from `cast.json` says it (`NAME` is caps) |
| `[shot name]` | what the picture shows from the next line on; must be a key in `shots.py` SHOTS |
| `[act NOTE]` | acting direction for the next line only |
| `[pause N]` | hold N seconds before the next line (between lines), or a short split inside one (`[pause 0.08]`) |
| `{written\|spoken}` | captions show `written`, the voice says `spoken`: for pronunciation (`{Halden\|Hall-den}`) and phrasing (`{bridge\|bridge...}` makes the speaker stop there) |

The end card is a normal `[shot endcard]` with four lines: the question, "Option A: ...", "Option B: ...",
"Comment A or B." `card.json` holds the same text for the screen.

## cast.json

```json
{
  "voices": {
    "NARRATOR": "A calm, serious American man in his early thirties with a clear, warm, medium-low voice, like a documentary narrator telling a true story to one listener. Crisp, careful diction, every word fully pronounced.",
    "MOM": "A warm American woman in her fifties with a soft, slightly husky, motherly voice."
  },
  "names": "Hollow Creek Brookvale Hale",
  "pitch_as": {"ECHO": "YOU"}
}
```

- Every voice is **designed from its description** (Qwen3-TTS VoiceDesign, Apache 2.0, runs offline). Describe
  age, accent, timbre and diction. Diction words ("crisp, careful, every word fully pronounced") matter more
  than emotion words.
- `names`: the proper nouns, so Whisper spells them right when it checks the takes.
- `pitch_as`: a speaker that should sound like another (a voice-copying monster) shares that one's reference pitch.

## voice.py: how takes are chosen

A designed voice is re-imagined on every take, so each line is recorded several times (`--takes 2`, up to
`--max-takes 7`), and a take passes only if:
- Whisper hears every word as written, with no word below 0.6 confidence. The first word and number words are
  forgiven.
- The narrator talks at 160 to max(270, pace+45) wpm (short lines under 8 words: from 115).
- The median pitch is within 300 cents of the speaker's reference in `voice_pitch.json`. The first episode sets
  the reference, which keeps the narrator one person across the whole series.

Among passing takes it picks the one closest to the reference pitch, then the one closest to `--pace` (default
210; use 240 for list-heavy episodes). Choices are cached per line in `voice_lines/`. Editing a line re-records
only that line; `--redo 6,9` forces lines again.

Output: `voice.wav`, `voice.lines.json` (start, end, speaker, shot, caption text per line) and
`voice.captions.txt`. It prints `lines to check: [...]`: lines where no take passed. Look at what Whisper heard
(`voice_lines/*/choice.json`). If the words are right and only one word was soft, tell the user the timestamp to
listen to. If a line is rushed (>270 wpm) or a word is wrong, add an `[act]` note ("slow and calm, a pause
after the first sentence") and re-record it.

**Acting notes:** keep them calm and specific. "Urgent", "panicked" and "fast" ruin diction. "Slow, let it
land" produces a bored drawl. What works is "calm and serious, asking the viewer directly" or "quiet, letting
the strange detail land".

**Memory:** about 4 GB, and 1-2 minutes per line on an 8 GB laptop. Warn the user first. Their other audio and
video will stutter while it runs, and they may not want to start it now.

## words.py

`words.py SERIES/EPISODE` runs Whisper over `voice.wav` and maps its timings onto the script's own words, so
captions keep the script's spelling, and any word Whisper missed is interpolated. It writes `words.json`
(`[{"text", "start", "end"}]`). render.py builds the 2-4 word captions from it, and `x.kw("word")` uses it to
time effects.
