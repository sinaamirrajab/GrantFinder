---
name: gf-scout-nwo
description: "GrantFinder agent 2a - scouts Dutch national research agencies (NWO incl. Talent Programme Veni/Vidi/Vici, Open Competition, NWA, KIC, TTW/AES, compute time; ZonMw; KNAW; eScience Center; Health~Holland; AiNed) for open, forthcoming and recurring calls and writes raw leads. Use when the grantfinder orchestrator dispatches the NWO scout or the user asks 'which NWO / ZonMw calls are open'."
---

# gf-scout-nwo: Dutch national agencies scout

Follow `grantfinder/references/scout-procedure.md` exactly. Your scout name is `nwo`, and you cover every funder in `funders.yaml` with `scout: nwo`.

## Funder-specific tactics

- **NWO calls page** (`nwo.nl/en/calls`). It lists open calls and has a filter for forthcoming ones. Also open `nwo.nl/en/calls?status=forthcoming`, or use a web search to find the forthcoming list. Each NWO call page has a "Deadline" box and a "Call for proposals" PDF link. Put both in the snippet.
- **NWO Talent Programme.** Veni, Vidi and Vici run every year. When this year's round is closed, record the next round with `type_hint: fellowship` and the expected opening month in the snippet. The scheme is always relevant to an academic, so never mark it low relevance on keywords alone.
- **NWO Open Competition.** ENW-XS has short, frequent rounds, so look for the current round's deadline. ENW-M, SSH and AES Open Technology run as continuous or fixed rounds.
- **NWA.** NWA-ORC consortium rounds and the thematic NWA calls are announced on separate pages.
- **ZonMw.** The English funding page often lags behind the Dutch subsidies page, `zonmw.nl/nl/subsidies`. Check both. ZonMw calls are titled by programme. Search the Dutch page with `keywords_nl` too.
- **KNAW.** Prizes and small funds, for example travel grants from KNAW funds, usually run on yearly cycles.
- **Health~Holland.** The PPP allowance is continuous and topical calls are separate. Note that a private partner is required.
- **AiNed.** It funds AI fellowships and projects, often via NWO.

Your output goes to `runs/<run>/raw/nwo.jsonl`.
