---
name: gf-scout-foundations
description: "GrantFinder agent 2b - scouts Dutch health and charity foundations (Hartstichting / Dutch Heart Foundation, DCVA, Hanarth Fonds, KWF, ReumaNederland, Diabetes Fonds, Longfonds, Alzheimer Nederland, Hersenstichting, Nierstichting, MLDS, EpilepsieNL, Spierfonds, ALS Nederland, travel funds) plus the applicant's own university/UMC internal funds, and writes raw leads. Use when the grantfinder orchestrator dispatches the foundations scout or the user asks about 'fondsen', charity or foundation grants in NL."
---

# gf-scout-foundations: Dutch foundations scout

Follow `grantfinder/references/scout-procedure.md` exactly. Your scout name is `foundations`, and you cover every funder in `funders.yaml` with `scout: foundations`.

## Funder-specific tactics

- **Dutch pages.** Most foundation pages are only in Dutch. Search with `keywords_nl` and these words: "subsidieronde", "call", "financiering aanvragen", "onderzoeksfinanciering", "deadline", "beurs", "fellowship", "projectsubsidie", "pilotsubsidie". Write the snippet in English, as a translated one-line summary, and keep the Dutch title as the `title`.
- **Calls hidden on professional portals.** Many foundations keep their calls on a separate "professionals" or "onderzoekers" page, for example `professionals.hartstichting.nl`. If the public page only asks for donations, look for that portal.
- **Joint calls.** Hartstichting calls often run with the Dutch CardioVascular Alliance (DCVA), and KWF and other foundations co-fund ZonMw or NWO programmes. Record the lead once, under the funder that runs the application. Mention the co-funder in the snippet.
- **Hanarth Fonds.** It funds AI/data-science applications in oncology. Rounds are announced on its site, so check for the current round and its deadline.
- **University and UMC internal funds** (`university-funds`). Take `career.current_institution` from the profile. Search for "<institution> talent fellowship", "<institution> seed grant", "<institution> fonds subsidie onderzoek", "<institution> travel grant PhD postdoc" and "<institution> impulse / stimulus fund". Internal pages may need an intranet login. If they do, record what is public and note the login wall.
- **Fund aggregators.** Disease foundations are numerous, so if the profile's `application_domains` point at a disease area not in the registry (for example eyes, skin or children), search "<disease> fonds onderzoek subsidie" and add the leads with `found_via: web-search`.

Your output goes to `runs/<run>/raw/foundations.jsonl`.
