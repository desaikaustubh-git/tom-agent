"""Find major tech stories: the same story at several outlets, at least one of them mainstream. Public feeds, no keys."""
import datetime as dt, html, json, math, os, re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from email.utils import parsedate_to_datetime
from pathlib import Path
import requests

CFG = json.loads((Path(__file__).parent / "config.json").read_text(encoding="utf-8"))
UA = {"User-Agent": "Mozilla/5.0 (compatible; TechNewsRadar/1.0)"}
STOP = set("the a an and or of for to in on with at by from is are its it as new now your you our how what why this that will has have be into more than says said".split())


def clean(s):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<!\[CDATA\[|\]\]>", "", s))).split())


def when(s):
    for f in (parsedate_to_datetime, lambda v: dt.datetime.fromisoformat(v.replace("Z", "+00:00"))):
        try:
            d = f(s)
            return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)
        except (ValueError, TypeError, IndexError):
            pass


def read(src):
    try:
        r = requests.get(src["url"], headers=UA, timeout=20, verify=not os.environ.get("LOCAL_BROKEN_CERTS")); r.raise_for_status()
    except requests.RequestException as e:
        print(f"radar: {src['name']}: {type(e).__name__}"); return []
    out = []
    for it in re.findall(r"<(?:item|entry)[ >].*?</(?:item|entry)>", r.text, re.S):
        g = lambda t: (re.findall(rf"<{t}(?:\s[^>]*)?>(.*?)</{t}>", it, re.S) or [""])[0]
        link = clean(g("link")) or (re.findall(r'<link[^>]+href="([^"]+)"', it) or [""])[0]
        date = when(clean(g("pubDate") or g("published") or g("updated") or g("dc:date")))
        if date:
            out.append({"outlet": src["name"], "primary": src["tier"] == 1, "title": clean(g("title"))[:160], "link": html.unescape(link), "date": date,
                        "text": clean(html.unescape(g("description") or g("summary") or g("content")))[:600]})
    return out


def words(text):
    text = re.sub(r"['’]s\b", "", text.lower())
    return [w.strip(".-")[:6] for w in re.findall(r"[a-z0-9][a-z0-9.\-]+", text) if w not in STOP and len(w) > 2]


def vectors(items):
    """Rare shared words (names, products) count for much more than common ones. Headline counts three times."""
    bags = [Counter(words(i["title"]) * 3 + words(i["text"][:250])) for i in items]
    df = Counter(w for b in bags for w in b)
    out = []
    for b in bags:
        v = {w: n * math.log(1 + len(bags) / df[w]) for w, n in b.items()}
        size = math.sqrt(sum(x * x for x in v.values())) or 1
        out.append({w: x / size for w, x in v.items()})
    return out


def alike(a, b):
    return sum(x * b.get(w, 0) for w, x in a.items())


def told(title, done):
    a = set(words(title))
    return any(len(a & set(words(d))) >= 3 for d in done)


def major(done):
    """Stories carried by enough outlets, newest first. `done`: headlines already turned into a reel."""
    now = dt.datetime.now(dt.timezone.utc)
    with ThreadPoolExecutor(10) as pool:
        items = [i for got in pool.map(read, CFG["sources"]) for i in got]
    items = [i for i in items if (now - i["date"]).total_seconds() < CFG["max_age_hours"] * 3600
             and not re.search(CFG["drop"], i["title"], re.I) and not re.search(CFG["off_limits"], i["title"], re.I)]
    items.sort(key=lambda x: x["date"])
    groups = []
    for i, v in zip(items, vectors(items)):
        best = max(groups, key=lambda g: max(alike(v, w) for _, w in g), default=None)
        if best and max(alike(v, w) for _, w in best) >= CFG["same_story"]:
            best.append((i, v))
        else:
            groups.append([(i, v)])
    groups = [[i for i, _ in g] for g in groups]
    out = []
    for g in groups:
        outlets = {i["outlet"] for i in g}
        if len(outlets) >= CFG["min_outlets"] and outlets & set(CFG["mainstream"]) and not any(told(i["title"], done) for i in g):
            out.append(g)
    return sorted(out, key=lambda g: (-len({i["outlet"] for i in g}), -max(i["date"] for i in g).timestamp()))


if __name__ == "__main__":
    for g in major([])[:8]:
        print(len({i["outlet"] for i in g}), "outlets |", g[0]["title"], "|", ", ".join(sorted({i["outlet"] for i in g})))
