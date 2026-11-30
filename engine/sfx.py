import numpy as np, wave, sys, json

SR = 48000
rng = np.random.default_rng(7)


def env(n, a=0.002, d=0.1):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
    return e


def sine_sweep(f0, f1, dur, curve=4.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t * curve / dur * 3)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph)


def lp(x, k):
    # one-pole lowpass, k in (0,1): higher = brighter
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += k * (x[i] - acc)
        y[i] = acc
    return y


def bp_noise(dur, lo_k, hi_k):
    n = int(dur * SR)
    w = rng.standard_normal(n)
    return lp(w, hi_k) - lp(w, lo_k)


# ---------- sound designs ----------
def pop(big=False):
    d = 0.14 if big else 0.09
    s = sine_sweep(900 if not big else 520, 220 if not big else 140, d, 5) * env(int(d * SR), 0.001, d / 3)
    click = bp_noise(0.012, 0.2, 0.9) * env(int(0.012 * SR), 0.0005, 0.004)
    out = np.zeros(int(d * SR))
    out += s * 0.8
    out[:len(click)] += click * 0.5
    return out * (1.0 if big else 0.7)


def whoosh(dur=0.42, bright=0.35):
    n = int(dur * SR)
    w = rng.standard_normal(n)
    # sweeping lowpass
    y = np.zeros(n)
    acc = 0.0
    for i in range(n):
        p = i / n
        k = 0.02 + bright * np.sin(np.pi * p) ** 2
        acc += k * (w[i] - acc)
        y[i] = acc
    e = np.sin(np.pi * np.linspace(0, 1, n)) ** 1.6
    return y * e * 1.6


def tick():
    d = 0.02
    return bp_noise(d, 0.35, 0.95) * env(int(d * SR), 0.0003, 0.004) * 0.6


def typekey():
    d = 0.05
    a = bp_noise(d, 0.25, 0.9) * env(int(d * SR), 0.0004, 0.006)
    b = sine_sweep(320, 160, d, 4) * env(int(d * SR), 0.001, 0.015)
    return a * 0.5 + b * 0.35


def metal(freqs, dur, decay):
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for i, f in enumerate(freqs):
        out += np.sin(2 * np.pi * f * t) * np.exp(-t / (decay / (1 + i * 0.5))) / (1 + i * 0.6)
    return out * np.minimum(1, t / 0.0015)


def coin_tick():
    return metal([2900, 4350, 6100], 0.07, 0.03) * 0.25


def ding():
    return metal([1318, 2637, 3950, 5270], 1.1, 0.5) * 0.35


def chaching():
    out = np.zeros(int(1.3 * SR))
    for k, off in enumerate([0, 0.07, 0.13]):
        c = metal([3100 + k * 300, 4700, 6400], 0.12, 0.05) * 0.3
        i = int(off * SR)
        out[i:i + len(c)] += c
    d = ding() * 1.1
    i = int(0.18 * SR)
    out[i:i + len(d)] += d[:len(out) - i]
    return out


def low_hit():
    d = 0.6
    s = sine_sweep(140, 55, d, 3) * env(int(d * SR), 0.002, 0.2)
    nz = lp(rng.standard_normal(int(0.08 * SR)), 0.15) * env(int(0.08 * SR), 0.0005, 0.02)
    out = s * 0.9
    out[:len(nz)] += nz * 1.2
    return out


def boing():
    d = 0.35
    n = int(d * SR)
    t = np.arange(n) / SR
    f = 220 + 380 * (t / d) + 30 * np.sin(2 * np.pi * 18 * t)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return s * env(n, 0.003, 0.12) * 0.45


def step():
    d = 0.07
    return lp(rng.standard_normal(int(d * SR)), 0.06) * env(int(d * SR), 0.001, 0.015) * 1.3


def scratch():
    d = 0.28
    n = int(d * SR)
    nz = bp_noise(d, 0.15, 0.7)
    t = np.arange(n) / SR
    return nz * (np.abs(np.sin(2 * np.pi * 9 * t)) ** 0.5) * env(n, 0.005, 0.12) * 1.0


def swish():
    return whoosh(0.22, 0.6) * 0.5


def blip(f):
    d = 0.09
    return sine_sweep(f * 0.8, f, d, 2) * env(int(d * SR), 0.002, 0.04) * 0.3


SOUNDS = {
    "pop": lambda: pop(), "bigpop": lambda: pop(True), "whoosh": whoosh, "tick": tick, "key": typekey,
    "coin": coin_tick, "ding": ding, "chaching": chaching, "hit": low_hit, "boing": boing, "step": step,
    "scratch": scratch, "swish": swish,
}
GAIN = {"pop": 0.55, "bigpop": 0.6, "whoosh": 0.35, "tick": 0.5, "key": 0.6, "coin": 0.6, "ding": 0.55,
        "chaching": 0.6, "hit": 0.7, "boing": 0.6, "step": 0.35, "scratch": 0.6, "swish": 0.4}


# ---------- event map (scene-local seconds) ----------
def events():
    E = {i: [] for i in range(9)}
    for i in range(9):
        E[i].append((0.0, "whoosh"))
    # S1
    E[0] += [(0.4, "bigpop"), (1.5, "pop"), (1.8, "swish"), (2.6, "pop"), (5.15, "pop"), (7.1, "pop"), (7.6, "boing")]
    E[0] += [(0.35 + k * 0.42, "step") for k in range(5)]
    # S2
    E[1] += [(0.3, "pop"), (0.5, "bigpop"), (0.9, "key"), (1.0, "pop"), (2.8, "key"), (2.85, "pop"), (2.95, "pop"),
             (4.2, "key"), (4.25, "pop"), (4.35, "pop"), (5.3, "swish"), (5.6, "chaching")]
    # S3
    E[2] += [(0.4, "pop"), (0.7, "pop"), (1.8, "pop"), (2.1, "pop"), (3.3, "bigpop"), (3.8, "hit")]
    # S4
    E[3] += [(0.3 + k * 0.12, "tick") for k in range(10)]
    E[3] += [(1.8, "pop"), (3.0, "boing"), (3.15, "boing"), (3.7, "pop"), (3.9, "pop"), (4.2, "swish"), (4.4, "swish"), (6.0, "hit")]
    # S5
    E[4] += [(0.4, "pop"), (0.7, "bigpop")]
    for t0 in [1.5, 2.5, 3.5, 4.5, 5.5]:
        E[4].append((t0, "pop"))
        E[4] += [(t0 + 0.2 + k * 0.07, "coin") for k in range(7)]
    E[4] += [(6.3, "pop"), (6.6, "ding"), (7.0, "pop")]
    # S6
    E[5] += [(0.4 + k * 0.22, "tick") for k in range(6)]
    E[5] += [(3.2, "hit"), (3.3, "pop"), (5.3, "pop"), (5.6, "pop"), (6.0, "swish")]
    # S7
    E[6] += [(0.4, "pop"), (1.0, "pop"), (2.0, "pop"), (2.6, "pop"), (3.4, "pop"), (4.0, "scratch"), (4.8, "pop"),
             (5.3, "bigpop")]
    E[6] += [(5.7 + k * 0.08, "coin") for k in range(9)]
    E[6] += [(6.4, "chaching")]
    # S8
    E[7] += [(0.25, "bigpop"), (0.5, "tick"), (1.7, "ding")]
    # S9
    E[8] += [(0.5, "pop"), (1.3, "bigpop"), (1.45, "ding"), (2.2, "tick"), (2.8, "tick")]
    return E


def music(total):
    """Soft lo-fi bed: Rhodes-ish chords, kick, shaker, at 92 bpm."""
    n = int(total * SR)
    out = np.zeros(n)
    bpm = 92
    beat = 60 / bpm
    bar = beat * 4
    t = np.arange(n) / SR
    chords = [[261.6, 329.6, 392.0, 493.9], [220.0, 261.6, 329.6, 392.0],
              [174.6, 220.0, 261.6, 329.6], [196.0, 246.9, 293.7, 392.0]]
    bass = [65.4, 55.0, 87.3, 98.0]
    nb = int(total / bar) + 2
    for b in range(nb):
        st = b * bar
        ci = b % 4
        for hit in [0, 2.5]:  # chord stabs
            s0 = st + hit * beat
            i0 = int(s0 * SR)
            if i0 >= n:
                continue
            d = beat * (2.5 if hit == 0 else 1.5)
            m = min(int(d * SR), n - i0)
            tt = np.arange(m) / SR
            e = np.minimum(1, tt / 0.01) * np.exp(-tt / 1.0)
            for f in chords[ci]:
                out[i0:i0 + m] += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * e * 0.05
        # bass
        i0 = int(st * SR)
        m = min(int(bar * SR), n - i0)
        if m > 0:
            tt = np.arange(m) / SR
            out[i0:i0 + m] += np.sin(2 * np.pi * bass[ci] * tt) * np.exp(-tt / 1.4) * 0.16
        for k in range(4):
            s0 = st + k * beat
            i0 = int(s0 * SR)
            if i0 >= n:
                continue
            if k in (0, 2):
                kk = sine_sweep(120, 45, 0.25, 3) * env(int(0.25 * SR), 0.001, 0.08) * 0.35
                m = min(len(kk), n - i0)
                out[i0:i0 + m] += kk[:m]
            if k in (1, 3):
                sn = bp_noise(0.12, 0.1, 0.6) * env(int(0.12 * SR), 0.001, 0.04) * 0.12
                m = min(len(sn), n - i0)
                out[i0:i0 + m] += sn[:m]
            for h in (0, 0.5):  # shaker
                i1 = int((s0 + h * beat) * SR)
                hh = bp_noise(0.04, 0.5, 0.97) * env(int(0.04 * SR), 0.001, 0.012) * 0.05
                m = min(len(hh), n - i1)
                if m > 0:
                    out[i1:i1 + m] += hh[:m]
    out = lp(out, 0.35)  # warm it
    fade = int(1.5 * SR)
    out[:fade] *= np.linspace(0, 1, fade)
    out[-fade:] *= np.linspace(1, 0, fade)
    return out


def build(durs, path, music_gain=0.35, sfx_gain=1.0):
    starts = np.concatenate([[0], np.cumsum(durs)[:-1]])
    total = float(sum(durs)) + 0.5
    n = int(total * SR)
    L = np.zeros(n)
    R = np.zeros(n)
    cache = {}
    E = events()
    for si, evs in E.items():
        for t, name in evs:
            if name not in cache:
                cache[name] = SOUNDS[name]() * GAIN[name]
            s = cache[name]
            i = int((starts[si] + t) * SR)
            m = min(len(s), n - i)
            pan = rng.uniform(-0.25, 0.25)
            L[i:i + m] += s[:m] * sfx_gain * (1 - pan)
            R[i:i + m] += s[:m] * sfx_gain * (1 + pan)
    mu = music(total) * music_gain
    L += mu
    R += mu
    st = np.stack([L, R], 1)
    peak = np.abs(st).max()
    st = st / peak * 0.89
    pcm = (st * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    durs = json.loads(sys.argv[1]) if len(sys.argv) > 1 else [9.0, 8.0, 8.5, 9.0, 9.0, 8.5, 9.0, 4.5, 6.0]
    build(durs, "/home/claude/thrd1/out/sfx_music.wav")
    print("ok")


def stems(durs, E, total, sfx_path, mus_path):
    starts = np.concatenate([[0], np.cumsum(durs)[:-1]])
    n = int(total * SR)
    L = np.zeros(n); R = np.zeros(n); cache = {}
    for si, evs in E.items():
        for t, name in evs:
            if name not in cache:
                cache[name] = SOUNDS[name]() * GAIN[name]
            s = cache[name]
            i = int((starts[si] + t) * SR)
            m = min(len(s), n - i)
            if m <= 0: continue
            pan = rng.uniform(-0.25, 0.25)
            L[i:i + m] += s[:m] * (1 - pan); R[i:i + m] += s[:m] * (1 + pan)
    def wr(path, st):
        st = st / max(1e-9, np.abs(st).max()) * 0.89
        with wave.open(path, "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((st * 32767).astype(np.int16).tobytes())
    wr(sfx_path, np.stack([L, R], 1))
    mu = music(total)
    wr(mus_path, np.stack([mu, mu], 1))
