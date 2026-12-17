"""Resolve each registry row to a live source. Writes data/companies.json + data/link_only.json.
Usage: python src/probe.py
"""
import concurrent.futures as cf, json, sys, importlib.util
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from providers import run
ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("reg", ROOT / "data" / "registry.py"); reg = importlib.util.module_from_spec(spec); spec.loader.exec_module(reg)
API = ["greenhouse", "ashby", "lever", "smartrecruiters", "workable", "recruitee", "greenhouseeu", "levereu"]

def count(src):
    try:
        n = 0
        for _ in run(src):
            n += 1
            if n >= 400: break
        return n
    except Exception:
        return 0

def probe(row):
    name, sector, home, slugs, wd, careers = (row.split("|") + [""] * 6)[:6]
    tries = [s if ":" in s else f"{p}:{s}" for s in filter(None, slugs.split(",")) for p in ([None] if ":" in s else API)]
    for spec_ in filter(None, wd.split(";")):
        tenant, site = spec_.split(":")
        tries += [f"workday:{tenant}/wd{n}/{site}" for n in (1, 3, 5, 12, 103, 10)]
    best = max(((count(t), t) for t in tries), default=(0, None))
    return dict(name=name, sector=sector, home=home, careers=careers), best

rows = [r for r in reg.R.strip().splitlines() if r.strip()]
live, link = [], []
with cf.ThreadPoolExecutor(32) as ex:
    for c, (n, src) in ex.map(probe, rows):
        if n:
            live.append({**c, "source": src}); print(f"OK {c['name']:26} {src:45} {n}")
        else:
            link.append(c); print(f"-- {c['name']}")
(ROOT / "data/companies.json").write_text(json.dumps(sorted(live, key=lambda x: x["name"]), indent=1))
(ROOT / "data/link_only.json").write_text(json.dumps(sorted(link, key=lambda x: x["name"]), indent=1))
print(len(live), "live,", len(link), "link-only")
