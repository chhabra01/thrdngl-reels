#!/usr/bin/env python3
"""HTML Reel renderer: spec v2 (SPEC.md) + VO -> 1080x1920 MP4, themed with engine/web/themes/<theme>.css/.js.

  python3 web.py SPEC.json VO.mp3 OUTDIR [--theme ID] [--stills] [--fps 30]
  python3 web.py SPEC.json - OUTDIR --story OUT.png [--theme ID]     (story frame, no VO needed)

--stills writes a contact sheet (3 frames per scene) instead of a video: use it to check a theme fast.
"""
import json, math, os, re, subprocess, sys, argparse
from multiprocessing import Process

HERE = os.path.dirname(os.path.abspath(__file__))
STAGE = "file://" + os.path.join(HERE, "web", "stage.html")

SFX_ROLE = {"line": "pop", "punch": "bigpop", "row": "key", "total": "chaching", "stamp": "hit", "value": "bigpop",
            "pill": "pop", "vcard": "pop", "result": "ding", "step": "pop", "dm": "bigpop", "word": "hit",
            "offer": "pop", "follow": "ding", "note": "tick", "label": "tick"}


IMPACT_ROLES = {"punch", "total", "stamp", "result", "word", "value"}


def theme_meta(theme):
    p = os.path.join(HERE, "web", "themes", theme + ".json")
    return json.load(open(p)) if os.path.exists(p) else {}


def resolve(spec, wav):
    sys.path.insert(0, HERE)
    import reel
    tm = reel.Timing(spec, wav)
    scenes, sfx_ev = [], {}
    n = len(spec["scenes"])
    for k, sc in enumerate(spec["scenes"]):
        A = tm.anchor_fn(k)
        s0 = tm.starts[k]
        s1 = s0 + tm.durs[k]
        ev = [(0.0, "scene")] if k else []

        def walk(o, role=None):
            if isinstance(o, dict):
                o = dict(o)
                if "at" in o:
                    o["d"] = s0 + A(o["at"])
                    if role:
                        ev.append((o["d"] - s0, role))
                for key, v in list(o.items()):
                    if key in ("say", "subs"):
                        continue
                    if isinstance(v, (dict, list)):
                        o[key] = walk(v, key)
                return o
            if isinstance(o, list):
                single = {"lines": "line", "rows": "row", "pills": "pill", "steps": "step"}.get(role, role)
                return [walk(x, single) for x in o]
            return o

        out = walk(sc)
        out["s"], out["e"] = s0, s1
        for key in ("left", "right"):
            if key in out and "d" in out[key]:
                ev.append((out[key]["d"] - s0, "vcard"))
        scenes.append(out)
        sfx_ev[k] = [(max(0.0, t), name) for t, name in ev]
    subs = []
    for k, sc in enumerate(spec["scenes"]):
        for t0, t1, txt in tm.subtitles(k, sc):
            subs.append({"text": txt, "d": tm.starts[k] + t0, "e": tm.starts[k] + t1})
    return tm, scenes, subs, sfx_ev


def open_page(pw, data):
    b = pw.chromium.launch(args=["--disable-web-security", "--allow-file-access-from-files", "--font-render-hinting=none"])
    pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    pg.goto(STAGE)
    info = pg.evaluate("d => boot(d)", data)
    return b, pg, info


def worker(data, frames, fps, path):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b, pg, _ = open_page(pw, data)
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg", "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-maxrate", "4500k", "-bufsize", "9000k", "-pix_fmt", "yuv420p", "-r", str(fps), path],
                              stdin=subprocess.PIPE)
        for i in frames:
            pg.evaluate(f"seek({i / fps:.4f})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close(); ff.wait(); b.close()


def stills(data, out):
    from playwright.sync_api import sync_playwright
    paths = []
    with sync_playwright() as pw:
        b, pg, info = open_page(pw, data)
        print("stage:", info)
        for k, sc in enumerate(data["scenes"]):
            ds = _times(sc)
            t_end = min(sc["e"], max(ds) + 0.8) if ds else sc["e"]
            for j, t in enumerate([sc["s"] + 0.12, (sc["s"] + t_end) / 2, t_end - 0.05]):
                pg.evaluate(f"seek({t:.3f})")
                p = f"{out}/still_{k+1:02d}_{j}.png"
                pg.screenshot(path=p)
                paths.append(p)
        b.close()
    cols = 6
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-pattern_type", "glob", "-i", f"{out}/still_*.png", "-vf",
                    f"scale=270:-1,tile={cols}x{math.ceil(len(paths)/cols)}:padding=6:color=gray", "-frames:v", "1", f"{out}/sheet.png"], check=True)
    print("SHEET", f"{out}/sheet.png")


def _times(o):
    if isinstance(o, dict):
        r = [o["d"]] if "d" in o else []
        for k, v in o.items():
            if k not in ("s", "e"):
                r += _times(v)
        return r
    if isinstance(o, list):
        return sum((_times(x) for x in o), [])
    return []


def story(spec, theme, out_png):
    from playwright.sync_api import sync_playwright
    st = dict(spec.get("story") or {})
    if not st:
        sc = spec["scenes"][0]
        st = {"kicker": "NAYA REEL", "lines": [l if isinstance(l, str) else l["text"] for l in sc.get("lines", [])] +
              ([sc["punch"]["text"]] if sc.get("punch") else []), "cta": "Tap the link"}
    st.setdefault("kicker", "NAYA REEL")
    st.setdefault("cta", "Tap the link")
    st["lines"] = [{"text": l, "d": 0.2 + i * 0.1} if isinstance(l, str) else {**l, "d": 0.2 + i * 0.1} for i, l in enumerate(st.get("lines", []))]
    st["kicker"] = {"text": st["kicker"], "d": 0.1}
    st["cta"] = {"text": st["cta"], "d": 0.6}
    data = {"theme": theme, "handle": spec.get("handle", "@thrdngl.explains"), "total": 10,
            "scenes": [{**st, "layout": "story", "s": 0.0, "e": 10.0}], "subs": []}
    with sync_playwright() as pw:
        b, pg, _ = open_page(pw, data)
        pg.evaluate("seek(4.0)")
        pg.screenshot(path=out_png)
        b.close()
    print("STORY", out_png)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec"); ap.add_argument("vo"); ap.add_argument("out")
    ap.add_argument("--theme"); ap.add_argument("--stills", action="store_true")
    ap.add_argument("--fps", type=int, default=30); ap.add_argument("--story")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--kit", help="sound kit folder (music_a, music_b, whoosh, impact, riser, pop, print, stamp, kaching)")
    ap.add_argument("--motion", choices=["smooth", "punchy"], help="camera style (default spec.motion or smooth)")
    ap.add_argument("--energy", type=float, help="camera energy 0-2 (beat pulse, impact shake, cut zoom); default spec.energy or 1")
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    theme = a.theme or spec.get("theme")
    os.makedirs(a.out, exist_ok=True)
    if a.story:
        return story(spec, theme, a.story)
    wav = f"{a.out}/vo16.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.vo, "-ac", "1", "-ar", "16000", wav], check=True)
    tm, scenes, subs, sfx_ev = resolve(spec, wav)
    total = sum(tm.durs)
    meta = theme_meta(theme)
    impacts = sorted([[0.05, 1.0]] + [[tm.starts[k] + t, 1.0 if r in IMPACT_ROLES else 0.45] for k, v in sfx_ev.items()
                     for t, r in v if r in IMPACT_ROLES or (r in ("line", "row", "step") and k == 0)])
    energy = a.energy if a.energy is not None else spec.get("energy", 1.0)
    fx = {"bpm": 120, "energy": energy, "style": a.motion or spec.get("motion", "smooth"), "impacts": impacts, "cuts": list(tm.starts[1:])}
    data = {"theme": theme, "handle": spec.get("handle", "@thrdngl.explains"), "total": total, "scenes": scenes, "subs": subs, "fx": fx}
    json.dump(data, open(f"{a.out}/timeline.json", "w"), ensure_ascii=False, indent=1)
    print("theme", theme, "| scene starts", [round(s, 2) for s in tm.starts], "| total", round(total, 2))
    if a.stills:
        return stills(data, a.out)
    N = int(math.ceil(total * a.fps))
    W = max(1, a.workers)
    chunk = math.ceil(N / W)
    procs, segs = [], []
    for w in range(W):
        fr = list(range(w * chunk, min(N, (w + 1) * chunk)))
        if not fr:
            continue
        seg = f"{a.out}/seg{w}.mp4"; segs.append(seg)
        p = Process(target=worker, args=(data, fr, a.fps, seg)); p.start(); procs.append(p)
    for p in procs:
        p.join()
        if p.exitcode:
            sys.exit("render worker failed")
    with open(f"{a.out}/segs.txt", "w") as f:
        f.writelines(f"file '{os.path.basename(s)}'\n" for s in segs)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{a.out}/segs.txt", "-c", "copy", f"{a.out}/joined.mp4"], check=True)
    sys.path.insert(0, HERE)
    if a.kit:
        import kitmix
        ev = [(tm.starts[k] + t, r) for k, v in sfx_ev.items() for t, r in v]
        kitmix.mix(a.kit, a.vo, list(tm.starts), ev, total, f"{a.out}/kitmix.wav", [i[0] for i in impacts if i[1] >= 1])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{a.out}/kitmix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", f"{a.out}/mix.wav"], check=True)
    else:
        mix_synth(a, tm, sfx_ev, meta, total)
    final = f"{a.out}/{spec.get('slug', 'reel')}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{a.out}/joined.mp4", "-i", f"{a.out}/mix.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final], check=True)
    print("FINAL", final, round(total, 2))


def mix_synth(a, tm, sfx_ev, meta, total):
    import sfx
    roles = {**SFX_ROLE, "scene": "whoosh", **meta.get("sfx", {})}
    E = {k: [(t, roles[r]) for t, r in v if roles.get(r) in sfx.SOUNDS] for k, v in sfx_ev.items()}
    sfx.stems(tm.durs, E, total + 0.2, f"{a.out}/sfx.wav", f"{a.out}/music.wav")
    mg, fg = meta.get("music_gain", 0.22), meta.get("sfx_gain", 0.32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.vo, "-i", f"{a.out}/sfx.wav", "-i", f"{a.out}/music.wav", "-filter_complex",
                    "[0:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-2:LRA=11,asplit=2[vo][key];"
                    f"[2:a]volume={mg}[mus];[mus][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[duck];"
                    f"[1:a]volume={fg}[fx];[vo][fx][duck]amix=inputs=3:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11[a]",
                    "-map", "[a]", "-ar", "48000", f"{a.out}/mix.wav"], check=True)


if __name__ == "__main__":
    main()
