"""Deterministic plumbing between GrantFinder agents. Standard library only.

    python grantfinder/scripts/pipeline.py init                    -> create grantfinder/runs/<today>[-N]/, print its path
    python grantfinder/scripts/pipeline.py dedupe <run> [--batch 15] [--max 80]
                                                                   -> raw/*.jsonl -> leads.json + analyst batches
    python grantfinder/scripts/pipeline.py merge-calls <run>       -> calls/batch-*.json -> calls.json
    python grantfinder/scripts/pipeline.py ideas-todo <run>        -> list call records (JSON) needing ideas (tier A/B)
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # grantfinder/
RUNS = ROOT / "runs"
RELEVANCE = {"high": 0, "medium": 1, "low": 2}


def _norm_url(url: str) -> str:
    url = (url or "").strip().lower()
    url = re.sub(r"^https?://(www\.)?", "", url)
    url = re.sub(r"[?#].*$", "", url)
    return url.rstrip("/")


def _norm_title(title: str) -> str:
    t = re.sub(r"[^a-z0-9 ]", " ", (title or "").lower())
    return re.sub(r"\s+", " ", t).strip()


def cmd_init(_: argparse.Namespace) -> int:
    today = dt.date.today().isoformat()
    run = RUNS / today
    n = 2
    while run.exists():
        run = RUNS / f"{today}-{n}"
        n += 1
    (run / "raw").mkdir(parents=True)
    (run / "calls").mkdir()
    (run / "ideas").mkdir()
    shutil.copy(ROOT / "references" / "search-config.yaml", run / "search-config.yaml")
    print(run.relative_to(ROOT.parent).as_posix())
    return 0


def cmd_dedupe(args: argparse.Namespace) -> int:
    run = Path(args.run)
    leads: list[dict] = []
    notes: dict[str, str] = {}
    for f in sorted((run / "raw").glob("*.jsonl")):
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                print(f"warning: {f.name}:{i} is not valid JSON, skipped", file=sys.stderr)
                continue
            if "_scout_notes" in obj:
                notes[f.stem] = obj["_scout_notes"]
                continue
            obj.setdefault("scout", f.stem)
            leads.append(obj)

    merged: dict[str, dict] = {}
    by_title: dict[str, str] = {}
    for lead in leads:
        key = _norm_url(lead.get("url", "")) or _norm_title(lead.get("title", ""))
        tkey = _norm_title(lead.get("title", "")) + "|" + str(lead.get("funder", "")).lower()
        key = by_title.get(tkey, key)
        if key in merged:
            m = merged[key]
            m["found_by"] = sorted(set(m["found_by"]) | {lead.get("scout", "?")})
            if RELEVANCE.get(lead.get("relevance_hint"), 1) < RELEVANCE.get(m.get("relevance_hint"), 1):
                m["relevance_hint"] = lead["relevance_hint"]
            if m.get("deadline_hint", "unknown") == "unknown" and lead.get("deadline_hint", "unknown") != "unknown":
                m["deadline_hint"] = lead["deadline_hint"]
        else:
            lead = dict(lead)
            lead["found_by"] = [lead.get("scout", "?")]
            merged[key] = lead
            by_title[tkey] = key

    ordered = sorted(
        merged.values(),
        key=lambda l: (len(l["found_by"]) * -1, RELEVANCE.get(l.get("relevance_hint"), 1), l.get("deadline_hint") or "9999"),
    )
    queued, overflow = ordered[: args.max], ordered[args.max :]
    batches = [queued[i : i + args.batch] for i in range(0, len(queued), args.batch)]
    (run / "calls").mkdir(exist_ok=True)
    for i, b in enumerate(batches, 1):
        (run / "calls" / f"leads-{i}.json").write_text(json.dumps(b, indent=2, ensure_ascii=False), encoding="utf-8")
    summary = {
        "raw_leads": len(leads),
        "unique_leads": len(merged),
        "queued": len(queued),
        "overflow": [{"title": l.get("title"), "url": l.get("url")} for l in overflow],
        "batches": [f"calls/leads-{i}.json" for i in range(1, len(batches) + 1)],
        "scout_notes": notes,
    }
    (run / "leads.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "overflow"} | {"overflow": len(overflow)}, indent=2))
    return 0


def cmd_merge_calls(args: argparse.Namespace) -> int:
    run = Path(args.run)
    calls: dict[str, dict] = {}
    dropped: list[dict] = []
    for f in sorted((run / "calls").glob("batch-*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        for c in data.get("calls", []):
            cid = c.get("id")
            if not cid:
                continue
            if cid in calls:  # same call found in two batches: keep the one with fewer unverified fields
                if len(c.get("unverified_fields", [])) < len(calls[cid].get("unverified_fields", [])):
                    calls[cid] = c
                dropped.append({"title": c.get("title"), "url": c.get("url"), "reason": f"duplicate of {cid}"})
            else:
                calls[cid] = c
        dropped.extend(data.get("dropped", []))
    out = {"generated": dt.date.today().isoformat(), "calls": list(calls.values()), "dropped": dropped}
    (run / "calls.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"calls.json: {len(calls)} calls, {len(dropped)} dropped")
    return 0


def cmd_ideas_todo(args: argparse.Namespace) -> int:
    run = Path(args.run)
    calls = {c["id"]: c for c in json.loads((run / "calls.json").read_text(encoding="utf-8"))["calls"]}
    shortlist = json.loads((run / "shortlist.json").read_text(encoding="utf-8"))
    todo = [calls[i["call_id"]] for i in shortlist["items"] if i.get("tier") in ("A", "B") and i["call_id"] in calls]
    print(json.dumps([{"id": c["id"], "title": c["title"]} for c in todo], indent=2, ensure_ascii=False))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init").set_defaults(fn=cmd_init)
    p = sub.add_parser("dedupe")
    p.add_argument("run")
    p.add_argument("--batch", type=int, default=15)
    p.add_argument("--max", type=int, default=80)
    p.set_defaults(fn=cmd_dedupe)
    p = sub.add_parser("merge-calls")
    p.add_argument("run")
    p.set_defaults(fn=cmd_merge_calls)
    p = sub.add_parser("ideas-todo")
    p.add_argument("run")
    p.set_defaults(fn=cmd_ideas_todo)
    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    sys.exit(main())
