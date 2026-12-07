"""Mix a Reel's soundtrack from a sound kit folder (e.g. licensed Epidemic Sound files downloaded for ONE video).

Kit files (wav or mp3, any subset): music_a, music_b (120 bpm loops), whoosh, impact, riser, pop, print, stamp, kaching.
Events are (abs_time, role) from web.py. Produces a stereo 48 kHz wav with the VO on top and the music ducked under it.
"""
import os, subprocess, wave
import numpy as np

SR = 48000
ROLE_SOUND = {"scene": "whoosh", "punch": "impact", "word": "impact", "value": "impact", "result": "impact",
              "total": "kaching", "stamp": "stamp", "row": "print", "line": "pop", "step": "pop", "pill": "pop",
              "vcard": "pop", "offer": "pop", "follow": "pop", "note": "pop", "label": "pop"}
GAIN = {"whoosh": 0.55, "impact": 0.85, "kaching": 0.6, "stamp": 0.9, "print": 0.45, "pop": 0.5, "riser": 0.5}
MAXLEN = {"print": 0.45, "impact": 1.6, "whoosh": 0.9, "kaching": 1.4}


def load(path):
    if not os.path.exists(path):
        return None
    if not path.endswith(".wav"):
        import tempfile, hashlib
        tmp = os.path.join(tempfile.gettempdir(), "kitmix_" + hashlib.md5(os.path.abspath(path).encode()).hexdigest() + ".wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "2", "-ar", str(SR), tmp], check=True)
        path = tmp
    w = wave.open(path)
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels()).astype(np.float32) / 32768
    if a.shape[1] == 1:
        a = np.repeat(a, 2, 1)
    return a


def find(kit, name):
    for ext in (".wav", ".mp3"):
        p = os.path.join(kit, name + ext)
        if os.path.exists(p):
            return load(p)
    return None


def place(buf, snd, t, gain=1.0, maxlen=None):
    if snd is None:
        return
    if maxlen:
        n = int(maxlen * SR)
        snd = snd[:n].copy()
        f = min(len(snd), int(0.05 * SR))
        snd[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(max(0, t) * SR)
    m = min(len(snd), len(buf) - i)
    if m > 0:
        buf[i:i + m] += snd[:m] * gain


def env_follow(x, attack=0.01, release=0.35):
    a = np.exp(-1 / (attack * SR / 100)); r = np.exp(-1 / (release * SR / 100))
    blk = 100
    e = np.abs(x[: len(x) // blk * blk].reshape(-1, blk)).max(1)
    out = np.zeros_like(e); v = 0.0
    for i, s in enumerate(e):
        v = a * v + (1 - a) * s if s > v else r * v + (1 - r) * s
        out[i] = v
    return np.repeat(out, blk)[: len(x)] if len(out) else np.zeros(len(x))


def mix(kit, vo_path, starts, events, total, out_wav, impacts=()):
    import json
    cfg = {}
    if os.path.exists(os.path.join(kit, "kit.json")):
        cfg = json.load(open(os.path.join(kit, "kit.json")))
    roles = {r: ([v] if isinstance(v, str) else v) for r, v in ROLE_SOUND.items()}
    roles.update(cfg.get("roles", {}))
    gains = {**GAIN, **cfg.get("gain", {})}
    maxl = {**MAXLEN, **cfg.get("maxlen", {})}
    n = int((total + 0.4) * SR)
    vo = load(vo_path)
    music = np.zeros((n, 2), np.float32)
    A, B = find(kit, "music_a"), find(kit, "music_b")
    if A is not None:
        half = starts[len(starts) // 2] if len(starts) > 2 else total / 2
        bar = 2.0  # 120 bpm, 4/4
        sw = max(bar, round(half / bar) * bar)
        t = 0
        while t < n:
            src = A if (t / SR < sw or B is None) else B
            seg = src[: min(len(src), n - t)]
            music[t:t + len(seg)] += seg
            t += len(src)
        if B is not None:  # restart B exactly on the switch bar
            i = int(sw * SR)
            music[i:] = 0
            t = i
            while t < n:
                seg = B[: min(len(B), n - t)]
                music[t:t + len(seg)] += seg
                t += len(B)
            f = int(0.03 * SR)
            music[i - f:i + f] *= np.concatenate([np.linspace(1, .3, f), np.linspace(.3, 1, f)])[:, None]
    fi = cfg.get("fade_in")
    if fi:
        k = int(fi * SR); music[:k] *= np.linspace(0, 1, k)[:, None]
    fo = int(1.2 * SR); e = min(n, int(total * SR))
    music[max(0, e - fo):e] *= np.linspace(1, 0.15, e - max(0, e - fo))[:, None]
    # intro: filtered/quiet until the first impact, then the drop hits
    if impacts and cfg.get("drop", True):
        first = impacts[0]
        k = int(first * SR)
        g = np.ones(n, np.float32); g[:k] = 0.45
        music *= g[:, None]
    # tape-stop style gap right before the CTA impact (last scene start)
    if len(starts) > 1 and cfg.get("stopgap", True):
        c = int(starts[-1] * SR); gap = int(0.28 * SR)
        music[max(0, c - gap):c] *= 0.08
    fx = np.zeros((n, 2), np.float32)
    names = {x for v in roles.values() for x in v} | {"riser"}
    snd = {k: find(kit, k) for k in names}
    last = {}
    for t, role in sorted(events):
        for s in roles.get(role, []):
            if snd.get(s) is None or t - last.get(s, -9) < 0.12:
                continue
            last[s] = t
            lead = 0.12 if s == "whoosh" else 0.0
            place(fx, snd[s], t - lead, gains.get(s, .5), maxl.get(s))
    if snd.get("riser") is not None and len(starts) > 1 and cfg.get("riser", True):
        R = snd["riser"]; use = min(len(R), int(3.2 * SR))
        seg = R[len(R) - use:].copy()
        seg *= np.linspace(0.2, 1, use)[:, None]
        place(fx, seg, starts[-1] - use / SR, GAIN["riser"])
    if vo is not None:
        vo = vo[:n]
        voe = env_follow(vo[:, 0])
        voe = np.pad(voe, (0, n - len(voe)))
        duck = 1 - 0.55 * np.clip(voe / 0.12, 0, 1)
        music *= duck[:, None]
    out = music * cfg.get("music_gain", 0.42) + fx * 0.8
    if vo is not None:
        v = vo / max(1e-6, np.abs(vo).max()) * 0.9
        out[: len(v)] += v
    out = np.tanh(out * 1.1) / np.tanh(1.1)
    out = out / max(1e-6, np.abs(out).max()) * 0.95
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())
    return out_wav
