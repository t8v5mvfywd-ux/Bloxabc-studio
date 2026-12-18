#!/usr/bin/env python3
"""Make one scene still for a queue episode, locked to the character references.

usage: python3 still.py ep-31 2 out.png [ref.png]   # episode id, scene number (1-4), output
       ref.png: optional override (before the v1 sheets exist: the episode's first approved still)

It builds the prompt from engine/characters.py (style + character locks + the
scene text + guard) and always passes the approved reference sheet with --edit.
Never generate a character still from text alone.

env: BLOX_CHAR_DIR, BLOX_IMAGES_CWD (default /workspace), BLOX_ROOT
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
from characters import STYLE_LOCK, GUARD, still_prompt, detect_cast, ref_for  # noqa: E402

ROOT = os.environ.get("BLOX_ROOT", os.path.join(HERE, "..", ".."))
CWD = os.environ.get("BLOX_IMAGES_CWD", "/workspace")
SEP = "). "  # end of the old inline character list in queue visuals


def scene_text(visual):
    """Scene part of a queue visual (drops any inline character description)."""
    if visual.startswith(STYLE_LOCK) and " Scene: " in visual:
        return visual.split(" Scene: ", 1)[1].replace(" " + GUARD, "")
    if visual.startswith("Roblox-style blocky characters:") and SEP in visual:
        return visual.split(SEP, 1)[1]
    return visual


def main(ep_id, n, out, ref=None):
    q = json.load(open(os.path.join(ROOT, "episodes", "queue.json")))
    ep = next(e for e in q["episodes"] if e["id"] == ep_id)
    sc = ep["scenes"][int(n) - 1]
    scene = scene_text(sc["visual"])
    cast = detect_cast(scene)
    nocap = "nocap" in ep.get("char_lock", "")
    ref = ref or ref_for(cast)
    if not os.path.exists(ref):
        sys.exit(f"missing reference {ref} — see docs/characters.md 4절")
    prompt = still_prompt(scene, cast, bibo_nocap=nocap)
    r = subprocess.run(["images", prompt, "--edit", os.path.relpath(ref, CWD),
                        "--out", os.path.relpath(out, CWD)],
                       capture_output=True, text=True, cwd=CWD)
    ok = os.path.exists(out) and os.path.getsize(out) > 1000
    print(("ok " if ok else "FAIL ") + out, "ref=" + os.path.basename(ref),
          r.stderr.strip()[:160], flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:]))
