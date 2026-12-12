#!/bin/bash
# Ep 6 narration, earlier draft line set (kept as a second example of the
# D-E-F cue naming: LD/LE/LF = letter, Wdog/Wegg/Wfrog = word, lD2/lE2/lF2 = sentence).
set -euo pipefail
cd "$(dirname "$0")"
T="${EDGE_TTS:-edge-tts}"
D="${BLOX_EP_DIR:-.}"
V="--voice en-US-AnaNeural --rate=-8%"
$T $V --text "Phonics egg time!" --write-media "$D/l1.mp3"
for L in D E F; do $T $V --text "$L" --write-media "$D/L$L.mp3"; done
$T $V --text "Dog!" --write-media "$D/Wdog.mp3"
$T $V --text "Egg!" --write-media "$D/Wegg.mp3"
$T $V --text "Frog!" --write-media "$D/Wfrog.mp3"
$T $V --text "D is for dog!" --write-media "$D/lD2.mp3"
$T $V --text "E is for egg!" --write-media "$D/lE2.mp3"
$T $V --text "F is for frog!" --write-media "$D/lF2.mp3"
$T $V --text "Whoa!" --write-media "$D/lE3.mp3"
$T $V --text "Coco!" --write-media "$D/lD3.mp3"
for f in l1 LD LE LF Wdog Wegg Wfrog lD2 lE2 lF2 lE3 lD3; do
  printf "%s " "$f"
  ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$D/$f.mp3"
done
