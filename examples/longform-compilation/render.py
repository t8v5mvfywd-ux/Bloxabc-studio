"""BloxABC longform compilation — frame, card, intro, outro and thumbnail renderer."""
from __future__ import annotations

import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from theme import (  # noqa: E402
    BLUE, CORAL, CREAM, GREEN, INK, INK_SOFT, MINT, ORANGE, PASTELS, PINK, PURPLE,
    SKY, WHITE, YELLOW, block_background, block_icon, clamp01, draw_text_center,
    ease_in_out, ease_out_back, ease_out_cubic, fit_font, font, lerp, paste_shadowed,
    pill, rounded_image, soft_shadow, text_size,
)

ROOT = os.environ.get("BLOX_LF_DIR", ".")
MEDIA = os.environ.get("BLOX_MEDIA_DIR", os.path.join(ROOT, "media"))
KEYS = os.environ.get("BLOX_KEY_DIR", os.path.join(ROOT, "assets", "key"))
LW, LH = 1920, 1080          # landscape canvas
PW, PH = 1080, 1920          # portrait canvas

# ---------------------------------------------------------------- episodes
EPISODES = [
    dict(n=1, serie="OPPOSITES", num=1, title="BIG & SMALL", kind="opposites",
         items=["BIG", "SMALL"], colors=[CORAL, BLUE],
         source=os.path.join(MEDIA, "roblox-english-ep1-big-small-v2.mp4"),
         key=None),
    dict(n=2, serie="OPPOSITES", num=2, title="HOT & COLD", kind="opposites",
         items=["HOT", "COLD"], colors=[ORANGE, BLUE],
         source=os.path.join(MEDIA, "roblox-english-ep2-hot-cold.mp4"),
         key=None),
    dict(n=3, serie="OPPOSITES", num=3, title="UP & DOWN", kind="opposites",
         items=["UP", "DOWN"], colors=[MINT, PURPLE],
         source=os.path.join(MEDIA, "roblox-english-ep3-up-down.mp4"),
         key=None),
    dict(n=4, serie="PHONICS EGG", num=1, title="A B C", kind="phonics",
         items=["APPLE", "BALL", "CAT"], letters="ABC",
         colors=[CORAL, BLUE, GREEN],
         source=os.path.join(MEDIA, "roblox-english-ep4-abc-phonics.mp4"),
         key=None),
    dict(n=5, serie="OPPOSITES", num=4, title="FAST & SLOW", kind="opposites",
         items=["FAST", "SLOW"], colors=[YELLOW, GREEN],
         source=os.path.join(MEDIA, "roblox-english-ep5-fast-slow.mp4"),
         key=None),
    dict(n=6, serie="PHONICS EGG", num=2, title="D E F", kind="phonics",
         items=["DOG", "EGG", "FROG"], letters="DEF",
         colors=[CORAL, YELLOW, GREEN],
         source=os.path.join(MEDIA, "roblox-english-ep6-def-phonics.mp4"),
         key=None),
    dict(n=7, serie="RIDDLE", num=1, title="WHAT AM I?", kind="riddle",
         items=["3 CLUES", "3 SECONDS", "1 ANSWER"], colors=[BLUE, PURPLE, CORAL],
         source=os.path.join(MEDIA, "roblox-english-ep7-xmas-riddle.mp4"),
         key=None),
    dict(n=8, serie="PHONICS EGG", num=3, title="G H I", kind="phonics",
         items=["GIFT", "HAT", "IGLOO"], letters="GHI",
         colors=[PINK, BLUE, MINT],
         source=os.path.join(MEDIA, "roblox-english-ep8-ghi-phonics.mp4"),
         key=None),
    dict(n=9, serie="COLORS", num=1, title="RED BLUE YELLOW", kind="colors",
         items=["RED", "BLUE", "YELLOW"], colors=[CORAL, BLUE, YELLOW],
         source=os.path.join(MEDIA, "roblox-english-ep9-colors.mp4"),
         key=None),
]

for _ep in EPISODES:
    _ep["key"] = os.path.join(KEYS, f"ep{_ep['n']:02d}.png")

CHAPTER_LABEL = {
    "opposites": "OPPOSITE WORDS",
    "phonics": "PHONICS EGG",
    "riddle": "3-SECOND RIDDLE",
    "colors": "COLORS",
}


# ------------------------------------------------------------ text layers
def text_layer(txt, size, fill=WHITE, stroke=0, stroke_fill=INK, weight="ExtraBold",
               pad=18) -> Image.Image:
    f = font(size, weight)
    tmp = Image.new("RGBA", (10, 10))
    d = ImageDraw.Draw(tmp)
    box = d.textbbox((0, 0), txt, font=f, stroke_width=stroke)
    w, h = box[2] - box[0] + pad * 2, box[3] - box[1] + pad * 2
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((pad - box[0], pad - box[1]), txt, font=f, fill=fill,
                               stroke_width=stroke, stroke_fill=stroke_fill)
    return layer


def stamp(base: Image.Image, layer: Image.Image, cx: float, cy: float,
          scale: float = 1.0, alpha: float = 1.0):
    if scale <= 0 or alpha <= 0:
        return
    img = layer
    if abs(scale - 1.0) > 0.002:
        nw, nh = max(1, int(img.width * scale)), max(1, int(img.height * scale))
        img = img.resize((nw, nh), Image.LANCZOS)
    if alpha < 0.999:
        img = img.copy()
        a = img.getchannel("A").point(lambda v: int(v * alpha))
        img.putalpha(a)
    base.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def pop(t: float, start: float, dur: float = 0.42):
    """returns (scale, alpha) for an ease_out_back pop starting at `start`."""
    p = clamp01((t - start) / dur)
    return (0.55 + 0.45 * ease_out_back(p), ease_out_cubic(min(1.0, p * 2.2)))


# ------------------------------------------------------------ card pieces
def card_card(size, radius=34, fill=WHITE, outline=None, ow=0, alpha=255) -> Image.Image:
    w, h = size
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=fill + (alpha,) if len(fill) == 3 else fill,
                        outline=outline, width=ow)
    return c


def arrow_icon(w: int, h: int, color=INK_SOFT, bar: int = 26) -> Image.Image:
    """Vertical double-headed arrow (up/down)."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = w // 2
    head = int(h * 0.3)
    d.rounded_rectangle([cx - bar // 2, head * 0.6, cx + bar // 2, h - head * 0.6],
                        radius=bar // 2, fill=color)
    d.polygon([(cx, 0), (cx + w * 0.34, head), (cx - w * 0.34, head)], fill=color)
    d.polygon([(cx, h), (cx + w * 0.34, h - head), (cx - w * 0.34, h - head)], fill=color)
    return img


def brand_lockup(img: Image.Image, x: int, y: int, scale: float = 1.0,
                 color=INK, sub="KIDS ENGLISH"):
    icon = block_icon(int(78 * scale), CORAL)
    img.alpha_composite(icon, (int(x), int(y - icon.height * 0.55)))
    d = ImageDraw.Draw(img)
    f = font(int(62 * scale), "ExtraBold")
    d.text((x + icon.width + int(16 * scale), y - int(46 * scale)), "BloxABC", font=f,
           fill=color, stroke_width=0)
    if sub:
        fs = font(int(24 * scale), "Bold")
        d.text((x + icon.width + int(18 * scale), y + int(18 * scale)), sub, font=fs,
               fill=lerp(color, WHITE, 0.35))


def brand_block(scale: float = 1.0, color=INK, sub=None, plate=None,
                plate_alpha: int = 205) -> Image.Image:
    """Self-contained BloxABC lockup (optionally on a dark rounded plate)."""
    w, h = int(700 * scale), int(170 * scale)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    icon = block_icon(int(84 * scale), CORAL)
    layer.alpha_composite(icon, (int(26 * scale), int(60 * scale)))
    d = ImageDraw.Draw(layer)
    f = font(int(66 * scale), "ExtraBold")
    tx = int(26 * scale) + icon.width + int(16 * scale)
    d.text((tx, int(6 * scale)), "BloxABC", font=f, fill=color)
    if sub:
        d.text((tx, int(88 * scale)), sub, font=font(int(25 * scale), "Bold"),
               fill=lerp(color, WHITE, 0.30))
    layer = layer.crop(layer.getbbox())
    if plate:
        pad = int(20 * scale)
        out = Image.new("RGBA", (layer.width + pad * 2, layer.height + pad * 2), (0, 0, 0, 0))
        ImageDraw.Draw(out).rounded_rectangle([0, 0, out.width - 1, out.height - 1],
                                              radius=int(layer.height * 0.42),
                                              fill=plate + (plate_alpha,))
        out.alpha_composite(layer, (pad, pad))
        return out
    return layer


# ------------------------------------------------------ landscape ep frame
def word_chip(txt, w, h, color, size=104, radius=44, fg=WHITE) -> Image.Image:
    """Toy-brick style word card: dark rim, colour face, soft gloss."""
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=lerp(color, (0, 0, 0), 0.16))
    d.rounded_rectangle([7, 7, w - 8, h - 8], radius=radius - 5, fill=color)

    face = Image.new("L", (w, h), 0)
    ImageDraw.Draw(face).rounded_rectangle([7, 7, w - 8, h - 8], radius=radius - 5, fill=255)
    gloss = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(gloss).rounded_rectangle([14, 13, w - 15, int(h * 0.46)],
                                            radius=int(radius * 0.8), fill=(255, 255, 255, 46))
    c.alpha_composite(Image.composite(gloss, Image.new("RGBA", (w, h), (0, 0, 0, 0)), face))

    f = fit_font(d, txt, w - 60, size)
    draw_text_center(c, txt, w // 2, int(h * 0.52), f, fill=fg, stroke=0)
    return c


def letter_tile(ch, size, color) -> Image.Image:
    c = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=int(size * 0.26), fill=color)
    d.rounded_rectangle([int(size * 0.09), int(size * 0.09), int(size * 0.91), int(size * 0.9)],
                        radius=int(size * 0.2), fill=WHITE)
    f = font(int(size * 0.66), "ExtraBold")
    draw_text_center(c, ch, size // 2, int(size * 0.5), f, fill=color)
    return c


def ep_frame_landscape(ep, keyart) -> Image.Image:
    base = block_background(LW, LH, seed=10 + ep["n"], tile_alpha=30).convert("RGBA")

    # white mat + shadow behind the video slot
    sh = soft_shadow(556 + 36, 988 + 36, 46, 30, (52, 70, 110, 90))
    base.alpha_composite(sh, (682 - 18 - 60, 46 - 18 - 60 + 16))
    mat = card_card((556 + 36, 988 + 36), radius=46, fill=WHITE, alpha=252)
    base.alpha_composite(mat, (682 - 18, 46 - 18))

    # left panel backdrop
    lp = card_card((580, 948), radius=48, fill=(255, 255, 255), alpha=178,
                   outline=lerp(BLUE, WHITE, 0.62), ow=5)
    base.alpha_composite(lp, (40, 66))
    rp = card_card((580, 948), radius=48, fill=(255, 255, 255), alpha=178,
                   outline=lerp(BLUE, WHITE, 0.62), ow=5)
    base.alpha_composite(rp, (1300, 66))

    # ---- left: series pill + words
    pill(base, 330, 150, f"{ep['serie']} · {ep['num']}", size=34,
         bg=INK, fg=WHITE, padx=34, pady=16)

    if ep["kind"] == "opposites":
        w1 = word_chip(ep["items"][0], 470, 210, ep["colors"][0], size=110)
        w2 = word_chip(ep["items"][1], 470, 210, ep["colors"][1], size=110)
        paste_shadowed(base, w1, (350 - 235, 250), 44, 22, 55)
        paste_shadowed(base, w2, (350 - 235, 640), 44, 22, 55)
        # double arrow between the two words
        base.alpha_composite(arrow_icon(96, 150, lerp(INK_SOFT, WHITE, 0.15)), (350 - 48, 478))
    elif ep["kind"] == "phonics":
        letters = ep["letters"]
        tw, gap = 148, 26
        total = tw * 3 + gap * 2
        x = 350 - total // 2
        for i, ch in enumerate(letters):
            tile = letter_tile(ch, tw, ep["colors"][i])
            base.alpha_composite(tile, (x + i * (tw + gap), 240))
        y = 430
        for i, word in enumerate(ep["items"]):
            row = card_card((470, 118), radius=34, fill=ep["colors"][i], alpha=235)
            d = ImageDraw.Draw(row)
            f = fit_font(d, word, 300, 62)
            draw_text_center(row, word, 235, 62, f, fill=WHITE)
            base.alpha_composite(row, (350 - 235, y + i * 136))
    elif ep["kind"] == "riddle":
        q = letter_tile("?", 210, PURPLE)
        base.alpha_composite(q, (350 - 105, 210))
        y = 430
        for i, word in enumerate(ep["items"]):
            row = card_card((470, 118), radius=34, fill=ep["colors"][i], alpha=235)
            f = fit_font(ImageDraw.Draw(row), word, 400, 58)
            draw_text_center(row, word, 235, 62, f, fill=WHITE)
            base.alpha_composite(row, (350 - 235, y + i * 136))
    else:  # colors
        y = 230
        for i, word in enumerate(ep["items"]):
            row = card_card((470, 150), radius=38, fill=ep["colors"][i], alpha=245)
            d = ImageDraw.Draw(row)
            d.ellipse([24, 30, 114, 120], fill=WHITE)
            f = fit_font(d, word, 320, 62)
            draw_text_center(row, word, 265, 75, f, fill=WHITE)
            base.alpha_composite(row, (350 - 235, y + i * 176))

    # bottom hint
    hint = "Watch · Say it · Learn!" if ep["kind"] != "phonics" else "Watch · Say it · Spell it!"
    d = ImageDraw.Draw(base)
    f = font(34, "SemiBold")
    draw_text_center(base, hint, 330, 900, f, fill=INK_SOFT)

    # ---- right: chapter pill, next up, subscribe
    pill(base, 1590, 150, f"CHAPTER {ep['n']} / 9", size=34, bg=BLUE, fg=WHITE,
         padx=34, pady=16)

    nxt = EPISODES[ep["n"] % len(EPISODES)] if ep["n"] < 9 else None
    nxt_card = card_card((480, 280), radius=40, fill=(255, 255, 255), alpha=240,
                         outline=lerp(BLUE, WHITE, 0.55), ow=6)
    nd = ImageDraw.Draw(nxt_card)
    draw_text_center(nxt_card, "UP NEXT", 240, 56, font(38, "ExtraBold"), fill=BLUE)
    if nxt:
        f = fit_font(nd, nxt["title"], 400, 74)
        draw_text_center(nxt_card, nxt["title"], 240, 140, f, fill=INK)
        draw_text_center(nxt_card, f"Chapter {nxt['n']} · {CHAPTER_LABEL[nxt['kind']].title()}",
                         240, 218, font(28, "SemiBold"), fill=INK_SOFT)
    else:
        draw_text_center(nxt_card, "PLAY AGAIN!", 240, 140, font(66, "ExtraBold"), fill=INK)
        draw_text_center(nxt_card, "All 9 chapters once more", 240, 218,
                         font(28, "SemiBold"), fill=INK_SOFT)
    paste_shadowed(base, nxt_card, (1590 - 240, 210), 40, 22, 55)

    # key art photo card
    photo = rounded_image(keyart, (480, 268), 38, border=8)
    sh = soft_shadow(480, 268, 38, 20, (58, 78, 118, 55))
    base.alpha_composite(sh, (1590 - 240 - 40, 530 - 40 + 10))
    base.alpha_composite(photo, (1590 - 240, 530))

    # subscribe button
    sub = card_card((480, 120), radius=60, fill=CORAL)
    sd = ImageDraw.Draw(sub)
    sd.ellipse([38, 24, 110, 96], fill=WHITE)
    sd.polygon([(64, 44), (64, 76), (92, 60)], fill=CORAL)
    sd.text((136, 30), "SUBSCRIBE", font=font(48, "ExtraBold"), fill=WHITE)
    paste_shadowed(base, sub, (1590 - 240, 850), 60, 18, 45)

    # ---- centre video slot placeholder (drawn by ffmpeg overlay)
    return base


def ep_frame_portrait(ep) -> Image.Image:
    base = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    # slim chapter progress bar at the very bottom (keeps the 9:16 frame clean)
    x0, x1, y = 64, PW - 64, 1836
    seg = (x1 - x0) / 9.0
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([x0, y, x1, y + 14], radius=7, fill=(12, 22, 40, 105))
    for i in range(9):
        ax0 = x0 + seg * i + 3
        ax1 = x0 + seg * (i + 1) - 3
        if i + 1 <= ep["n"]:
            d.rounded_rectangle([ax0, y, ax1, y + 14], radius=7,
                                fill=ep["colors"][0] if i + 1 == ep["n"] else (255, 255, 255, 195))
    return base


def intro_frame_portrait(t: float, total: float, keyart) -> Image.Image:
    base = block_background(PW, PH, seed=3, tile_alpha=34).convert("RGBA")
    for x, y, s, col in [(-90, 1560, 330, PASTELS[1]), (860, -90, 300, PASTELS[2])]:
        layer = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        ImageDraw.Draw(layer).rounded_rectangle([x, y, x + s, y + s], radius=int(s * 0.24),
                                                fill=col + (120,))
        base = Image.alpha_composite(base, layer)

    x0 = PW // 2
    s1, a1 = pop(t, 0.08, 0.34)
    l1 = text_layer("BIBO, BOBI & COCO'S", 54, fill=INK, weight="ExtraBold")
    while l1.width > 960:
        l1 = l1.resize((int(l1.width * 0.95), int(l1.height * 0.95)), Image.LANCZOS)
    stamp(base, l1, x0, 300, s1, a1)

    s2, a2 = pop(t, 0.20, 0.46)
    l2 = text_layer("BIG ENGLISH", 150, fill=YELLOW, stroke=15, stroke_fill=INK)
    while l2.width > 980:
        l2 = l2.resize((int(l2.width * 0.94), int(l2.height * 0.94)), Image.LANCZOS)
    stamp(base, l2, x0, 450, s2, a2)

    s3, a3 = pop(t, 0.38, 0.46)
    l3 = text_layer("COMPILATION!", 136, fill=CORAL, stroke=14, stroke_fill=INK)
    while l3.width > 960:
        l3 = l3.resize((int(l3.width * 0.94), int(l3.height * 0.94)), Image.LANCZOS)
    stamp(base, l3, x0, 620, s3, a3)

    s_art, a_art = pop(t, 0.30, 0.50)
    art = rounded_image(keyart, (920, 518), 40, border=12)
    if a_art > 0.01:
        tmp = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        paste_tilted(tmp, art, x0, 1080, -2.4, 0.30 * a_art)
        if a_art < 0.999:
            tmp.putalpha(tmp.getchannel("A").point(lambda v: int(v * a_art)))
        base = Image.alpha_composite(base, tmp)

    s4, a4 = pop(t, 0.62, 0.40)
    l4 = text_layer("9 EPISODES  ·  OPPOSITES  ·  PHONICS", 34, fill=INK_SOFT, weight="Bold")
    while l4.width > 900:
        l4 = l4.resize((int(l4.width * 0.95), int(l4.height * 0.95)), Image.LANCZOS)
    stamp(base, l4, x0, 1420, s4, a4)
    l5 = text_layer("RIDDLES  ·  COLORS", 34, fill=INK_SOFT, weight="Bold")
    stamp(base, l5, x0, 1478, s4, a4)

    s5, a5 = pop(t, 0.80, 0.40)
    start = card_card((400, 116), radius=58, fill=GREEN)
    sd = ImageDraw.Draw(start)
    sd.polygon([(64, 34), (64, 82), (106, 58)], fill=WHITE)
    sd.text((126, 26), "START!", font=font(56, "ExtraBold"), fill=WHITE)
    stamp(base, start, x0, 1600, s5, a5)

    brand_layer = brand_block(0.8, color=INK, sub="KIDS ENGLISH")
    s6, a6 = pop(t, 0.30, 0.40)
    stamp(base, brand_layer, x0, 1810, 1.0, a6)
    return base


def chapter_card_frame_portrait(ep, t: float, total: float, keyart) -> Image.Image:
    base = block_background(PW, PH, seed=40 + ep["n"], tile_alpha=34).convert("RGBA")
    chip = card_card((360, 112), radius=56, fill=INK)
    draw_text_center(chip, f"CHAPTER {ep['n']}", 180, 58, font(58, "ExtraBold"), fill=WHITE)
    s1, a1 = pop(t, 0.02, 0.34)
    stamp(base, chip, PW // 2, 300, s1, a1)

    s2, a2 = pop(t, 0.10, 0.42)
    tsize = 168
    title = text_layer(ep["title"], tsize, fill=ep["colors"][0], stroke=15, stroke_fill=INK)
    while title.width > 960 and tsize > 70:
        tsize -= 8
        title = text_layer(ep["title"], tsize, fill=ep["colors"][0], stroke=14, stroke_fill=INK)
    stamp(base, title, PW // 2, 520, s2, a2)

    s3, a3 = pop(t, 0.20, 0.38)
    sub_l = text_layer(f"{CHAPTER_LABEL[ep['kind']]}  ·  {ep['n']} of 9", 44, fill=INK, weight="Bold")
    stamp(base, sub_l, PW // 2, 660, s3, a3)

    s4, a4 = pop(t, 0.08, 0.44)
    if os.path.exists(ep["key"]):
        kf = Image.open(ep["key"]).convert("RGB")
        shot = rounded_image(kf, (500, 889), 40, border=10)
        sh = soft_shadow(shot.width, shot.height, 40, 24, (56, 74, 112, 85))
        tmp = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        tmp.alpha_composite(sh, (int(PW // 2 - 250 - 48), int(760 - 48)))
        tmp.alpha_composite(shot, (PW // 2 - 250, 760))
        if a4 < 0.999:
            tmp.putalpha(tmp.getchannel("A").point(lambda v: int(v * a4)))
        base = Image.alpha_composite(base, tmp)

    s5, a5 = pop(t, 0.26, 0.36)
    txt = "   ".join(ep["items"])
    chip2 = card_card((840, 120), radius=60, fill=WHITE, alpha=240)
    fsz = fit_font(ImageDraw.Draw(chip2), txt, 780, 56)
    draw_text_center(chip2, txt, 420, 60, fsz, fill=INK)
    stamp(base, chip2, PW // 2, 1730, s5, a5)
    return base


def outro_frame_portrait(t: float, total: float, keyart) -> Image.Image:
    base = block_background(PW, PH, seed=21, tile_alpha=34).convert("RGBA")
    for x, y, s, col in [(-100, -90, 300, PASTELS[4]), (900, 1620, 340, PASTELS[6])]:
        layer = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        ImageDraw.Draw(layer).rounded_rectangle([x, y, x + s, y + s], radius=int(s * 0.24),
                                                fill=col + (120,))
        base = Image.alpha_composite(base, layer)

    x0 = PW // 2
    s1, a1 = pop(t, 0.08, 0.42)
    l1 = text_layer("GREAT JOB!", 150, fill=YELLOW, stroke=15, stroke_fill=INK)
    while l1.width > 940:
        l1 = l1.resize((int(l1.width * 0.94), int(l1.height * 0.94)), Image.LANCZOS)
    stamp(base, l1, x0, 300, s1, a1)

    s2, a2 = pop(t, 0.26, 0.40)
    l2 = text_layer("9 chapters in one video!", 56, fill=INK, weight="ExtraBold")
    stamp(base, l2, x0, 470, s2, a2)

    s3, a3 = pop(t, 0.42, 0.40)
    row = Image.new("RGBA", (900, 110), (0, 0, 0, 0))
    x = 0
    for txt, col in [("BIG", CORAL), ("HOT", ORANGE), ("A B C", BLUE), ("COLORS", GREEN)]:
        c = card_card((210, 96), radius=46, fill=col)
        f = fit_font(ImageDraw.Draw(c), txt, 175, 42)
        draw_text_center(c, txt, 105, 48, f, fill=WHITE)
        row.alpha_composite(c, (x, 7))
        x += 225
    stamp(base, row, x0, 590, s3, a3)

    s_art, a_art = pop(t, 0.30, 0.50)
    art = rounded_image(keyart, (880, 495), 40, border=12)
    if a_art > 0.01:
        tmp = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        paste_tilted(tmp, art, x0, 960, 2.6, 0.30 * a_art)
        if a_art < 0.999:
            tmp.putalpha(tmp.getchannel("A").point(lambda v: int(v * a_art)))
        base = Image.alpha_composite(base, tmp)

    s4, a4 = pop(t, 0.58, 0.40)
    l4 = text_layer("New shorts every day at 8 AM!", 46, fill=INK_SOFT, weight="Bold")
    stamp(base, l4, x0, 1290, s4, a4)

    s5, a5 = pop(t, 0.72, 0.40)
    sub = card_card((680, 112), radius=56, fill=CORAL)
    sd = ImageDraw.Draw(sub)
    sd.ellipse([36, 22, 106, 92], fill=WHITE)
    sd.polygon([(62, 44), (62, 72), (88, 58)], fill=CORAL)
    sd.text((128, 26), "LIKE & SUBSCRIBE", font=font(46, "ExtraBold"), fill=WHITE)
    stamp(base, sub, x0, 1400, s5, a5)

    s6, a6 = pop(t, 0.86, 0.40)
    site = text_layer("Free worksheets & games:", 34, fill=INK_SOFT, weight="SemiBold")
    stamp(base, site, x0, 1510, s6, a6)
    site2 = text_layer("t8v5mvfywd-ux.github.io", 34, fill=INK_SOFT, weight="SemiBold")
    stamp(base, site2, x0, 1560, s6, a6)

    brand_layer = brand_block(0.78, color=INK, sub="bloxabc_kids")
    stamp(base, brand_layer, x0, 1730, 1.0, a6)
    return base


# ------------------------------------------------------------ cards/intro
def chapter_card_frame(ep, t: float, total: float, keyart) -> Image.Image:
    """Animated chapter bumper. t in seconds from 0..total."""
    base = block_background(LW, LH, seed=40 + ep["n"], tile_alpha=34).convert("RGBA")

    # big soft blocks as decor
    rng = [(-60, 780, 320, PASTELS[ep["n"] % len(PASTELS)]),
           (1700, 120, 300, PASTELS[(ep["n"] + 3) % len(PASTELS)])]
    for x, y, s, col in rng:
        layer = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
        ImageDraw.Draw(layer).rounded_rectangle([x, y, x + s, y + s], radius=int(s * 0.24),
                                                fill=col + (110,))
        base = Image.alpha_composite(base, layer)

    # left text block
    s1, a1 = pop(t, 0.02, 0.34)
    chip = card_card((330, 108), radius=54, fill=INK)
    draw_text_center(chip, f"CHAPTER {ep['n']}", 165, 56, font(58, "ExtraBold"), fill=WHITE)
    stamp(base, chip, 300, 250, s1, a1)

    s2, a2 = pop(t, 0.10, 0.40)
    tsize = 176
    title = text_layer(ep["title"], tsize, fill=ep["colors"][0], stroke=16, stroke_fill=INK)
    while title.width > 1000 and tsize > 80:
        tsize -= 8
        title = text_layer(ep["title"], tsize, fill=ep["colors"][0], stroke=15, stroke_fill=INK)
    stamp(base, title, 660, 470, s2, a2)

    s3, a3 = pop(t, 0.20, 0.38)
    sub = f"{CHAPTER_LABEL[ep['kind']]}  ·  Chapter {ep['n']} of 9"
    sub_l = text_layer(sub, 50, fill=INK, stroke=0, weight="Bold")
    stamp(base, sub_l, 660, 630, s3, a3)

    # preview of the episode's key frame on the right
    s4, a4 = pop(t, 0.06, 0.44)
    if os.path.exists(ep["key"]):
        kf = Image.open(ep["key"]).convert("RGB")
        shot = rounded_image(kf, (430, 764), 40, border=10)
        sh = soft_shadow(shot.width, shot.height, 40, 24, (56, 74, 112, 90))
        base.alpha_composite(sh, (int(1250 - 48), int(96 - 48 + 20)))
        stamp(base, shot, 1250 + 215, 140 + 382, s4, a4)

    # progress dots
    d = ImageDraw.Draw(base)
    for i in range(9):
        cx = 300 + i * 78
        col = INK if i + 1 == ep["n"] else lerp(INK, WHITE, 0.68)
        r = 17 if i + 1 == ep["n"] else 11
        d.ellipse([cx - r, 880 - r, cx + r, 880 + r], fill=col)

    # word chips of the chapter (small, bottom-left)
    s5, a5 = pop(t, 0.26, 0.36)
    txt = "   ".join(ep["items"])
    chip2 = card_card((600, 116), radius=58, fill=WHITE, alpha=240)
    fsz = fit_font(ImageDraw.Draw(chip2), txt, 540, 56)
    draw_text_center(chip2, txt, 300, 58, fsz, fill=INK)
    stamp(base, chip2, 300 + 300, 990, s5, a5)
    return base


def paste_tilted(base: Image.Image, img: Image.Image, cx, cy, angle, shadow_alpha=0.34):
    r = img.rotate(angle, resample=Image.BICUBIC, expand=True)
    alpha = r.getchannel("A")
    sh = Image.new("RGBA", r.size, (46, 62, 100, 0))
    sh.putalpha(alpha.point(lambda v: int(v * shadow_alpha)))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    base.alpha_composite(sh, (int(cx - r.width / 2 + 6), int(cy - r.height / 2 + 16)))
    base.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2)))


def intro_frame(t: float, total: float, keyart) -> Image.Image:
    """Title bumper: pastel block set + key-art poster on the right."""
    base = block_background(LW, LH, seed=3, tile_alpha=36).convert("RGBA")

    # decorative blocks
    for x, y, s, col in [(-70, 830, 300, PASTELS[1]), (1560, -70, 280, PASTELS[2]),
                         (-90, -80, 230, PASTELS[3])]:
        layer = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
        ImageDraw.Draw(layer).rounded_rectangle([x, y, x + s, y + s], radius=int(s * 0.24),
                                                fill=col + (120,))
        base = Image.alpha_composite(base, layer)

    # key art poster
    s_art, a_art = pop(t, 0.02, 0.50)
    art = rounded_image(keyart, (840, 473), 40, border=13)
    if a_art > 0.01:
        tmp = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
        paste_tilted(tmp, art, 1410, 545, -3.2, 0.30 * a_art)
        if a_art < 0.999:
            tmp.putalpha(tmp.getchannel("A").point(lambda v: int(v * a_art)))
        base = Image.alpha_composite(base, tmp)

    # title lines
    x0 = 470
    s1, a1 = pop(t, 0.10, 0.34)
    l1 = text_layer("BIBO, BOBI & COCO'S", 52, fill=INK, weight="ExtraBold")
    stamp(base, l1, x0, 250, s1, a1)

    s2, a2 = pop(t, 0.22, 0.46)
    l2 = text_layer("BIG ENGLISH", 148, fill=YELLOW, stroke=15, stroke_fill=INK)
    while l2.width > 800:
        l2 = l2.resize((int(l2.width * 0.94), int(l2.height * 0.94)), Image.LANCZOS)
    stamp(base, l2, x0, 385, s2, a2)

    s3, a3 = pop(t, 0.40, 0.46)
    l3 = text_layer("COMPILATION!", 132, fill=CORAL, stroke=14, stroke_fill=INK)
    while l3.width > 800:
        l3 = l3.resize((int(l3.width * 0.94), int(l3.height * 0.94)), Image.LANCZOS)
    stamp(base, l3, x0, 540, s3, a3)

    s4, a4 = pop(t, 0.62, 0.40)
    l4 = text_layer("9 EPISODES  ·  OPPOSITES  ·  PHONICS  ·  RIDDLES  ·  COLORS", 33,
                    fill=INK_SOFT, weight="Bold")
    while l4.width > 840:
        l4 = l4.resize((int(l4.width * 0.95), int(l4.height * 0.95)), Image.LANCZOS)
    stamp(base, l4, x0, 665, s4, a4)

    s5, a5 = pop(t, 0.82, 0.40)
    start = card_card((380, 112), radius=56, fill=GREEN)
    sd = ImageDraw.Draw(start)
    sd.polygon([(62, 32), (62, 80), (104, 56)], fill=WHITE)
    sd.text((124, 24), "START!", font=font(56, "ExtraBold"), fill=WHITE)
    stamp(base, start, x0, 780, s5, a5)

    brand_layer = brand_block(0.86, color=INK, sub="KIDS ENGLISH")
    s6, a6 = pop(t, 0.30, 0.40)
    stamp(base, brand_layer, 90 + brand_layer.width / 2, 985, 1.0, a6)
    return base


def outro_frame(t: float, total: float, keyart) -> Image.Image:
    base = block_background(LW, LH, seed=21, tile_alpha=36).convert("RGBA")
    for x, y, s, col in [(-80, -70, 280, PASTELS[4]), (1500, 800, 320, PASTELS[6])]:
        layer = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
        ImageDraw.Draw(layer).rounded_rectangle([x, y, x + s, y + s], radius=int(s * 0.24),
                                                fill=col + (120,))
        base = Image.alpha_composite(base, layer)

    s_art, a_art = pop(t, 0.05, 0.50)
    art = rounded_image(keyart, (760, 428), 40, border=13)
    if a_art > 0.01:
        tmp = Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
        paste_tilted(tmp, art, 1400, 520, 3.0, 0.30 * a_art)
        if a_art < 0.999:
            tmp.putalpha(tmp.getchannel("A").point(lambda v: int(v * a_art)))
        base = Image.alpha_composite(base, tmp)

    x0 = 490
    s1, a1 = pop(t, 0.10, 0.42)
    l1 = text_layer("GREAT JOB!", 150, fill=YELLOW, stroke=15, stroke_fill=INK)
    while l1.width > 720:
        l1 = l1.resize((int(l1.width * 0.94), int(l1.height * 0.94)), Image.LANCZOS)
    stamp(base, l1, x0, 200, s1, a1)

    s2, a2 = pop(t, 0.28, 0.40)
    l2 = text_layer("9 chapters learned today!", 58, fill=INK, weight="ExtraBold")
    stamp(base, l2, x0, 335, s2, a2)

    s3, a3 = pop(t, 0.46, 0.40)
    row = Image.new("RGBA", (760, 100), (0, 0, 0, 0))
    labels = [("BIG", CORAL), ("HOT", ORANGE), ("A B C", BLUE), ("COLORS", GREEN)]
    x = 0
    for txt, col in labels:
        c = card_card((180, 88), radius=44, fill=col)
        f = fit_font(ImageDraw.Draw(c), txt, 150, 40)
        draw_text_center(c, txt, 90, 44, f, fill=WHITE)
        row.alpha_composite(c, (x, 6))
        x += 195
    stamp(base, row, x0, 450, s3, a3)

    s4, a4 = pop(t, 0.58, 0.40)
    l4 = text_layer("New shorts every day at 8 AM!", 48, fill=INK_SOFT, weight="Bold")
    stamp(base, l4, x0, 570, s4, a4)

    s5, a5 = pop(t, 0.72, 0.40)
    sub = card_card((600, 112), radius=56, fill=CORAL)
    sd = ImageDraw.Draw(sub)
    sd.ellipse([34, 22, 104, 92], fill=WHITE)
    sd.polygon([(60, 42), (60, 72), (86, 57)], fill=CORAL)
    sd.text((126, 26), "LIKE & SUBSCRIBE", font=font(46, "ExtraBold"), fill=WHITE)
    stamp(base, sub, x0, 672, s5, a5)

    s6, a6 = pop(t, 0.86, 0.40)
    site = text_layer("Free worksheets & games: t8v5mvfywd-ux.github.io", 36,
                      fill=INK_SOFT, weight="SemiBold")
    stamp(base, site, x0, 790, s6, a6)

    brand_layer = brand_block(0.84, color=INK, sub="bloxabc_kids")
    stamp(base, brand_layer, 90 + brand_layer.width / 2, 960, 1.0, a6)
    return base


# ------------------------------------------------------------- thumbnail
def thumbnail(keyart) -> Image.Image:
    W, H = 1280, 720
    zoom = 1.10
    scale = max(W / keyart.width, H / keyart.height) * zoom
    nw, nh = int(keyart.width * scale), int(keyart.height * scale)
    big = keyart.convert("RGB").resize((nw, nh), Image.LANCZOS)
    top = 0
    bg = big.crop(((nw - W) // 2, top, (nw - W) // 2 + W, top + H))
    base = bg.convert("RGBA")

    # top banner with the headline
    banner_w, banner_h = 1230, 198
    banner = card_card((banner_w, banner_h), radius=44, fill=WHITE, alpha=246,
                       outline=INK, ow=8)
    bd = ImageDraw.Draw(banner)
    f1, f2 = font(112, "ExtraBold"), font(112, "ExtraBold")
    t1, t2 = "3 MIN ", "KIDS ENGLISH!"
    w1 = text_size(bd, t1, f1, 10)[0]
    w2 = text_size(bd, t2, f2, 10)[0]
    x0 = (banner_w - (w1 + w2)) // 2
    cy = banner_h // 2
    bd.text((x0, cy), t1, font=f1, anchor="lm", fill=CORAL, stroke_width=10, stroke_fill=INK)
    bd.text((x0 + w1, cy), t2, font=f2, anchor="lm", fill=BLUE, stroke_width=10,
            stroke_fill=INK)
    rot = banner.rotate(-1.6, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", rot.size, (26, 38, 68, 0))
    sh.putalpha(rot.getchannel("A").point(lambda v: int(v * 0.45)))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    base.alpha_composite(sh, (26, 28))
    base.alpha_composite(rot, (14, 10))

    lock = brand_block(0.72, color=WHITE, sub=None, plate=INK, plate_alpha=190)
    base.alpha_composite(lock, (W - lock.width - 18, H - lock.height - 16))
    return base.convert("RGB")


# ------------------------------------------------------------------ main
def main():
    os.makedirs(f"{ROOT}/assets", exist_ok=True)
    keyart = Image.open(f"{ROOT}/keyart_raw.png").convert("RGB")

    # per-episode landscape frames
    for ep in EPISODES:
        frame = ep_frame_landscape(ep, keyart)
        frame.convert("RGB").save(f"{ROOT}/assets/frame_l_{ep['n']:02d}.png")
        ep_frame_portrait(ep).save(f"{ROOT}/assets/frame_p_{ep['n']:02d}.png")
        print("frame", ep["n"], flush=True)

    # single stills for review
    for name, img in [
        ("card3", chapter_card_frame(EPISODES[2], 1.2, 0.9, keyart)),
        ("intro", intro_frame(2.2, 3.2, keyart)),
        ("outro", outro_frame(3.5, 4.0, keyart)),
        ("thumb", thumbnail(keyart)),
    ]:
        img.convert("RGB").save(f"{ROOT}/assets/review_{name}.png")
    print("done")


if __name__ == "__main__":
    main()
