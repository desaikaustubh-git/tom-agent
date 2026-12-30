"""One hourly pass. A reel for a major story; if a day has had none by 18:00 US Eastern, one tip reel. Never more than max_per_day.
Posts only when POSTING=on; otherwise the video is left in out/ for review."""
import datetime as dt, json, os, subprocess, sys
from pathlib import Path
from zoneinfo import ZoneInfo
import brain, publish, radar, render

if not os.environ.get("GEMINI_API_KEY"):
    sys.exit(print("GEMINI_API_KEY is not set yet: nothing made") or 0)

HERE = Path(__file__).resolve().parent
state_file = HERE / "state.json"
state = json.loads(state_file.read_text()) if state_file.exists() else {"done": [], "days": {}, "tip": 0}
now = dt.datetime.now(ZoneInfo("America/New_York")); day = now.date().isoformat(); made = state["days"].get(day, 0)
if made >= radar.CFG["max_per_day"]:
    sys.exit(print(f"{made} reels already today") or 0)
stories = radar.major(state["done"])
if stories:
    kind, group = "news", stories[0]
    links = [(i["outlet"], i["link"]) for i in sorted(group, key=lambda i: not i["primary"])]
    key, seen = group[0]["title"], [i["title"] for i in group]
elif made == 0 and now.hour >= 18:
    kind = "tip"; tip = radar.CFG["tips"][state["tip"] % len(radar.CFG["tips"])]; links = [(tip["outlet"], tip["url"])]; key, seen = tip["topic"], [tip["topic"]]
else:
    sys.exit(print("no major story this hour") or 0)
print(kind, "->", key)
P = brain.pages(links)
s = brain.script(P, kind) if P else None
if kind == "tip":
    state["tip"] += 1
state["done"] = (state["done"] + seen)[-400:]  # tried once: a story that fails the checks is not retried every hour
if s:
    out = HERE / "out" / f"{now:%Y%m%d_%H%M}.mp4"; out.parent.mkdir(exist_ok=True)
    seconds = render.make(s, P, out)
    loud = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(out), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr
    if not (30 <= seconds <= 100 and "mean_volume: -inf" not in loud and out.stat().st_size > 1_000_000):
        sys.exit(f"video failed QA: {seconds:.0f} s")
    sources = "\n".join(f"{p['outlet']}: {p['url']}" for p in P)
    text = f"{s['description']}\n\nSources:\n{sources}\n\nTech Tom is an AI-generated presenter. Visuals are illustrations."
    out.with_suffix(".txt").write_text(f"{s['title']}\n\n{text}", encoding="utf-8")
    if os.environ.get("POSTING") == "on":
        for name, send in (("youtube", lambda: publish.youtube(out, s["title"], text)), ("instagram", lambda: publish.instagram(out, f"{s['title']}\n\n{text}"))):
            try:
                print(name, send())
            except Exception as e:
                print(f"{name} failed: {type(e).__name__}: {e}")
    state["days"][day] = made + 1
state_file.write_text(json.dumps(state, indent=1))
