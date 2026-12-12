import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
def load16k(p):
    raw = subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()
m = WhisperModel("small", device="cpu", compute_type="int8")
for p in sys.argv[1:]:
    a = load16k(p)
    segs, info = m.transcribe(a, language="en", word_timestamps=True, vad_filter=False)
    print("==", p, "dur %.2f" % (len(a)/16000))
    for s in segs:
        print("  seg %5.2f-%5.2f %s" % (s.start, s.end, s.text.strip()))
        for w in (s.words or []):
            print("      %5.2f-%5.2f %s" % (w.start, w.end, w.word))
