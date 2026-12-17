"""One fetcher per job-board provider. Each yields raw dicts:
id, title, location, posted (ISO or None), url, text, pay, mode_hint.

A company's source is "provider:slug" (same idea as fintechjobs.app).
Workday slug form: "tenant/wdN/site", e.g. "mastercard/wd1/CorporateCareers".
"""
import html
try:
    import truststore
    truststore.inject_into_ssl()  # Windows cert store; python bundle rejects some chains
except ImportError:
    pass
import json
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta

UA = {"User-Agent": "Mozilla/5.0 (job-radar personal job board)", "Accept": "application/json"}


def get(url, data=None, timeout=40):
    body = json.dumps(data).encode() if data is not None else None
    headers = dict(UA, **({"Content-Type": "application/json"} if body else {}))
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=headers), timeout=timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (404, 403, 400, 401, 410, 422):
                raise
            if attempt == 2:
                raise
            if e.code == 429:
                time.sleep(15 * (attempt + 1))  # Workday rate limit
                continue
        except Exception:
            if attempt == 2:
                raise
        time.sleep(2 * (attempt + 1))


def iso(ts):
    if ts in (None, ""):
        return None
    if isinstance(ts, (int, float)):
        return datetime.fromtimestamp(ts / 1000, timezone.utc).isoformat()
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(timezone.utc).isoformat()
    except ValueError:
        return None


def text(s):
    s = html.unescape(s or "")
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def _greenhouse(slug, host):
    d = get(f"https://{host}/v1/boards/{slug}/jobs?content=true")
    for j in d.get("jobs", []):
        yield dict(id=f"gh-{j['id']}", title=j["title"], location=(j.get("location") or {}).get("name", ""),
                   posted=iso(j.get("first_published") or j.get("updated_at")), url=j["absolute_url"],
                   text=text(j.get("content")), pay=None)


def greenhouse(slug):
    return _greenhouse(slug, "boards-api.greenhouse.io")


def greenhouseeu(slug):
    return _greenhouse(slug, "boards-api.eu.greenhouse.io")


def _lever(slug, host):
    for j in get(f"https://{host}/v0/postings/{slug}?mode=json"):
        sr = j.get("salaryRange") or {}
        pay = None
        if sr.get("min"):
            pay = f"{sr.get('currency', '')} {sr['min']:,}–{sr.get('max', sr['min']):,} {sr.get('interval', '')}".strip()
        cat = j.get("categories") or {}
        yield dict(id=f"lv-{j['id']}", title=j["text"], location=cat.get("location", ""),
                   posted=iso(j.get("createdAt")), url=j["hostedUrl"], mode_hint=j.get("workplaceType"),
                   text=text(j.get("descriptionPlain") or j.get("description")), pay=pay)


def lever(slug):
    return _lever(slug, "api.lever.co")


def levereu(slug):
    return _lever(slug, "api.eu.lever.co")


def ashby(slug):
    d = get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=true")
    for j in d.get("jobs", []):
        comp = (j.get("compensation") or {}).get("compensationTierSummary")
        yield dict(id=f"ab-{j['id']}", title=j["title"], location=j.get("location", ""),
                   posted=iso(j.get("publishedAt")), url=j["jobUrl"], mode_hint=j.get("workplaceType"),
                   text=text(j.get("descriptionHtml")), pay=comp)


def smartrecruiters(slug):
    slug, _, country = slug.partition("@")  # "boschgroup@in" limits to one country
    extra = f"&country={country}" if country else ""
    offset = 0
    while offset < 1000:
        d = get(f"https://api.smartrecruiters.com/v1/companies/{slug}/postings?limit=100&offset={offset}{extra}")
        for j in d.get("content", []):
            loc = j.get("location") or {}
            yield dict(id=f"sr-{j['id']}", title=j["name"],
                       location=", ".join(x for x in [loc.get("city"), (loc.get("country") or "").upper()] if x),
                       posted=iso(j.get("releasedDate")), mode_hint="Remote" if loc.get("remote") else None,
                       url=f"https://jobs.smartrecruiters.com/{slug}/{j['id']}", text="", pay=None)
        offset += 100
        if offset >= d.get("totalFound", 0):
            break


def workable(slug):
    d = get(f"https://apply.workable.com/api/v1/widget/accounts/{slug}?details=true")
    for j in d.get("jobs", []):
        loc = ", ".join(x for x in [j.get("city"), j.get("country")] if x)
        yield dict(id=f"wk-{slug}-{j['shortcode']}", title=j["title"], location=loc,
                   posted=iso(j.get("published_on") or j.get("created_at")),
                   url=j.get("url") or f"https://apply.workable.com/{slug}/j/{j['shortcode']}/",
                   mode_hint="Remote" if j.get("telecommuting") else None, text=text(j.get("description")), pay=None)


def recruitee(slug):
    d = get(f"https://{slug}.recruitee.com/api/offers/")
    for j in d.get("offers", []):
        yield dict(id=f"rc-{j['id']}", title=j["title"], location=j.get("location", ""),
                   posted=iso(j.get("published_at", "").replace(" UTC", "Z").replace(" ", "T")),
                   url=j["careers_url"], mode_hint="Remote" if j.get("remote") else None,
                   text=text(j.get("description")), pay=None)


def _workday_posted(s, now):
    s = (s or "").lower()
    if "today" in s:
        return now
    if "yesterday" in s:
        return now - timedelta(days=1)
    m = re.search(r"(\d+)\+?\s*day", s)
    return now - timedelta(days=int(m.group(1))) if m else None


def workday(slug, max_jobs=600):
    """India pass first (searchText matches location), then the general list. Dedupe by id."""
    seen = set()
    for search, cap in (("India", 300), ("", max_jobs)):
        for j in _workday_pass(slug, search, cap):
            if j["id"] not in seen:
                seen.add(j["id"])
                yield j


def _workday_pass(slug, search, max_jobs):
    tenant, wd, site = slug.split("/")
    base = f"https://{tenant}.{wd}.myworkdayjobs.com"
    api = f"{base}/wday/cxs/{tenant}/{site}/jobs"
    now = datetime.now(timezone.utc)
    offset, total = 0, None
    while offset < max_jobs:
        d = get(api, {"appliedFacets": {}, "limit": 20, "offset": offset, "searchText": search})
        if total is None:
            total = d.get("total", 0)  # Workday only reports total on the first page
        posts = d.get("jobPostings", [])
        if not posts:
            break
        for j in posts:
            if not j.get("externalPath"):
                continue
            p = _workday_posted(j.get("postedOn"), now)
            if p and (now - p).days > 30:  # "Posted 30+ Days Ago": out of window
                continue
            yield dict(id=f"wd-{tenant}-{j['externalPath'].rsplit('_', 1)[-1]}", title=j["title"],
                       location=j.get("locationsText", ""), posted=p.isoformat() if p else None,
                       url=f"{base}/en-US/{site}{j['externalPath']}", text="", pay=None)
        offset += 20
        time.sleep(0.2)
        if offset >= total:
            break


_GUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")


def get_text(url, timeout=40):
    with urllib.request.urlopen(urllib.request.Request(url, headers=dict(UA, Accept="*/*")), timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def keka(slug):
    """Keka (Indian HRMS). slug = subdomain of <slug>.keka.com. Org GUID is embedded in the careers page."""
    base = f"https://{slug}.keka.com/careers"
    m = _GUID.search(get_text(base + "/"))
    if not m:
        return
    for j in get(f"{base}/api/embedjobs/default/active/{m.group(0)}"):
        locs = j.get("jobLocations") or []
        sr = j.get("salaryRange") or {}
        pay = None
        if sr.get("min") or sr.get("max"):
            pay = f"{sr.get('currency', 'INR')} {sr.get('min') or ''}–{sr.get('max') or ''}"
        exp = j.get("experience")
        yield dict(id=f"kk-{slug}-{j['id']}", title=j["title"],
                   location=", ".join(f"{l.get('city') or l.get('name')}, {l.get('countryName', '')}" for l in locs),
                   posted=iso(j.get("publishedOn")), url=f"{base}/jobdetails/{j['id']}",
                   text=(f"{exp} years. " if exp else "") + text(j.get("description")), pay=pay)


SF_QUERIES = ["India", "India marketing", "India brand", "India finance", "India sales", "India supply chain",
              "India operations", "India strategy", "India category", "India trainee", "India analyst", "India manager"]


def successfactors(host):
    """SAP SuccessFactors career sites (RMK). RSS returns 20 per query, so run one query per function."""
    from email.utils import parsedate_to_datetime
    seen = set()
    for q in SF_QUERIES:
        try:
            xml = get_text(f"https://{host}/services/rss/job/?locale=en_US&keywords={urllib.parse.quote_plus(q)}")
        except Exception:
            continue
        for item in re.findall(r"<item>(.*?)</item>", xml, re.S):
            link = html.unescape(re.search(r"<link>(.*?)</link>", item, re.S).group(1)).split("?")[0]
            if link in seen:
                continue
            seen.add(link)
            raw = re.search(r"<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", item, re.S).group(1).strip()
            m = re.match(r"(.*)\s\(([^()]*)\)$", raw)
            title, loc = (m.group(1), m.group(2)) if m else (raw, "")
            pub = re.search(r"<pubDate>(.*?)</pubDate>", item)
            try:
                posted = parsedate_to_datetime(pub.group(1)).astimezone(timezone.utc).isoformat() if pub else None
            except Exception:
                posted = None
            desc = re.search(r"<description>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</description>", item, re.S)
            yield dict(id=f"sf-{host}-{link.rstrip('/').rsplit('/', 1)[-1]}", title=html.unescape(title),
                       location=re.sub(r",\s*(N/A|\d+)$", "", loc).replace(", IN", ", India"),
                       posted=posted, url=link, text=text(desc.group(1)) if desc else "", pay=None)


def amazon(query="IND"):
    """amazon.jobs public JSON. slug = ISO3 country code, e.g. IND. Newest first, stops at 30 days."""
    now = datetime.now(timezone.utc)
    for offset in range(0, 1500, 100):
        d = get(f"https://www.amazon.jobs/en/search.json?normalized_country_code%5B%5D={query}"
                f"&result_limit=100&sort=recent&offset={offset}")
        jobs = d.get("jobs", [])
        if not jobs:
            break
        for j in jobs:
            try:
                p = datetime.strptime(j["posted_date"], "%B %d, %Y").replace(tzinfo=timezone.utc)
            except Exception:
                p = None
            if p and (now - p).days > 30:
                return
            yield dict(id=f"az-{j['id_icims']}", title=j["title"], location=re.sub(r", IND$", ", India", j.get("normalized_location", "")),
                       posted=p.isoformat() if p else None, url="https://www.amazon.jobs" + j["job_path"],
                       text=text(j.get("basic_qualifications", "") + " " + j.get("description", "")), pay=None)


def radancy(url):
    """Radancy/TMP career sites (careers.unilever.com etc). slug = full search URL, '?p=N' pages."""
    host = re.match(r"https?://[^/]+", "https://" + url).group(0)
    seen = set()
    for page in range(1, 11):
        h = get_text(f"https://{url}{'&' if '?' in url else '?'}p={page}")
        rows = re.findall(r'<a[^>]+href="(/[^"]*/job/[^"]+)"[^>]*>(.*?)</a>', h, re.S)
        new = 0
        for href, inner in rows:
            if href in seen:
                continue
            seen.add(href)
            new += 1
            title = re.search(r"<h2[^>]*>(.*?)</h2>", inner, re.S)
            loc = re.search(r'class="job-location[^"]*"[^>]*>(.*?)<', inner, re.S)
            yield dict(id="rd-" + href.rstrip("/").rsplit("/", 1)[-1], title=text(title.group(1) if title else inner),
                       location=text(loc.group(1)) + ", India" if loc and "India" in url else text(loc.group(1)) if loc else "",
                       posted=None, url=host + href, text="", pay=None)
        if not new:
            break


PROVIDERS = {f.__name__: f for f in (greenhouse, greenhouseeu, lever, levereu, ashby, smartrecruiters,
                                     workable, recruitee, workday, keka, successfactors, amazon, radancy)}


def run(source):
    provider, slug = source.split(":", 1)
    return PROVIDERS[provider](slug)
