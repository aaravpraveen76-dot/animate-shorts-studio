"""Word times for an episode: Whisper hears EPISODE/voice.wav and its words are matched one to one
against EPISODE/script.txt (lines starting with '[' are notes and are skipped).

    python -I words.py EPISODE          # -> EPISODE/words.json [{word, start, end}]

Stops if Whisper hears anything other than the script: re-record that line instead of guessing.
"""
import difflib
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

FIX = re.compile(r"\{([^|{}]+)\|([^|{}]+)\}")   # {written|spoken}: captions keep the written word


def main():
    d = Path(sys.argv[1])
    a, sr = sf.read(d / "voice.wav", dtype="float32")
    if a.ndim > 1:
        a = a.mean(axis=1)
    n = int(len(a) * 16000 / sr)
    a16 = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype("float32")
    text = [FIX.sub(r"\1", ln) for ln in (d / "script.txt").read_text().splitlines() if ln and not ln.startswith("[")]
    ref = " ".join(re.sub(r"^[A-Z][A-Z ]{1,20}:\s+", "", ln) for ln in text).split()
    segs = WhisperModel("small.en", device="cpu", compute_type="int8").transcribe(a16, word_timestamps=True)[0]
    heard = [x for s in segs for x in s.words]
    norm = lambda s: re.sub(r"[^a-z']", "", s.lower())  # noqa: E731
    m = difflib.SequenceMatcher(None, [norm(r) for r in ref], [norm(x.word) for x in heard], autojunk=False)
    if m.ratio() < 1:
        raise SystemExit("words differ from the script: " + " ".join(x.word for x in heard))
    out = [{"word": r, "start": round(float(x.start), 3), "end": round(float(x.end), 3)} for r, x in zip(ref, heard)]
    (d / "words.json").write_text(json.dumps(out, indent=1))
    print(round(len(a) / sr, 2), "s,", len(out), "words")


if __name__ == "__main__":
    main()
