"""Title/location/text taggers. Rules are ordered: first match wins."""
import re

FUNCTIONS = [
    ("Product", r"\bproduct (manager|management|lead|owner|ops|operations|strategy)|\bAPM\b|\bPM\b|program manager|chief of staff"),
    ("Marketing", r"marketing|brand|growth|content|social media|communications|\bPR\b|seo|performance market|campaign|community|creative strateg|lifecycle|CRM"),
    ("Finance", r"financ|\bFP&A\b|accounting|accountant|controller|treasury|tax|audit|investor relations|credit|risk analyst|underwrit|corporate development|\bM&A\b|valuation|payroll|revenue accounting"),
    ("Strategy", r"strateg|consult|business analyst|business operations|bizops|planning|transformation|\bfounder'?s office\b|corporate strategy|special projects"),
    ("Sales & BD", r"sales|account (executive|manager|director)|business development|\bBD\b|partnership|key account|customer success|alliances|go[- ]to[- ]market|\bGTM\b|revenue"),
    ("Operations", r"operation|supply chain|logistics|procurement|sourcing|category|merchandis|fulfil|warehouse|vendor|inventory|demand plan|\bS&OP\b|city (lead|head|manager)|\bops\b"),
    ("Analytics", r"analyst|analytics|insights|data scien|business intelligence|\bBI\b|research"),
    ("HR & People", r"\bHR\b|human resources|people (partner|ops|operations)|talent|recruit|learning and development|compensation"),
]
EXCLUDE = r"engineer|developer|devops|\bSRE\b|architect|scientist, (ml|machine)|machine learning|designer|legal|counsel|paralegal|nurse|driver|technician|mechanic|security officer|firmware|hardware|QA\b|test automation"

LEVELS = [
    ("Intern", r"intern|trainee|apprentice|working student|summer"),
    ("Leadership", r"\bVP\b|vice president|\bhead\b|director|chief|\bCXO\b|general manager|\bGM\b"),
    ("Senior", r"senior|\bsr\.?\b|lead\b|principal|staff\b|\bIII\b|manager ii"),
    ("Manager", r"manager|\bmgr\b"),
    ("Entry / Associate", r"associate|junior|\bjr\.?\b|graduate|entry|executive|analyst|coordinator|specialist|\bI\b|\bII\b|management trainee"),
]

INDIA = r"india|bengaluru|bangalore|mumbai|delhi|gurgaon|gurugram|noida|hyderabad|pune|chennai|kolkata|ahmedabad|jaipur|\bIN\b|\bNCR\b"


def tag_function(title):
    if re.search(EXCLUDE, title, re.I):
        return None
    for name, pat in FUNCTIONS:
        if re.search(pat, title, re.I):
            return name
    return None


def tag_level(title):
    for name, pat in LEVELS:
        if re.search(pat, title, re.I):
            return name
    return "Mid"


def tag_region(location):
    if re.search(INDIA, location or "", re.I):
        return "India"
    if re.search(r"remote", location or "", re.I) and not location.strip(" -,").lower().endswith(("us", "usa", "united states", "uk", "europe", "emea", "canada")):
        return "Remote"
    return "International"


PAY_PATTERNS = [
    r"(?:₹|INR|\bRs\.?)\s?\d[\d,.]*\s?(?:L|LPA|lakhs?|Cr|k)?(?:\s?(?:-|–|to)\s?(?:₹|INR|Rs\.?)?\s?[\d,.]+\s?(?:L|LPA|lakhs?|Cr|k)?)?",
    r"[\d.]+\s?(?:-|–|to)\s?[\d.]+\s?(?:LPA|lakhs? per annum|lakhs?)",
    r"(?:\$|£|€|USD|GBP|EUR|SGD|AED)\s?[\d,]{4,}(?:\.\d+)?(?:\s?(?:-|–|to|and)\s?(?:\$|£|€|USD|GBP|EUR|SGD|AED)?\s?[\d,]{4,}(?:\.\d+)?)?",
]


def find_pay(text):
    if not text:
        return None
    # only look near pay words, so "$2B revenue" does not show up as salary
    for m in re.finditer(r"(salary|compensation|pay range|base pay|CTC|stipend|OTE|annual base)", text, re.I):
        window = text[m.start(): m.start() + 300]
        for p in PAY_PATTERNS:
            hit = re.search(p, window, re.I)
            if hit:
                return hit.group(0).strip()
    return None


def find_contacts(text):
    if not text:
        return {}
    emails = sorted({e for e in re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
                     if not re.search(r"(noreply|no-reply|privacy|accommodation|accessibility|example)", e, re.I)})
    phones = sorted(set(re.findall(r"(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}\b", text)))
    forms = sorted(set(re.findall(r"https?://(?:forms\.gle|docs\.google\.com/forms)/[^\s\"'<)]+", text)))
    return {k: v for k, v in (("emails", emails), ("phones", phones), ("forms", forms)) if v}


def tag_mode(location, text, hint=None):
    h = (hint or "").lower()
    if "remote" in h:
        return "Remote"
    if "hybrid" in h:
        return "Hybrid"
    blob = f"{location} {text[:1500] if text else ''}".lower()
    if re.search(r"\bhybrid\b", blob):
        return "Hybrid"
    if re.search(r"\bremote\b", location or "", re.I):
        return "Remote"
    if h in ("onsite", "on-site", "in office"):
        return "On-site"
    return "On-site"


def find_experience(title, text):
    """Years of experience asked for, as a bucket. Title first (e.g. '4-7 yrs'), then body."""
    for blob in (title, text or ""):
        m = re.search(r"(\d{1,2})\s*(?:\+|plus)?\s*(?:-|–|to)?\s*(\d{1,2})?\s*\+?\s*(?:years|yrs|yr)\b", blob, re.I)
        if m:
            lo = int(m.group(1))
            if lo > 25:
                continue
            if lo < 2:
                return "0–2 yrs"
            if lo < 5:
                return "2–5 yrs"
            if lo < 8:
                return "5–8 yrs"
            return "8+ yrs"
    return None
