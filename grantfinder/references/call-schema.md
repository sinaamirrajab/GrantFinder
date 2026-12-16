# Call formats

There are two formats. Scouts write the raw lines, and the analyst writes the verified records.

## 1. Raw scout output: `runs/<run>/raw/<scout>.jsonl`

Each line is one JSON object. A line is a lead, not a fact.

```json
{"title": "Veni 2026", "url": "https://...", "funder_id": "nwo-talent", "funder": "NWO", "scout": "nwo",
 "deadline_hint": "2026-08-27 | unknown", "type_hint": "fellowship", "snippet": "max 300 chars copied from the page",
 "relevance_hint": "high | medium | low", "found_via": "seed-url | web-search | linked-page"}
```

- `relevance_hint` is a rough keyword overlap with the profile and is only used to order the analyst's queue. Scouts never drop a call for low relevance.
- Each scout ends its file with one `{"_scout_notes": "..."}` line. It lists broken seed URLs, working replacements, and pages that could not be read.

## 2. Verified records: `runs/<run>/calls.json`

```json
{
  "generated": "YYYY-MM-DD",
  "calls": [
    {
      "id": "nwo-veni-2026",
      "funder_id": "nwo-talent",
      "funder": "NWO",
      "region": "NL | EU | INT",
      "programme": "NWO Talent Programme",
      "title": "Veni 2026 (Science domain)",
      "url": "https://... (the call page itself, not a news item)",
      "call_pdf": "https://... | unknown",
      "type": "fellowship | project | consortium | prize | travel | seed | infrastructure | other",
      "status": "open | upcoming | recurring | closed",
      "deadlines": [
        {"stage": "pre-proposal | full-proposal | single | intent | rolling", "date": "YYYY-MM-DD | unknown", "time": "14:00 CET | unknown"}
      ],
      "next_round_expected": "YYYY-MM | unknown  (only for status=recurring)",
      "budget": {"min": 0, "max": 320000, "currency": "EUR", "per": "project | year | person", "note": "string"},
      "duration_months": {"min": 0, "max": 36},
      "success_rate": "e.g. '16% (2024 round)' | unknown",
      "eligibility": {
        "years_since_phd": {"min": 0, "max": 3, "extensions": "e.g. +18 months per childbirth"},
        "nationality": "any | EU | Dutch | other text",
        "mobility_rule": "string | none | unknown",
        "host": "Dutch university / UMC | EU institution | any | other text",
        "career_stage": "string | unknown",
        "consortium": {"required": false, "min_partners": 0, "composition": "string"},
        "other": ["e.g. 'must hold a tenure-track position'", "'max one application per round'"]
      },
      "requirements": ["application parts and limits, e.g. 'Pre-proposal: research idea max 500 words'"],
      "assessment_criteria": ["the criteria as the call states them, with weights if given"],
      "themes": ["topics the call names or prioritises; empty for open calls"],
      "cofunding": "none | required: <rule> | unknown",
      "summary": "3-4 neutral sentences: who it is for, what it funds, what makes it distinct",
      "source_quote": "one short verbatim sentence from the call page supporting the deadline or eligibility",
      "last_verified": "YYYY-MM-DD",
      "found_by": ["nwo", "open"],
      "unverified_fields": ["budget.max"]
    }
  ],
  "dropped": [{"title": "", "url": "", "reason": "closed with no next round | duplicate of <id> | not a funding call | page unreachable"}]
}
```

### Rules for the analyst

- Every value must be read on the call page or in the call PDF. If a value comes from elsewhere, for example a news post, give it, add the field path to `unverified_fields`, and name the source in `summary`.
- A value that cannot be found is `"unknown"`, or `null` for numbers. Never estimate.
- `id` is a lowercase slug, `<funder_id>-<short-title>-<year>`, and it is unique.
- Amounts are numbers in the stated currency, with no thousands separators.
- When a funder publishes the same scheme per domain (for example Veni Science and Veni SSH), make one record and note the differences in `eligibility.other`. Make separate records only when deadlines or budgets differ.
