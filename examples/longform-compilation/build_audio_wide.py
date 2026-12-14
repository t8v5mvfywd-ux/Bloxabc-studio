#!/usr/bin/env python3
"""Audio timeline for a config-driven 16:9 compilation (render_wide.py's twin).

Reads the same config as render_wide.py (BLOX_WIDE_CFG, default wide.json), so the
audio lines up with the picture segment for segment: intro / chapter bumper / episode /
outro. Writes $BLOX_LF_DIR/audio/<audio_mix>, which `render_wide.py mux` picks up.

usage:
    BLOX_WIDE_CFG=phonics_wide.json python3 build_audio_wide.py          # build the mix
    BLOX_WIDE_CFG=phonics_wide.json python3 build_audio_wide.py plan     # print timeline + chapters

env:
    BLOX_LF_DIR     work dir holding audio/, assets/ (default: .)
    BLOX_MEDIA_DIR  episode mp4 files named in each chapter's "file" (default: $BLOX_LF_DIR/media)
    BLOX_VLIB_DIR   engine/ (default: ../../engine)
    BLOX_BGM        BGM mp3 (default: $BLOX_LF_DIR/assets/bgm_new.mp3)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("BLOX_LF_DIR", ".")
MEDIA = os.environ.get("BLOX_MEDIA_DIR", os.path.join(ROOT, "media"))
VLIB = os.environ.get("BLOX_VLIB_DIR", os.path.abspath(os.path.join(HERE, "..", "..", "engine")))
sys.path.insert(0, VLIB)

import audiolib as A  # noqa: E402

CFG_PATH = os.environ.get("BLOX_WIDE_CFG", "wide.json")
if not os.path.isabs(CFG_PATH):
    CFG_PATH = os.path.join(HERE, CFG_PATH)
CFG = json.load(open(CFG_PATH, encoding="utf-8"))

SR = A.SR
TARGET_LUFS = -14.0
T = CFG["timing"]
INTRO_D, CARD_D, EP_D, OUTRO_D = T["intro_s"], T["chapter_bumper_s"], T["episode_s"], T["outro_s"]


def timeline():
    """Same rule as render_wide.build_timeline()."""
    segs = [dict(kind="intro", dur=INTRO_D)]
    chs = CFG["chapters"]
    for i, ch in enumerate(chs):
        if i:
            segs.append(dict(kind="card", ch=ch["n"], dur=ch.get("card_s", CARD_D)))
        segs.append(dict(kind="ep", n=ch["n"], dur=EP_D))
    segs.append(dict(kind="outro", dur=OUTRO_D))
    t = 0.0
    for s in segs:
        s["start"] = round(t, 3)
        t += s["dur"]
    return segs, round(t, 3)


SEGS, TOTAL = timeline()
CH = {c["n"]: c for c in CFG["chapters"]}


def mmss(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def ramp(n, up=True, length=0.2):
    k = min(n, max(1, int(length * SR)))
    v = np.ones(n, np.float32)
    v[:k] = np.linspace(0, 1, k) if up else v[:k]
    if not up:
        v[-k:] = np.linspace(1, 0, k)
    return v


def decode(path, dur=None):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le",
                          "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    if dur is not None:
        n = int(dur * SR)
        a = np.pad(a, ((0, max(0, n - len(a))), (0, 0)))[:n]
    return a


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
                        "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    txt = r.stderr
    return float(json.loads(txt[txt.rfind("{"):txt.rfind("}") + 1])["input_i"])


def bgm_bed(dur, start=33.0, level_db=-20.0, fade_in=0.15, fade_out=0.5):
    n = int(dur * SR)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start}", "-t", f"{dur}",
                          "-i", os.environ.get("BLOX_BGM", os.path.join(ROOT, "assets", "bgm_new.mp3")),
                          "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    b = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    b = np.pad(b, ((0, max(0, n - len(b))), (0, 0)))[:n]
    b = b * (10 ** (level_db / 20) / max(1e-9, np.sqrt(np.mean(b ** 2))))
    b *= ramp(n, True, fade_in)[:, None]
    b *= ramp(n, False, fade_out)[:, None]
    return b


def place(buf, t, sig, gain=1.0):
    i = int(round(t * SR))
    if i >= len(buf):
        return
    if sig.ndim == 1:
        sig = np.stack([sig, sig], 1)
    n = min(len(sig), len(buf) - i)
    buf[i:i + n] += sig[:n] * gain


def vo(name):
    return A.to_rms(A.clip(os.path.join(ROOT, "audio", name)), -16.0)


def build():
    out = np.zeros((int(TOTAL * SR), 2), np.float32)
    au = CFG.get("audio", {})
    gains = {}
    for s in SEGS:
        t = s["start"]
        if s["kind"] == "intro":
            place(out, t, bgm_bed(s["dur"], 33.0, -20.0, 0.10, 0.45))
            place(out, t, A.whoosh(0.5, rev=False, seed=5), 0.55)
            place(out, t + 0.03, A.chime(1.4), 0.40)
            place(out, t + 0.22, vo(au.get("intro_tts", "tts_intro_a.mp3")), 1.0)
            place(out, t + 1.85, A.pop(880), 0.30)
            place(out, t + 2.05, A.sparkle(0.7, 4), 0.28)
            place(out, t + s["dur"] - 0.35, A.ding(1318.5, 0.45), 0.30)
        elif s["kind"] == "card":
            ch = CH[s["ch"]]
            place(out, t - 0.12, A.whoosh(0.50, rev=True, seed=7), 0.50)
            place(out, t, A.whoosh(0.40, rev=True, seed=7), 0.42)
            place(out, t + 0.04, A.pop(820), 0.35)
            place(out, t + 0.16, A.ding(1568.0, 0.55), 0.32)
            place(out, t + 0.30, A.sparkle(0.45, 9), 0.20)
            if ch.get("card_tts"):          # longer bumper with a spoken line (e.g. "Round two!")
                place(out, t, bgm_bed(s["dur"], 33.0, -22.0, 0.10, 0.30))
                place(out, t + 0.35, vo(ch["card_tts"]), 1.0)
            place(out, t + s["dur"] - 0.28, A.whoosh(0.42, rev=False, seed=13), 0.34)
            place(out, t + s["dur"] - 0.22, A.ding(1046.5, 0.5), 0.22)
        elif s["kind"] == "ep":
            ch = CH[s["n"]]
            src = os.path.join(MEDIA, ch["file"])
            if src not in gains:
                gains[src] = 10 ** ((TARGET_LUFS - lufs(src)) / 20)
            a = decode(src, EP_D) * gains[src]
            a *= ramp(len(a), True, 0.10)[:, None]
            a *= ramp(len(a), False, 0.25)[:, None]
            place(out, t, a, 1.0)
        else:
            place(out, t, bgm_bed(s["dur"], 33.0, -20.0, 0.25, 1.1))
            place(out, t, A.whoosh(0.45, rev=False, seed=11), 0.40)
            place(out, t + 0.05, A.chime(1.4), 0.30)
            place(out, t + 0.20, vo(au.get("outro_tts", "tts_outro_a.mp3")), 1.0)
            place(out, t + s["dur"] - 0.75, A.dingdong(1.1), 0.42)
            place(out, t + s["dur"] - 0.60, A.sparkle(0.6, 3), 0.22)

    peak = float(np.abs(out).max())
    if peak > 0.99:
        out = out / peak * 0.99
    os.makedirs(os.path.join(ROOT, "audio"), exist_ok=True)
    path = os.path.join(ROOT, "audio", CFG.get("audio_mix", "mix_master.wav"))
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
    print("wrote", path, f"{len(out) / SR:.2f}s")


def plan():
    for s in SEGS:
        label = s["kind"] if s["kind"] in ("intro", "outro") else \
            f'{s["kind"]} ch{s.get("n", s.get("ch"))} {CH[s.get("n", s.get("ch"))]["title"]}'
        print(f'{s["start"]:7.2f}  {s["dur"]:5.2f}  {label}')
    print("total", TOTAL, mmss(TOTAL))
    print("\nYouTube chapters:")
    first = True
    for s in SEGS:
        if s["kind"] == "ep":
            ch = CH[s["n"]]
            t = 0 if first else s["start"]
            rnd = f'Round {ch.get("round", 1)} · ' if any(c.get("round") for c in CFG["chapters"]) else ""
            print(f'{mmss(t)} {rnd}{ch["title"]}')
            first = False


if __name__ == "__main__":
    (plan if (sys.argv[1:] or ["build"])[0] == "plan" else build)()
