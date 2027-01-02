"""Claims and format check for an article before the daily auto-publish commits it.

Run: python3 _build/autopublish_check.py _build/articles/<file>.txt <expected-slug>
Exit code 1 (and a list of problems) if the article must not be published as is.
"""
import re, sys, pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parent))

path, slug = pathlib.Path(sys.argv[1]), sys.argv[2]
text = path.read_text()
lines = text.split("\n")
problems = []


def slugify(t):
    t = t.lower().replace("&", " and ").replace("\u2019", "").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


if slugify(lines[0]) != slug:
    problems.append(f"line 1 label slugifies to '{slugify(lines[0])}', expected '{slug}'")
if len(lines) < 3 or lines[1].strip() != "" or not lines[2].strip():
    problems.append("format: line 1 label, line 2 blank, line 3 H1")

words = len(re.findall(r"\w+", text))
if words < 1100:
    problems.append(f"too short: {words} words (aim ~1,500)")

BANNED = [
    (r"\b70\s?%|\b70 percent|seventy percent", "70% figure (not allowed)"),
    (r"\b12[- ]minute|\bunder (4|four) hours|\bwithin \d+ (hours|days|business days)|\bsame[- ]day launch|\b48[- ]hour|\b24[- ]hour", "launch-time / turnaround promise"),
    (r"\bSLA\b|service level agreement|\bguarantee", "SLA or guarantee"),
    (r"\$\s?\d", "price / dollar figure"),
    (r"\bPamal\b|VisitIQ|\bVIQ\b|Adams Radio|Asheville Media|Gray Media|5 Star Media|Capital Vacations|North Coast", "client or prospect name"),
    (r"Deep ?Thought", "Deep Thought mention"),
    (r"adops\s*\.?\s*rocks|\bAdOps\b", "AdOps.rocks / AdOps name (kept hidden for white-label; say Factor OMS)"),
    (r"Factor 42\b", "brand must be 'Factor42' (one word)"),
]
for pat, why in BANNED:
    for m in re.finditer(pat, text, re.I if why != "brand must be 'Factor42' (one word)" else 0):
        ctx = text[max(0, m.start() - 40):m.end() + 40].replace("\n", " ")
        problems.append(f"{why}: ...{ctx}...")

ALLOWED_PCT = {"98.6%", "95%+", "95%"}
for m in re.finditer(r"\d+(\.\d+)?\s?%\+?", text):
    if m.group(0).replace(" ", "") not in ALLOWED_PCT:
        problems.append(f"percentage not on the approved list: {m.group(0)}")

if not re.search(r"\]\(/(outsourced-ad-operations|broadcasters|white-label-[a-z-]+|agencies|security)\)", "\n".join(lines[:12])):
    problems.append("no link to a service page near the top (first ~150 words)")

if problems:
    print("DO NOT PUBLISH:\n- " + "\n- ".join(problems))
    sys.exit(1)
print(f"OK: {words} words, claims check passed")
