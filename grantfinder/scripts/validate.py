"""Validate a GrantFinder run folder. Standard library only.

    python grantfinder/scripts/validate.py grantfinder/runs/<run> [--only profile|calls|shortlist|ideas]

Checks structure, types, enums, ISO dates and cross-references between files.
Exit code 0 = no errors (warnings may still be printed), 1 = errors.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
CALL_TYPES = {"fellowship", "project", "consortium", "prize", "travel", "seed", "infrastructure", "other"}
STATUSES = {"open", "upcoming", "recurring", "closed"}
REGIONS = {"NL", "EU", "INT"}
STAGES = {"pre-proposal", "full-proposal", "single", "intent", "rolling"}
ELIG = {"eligible", "borderline", "ineligible"}
TIERS = {"A", "B", "C", "low", "X"}
SUBSCORES = ["theme", "methods", "stage", "track_record", "value_for_effort", "feasibility"]
WEIGHTS = {"theme": 30, "methods": 20, "stage": 15, "track_record": 15, "value_for_effort": 10, "feasibility": 10}


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def err(self, where: str, msg: str) -> None:
        self.errors.append(f"ERROR   {where}: {msg}")

    def warn(self, where: str, msg: str) -> None:
        self.warnings.append(f"warning {where}: {msg}")


def _load(path: Path, r: Report):
    if not path.exists():
        r.err(path.name, "file missing")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        r.err(path.name, f"invalid JSON: {exc}")
        return None


def _is_date_or_unknown(v) -> bool:
    if v == "unknown":
        return True
    if not isinstance(v, str) or not DATE.match(v):
        return False
    try:
        dt.date.fromisoformat(v)
        return True
    except ValueError:
        return False


def check_profile(run: Path, r: Report) -> dict | None:
    p = _load(run / "profile.json", r)
    if p is None:
        return None
    w = "profile.json"
    for key in ("name", "career", "research", "track_record", "verify"):
        if key not in p:
            r.err(w, f"missing '{key}'")
    c = p.get("career", {})
    if not _is_date_or_unknown(c.get("phd_date", "unknown")):
        r.err(w, f"career.phd_date not ISO date or 'unknown': {c.get('phd_date')!r}")
    ysp = c.get("years_since_phd")
    if ysp != "unknown" and not isinstance(ysp, (int, float)):
        r.err(w, "career.years_since_phd must be a number or 'unknown'")
    res = p.get("research", {})
    for key in ("keywords_en", "keywords_nl", "methods", "application_domains"):
        if not isinstance(res.get(key), list) or not res.get(key):
            r.err(w, f"research.{key} must be a non-empty list")
    if len(res.get("keywords_en", []) or []) < 5:
        r.warn(w, "fewer than 5 keywords_en; scouts will search narrowly")
    if not isinstance(p.get("verify"), list):
        r.err(w, "verify must be a list")
    if not (run / "profile.md").exists():
        r.warn("profile.md", "missing (human-readable profile)")
    return p


def check_calls(run: Path, r: Report) -> dict | None:
    d = _load(run / "calls.json", r)
    if d is None:
        return None
    calls = d.get("calls")
    if not isinstance(calls, list):
        r.err("calls.json", "'calls' must be a list")
        return None
    ids = set()
    for i, c in enumerate(calls):
        w = f"calls.json[{c.get('id', i)}]"
        for key in ("id", "funder", "title", "url", "type", "status", "deadlines", "summary", "last_verified"):
            if key not in c:
                r.err(w, f"missing '{key}'")
        if c.get("id") in ids:
            r.err(w, "duplicate id")
        ids.add(c.get("id"))
        if c.get("type") not in CALL_TYPES:
            r.err(w, f"type {c.get('type')!r} not in {sorted(CALL_TYPES)}")
        if c.get("status") not in STATUSES:
            r.err(w, f"status {c.get('status')!r} not in {sorted(STATUSES)}")
        if c.get("region") is not None and c.get("region") not in REGIONS:
            r.err(w, f"region {c.get('region')!r} not in {sorted(REGIONS)}")
        if not str(c.get("url", "")).startswith("http"):
            r.err(w, "url must be an http(s) link")
        dls = c.get("deadlines", [])
        if not isinstance(dls, list) or not dls:
            r.err(w, "deadlines must be a non-empty list")
        for dl in dls if isinstance(dls, list) else []:
            if not _is_date_or_unknown(dl.get("date")):
                r.err(w, f"deadline date {dl.get('date')!r} not ISO or 'unknown'")
            if dl.get("stage") not in STAGES:
                r.warn(w, f"deadline stage {dl.get('stage')!r} not in {sorted(STAGES)}")
        b = c.get("budget") or {}
        for k in ("min", "max"):
            if b.get(k) is not None and not isinstance(b.get(k), (int, float)):
                r.err(w, f"budget.{k} must be a number or null")
        if not _is_date_or_unknown(c.get("last_verified", "unknown")) or c.get("last_verified") == "unknown":
            r.err(w, "last_verified must be an ISO date")
        if not c.get("source_quote"):
            r.warn(w, "no source_quote")
        if c.get("status") == "closed":
            r.warn(w, "closed call kept in calls (should be in dropped)")
    return d


def check_shortlist(run: Path, r: Report, calls: dict | None) -> dict | None:
    s = _load(run / "shortlist.json", r)
    if s is None:
        return None
    items = s.get("items")
    if not isinstance(items, list):
        r.err("shortlist.json", "'items' must be a list")
        return None
    call_ids = {c["id"] for c in (calls or {}).get("calls", []) if "id" in c}
    seen = set()
    for it in items:
        cid = it.get("call_id")
        w = f"shortlist.json[{cid}]"
        if calls is not None and cid not in call_ids:
            r.err(w, "call_id not found in calls.json")
        if cid in seen:
            r.err(w, "call listed twice")
        seen.add(cid)
        if it.get("eligibility") not in ELIG:
            r.err(w, f"eligibility {it.get('eligibility')!r} not in {sorted(ELIG)}")
        tier = it.get("tier")
        if tier not in TIERS:
            r.err(w, f"tier {tier!r} not in {sorted(TIERS)}")
        if tier == "X":
            if it.get("eligibility") != "ineligible":
                r.err(w, "tier X must be ineligible")
            continue
        if it.get("eligibility") == "ineligible":
            r.err(w, "ineligible call must have tier X")
        subs = it.get("subscores") or {}
        if any(not isinstance(subs.get(k), (int, float)) or not 0 <= subs.get(k) <= 10 for k in SUBSCORES):
            r.err(w, f"subscores must have numbers 0-10 for {SUBSCORES}")
        else:
            expected = round(sum(subs[k] * WEIGHTS[k] for k in SUBSCORES) / 10)
            if it.get("score") is None or abs(it["score"] - expected) > 1:
                r.err(w, f"score {it.get('score')} != weighted subscores ({expected})")
        if tier in ("A", "B", "C") and not it.get("why_fit"):
            r.err(w, "why_fit missing")
    if calls is not None:
        missing = call_ids - seen
        if missing:
            r.err("shortlist.json", f"{len(missing)} calls have no shortlist item: {sorted(missing)[:5]}...")
    return s


def check_ideas(run: Path, r: Report, shortlist: dict | None) -> None:
    folder = run / "ideas"
    files = sorted(folder.glob("*.json")) if folder.exists() else []
    for f in files:
        d = _load(f, r)
        if d is None:
            continue
        w = f"ideas/{f.name}"
        if d.get("call_id") != f.stem:
            r.err(w, "call_id does not match file name")
        ideas = d.get("ideas")
        if not isinstance(ideas, list) or not 1 <= len(ideas) <= 3:
            r.err(w, "ideas must be a list of 1-3 items")
            continue
        for i, idea in enumerate(ideas):
            for key in ("title", "pitch", "criteria_fit", "expertise_used", "first_steps"):
                if not idea.get(key):
                    r.err(w, f"idea {i + 1} missing '{key}'")
    if shortlist:
        have = {f.stem for f in files}
        want = {i["call_id"] for i in shortlist.get("items", []) if i.get("tier") in ("A", "B")}
        for cid in sorted(want - have):
            r.warn("ideas", f"no ideas file for tier A/B call {cid}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("run")
    ap.add_argument("--only", choices=["profile", "calls", "shortlist", "ideas"])
    args = ap.parse_args()
    run = Path(args.run)
    if not run.is_dir():
        print(f"run folder not found: {run}")
        return 1
    r = Report()
    only = args.only
    if only in (None, "profile"):
        check_profile(run, r)
    calls = check_calls(run, r) if only in (None, "calls", "shortlist") else None
    shortlist = check_shortlist(run, r, calls) if only in (None, "shortlist", "ideas") else None
    if only == "ideas" and shortlist is None:
        shortlist = _load(run / "shortlist.json", Report())
    if only in (None, "ideas"):
        check_ideas(run, r, shortlist)
    for line in r.warnings + r.errors:
        print(line)
    print(f"{'FAIL' if r.errors else 'OK'}: {len(r.errors)} errors, {len(r.warnings)} warnings")
    return 1 if r.errors else 0


if __name__ == "__main__":
    sys.exit(main())
