#!/usr/bin/env python3
"""Generate 16:9 wide plates for the BloxABC longform compilation.

Each of the 9 episodes is cut into 4 shots; for every shot we take one
representative frame from the approved 9:16 source and ask the image model to
extend it into a full 16:9 landscape (same characters, same scale, no text).

usage: python3 gen_plates.py [ep ...]     # e.g. python3 gen_plates.py 1 2
       python3 gen_plates.py all

env: BLOX_WIDE_DIR (default: $BLOX_LF_DIR/wide) — reads src/, writes plates/
"""
import os
import subprocess
import sys

WIDE = os.environ.get("BLOX_WIDE_DIR",
                     os.path.join(os.environ.get("BLOX_LF_DIR", "."), "wide"))
SRC = os.path.join(WIDE, "src")
OUT = os.path.join(WIDE, "plates")
os.makedirs(OUT, exist_ok=True)

BASE = ("Turn this vertical 9:16 kids cartoon frame into a wide 16:9 landscape shot "
        "for a preschool English video. Keep every character exactly as in the original "
        "frame - the blocky toy boy in the red cap, yellow t-shirt and blue shorts, the "
        "toy girl with the mint-lavender ribbon headband and pastel pink t-shirt, and the "
        "small cream-and-yellow toy puppy - with the same faces, clothes, glossy plastic "
        "3D toy look and the same size and position in the frame. Keep the key props and "
        "the giant egg unchanged. Extend the scenery naturally to the left and right "
        "edges at the same scale, perspective and lighting: {scene}. Remove every word, "
        "letter, caption, label, badge, speech bubble and sticker so the final image has "
        "no text anywhere. Bright, cheerful, clean, high quality, vibrant colors, soft "
        "daylight, kid-friendly. No text, no letters, no watermark, no logo.")

SCENES = {
    1: "green toy-block park with a playground slide, bright green and pink block trees, wooden fence, blue sky with fluffy clouds",
    2: "sunny toy-block park, one side warm sandy beach with a big sun, the other side snowy ground with a small snowman, block trees and a playground slide",
    3: "toy-block park with a slide, green grass, block trees, blue sky, red balloons floating",
    4: "toy-block park with green grass, block trees, wooden fence, playground slide, blue sky with clouds, confetti in the air",
    5: "toy-block park and a grey toy road with white lane markings, green grass, block trees, playground slide, blue sky",
    6: "toy-block park with green grass, block trees, wooden fence, playground slide, blue sky with confetti",
    7: "snowy winter village at night, wooden log cabin with warm glowing windows, pine trees covered in snow, falling snow, deep blue sky",
    8: "snowy winter village at golden hour, wooden log cabin, snow covered pine trees, soft blue sky",
    9: "toy-block park with green grass, block trees, playground slide, balloons and paint buckets, blue sky",
    11: "bright toy-block house kitchen, pastel block cabinets, a big window with blue sky, a kite and a toy lion nearby",
    13: "bright toy-block park with green grass, block trees, a red apple tree, a ball and a small pond with ducks, blue sky",
    18: "toy-block park at dusk with twinkling stars in the sky, a grey toy road with small colorful toy cars, block trees",
    32: "cozy toy-block kitchen with a plate of gingerbread cookies, golden jingle bells hanging in a row, warm light",
    35: "snowy toy-block park with falling snowflakes, snow covered block trees, pale blue winter sky",
    36: "cozy living room with a brick fireplace, Christmas stockings hanging on the mantel, warm light",
    37: "cozy living room with a decorated Christmas tree and wrapped presents under it, warm light",
    16: "snowy toy-block park, a friendly snowman, snow covered block trees, soft falling snow, pale blue winter sky",
}

EPS = list(range(1, 10)) + [11, 16]          # 11 = J K L, 16 = M N O (Phonics Egg A~O compilation)
EXTRA_EPS = [13, 18, 32, 35, 36, 37]          # Count with Coco #1~#6 (compilation #4) — only when named, never in "all"
JOBS = {n: [(f"s{i}", n) for i in (1, 2, 3, 4)] for n in EPS + EXTRA_EPS}


def gen(ep, shot, scene_ep):
    src = os.path.join(SRC, f"ep{ep}_{shot}.png")
    out = os.path.join(OUT, f"ep{ep:02d}_{shot}.png")
    if not os.path.exists(src):
        print("missing", src, flush=True)
        return False
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        print("skip", out, flush=True)
        return True
    prompt = BASE.format(scene=SCENES[scene_ep])
    r = subprocess.run(["images", prompt, "--edit", os.path.relpath(src, "/workspace"),
                        "--out", os.path.relpath(out, "/workspace")],
                       capture_output=True, text=True, cwd="/workspace")
    ok = os.path.exists(out) and os.path.getsize(out) > 1000
    print(("ok " if ok else "FAIL ") + out, r.stdout.strip()[:160], r.stderr.strip()[:160], flush=True)
    return ok


if __name__ == "__main__":
    want = sys.argv[1:] or ["all"]
    eps = EPS if want[0] == "all" else [int(x) for x in want]
    for ep in eps:
        for shot, scene_ep in JOBS[ep]:
            gen(ep, shot, scene_ep)
