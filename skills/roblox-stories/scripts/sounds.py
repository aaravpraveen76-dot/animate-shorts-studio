"""Synthesizes an episode's sound effects (episode.sounds) with stickman-stories' sfx.py. No audio files,
no licences.

    python -I sounds.py EPISODE          # -> EPISODE/sfx/<name>.wav

Needs the stickman-stories skill from the same checkout (../stickman-stories/scripts/sfx.py).
"""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / "stickman-stories" / "scripts"))
import sfx  # noqa: E402
from episode_lib import load_episode  # noqa: E402


def main():
    ep = Path(sys.argv[1]).resolve()
    E, _, _ = load_episode(ep)
    (ep / "sfx").mkdir(exist_ok=True)
    for name, (fn, args) in E.sounds.items():
        x = np.asarray(getattr(sfx, fn)(*args), "float32")
        sf.write(ep / "sfx" / f"{name}.wav", x / max(1e-6, float(abs(x).max())) * .8, 24000)
        print("wrote", ep / "sfx" / f"{name}.wav")


if __name__ == "__main__":
    main()
