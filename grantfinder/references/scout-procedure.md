# Shared scout procedure

The four scout skills follow this procedure. Each one adds its own funder list and search tactics.

## Inputs

- `runs/<run>/profile.json`. Use only `research.*` and `career.career_stage`, for search terms and to judge relevance. Do not judge eligibility.
- `grantfinder/references/funders.yaml`. Each scout uses only the entries whose `scout:` matches its own name.
- `runs/<run>/search-config.yaml`, for regions, types, the horizon and `exclude_funders`.

## Job

Find every call that **could** matter: calls that are open now, announced as forthcoming, or recurring with a next round within the horizon. You are the recall stage, so cast a wide net. The analyst and matcher deal with precision later.

## Procedure

1. **Visit each seed URL** for your funders with WebFetch. Ask it for "the list of open, forthcoming and recurring funding calls on this page with title, URL, deadline and one-line description". Follow pagination, and follow links named "calls", "subsidies", "financiering", "funding opportunities", "open calls" or "subsidieoproepen".
2. **Fall back to search** when a seed URL fails (an error, a 404, an empty JavaScript shell, or a page with no call list). Use WebSearch for `<funder name> call for proposals <current year>` and `<funder name> subsidieoproep <current year>`, then retry with the best result. Record the replacement URL in your notes.
3. **Run profile-driven searches** within your funders. Use the top 8 `keywords_en` and, for Dutch funders, the top 8 `keywords_nl`, for example `site:zonmw.nl <keyword> subsidie`.
4. **Write one JSONL line per lead** in the raw format in `call-schema.md`, section 1. Do this even for leads you think are a poor fit. Mark those `relevance_hint: low`.
5. **Skip** news items, closed calls with no next round, results announcements, and pages for grants that have already been awarded.
6. **Stop** once each of your funders has been covered, or after about 40 web requests. Prefer covering every funder over going deep on one.
7. **End the file** with the `{"_scout_notes": "..."}` line. List every seed URL that failed, with its replacement, any funder you could not cover, and any login walls.

## Output

Write `runs/<run>/raw/<scout-name>.jsonl`. Reply to the caller in 5 lines or fewer: the number of leads, the number of funders covered and not covered, and any broken seed URLs.

## Never

- Write `calls.json`, scores or eligibility verdicts.
- Fill in a deadline you did not see. Use `deadline_hint: "unknown"` instead.
- Submit forms, create accounts or log in anywhere.
