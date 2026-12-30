"""One-off, on the PC with ComfyUI running: silent Tom reaction clips for assets/. The cloud job only loops them."""
import sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import news_video as nv
from ref2va_render import COMFY_OUTPUT_DIR, api_get, api_post, stage_file
from ugc_fast_render import graph

ACTS = ["He raises his eyebrows, leans slightly towards the camera and nods twice, then settles back with a small smile.",
        "He opens both hands at chest height, tilts his head to one side, then lets his hands come down to rest and gives one nod.",
        "He lifts his right index finger beside his shoulder, holds it, nods, and lowers the hand to the table.",
        "His eyes widen, he sits back a little, shakes his head slowly in disbelief, then leans in again and looks into the lens."]
nv.use("chris")
(HERE / "assets").mkdir(exist_ok=True)
still = stage_file(ROOT / "chris/story01/reels/flow/tom_v.png", "chris")
for n, act in enumerate(ACTS, 1):
    out = HERE / "assets" / f"tom_{n}.mp4"
    if out.exists():
        continue
    while nv.gpu_busy():
        time.sleep(10)
    prompt = (f"A vertical home video: {nv.WHO}, {nv.look_of({})['clothes']}, sits {nv.look_of({})['place']} and listens with lively interest to someone behind the camera. "
              f"{act} His lips stay closed. His eyes stay on the lens, natural blinking. Static shot. Quiet room.")
    g = graph(prompt, still, 5.2, 40 + n, f"video/tom_idle_{n}", [])
    g["6"]["inputs"].update(width=704, height=1280)
    pid = api_post("/prompt", {"prompt": g})["prompt_id"]
    while not (h := api_get(f"/history/{pid}").get(pid)) or not (h["status"].get("completed") or h["status"].get("status_str") == "error"):
        time.sleep(3)
    it = next(i for o in h["outputs"].values() for x in o.values() if isinstance(x, list) for i in x if isinstance(i, dict) and str(i.get("filename", "")).endswith(".mp4"))
    out.write_bytes((COMFY_OUTPUT_DIR / it["subfolder"] / it["filename"]).read_bytes()); print("clip", n, flush=True)
