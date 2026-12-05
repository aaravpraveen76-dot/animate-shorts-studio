---
name: roblox-stories
description: Make narrated vertical (1080x1920) Roblox story Shorts, such as "In this town, ..." videos, filmed in real Roblox Studio. Claude builds the place and characters by code, times every action to the voice, captures the frames over Studio's MCP server, and finishes the video with OpenMontage (voice mix, sound effects, word-by-word captions). Use when the user wants a Roblox story Short, an "In this town" video, a Roblox TikTok/YouTube Short with narration, or asks how such videos are made.
---

# Roblox stories

```
story -> script.txt -> voice.py -> narrator_style.py -> words.py -> scene.luau + episode.py -> render.py stills -> render.py full
      -> sounds.py -> finish.py (OpenMontage) -> QA -> final.mp4
```

## Two guides, one pipeline
- **Directing** comes from `vendor/roblox-in-this-town/` (third-party, MIT, kept unedited; update it only by replacing
  the whole folder). Read its `SKILL.md` first: story, places, camera, acting, faces, measured viral patterns, and its
  `references/` for each step. Where it and this file differ, this file wins.
- **Voice, word times, sound and QA** are shared with `../stickman-stories/` (same checkout): `voice.py` (Qwen3-TTS
  VoiceDesign, best-of-N takes, pitch-matched), `sfx.py`, `references/qa-checklist.md` and `master-qa-prompt.md`.
- **Finishing** is OpenMontage (AGPL-3.0, not bundled; `scripts/setup.sh` clones a pinned commit). It only mixes,
  captions and exports. It never rewrites, reorders, retimes or regenerates shots, and only OpenMontage draws
  captions. Voice and frames are locked once approved; fixes go back to Studio.

The user approves three times: the script, the first place (5-15 s), the final video.

## Safety (read before touching Studio)
- Film in a **separate, unpublished filming place** the user made for this, never in a game they ship: no Rojo,
  no Team Create, nobody else in the session. `studio.py` refuses any place whose id is not `ROBLOX_FILM_PLACE`,
  that has a single script, or that has another person in it. Ask the user for the id and confirm the Studio window
  by name before the first call.
- Edit only the scene's own folder (`ITT_Scene`). Never create scripts in the place, never press Play, never publish.
- Never write inside the Roblox Studio app bundle. Draw faces with GUI frames (`SurfaceGui`); upload nothing to
  Roblox without the user's yes.
- Creator Store models: ask first, load only in Edit, keep only visual classes, delete the rest, then confirm the
  script count is 0.
- Ask before running OpenMontage, `setup.sh` or any other downloaded code, every time.
- Original characters, places and stories only. Never copy another channel's characters, look or videos.

## House rules
- Never more than **2 seconds** of dead hold (overrides the vendored guide's 3 s).
- Voices: Qwen VoiceDesign via `voice.py`. Word times: Whisper via `words.py`.
- **The narrator sound (user-approved):** a young, casual designed male voice, sped up (not pitch-shifted) to a
  median of about 190 Hz, with the opening phrases slowed a little (x0.85-0.88, +0.08 s pauses) because the
  model rushes them. `narrator_style.py` does this between `voice.py` and `words.py`. Never lower the pitch of
  part of the line to fix pacing: the user heard that as a different voice. Fix pacing with tempo and pauses only.
- Run the QA checklist (`../stickman-stories/references/qa-checklist.md`) before calling a video done.
- Studio stays **visible** on screen while rendering; close it before OpenMontage renders on an 8 GB machine.
- Fill the background: a landmark closing the far end of the street, hills and clouds, both sides dressed,
  passers-by. A bare street looked too blank.

## Setup (once)
1. Roblox Studio with its built-in MCP server connected (Assistant settings, "MCP Servers";
   create.roblox.com/docs/studio/mcp). In the filming place set `StarterPlayer.AvatarJointUpgrade = Disabled` by hand.
2. `bash scripts/setup.sh` (say first: it installs stickman-stories' voice environments, about 4 GB of models, and
   clones OpenMontage, about 1 GB). ffmpeg on PATH.
3. `export ROBLOX_FILM_PLACE=<place id>`. On Windows also set `STUDIO_MCP_BIN` to Studio's `StudioMCP` executable.

## Making an episode
A series is a folder with `cast.json` (voice descriptions, see stickman-stories), `voice_pitch.json` and
`voice_style.json` (the narrator speed-up, written on the first run of `narrator_style.py`); each
episode is a subfolder:

```
my-series/
  cast.json  voice_pitch.json
  ep01/
    script.txt     narration; [act NOTE] lines are acting notes, {written|spoken} fixes pronunciation
    scene.luau     builds the place and cast, defines _G.ITT_FRAME(t) -> camera "x,y,z,lookX,lookY,lookZ"
    episode.py     OFF, TAIL, times(at), stills(T), sounds, cues(T), PAGE_BREAKS (see scripts/episode_lib.py)
```

```bash
TTS=~/.cache/stickman-stories/tts/bin/python ANIM=~/.cache/stickman-stories/anim/bin/python
OMPY=~/.cache/roblox-stories/OpenMontage/.venv/bin/python
$TTS -I ../stickman-stories/scripts/voice.py my-series/ep01/script.txt my-series/ep01/voice.wav --beat .16 --flow .16
$ANIM -I scripts/narrator_style.py my-series/ep01         # sped-up narrator; keeps voice_raw.wav
$ANIM -I scripts/words.py my-series/ep01                 # words.json; stops if a word differs
$ANIM scripts/render.py my-series/ep01 stills             # ~10 frames; look at them, fix, repeat
$ANIM scripts/render.py my-series/ep01 full               # background; ~1.2 s/frame; -> picture.mp4
$ANIM -I scripts/sounds.py my-series/ep01                 # sfx/*.wav
$OMPY scripts/finish.py my-series/ep01                    # ask first; -> final.mp4
```

`scene.luau` gets `__PLACE__` (guard) and `__T__` (event times from `episode.times`) substituted before it runs.
Pose everything from `t` alone, so any frame can be rendered in any order. Anchor every event to a spoken word
through `at("word")`, never to a typed number.

Working example: `examples/one-jump/` is a 5.5 s one-place test ("In this town, everyone gets one jump. And I just
used mine."): a dressed street with a town hall, a hero, two bystanders, six passers-by, three prebuilt face cards,
a jump, a landing shake and a shock beat, all original parts.

## Learned on a Mac (tests 1 and 2)
- Capture device `InThisTown_1080x1920` (1920x1080 Phone) + Portrait + ActualResolution gives the full vertical frame
  at 607x1080; `render.py` upscales to 1080x1920. FitToWindow gives only 297x528. Camera roll is ignored in Edit.
- GUI changes show one capture late and `task.wait` does not help. Prebuild one face card per expression and swap
  by moving its Weld (geometry updates at once). Check: capture the same `t` twice; PSNR should be about 55 dB.
- R6 joints come out as Motor6D; remove the Animate script. `_G` persists between `execute_luau` calls.
- About 1.2 s per frame (150 frames in 174 s).
- Do not set `HF_HUB_OFFLINE` for Qwen. macOS has no `timeout` command.
- Captions go through `caption_props.words` with `pageBreakAfter`, so pages never cross a sentence; each page
  starts 0.1 s early to cover its fade-in.
- The mixer's output lands low: `finish.py` measures it and raises it to about -15 LUFS with the video copied.
- Check sync by comparing raw frames by index, not by timestamps.
