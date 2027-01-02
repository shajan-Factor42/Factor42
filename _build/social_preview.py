"""Build the weekly social preview page from the planner output.

Run: python3 _build/social_preview.py /tmp/plan.json /tmp/preview [/tmp/links.json]
links.json (optional): {post key: Metricool plannerUrl}. Writes index.html, data.json and img/ into the out dir.
"""
import json, sys, shutil, pathlib, datetime as dt
ROOT = pathlib.Path(__file__).resolve().parent.parent
plan = json.loads(pathlib.Path(sys.argv[1]).read_text())
out = pathlib.Path(sys.argv[2]); (out / "img").mkdir(parents=True, exist_ok=True)
links = json.loads(pathlib.Path(sys.argv[3]).read_text()) if len(sys.argv) > 3 else {}
rows = json.loads((ROOT / "_build/social/q1-2027-posts.json").read_text())["posts"]
src = ROOT / "assets/social"
def img(f):
    if f and (src / f).exists() and "youtube-thumb" not in f:
        shutil.copy(src / f, out / "img" / f); return "img/" + f
posts = []
for x in sorted(plan["posts"], key=lambda x: x["date"]):
    d = dt.datetime.fromisoformat(x["date"])
    ims = [img(m.rsplit("/", 1)[1]) for m in x["info"]["media"]]
    posts.append(dict(day=d.strftime("%a %b %-d"), time=d.strftime("%-I:%M %p"), net=x["ch"], imgs=[i for i in ims if i],
                      text=x["info"]["text"], first=x["info"]["firstCommentText"], bio=x["bio_note"] or "",
                      moved=x["date"].endswith("15:40:00"), link=links.get(x["key"], "")))
manual = []
for m in plan["manual"]:
    r = next(r for r in rows if r["d"] == m["d"] and r["ch"] == m["ch"] and r["h"] == m["h"])
    manual.append(dict(day=dt.date.fromisoformat(m["d"]).strftime("%a %b %-d"), net=m["ch"], fmt=m["fmt"], img=img(r["a"]), text=r["c"]))
mon = dt.date.fromisoformat(plan["week"])
title = f"Social preview: week of {mon.strftime('%b %-d')}"
(out / "data.json").write_text(json.dumps(dict(title=title, posts=posts, manual=manual)))
shutil.copy(ROOT / "_build/social/preview/index.html", out / "index.html")
print(json.dumps({"files": ["index.html", "data.json"] + ["img/" + p.name for p in (out / "img").iterdir()]}))
