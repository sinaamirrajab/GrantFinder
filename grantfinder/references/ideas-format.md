# Proposal ideas format

`gf-ideas` runs once per call in tiers A and B, as a separate subagent each time. It writes `runs/<run>/ideas/<call_id>.json`.

## Inputs (and nothing else)

- `runs/<run>/profile.json`
- The single record for this call, taken from `calls.json`. The orchestrator passes it in the prompt, so the agent never opens the full file.
- The call page and call PDF, which it may fetch again to read the assessment criteria and themes in full.

The agent must not read other `ideas/*.json` files, `shortlist.json`, or the CV.

## Rules

- **1-3 ideas.** Write fewer when the call is narrow. Each idea must be different in kind, for example a different application, method angle or partner type, not three rewordings of one idea.
- **Grounded in the profile.** Every idea builds on at least two items from `research.methods`, `research.application_domains` or `research.future_directions`, and names them in `expertise_used`.
- **Written to the call.** `criteria_fit` maps the idea to the call's own assessment criteria or themes, by name.
- **Honest about gaps.** If an idea needs expertise or partners the profile lacks, say so in `gaps`.
- **No invented collaborators.** In `partners`, name only types of partner (such as "a cardiology department with a CMR biobank"), or organisations that already appear in `profile.network`.

## Schema

```json
{
  "call_id": "nwo-veni-2026",
  "generated": "YYYY-MM-DD",
  "ideas": [
    {
      "title": "Working title, max 12 words",
      "pitch": "Two sentences: the problem and gap, then what you will do and what changes if it works.",
      "criteria_fit": [{"criterion": "Innovative character", "how": "one sentence"}],
      "expertise_used": ["profile items this builds on"],
      "partners": ["partner types or existing network entries"],
      "gaps": ["what is missing to make this competitive"],
      "first_steps": ["3-5 concrete next actions with rough dates before the deadline"]
    }
  ]
}
```
