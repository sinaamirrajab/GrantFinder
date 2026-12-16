"""Search the EU Funding & Tenders portal for open and forthcoming topics.

Uses the portal's public search API (the same one the portal's own web page calls).
Standard library only.

Usage:
    python grantfinder/scripts/eu_search.py "medical imaging" "artificial intelligence" [--out leads.jsonl] [--max 50]

Prints one JSON line per topic whose latest deadline is today or later, in the
raw-lead format of references/call-schema.md (section 1). Topics are de-duplicated
across keywords. Only the keywords are sent to the API; nothing about the applicant.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import urllib.parse
import urllib.request
import uuid

API = "https://api.tech.ec.europa.eu/search-api/prod/rest/search"
QUERY = {
    "bool": {
        "must": [
            {"terms": {"type": ["1", "2", "8"]}},  # calls for proposals / topics
            {"terms": {"status": ["31094501", "31094502"]}},  # forthcoming, open
        ]
    }
}
TOPIC_URL = "https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/topic-details/{}"


def _multipart(fields: dict[str, object]) -> tuple[bytes, str]:
    boundary = uuid.uuid4().hex
    parts = []
    for name, value in fields.items():
        parts.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{name}"; filename="{name}.json"\r\n'
            f"Content-Type: application/json\r\n\r\n{json.dumps(value)}\r\n"
        )
    parts.append(f"--{boundary}--\r\n")
    return "".join(parts).encode(), f"multipart/form-data; boundary={boundary}"


def _first(meta: dict, key: str, default: str = "") -> str:
    val = meta.get(key)
    if isinstance(val, list):
        return str(val[0]) if val else default
    return str(val) if val is not None else default


def search(keyword: str, max_results: int) -> list[dict]:
    params = urllib.parse.urlencode(
        {"apiKey": "SEDIA", "text": keyword, "pageSize": min(max_results, 100), "pageNumber": 1}
    )
    body, ctype = _multipart({"query": QUERY, "languages": ["en"]})
    req = urllib.request.Request(f"{API}?{params}", data=body, method="POST", headers={"Content-Type": ctype})
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.load(resp)
    return data.get("results", []) or []


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("keywords", nargs="+")
    ap.add_argument("--out", help="append JSONL lines to this file instead of stdout")
    ap.add_argument("--max", type=int, default=50, help="results per keyword (max 100)")
    args = ap.parse_args()

    today = dt.date.today().isoformat()
    seen: set[str] = set()
    lines: list[str] = []
    for kw in args.keywords:
        try:
            results = search(kw, args.max)
        except Exception as exc:  # network errors, API changes
            print(f"# keyword {kw!r} failed: {exc}", file=sys.stderr)
            continue
        for r in results:
            meta = r.get("metadata", {}) or {}
            ident = _first(meta, "identifier")
            if not ident or ident in seen:
                continue
            deadlines = sorted(d[:10] for d in (meta.get("deadlineDate") or []) if d)
            if deadlines and deadlines[-1] < today:
                continue  # stale topic still flagged open/forthcoming
            seen.add(ident)
            status = {"31094501": "forthcoming", "31094502": "open"}.get(_first(meta, "status"), "unknown")
            upcoming = [d for d in deadlines if d >= today]
            lead = {
                "title": f"{ident} - {_first(meta, 'title')}",
                "url": TOPIC_URL.format(ident.lower()),
                "funder_id": "ec-ftop",
                "funder": "European Commission",
                "scout": "eu",
                "deadline_hint": upcoming[0] if upcoming else "unknown",
                "type_hint": "consortium",
                "snippet": f"Status: {status}. Call: {_first(meta, 'callIdentifier')}. Deadlines: {', '.join(deadlines) or 'unknown'}. Matched keyword: {kw}."[:300],
                "relevance_hint": "medium",
                "found_via": "seed-url",
            }
            lines.append(json.dumps(lead, ensure_ascii=False))

    if args.out:
        with open(args.out, "a", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + ("\n" if lines else ""))
        print(f"{len(lines)} topics appended to {args.out}")
    else:
        print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
