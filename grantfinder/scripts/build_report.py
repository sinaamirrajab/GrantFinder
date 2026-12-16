"""Build the interactive report for a GrantFinder run. Standard library only.

    python grantfinder/scripts/build_report.py grantfinder/runs/<run> [--out path/report.html]

Merges profile.json, calls.json, shortlist.json, ideas/*.json (and leads.json for
search gaps) into templates/report.html. Every value on the page comes from those files.
"""

from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates" / "report.html"


def _read(path: Path, default=None):
    if not path.exists():
        if default is not None:
            return default
        sys.exit(f"missing {path}; run validate.py first")
    return json.loads(path.read_text(encoding="utf-8"))


def _horizon(run: Path) -> int:
    cfg = run / "search-config.yaml"
    if cfg.exists():
        m = re.search(r"^horizon_months:\s*(\d+)", cfg.read_text(encoding="utf-8"), re.M)
        if m:
            return int(m.group(1))
    return 18


def build(run: Path) -> dict:
    profile = _read(run / "profile.json")
    calls = _read(run / "calls.json")
    shortlist = _read(run / "shortlist.json")
    leads = _read(run / "leads.json", default={})
    matches = {i["call_id"]: i for i in shortlist.get("items", [])}
    ideas = {}
    for f in sorted((run / "ideas").glob("*.json")) if (run / "ideas").exists() else []:
        d = json.loads(f.read_text(encoding="utf-8"))
        ideas[d.get("call_id", f.stem)] = d.get("ideas", [])

    merged = []
    for c in calls.get("calls", []):
        c = dict(c)
        c["match"] = matches.get(c["id"], {})
        c["ideas"] = ideas.get(c["id"], [])
        merged.append(c)

    career, research = profile.get("career", {}), profile.get("research", {})
    gaps = []
    for scout, note in (leads.get("scout_notes") or {}).items():
        if note:
            gaps.append(f"{scout} scout: {note}")
    if leads.get("overflow"):
        gaps.append(f"{len(leads['overflow'])} leads were not verified because of the max_calls_analysed limit.")

    counts = dict(shortlist.get("counts", {}))
    counts.setdefault("raw_leads", leads.get("raw_leads"))
    counts.setdefault("analysed", len(merged))

    return {
        "run": run.name,
        "generated": dt.date.today().isoformat(),
        "horizon_months": _horizon(run),
        "counts": counts,
        "profile": {
            "name": profile.get("name"),
            "current_position": career.get("current_position"),
            "current_institution": career.get("current_institution"),
            "years_since_phd": career.get("years_since_phd"),
            "career_stage": career.get("career_stage"),
            "summary": research.get("summary"),
            "keywords": research.get("keywords_en", []),
            "verify": profile.get("verify", []),
        },
        "gaps": gaps,
        "calls": merged,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run")
    ap.add_argument("--out")
    ap.add_argument("--note", help="banner text shown at the top, e.g. for sample data")
    args = ap.parse_args()
    run = Path(args.run)
    data = build(run)
    if args.note:
        data["note"] = args.note
    # Safe inside <script type="application/json">: no "</" sequences, no HTML comment openers.
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\u0021--")
    title = f"GrantFinder - {data['profile'].get('name') or 'report'}"
    page = TEMPLATE.read_text(encoding="utf-8")
    page = page.replace("__GF_TITLE__", html.escape(title)).replace("__GRANTFINDER_DATA__", blob)
    out = Path(args.out) if args.out else run / "report.html"
    out.write_text(page, encoding="utf-8")
    shortlisted = sum(1 for c in data["calls"] if c["match"].get("tier") in ("A", "B", "C"))
    print(f"wrote {out} ({len(data['calls'])} calls, {shortlisted} shortlisted)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
