"""Loads an episode's episode.py together with its word times.

episode.py defines:
    OFF            seconds of silence before the voice starts in the final video
    TAIL           seconds kept after the voice ends
    FPS            (optional, default 30)
    times(at)      -> dict of event times in video seconds; at("word", n=1) is the start of the n-th
                      occurrence of a word in words.json, already shifted by OFF
    stills(T)      -> list of times for the stills check
    sounds         {name: (sfx.py function, args)} sound effects to synthesize
    cues(T)        -> [(sound name, start seconds, volume)]
    PAGE_BREAKS    word indices after which a caption page ends (pages never cross a sentence)
"""
import importlib.util
import json
from pathlib import Path


def load_episode(ep: Path):
    spec = importlib.util.spec_from_file_location("episode", ep / "episode.py")
    E = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(E)
    words = json.loads((ep / "words.json").read_text())

    def at(word, n=1, key="start"):
        hits = [w for w in words if w["word"] == word]
        if len(hits) < n:
            raise KeyError(f"'{word}' #{n} not in words.json")
        return hits[n - 1][key] + E.OFF

    T = E.times(at)
    dur = words[-1]["end"] + E.OFF + E.TAIL
    return E, T, dur
