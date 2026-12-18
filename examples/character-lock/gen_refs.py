#!/usr/bin/env python3
"""Make the first BloxABC character reference sheets (run once, then 정건 picks).

Bibo already has an approved 3D look: the channel profile icon
(site repo assets/img/profile-icon.png). We use it as the --edit reference so
Bobi and Coco come out in the same render style and scale.

steps:
  1. cp <site repo>/assets/img/profile-icon.png $BLOX_CHAR_DIR/bibo_source.png
  2. python3 gen_refs.py cands      # 3 candidates each: bibo / bobi / coco sheets
  3. 정건 picks one per character -> save as bibo_v1.png, bobi_v1.png, coco_v1.png
  4. python3 gen_refs.py trio       # trio_v1 candidates from the 3 picked sheets
  5. 정건 picks one -> trio_v1.png. Done: every still now uses these.

env: BLOX_CHAR_DIR (default <repo>/assets/characters), BLOX_IMAGES_CWD (default /workspace)
"""
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "engine"))
from characters import CHAR_DIR, CHAR_VERSION, LOCK, STYLE_LOCK, REF  # noqa: E402

CWD = os.environ.get("BLOX_IMAGES_CWD", "/workspace")
os.makedirs(CHAR_DIR, exist_ok=True)
SRC = os.path.join(CHAR_DIR, "bibo_source.png")

SHEET = ("Character reference sheet of {name} only, on a plain light-grey background: "
         "full body front view, three-quarter view, side view and back view in a row, plus "
         "three face close-ups (happy, surprised, laughing). Same render style, lighting and "
         "scale as the boy in the reference image. No text, no labels, no other characters.")

TRIO = ("Line-up of the three friends standing side by side on a plain light-grey background, "
        "full body, facing the camera, Bibo left, Bobi middle, Coco right in front of them. "
        "Copy each one exactly from the reference sheet. No text, no labels.")


def images(prompt, src, out):
    r = subprocess.run(["images", prompt, "--edit", os.path.relpath(src, CWD),
                        "--out", os.path.relpath(out, CWD)],
                       capture_output=True, text=True, cwd=CWD)
    ok = os.path.exists(out) and os.path.getsize(out) > 1000
    print(("ok " if ok else "FAIL ") + out, r.stderr.strip()[:160], flush=True)
    return ok


def cands(n=3):
    if not os.path.exists(SRC):
        sys.exit(f"missing {SRC} (copy the site profile icon first)")
    for name in ("Bibo", "Bobi", "Coco"):
        prompt = f"{STYLE_LOCK} {LOCK[name]} {SHEET.format(name=name)}"
        for i in range(1, n + 1):
            images(prompt, SRC, os.path.join(CHAR_DIR, f"cand_{name.lower()}_{i}.png"))


def trio(n=3):
    from PIL import Image
    missing = [p for p in REF.values() if not os.path.exists(p)]
    if missing:
        sys.exit("pick the sheets first: " + ", ".join(missing))
    sheets = [Image.open(REF[k]).convert("RGB") for k in ("Bibo", "Bobi", "Coco")]
    h = min(s.height for s in sheets)
    sheets = [s.resize((int(s.width * h / s.height), h)) for s in sheets]
    board = Image.new("RGB", (sum(s.width for s in sheets), h), (235, 235, 235))
    x = 0
    for s in sheets:
        board.paste(s, (x, 0))
        x += s.width
    combo = os.path.join(CHAR_DIR, f"sheets_{CHAR_VERSION}.png")
    board.save(combo)
    prompt = f"{STYLE_LOCK} {LOCK['Bibo']} {LOCK['Bobi']} {LOCK['Coco']} {TRIO}"
    for i in range(1, n + 1):
        images(prompt, combo, os.path.join(CHAR_DIR, f"cand_trio_{i}.png"))


if __name__ == "__main__":
    {"cands": cands, "trio": trio}.get((sys.argv[1:] or ["cands"])[0], cands)()
