"""script -> vertical reel: source card with the quoted sentence lit, Tom below, Rex cutting in. Free voice (Kokoro on the CPU)."""
import math, os, shutil, subprocess, random
from pathlib import Path
import numpy as np, soundfile as sf
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FPS, SR = 24, 24000
ff = lambda *a: subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)


def voices():
    from kokoro_onnx import Kokoro
    d = Path(os.environ.get("KOKORO_DIR", HERE / "models"))
    k = Kokoro(str(sorted(d.glob("kokoro-v1.0*.onnx"))[0]), str(d / "voices-v1.0.bin"))
    def say(text, voice, speed):
        a, sr = k.create(text, voice=voice, speed=speed, lang="en-us"); assert sr == SR
        return a.astype(np.float32)
    return say


def make(s, P, out, say=None):
    say = say or voices(); work = out.parent / "_work"; shutil.rmtree(work, ignore_errors=True); (work / "f").mkdir(parents=True)
    clips = sorted((HERE / "assets").glob("tom_*.mp4")); assert clips, "no Tom clips in assets/"
    frames_of = []
    for i, c in enumerate(clips):
        d = work / f"tom{i}"; d.mkdir(); ff("-i", c, "-vf", f"fps={FPS},scale=1080:-2", "-q:v", 3, d / "%04d.jpg")
        fr = sorted(d.glob("*.jpg")); frames_of.append(fr + fr[::-1])  # forwards then backwards: no jump at the loop
    url = {p["n"]: p for p in P}; spf = SR // FPS; audio, tl, sfx = [], [], []
    rex = {r["after"]: r for r in s["rex"]}
    def add(wave, shot, rexline=None):
        n = math.ceil(len(wave) / spf) + 3; wave = np.pad(wave, (0, n * spf - len(wave))); audio.append(wave)
        sfx.append(len(tl) * spf)
        for j in range(n):
            mouth = min(1.0, float(np.sqrt(np.mean(wave[j * spf:(j + 1) * spf] ** 2))) * 7)
            tl.append({**shot, "since": j, "caption": caption(shot["line"], j / n), "rex": None if rexline is None else {**rexline, "j": j, "mouth": mouth}})
    def caption(line, at):
        w = line.split(); groups = [" ".join(w[i:i + 5]) for i in range(0, len(w), 5)]
        return groups[min(len(groups) - 1, int(at * len(groups)))]
    for i, x in enumerate(s["lines"], 1):
        src = url.get(x.get("source")) or P[0]
        quote = x["quotes"][0]["quote"] if x.get("quotes") else x["line"]
        if x.get("quotes"):
            src = url.get(x["quotes"][0]["page"], src)
        shot = {"line": x["line"], "outlet": src["outlet"], "head": src["title"], "quote": quote, "card": x["card"], "clip": (i - 1) % len(clips)}
        add(say(x["line"], "am_michael", 1.08), shot)
        if i in rex:
            add(say(rex[i]["line"], "am_onyx", 1.12), {**shot, "line": rex[i]["line"]}, rex[i])
    voice = np.concatenate(audio); N = len(voice); rng = np.random.default_rng(7)
    for at in sfx:  # a short swish on every cut
        k = int(.25 * SR); x = np.arange(k) / SR
        sw = .05 * np.diff(rng.standard_normal(k + 1)) * np.sin(np.pi * x / x[-1]) ** 3; a = max(0, at - k // 2); voice[a:a + k] += sw[:max(0, N - a)]
    t = np.arange(int(.2 * SR)) / SR; kick = np.sin(2 * np.pi * (55 * t + 40 * (1 - np.exp(-30 * t)) / 30)) * np.exp(-14 * t)
    bed = np.zeros(N); step = int(SR * 60 / 112); random.seed(s["title"])
    for b in range(0, N - len(kick), step):
        bed[b:b + len(kick)] += kick * .06
    sf.write(work / "mix.wav", np.clip(voice + bed, -1, 1).astype(np.float32), SR)
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--allow-file-access-from-files"]); p = br.new_page(viewport={"width": 1080, "height": 1920})
        p.goto((HERE / "page.html").as_uri())
        for f, d in enumerate(tl):
            fr = frames_of[d["clip"]]
            p.evaluate("d => window.draw(d)", {**d, "f": f, "tom": fr[f % len(fr)].as_uri(), "done": f / len(tl)})
            p.screenshot(path=str(work / "f" / f"{f:05d}.jpg"), type="jpeg", quality=90)
        br.close()
    ff("-framerate", FPS, "-i", work / "f" / "%05d.jpg", "-i", work / "mix.wav", "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000",
       "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", out)
    shutil.rmtree(work)
    return len(tl) / FPS
