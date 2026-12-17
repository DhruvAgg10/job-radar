# job-radar

Personal job board: ATS feeds nightly, 14-day window, public + private builds, on-demand LinkedIn hiring-team lookup

## Context

_What a session needs to know before touching anything here. Keep it short — this
file loads on every request in this folder, so every line is paid for repeatedly._

## Agents to prefer

- `builder`
- `operator`

## Conventions

- Numbers come from executed code, never prose arithmetic.
- Work that should survive the session goes in a file.
- Notes and decisions go to `CLAUDE SKILLS/Projects/job-radar.md` in the vault.

## Scoped skills

Skills in `.claude/skills/` here load **only** in this folder. Put anything
project-specific there rather than in the master folder.

## How it works

- Modelled on fintechjobs.app: company registry with `source: provider:slug`, one jobs file, plus a link-only list for companies with no feed.
- `src/providers.py`: greenhouse(+eu), lever(+eu), ashby, smartrecruiters, workable, recruitee, workday (`tenant/wdN/site`, India pass then general), keka (`<sub>.keka.com`, GUID read from the careers page), successfactors (host; RSS returns 20 per query, so it runs 12 India+function queries). Uses truststore because Python's bundled certificates reject Workday.
- `src/fetch.py`: tags function, level, experience, mode, region and pay via `src/tag.py`, drops >14 days, writes `data/jobs.json`.
- `src/build.py`: `site/index.html` (public, LinkedIn links only) + `private/jobs-personal.html` (gitignored, adds emails/phones/forms from `data/private_contacts.json`).
- `nightly.ps1`: Windows task "JobRadar Nightly" at 23:00. Pushes `site/` only if `.git` exists.
- Add companies: add a row to `data/registry.py`, then `python src/probe.py`. It rewrites `companies.json` + `link_only.json`.
- Preview: launch config `job-radar` (port 8765). Pages are over 2 MB, too big for file:// in the preview pane.
- LinkedIn: on demand only via the `hiring-team` skill. Never nightly.
- Link-only (no readable feed): Unilever, Nestle, L'Oreal, MBB, Big 4, Indian banks/FMCG. Each card gets careers + LinkedIn/Naukri/IIMjobs search links.
- Darwinbox (Zepto, BigBasket, Airtel, Rapido, Piramal, BharatPe, Honasa) sits behind Cloudflare bot protection, so those companies stay link-only. Do not try to get around it.
- Zoho Recruit was skipped: its users are mostly small firms.
