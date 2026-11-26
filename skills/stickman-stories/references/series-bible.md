# The series bible

Every series has a `BIBLE.md` in its folder. It's the canon: scripts are checked against it, and when a scene
and the bible disagree, the scene changes. `examples/30-days/BIBLE.md` is a full one.

Update it **the same day an episode is finished**: the episode log, any new canon facts, and the setups table.

## Template

```markdown
# SERIES NAME: series bible

## The premise
Two or three sentences. Who the viewer is (often "you"), what's wrong with the world, the clock or goal.

## The threat / the rules of the world
How the danger works, in stages if it escalates. What it can and cannot do. These rules are promises:
the audience will notice when one is broken.

## Mystery threads
For each open mystery: the question the audience asks, the truth (secret, never shown on screen early),
and the clues that point to it.

## Cast and voices
| Name | Who they are | Look (one fixed outfit) | Voice (cast.json description) | What they know |

## Episode log (update after every release)
| Ep | Track | Title | Ends with |

## Canon facts fixed by released episodes
Bullet list of every specific fact an episode has stated on screen or in narration: dates, numbers,
relationships, who lives where, what each character has seen. Check every new script against this list.

## Setups and payoffs (keep this current)
| Setup | Where | Paid off? |

## Tips / facts already used
So an educational or survival series never repeats itself.
```

## Writing new canon

- Add a fact only when an episode needs it, and add it to the bible the moment it's on screen.
- Background text counts: a call list, a name tag, a ticket date or a label on a map are all canon once seen.
- If an episode would contradict canon, change the episode. If the bible must change, say so to the user and
  update every released episode's facts in the table.
