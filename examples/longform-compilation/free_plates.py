#!/usr/bin/env python3
"""Free (no AI, no cost) 16:9 plates for episodes that have no AI plates yet.

Reads the same 9:16 source frames as gen_plates.py (src/ep{N}_s{1..4}.png) and
writes plates/ep{NN}_s{1..4}.png at the size render_wide.py expects.

modes
  blur  (default) the whole 9:16 frame in the middle, a blurred and darkened
        copy of it filling the sides. Nothing is cut, but captions burnt into
        the frame stay visible.
  crop  a 16:9 band from the frame (centre, or --y 0.0~1.0 for its position).
        Fills the screen, but cuts the top and bottom: check heads and feet.

usage: python3 free_plates.py 11 16              # blur
       python3 free_plates.py 11 16 --mode crop --y 0.55
       python3 free_plates.py 16 --sheet         # also writes plates/contact_ep16.png

env: BLOX_WIDE_DIR (default: $BLOX_LF_DIR/wide), same as gen_plates.py
Existing plates are never overwritten unless --force is given.
"""
import argparse
import os

from PIL import Image, ImageEnhance, ImageFilter

W, H = 1920, 1080
ZOOM = 1.12                      # render_wide.PLATE_ZOOM_MAX
PW, PH = round(W * ZOOM), round(H * ZOOM)

WIDE = os.environ.get("BLOX_WIDE_DIR",
                      os.path.join(os.environ.get("BLOX_LF_DIR", "."), "wide"))
SRC = os.path.join(WIDE, "src")
OUT = os.path.join(WIDE, "plates")


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def blur_plate(im):
    bg = cover(im, PW, PH).filter(ImageFilter.GaussianBlur(40))
    bg = ImageEnhance.Brightness(bg).enhance(0.72)
    s = PH / im.height
    fg = im.resize((round(im.width * s), PH), Image.LANCZOS)
    bg.paste(fg, ((PW - fg.width) // 2, 0))
    return bg


def crop_plate(im, y):
    band_h = round(im.width * 9 / 16)
    top = round((im.height - band_h) * max(0.0, min(1.0, y)))
    return im.crop((0, top, im.width, top + band_h)).resize((PW, PH), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("eps", nargs="+", type=int)
    ap.add_argument("--mode", choices=("blur", "crop"), default="blur")
    ap.add_argument("--y", type=float, default=0.5, help="crop band position 0=top 1=bottom")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--sheet", action="store_true", help="write a 2x2 contact sheet per episode")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    for ep in a.eps:
        made = []
        for i in (1, 2, 3, 4):
            src = os.path.join(SRC, f"ep{ep}_s{i}.png")
            out = os.path.join(OUT, f"ep{ep:02d}_s{i}.png")
            if not os.path.exists(src):
                print("missing", src)
                continue
            if os.path.exists(out) and not a.force:
                print("skip (exists)", out)
                made.append(out)
                continue
            im = Image.open(src).convert("RGB")
            pl = blur_plate(im) if a.mode == "blur" else crop_plate(im, a.y)
            pl.save(out)
            print("wrote", out, a.mode)
            made.append(out)
        if a.sheet and made:
            sheet = Image.new("RGB", (W, H))
            for k, p in enumerate(made[:4]):
                t = Image.open(p).resize((W // 2, H // 2))
                sheet.paste(t, ((k % 2) * W // 2, (k // 2) * H // 2))
            sp = os.path.join(OUT, f"contact_ep{ep:02d}.png")
            sheet.save(sp)
            print("sheet", sp)


if __name__ == "__main__":
    main()
