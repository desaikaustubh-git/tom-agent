"""Checks radar, page reading, script writer, voice and renderer. Writes out/selftest.mp4; nothing is posted."""
from pathlib import Path
import brain, radar, render

groups = radar.major([])
links = [(i["outlet"], i["link"]) for i in groups[0]] if groups else [(t["outlet"], t["url"]) for t in radar.CFG["tips"]]
P = brain.pages(links)
assert P, "no readable page"
script = brain.script(P, "news" if groups else "tip")
assert script, "no script passed the checks"
out = Path(__file__).resolve().parent / "out" / "selftest.mp4"
out.parent.mkdir(exist_ok=True)
print(f"{render.make(script, P, out):.0f} s")
