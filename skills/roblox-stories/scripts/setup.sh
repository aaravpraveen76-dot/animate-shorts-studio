#!/usr/bin/env bash
# One-time setup for roblox-stories.
#   voice + word times: stickman-stories' setup (Qwen3-TTS + faster-whisper), shared, not duplicated
#   finishing:          OpenMontage (AGPL-3.0, third-party), cloned at a pinned commit into
#                       ~/.cache/roblox-stories/OpenMontage, with its Python venv and Remotion composer
#                       (about 1 GB). Needs git, Python 3.11, Node 22 and ffmpeg on PATH.
# This downloads and installs third-party code: ask the user first, every time.
# Usage: bash setup.sh [voice|finish|all]   (default all)
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
ROOT="${ROBLOX_STORIES_HOME:-$HOME/.cache/roblox-stories}"
OM="${OPENMONTAGE_DIR:-$ROOT/OpenMontage}"
PIN=2e003e65fa99a0f329478a2c1cdcf26bc481933a   # the commit the finishing step was tested with
WHAT="${1:-all}"
mkdir -p "$ROOT"

if [[ "$WHAT" == voice || "$WHAT" == all ]]; then
  bash "$HERE/../../stickman-stories/scripts/setup.sh" all
  ANIM="${STICKMAN_HOME:-$HOME/.cache/stickman-stories}/anim/bin/python"
  if command -v uv >/dev/null; then uv pip install -q --python "$ANIM" librosa; else "$ANIM" -m pip install -q librosa; fi  # narrator_style.py
fi
if [[ "$WHAT" == finish || "$WHAT" == all ]]; then
  if [[ ! -d "$OM/.git" ]]; then
    git clone https://github.com/OpenMontageInc/OpenMontage.git "$OM"
  fi
  git -C "$OM" fetch -q origin && git -C "$OM" checkout -q "$PIN"
  (cd "$OM" && make install && cd remotion-composer && npm install)
fi
echo "Done. Finish with: $OM/.venv/bin/python $HERE/finish.py EPISODE"
