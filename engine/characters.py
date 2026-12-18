#!/usr/bin/env python3
"""BloxABC character lock — the one place the trio's look is written down.

Every AI image/video prompt that shows Bibo, Bobi or Coco must be built from the
blocks below, word for word. Do not paraphrase them per episode: changing the
wording is exactly what makes the characters drift. To change a character, edit
this file + docs/characters.md together and bump CHAR_VERSION.

Reference images (PNG) live outside git in $BLOX_CHAR_DIR (default
assets/characters/), like fonts. See docs/characters.md.

usage (as a module):
    from characters import still_prompt, video_lock, REF_TRIO
    p = still_prompt("Blox House living room ...", cast=None)   # None = detect
"""
import os
import re

CHAR_VERSION = "v1"

ROOT = os.environ.get("BLOX_ROOT", os.path.join(os.path.dirname(__file__), ".."))
CHAR_DIR = os.environ.get("BLOX_CHAR_DIR", os.path.join(ROOT, "assets", "characters"))

# reference images (approved by 정건, kept out of git)
REF_TRIO = os.path.join(CHAR_DIR, f"trio_{CHAR_VERSION}.png")
REF = {
    "Bibo": os.path.join(CHAR_DIR, f"bibo_{CHAR_VERSION}.png"),
    "Bobi": os.path.join(CHAR_DIR, f"bobi_{CHAR_VERSION}.png"),
    "Coco": os.path.join(CHAR_DIR, f"coco_{CHAR_VERSION}.png"),
}

STYLE_LOCK = (
    "BloxABC house style: glossy plastic 3D toy figures in a Roblox-like blocky look, "
    "smooth cubes with slightly rounded edges, bright primary colors, soft even daylight, "
    "kid-friendly, no outlines."
)

LOCK = {
    "Bibo": (
        "Bibo: a blocky toy boy about 3 heads tall; big cube head, warm peach skin; "
        "short dark-brown hair showing at the front and sides; bright red baseball cap worn "
        "BACKWARDS with the brim at the back; two black oval eyes with one white sparkle each, "
        "short dark-brown eyebrows, small open smile; plain sunny-yellow short-sleeve t-shirt, "
        "royal-blue shorts, red sneakers with white soles; blocky arms with mitten-like block hands."
    ),
    "Bobi": (
        "Bobi: a blocky toy girl, same size and body shape as Bibo; big cube head, warm peach skin; "
        "chin-length chestnut-brown bob hair with straight bangs; mint-green ribbon headband with "
        "a small mint bow on top; black oval eyes with one white sparkle each, tiny eyelashes, "
        "soft pink cheeks, small smile; plain pastel-pink short-sleeve t-shirt, lavender shorts, "
        "white sneakers; blocky arms with mitten-like block hands."
    ),
    "Coco": (
        "Coco: a small blocky toy puppy whose head top reaches the kids' waist; cube head and "
        "box body with rounded edges; cream-white body; butter-yellow floppy square ears and a "
        "short butter-yellow tail; black square nose; round black eyes with one white sparkle "
        "each; thin red collar with no tag; four short block legs; a toy, never a real furry dog."
    ),
}

# Bibo when the story takes his cap away (e.g. Coco steals it)
BIBO_NOCAP = LOCK["Bibo"].replace(
    "bright red baseball cap worn BACKWARDS with the brim at the back",
    "NO cap in this shot (his red cap is missing), the same short dark-brown hair on top",
)

GUARD = (
    "Match the reference image exactly for every character: same face, proportions, colors "
    "and clothes. Use the reference only for the character design; make a new pose, "
    "background and camera for this scene. No letters, numbers or logos on the characters' "
    "clothes, no outfit or color changes, no extra characters, no realistic humans, no anime "
    "style, no fur, no watermark."
)

VIDEO_LOCK = (
    "characters stay on-model and match the input still exactly (Bibo backwards red cap + "
    "yellow tee + blue shorts, Bobi mint ribbon headband + pink tee + lavender shorts, Coco "
    "cream puppy with yellow ears and red collar); no outfit, color or face changes during the clip"
)

NAMES = ("Bibo", "Bobi", "Coco")


def detect_cast(text):
    """Characters named in a scene. None named -> all three (house default)."""
    cast = [n for n in NAMES if re.search(rf"\b{n}\b", text)]
    return cast or list(NAMES)


def cast_lock(cast, bibo_nocap=False):
    parts = []
    for n in cast:
        parts.append(BIBO_NOCAP if (n == "Bibo" and bibo_nocap) else LOCK[n])
    return " ".join(parts)


def still_prompt(scene, cast=None, bibo_nocap=False):
    """Full prompt for one AI still: style + character locks + scene + guard."""
    cast = cast or detect_cast(scene)
    return f"{STYLE_LOCK} {cast_lock(cast, bibo_nocap)} Scene: {scene} {GUARD}"


def ref_for(cast):
    """Reference image to pass with --edit: one character -> its sheet, else the trio."""
    if len(cast) == 1 and os.path.exists(REF[cast[0]]):
        return REF[cast[0]]
    return REF_TRIO


if __name__ == "__main__":
    print(still_prompt("Blox Park in soft snow; Bibo waves at the camera"))
