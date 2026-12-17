---
name: hiring-team
description: On-demand LinkedIn lookup of the hiring team / recruiters for shortlisted Job Radar roles. Use when the user says /hiring-team, gives a job id or company+role from Job Radar, or asks who to reach out to for a role.
---

# Hiring-team lookup (on demand only)

Never run this nightly or in bulk. LinkedIn flags automation on logged-in accounts. Cap: 15 roles per day, a few seconds between searches.

1. Resolve each target in `data/jobs.json` (by `id`, or by company + title).
2. In the user's Chrome (Claude in Chrome, a new tab), run LinkedIn people searches:
   `<company> talent acquisition`, `<company> recruiter <region>`, `<company> <function> <level-up title>`, e.g. the hiring manager one level above the role.
   Read the result pages only. Do not send connection requests or messages.
3. Pick 2–5 people who are current at the company and relevant (TA for that region or function, plus a likely hiring manager).
4. Write the public part to `data/hiring_team.json`, keyed by job id (or company for company-wide recruiters):
   `[{"name": "...", "role": "...", "linkedin": "https://www.linkedin.com/in/..."}]`
5. Put any email, phone or Google Form shown publicly on their profile, the job post or the company site in
   `data/private_contacts.json` (gitignored), same key: `{"emails": [], "phones": [], "forms": [], "notes": []}`.
   Never put these in hiring_team.json.
6. Run `python src/build.py`, then tell the user who was found per role.
