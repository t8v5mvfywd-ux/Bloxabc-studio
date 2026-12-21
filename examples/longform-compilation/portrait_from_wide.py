#!/usr/bin/env python3
"""Portrait (9:16) version of a wide compilation, for TikTok / Instagram Reels.

render_wide.py makes the 16:9 YouTube file. The old portrait builder (build.py)
only knows compilation #1, so this script builds the 1080x1920 file from what the
wide build already made:

  - episode chapters  -> the original vertical short (media/<file>), first 19.0 s, video only
  - intro / bumpers / outro -> cut from the wide final mp4, centred on a blurred copy of itself
  - audio             -> copied as-is from the wide final mp4 (already -14 LUFS), so the
                         timing is identical to the YouTube file

usage (after render_wide.py mux):
    export BLOX_WIDE_CFG=christmas_wide.json
    python3 portrait_from_wide.py            # out/<output_stem>_portrait.mp4
    python3 portrait_from_wide.py plan       # print segments only

env: BLOX_LF_DIR (work folder), BLOX_MEDIA_DIR (default $BLOX_LF_DIR/media),
     BLOX_WIDE_CFG (same config as render_wide.py)
"""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("BLOX_LF_DIR", ".")
MEDIA = os.environ.get("BLOX_MEDIA_DIR", os.path.join(ROOT, "media"))
CFG_PATH = os.environ.get("BLOX_WIDE_CFG", "wide.json")
if not os.path.isabs(CFG_PATH):
    CFG_PATH = os.path.join(HERE, CFG_PATH)
CFG = json.load(open(CFG_PATH, encoding="utf-8"))

FPS = CFG.get("spec", {}).get("fps", 30)
PW, PH = 1080, 1920
T = CFG["timing"]
STEM = CFG.get("output_stem", "bloxabc_compilation_wide")
WIDE_MP4 = os.path.join(ROOT, "out", f"{STEM}_raw.mp4")
OUT_MP4 = os.path.join(ROOT, "out", f"{STEM}_portrait.mp4")
SEG_DIR = os.path.join(ROOT, "out", f"{STEM}_portrait_segs")
VENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-profile:v", "high",
        "-pix_fmt", "yuv420p", "-g", "60", "-r", str(FPS)]


def timeline():
    """Same rule as render_wide.build_timeline() / build_audio_wide.timeline()."""
    segs = [dict(kind="intro", dur=T["intro_s"])]
    for i, ch in enumerate(CFG["chapters"]):
        if i:
            segs.append(dict(kind="card", ch=ch["n"], dur=ch.get("card_s", T["chapter_bumper_s"])))
        segs.append(dict(kind="ep", ch=ch["n"], dur=T["episode_s"]))
    segs.append(dict(kind="outro", dur=T["outro_s"]))
    t = 0
    for s in segs:
        s["f0"] = t
        s["frames"] = int(round(s["dur"] * FPS))
        t += s["frames"]
    return segs, t


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def frames_of(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets",
                          "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", path],
                         check=True, capture_output=True, text=True).stdout.strip()
    return int(out)


def main():
    segs, total = timeline()
    chs = {c["n"]: c for c in CFG["chapters"]}
    if (sys.argv[1:] or [""])[0] == "plan":
        for s in segs:
            name = s["kind"] if s["kind"] in ("intro", "outro") else f'{s["kind"]} ch{s["ch"]} {chs[s["ch"]]["title"]}'
            print(f'{s["f0"] / FPS:7.2f}  {s["frames"]:4d}f  {name}')
        print("total", total, "frames =", total / FPS, "s")
        return
    if not os.path.exists(WIDE_MP4):
        sys.exit(f"missing {WIDE_MP4} - run render_wide.py mux first")
    shutil.rmtree(SEG_DIR, ignore_errors=True)
    os.makedirs(SEG_DIR)
    blur = (f"[0:v]split[a][b];[a]scale={PW}:{PH}:force_original_aspect_ratio=increase,"
            f"crop={PW}:{PH},boxblur=24:2,eq=brightness=-0.06[bg];[b]scale={PW}:-2[fg];"
            f"[bg][fg]overlay=(W-w)/2:(H-h)/2,fps={FPS},format=yuv420p")
    vert = (f"scale={PW}:{PH}:force_original_aspect_ratio=decrease,"
            f"pad={PW}:{PH}:(ow-iw)/2:(oh-ih)/2:white,fps={FPS},format=yuv420p")
    lst = []
    for i, s in enumerate(segs):
        out = os.path.join(SEG_DIR, f"{i:02d}_{s['kind']}.mp4")
        if s["kind"] == "ep":
            src = os.path.join(MEDIA, chs[s["ch"]]["file"])
            if not os.path.exists(src):
                sys.exit(f"missing {src}")
            run(["ffmpeg", "-y", "-i", src, "-an", "-vf", vert, "-frames:v", str(s["frames"]),
                 *VENC, out])
        else:
            # half a frame early, so rounding never drops the segment's first frame
            ss = max(0.0, (s["f0"] - 0.5) / FPS)
            run(["ffmpeg", "-y", "-ss", f"{ss:.4f}", "-i", WIDE_MP4, "-an",
                 "-filter_complex", blur, "-frames:v", str(s["frames"]), *VENC, out])
        got = frames_of(out)
        if got != s["frames"]:
            sys.exit(f"{out}: {got} frames, expected {s['frames']} (source too short?)")
        lst.append(out)
        print(f"seg {i:02d} {s['kind']:5s} {got}f")
    listfile = os.path.join(SEG_DIR, "list.txt")
    with open(listfile, "w") as f:
        f.writelines(f"file '{os.path.abspath(p)}'\n" for p in lst)
    picture = os.path.join(SEG_DIR, "picture.mp4")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", listfile, "-c", "copy", picture])
    run(["ffmpeg", "-y", "-i", picture, "-i", WIDE_MP4, "-map", "0:v:0", "-map", "1:a:0",
         "-c", "copy", "-shortest", "-movflags", "+faststart", OUT_MP4])
    print("wrote", OUT_MP4, frames_of(OUT_MP4), "frames")


if __name__ == "__main__":
    main()
