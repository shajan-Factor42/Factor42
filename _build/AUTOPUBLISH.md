# Daily blog auto-publish (runbook)

Shajan approved every blog brief in the Factor42 Q1 2027 Content Calendar on Jan 1, 2027 and asked for posts
to go live on schedule without further approval. A scheduled task runs this runbook every weekday morning (ET).
It writes the day's post from its calendar brief, builds the site (which refreshes `sitemap.xml`), checks it,
and pushes to `main` (GitHub Pages deploys from `main`).

## Inputs
- Calendar artifact slug `950d8580-b06e-48ab-b8c8-9ffd40f06dca` (https://claude.ai/artifact/KQXhYJ6nwtLgYoF4eqh1WR).
  Read its `index.html` with the artifacts tools and parse `<script id="data">`: `rows` with `ch == "Blogs"`.
  Row fields: d (date), wk, th, fmt, h (title), c (brief, includes "Suggested URL: factor42media.com/blog/<slug>"), n (notes, keywords), s (status).
- Status overrides: the artifact database, collection `status`. Doc id = `Blogs_<d>_<hsh(h)>`,
  doc data `{"s": "Live", "at": "<ISO time>"}`. `hsh`: h=5381; for each code point c: h=((h*33) ^ c) >>> 0; result in base 36.

## What to publish today
1. Today's rows: `d == today (America/New_York)`. Weekends: nothing.
2. Catch-up: also publish up to 2 earlier Article rows whose status is not Live (oldest first), so a failed day is recovered.
3. `fmt == "Article ~1,500 words"` rows are posts. `fmt == "Process"` rows are page tasks:
   - "Update /outsourced-ad-operations" and "Refresh /blog/what-is-streaming-tv-advertising": do them (edit `bodies/` or the article file), same checks.
   - "New Factor OMS platform page" (Jan 18): build a new site page at `/factor-oms` for the Factor OMS platform (Shajan chose the
     public name "Factor OMS" on Jan 1, 2027). Model it on `broadcasters` (body in `bodies/`, a `page(...)` call in `build_pages.py`,
     and add `("factor-oms", 0.8)` to the sitemap `core` list). Link it from /broadcasters and /agencies. CTA: book a demo.
     Describe only what the brief lists (seller-built branded proposals, online advertiser approval, proposal to order, reporting in one
     place); no SLAs, launch times, prices or client names. Same audit and push steps.

## Writing a post
- Follow the brief exactly: suggested slug, the question-shaped H2s (each answered in its first sentence, 40–60 words, then expanded),
  link to the named service page in the first 150 words with a markdown link like `[outsourced ad operations](/outsourced-ad-operations)`,
  link the named related posts with `[text](/blog/<slug>)` (only if that post is already live; otherwise link a live post on the same topic), ~1,500 words.
- File: `_build/articles/Factor42_<Title_Words>.txt`. Line 1 = a label that slugifies to the suggested slug, line 2 blank,
  line 3 = the H1 (the calendar title), then paragraphs separated by blank lines. A heading is a short line with no
  ending period; question headings end with "?". Copy the layout of `Factor42_Station_Sellers_Sell_Digital.txt`.
- Add to `_build/build_pages.py`: `POST_DATES` (append at the END, value = today), `POST_DESC` (one sentence, ≤160 chars),
  `POST_SEO` ([primary keyword first, then 3–4 secondary from the calendar notes], service slug).
- Audience: agency owners/account teams and TV/radio sales leaders. Not small businesses (Deep Thought's audience).
- Claims: only 98.6% delivery, 100+ partners, 12+ DSPs, 95%+ CTV completion, 50+ DOOH formats, over 30 channels.
  Never: the 70% figure, launch-time/turnaround promises, SLAs, guarantees, prices, client names. Brand: "Factor42" (one word). The platform is always "Factor OMS"; never mention AdOps.rocks, adops.rocks or "AdOps" anywhere on the site (kept hidden for white-label). Also check the Factor OMS page and any `bodies/` edits for it.

## Build, check, push
```
git clone https://github.com/shajan-Factor42/factor42 && cd factor42     # full clone, NOT --depth (sitemap dates come from git history)
export PYTHONDONTWRITEBYTECODE=1
python3 _build/autopublish_check.py _build/articles/<file>.txt <slug>   # must print OK
python3 _build/build_pages.py . && python3 _build/render_og.py . && python3 _build/build_pages.py .
python3 _build/audit_site.py .                                            # must be ERROR 0
git add -A && git commit -m "Publish: <title>" && git push origin main
```
If any check fails and can't be fixed within the brief and the rules: do not push; notify Shajan with the reason.
After pushing: set the calendar status doc to Live, append a "PUBLISHED" entry to the project doc `seo/weekly-log.md`
if the project is reachable, and send a push notification listing the live URLs. Search Console "Request indexing"
can't be automated: list the URLs so Shajan can request it.
