"""The "In this town" narrator sound: a designed young male voice, sped up so its pitch rises (the genre's
high, quick narrator), with the opening slowed a little because the voice model rushes its first phrases.
The pitch is never changed separately from the speed-up: the user rejected versions that lowered the
opening's pitch as "a completely different voice".

    python -I narrator_style.py EPISODE        # EPISODE/voice.wav -> styled voice.wav (original kept as voice_raw.wav)

Run it after voice.py and before words.py, so word times, captions and actions follow the styled voice.
Settings live in SERIES/voice_style.json (written with defaults on first run), so every episode of a series
gets the same speed-up:
    target_hz  median pitch after the speed-up (hits measured 170-213 Hz); sets "speed" on first run
    speed      the speed-up factor, fixed per series once measured
    opening    share of the narration counted as the opening (only those phrases are slowed)
    pace       words per second the opening is slowed to; slowest: never slower than this factor
    breath     extra seconds of pause after each opening phrase
Approved by the user on 2026-12-05 (sample: speed 1.24 on a 153 Hz voice, opening x0.85-0.88, +0.08 s).
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

DEFAULTS = dict(target_hz=190, opening=.6, pace=4.8, slowest=.85, breath=.08)


def ffmpeg(src, dst, af, sr):
    subprocess.run([shutil.which("ffmpeg") or "ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", af or "anull",
                    "-ar", str(sr), str(dst)], check=True)


def median_hz(a, sr):
    f, v, _ = librosa.pyin(librosa.resample(a, orig_sr=sr, target_sr=16000), fmin=60, fmax=450, sr=16000)
    return float(np.nanmedian(f[v])) if v.any() else 0.0


def main():
    ep = Path(sys.argv[1]).resolve()
    cfg_file = ep.parent / "voice_style.json"
    cfg = {**DEFAULTS, **(json.loads(cfg_file.read_text()) if cfg_file.exists() else {})}
    raw = ep / "voice_raw.wav"
    if not raw.exists():
        shutil.copy(ep / "voice.wav", raw)          # re-runs always start from the unstyled recording
    x, sr = sf.read(raw, dtype="float32")
    if x.ndim > 1:
        x = x.mean(axis=1)

    if "speed" not in cfg:
        hz = median_hz(x, sr)
        cfg["speed"] = round(min(1.5, max(1.1, cfg["target_hz"] / hz)), 3)
        print(f"narrator {hz:.0f} Hz -> speed x{cfg['speed']} (saved for the whole series)")
        if not 1.1 < cfg["target_hz"] / hz < 1.5:
            print("  warning: outside 1.1-1.5, check the pitch by ear; a deeper voice garbles when sped up this far")
    cfg_file.write_text(json.dumps(cfg, indent=1))

    work = ep / "_style"
    work.mkdir(exist_ok=True)
    ffmpeg(raw, work / "sped.wav", f"asetrate={int(sr * cfg['speed'])},aresample={sr}", sr)
    y, _ = sf.read(work / "sped.wav", dtype="float32")

    words = [w for s in WhisperModel("small.en", device="cpu", compute_type="int8").transcribe(
        librosa.resample(y, orig_sr=sr, target_sr=16000), word_timestamps=True, language="en")[0] for w in s.words]
    phrases, cur = [], []
    for w in words:
        cur.append(w)
        if w.word.strip()[-1:] in ".,!?":
            phrases.append(cur)
            cur = []
    if cur:
        phrases.append(cur)
    cuts = [0] + [int((phrases[i][-1].end + phrases[i + 1][0].start) / 2 * sr) for i in range(len(phrases) - 1)] + [len(y)]
    opening_ends = words[-1].end * cfg["opening"]

    parts = []
    for i, ph in enumerate(phrases):
        seg = y[cuts[i]:cuts[i + 1]]
        wps = len(ph) / max(.05, ph[-1].end - ph[0].start)
        af = []
        if ph[0].start < opening_ends:
            t = min(1.0, cfg["pace"] / wps)
            if t < .99:
                af.append(f"atempo={max(t, cfg['slowest']):.4f}")
            if i < len(phrases) - 1:
                af.append(f"apad=pad_dur={cfg['breath']}")
        sf.write(work / "in.wav", seg, sr)
        ffmpeg(work / "in.wav", work / "out.wav", ",".join(af), sr)
        parts.append(sf.read(work / "out.wav", dtype="float32")[0])
        print(f"{ph[0].start:5.2f}s {wps:4.1f} w/s  {' '.join(af) or 'unchanged':38s} {''.join(w.word for w in ph)}")
    sf.write(work / "all.wav", np.concatenate(parts), sr)
    ffmpeg(work / "all.wav", ep / "voice.wav", "loudnorm=I=-15:TP=-1.5", sr)
    shutil.rmtree(work)
    print("wrote", ep / "voice.wav", "(unstyled original:", raw.name + ")")


if __name__ == "__main__":
    main()
