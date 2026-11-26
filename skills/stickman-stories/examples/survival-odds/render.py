"""Render an episode to MP4.

    python -I render.py car-in-lake [--from 12 --to 18] [--still 14.2]

--still writes one PNG (fast checks); --from/--to renders a slice.
Music: drop a track in ../Music/ and pass --music <file>; it is ducked under the voice.
"""
from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent                      # episodes live in folders next to this file
sys.path.insert(0, str(HERE.parents[1] / "scripts"))        # the skill's engine.py and sfx.py
import engine  # noqa: E402
import sfx  # noqa: E402

try:
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:
    FF = "ffmpeg"


def load(ep: str):
    spec = importlib.util.spec_from_file_location("episode", HERE / ep / "episode.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def soundtrack(ep, mod, music: str | None) -> np.ndarray:
    voice, sr = sf.read(HERE / ep / "voice.wav", dtype="float32")
    assert sr == sfx.SR, sr
    n = int((mod.DURATION + 0.2) * sr)
    v = np.zeros(n, np.float32)
    v[: len(voice)] = voice[:n]
    fx = np.zeros(n, np.float32)
    for at, name, gain in mod.sound_cues():
        sfx.place(fx, getattr(sfx, name)() if isinstance(name, str) else name, at, gain)
    k = int(0.2 * sr)                                       # effects dip while the voice speaks
    talking = np.convolve((np.abs(v) > 0.02).astype(np.float32), np.ones(k) / k, mode="same")
    fx_gain = 0.24 * (1 - 0.5 * np.clip(talking * 3, 0, 1))
    mix = v + fx * fx_gain
    if music:
        m, msr = sf.read(music, dtype="float32", always_2d=True)
        m = m.mean(axis=1)
        if msr != sr:
            idx = np.round(np.arange(0, len(m), msr / sr)).astype(int).clip(0, len(m) - 1)
            m = m[idx]
        m = np.tile(m, int(np.ceil(n / len(m))))[:n]
        level = np.abs(v)                                  # duck under the voice
        k = int(0.25 * sr)
        smooth = np.convolve(level, np.ones(k) / k, mode="same")
        duck = np.where(smooth > 0.01, 0.12, 0.28)
        duck = np.convolve(duck, np.ones(k) / k, mode="same")
        mix = mix + m * duck * mod.music_gain(np.arange(n) / sr)
    peak = np.max(np.abs(mix))
    return (mix / peak * 0.95 if peak > 0.95 else mix).astype(np.float32)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("ep")
    p.add_argument("--still", type=float)
    p.add_argument("--from", dest="t0", type=float, default=0.0)
    p.add_argument("--to", dest="t1", type=float)
    p.add_argument("--music")
    p.add_argument("--out")
    a = p.parse_args()
    mod = load(a.ep)
    surf, arr = engine.new_surface()
    c = surf.getCanvas()

    if a.still is not None:
        c.clear(0xFF000000)
        mod.draw_frame(c, a.still)
        out = a.out or str(HERE / a.ep / f"still_{a.still:05.2f}.png")
        surf.makeImageSnapshot().save(out)
        print(out)
        return

    t1 = a.t1 if a.t1 is not None else mod.DURATION
    out = Path(a.out or HERE / a.ep / "render.mp4")
    audio = soundtrack(a.ep, mod, a.music)
    wav = HERE / a.ep / "_mix.wav"
    sf.write(wav, audio[int(a.t0 * sfx.SR): int(t1 * sfx.SR)], sfx.SR)
    cmd = [FF, "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{engine.W}x{engine.H}",
           "-r", str(engine.FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    frames = range(int(a.t0 * engine.FPS), int(t1 * engine.FPS))
    t0 = time.time()
    for k, i in enumerate(frames):
        c.clear(0xFF000000)
        mod.draw_frame(c, i / engine.FPS)
        ff.stdin.write(arr.tobytes())
        if k % 150 == 0:
            print(f"  frame {i} ({i / engine.FPS:.1f}s)  {time.time() - t0:.0f}s elapsed", flush=True)
    ff.stdin.close()
    ff.wait()
    print(f"{out}  {len(frames)} frames in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
