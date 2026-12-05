# animate-shorts-studio

A Claude library of skills that fully automates animated Shorts: 2D stickman stories, blocky game-style animated
stories, "what happens if" 3D explainers, low-poly 3D stories and more. Each skill takes an idea to a finished
vertical video ready for YouTube Shorts, TikTok and Instagram Reels: story, script, voices, animation, sound,
and a quality check that keeps going until the video is actually good. Everything runs locally with free, open
tools.

A *skill* is a folder of instructions, code and references that Claude loads when a task matches it. Install
one by copying (or symlinking) its folder into `~/.claude/skills/`.

## Styles

| Skill | Style | Status |
|---|---|---|
| [`stickman-stories`](skills/stickman-stories) | 2D flat-vector story Shorts and explainers (skia-python) | **Working**: 3-episode example series |
| [`roblox-stories`](skills/roblox-stories) | narrated Roblox story Shorts ("In this town, ...") filmed in real Roblox Studio over MCP, finished with OpenMontage | **Test stage**: one-place example |
| `lowpoly-3d` | low-poly 3D scenes (Blender, scripted) | Planned |
| `blocky-3d` | blocky avatar characters in the style of popular block-building games (Blender) | Planned |
| `whatif-3d` | semi-realistic 3D "what happens if..." explainers | Planned |

## Plan

### Shared by every style
- **Story and QA**: the story guidelines, series bible, master QA prompt and checklist are written for any style.
  When the second skill lands they move to `shared/` and every skill points there.
- **Voice**: Qwen3-TTS VoiceDesign narrator and cast, best-of-N takes checked word by word with Whisper,
  pitch-matched across episodes (`voice.py`).
- **Captions**: Whisper word timings mapped onto the script (`words.py`), so effects and captions land on the word.
- **Sound**: synthesized effects, ambience and music bed, with no audio files and no licensing (`sfx.py`).
- **Checks**: `dead_air.py` (stillness and silence), `contact_sheet.py` (every second on one image).

### 1. stickman-stories (done)
Flat 2D, drawn in code. Two looks: story (chest-up characters, evidence inserts, muted palette) and explainer
(bright full-body character, HUD meters).

### roblox-stories (test stage)
Real Roblox, not a look-alike: Claude builds the place and cast in a separate filming place by code, poses every
frame from the voice's word times and captures it through Roblox Studio's built-in MCP server. Directing know-how is
the vendored MIT guide `roblox-in-this-town`; voice, word times and sound reuse stickman-stories; OpenMontage
(AGPL-3.0, cloned by `setup.sh`, not bundled) mixes and burns the captions. Next: a full multi-place episode.

### 2. lowpoly-3d
Blender in background mode, driven by Python: a scene file per set, low-poly characters built from primitives
and rigged with simple bones, a camera language that matches the 2D grammar (wide/close sub-cuts, push-ins),
Eevee renders at 1080x1920. Reuses the shared voice, captions (burned in with skia over the frames), sound and QA.
Proof: a 60 s sample episode made only by the skill.

### 3. blocky-3d
Same Blender base: blocky jointed avatars (box head, box limbs), studded or smooth materials, game-like sets and
UI overlays. Original characters and sets only, with no game's logos or assets. Optional: shots captured from a real
game studio through its automation tools, where the rules of that game allow it.

### 4. whatif-3d
Semi-realistic 3D bodies and objects for "what happens if..." explainers: CC0 or generated human models, x-ray
and cutaway shaders, dramatic close-ups. The heaviest renders. Named after the format, not after any creator.

### Rules for every skill
- Ships code only: no downloaded footage, no model weights (they download on first run), and fonts and assets
  only with licences that allow redistribution.
- Every skill includes a sample produced by the skill itself, and its own QA pass.
- No personal paths, names or keys anywhere in the repo.

## Licence
MIT, see [LICENSE](LICENSE). Bundled fonts are under the SIL Open Font License (each font's OFL text is in
`skills/*/scripts/fonts/`). Voice and speech models are downloaded on first use under their own licences
(Qwen3-TTS: Apache 2.0, Whisper: MIT).
`skills/roblox-stories/vendor/roblox-in-this-town/` is third-party (MIT, its own LICENSE). OpenMontage (AGPL-3.0) is
not included; `setup.sh` clones it.
