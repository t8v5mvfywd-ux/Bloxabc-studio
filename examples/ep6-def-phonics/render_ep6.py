#!/usr/bin/env python3
"""Ep 6 - D E F Phonics Egg (Phonics #2). Captions, badges, CTA, camera, FX.

Reference renderer for one episode. Copy this folder to start a new episode and
change SCENES / timings / CTA text.

Environment:
  BLOX_ROOT     repo root (default: two levels above this file)
  BLOX_EP_DIR   episode work dir holding base.mp4, *.mp3 and the render output
                (default: this file's folder)
  BLOX_FONT     font used for captions (default: $BLOX_ROOT/assets/Baloo2.ttf)
"""
import os, sys, math, random

ROOT = os.path.abspath(os.environ.get(
    "BLOX_ROOT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
EP_DIR = os.path.abspath(os.environ.get("BLOX_EP_DIR", os.path.dirname(os.path.abspath(__file__))))
BASE = os.path.join(EP_DIR, "base.mp4")

sys.path.insert(0, os.path.join(ROOT, "engine"))
import numpy as np
from PIL import Image, ImageDraw
import vlib as V
from vlib import (W, H, SS, Sprite, paste_sprite, make_element, make_line, make_badge,
                  make_glow, make_star, make_sunburst, ease_out_back, pop_in, camera,
                  apply_flash, emoji_img)

V.set_font(os.environ.get("BLOX_FONT", os.path.join(ROOT, "assets", "Baloo2.ttf")))

DUR = 19.0
CUTS = [4.0, 9.0, 14.0]
SCENES = [("D", "DOG", V.ORANGE), ("E", "EGG", V.PINK), ("F", "FROG", V.GREEN)]
LET_T = [4.26, 9.22, 14.20]
WORD_T = [5.20, 10.15, 15.10]
CTA_T = 17.05
HOOK_T = 0.28
HOOKL_T = [0.0, 0.10, 0.20]

S = {}


def build():
    # series badge + hook letters
    S["badge"] = make_badge("Phonics #2", 74, V.WHITE, (128, 72, 220, 245))
    S["hookletters"] = [make_element(l, 210, (255, 255, 255, 255), V.ORANGE if i == 0 else (V.GREEN if i == 1 else V.BLUE))
                        for i, l in enumerate(["D", "E", "F"])]
    S["hooklet_pos"] = [(W / 2 - 250, 490), (W / 2, 490), (W / 2 + 250, 490)]
    S["eggtime"] = make_element("Egg time!", 104, (255, 255, 255, 255), V.PURPLE)
    S["eggtime_pos"] = (W / 2 - 70, 700)
    S["egg_emoji"] = emoji_img("\U0001F95A", 118)
    S["letters"] = [make_element(l, 350, (255, 255, 255, 255), c) for l, _, c in SCENES]
    S["words"] = [make_element(w, 200, (255, 255, 255, 255), c) for _, w, c in SCENES]
    S["letter_pos"] = (W / 2, 390)
    S["word_pos"] = (W / 2, 1330)
    S["burst"] = [make_glow(520, (255, 224, 150, 150)), make_glow(500, (255, 196, 230, 150)),
                  make_glow(520, (170, 245, 190, 150))]
    S["star"] = make_star(120, (255, 255, 255, 255))
    S["star_warm"] = make_star(120, (255, 214, 80, 255))
    S["star_cool"] = make_star(120, (150, 235, 255, 255))
    S["star_pink"] = make_star(120, (255, 180, 220, 255))

    # CTA block
    S["cta1"] = make_element("Like & Follow", 90, (255, 255, 255, 255), V.PINK)
    S["cta2"] = make_element("to get smarter!", 64, (255, 255, 255, 255), V.PURPLE)
    S["cta3"] = make_element("Which egg? Comment!", 60, (255, 255, 255, 255), V.BLUE)
    S["cta_next"] = make_badge("Next: G H I", 46, V.WHITE, (60, 170, 90, 240))
    S["brain"] = emoji_img("\U0001F9E0", 74)
    S["point"] = emoji_img("\U0001F447", 64)
    S["heart"] = emoji_img("\u2764\ufe0f", 70)
    S["cta_w"] = [V.measure("Like & Follow", 90)[0], V.measure("to get smarter!", 64)[0],
                  V.measure("Which egg? Comment!", 60)[0]]
    return S


def zoom(t):
    z = 1.0
    if t < 4.0:
        z += 0.06 * (t / 4.0)
    else:
        base = 4.0 + 5.0 * min(2, int((t - 4.0) // 5.0))
        z += 0.055 * ((t - base) / 5.0) + 0.007 * math.sin(2 * math.pi * 0.5 * (t - base))
    for te, amp, rate in ((4.0, 0.16, 6.5), (5.10, 0.06, 9.0), (9.0, 0.18, 5.8),
                          (10.05, 0.06, 9.0), (14.0, 0.18, 5.8), (15.0, 0.06, 9.0)):
        lt = t - te
        if 0 <= lt < 1.2:
            z += amp * math.exp(-rate * lt)
    return max(1.0, z)


def shake(t):
    for c in CUTS:
        lt = t - c
        if 0 <= lt < 0.5:
            a = 9 * math.exp(-10 * lt)
            return a * math.sin(2 * math.pi * 9 * lt), a * 0.6 * math.cos(2 * math.pi * 7 * lt)
    return 0.0, 0.0


def flash(t):
    if t < 0.16:
        return (255, 255, 255, 0.26 * (1 - t / 0.16))
    for c, col in ((4.0, (255, 240, 205)), (9.0, (255, 226, 240)), (14.0, (214, 255, 220))):
        lt = t - c
        if 0 <= lt < 0.20:
            return (*col, 0.42 * (1 - lt / 0.20) ** 1.5)
    return None


CONF = None


def confetti_bursts():
    random.seed(11)
    bursts = []
    for t0, colors, n in ((WORD_T[0], [V.ORANGE, V.YELLOW, V.PINK, V.WHITE], 42),
                          (WORD_T[1], [V.PINK, V.PURPLE, V.WHITE, (255, 220, 240, 255)], 42),
                          (WORD_T[2], [V.GREEN, V.YELLOW, V.WHITE, (200, 255, 210, 255)], 42)):
        ps = []
        for _ in range(n):
            side = random.choice((-1, 1))
            ang = random.uniform(-math.pi * 0.75, -math.pi * 0.25) + (0 if side > 0 else math.pi)
            sp = random.uniform(300, 700)
            ps.append(dict(t0=t0, x=W / 2 + side * random.uniform(160, 330), y=1300 + random.uniform(-40, 30),
                           vx=math.cos(ang) * sp, vy=-abs(math.sin(ang)) * sp,
                           col=random.choice(colors), r=random.uniform(5, 12),
                           life=random.uniform(0.8, 1.4)))
        bursts.append(ps)
    return bursts


def draw(fr, t):
    global CONF
    base = camera(fr, t, zoom, shake)

    # glow burst behind each word
    for k, wt in enumerate(WORD_T):
        lt = t - wt
        if 0 <= lt < 1.4:
            kk = min(1.0, lt / 0.22)
            a = 1 - max(0.0, (lt - 0.9) / 0.5)
            sc = (0.55 + 0.45 * ease_out_back(kk)) * (1 + 0.03 * math.sin(2 * math.pi * 1.2 * lt))
            paste_sprite(base, Sprite(S["burst"][k], (0, 0), S["word_pos"], ss=1),
                         scale=sc, angle=8 * lt, alpha=a)

    # badge (whole video, small after hook, hidden under the CTA)
    if t < 4.0:
        pop_in(base, Sprite(*S["badge"], (W / 2, 250)), t, 0.0, 0.34, bob=3)
    elif t < CTA_T:
        paste_sprite(base, Sprite(*S["badge"], (W / 2, 92)), scale=0.62, alpha=0.95)

    # hook letters D E F + "Egg time!"
    if t < 4.0:
        for (img, anc), c, t0, l in zip(S["hookletters"], S["hooklet_pos"], HOOKL_T, "DEF"):
            pop_in(base, Sprite(img, anc, c), t, t0, 0.26, wob=8, bob=3)
        if t >= HOOK_T:
            pop_in(base, Sprite(*S["eggtime"], S["eggtime_pos"]), t, HOOK_T, 0.28, bob=4)
            lt = t - HOOK_T
            k = min(1.0, lt / 0.3)
            paste_sprite(base, Sprite(S["egg_emoji"], (0, 0), (W / 2 + 272, 700), ss=1),
                         scale=0.3 + 0.7 * ease_out_back(k), alpha=min(1.0, k * 1.6))

    # scene letters + words
    for k, (lt_, wt_) in enumerate(zip(LET_T, WORD_T)):
        end = CUTS[k + 1] if k + 1 < len(CUTS) else DUR
        if lt_ <= t < min(end, CTA_T - 0.02):
            pop_in(base, Sprite(*S["letters"][k], S["letter_pos"]), t, lt_, 0.28, wob=7, bob=3)
        if wt_ <= t < min(end - 0.05, CTA_T - 0.02):
            pop_in(base, Sprite(*S["words"][k], S["word_pos"]), t, wt_, 0.26, wob=6, bob=4)

    # letter sparkles
    for k, lt_ in enumerate(LET_T):
        dlt = t - lt_
        if 0 <= dlt < 0.5:
            kk = dlt / 0.5
            paste_sprite(base, Sprite(S["star"], (0, 0), (S["letter_pos"][0] + 200, S["letter_pos"][1] - 170), ss=1),
                         scale=0.3 + 0.7 * kk, alpha=(1 - kk) * 0.95, angle=25 * dlt)

    # sparkle rings at cuts
    for c0, key in ((4.0, "star_warm"), (9.0, "star_pink"), (14.0, "star_cool")):
        lt = t - c0
        if 0 <= lt < 0.55:
            kk = lt / 0.55
            for i in range(10):
                ang = 2 * math.pi * i / 10 + 0.3 + 0.6 * lt
                rad = 180 + 430 * (1 - (1 - kk) ** 2)
                x = W / 2 + math.cos(ang) * rad * 1.02
                y = 850 + math.sin(ang) * rad * 0.8
                paste_sprite(base, Sprite(S[key], (0, 0), (x, y), ss=1),
                             scale=0.35 + 0.45 * (1 - kk), alpha=(1 - kk) ** 0.9,
                             angle=30 * i + 180 * lt)

    # confetti on word reveals
    if CONF is None:
        CONF = confetti_bursts()
    d = ImageDraw.Draw(base)
    for burst in CONF:
        for p in burst:
            lt = t - p["t0"]
            if not (0 <= lt < p["life"]):
                continue
            x = p["x"] + p["vx"] * lt
            y = p["y"] + p["vy"] * lt + 0.5 * 980 * lt * lt
            a = max(0.0, 1 - lt / p["life"])
            r = p["r"] * (0.6 + 0.4 * a)
            d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(list(p["col"][:3]) + [int(255 * a)]))

    # CTA
    if t >= CTA_T:
        lt = t - CTA_T
        cx1 = W / 2 - 30
        pop_in(base, Sprite(*S["cta1"], (cx1, 300)), t, CTA_T, 0.26, wob=5, bob=4)
        k1 = min(1.0, lt / 0.3)
        paste_sprite(base, Sprite(S["heart"], (0, 0), (cx1 + S["cta_w"][0] / 2 + 70, 300), ss=1),
                     scale=0.3 + 0.7 * ease_out_back(k1), alpha=min(1, k1 * 1.5),
                     offset=(0, 3 * math.sin(2 * math.pi * 1.4 * lt)))
        cx2 = W / 2 - 20
        pop_in(base, Sprite(*S["cta2"], (cx2, 410)), t, CTA_T + 0.10, 0.24, bob=3)
        k2 = min(1.0, lt / 0.4)
        paste_sprite(base, Sprite(S["brain"], (0, 0), (cx2 + S["cta_w"][1] / 2 + 78, 410), ss=1),
                     scale=0.3 + 0.7 * ease_out_back(k2), alpha=min(1, k2 * 1.5))
        cx3 = W / 2 - 20
        pop_in(base, Sprite(*S["cta3"], (cx3, 510)), t, CTA_T + 0.20, 0.24, bob=3)
        k3 = min(1.0, lt / 0.5)
        paste_sprite(base, Sprite(S["point"], (0, 0), (cx3 + S["cta_w"][2] / 2 + 74, 515), ss=1),
                     scale=0.3 + 0.7 * ease_out_back(k3), alpha=min(1, k3 * 1.5),
                     offset=(0, 4 * math.sin(2 * math.pi * 1.6 * lt)))
        pop_in(base, Sprite(*S["cta_next"], (W / 2, 620)), t, CTA_T + 0.32, 0.26, wob=4, bob=3)

    return apply_flash(base, flash(t))


if __name__ == "__main__":
    build()
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        V.stills(BASE, os.path.join(EP_DIR, "still"),
                 [float(x) for x in sys.argv[2].split(",")], draw)
    else:
        out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(EP_DIR, "ep6_video.mp4")
        f0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0
        f1 = int(sys.argv[3]) if len(sys.argv) > 3 else None
        V.render(BASE, out, draw, int(DUR * V.FPS), f0, f1)
