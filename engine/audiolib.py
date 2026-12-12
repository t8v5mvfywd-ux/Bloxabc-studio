#!/usr/bin/env python3
"""Shared audio helpers for BloxABC shorts: narration placement, cartoon SFX, ducked BGM."""
import subprocess, numpy as np, math, random, wave

SR = 48000


def load(path, mono=True):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le",
                          "-ac", "1" if mono else "2", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).copy()
    return a if mono else a.reshape(-1, 2)


def trim(a, th=0.006, pad=0.035):
    idx = np.where(np.abs(a) > th)[0]
    if len(idx) == 0:
        return a
    s = max(0, idx[0] - int(pad * SR)); e = min(len(a), idx[-1] + int(pad * SR))
    return a[s:e]


def fade(a, ms=8):
    n = int(SR * ms / 1000)
    if len(a) < 2 * n:
        return a
    a = a.copy()
    a[:n] *= np.linspace(0, 1, n)
    a[-n:] *= np.linspace(1, 0, n)
    return a


def rms(a):
    return float(np.sqrt(np.mean(a ** 2)) + 1e-12)


def to_rms(a, target_db):
    return a * (10 ** (target_db / 20) / rms(a))


def clip(path):
    return fade(trim(load(path)), 10)


# ---------------------------------------------------------------- SFX synth
def whoosh(dur=0.45, rev=False, seed=3):
    n = int(SR * dur)
    t = np.arange(n) / SR
    noise = np.random.RandomState(seed).randn(n)
    pos = (1 - t / dur) if rev else (t / dur)
    lo = 0.02 + 0.25 * pos
    hi = 0.05 + 0.5 * pos
    out = np.zeros(n); lp = hp = 0.0
    for i in range(n):
        lp += lo[i] * (noise[i] - lp)
        hp += hi[i] * (lp - hp)
        out[i] = lp - hp
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.2
    return out * e


def pop(f=760, dur=0.14):
    n = int(SR * dur)
    t = np.arange(n) / SR
    freq = f * np.exp(-t * 16) + 180
    ph = 2 * np.pi * np.cumsum(freq) / SR
    a = np.sin(ph) * np.exp(-t * 30)
    click = np.random.RandomState(5).randn(n) * np.exp(-t * 260) * 0.25
    return (a + click) * 0.9


def boing(f0=210, dur=0.55, wob=1.0, up=False):
    n = int(SR * dur)
    t = np.arange(n) / SR
    if up:
        freq = f0 * (1 + 0.9 * (t / dur) ** 1.3) * (1 + 0.05 * np.sin(2 * np.pi * 9 * wob * t))
    else:
        freq = f0 * (1 + 0.55 * np.exp(-t * 7) + 0.05 * np.sin(2 * np.pi * 9 * wob * t))
    ph = 2 * np.pi * np.cumsum(freq) / SR
    a = (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) * np.exp(-t * 4.2)
    return a * 0.8


def ding(f=1568, dur=0.55, bright=1.0):
    n = int(SR * dur)
    t = np.arange(n) / SR
    parts = [(1.0, 1.0, 3.2), (2.76, 0.45 * bright, 5.0), (5.4, 0.22 * bright, 8.0)]
    out = np.zeros(n)
    for mul, amp, dec in parts:
        out += amp * np.sin(2 * np.pi * f * mul * t) * np.exp(-t * dec)
    out *= np.clip(t / 0.004, 0, 1)
    return out * 0.6


def bloop(f0=420, f1=980, dur=0.16):
    n = int(SR * dur)
    t = np.arange(n) / SR
    freq = f0 + (f1 - f0) * np.clip(t / (dur * 0.6), 0, 1)
    ph = 2 * np.pi * np.cumsum(freq) / SR
    return np.sin(ph) * np.exp(-t * 22) * 0.85


def rev(dur=0.55):
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = 70 + 150 * (1 - np.exp(-t * 8)) + 25 * np.sin(2 * np.pi * 22 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = 2 * ((ph / (2 * np.pi)) % 1.0) - 1
    return saw * np.exp(-t * 3.2) * 0.6


def squeak(dur=0.22):
    n = int(SR * dur)
    t = np.arange(n) / SR
    freq = 1250 + 700 * np.sin(np.pi * t / dur)
    ph = 2 * np.pi * np.cumsum(freq) / SR
    return np.sin(ph) * np.sin(np.pi * t / dur) ** 2 * 0.7


def chime(dur=1.4):
    n = int(SR * dur)
    out = np.zeros(n)
    for k, (f, dt) in enumerate([(1046.5, 0.0), (1318.5, 0.09), (1568.0, 0.18), (2093.0, 0.27)]):
        i = int(dt * SR)
        d = ding(f, dur - dt, 1.1)[:n - i] * (0.75 ** k)
        out[i:i + len(d)] += d
    tt = np.arange(n) / SR
    out += 0.05 * np.sin(2 * np.pi * 3136 * tt) * np.exp(-tt * 3)
    return out * 0.55


def dingdong(dur=1.1):
    """Signature two-note ending: 딩-동!"""
    n = int(SR * dur)
    out = np.zeros(n)
    for f, dt, g in ((1568.0, 0.0, 1.0), (1046.5, 0.22, 0.85)):
        i = int(dt * SR)
        d = ding(f, dur - dt, 1.0)[:n - i] * g
        out[i:i + len(d)] += d
    return out * 0.7


def sparkle(dur=0.7, seed=2):
    r = random.Random(seed)
    n = int(SR * dur)
    out = np.zeros(n)
    for _ in range(7):
        f = r.uniform(2200, 4200)
        t0 = r.uniform(0, dur * 0.7)
        i = int(t0 * SR)
        d = ding(f, 0.35, 1.4)
        seg = d[:n - i]
        out[i:i + len(seg)] += seg * r.uniform(0.2, 0.45)
    return out


def crack(dur=0.45, seed=11):
    """Egg shell crack: short noise bursts + low thump."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    r = np.random.RandomState(seed)
    out = np.zeros(n)
    for k in range(4):
        t0 = k * dur / 4.6
        i = int(t0 * SR)
        m = min(n - i, int(0.05 * SR))
        burst = r.randn(m) * np.exp(-np.arange(m) / SR * 120)
        out[i:i + m] += burst * (0.55 - 0.09 * k)
    thump = np.sin(2 * np.pi * 95 * t) * np.exp(-t * 16)
    return out * 0.7 + thump * 0.35


def splash(dur=0.5, seed=21):
    n = int(SR * dur)
    t = np.arange(n) / SR
    r = np.random.RandomState(seed)
    noise = r.randn(n)
    out = np.zeros(n); lp = 0.0
    for i in range(n):
        lp += 0.16 * (noise[i] - lp)
        out[i] = noise[i] - lp
    return out * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.6 * 0.55


def giggle(dur=0.6, seed=31):
    """Toy-ish cartoon laugh: 3 quick descending blips."""
    out = np.zeros(int(SR * dur))
    for k, f in enumerate((1500, 1390, 1280)):
        d = bloop(f, f * 0.85, 0.13)
        i = int(k * 0.13 * SR)
        out[i:i + len(d)] += d * 0.55
    return out


# ---------------------------------------------------------------- mix
def mix(narr_cues, sfx_cues, out_path, base_path=None, bgm_path=None, dur=19.0,
        bgm_start=9.0, narr_db=-18.0, verbose=True):
    N = int(SR * dur)
    narr = np.zeros(N, np.float32)
    for t, a in narr_cues:
        a = np.clip(to_rms(a, narr_db), -0.98, 0.98)
        i = int(t * SR)
        n = min(len(a), N - i)
        if n > 0:
            narr[i:i + n] += a[:n]
        if verbose:
            print(f"narr {t:5.2f}s dur {len(a)/SR:4.2f}s ends {t+len(a)/SR:5.2f}")

    sfx = np.zeros(N, np.float32)
    for t, a, g in sfx_cues:
        i = int(t * SR)
        n = min(len(a), N - i)
        if n > 0:
            sfx[i:i + n] += (a[:n] * g).astype(np.float32)
    if np.abs(sfx).max() > 0:
        sfx = sfx / np.abs(sfx).max() * 0.5

    mix_ = np.stack([narr, narr], 1) + np.stack([sfx, sfx], 1) * 0.9

    if bgm_path:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{bgm_start}", "-t", f"{dur}",
                              "-i", bgm_path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                             capture_output=True).stdout
        bgm = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
        if len(bgm) < N:
            bgm = np.pad(bgm, ((0, N - len(bgm)), (0, 0)))
        bgm = bgm[:N]
        # level: quiet bed, gentle ducking while the child voice speaks
        bgm = bgm * (10 ** (-20.0 / 20) / rms(bgm))
        hop = int(0.01 * SR)
        nf = int(np.ceil(N / hop))
        pad = np.pad(narr, (0, nf * hop - N))
        env = np.sqrt(np.mean(pad.reshape(nf, hop) ** 2, axis=1) + 1e-12)
        act = np.clip((20 * np.log10(env + 1e-9) + 45) / 25, 0, 1)
        duck = np.zeros(nf); v = 0.0
        att = math.exp(-1 / (0.030 * 100)); rel = math.exp(-1 / (0.22 * 100))
        for i in range(nf):
            coef = att if act[i] > v else rel
            v = coef * v + (1 - coef) * act[i]
            duck[i] = v
        gain = 10 ** (-11.0 * duck / 20)
        bgm = bgm * np.repeat(gain, hop)[:N][:, None]
        bgm[:int(0.35 * SR)] *= np.linspace(0, 1, int(0.35 * SR))[:, None]
        bgm[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))[:, None]
        mix_ = mix_ + bgm

    if base_path:
        amb = load(base_path)[:N]
        amb = np.pad(amb, (0, max(0, N - len(amb))))[:N]
        amb = amb * (10 ** (-30 / 20) / rms(amb))
        mix_ = mix_ + np.stack([amb, amb], 1)

    mix_ = mix_ / max(1e-6, np.abs(mix_).max()) * 0.92
    mix_ = np.clip(mix_, -1.0, 1.0)
    with wave.open(out_path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix_ * 32767).astype(np.int16).tobytes())
    print("mixed", len(mix_) / SR, "s peak", float(np.abs(mix_).max()))
    return mix_
