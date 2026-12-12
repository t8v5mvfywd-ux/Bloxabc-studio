#!/usr/bin/env python3
"""Ep 6 audio: child narration, egg/crack/pop SFX, ducked upbeat BGM.

Narration mp3s come from tts.sh / tts2.sh, BGM from bgm_new.mp3, and base.mp4
supplies the quiet room ambience. Env: BLOX_ROOT, BLOX_EP_DIR (see render_ep6.py).
"""
import os, sys

ROOT = os.path.abspath(os.environ.get(
    "BLOX_ROOT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
EP_DIR = os.path.abspath(os.environ.get("BLOX_EP_DIR", os.path.dirname(os.path.abspath(__file__))))

sys.path.insert(0, os.path.join(ROOT, "engine"))
import numpy as np
import audiolib as A

V = EP_DIR + os.sep
L = lambda n: A.clip(V + n + ".mp3")

narr = [
    (0.40, L("LD")), (0.72, L("LE")), (1.04, L("LF")), (1.52, L("l1")),
    (4.20, L("LD")), (4.56, L("LD")), (4.92, L("Wdog")), (5.95, L("lD2")), (8.10, L("lD3")),
    (9.18, L("LE")), (9.54, L("LE")), (9.90, L("Wegg")), (11.05, L("lE2")), (13.10, L("lE3")),
    (14.18, L("LF")), (14.54, L("LF")), (14.90, L("Wfrog")), (15.95, L("lF2")),
]

sfx = [
    (0.00, A.whoosh(0.42), 0.55), (0.30, A.pop(820), 0.45),
    (0.62, A.ding(1046.5, 0.4), 0.30), (0.94, A.ding(1318.5, 0.4), 0.30),
    (1.50, A.sparkle(0.7, 5), 0.30),
    (3.98, A.whoosh(0.44, rev=True), 0.60), (4.10, A.crack(0.5), 0.75),
    (4.24, A.pop(700), 0.42), (4.56, A.boing(200, 0.45, 1.1, up=True), 0.34),
    (4.92, A.pop(880), 0.4), (5.20, A.sparkle(0.6, 7), 0.26),
    (8.15, A.giggle(0.6), 0.42),
    (8.98, A.whoosh(0.40), 0.55), (9.06, A.crack(0.45, 13), 0.7),
    (9.24, A.bloop(520, 300, 0.28), 0.36), (9.54, A.bloop(460, 700, 0.18), 0.3),
    (9.90, A.pop(760), 0.38), (10.15, A.sparkle(0.6, 9), 0.26),
    (13.10, A.boing(260, 0.5, 1.3, up=True), 0.42),
    (13.98, A.whoosh(0.42), 0.58), (14.05, A.splash(0.5), 0.55),
    (14.18, A.boing(180, 0.55, 1.2, up=True), 0.42), (14.54, A.bloop(700, 1100, 0.15), 0.3),
    (14.90, A.pop(900), 0.4), (15.10, A.sparkle(0.7, 12), 0.28),
    (17.05, A.pop(680), 0.36), (17.45, A.chime(1.0), 0.30),
    (18.25, A.dingdong(1.1), 0.55), (18.60, A.sparkle(0.5, 15), 0.22),
]

if __name__ == "__main__":
    A.mix(narr, sfx, V + "mix_v2.wav", base_path=V + "base.mp4", bgm_path=V + "bgm_new.mp3",
          dur=19.0, bgm_start=9.0)
