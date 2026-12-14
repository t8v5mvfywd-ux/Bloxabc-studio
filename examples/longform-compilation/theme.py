"""BloxABC longform frame/card renderer (PIL).

Shared theme helpers: fonts, pastel block background, rounded cards, pop easing.
"""
from __future__ import annotations

import math
import os
import random
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_PATH = os.environ.get("BLOX_FONT", "assets/Baloo2.ttf")

# --- brand palette -------------------------------------------------------
CREAM = (255, 249, 235)
SKY = (222, 242, 255)
INK = (28, 42, 66)
INK_SOFT = (74, 92, 120)
WHITE = (255, 255, 255)

CORAL = (255, 92, 92)
YELLOW = (255, 205, 60)
GREEN = (86, 200, 120)
BLUE = (72, 149, 255)
PURPLE = (160, 120, 240)
MINT = (94, 214, 190)
PINK = (255, 148, 190)
ORANGE = (255, 152, 62)

PASTELS = [
    (255, 214, 224), (214, 240, 255), (255, 240, 200), (222, 249, 224),
    (235, 226, 255), (255, 231, 214), (214, 248, 244), (252, 226, 255),
]


@lru_cache(maxsize=64)
def font(size: int, weight: str = "ExtraBold") -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(FONT_PATH, size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


# --- easing --------------------------------------------------------------
def ease_out_back(t: float, s: float = 1.9) -> float:
    t = max(0.0, min(1.0, t))
    return 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def ease_in_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(len(a)))


# --- background ----------------------------------------------------------
def block_background(w: int, h: int, seed: int = 7, light: float = 1.0,
                     tile_alpha: int = 26) -> Image.Image:
    """Soft cream→sky gradient with a pastel block-tile texture."""
    top = lerp(CREAM, WHITE, 0.25 * light)
    bot = lerp(SKY, WHITE, 0.15)
    img = Image.new("RGB", (w, h), top)
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        d.line([(0, y), (w, y)], fill=lerp(top, bot, t))

    # diagonal soft wash
    wash = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wash)
    for i in range(18):
        r = int(max(w, h) * (0.55 + i * 0.05))
        a = int(6 * (1 - i / 18))
        wd.ellipse([w * 0.15 - r, -h * 0.3 - r * 0.4, w * 0.15 + r, -h * 0.3 + r * 1.4],
                   fill=(255, 255, 255, a))
    img = Image.alpha_composite(img.convert("RGBA"), wash)

    # pastel block tiles
    rng = random.Random(seed)
    tiles = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(tiles)
    step = max(64, int(h / 11))
    for gy in range(-1, h // step + 2):
        for gx in range(-1, w // step + 2):
            x = gx * step + step // 2
            y = gy * step + step // 2
            if rng.random() < 0.55:
                continue
            col = rng.choice(PASTELS)
            s = int(step * rng.uniform(0.42, 0.72))
            off = rng.uniform(-0.18, 0.18) * step
            td.rounded_rectangle([x - s / 2 + off, y - s / 2, x + s / 2 + off, y + s / 2],
                                 radius=int(s * 0.28), fill=col + (tile_alpha,))
    tiles = tiles.filter(ImageFilter.GaussianBlur(0.6))
    img = Image.alpha_composite(img, tiles)
    return img.convert("RGB")


def soft_shadow(w: int, h: int, radius: int, blur: int = 26,
                color=(60, 80, 120, 70), spread: int = 0) -> Image.Image:
    layer = Image.new("RGBA", (w + blur * 4, h + blur * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([blur * 2 - spread, blur * 2 - spread,
                         blur * 2 + w + spread, blur * 2 + h + spread],
                        radius=radius + spread, fill=color)
    return layer.filter(ImageFilter.GaussianBlur(blur))


def paste_shadowed(base: Image.Image, card: Image.Image, xy, radius: int,
                   shadow_blur: int = 26, shadow_alpha: int = 70, dy: int = 14):
    w, h = card.size
    sh = soft_shadow(w, h, radius, shadow_blur, (58, 78, 118, shadow_alpha))
    bx = int(xy[0] - shadow_blur * 2)
    by = int(xy[1] - shadow_blur * 2 + dy)
    base.alpha_composite(sh, (bx, by))
    base.alpha_composite(card, (int(xy[0]), int(xy[1])))


def rounded_image(img: Image.Image, size, radius: int, border: int = 0,
                  border_fill=WHITE) -> Image.Image:
    """Resize-cover img into size with rounded corners (+optional border)."""
    tw, th = size
    scale = max(tw / img.width, th / img.height)
    nw, nh = max(tw, int(math.ceil(img.width * scale))), max(th, int(math.ceil(img.height * scale)))
    resized = img.resize((nw, nh), Image.LANCZOS)
    left = (nw - tw) // 2
    top = (nh - th) // 2
    resized = resized.crop((left, top, left + tw, top + th)).convert("RGBA")

    if border:
        canvas = Image.new("RGBA", (tw + border * 2, th + border * 2), (0, 0, 0, 0))
        mask = Image.new("L", (tw, th), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, tw - 1, th - 1], radius=radius, fill=255)
        canvas.paste(resized, (border, border), mask)
        d = ImageDraw.Draw(canvas)
        d.rounded_rectangle([border // 2, border // 2, tw + border - 1 - border // 2,
                             th + border - 1 - border // 2],
                            radius=radius + border // 2, outline=border_fill, width=border)
        out = canvas
    else:
        mask = Image.new("L", (tw, th), 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, tw - 1, th - 1], radius=radius, fill=255)
        out = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
        out.paste(resized, (0, 0), mask)
    return out


# --- text helpers --------------------------------------------------------
def text_size(draw: ImageDraw.ImageDraw, txt: str, f: ImageFont.FreeTypeFont,
              stroke: int = 0) -> tuple[int, int]:
    box = draw.textbbox((0, 0), txt, font=f, stroke_width=stroke)
    return box[2] - box[0], box[3] - box[1]


def fit_font(draw, txt, max_w, start_size, weight="ExtraBold", stroke=0, min_size=18):
    size = start_size
    while size > min_size:
        f = font(size, weight)
        w, _ = text_size(draw, txt, f, stroke)
        if w <= max_w:
            return f
        size -= 2
    return font(min_size, weight)


def draw_text_center(img: Image.Image, txt: str, cx: int, cy: int, f,
                     fill=WHITE, stroke: int = 0, stroke_fill=INK, shadow=None):
    d = ImageDraw.Draw(img)
    box = d.textbbox((0, 0), txt, font=f, stroke_width=stroke)
    w, h = box[2] - box[0], box[3] - box[1]
    xy = (cx - w / 2 - box[0], cy - h / 2 - box[1])
    if shadow:
        d.text((xy[0] + shadow[0], xy[1] + shadow[1]), txt, font=f, fill=shadow[2],
               stroke_width=stroke, stroke_fill=shadow[2])
    d.text(xy, txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return w, h


def pill(img: Image.Image, cx: int, cy: int, txt: str, size: int = 30,
         bg=BLUE, fg=WHITE, padx: int = 26, pady: int = 12, radius: int = 999,
         weight="Bold", outline=None, ow: int = 0):
    d = ImageDraw.Draw(img)
    f = font(size, weight)
    w, h = text_size(d, txt, f)
    bw, bh = w + padx * 2, h + pady * 2 + int(size * 0.22)
    layer = Image.new("RGBA", (bw + 8, bh + 8), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle([4, 4, 4 + bw, 4 + bh], radius=min(radius, bh // 2),
                         fill=bg, outline=outline, width=ow)
    img.alpha_composite(layer, (int(cx - bw / 2 - 4), int(cy - bh / 2 - 4)))
    draw_text_center(img, txt, cx, cy + int(size * 0.06), f, fill=fg)
    return bw, bh


def block_icon(size: int, color=CORAL, studs: bool = True) -> Image.Image:
    """Little toy brick mark for the brand lockup."""
    s = size
    img = Image.new("RGBA", (s, int(s * 0.9)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, int(s * 0.16), s - 1, int(s * 0.9) - 1],
                        radius=int(s * 0.16), fill=color)
    if studs:
        for i in range(2):
            cx = s * (0.3 + i * 0.4)
            d.rounded_rectangle([cx - s * 0.13, 0, cx + s * 0.13, int(s * 0.24)],
                                radius=int(s * 0.06), fill=lerp(color, WHITE, 0.25))
    # highlight
    d.rounded_rectangle([int(s * 0.1), int(s * 0.22), int(s * 0.9), int(s * 0.34)],
                        radius=int(s * 0.05), fill=lerp(color, WHITE, 0.35))
    return img
