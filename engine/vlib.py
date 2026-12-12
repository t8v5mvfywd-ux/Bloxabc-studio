#!/usr/bin/env python3
"""Shared drawing helpers for BloxABC shorts (captions, badges, FX, emoji, render loop)."""
import math, subprocess, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
SS = 2
FONT = None
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

DARK  = (43, 27, 15, 255)
ORANGE= (255, 122, 0, 255)
RED   = (255, 72, 72, 255)
BLUE  = (32, 164, 255, 255)
PURPLE= (128, 72, 220, 255)
YELLOW= (255, 205, 40, 255)
PINK  = (255, 92, 150, 255)
GREEN = (60, 200, 90, 255)
TEAL  = (0, 176, 168, 255)
WHITE = (255, 255, 255, 255)
MINT  = (80, 210, 170, 255)
NAVY  = (36, 44, 92, 255)
GOLD  = (255, 176, 24, 255)


def set_font(path):
    global FONT
    FONT = path


def font(size):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([800])
    except Exception:
        pass
    return f


def emoji_img(ch, size):
    """Color emoji as an RGBA sprite resized to `size` px height (Noto Color Emoji is 109px bitmap)."""
    f = ImageFont.truetype(EMOJI_FONT, 109)
    img = Image.new("RGBA", (170, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.text((6, 4), ch, font=f, embedded_color=True)
    bb = img.getbbox()
    if not bb:
        return Image.new("RGBA", (size, size), (0, 0, 0, 0))
    img = img.crop(bb)
    k = size / img.height
    return img.resize((max(1, int(img.width * k)), size), Image.LANCZOS)


def draw_word(d, xy, text, fnt, main, outline):
    x, y = xy
    sw = int(fnt.size * 0.16)
    d.text((x, y + int(fnt.size * 0.055)), text, font=fnt,
           fill=(30, 18, 8, 105), stroke_width=sw, stroke_fill=(30, 18, 8, 105))
    d.text((x, y), text, font=fnt, fill=DARK, stroke_width=sw, stroke_fill=DARK)
    d.text((x, y), text, font=fnt, fill=outline,
           stroke_width=int(fnt.size * 0.085), stroke_fill=outline)
    d.text((x, y), text, font=fnt, fill=main)


def measure(text, size):
    f = font(size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    bb = tmp.textbbox((0, 0), text, font=f, stroke_width=int(size * 0.16))
    return bb[2] - bb[0], bb[3] - bb[1], bb


def make_element(text, size, fill, outline):
    w, h, bb = measure(text, size)
    pad = int(size * 0.30)
    cw, ch = int(w + pad * 2) * SS, int(h + pad * 2) * SS
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(size * SS)
    ox = pad * SS - bb[0]
    oy = pad * SS - bb[1]
    draw_word(d, (ox, oy), text, f, fill, outline)
    anchor = ((pad * SS + w * SS / 2) - cw / 2, (pad * SS + h * SS / 2) - ch / 2)
    return img, anchor


def make_line(elements, gap_ratio=0.14, emoji_after=None):
    """elements: list of (text, size, fill, outline). Returns (sprite, anchors, size)."""
    widths, heights, bbs = [], [], []
    for text, size, _, _ in elements:
        w, h, bb = measure(text, size)
        widths.append(w); heights.append(h); bbs.append(bb)
    maxsize = max(e[1] for e in elements)
    gap = int(maxsize * gap_ratio)
    total = sum(widths) + gap * (len(elements) - 1)
    pad = int(maxsize * 0.35)
    cw = int(total + pad * 2) * SS
    ch = int(max(heights) + pad * 2) * SS
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = pad
    anchors = []
    for (text, size, fill, outline), w, h, bb in zip(elements, widths, heights, bbs):
        f = font(size * SS)
        ox = (x - bb[0]) * SS
        oy = (pad + (max(heights) - h) / 2 - bb[1]) * SS
        draw_word(d, (ox, oy), text, f, fill, outline)
        anchors.append((((x + w / 2) - (pad + total / 2)) * SS,
                        ((pad + max(heights) / 2) - (pad + max(heights) / 2)) * SS))
        x += w + gap
    return img, anchors, (cw, ch)


def make_badge(text, size, fg, bg, border=None, pad_x=None, pad_y=None):
    """Rounded pill badge sprite with centered bold text."""
    w, h, bb = measure(text, size)
    pad_x = pad_x if pad_x is not None else int(size * 0.55)
    pad_y = pad_y if pad_y is not None else int(size * 0.28)
    cw, ch = int(w + pad_x * 2) * SS, int(h + pad_y * 2) * SS
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = int(ch * 0.34)
    sh = int(size * 0.10) * SS
    d.rounded_rectangle([sh, sh, cw - 1, ch - 1], radius=r, fill=(20, 14, 8, 90))
    d.rounded_rectangle([0, 0, cw - 1 - sh, ch - 1 - sh], radius=r, fill=bg,
                        outline=border or (255, 255, 255, 240), width=int(size * 0.09) * SS)
    f = font(size * SS)
    d.text((pad_x * SS - bb[0], pad_y * SS - bb[1]), text, font=f, fill=fg)
    anchor = ((cw - sh) / 2 - cw / 2, (ch - sh) / 2 - ch / 2)
    return img, anchor


def make_glow(radius, color):
    size = radius * 2
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    cx = cy = radius
    for y in range(size):
        for x in range(size):
            dd = math.hypot(x - cx, y - cy) / radius
            if dd >= 1:
                continue
            a = int(color[3] * (1 - dd) ** 2.2)
            px[x, y] = (color[0], color[1], color[2], a)
    return img.filter(ImageFilter.GaussianBlur(radius * 0.05))


def make_sunburst(radius, color, rays=20):
    size = radius * 2
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = cy = radius
    for i in range(rays):
        a0 = 2 * math.pi * i / rays
        a1 = a0 + (2 * math.pi / rays) * 0.34
        p1 = (cx + radius * math.cos(a0), cy + radius * math.sin(a0))
        p2 = (cx + radius * math.cos(a1), cy + radius * math.sin(a1))
        d.polygon([(cx, cy), p1, p2], fill=color)
    return img.filter(ImageFilter.GaussianBlur(radius * 0.035))


def make_star(size, color, glow=True):
    s = size
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = s / 2
    k = s * 0.16
    pts = [(c, 0), (c + k, c - k), (s, c), (c + k, c + k), (c, s), (c - k, c + k), (0, c), (c - k, c - k)]
    d.polygon(pts, fill=color)
    if glow:
        img = img.filter(ImageFilter.GaussianBlur(max(0.6, s * 0.02)))
    return img


def ease_out_back(k, s=1.9):
    k = max(0.0, min(1.0, k))
    return 1 + (s + 1) * (k - 1) ** 3 + s * (k - 1) ** 2


class Sprite:
    def __init__(self, img, anchor, center, ss=SS):
        self.img = img
        self.anchor = anchor
        self.center = center
        self.base = 1.0 / ss


def paste_sprite(base, sp, scale=1.0, angle=0.0, alpha=1.0, offset=(0, 0)):
    scale = scale * sp.base
    if scale <= 0.01 or alpha <= 0.01:
        return
    img = sp.img
    if abs(scale - 1.0) > 0.002:
        nw, nh = max(1, int(img.width * scale)), max(1, int(img.height * scale))
        img = img.resize((nw, nh), Image.LANCZOS)
    if abs(angle) > 0.2:
        img = img.rotate(angle, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = img.getchannel("A").point(lambda v: int(v * alpha))
        img = img.copy(); img.putalpha(a)
    ax = sp.anchor[0] * (img.width / sp.img.width)
    ay = sp.anchor[1] * (img.height / sp.img.height)
    x = int(round(sp.center[0] + offset[0] - img.width / 2 - ax))
    y = int(round(sp.center[1] + offset[1] - img.height / 2 - ay))
    base.alpha_composite(img, (x, y))


def pop_in(base, sp, t, t0, dur=0.30, overshoot=1.9, wob=2.5, bob=0.0, color_alpha=1.0):
    """Scale/rotate pop-in used by every caption."""
    lt = t - t0
    if lt < 0:
        return
    k = min(1.0, lt / dur)
    sc = 0.38 + 0.62 * ease_out_back(k, overshoot)
    ang = wob * math.exp(-4 * k) * math.sin(9 * k)
    off = (0, bob * math.sin(2 * math.pi * 0.85 * lt)) if bob else (0, 0)
    paste_sprite(base, sp, scale=sc, angle=ang, alpha=color_alpha, offset=off)


def render(base_path, out_path, draw_fn, total_frames=None, f0=0, f1=None):
    total_frames = total_frames or int(round(19.0 * FPS))
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", out_path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", base_path,
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    import time
    t_start = time.time()
    if f1 is None:
        f1 = total_frames
    for _ in range(f0):
        dec.stdout.read(W * H * 3)
    for i in range(f0, f1):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3:
            break
        fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
        base = draw_fn(fr, i / FPS)
        p.stdin.write(base.convert("RGB").tobytes())
        if i % 30 == 0:
            print(f"frame {i}/{total_frames}  {time.time()-t_start:.0f}s", flush=True)
    p.stdin.close(); p.wait()
    dec.kill(); dec.stdout.close(); dec.wait()
    print("done", out_path)


def stills(base_path, out_prefix, times, draw_fn):
    for ts in times:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ts:.3f}", "-i", base_path,
                              "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                             capture_output=True).stdout
        fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()
        base = draw_fn(fr, ts)
        base.convert("RGB").save(f"{out_prefix}_{ts:.2f}.jpg", quality=92)
        print("still", ts)


def camera(img_rgb, t, zoom_fn, shake_fn):
    z = zoom_fn(t)
    sx, sy = shake_fn(t)
    img = Image.fromarray(img_rgb)
    cw, ch = W / z, H / z
    cx, cy = W / 2 + sx, H / 2 + sy
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return img.transform((W, H), Image.EXTENT, box, resample=Image.BILINEAR).convert("RGBA")


def apply_flash(base, fl):
    if not fl:
        return base
    r, g, b, a = fl
    arr = np.array(base.convert("RGB"), dtype=np.float32)
    arr = arr * (1 - a) + np.array([r, g, b], dtype=np.float32) * a
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
