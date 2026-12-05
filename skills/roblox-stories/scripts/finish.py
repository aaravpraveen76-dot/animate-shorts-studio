"""Finishes an episode with OpenMontage: mixes voice and sound effects, burns word-by-word captions, raises
the loudness. It never touches the picture: no retiming, reordering or regenerating shots.

    $OPENMONTAGE_DIR/.venv/bin/python finish.py EPISODE     # -> EPISODE/final.mp4

Needs EPISODE/picture.mp4 (render.py full), voice.wav, words.json, sfx/*.wav (sounds.py) and episode.py.
OpenMontage (AGPL-3.0) is not bundled: setup.sh clones it. Ask the user before running it, every time.
Close Roblox Studio first on an 8 GB machine: the caption render needs the memory.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from episode_lib import load_episode  # noqa: E402

OM = Path(os.environ.get("OPENMONTAGE_DIR", Path.home() / ".cache/roblox-stories/OpenMontage"))
if not (OM / "tools").exists():
    raise SystemExit(f"OpenMontage not found at {OM}; run setup.sh or set OPENMONTAGE_DIR")
sys.path.insert(0, str(OM))
from tools.audio.audio_mixer import AudioMixer  # noqa: E402
from tools.video.remotion_caption_burn import RemotionCaptionBurn  # noqa: E402

TARGET_LUFS = -15      # the mixer's output lands low
CAPTIONS = dict(words_per_page=3, font_size=88, highlight_color="#FFD83D")
STYLE = dict(bottomOffset=470, backgroundColor="transparent", textStyle=dict(fontWeight=900),
             wordStyle=dict(WebkitTextStroke="10px #000", paintOrder="stroke fill"),
             inactiveWordStyle=dict(color="#FFFFFF"))


def ffmpeg(*args):
    subprocess.run([shutil.which("ffmpeg") or "ffmpeg", "-v", "error", "-y", *args], check=True)


def loudness(path: Path) -> float:
    r = subprocess.run([shutil.which("ffmpeg") or "ffmpeg", "-hide_banner", "-i", str(path), "-map", "0:a",
                        "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])


def main():
    ep = Path(sys.argv[1]).resolve()
    E, T, dur = load_episode(ep)
    words = json.loads((ep / "words.json").read_text())

    tracks = [dict(path=str(ep / "voice.wav"), role="speech", start_seconds=E.OFF, volume=1)]
    tracks += [dict(path=str(ep / "sfx" / f"{n}.wav"), role="sfx", start_seconds=s, volume=v) for n, s, v in E.cues(T)]
    m = AudioMixer().execute(dict(operation="mix", output_path=str(ep / "mix.wav"), normalize=True, tracks=tracks))
    if not m.success:
        raise SystemExit(f"mix failed: {m.error}")

    ffmpeg("-i", str(ep / "picture.mp4"), "-i", str(ep / "mix.wav"), "-filter_complex", f"[1:a]apad=whole_dur={dur}[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-t", f"{dur:.3f}", str(ep / "_with_audio.mp4"))

    # captions go in through caption_props.words so a page never crosses a sentence;
    # each page starts 0.1 s early to cover its fade-in
    seg = [{"words": [dict(word=w["word"], start=w["start"] + E.OFF, end=w["end"] + E.OFF) for w in words]}]
    cw, first = [], True
    for i, w in enumerate(words):
        cw.append(dict(word=w["word"], startMs=round((w["start"] + E.OFF - (.1 if first else 0)) * 1000),
                       endMs=round((w["end"] + E.OFF) * 1000), pageBreakAfter=i in E.PAGE_BREAKS))
        first = i in E.PAGE_BREAKS
    r = RemotionCaptionBurn().execute(dict(input_path=str(ep / "_with_audio.mp4"), output_path=str(ep / "_captioned.mp4"),
                                           segments=seg, caption_props=dict(words=cw, **STYLE), **CAPTIONS))
    if not r.success:
        raise SystemExit(f"caption burn failed: {r.error}")

    gain = TARGET_LUFS - loudness(ep / "_captioned.mp4")
    ffmpeg("-i", str(ep / "_captioned.mp4"), "-c:v", "copy", "-af", f"volume={gain:.2f}dB",
           "-c:a", "aac", "-b:a", "192k", str(ep / "final.mp4"))
    print(f"wrote {ep / 'final.mp4'} ({dur:.2f} s, loudness +{gain:.1f} dB to {TARGET_LUFS} LUFS)")


if __name__ == "__main__":
    main()
