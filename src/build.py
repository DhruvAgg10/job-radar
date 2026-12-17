"""Build two pages from data/jobs.json.

  site/index.html               public: no emails/phones; LinkedIn profile links only
  private/jobs-personal.html    local only (gitignored): adds emails, phones, forms

Hiring-team data:
  data/hiring_team.json         {job_id or company: [{name, role, linkedin}]}      (committed)
  data/private_contacts.json    {job_id or company: {emails, phones, forms, notes}} (gitignored)
"""
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def load(name, default):
    p = DATA / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


def build(private):
    jobs = load("jobs.json", [])
    team = load("hiring_team.json", {})
    secret = load("private_contacts.json", {}) if private else {}
    job_contacts = load("private_job_contacts.json", {}) if private else {}
    out = []
    for j in jobs:
        j = dict(j)
        j["team"] = team.get(j["id"]) or team.get(j["company"]) or []
        if private:
            c = {k: list(v) for k, v in (j.get("contacts") or job_contacts.get(j["id"], {})).items()}
            for key in (j["company"], j["id"]):
                for k, v in secret.get(key, {}).items():
                    c[k] = c.get(k, []) + (v if isinstance(v, list) else [v])
            j["contacts"] = c
        else:
            j.pop("contacts", None)
        out.append(j)
    ist = datetime.now(timezone(timedelta(hours=5, minutes=30)))
    html = (ROOT / "src" / "template.html").read_text(encoding="utf-8")
    links = load("link_only.json", [])
    html = (html.replace("/*LINKS*/[]", json.dumps(links, ensure_ascii=False).replace("</", "<\\/"))
                .replace("/*JOBS*/[]", json.dumps(out, ensure_ascii=False).replace("</", "<\\/"))
                .replace("{{UPDATED}}", ist.strftime("%d %b %Y, %I:%M %p IST"))
                .replace("{{MODE}}", "personal" if private else "public"))
    dest = ROOT / ("private/jobs-personal.html" if private else "site/index.html")
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(html, encoding="utf-8")
    print("wrote", dest, len(out), "jobs")


if __name__ == "__main__":
    build(private=False)
    build(private=True)
