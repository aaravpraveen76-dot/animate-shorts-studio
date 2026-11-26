# QA checklist

Run this on every video until everything passes. It condenses `master-qa-prompt.md`; when in doubt, the
full prompt wins. Rendering is not finishing.

## How to actually look at the video

You can't watch it, so look at it from every angle you can:
- `scripts/contact_sheet.py render.mp4` gives one frame per second on a single sheet. Check every tile: is the
  subject readable, is anything covering the captions, is any label clipped by close framing, does each shot
  match the line under it?
- `render.py EP --still T --out f.png` gives a full-size frame at the exact second of any moment you doubt.
  Check timed effects at the word they belong to.
- `scripts/dead_air.py render.mp4` lists DEAD/HOLD spans. A DEAD span must be fixed or be a deliberate QUIET
  beat you can justify.
- Read `voice.lines.json` next to the script: the time each line plays, and which lines the voice check flagged.
- Read the script start to finish as a first-time viewer, then against the bible.

## Canon first
Canon = BIBLE.md + every released episode. Build a canon checklist (characters, personalities, relationships,
goals, fears, locations, world rules, objects, previous events, timeline, threats, mysteries, what the audience
knows, what characters know, what is hidden, setups already planted). Every scene must fit it. If a scene
conflicts with canon, fix the scene, never the canon. No new major lore/characters/abilities/locations/rules
unless the story calls for them.

## Story
- Clear beginning (situation or compelling mystery), developing middle (decisions, obstacles, discoveries,
  consequences), meaningful ending (payoff, discovery, new danger, decision, cliffhanger).
- Hook in the first moments: danger, unusual discovery, mystery, objective, unexpected or disturbing event.
  No slow openings that could be removed.
- Curiosity chain: question, attempt, new info, new problem, new question, escalation, partial answer, bigger
  question, climax, payoff/cliffhanger. Mystery yes, confusion no.
- Every scene has a purpose (plot, info, character, danger, location, suspense, emotion, needed transition,
  setup, payoff). Otherwise cut or combine. Never keep a scene only because it looks good.
- No dead time: cut or shorten walking, standing, doors, looking around, repetition, empty transitions,
  repeated explanations, unless they build tension.
- Escalate: low stakes, problem, complication, discovery, serious threat, consequence, climax, payoff/cliffhanger.
- Motivation always clear: what they know + want + fear + what is happening.
- Characters consistent: personality, intelligence, knowledge, abilities, fears, relationships, reactions.

## Picture and sound
- Show, don't only tell: framing, movement, lighting, objects, reactions, shadows, silhouettes, reveals.
- Simple art is not low quality: clean animation, readable poses, composition, timing, lighting, atmosphere.
  The viewer always knows WHO, WHAT, WHERE, WHY.
- Character, location, object and timeline consistency across scenes.
- Suspense: silence, ambience, reactions, distant movement, partial visibility, delayed reveals. Vary the
  techniques; don't overuse jumpscares.
- Sound: ambience, footsteps, object sounds, impacts, silence used on purpose, music that supports the scene.
- Pacing: nothing too slow or rushed; enough happening visually; the story always moving forward.
- Reactions: give important moments a beat to land, without melodrama.
- Foreshadow ("oh, THAT'S why"), track setup, promise and payoff; record unresolved threads on purpose.
- Cliffhanger grows naturally from the story.
- Never sacrifice story for animation.

## Mandatory audits before calling a video finished
1. First-time viewer test (13 questions: understood? cared? reason to keep watching? confused? bored?
   escalation? logical characters? canon? visuals communicate? sound helps? emphasis? earned ending? curiosity?).
2. Continuity audit: every character/location/object/event/rule/relationship/timeline/ability/injury/mystery/
   setup rated GREEN, YELLOW or RED. Every RED gets fixed; every YELLOW gets fixed or justified.
3. Scene-by-scene audit: purpose, story change, character want, conflict, visual, audio, pacing,
   continuity, setup/payoff.
4. Entertainment audit: several "what happens next" moments, not one.
5. Boredom audit: sections where nothing changes get shortened, combined, redesigned or removed.
6. Confusion audit: who / where / why / what happened / where did that come from.
7. Don't pass your own work too easily. Rendering is not finishing.
8. Score 1-10: Story, Pacing, Entertainment, Suspense, Character consistency, World consistency, Visual
   clarity, Animation quality, Sound design, Continuity, Emotional impact, Ending, Viewer retention.
   Story + Pacing + Entertainment + Continuity + Retention matter most.
9. PASS/FAIL checklist (canon, characters, locations, timeline, objects, no continuity errors, hook,
   progression, escalation, motivation, purposeful scenes, no dead time, understandable, suspense, visual
   storytelling, sound, pacing of key moments, payoffs, ending, no unnecessary scenes, and all audits pass).
   Any failure: identify it, explain it, fix it, re-check, repeat.

## Final report format
VIDEO STATUS (FINISHED / NEEDS REVISION) · STORY QUALITY · PACING · ENTERTAINMENT · CONTINUITY ·
STRONGEST MOMENTS · WEAKEST MOMENTS (what QA improved) · FINAL SCORE /10 · CANON CONFIRMATION · FINAL VERDICT

## Things that have gone wrong before (check for them)

- A label or note pushed into the caption band by close framing: use `CLOSE_Z` for that shot, or move it up.
- An object vanishing between shots, like the water jugs leaving the cart between aisles.
- A shot set in the wrong place or time, like a "thinking" shot in the living room at night while the line is
  in the neighbour's kitchen.
- A flashback with no visual difference from the present.
- A hand or prop that doesn't read at phone size (a black stick with a ball on it is not a fist).
- Off-screen sound named but never heard ("just the TV"): add the ambience.
- A list in a background label that invents canon (a "Grandma" no episode has mentioned).
- A hook that promises something the episode doesn't deliver.
- An effect that fires on the wrong word, or disappears before the viewer can read it.
- A fill colour with alpha that came out opaque, painting a black panel over the scene.
