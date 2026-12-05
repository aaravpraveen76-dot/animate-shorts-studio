# "In this town, everyone gets one jump. And I just used mine."  A 5.5 s one-place test.
OFF = .15      # silence before the voice
TAIL = 1.21    # hold after the last word (the hero's slow look around)
FPS = 30


def times(at):
    return dict(
        stop=at("gets") + .15,        # hero stops walking as the rule is spoken
        jump=at("jump.") - .3,        # takes off just before the word lands
        land=at("jump.") + .5,
        real=at("And"),               # shock face on the turn of the sentence
    )


def stills(T):
    return [0, .5, 1.2, 1.8, T["jump"] + .4, T["land"] + .05, T["real"] + .1, T["real"] + .5, 4.4, 5.4]


# sound effects come from ../stickman-stories/scripts/sfx.py, synthesized, no audio files
sounds = {"whoosh": ("whoosh", (.4,)), "land": ("impact", (.5, 60)), "pop": ("pop", (.09,))}


def cues(T):
    return [("whoosh", T["jump"] - .05, .35), ("land", T["land"], .4), ("pop", T["real"], .3)]


# caption pages: "In this town, / everyone gets / one jump. / And I just / used mine."
PAGE_BREAKS = {2, 4, 6, 9, 11}
