# Matching and scoring rubric

`gf-matcher` applies two stages to every record in `calls.json`, and only reads `profile.json` and `calls.json`.

## Stage 1: eligibility gate

Each call gets one of three verdicts.

| Verdict | Meaning |
|---|---|
| `eligible` | Every hard rule in the call is met by facts in the profile. |
| `borderline` | A rule depends on a profile value that is `unknown`, sits within 3 months of a limit, or needs an extension (care leave, clinical training). Say exactly which rule and what would settle it. |
| `ineligible` | A hard rule is clearly not met. Name the rule and quote it. |

Hard rules to check, in this order:

1. **Deadline.** The next relevant deadline is after today. For a `recurring` call, check that the next round is within `horizon_months`. A deadline under 21 days away for a call that needs a full proposal is `borderline`, with the reason "very tight".
2. **Years since PhD at the deadline.** Compute it at the deadline, not today, and apply the call's own extension rules to the profile's `career_breaks`.
3. **Nationality and mobility.** Apply MSCA-style mobility rules to `residence_history`.
4. **Host.** The applicant's current or planned host must be of the required type.
5. **Career stage and position.** For example, the call may require a tenured position or forbid a permanent one.
6. **Consortium.** A required consortium is not a reason to rule a call ineligible. Record it as a risk.
7. **Type and region.** The call's type and region must be in `search-config.yaml`. If not, drop it silently and do not list it as ineligible.

## Stage 2: fit score (0-100), for eligible and borderline calls only

| Criterion | Weight | 100% means |
|---|---|---|
| `theme` | 30 | The call's themes or mission match the profile's domains directly. An open call scores this on how well the applicant's agenda would fare in an open field. |
| `methods` | 20 | The applicant's core methods are what the call wants to fund. |
| `stage` | 15 | The scheme is aimed squarely at the applicant's career stage, not at the edge of it. |
| `track_record` | 15 | Publications, grants and leadership meet or exceed what successful applicants to this scheme typically show. Be honest: an ERC StG with no first-author paper in a top venue scores low. |
| `value_for_effort` | 10 | The budget and career value justify the effort the application takes. A 2-page form for EUR 50k scores high; a 70-page consortium bid for a small share scores low. |
| `feasibility` | 10 | There is enough time before the deadline, and required partners or co-funding are realistic given the profile's network. |

Score each criterion from 0 to 10. `score = round(sum(subscore * weight) / 10)`. Show the subscores in the output, never only the total.

### Tiers

| Tier | Rule | Meaning in the report |
|---|---|---|
| A | score >= 75 and eligible | Apply: strong fit. |
| B | 60-74, or a score >= 75 that is borderline | Worth a serious look. |
| C | `min_score` (default 45) to 59 | A long shot or an opportunistic option. |
| low | below `min_score` | Listed collapsed, not scored in detail. |
| X | ineligible | Listed collapsed, with the reason. |

## Writing `why_fit` and `risks`

- **`why_fit`.** Write 2-4 sentences. Every claim pairs something from the profile with something from the call, for example: "Your work on synthetic cardiac MRI (profile: methods) matches the call's priority on 'AI-supported diagnostics' (call: themes)."
- **`evidence`.** List 2-4 pairs of `{ "profile": "...", "call": "..." }` with short quotes or field values.
- **`risks`.** Give concrete gaps, for example "No industry partner yet; the call requires 30% private co-funding" or "Deadline in 4 weeks". Do not include generic advice.

## Output: `runs/<run>/shortlist.json`

```json
{
  "generated": "YYYY-MM-DD",
  "today": "YYYY-MM-DD",
  "counts": {"raw_leads": 0, "analysed": 0, "eligible": 0, "borderline": 0, "ineligible": 0, "shortlisted": 0},
  "items": [
    {
      "call_id": "nwo-veni-2026",
      "eligibility": "eligible | borderline | ineligible",
      "eligibility_notes": ["rule -> verdict, with the profile value used"],
      "subscores": {"theme": 0, "methods": 0, "stage": 0, "track_record": 0, "value_for_effort": 0, "feasibility": 0},
      "score": 0,
      "tier": "A | B | C | low | X",
      "why_fit": "string",
      "evidence": [{"profile": "", "call": ""}],
      "risks": [""],
      "action": "e.g. 'Contact grant office by 2026-07-01; pre-proposal due 2026-08-27'"
    }
  ]
}
```

Every call in `calls.json` gets exactly one item. Calls with tier `X` have `subscores` and `score` set to `null`, and `why_fit` set to an empty string. Calls with tier `low` keep their score but need only one sentence in `why_fit`.
