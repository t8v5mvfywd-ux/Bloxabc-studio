#!/usr/bin/env python3
"""Rewrite the character part of READY episodes' prompts to the v1 character lock.

Only status == "ready" episodes are touched; scheduled/published episodes and
하피's fields (status, published_at, links) are never changed.

  visual: "Roblox-style blocky characters: Bibo (...), Bobi (...), Coco (...). <scene>"
       -> characters.still_prompt(<scene>)  (style + full character locks + scene + guard)
  video : the "characters stay on-model (...)" phrase -> characters.VIDEO_LOCK
  + "char_lock": "v1" (or "v1 nocap" when the story takes Bibo's cap away)

The visual stays self-contained (README 5절: 외형을 매 장면 반복), so whoever
generates the still can paste it as is; the locked wording comes from one file.

usage: python3 normalize_queue.py [--dry]
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
from characters import CHAR_VERSION, VIDEO_LOCK, still_prompt  # noqa: E402

ROOT = os.environ.get("BLOX_ROOT", os.path.join(HERE, "..", ".."))
QUEUE = os.path.join(ROOT, "episodes", "queue.json")
OLD_V = re.compile(r"^Roblox-style blocky characters: Bibo \([^)]*\), Bobi \([^)]*\), Coco \([^)]*\)\. ")
OLD_VID = re.compile(r"characters stay on-model \([^)]*\)")
NOCAP = re.compile(r"bare head|no red cap|cap is gone|cap is missing", re.I)


def main(dry=False):
    raw = open(QUEUE).read()
    q = json.loads(raw)
    changed = []
    for ep in q["episodes"]:
        if ep.get("status") != "ready":
            continue
        nocap = bool(NOCAP.search(ep.get("hook", "") + " " + ep["scenes"][0].get("visual", "")))
        touched = False
        for sc in ep["scenes"]:
            v = sc.get("visual", "")
            if OLD_V.match(v):
                scene = OLD_V.sub("", v)
                sc["visual"] = still_prompt(scene, bibo_nocap=nocap)
                touched = True
            vid = sc.get("video")
            if vid and OLD_VID.search(vid):
                lock = VIDEO_LOCK.replace("Bibo backwards red cap", "Bibo with no cap, same dark-brown hair") if nocap else VIDEO_LOCK
                sc["video"] = OLD_VID.sub(lock, vid)
                touched = True
        if touched:
            ep["char_lock"] = CHAR_VERSION + (" nocap" if nocap else "")
            changed.append(ep["id"] + (" (nocap)" if nocap else ""))
    print("ready episodes updated:", ", ".join(changed) or "none")
    if changed and not dry:
        open(QUEUE, "w").write(json.dumps(q, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main("--dry" in sys.argv)
