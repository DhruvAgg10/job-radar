"""Nightly fetch: every company's job feed -> tag -> merge into data/jobs.json -> drop jobs older than 14 days.
Usage: python src/fetch.py
"""
import concurrent.futures as cf
import hashlib
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

from providers import run
from tag import tag_function, tag_level, tag_region, tag_mode, find_pay, find_contacts, find_experience

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
MAX_AGE_DAYS = 14
NOW = datetime.now(timezone.utc)


def fetch_company(c):
    out = []
    for j in run(c["source"]):
        fn = tag_function(j["title"])
        if fn is None:  # engineering, design, legal etc. are out of scope
            continue
        txt = j.get("text", "")
        out.append({
            "id": j["id"], "title": j["title"].strip(), "location": j["location"], "posted": j["posted"], "url": j["url"],
            "company": c["name"], "sector": c["sector"], "home": c["home"],
            "function": fn, "level": tag_level(j["title"]), "exp": find_experience(j["title"], txt),
            "region": tag_region(j["location"]), "mode": tag_mode(j["location"], txt, j.get("mode_hint")),
            "pay": j.get("pay") or find_pay(txt),
            "contacts": find_contacts(txt),  # private build only
        })
    return out


def main():
    companies = json.loads((DATA / "companies.json").read_text(encoding="utf-8"))
    store_path = DATA / "jobs.json"
    store = {j["id"]: j for j in json.loads(store_path.read_text(encoding="utf-8"))} if store_path.exists() else {}

    fresh, failed = {}, []
    # Workday rate-limits per IP (429s from GitHub runners), so it gets its own small pool
    wd = [c for c in companies if c["source"].startswith("workday:")]
    rest = [c for c in companies if not c["source"].startswith("workday:")]
    with cf.ThreadPoolExecutor(14) as ex, cf.ThreadPoolExecutor(4) as wex:
        futs = {ex.submit(fetch_company, c): c for c in rest}
        futs.update({wex.submit(fetch_company, c): c for c in wd})
        for f in cf.as_completed(futs):
            try:
                for j in f.result():
                    fresh[j["id"]] = j
            except Exception as e:
                failed.append((futs[f]["name"], str(e)[:120]))

    # Jobs Claude read by hand from portals with no feed (data/scanned_jobs.json).
    # Entry: {company, title, url, location, posted?, scanned_on}. scanned_on is the age fallback.
    sp = DATA / "scanned_jobs.json"
    if sp.exists():
        meta = {c["name"]: c for c in json.loads((DATA / "link_only.json").read_text(encoding="utf-8"))}
        for s in json.loads(sp.read_text(encoding="utf-8")):
            m = meta.get(s["company"], {})
            jid = "sc-" + hashlib.md5(s["url"].encode()).hexdigest()[:12]
            fresh[jid] = {
                "id": jid, "title": s["title"], "location": s.get("location", ""),
                "posted": s.get("posted") or s["scanned_on"], "url": s["url"],
                "company": s["company"], "sector": s.get("sector") or m.get("sector", "Other"),
                "home": s.get("home") or m.get("home", "Global"),
                "function": s.get("function") or tag_function(s["title"]) or "Strategy",
                "level": tag_level(s["title"]), "exp": s.get("exp") or find_experience(s["title"], ""),
                "region": tag_region(s.get("location", "")), "mode": s.get("mode") or "On-site",
                "pay": s.get("pay"), "contacts": {}, "scanned": True,
            }

    now = NOW.isoformat()
    merged = {}
    for jid, j in fresh.items():
        j["first_seen"] = store.get(jid, {}).get("first_seen", now)
        merged[jid] = j
    failed_names = {n for n, _ in failed}  # a failed feed keeps yesterday's jobs instead of vanishing
    for jid, j in store.items():
        if jid not in merged and j["company"] in failed_names:
            merged[jid] = j

    cutoff = NOW - timedelta(days=MAX_AGE_DAYS)
    kept = [j for j in merged.values() if datetime.fromisoformat(j.get("posted") or j["first_seen"]) >= cutoff]
    kept.sort(key=lambda j: j.get("posted") or j["first_seen"], reverse=True)
    # contacts never go in jobs.json (committed); they live in a gitignored side file
    cpath = DATA / "private_job_contacts.json"
    contacts = json.loads(cpath.read_text(encoding="utf-8")) if cpath.exists() else {}
    for j in kept:
        c = j.pop("contacts", None)
        if c:
            contacts[j["id"]] = c
    live = {j["id"] for j in kept}
    cpath.write_text(json.dumps({k: v for k, v in contacts.items() if k in live}, ensure_ascii=False), encoding="utf-8")
    store_path.write_text(json.dumps(kept, ensure_ascii=False), encoding="utf-8")

    new = sum(1 for j in kept if j["id"] not in store)
    log = f"{now} companies={len(companies)} fetched={len(fresh)} kept={len(kept)} new={new} failed={len(failed)}"
    print(log)
    for n, e in failed:
        print("  FAIL", n, e)
    with open(DATA / "run.log", "a", encoding="utf-8") as fh:
        fh.write(log + "\n")


if __name__ == "__main__":
    main()
