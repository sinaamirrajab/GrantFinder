---
name: gf-scout-open
description: "GrantFinder agent 2d - open-web scout that searches beyond the curated funder registry for calls matching the applicant's profile: niche foundations, society prizes and young-investigator awards, travel and conference grants, industry research programmes, philanthropic and international calls open to NL hosts. Use when the grantfinder orchestrator dispatches the open scout or the user asks to 'find grants I might be missing'."
---

# gf-scout-open: open-web scout

Follow `grantfinder/references/scout-procedure.md`, with one difference. You do not visit the seed URLs. Your job is to find what the registry does **not** cover. Your scout name is `open`.

## Procedure

1. **Load the registry.** Read `funders.yaml` and keep the list of funder names, so you can skip what the other scouts already cover.
2. **Build about 25 queries** from the profile, combining a profile term with a funding word and the current or next year:
   - **Domain × instrument:** `"<application_domain>" research grant <year> Netherlands`, `"<method>" fellowship <year> call for proposals`
   - **Prizes and awards:** `"<discipline>" young investigator award <year>`, `"<discipline>" society prize early career <year>`. Professional societies are a good source, for example the society behind the applicant's main conferences in `top_publications.venue`.
   - **Travel and exchange:** `"<discipline>" travel grant <year>`, `research visit grant early career <year> Europe`
   - **Industry:** `"<method>" academic research program <year> call`, for example industry research awards and compute grants.
   - **Dutch niche funds:** `"<keyword_nl>" fonds onderzoek subsidie <year>`
   - **Philanthropy:** `"<application_domain>" foundation call for proposals <year> international`
3. **Keep leads** that are not in the registry, are still accepting applications or will reopen within the horizon, and could plausibly accept a researcher hosted in the Netherlands.
4. **Tag each lead.** Set `found_via: web-search`, and set `funder_id` to `new:<slug>` so the analyst knows the funder is not in the registry.
5. **Suggest registry additions.** In `_scout_notes`, list up to 10 funders that look recurring and worth adding to `funders.yaml`, with name, URL and type.

Your output goes to `runs/<run>/raw/open.jsonl`.
