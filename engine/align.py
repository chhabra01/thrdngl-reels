import re, subprocess, math, wave
def syl(s):
    s = s.lower()
    n = len(re.findall(r'[aeiouy]+', s))
    n += 3*len(re.findall(r'\d', s))
    return max(1, n)

def speech_gaps(wav, noise=-38, d=0.15):
    out = subprocess.run(f"ffmpeg -hide_banner -i '{wav}' -af silencedetect=noise={noise}dB:d={d} -f null - 2>&1 | grep -E 'silence_(start|end)'",
                         shell=True, capture_output=True, text=True).stdout.split("\n")
    gaps=[];st=None
    for l in out:
        if 'silence_start' in l: st=float(l.split()[-1])
        elif 'silence_end' in l: gaps.append((st, float(l.split()[4])))
    return gaps

def duration(wav):
    return float(subprocess.run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 '{wav}'",shell=True,capture_output=True,text=True).stdout)

def scene_bounds(wav, scene_texts):
    """Returns list of (speech_start, speech_end) per scene."""
    K0 = len(scene_texts)
    gaps = speech_gaps(wav)
    if sum(1 for g in gaps if g[1] - g[0] >= 0.25) < 2 * (K0 - 1):
        gaps = speech_gaps(wav, d=0.09)
    total = duration(wav)
    t0 = gaps[0][1] if gaps and gaps[0][0] < 0.05 else 0.0
    t1 = gaps[-1][0] if gaps and gaps[-1][1] > total - 0.05 else total
    cands = [g for g in gaps if g[0] > t0 + 0.5 and g[1] < t1 - 0.5 and g[1]-g[0] >= 0.25]
    if len(cands) < 2 * (K0 - 1):
        cands = [g for g in gaps if g[0] > t0 + 0.5 and g[1] < t1 - 0.5 and g[1]-g[0] >= 0.09]
    w = [syl(s) + 2*len(re.findall(r'[.,:?!]', s)) for s in scene_texts]
    K = len(w); W = sum(w)
    rate = (t1 - t0) / W
    INF = 1e18
    G = len(cands)
    # dp[k][j]: best cost with scene k ending at cand j (start of scene k+1 = cand j end)
    pts = [(t0, t0)] + cands + [(t1, t1)]
    import functools
    dp = [[INF]*(G+2) for _ in range(K+1)]
    bk = [[-1]*(G+2) for _ in range(K+1)]
    dp[0][0] = 0
    for k in range(1, K+1):
        rng = range(1, G+1) if k < K else [G+1]
        for j in rng:
            for i in range(0, j):
                if dp[k-1][i] >= INF: continue
                if k-1 > 0 and i == 0: continue
                if k-1 == 0 and i != 0: continue
                a = pts[i][1]; b = pts[j][0]
                if b <= a: continue
                c = math.log((b-a)/(rate*w[k-1]))**2
                if j <= G: c -= 0.6*(pts[j][1]-pts[j][0])   # favour long pauses
                v = dp[k-1][i] + c
                if v < dp[k][j]: dp[k][j] = v; bk[k][j] = i
    seq=[]; j=G+1
    for k in range(K, 0, -1):
        i = bk[k][j]; seq.append((pts[i][1], pts[j][0])); j = i
    return seq[::-1], gaps

if __name__ == "__main__":
    import sys
    sys.path.insert(0,'.')
    texts = open('vo/scene_texts.txt').read().strip().split("\n")
    b,_ = scene_bounds('vo/vo16.wav', texts)
    for s in b: print(round(s[0],2), round(s[1],2))


_REC = None
def _rec():
    global _REC
    if _REC is None:
        import sherpa_onnx, glob
        M = glob.glob("/tmp/wb/*/")[0]
        _REC = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=M + "base-encoder.int8.onnx", decoder=M + "base-decoder.int8.onnx",
                                                          tokens=M + "base-tokens.txt", language="en", task="transcribe", num_threads=2)
    return _REC


def _tri(s):
    s = s.lower().replace('ee', 'i').replace('oo', 'u').replace('w', 'v')
    s = re.sub(r'[^a-z0-9]', '', s)
    s = re.sub(r'(.)\1+', r'\1', s)
    return {s[i:i + 3] for i in range(max(0, len(s) - 2))}


def _sim(a, b):
    A, B = _tri(a), _tri(b)
    return len(A & B) / max(1, len(A)) * min(1.0, len(A) / 6)


def refined_bounds(wav, scene_texts, log=None):
    """DP bounds, then nudge each boundary +-2 speech chunks using Whisper transcripts."""
    import numpy as np
    bounds, gaps = scene_bounds(wav, scene_texts)
    w = wave.open(wav)
    audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    sr = w.getframerate()
    total = len(audio) / sr
    # speech chunks
    edges = [0.0] + [x for g in gaps for x in g] + [total]
    chunks = [(edges[i], edges[i + 1]) for i in range(0, len(edges) - 1, 2) if edges[i + 1] - edges[i] > 0.12]
    rec = _rec()
    txt = []
    for a, b in chunks:
        st = rec.create_stream()
        st.accept_waveform(sr, audio[int(max(0, a - 0.05) * sr):int((b + 0.05) * sr)])
        rec.decode_stream(st)
        txt.append(st.result.text)
    if log:
        for (a, b), t in zip(chunks, txt):
            print(f"{a:6.2f}-{b:6.2f} {t}", file=log)
    # chunk index where each scene starts
    starts = []
    for s0, _ in bounds:
        starts.append(min(range(len(chunks)), key=lambda i: abs(chunks[i][0] - s0)))
    for k in range(1, len(starts)):
        o = starts[k]
        lo = max(starts[k - 1] + 1, o - 2)
        hi = min(o + 2, (starts[k + 1] - 1) if k + 1 < len(starts) else len(chunks) - 1)
        tail, head = scene_texts[k - 1][-70:], scene_texts[k][:70]
        def score(c):
            return sum(_sim(txt[i], tail if i < c else head) for i in range(lo - 1 if lo > 0 else lo, hi + 1) if i < len(chunks))
        base = score(o)
        best, bi = base, o
        for c in range(lo, hi + 1):
            v = score(c)
            if v > best + 0.3:
                best, bi = v, c
        starts[k] = bi
    out = []
    for k, ci in enumerate(starts):
        a = chunks[ci][0] if k > 0 else bounds[0][0]
        end_ci = starts[k + 1] - 1 if k + 1 < len(starts) else len(chunks) - 1
        out.append((a, chunks[end_ci][1] if k + 1 < len(starts) else bounds[-1][1]))
    return out, gaps
