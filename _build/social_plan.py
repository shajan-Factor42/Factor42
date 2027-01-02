"""Build next week's Metricool posts from the Q1 calendar (public post copy only).

Run: python3 _build/social_plan.py 2027-01-04 [status.json]
  arg 1: the Monday of the week to schedule
  arg 2 (optional): JSON {doc_id: status} from the calendar's "status" collection;
         rows already Live/Done/Scheduled/Skipped are left out.
Prints JSON: {"posts": [...], "skipped": [...], "manual": [...]}.
Each post is ready for Metricool createScheduledPost (blogId 7644684, America/New_York).
"""
import json, re, sys, pathlib, datetime as dt

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "_build/social/q1-2027-posts.json").read_text())
ROWS = DATA["posts"]
SITE = "https://factor42media.com"
TZ = "America/New_York"
TIMES = {"LinkedIn": "09:20:00", "GBP": "11:10:00", "Instagram": "12:25:00", "YouTube": "15:05:00"}
LATE = "15:40:00"  # used when a post must wait for its blog to go live that day

BANNED = [
    (r"\b70\s?%|\b70 percent|seventy percent", "70% figure"),
    (r"\b12[- ]minute|\bunder (4|four) hours|\bwithin \d+ (hours|days|business days)|\bsame[- ]day launch|\b48[- ]hour|\b24[- ]hour", "turnaround promise"),
    (r"\bSLA\b|service level agreement|\bguarantee", "SLA or guarantee"),
    (r"\$\s?\d", "price"),
    (r"\bPamal\b|VisitIQ|\bVIQ\b|Adams Radio|Asheville Media|Gray Media|5 Star Media|Capital Vacations|North Coast", "client name"),
    (r"Deep ?Thought", "Deep Thought"),
    (r"adops\s*\.?\s*rocks|(?<!#)\bAdOps\b", "AdOps.rocks"),
]
ALLOWED_PCT = {"98.6%", "95%+", "95%"}


def hsh(t):
    h = 5381
    for c in str(t or ""):
        h = ((h * 33) ^ ord(c)) & 0xFFFFFFFF
    n, s = h, ""
    digits = "0123456789abcdefghijklmnopqrstuvwxyz"
    while True:
        s = digits[n % 36] + s
        n //= 36
        if not n:
            return s


def key(r):
    return f"{r['ch']}_{r['d']}_{hsh(r['h'])}"


def claims(text):
    out = [why for pat, why in BANNED if re.search(pat, text, re.I)]
    if re.search(r"Factor 42\b", text):
        out.append("brand must be Factor42")
    out += [f"pct {m.group(0)}" for m in re.finditer(r"\d+(\.\d+)?\s?%\+?", text)
            if m.group(0).replace(" ", "") not in ALLOWED_PCT]
    return out


# blog slug -> publish date
BLOG_DATE = DATA["blogs"]


def blog_links(text):
    return set(re.findall(r"factor42media\.com/blog/([a-z0-9-]+)", text))


def main():
    monday = dt.date.fromisoformat(sys.argv[1])
    status = json.loads(pathlib.Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else {}
    days = {(monday + dt.timedelta(i)).isoformat() for i in range(7)}
    live_files = {p.name for p in (ROOT / "assets/social").glob("*")}
    videos = {p.name for p in (ROOT / "assets/social/video").glob("*")} if (ROOT / "assets/social/video").exists() else set()
    posts, skipped, manual = [], [], []
    for r in ROWS:
        if r["d"] not in days:
            continue
        st = str(status.get(key(r), r["s"])).lower()
        if st.startswith(("live", "done", "posted", "scheduled", "skip")):
            skipped.append({"key": key(r), "why": f"status {st}"})
            continue
        if r["ch"] in ("Facebook", "Email"):
            manual.append({"key": key(r), "d": r["d"], "ch": r["ch"], "fmt": r["fmt"], "h": r["h"], "asset": r["a"]})
            continue
        vid = re.sub(r"-youtube-thumb\.png$", "-short.mp4", r["a"])
        if ("Reel" in r["fmt"] or r["ch"] == "YouTube") and vid not in videos:
            skipped.append({"key": key(r), "why": f"no video yet (needs assets/social/video/{vid})"})
            continue
        text, first = r["c"], ""
        if r["ch"] == "YouTube":
            # the row holds the video script; use the same week's Reel caption as the description
            reel = next((x for x in ROWS if x["ch"] == "Instagram" and "Reel" in x["fmt"] and x["a"] == r["a"]), None)
            text = reel["c"] if reel else r["h"].replace("Short · ", "")
            text = text.replace("Link in bio.", "https://factor42media.com")
        if "CAPTION" in text:
            text = text.split("CAPTION", 1)[1].strip()
        first = r["first"]
        bad = claims(text + " " + first)
        if bad:
            skipped.append({"key": key(r), "why": "claims check: " + "; ".join(bad)})
            continue
        date, tm = r["d"], TIMES[r["ch"]]
        for slug in blog_links(text + " " + first):
            bd = BLOG_DATE.get(slug)
            if bd and bd > date:
                if bd in days:
                    date, tm = bd, LATE
                else:
                    date = None
        if date is None:
            skipped.append({"key": key(r), "why": "links a blog post that is not live until a later week"})
            continue
        if any(bd == date for bd in (BLOG_DATE.get(s) for s in blog_links(text + " " + first))) and tm < "09:00:00":
            tm = "09:20:00"
        if r["fmt"].startswith("Carousel"):
            base = r["a"].rsplit("-", 1)[0]
            files = [f"{base}-{i}.png" for i in range(1, 6)]
        elif r["ch"] == "YouTube" or "Reel" in r["fmt"]:
            files = [f"video/{vid}"]
        else:
            files = [r["a"]]
        missing = [f for f in files if f.split("/")[-1] not in (live_files | videos)]
        if missing:
            skipped.append({"key": key(r), "why": f"image not in assets/social: {missing}"})
            continue
        info = {
            "text": text, "firstCommentText": first, "autoPublish": True, "draft": False,
            "publicationDate": {"dateTime": f"{date}T{tm}", "timezone": TZ},
            "media": [f"{SITE}/assets/social/{f}" for f in files],
            "providers": [], "shortener": False,
        }
        net = {"LinkedIn": "linkedin", "Instagram": "instagram", "GBP": "gmb", "YouTube": "youtube"}[r["ch"]]
        info["providers"] = [{"network": net}]
        if net == "linkedin":
            info["linkedinData"] = {"type": "post", "previewIncluded": True, "publishImagesAsPDF": False}
        elif net == "instagram":
            info["instagramData"] = {"type": "REEL" if "Reel" in r["fmt"] else "POST"}
        elif net == "gmb":
            info["gmbData"] = {"type": "publication"}
        elif net == "youtube":
            info["youtubeData"] = {"title": r["h"].replace("Short · ", "")[:100], "type": "short", "privacy": "public", "madeForKids": False}
        posts.append({"key": key(r), "ch": r["ch"], "h": r["h"], "date": f"{date}T{tm}",
                      "info": info, "bio_note": r["bio"] and f"Change Instagram link in bio to {r['bio']}"})
    print(json.dumps({"week": monday.isoformat(), "posts": posts, "skipped": skipped, "manual": manual}, indent=1, ensure_ascii=False))


main()
