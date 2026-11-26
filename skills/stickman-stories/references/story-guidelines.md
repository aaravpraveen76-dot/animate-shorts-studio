# Writing stories people keep watching

The full rules are in `master-qa-prompt.md`. This file is the working version: what to do while writing, with
the reasons and examples that made each rule.

## The shape of an episode

| Time | Job | Example (30 DAYS) |
|---|---|---|
| 0-2 s | **Hook**: a strange, concrete, dangerous detail or a promise of one. Never a question about the topic. | "Sweetie? It's Mom. Open the door." ... "In thirty days, that won't be your mom." |
| 2-10 s | Situation: who, where, what's wrong. One line each. | "Day one. Six in the morning. The store is already packed." |
| middle | **Curiosity chain**: attempt, new info, new problem, bigger question. Every 10-15 s the viewer learns something that changes what they expected. | The store run is going fine, then a worker asks "Do I work here?" |
| last 20 s | Escalation to the most dangerous or most disturbing moment so far | The parking-lot woman's head snaps toward the jingle of your keys |
| end | **Cliffhanger + choice**: a question the episode raised, unanswered, turned into the A/B vote | "But the alert said thirty days away. So why is it already here?" |

A first line beats a question when it is concrete and strange. "Every night at 3:12, my neighbour opens his
front door, stands there for one minute, and closes it." That's an image, a habit and something wrong in one sentence.

## Series rules

- **Every episode starts exactly where the last ended**, with no recap, and **ends on a cliffhanger line**.
- **Plant clues and pay them off across episodes.** Viewers who notice are rewarded and come back. Track every
  setup in the bible's setups/payoffs table, open or paid.
- **A twist every 2-3 episodes.**
- **Few sets, reused constantly**: house, store, neighbour's kitchen. That's what makes 30 episodes affordable,
  and it builds familiarity.
- **One fixed outfit per character**, so you know who's speaking at a glance.
- **The bible is canon. Fix the scene, never the canon.** A new character, ability, place or rule enters only when
  the story needs it, and gets written into the bible the same day.

### Interactive A/B series

- Each episode ends with two options voted in the comments, and the winner is the next episode.
- **A = survival** (practical, preparing, gathering). **B = horror / investigation** (the mystery).
- Both options must be things this character would plausibly do, given what they know right now.
- Write both branches' first beats before posting, so whichever wins already has somewhere to go.
- The end card reads both options aloud. Each option glows while it's being read, then both pulse on "Comment A or B".

## Lines

- **One thought per line.** A new line is a breath. Sentences inside a line run on.
- **Short, concrete words.** "His mail is piling up", not "it appeared he had not collected his post".
- **Contrast pattern for tips:** "Chips, soda and frozen pizza won't work, so you grab water. One gallon per
  person, per day." Name the wrong things, then the right things, then one number.
- **Give the reason in the same breath** when a tip could look wrong: the bathtub is "for washing and flushing",
  not drinking water, otherwise "water for nine days" makes no sense.
- **Dialogue does the scary parts.** "Excuse me... do I work here?" is worse than any description of memory loss.
- Respell names the voice gets wrong, or rename them. "Halden" kept coming out wrong and became "Hollow Creek".
- **Numbers must add up.** 19 days ago is "last month". 1 gallon x 30 days = 30 gallons. A viewer will check.

## Scenes

Every shot must do at least one of: move the plot, reveal information, show character, raise danger, set up a
later payoff, pay one off, or carry needed emotion. If it only looks good, cut it.

- **Show, don't only tell.** If the narrator says "the door's unlocked", the door swings open. If he "stares at
  his name tag like it belongs to someone else", we see the tag with a question mark.
- **The character acts.** Walking, reaching, locking the car. A slideshow of objects isn't a story.
- **A reaction gives a big moment a beat to land**, without melodrama: a 0.5-1 s face, a held breath, the
  music dropping out.
- **Vary suspense techniques**: silence (music bed drops), partial visibility (a face behind the door's gap),
  delayed reveals (he's behind you, still, and you didn't notice), distant movement, sound off-screen (the TV
  playing the same commercial over and over). Use jump scares (shake + flash + impact) at most twice an episode.
- **Memory and flashback get a different look** (sepia + vignette), or the viewer reads them as now.
- **Time and place must be unambiguous.** If you're in Hale's kitchen in the afternoon, your "thinking" shot is
  in Hale's kitchen in the afternoon, not your living room at night.

## Pacing

- About 220-250 words for 75-95 s. 210 wpm narration, 240 for lists.
- A framing change about every 2 s. `render.py` alternates wide and close inside long shots, so write a shot
  per idea, not per second.
- **Nothing still for more than 2 s.** `dead_air.py` flags it. Deliberate silence is allowed when it builds
  tension, and must be marked `QUIET` so it's a choice, not an accident.
- Cut walking, doors, looking around and repetition unless they build tension.

## Before writing a word, answer

1. What does the viewer know, and what does the character know? Are they the same?
2. What does the character want right now, and what do they fear?
3. What is the one question this episode makes the viewer ask, and does the ending leave it open?
4. Which bible setups does this episode touch? Which does it plant or pay off?
5. Does anything here contradict an earlier episode, even in a background label?
