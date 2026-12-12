#!/bin/bash
# Ep 6 narration lines (en-US-AnaNeural, slightly slowed child voice).
# Writes the mp3 files next to this script so mix_audio.py can pick them up.
# EDGE_TTS: path to the edge-tts binary (default: whatever is on PATH).
set -euo pipefail
cd "$(dirname "$0")"
T="${EDGE_TTS:-edge-tts}"
D="${BLOX_EP_DIR:-.}"
V="--voice en-US-AnaNeural --rate=-8%"
$T $V --text "D, E, F! Phonics egg time!" --write-media "$D/l1.mp3"
$T $V --text "D! D! Dog!" --write-media "$D/lD1.mp3"
$T $V --text "D is for dog!" --write-media "$D/lD2.mp3"
$T $V --text "Not you, Coco!" --write-media "$D/lD3.mp3"
$T $V --text "E! E! Egg!" --write-media "$D/lE1.mp3"
$T $V --text "E is for egg!" --write-media "$D/lE2.mp3"
$T $V --text "Another egg?" --write-media "$D/lE3.mp3"
$T $V --text "F! F! Frog!" --write-media "$D/lF1.mp3"
$T $V --text "F is for frog!" --write-media "$D/lF2.mp3"
$T $V --text "Like and follow for more!" --write-media "$D/lF3.mp3"
for f in l1 lD1 lD2 lD3 lE1 lE2 lE3 lF1 lF2 lF3; do
  printf "%s " "$f"
  ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$D/$f.mp3"
done
