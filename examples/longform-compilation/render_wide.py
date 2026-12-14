"""BloxABC longform — full-frame 16:9 renderer.

Rebuilds the 9-chapter compilation as a real widescreen longform: every shot is a
wide 16:9 plate (AI-outpainted from the approved 9:16 episode frame, on-screen text
removed), animated with a slow push + drift, with brand sticker captions inside the
16:9 safe area. Intro / chapter bumpers / outro are full-frame too — no side panels.

usage:
    python3 render_wide.py stills 3.2 30 62.5      # review stills (jpg)
    python3 render_wide.py video                   # out/picture_w.mp4 (silent)
    python3 render_wide.py mux                     # out/bloxabc_compilation_wide_raw.mp4

env:
    BLOX_LF_DIR     work dir holding assets/, audio/ (default: .)
    BLOX_WIDE_DIR   dir holding plates/ (default: $BLOX_LF_DIR/wide)
    BLOX_FONT       Baloo2.ttf path (default: $BLOX_LF_DIR/assets/Baloo2.ttf)
    BLOX_WIDE_CFG   compilation config json (default: wide.json next to this file)
                    e.g. BLOX_WIDE_CFG=phonics_wide.json for the Phonics Egg A~O compilation
"""
from __future__ import annotations

import json
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("BLOX_LF_DIR", ".")
WIDE = os.environ.get("BLOX_WIDE_DIR", os.path.join(ROOT, "wide"))
FONT_PATH = os.environ.get("BLOX_FONT", os.path.join(ROOT, "assets", "Baloo2.ttf"))
CFG_PATH = os.environ.get("BLOX_WIDE_CFG", "wide.json")
if not os.path.isabs(CFG_PATH):
    CFG_PATH = os.path.join(HERE, CFG_PATH)
CFG = json.load(open(CFG_PATH, encoding="utf-8"))
OUT_STEM = CFG.get("output_stem", "bloxabc_compilation_wide")

W, H, FPS = 1920, 1080, 30
SS = 2                       # supersample factor for text sprites
PLATE_ZOOM_MAX = 1.12        # plates are pre-scaled to W*this x H*this

INK = tuple(CFG["palette"]["ink"])
CREAM = (255, 250, 240)
DARK = (30, 18, 8)
WHITE = (255, 255, 255)

INTRO_D = CFG["timing"]["intro_s"]
CARD_D = CFG["timing"]["chapter_bumper_s"]
EP_D = CFG["timing"]["episode_s"]
OUTRO_D = CFG["timing"]["outro_s"]


def col(name):
    if isinstance(name, (list, tuple)):
        return tuple(name)
    return tuple(CFG["palette"][name])


# ------------------------------------------------------------------ easing
def clamp01(x):
    return max(0.0, min(1.0, x))


def ease_out_back(t, s=1.9):
    t = clamp01(t)
    return 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2


def ease_out_cubic(t):
    t = clamp01(t)
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = clamp01(t)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------- fonts
_fonts: dict = {}


def font(size, weight=800):
    key = (size, weight)
    if key not in _fonts:
        f = ImageFont.truetype(FONT_PATH, size)
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            try:
                f.set_variation_by_name("ExtraBold")
            except Exception:
                pass
        _fonts[key] = f
    return _fonts[key]


_meas = ImageDraw.Draw(Image.new("RGBA", (8, 8)))


def measure(text, size, stroke=0):
    f = font(size)
    bb = _meas.textbbox((0, 0), text, font=f, stroke_width=stroke)
    return bb[2] - bb[0], bb[3] - bb[1], bb


def draw_word(d, xy, text, fnt, main, outline, shadow=True, anchor="la"):
    """kept for compatibility — prefer part_sprite (rim union keeps counters open)"""
    x, y = xy
    d.text((x, y), text, font=fnt, anchor=anchor, fill=main)


def _ring(mask, r):
    """Union of the mask shifted around a circle of radius r — a clean rim."""
    if r <= 0:
        return mask.copy()
    out = mask.copy()
    n = max(16, int(r * 2.0))
    for i in range(n):
        a = 2 * math.pi * i / n
        out.paste(255, (int(round(r * math.cos(a))), int(round(r * math.sin(a)))), mask)
    return out


class Sprite:
    """Pre-rendered element; positioned by the centre of its ink."""

    def __init__(self, img, anchor=None, ss=SS):
        self.img = img
        self.anchor = anchor or (img.width / 2, img.height / 2)
        self.base = 1.0 / ss          # sprite px -> canvas px at scale 1.0


def part_sprite(text, size, fill, outline):
    """One word: coloured face, coloured rim, dark outer rim — counters stay open."""
    f = font(size * SS)
    r_rim = max(2, int(round(size * SS * 0.048)))
    r_out = max(r_rim + 2, int(round(size * SS * 0.098)))
    bb = _meas.textbbox((0, 0), text, font=f, anchor="ls")
    pad = r_out + int(size * SS * 0.06) + 2
    w = int(bb[2] - bb[0]) + pad * 2
    h = int(bb[3] - bb[1]) + pad * 2
    glyph = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glyph).text((pad - bb[0], pad - bb[1]), text, font=f, fill=255,
                               anchor="ls")
    m_out = _ring(glyph, r_out)
    m_rim = _ring(glyph, r_rim)

    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # soft drop shadow
    sh = Image.new("RGBA", (w, h), DARK + (0,))
    sh.putalpha(m_out.point(lambda v: int(v * 0.34)))
    img.alpha_composite(sh, (0, int(size * SS * 0.05)))
    lay = Image.new("RGBA", (w, h), DARK + (255,))
    lay.putalpha(m_out)
    img.alpha_composite(lay)
    lay = Image.new("RGBA", (w, h), tuple(outline) + (255,))
    lay.putalpha(m_rim)
    img.alpha_composite(lay)
    lay = Image.new("RGBA", (w, h), tuple(fill) + (255,))
    lay.putalpha(glyph)
    img.alpha_composite(lay)
    return img, int(pad - bb[1]), int(pad - bb[0]), int(bb[2] - bb[0])      # img, baseline_y, ink-left x, ink width


def line_sprite(parts, gap_ratio=0.16,
                chip=None, pad=(44, 26), tilt=0.0, radius=44):
    """parts: [(text, size, fill_colour, outline_colour)] -> Sprite"""
    imgs = []
    max_size = max(p[1] for p in parts)
    for text, size, fill, outline in parts:
        imgs.append(part_sprite(text, size, fill, outline))
    gap = int(max_size * SS * gap_ratio)
    total_w = sum(ink_w for _, _, _, ink_w in imgs) + gap * (len(imgs) - 1)
    base = max(b for _, b, _, _ in imgs)
    desc = max(im.height - b for im, b, _, _ in imgs)
    h = base + desc
    canvas = Image.new("RGBA", (total_w, h), (0, 0, 0, 0))
    x = 0
    for im, b, left, ink_w in imgs:
        canvas.alpha_composite(im, (int(x - left), int(base - b)))
        x += ink_w + gap
    if chip:
        canvas = chipify(canvas, col(chip), pad=pad, radius=radius)
    if tilt:
        canvas = canvas.rotate(tilt, resample=Image.BICUBIC, expand=True)
    return Sprite(canvas)


def chipify(inner, face, pad=(44, 26), radius=44, rim=INK, rim_w=None):
    """Rounded sticker plate behind a text sprite."""
    px, py = int(pad[0] * SS), int(pad[1] * SS)
    w, h = inner.width + px * 2, inner.height + py * 2
    out = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    rw = rim_w if rim_w is not None else int(9 * SS)
    rad = max(2, radius * SS // 2)
    d.rounded_rectangle([6, 6, 6 + w - 1, 6 + h - 1], radius=rad + rw, fill=tuple(rim) + (255,))
    d.rounded_rectangle([6 + rw, 6 + rw, 6 + w - 1 - rw, 6 + h - 1 - rw],
                        radius=rad, fill=tuple(face) + (255,))
    # gloss on the upper half (composited, never pasted)
    gloss = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(gloss).rounded_rectangle(
        [rw + 4, rw + 4, w - rw - 5, int(h * 0.47)], radius=max(2, rad // 2 + 6),
        fill=(255, 255, 255, 44))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([rw, rw, w - rw - 1, h - rw - 1],
                                           radius=rad, fill=255)
    gloss = Image.composite(gloss, Image.new("RGBA", (w, h), (0, 0, 0, 0)), mask)
    out.alpha_composite(gloss, (6, 6))
    out.alpha_composite(inner, (6 + px, 6 + py))
    return out


def text_sprite(text, size, fill, outline, chip=None, pad=(40, 20), radius=36):
    return line_sprite([(text, size, fill, outline)], chip=chip, pad=pad, radius=radius)


def tile_sprite(letter, size, face, letter_fill=WHITE):
    s = int(size * SS)
    pad = int(s * 0.12)
    img = Image.new("RGBA", (s + pad * 2 + 8, s + pad * 2 + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, 4 + s + pad * 2, 4 + s + pad * 2], radius=int(s * 0.30),
                        fill=INK)
    d.rounded_rectangle([4 + 9, 4 + 9, 4 + s + pad * 2 - 9, 4 + s + pad * 2 - 9],
                        radius=int(s * 0.26), fill=face)
    f = font(int(s * 0.72))
    bb = _meas.textbbox((0, 0), letter, font=f)
    d.text((4 + pad + s / 2 - (bb[2] + bb[0]) / 2, 4 + pad + s / 2 - (bb[3] + bb[1]) / 2),
           letter, font=f, fill=letter_fill)
    return Sprite(img)


def badge_sprite(text, size, face, fg=WHITE):
    f = font(int(size * SS * 0.9))
    bb = _meas.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    px, py = int(size * SS * 0.55), int(size * SS * 0.34)
    w, h = tw + px * 2, th + py * 2
    img = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, 4 + w, 4 + h], radius=h // 2, fill=INK)
    d.rounded_rectangle([4 + 7, 4 + 7, 4 + w - 7, 4 + h - 7], radius=h // 2 - 3, fill=face)
    d.text((4 + px - bb[0], 4 + py - bb[1]), text, font=f, fill=fg)
    return Sprite(img)


# --------------------------------------------------------------- placement
def paste(base, sp, cx, cy, scale=1.0, alpha=1.0, anchor="center", dy=0.0):
    """anchor: center | bottom | left-top | left-bottom | right-bottom"""
    k = scale * sp.base
    if k <= 0.005 or alpha <= 0.01:
        return
    img = sp.img
    if abs(k - 1.0) > 0.002:
        img = img.resize((max(1, int(img.width * k)), max(1, int(img.height * k))),
                         Image.LANCZOS)
    if alpha < 0.999:
        img = img.copy()
        img.putalpha(img.getchannel("A").point(lambda v: int(v * alpha)))
    ax = sp.anchor[0] * k
    ay = sp.anchor[1] * k
    if anchor == "center":
        x, y = cx - ax, cy - ay
    elif anchor == "bottom":
        x, y = cx - ax, cy - img.height
    elif anchor == "left-top":
        x, y = cx, cy
    elif anchor == "left-bottom":
        x, y = cx, cy - img.height
    elif anchor == "right-bottom":
        x, y = cx - img.width, cy - img.height
    else:
        raise ValueError(anchor)
    base.alpha_composite(img, (int(round(x)), int(round(y + dy))))


def pop(t, start, dur=0.34, s=1.9):
    p = clamp01((t - start) / dur)
    return 0.55 + 0.45 * ease_out_back(p, s), ease_out_cubic(min(1.0, p * 2.0))


# ------------------------------------------------------------------ plates
_plate_cache: dict = {}


def plate(name):
    """Load a plate pre-scaled to cover W*PLATE_ZOOM_MAX, lightly sharpened."""
    if name not in _plate_cache:
        p = os.path.join(WIDE, "plates", name)
        im = Image.open(p).convert("RGB")
        tw, th = int(W * PLATE_ZOOM_MAX), int(H * PLATE_ZOOM_MAX)
        sc = max(tw / im.width, th / im.height)
        im = im.resize((max(tw, int(im.width * sc)), max(th, int(im.height * sc))),
                       Image.LANCZOS)
        l, t = (im.width - tw) // 2, (im.height - th) // 2
        im = im.crop((l, t, l + tw, t + th))
        im = im.filter(ImageFilter.UnsharpMask(radius=2.4, percent=55, threshold=3))
        _plate_cache[name] = im
    return _plate_cache[name]


def plate_frame(name, zoom=1.0, dx=0.0, dy=0.0, blur=0.0, darken=0.0, scr=(255, 255, 255)):
    sp = plate(name)
    cw, ch = W / zoom, H / zoom
    cx = sp.width / 2 + dx
    cy = sp.height / 2 + dy
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    im = sp.transform((W, H), Image.EXTENT, box, resample=Image.BICUBIC)
    if blur > 0:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    if darken > 0:
        im = Image.blend(im, Image.new("RGB", (W, H), scr), darken)
    return im.convert("RGBA")


# ---------------------------------------------------------------- timeline
def build_timeline():
    segs = [dict(kind="intro", dur=INTRO_D)]
    chs = CFG["chapters"]
    for i, ch in enumerate(chs):
        if i:
            segs.append(dict(kind="card", ch=chs[i]["n"], dur=chs[i].get("card_s", CARD_D)))
        segs.append(dict(kind="ep", n=ch["n"], dur=EP_D))
    segs.append(dict(kind="outro", dur=OUTRO_D))
    t = 0.0
    for s in segs:
        s["start"] = round(t, 3)
        t += s["dur"]
    return segs, round(t, 3)


SEGS, TOTAL = build_timeline()
CH = {c["n"]: c for c in CFG["chapters"]}


def shot_times(ch):
    cuts = ch["shoot_cuts"] + [EP_D]
    bounds = [0.0] + cuts
    return [(bounds[i], bounds[i + 1]) for i in range(len(bounds) - 1)]


def shot_at(ch, lt):
    for i, (a, b) in enumerate(shot_times(ch)):
        if a <= lt < b:
            return i, a, b
    return len(ch["shots"]) - 1, EP_D - 0.5, EP_D


# ---------------------------------------------------------------- captions
_caption_cache: dict = {}


def cap_sprite(ch, idx):
    key = (ch["n"], idx)
    if key in _caption_cache:
        return _caption_cache[key]
    spec = ch["shots"][idx]
    kind = spec["kind"]
    sp = None
    sub = None
    if kind == "line":
        parts = [(p[0], p[1], WHITE, col(p[2])) for p in spec["parts"]]
        sp = line_sprite(parts, chip=CREAM, pad=(72, 26), radius=52)
        if spec.get("sub"):
            sub = badge_sprite(spec["sub"], 44, col("purple"))
    elif kind == "line3":
        parts = [(p[0], p[1], WHITE, col(p[2])) for p in spec["parts"]]
        sp = line_sprite(parts, chip=CREAM, pad=(64, 26), radius=52)
        if spec.get("sub"):
            sub = badge_sprite(spec["sub"], 44, col("orange"))
    elif kind == "word":
        face = col(spec["color"])
        sp = text_sprite(spec["text"], spec["size"], WHITE, face, chip=face,
                         pad=(64, 18), radius=56)
    elif kind == "wordsub":
        face = col(spec["color"])
        sp = text_sprite(spec["text"], spec["size"], WHITE, face, chip=face,
                         pad=(64, 18), radius=56)
        sub = badge_sprite(spec["sub"], 52, face)
    elif kind == "letterword":
        face = col(spec["color"])
        tile = tile_sprite(spec["letter"], 190, face)
        word = text_sprite(spec["word"], 168, WHITE, face, chip=face, pad=(56, 16), radius=50)
        gap = 26 * SS
        h = max(tile.img.height, word.img.height)
        w = tile.img.width + gap + word.img.width
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        canvas.alpha_composite(tile.img, (0, (h - tile.img.height) // 2))
        canvas.alpha_composite(word.img, (tile.img.width + gap, (h - word.img.height) // 2))
        sp = Sprite(canvas)
    elif kind == "letters":
        tiles = [tile_sprite(c, 180, col(spec["colors"][i])) for i, c in enumerate(spec["letters"])]
        gap = 24 * SS
        w = sum(t.img.width for t in tiles) + gap * (len(tiles) - 1)
        h = max(t.img.height for t in tiles)
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        x = 0
        for t in tiles:
            canvas.alpha_composite(t.img, (x, (h - t.img.height) // 2))
            x += t.img.width + gap
        sp = Sprite(canvas)
        sub = badge_sprite(spec["sub"], 52, col("purple"))
    elif kind == "clue":
        sp = text_sprite(spec["text"], 96, WHITE, col(spec["color"]), chip=CREAM,
                         pad=(64, 26), radius=50)
        sub = badge_sprite(spec["tag"], 42, col(spec["color"]))
    elif kind == "answer":
        sp = text_sprite(spec["text"], 150, WHITE, col(spec["color"]), chip=col(spec["color"]),
                         pad=(72, 28), radius=60)
        sub = badge_sprite(spec["sub"], 46, col("green"))
    _caption_cache[key] = (sp, sub)
    return sp, sub


# ----------------------------------------------------------- static chrome
_chrome: dict = {}


def chrome(ch):
    """Small chapter tag (top-left) + brand lockup (bottom-right)."""
    if ch["n"] in _chrome:
        return _chrome[ch["n"]]
    tag = badge_sprite(f"CH {ch['n']}  ·  {ch['series']}", 34, INK, fg=WHITE)
    f = font(38 * SS)
    bb = _meas.textbbox((0, 0), "BloxABC", font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    lock = Image.new("RGBA", (tw + 8, th + 8), (0, 0, 0, 0))
    ImageDraw.Draw(lock).text((4 - bb[0], 4 - bb[1]), "BloxABC", font=f, fill=WHITE,
                              stroke_width=int(38 * SS * 0.10),
                              stroke_fill=(28, 42, 66, 235))
    _chrome[ch["n"]] = (tag, Sprite(lock))
    return _chrome[ch["n"]]


# ------------------------------------------------------------------ intro
_keyart = None


def keyart():
    global _keyart
    if _keyart is None:
        p = os.path.join(ROOT, "keyart_raw.png")
        im = Image.open(p).convert("RGB")
        tw, th = int(W * 1.14), int(H * 1.14)
        sc = max(tw / im.width, th / im.height)
        im = im.resize((max(tw, int(im.width * sc)), max(th, int(im.height * sc))),
                       Image.LANCZOS)
        l, t = (im.width - tw) // 2, (im.height - th) // 2
        im = im.crop((l, t, l + tw, t + th))
        _keyart = im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=50, threshold=3))
    return _keyart


def keyart_frame(zoom, dy=0.0, darken=0.0, blur=0.0):
    sp = keyart()
    cw, ch = W / zoom, H / zoom
    box = (sp.width / 2 - cw / 2, sp.height / 2 - ch / 2 + dy,
           sp.width / 2 + cw / 2, sp.height / 2 + ch / 2 + dy)
    im = sp.transform((W, H), Image.EXTENT, box, resample=Image.BICUBIC)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    if darken:
        im = Image.blend(im, Image.new("RGB", (W, H), INK), darken)
    return im.convert("RGBA")


_intro_cache = {}


def intro_sprites():
    if _intro_cache:
        return _intro_cache
    ic = CFG.get("intro", {})
    l1 = ic.get("l1", ["BIBO, BOBI & COCO'S", "coral"])
    l2 = ic.get("l2", ["BIG ENGLISH", "yellow"])
    l3 = ic.get("l3", ["COMPILATION!", "coral"])
    chips = ic.get("chips", [["9 EPISODES", "blue"], ["OPPOSITES", "coral"], ["PHONICS", "green"],
                             ["RIDDLES", "purple"], ["COLORS", "orange"]])
    _intro_cache["l1"] = line_sprite([(l1[0], 56, WHITE, col(l1[1]))])
    _intro_cache["l2"] = line_sprite([(l2[0], 176, col(l2[1]), col(l2[1]))])
    _intro_cache["l3"] = line_sprite([(l3[0], 150, col(l3[1]), col(l3[1]))])
    parts = []
    for i, (txt, c) in enumerate(chips):
        if i:
            parts.append(("·", 40, WHITE, col("blue")))
        parts.append((txt, 40, WHITE, col(c)))
    _intro_cache["l4"] = line_sprite(parts, chip=CREAM, pad=(40, 16), radius=40)
    _intro_cache["badge"] = badge_sprite("BloxABC  ·  KIDS ENGLISH", 38, col("coral"))
    return _intro_cache


def intro_frame(t):
    """0..2.9s — full-bleed key art title card."""
    z = 1.10 - 0.10 * ease_out_cubic(t / INTRO_D)
    base = keyart_frame(z, dy=-16)
    S = intro_sprites()
    s, a = pop(t, 0.06, 0.32)
    paste(base, S["l1"], W / 2, 128, s, a)
    s, a = pop(t, 0.16, 0.42)
    paste(base, S["l2"], W / 2, 272, s, a, dy=4 * math.sin(2 * math.pi * 0.9 * t))
    s, a = pop(t, 0.30, 0.42)
    paste(base, S["l3"], W / 2, 418, s, a)
    s, a = pop(t, 0.52, 0.36)
    paste(base, S["l4"], W / 2, 548, s, a)
    s, a = pop(t, 0.30, 0.40)
    paste(base, S["badge"], 56, H - 46, s, a, anchor="left-bottom")

    if t > INTRO_D - 0.22:
        base = fade_white(base, (t - (INTRO_D - 0.22)) / 0.22, 0.55)
    return base


# ----------------------------------------------------------------- bumper
_card_cache = {}


def card_sprites(ch):
    if ch["n"] in _card_cache:
        return _card_cache[ch["n"]]
    ttxt = ch.get("card_title", ch["title"])
    title = line_sprite([(ttxt, 168, WHITE, col("blue"))])
    label = badge_sprite(ch.get("card_label", f"CHAPTER {ch['n']}  ·  {ch['series']}"), 44, INK)
    fsz = 168
    while title.img.width > W * 0.86 and fsz > 90:
        fsz -= 8
        title = line_sprite([(ttxt, fsz, WHITE, col("blue"))])
    _card_cache[ch["n"]] = (title, label)
    return _card_cache[ch["n"]]


def card_frame(ch, t):
    cd = ch.get("card_s", CARD_D)
    base = plate_frame(ch["plates"][0], zoom=1.02 + 0.05 * ease_in_out(t / cd),
                       blur=7, darken=0.54)
    # soft vignette behind the title so the type always pops
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(vig).ellipse([W * 0.04, 130, W * 0.96, 820], fill=INK + (96,))
    base = Image.alpha_composite(base, vig.filter(ImageFilter.GaussianBlur(120)))
    title, label = card_sprites(ch)
    s, a = pop(t, 0.00, 0.26)
    paste(base, label, W / 2, 356, s, a)
    s, a = pop(t, 0.04, 0.30)
    paste(base, title, W / 2, 540, s, a)
    # one progress dot per chapter along the bottom
    d = ImageDraw.Draw(base, "RGBA")
    nch = len(CFG["chapters"])
    for i in range(nch):
        cx = W / 2 + (i - (nch - 1) / 2) * 66
        on = i + 1 == ch["n"]
        r = 14 if on else 10
        a2 = int(240 * clamp01((t - 0.08) / 0.16))
        if on:
            d.ellipse([cx - r - 4, 962 - r - 4, cx + r + 4, 962 + r + 4],
                      fill=INK + (int(a2 * 0.75),))
            d.ellipse([cx - r, 962 - r, cx + r, 962 + r], fill=(255, 255, 255, a2))
        else:
            d.ellipse([cx - r, 962 - r, cx + r, 962 + r], fill=(255, 255, 255, int(a2 * 0.6)))
    return base


# ---------------------------------------------------------------- chapter
def ep_frame(ch, lt, gt):
    idx, s0, s1 = shot_at(ch, lt)
    dur = s1 - s0
    u = (lt - s0) / dur
    # zoom: slow push inside the shot, tiny settle after the cut
    z = 1.025 + 0.075 * ease_in_out(u)
    z += 0.022 * math.exp(-7.0 * (lt - s0))
    dx = 16 * math.sin(math.pi * (u - 0.5)) * (1 if idx % 2 == 0 else -1)
    dy = 8 * math.sin(math.pi * u)
    base = plate_frame(ch["plates"][idx], zoom=z, dx=dx, dy=dy)

    # confetti burst on the cut (keeps the stills lively)
    if 0 <= lt - s0 < 0.85:
        draw_confetti(base, lt - s0, seed=ch["n"] * 17 + idx)

    sp, sub = cap_sprite(ch, idx)
    appear = s0 + 0.26
    hold_end = s1 - 0.10
    if sp is not None and appear <= lt < hold_end:
        p = lt - appear
        sc = 0.45 + 0.55 * ease_out_back(clamp01(p / 0.30))
        fade = 1.0 - clamp01((lt - (hold_end - 0.14)) / 0.14)
        bob = 3 * math.sin(2 * math.pi * 0.9 * p)
        yb = 986 if sub is not None else 972
        paste(base, sp, W / 2, yb, sc, fade, anchor="bottom", dy=bob)
        if sub is not None:
            s2, a2 = pop(lt, appear + 0.10, 0.28)
            th = sp.img.height * sc * sp.base
            paste(base, sub, W / 2, yb - th - 18, s2, a2 * fade, anchor="bottom")

    # chapter chrome
    tag, lock = chrome(ch)
    paste(base, tag, 46, 38, 1.0, 0.92, anchor="left-top")
    paste(base, lock, W - 46, H - 32, 1.0, 0.92, anchor="right-bottom")

    # white flash on cuts + first frame
    for c in [0.0] + ch["shoot_cuts"]:
        k = lt - c
        if 0 <= k < 0.12:
            base = fade_white(base, k / 0.12, 0.5 if c else 0.45)
    return base


def draw_confetti(base, k, seed=1):
    """Falling confetti for the first 0.85s after a cut."""
    rng = random.Random(seed * 1000)
    d = ImageDraw.Draw(base, "RGBA")
    cols = [(255, 92, 92), (255, 205, 60), (72, 149, 255), (86, 200, 120), (160, 120, 240)]
    for _ in range(34):
        x0 = rng.uniform(W * 0.10, W * 0.90)
        y0 = rng.uniform(-40, 60)
        vx = rng.uniform(-70, 70)
        vy = rng.uniform(240, 520)
        life = rng.uniform(0.5, 0.85)
        if k > life:
            continue
        x = x0 + vx * k
        y = y0 + vy * k + 260 * k * k
        a = int(235 * (1 - k / life) ** 0.8)
        r = rng.uniform(6, 13) * (0.7 + 0.3 * (1 - k / life))
        c = rng.choice(cols)
        d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=c + (a,))


# ------------------------------------------------------------------ outro
_outro_cache = {}


def outro_sprites():
    if _outro_cache:
        return _outro_cache
    o = CFG["outro"]
    _outro_cache["h"] = line_sprite([(o["headline"], 168, col("yellow"), col("yellow"))])
    _outro_cache["s"] = line_sprite([(o["sub"], 62, WHITE, col("blue"))],
                                    chip=CREAM, pad=(56, 22), radius=48)
    chips = [tile_sprite("", 10, WHITE)]  # placeholder replaced below
    _outro_cache["line"] = line_sprite([(o["line"], 46, WHITE, col("green"))])
    _outro_cache["site"] = line_sprite([(o["site"], 38, WHITE, col("purple"))])
    _outro_cache["cta"] = line_sprite([(o["cta"], 54, WHITE, col("coral"))],
                                      chip=col("coral"), pad=(48, 22), radius=48)
    _outro_cache["chips"] = []
    for txt, c in o["chips"]:
        _outro_cache["chips"].append(text_sprite(txt, 54, WHITE, col(c), chip=col(c),
                                                 pad=(40, 16), radius=40))
    return _outro_cache


def outro_frame(t):
    base = keyart_frame(1.0 + 0.05 * ease_in_out(t / OUTRO_D), darken=0.62, blur=4.0)
    S = outro_sprites()
    s, a = pop(t, 0.06, 0.38)
    paste(base, S["h"], W / 2, 250, s, a)
    s, a = pop(t, 0.24, 0.36)
    paste(base, S["s"], W / 2, 396, s, a)
    for i, ch in enumerate(S["chips"]):
        s2, a2 = pop(t, 0.38 + i * 0.09, 0.30)
        paste(base, ch, W / 2 + (i - (len(S["chips"]) - 1) / 2) * 250, 520, s2, a2)
    s, a = pop(t, 0.62, 0.34)
    paste(base, S["line"], W / 2, 640, s, a)
    s, a = pop(t, 0.74, 0.36)
    paste(base, S["cta"], W / 2, 760, s, a,
          dy=4 * math.sin(2 * math.pi * 0.8 * max(0.0, t - 0.9)))
    s, a = pop(t, 0.90, 0.34)
    paste(base, S["site"], W / 2, 876, s, a)
    tag, lock = chrome(CH[CFG["chapters"][-1]["n"]])
    paste(base, lock, W / 2, H - 44, 0.92, 0.95, anchor="bottom")
    return base


def fade_white(base, k, amount=0.5):
    a = amount * (1 - clamp01(k))
    if a <= 0.001:
        return base
    arr = np.array(base.convert("RGB"), dtype=np.float32)
    arr = arr * (1 - a) + 255.0 * a
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")


# ----------------------------------------------------------------- render
def frame_at(gt):
    for s in SEGS:
        if gt < s["start"] + s["dur"] or s is SEGS[-1]:
            lt = gt - s["start"]
            if s["kind"] == "intro":
                return intro_frame(lt)
            if s["kind"] == "card":
                return card_frame(CH[s["ch"]], lt)
            if s["kind"] == "ep":
                return ep_frame(CH[s["n"]], lt, gt)
            return outro_frame(lt)


def stills(times):
    os.makedirs(os.path.join(WIDE, "review"), exist_ok=True)
    for ts in times:
        im = frame_at(float(ts)).convert("RGB")
        p = os.path.join(WIDE, "review", f"w_{float(ts):07.2f}.jpg")
        im.save(p, quality=93)
        print("still", p, flush=True)


def video(out=None, f0=0, f1=None):
    out = out or os.path.join(ROOT, "out", CFG.get("picture", "picture_w.mp4"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    nframes = int(round(TOTAL * FPS))
    f1 = nframes if f1 is None else min(f1, nframes)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an",
           "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high",
           "-level", "4.0", "-pix_fmt", "yuv420p", "-g", "60",
           "-x264-params", "keyint=60:min-keyint=60:scenecut=0", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    import time
    t0 = time.time()
    for i in range(f0, f1):
        im = frame_at(i / FPS).convert("RGB")
        p.stdin.write(im.tobytes())
        if i % 300 == 0:
            print(f"frame {i}/{f1}  {time.time() - t0:.1f}s", flush=True)
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError("encode failed")
    print("wrote", out, flush=True)


def measure_loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
                        "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    txt = r.stderr
    return json.loads(txt[txt.rfind("{"):txt.rfind("}") + 1])


def mux():
    pic = os.path.join(ROOT, "out", CFG.get("picture", "picture_w.mp4"))
    src = os.path.join(ROOT, "audio", CFG.get("audio_mix", "mix_master.wav"))
    m = measure_loudness(src)
    fn = (f"loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
          f"offset={m['target_offset']}:linear=true")
    out = os.path.join(ROOT, "out", f"{OUT_STEM}_raw.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pic, "-i", src,
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af", fn,
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", "-shortest", out], check=True)
    print("muxed", out, "measured", m["input_i"], "LUFS", flush=True)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "video"
    if cmd == "stills":
        stills(sys.argv[2:])
    elif cmd == "video":
        out = sys.argv[2] if len(sys.argv) > 2 else None
        f0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0
        f1 = int(sys.argv[4]) if len(sys.argv) > 4 else None
        video(out, f0, f1)
    elif cmd == "mux":
        mux()
    elif cmd == "all":
        video()
        mux()
    else:
        raise SystemExit(f"unknown command {cmd}")
