"""Builds an episode's scene in Studio and captures it frame by frame.

    python render.py EPISODE stills     # ~10 checkpoint frames -> EPISODE/stills/
    python render.py EPISODE full       # every frame -> EPISODE/full/, then EPISODE/picture.mp4 (1080x1920, 30 fps)

EPISODE holds scene.luau, episode.py and words.json (from words.py). episode.py turns the word times into
event times (T); the scene receives them as __T__ and exposes _G.ITT_FRAME(t), which poses everything for
time t and returns the camera as 'x,y,z,lookX,lookY,lookZ'.

Studio must stay visible on screen the whole time: a hidden or covered window captures empty frames.
About 1.2 s per frame on an 8 GB Mac. Run it in the background and wait; do not poll.
"""
import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from episode_lib import load_episode  # noqa: E402
from studio import Studio, place_id  # noqa: E402

DEVICE = "InThisTown_1080x1920"
# 1920x1080 phone in Portrait at ActualResolution captures the full vertical frame (607x1080).
# FitToWindow only gives 297x528.
SETUP = f'''local v=game:GetService("StudioDeviceSimulatorService") local ok=false
for _,d in v:GetDeviceListAsync() do if d=="{DEVICE}" then ok=true end end
if not ok then v:CreateDeviceAsync({{Name="{DEVICE}",Width=1920,Height=1080,PixelDensity=400,DeviceForm=Enum.DeviceForm.Phone}}) end
v:SetDeviceAsync("{DEVICE}") task.wait(.5) v:SetOrientationAsync(Enum.ScreenOrientation.Portrait) task.wait(.3)
v:SetScalingModeAsync(Enum.DeviceSimulatorScalingMode.ActualResolution) task.wait(.6)
settings().Rendering.EditQualityLevel=Enum.QualityLevel.Level21 return tostring(workspace.CurrentCamera.ViewportSize)'''
RESET = '''local v=game:GetService("StudioDeviceSimulatorService")
pcall(function() v:SetScalingModeAsync(Enum.DeviceSimulatorScalingMode.FitToWindow) end) v:StopSimulationAsync()
workspace.CurrentCamera.CameraType=Enum.CameraType.Fixed settings().Rendering.EditQualityLevel=Enum.QualityLevel.Automatic return 1'''


def encode(frames: Path, out: Path, fps: int):
    ff = shutil.which("ffmpeg")
    if not ff:
        raise SystemExit("ffmpeg not on PATH")
    subprocess.run([ff, "-v", "error", "-y", "-framerate", str(fps), "-i", str(frames / "%04d.jpg"),
                    "-vf", "scale=1080:1920:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "16",
                    "-preset", "slow", str(out)], check=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("episode")
    p.add_argument("mode", choices=["stills", "full"])
    p.add_argument("--place", help="filming place id (default: $ROBLOX_FILM_PLACE)")
    a = p.parse_args()
    ep = Path(a.episode).resolve()
    E, T, dur = load_episode(ep)
    fps = getattr(E, "FPS", 30)
    pid = place_id(a.place)
    src = (ep / "scene.luau").read_text().replace("__PLACE__", str(pid)) \
        .replace("__T__", "{" + ",".join(f"{k}={v:.3f}" for k, v in T.items()) + "}")
    ts = E.stills(T) if a.mode == "stills" else [i / fps for i in range(int(dur * fps))]
    out = ep / a.mode
    out.mkdir(exist_ok=True)
    print(T, len(ts), "frames")
    s = Studio(pid)
    try:
        print(s.luau(src))
        print("viewport", s.luau(SETUP))
        # warm-up: GUI changes show one capture late, so the first captures are thrown away
        for _ in range(4):
            s.shot(s.luau(f"return _G.ITT_FRAME({ts[0]})"), str(ep / "warm.jpg"))
            time.sleep(.4)
        os.remove(ep / "warm.jpg")
        t0 = time.time()
        for i, t in enumerate(ts):
            s.shot(s.luau(f"return _G.ITT_FRAME({t:.4f})"), str(out / f"{i:04d}.jpg"))
        print(len(ts), "frames", round((time.time() - t0) / len(ts), 2), "s/frame")
    finally:
        s.luau(RESET)
        s.close()
    if a.mode == "full":
        encode(out, ep / "picture.mp4", fps)
        print("wrote", ep / "picture.mp4")


if __name__ == "__main__":
    main()
