#!/bin/bash
# BloxABC 롱폼 합본 빌드 — 사용법은 같은 폴더의 README.md 참고
#   WORK=/path/to/longform-work bash build.sh landscape
#   WORK=/path/to/longform-work bash build.sh portrait
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
WORK="${WORK:-$PWD}"
export BLOX_LF_DIR="$WORK"
export BLOX_MEDIA_DIR="${BLOX_MEDIA_DIR:-$WORK/media}"
export BLOX_KEY_DIR="${BLOX_KEY_DIR:-$WORK/assets/key}"
export BLOX_FONT="${BLOX_FONT:-$WORK/assets/Baloo2.ttf}"
export BLOX_BGM="${BLOX_BGM:-$WORK/assets/bgm_new.mp3}"
export BLOX_VLIB_DIR="${BLOX_VLIB_DIR:-$DIR/../../engine}"

mkdir -p "$WORK/assets" "$WORK/segments" "$WORK/audio" "$WORK/out"

case "${1:-both}" in
  frames)
    python3 "$DIR/render.py"
    ;;
  audio)
    python3 "$DIR/build.py" audio
    ;;
  landscape)
    python3 "$DIR/render.py"
    python3 "$DIR/build.py" video
    python3 "$DIR/build.py" mux
    ;;
  portrait)
    python3 "$DIR/build.py" portrait
    python3 "$DIR/build.py" portrait_mux
    ;;
  both)
    python3 "$DIR/render.py"
    python3 "$DIR/build.py" video
    python3 "$DIR/build.py" audio
    python3 "$DIR/build.py" mux
    python3 "$DIR/build.py" portrait
    python3 "$DIR/build.py" portrait_mux
    ;;
  *)
    echo "usage: bash build.sh [frames|audio|landscape|portrait|both]" >&2
    exit 2
    ;;
esac
echo "done: $WORK/out"
