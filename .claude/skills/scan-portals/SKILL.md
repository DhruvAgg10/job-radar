---
name: scan-portals
description: Read link-only company careers portals by hand (in the user's Chrome) and add relevant non-tech roles to Job Radar with apply links. Use when the user says /scan-portals, asks to add jobs from a company with no feed (Nestle, L'Oreal, MBB, Big 4, Indian banks, Darwinbox companies), or wants the "check directly" list turned into roles.
---

# Scan link-only portals

1. Pick targets from `data/link_only.json` (the user's named companies first; otherwise FMCG, consulting and Indian banks).
2. Open each careers page in Claude in Chrome, filtered to India where possible. Read the listing only: no sign-in, no applying, no forms.
   Before scanning by hand, check the network requests for a JSON or RSS feed. If there is one, write a fetcher in `src/providers.py` and move the company to `data/companies.json` instead (that's how Amazon and Unilever were added).
3. Keep only marketing, finance, ops, strategy, product, sales, analytics and HR roles.
4. Append each role to `data/scanned_jobs.json`:
   `{"company": "<exact name from link_only.json>", "title": "...", "url": "<the job's own page>", "location": "City, India", "posted": "YYYY-MM-DD if shown", "scanned_on": "YYYY-MM-DD"}`
5. Run `python src/fetch.py && python src/build.py`, then commit `data/scanned_jobs.json data/jobs.json site/index.html` and push.
   Scanned roles carry a "scanned" badge and expire 14 days after `posted` (or `scanned_on`).
6. Tell the user per company: roles added, or "none relevant".
