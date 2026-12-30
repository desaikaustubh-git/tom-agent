"""Checks radar, page reading, voice and renderer without a Gemini key. Writes out/selftest.mp4; nothing is posted."""
import re
from pathlib import Path
import brain, radar, render

groups = radar.major([])
links = [(i["outlet"], i["link"]) for i in groups[0]] if groups else [(t["outlet"], t["url"]) for t in radar.CFG["tips"]]
P = brain.pages(links)
S = [(p, s.strip()) for p in P for s in re.split(r"(?<=[.!?]) ", p["text"])[:12] if 60 < len(s) < 220]
assert S, "no readable page"
lines = [{"line": " ".join(q.split()[:18]), "card": "Layout test", "source": p["n"], "quotes": [{"page": p["n"], "quote": q}]} for p, q in S[:4]]
script = {"title": "layout test", "lines": lines, "rex": [{"after": 1, "line": "This is only a test.", "mood": "bored"}]}
out = Path(__file__).resolve().parent / "out" / "selftest.mp4"
out.parent.mkdir(exist_ok=True)
print(f"{render.make(script, P, out):.0f} s")
