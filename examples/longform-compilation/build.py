"""Build the BloxABC 9-chapter compilation: video segments, concat, audio mix, mux.

usage: python3 scripts/build.py [all|video|audio|mux|landscape|portrait]
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("BLOX_LF_DIR", ".")
VLIB = os.environ.get("BLOX_VLIB_DIR", os.path.abspath(os.path.join(HERE, "..", "..", "engine")))
sys.path.insert(0, HERE)
sys.path.insert(0, VLIB)

import audiolib as A  # noqa: E402
import render as R  # noqa: E402

FPS = 30
SR = A.SR
INTRO_D = 2.9
CARD_D = 0.8
OUTRO_D = 4.2
EP_D = 19.0

# loudness measured with ffmpeg loudnorm (integrated LUFS) per episode
EP_LUFS = {1: -14.18, 2: -14.10, 3: -14.08, 4: -14.07, 5: -14.20,
           6: -14.20, 7: -14.03, 8: -14.13, 9: -14.27}
TARGET_LUFS = -14.0


def timeline():
    segs = [dict(kind="intro", dur=INTRO_D)]
    for i, ep in enumerate(R.EPISODES):
        if i:
            segs.append(dict(kind="card", ch=ep["n"], dur=CARD_D))
        segs.append(dict(kind="ep", n=ep["n"], dur=EP_D))
    segs.append(dict(kind="outro", dur=OUTRO_D))
    t = 0.0
    for s in segs:
        s["start"] = round(t, 3)
        t += s["dur"]
    return segs, round(t, 3)


SEGS, TOTAL = timeline()


def seg_name(i, s, fmt):
    if s["kind"] == "intro":
        return f"{fmt}_{i:02d}_intro"
    if s["kind"] == "outro":
        return f"{fmt}_{i:02d}_outro"
    if s["kind"] == "card":
        return f"{fmt}_{i:02d}_card{s['ch']}"
    return f"{fmt}_{i:02d}_ep{s['n']}"


# ------------------------------------------------------------------ video
def encode_frames(frames, w, h, out_path, dur):
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
           "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-g", "60", "-x264-params", "keyint=60:min-keyint=60:scenecut=0",
           out_path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fr in frames:
        p.stdin.write(fr.convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f"encode failed: {out_path}")


def mask_png(w, h, radius, path):
    from PIL import Image, ImageDraw
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    m.save(path)


def episode_segment(ep, fmt, out_path):
    if fmt == "l":
        frame = f"{ROOT}/assets/frame_l_{ep['n']:02d}.png"
        mask = f"{ROOT}/assets/mask_l.png"
        if not os.path.exists(mask):
            mask_png(556, 988, 30, mask)
        fc = ("[1:v]scale=556:988:flags=lanczos,format=rgba[vs];"
              f"[vs][2:v]alphamerge[vm];"
              "[0:v][vm]overlay=682:46:format=auto[o];"
              "[o]fade=t=in:st=0:d=0.12:color=white,"
              f"fade=t=out:st={EP_D - 0.25:.2f}:d=0.25:color=white,format=yuv420p[vout]")
        cmd = ["ffmpeg", "-v", "error", "-y",
               "-loop", "1", "-framerate", str(FPS), "-i", frame,
               "-i", ep["source"],
               "-loop", "1", "-framerate", str(FPS), "-i", mask,
               "-filter_complex", fc, "-map", "[vout]",
               "-t", f"{EP_D}", "-r", str(FPS), "-an",
               "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
               "-g", "60", "-x264-params", "keyint=60:min-keyint=60:scenecut=0", out_path]
    else:
        frame = f"{ROOT}/assets/frame_p_{ep['n']:02d}.png"
        fc = ("[1:v]format=rgba[ov];"
              "[0:v][ov]overlay=0:0:format=auto[o];"
              "[o]fade=t=in:st=0:d=0.12:color=white,"
              f"fade=t=out:st={EP_D - 0.25:.2f}:d=0.25:color=white,format=yuv420p[vout]")
        cmd = ["ffmpeg", "-v", "error", "-y",
               "-i", ep["source"],
               "-loop", "1", "-framerate", str(FPS), "-i", frame,
               "-filter_complex", fc, "-map", "[vout]",
               "-t", f"{EP_D}", "-r", str(FPS), "-an",
               "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
               "-g", "60", "-x264-params", "keyint=60:min-keyint=60:scenecut=0", out_path]
    subprocess.run(cmd, check=True)


def build_video(fmt):
    keyart = R.Image.open(f"{ROOT}/keyart_raw.png").convert("RGB")
    W, H = (R.LW, R.LH) if fmt == "l" else (R.PW, R.PH)
    seg_dir = f"{ROOT}/segments/{fmt}"
    os.makedirs(seg_dir, exist_ok=True)
    files = []
    for i, s in enumerate(SEGS):
        out = f"{seg_dir}/{seg_name(i, s, fmt)}.mp4"
        files.append(out)
        nframes = int(round(s["dur"] * FPS))
        if s["kind"] == "ep":
            if os.path.exists(out) and os.path.getsize(out) > 0:
                print(f"skip {out}", flush=True)
                continue
            ep = next(e for e in R.EPISODES if e["n"] == s["n"])
            episode_segment(ep, fmt, out)
            print("seg", out, flush=True)
            continue
        if os.path.exists(out) and os.path.getsize(out) > 0:
            print(f"skip {out}", flush=True)
            continue
        if s["kind"] == "intro":
            fn = R.intro_frame if fmt == "l" else R.intro_frame_portrait
            gen = (fn(i / FPS, s["dur"], keyart) for i in range(nframes))
        elif s["kind"] == "outro":
            fn = R.outro_frame if fmt == "l" else R.outro_frame_portrait
            gen = (fn(i / FPS, s["dur"], keyart) for i in range(nframes))
        else:
            ep = next(e for e in R.EPISODES if e["n"] == s["ch"])
            fn = R.chapter_card_frame if fmt == "l" else R.chapter_card_frame_portrait
            gen = (fn(ep, i / FPS, s["dur"], keyart) for i in range(nframes))
        encode_frames(gen, W, H, out, s["dur"])
        print("seg", out, flush=True)

    lst = f"{seg_dir}/list.txt"
    with open(lst, "w") as f:
        for p in files:
            f.write(f"file '{p}'\n")
    out = f"{ROOT}/picture_{fmt}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", out], check=True)
    print("picture", out, flush=True)


# ------------------------------------------------------------------ audio
def load_episode_audio(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le",
                          "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    n = int(EP_D * SR)
    a = np.pad(a, ((0, max(0, n - len(a))), (0, 0)))[:n]
    return a


def ramp(n, up=True, length=0.2):
    k = max(1, int(length * SR))
    v = np.ones(n, np.float32)
    k = min(k, n)
    if up:
        v[:k] = np.linspace(0, 1, k)
    else:
        v[-k:] = np.linspace(1, 0, k)
    return v


def bgm_bed(dur, start=33.0, level_db=-20.0, fade_in=0.15, fade_out=0.5):
    n = int(dur * SR)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start}", "-t", f"{dur}",
                          "-i", os.environ.get("BLOX_BGM", os.path.join(ROOT, "assets", "bgm_new.mp3")),
                          "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    b = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    b = np.pad(b, ((0, max(0, n - len(b))), (0, 0)))[:n]
    b = b * (10 ** (level_db / 20) / max(1e-9, np.sqrt(np.mean(b ** 2))))
    b *= ramp(n, True, fade_in)[:, None]
    b *= ramp(n, False, fade_out)[:, None]
    return b


def place(buf, t, sig, gain=1.0):
    i = int(round(t * SR))
    if i >= len(buf):
        return
    if sig.ndim == 1:
        sig = np.stack([sig, sig], 1)
    n = min(len(sig), len(buf) - i)
    buf[i:i + n] += sig[:n] * gain


def build_audio():
    total_n = int(TOTAL * SR)
    out = np.zeros((total_n, 2), np.float32)
    io = A.clip(f"{ROOT}/audio/tts_intro_a.mp3")
    oo = A.clip(f"{ROOT}/audio/tts_outro_a.mp3")
    # normalise the child VO to a healthy level
    io = A.to_rms(io, -16.0)
    oo = A.to_rms(oo, -16.0)

    print("timeline", json.dumps([{k: v for k, v in s.items()} for s in SEGS][:3]), TOTAL)

    for i, s in enumerate(SEGS):
        t = s["start"]
        if s["kind"] == "intro":
            place(out, t, bgm_bed(s["dur"], 33.0, -20.0, 0.10, 0.45))
            place(out, t + 0.00, A.whoosh(0.5, rev=False, seed=5), 0.55)
            place(out, t + 0.03, A.chime(1.4), 0.40)
            place(out, t + 0.22, io, 1.0)
            place(out, t + 1.85, A.pop(880), 0.30)
            place(out, t + 2.05, A.sparkle(0.7, 4), 0.28)
            place(out, t + 2.55, A.ding(1318.5, 0.45), 0.30)
        elif s["kind"] == "card":
            # fill both edges of the 0.8s bumper so the music never dips to silence
            place(out, t - 0.12, A.whoosh(0.50, rev=True, seed=7), 0.50)
            place(out, t + 0.00, A.whoosh(0.40, rev=True, seed=7), 0.42)
            place(out, t + 0.04, A.pop(820), 0.35)
            place(out, t + 0.16, A.ding(1568.0, 0.55), 0.32)
            place(out, t + 0.30, A.sparkle(0.45, 9), 0.20)
            place(out, t + 0.52, A.whoosh(0.42, rev=False, seed=13), 0.34)
            place(out, t + 0.58, A.ding(1046.5, 0.5), 0.22)
        elif s["kind"] == "ep":
            ep = next(e for e in R.EPISODES if e["n"] == s["n"])
            a = load_episode_audio(ep["source"])
            g = 10 ** ((TARGET_LUFS - EP_LUFS[ep["n"]]) / 20)
            a = a * g
            a *= ramp(len(a), True, 0.10)[:, None]
            a *= ramp(len(a), False, 0.25)[:, None]
            place(out, t, a, 1.0)
        else:
            place(out, t, bgm_bed(s["dur"], 33.0, -20.0, 0.25, 1.1))
            place(out, t + 0.00, A.whoosh(0.45, rev=False, seed=11), 0.40)
            place(out, t + 0.05, A.chime(1.4), 0.30)
            place(out, t + 0.20, oo, 1.0)
            place(out, t + 3.45, A.dingdong(1.1), 0.42)
            place(out, t + 3.60, A.sparkle(0.6, 3), 0.22)

    peak = float(np.abs(out).max())
    print("peak before norm", peak)
    if peak > 0.99:
        out = out / peak * 0.99
    path = f"{ROOT}/audio/mix_master.wav"
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
    print("wrote", path, len(out) / SR)
    return path


# -------------------------------------------------------------------- mux
def measure_loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af",
                        "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    txt = r.stderr
    js = txt[txt.rfind("{"):txt.rfind("}") + 1]
    return json.loads(js)


def mux(fmt):
    pic = f"{ROOT}/picture_{fmt}.mp4"
    src = f"{ROOT}/audio/mix_master.wav"
    m = measure_loudness(src)
    fn = (f"loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
          f"offset={m['target_offset']}:linear=true")
    out = f"{ROOT}/out/bloxabc_compilation_{'landscape' if fmt == 'l' else 'portrait'}_raw.mp4"
    os.makedirs(f"{ROOT}/out", exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pic, "-i", src,
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                    "-af", fn, "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", "-shortest", out], check=True)
    print("muxed", out, "measured", m["input_i"], "LUFS")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd in ("video", "all"):
        build_video("l")
    if cmd in ("audio", "all"):
        build_audio()
    if cmd in ("mux", "all"):
        mux("l")
    if cmd == "portrait":
        build_video("p")
    if cmd == "portrait_mux":
        mux("p")
