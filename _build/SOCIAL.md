# Weekly social scheduling (Metricool)

A scheduled task runs this every Friday afternoon (ET) and queues the NEXT Monday–Sunday.

Brand: Metricool "Factor42 Media", blogId 7644684, timezone America/New_York.
Automated: LinkedIn, Instagram (image posts and carousels), Google Business Profile.
Manual, never schedule: Facebook (not connected in Metricool) and the Email newsletter.
Video (YouTube Shorts, Instagram/Facebook Reels): skipped until the file exists at
`assets/social/video/wNN-short.mp4`; the planner then picks it up by itself.

Images live in `assets/social/`, served at https://factor42media.com/assets/social/<file>.
Post copy, image names and blog dates are in `_build/social/q1-2027-posts.json`, taken from the
Q1 calendar artifact 950d8580-b06e-48ab-b8c8-9ffd40f06dca. It holds only public post copy:
never add calendar notes, keywords or client names to it. If the calendar copy changes, regenerate it.

## Steps
1. Full clone (not shallow); `export PYTHONDONTWRITEBYTECODE=1`.
2. Read the calendar's "status" collection (db_list on the artifact) and save `{doc_id: data.s}`
   to /tmp/status.json. Doc ids are `<channel>_<date>_<hash>`; the planner prints them as `key`.
3. `python3 _build/social_plan.py <next Monday> /tmp/status.json > /tmp/plan.json`
4. Call Metricool getScheduledPosts for that week. For each entry in `posts` not already queued
   (same network, same date and same opening text), call createScheduledPost with blogId 7644684,
   date = entry.date plus the ET offset (-05:00 before Mar 14 2027, -04:00 from Mar 14), info = entry.info as JSON.
5. After each success, merge `{"s":"Scheduled","at":<ISO now>}` into that calendar status doc.
6. Phone summary: posts queued (day, time, network, headline, Metricool link), anything skipped and why,
   the `manual` list for Shajan to post himself, and any `bio_note`.

The planner runs the claims check (no 70%, no SLAs or turnaround promises, no prices, no client names,
no Deep Thought, never AdOps.rocks, Factor42 one word, approved percentages only) and moves any post that
links a blog post to after that post goes live. Never edit copy to get past a failed check: skip it and report.

## Preview page
After scheduling, save `{key: plannerUrl}` for each queued post to /tmp/links.json, run
`python3 _build/social_preview.py /tmp/plan.json /tmp/preview /tmp/links.json`, and republish the preview
artifact c1b710aa-3e11-49ba-bf3d-c361b3bf0e51 with publish_files (get_artifact for base_version first;
mode "replace"; every file the script lists, served at the same relative path). Put its link in the summary.
