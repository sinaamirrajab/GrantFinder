# 🔎 GrantFinder

![GrantFinder agents](docs/agents-diagram.svg)

![GrantFinder demo: CV in, agents search, interactive report out](docs/GrantFinder.gif)

**A team of AI agents that reads your CV, combs Dutch and European funders, and hands you a ranked, interactive report of the grants you can actually apply for.**

GrantFinder is a [Claude Code](https://claude.com/claude-code) skills toolkit. You give it your CV. Agents then search the funders: NWO and ZonMw, Dutch health foundations such as the Dutch Heart Foundation, KWF and Hanarth Fonds, EU programmes (Horizon Europe, ERC, MSCA, EIC, IHI), and the open web for prizes, travel grants and niche funds. Every call they find is checked on its own page, tested against your eligibility, scored for fit, and given proposal ideas built from your expertise. The result is one self-contained HTML page.

## 🧠 Why this exists

Funding information in the Netherlands is scattered: national agencies, dozens of disease foundations (often Dutch-only), university funds, EU portals and international schemes each run their own calendar. Most researchers find calls by chance, too late, or after reading pages of eligibility text only to discover the call is out of reach.

GrantFinder splits the problem the way a good grant office would:

- **Recall.** Find everything that could matter.
- **Facts.** Read the actual call text.
- **Judgement.** Decide whether this researcher is eligible and how strong the fit is.
- **Ideas.** Suggest what this person could propose.

Each job is done by a different agent that sees only what it needs.

## 🔄 The pipeline

```
/grantfinder
🧬  gf-profile            CV ➜ profile.json        (you check it once ✅)
🎣  gf-scout-* ×4         parallel search           ➜ raw leads
🧹  pipeline.py dedupe    merge duplicates, batch
🧾  gf-analyst ×N         parallel verification     ➜ calls.json
⚖️  gf-matcher            eligibility + fit score   ➜ shortlist.json
💡  gf-ideas ×N           one agent per A/B call    ➜ ideas/<call>.json
📊  gf-report             build + publish           ➜ report.html + private artifact
```

Each step writes to `grantfinder/runs/<date>/`, so any step can be re-run alone. For example, "re-score the calls" or "rebuild the report" reuse an existing run.

## 👥 Meet the agents

| Skill | Role | Sees | Never sees |
|---|---|---|---|
| 🎼 `grantfinder` | Orchestrator: dispatches the agents, runs the scripts, reports back | run folder | - |
| 🧬 `gf-profile` | Reads your CV and builds a structured profile, flagging what it cannot verify | CV, notes | - |
| 🏛️ `gf-scout-nwo` | NWO (Veni/Vidi/Vici, Open Competition, NWA, KIC), ZonMw, KNAW, eScience Center, Health~Holland, AiNed | profile keywords, registry | eligibility |
| ❤️ `gf-scout-foundations` | Hartstichting, DCVA, Hanarth, KWF, ReumaNederland, Diabetes Fonds, Longfonds, Alzheimer NL, other health funds, your university's own funds | profile keywords, registry | eligibility |
| 🌍 `gf-scout-eu` | EU Funding & Tenders portal (via its search API), ERC, MSCA, EIC, IHI, EIT Health, ERA4Health, EP PerMed, COST, EuroHPC, EMBO, HFSP | profile keywords, registry | eligibility |
| 🕵️ `gf-scout-open` | Open-web search for what the registry misses: society prizes, travel grants, niche foundations, industry programmes | profile keywords | eligibility |
| 🧾 `gf-analyst` | Opens each call page and PDF, then records deadlines, budget, eligibility rules, documents, criteria and a source quote | one batch of leads | your profile |
| ⚖️ `gf-matcher` | Hard eligibility gate (years since PhD at the deadline, mobility, host), weighted fit score, tiers A/B/C, evidence and risks | profile, verified calls | the web |
| 💡 `gf-ideas` | 1-3 distinct proposal ideas for one call, mapped to its criteria and your expertise | profile, one call | other calls' ideas |
| 📊 `gf-report` | Validates the data, builds the HTML, checks it renders, and publishes a private Claude artifact | run folder | - |

## 📊 The report

The report is one HTML file with no dependencies. It opens offline and also works as a private claude.ai artifact.

- 📈 A headline finding, key counts, and a **deadline-against-fit timeline**. Click a dot to jump to its call.
- 🔍 **Search, filters and sorting.** Filter by region, type, tier, deadline window or budget. Sort by fit, deadline or budget.
- 🗂️ **A card per call.** Each card shows the fit score, eligibility verdict, deadline countdown and budget. Expanding it shows:
  - "why it fits you", with evidence from both your profile and the call
  - a fit breakdown, risks and the next step
  - eligibility rules and your eligibility check
  - what to submit and the assessment criteria
  - proposal ideas
  - links to the call page and PDF, and the date the facts were verified
- ⭐ **Star** the calls you want to pursue, then **export** the list as CSV or as a calendar of deadlines (`.ics`).
- 🙈 Collapsed sections list the low-fit and ineligible calls, with reasons, so nothing silently disappears.

See [`example/sample-run/report.html`](example/sample-run/report.html) for a fictional researcher with illustrative data. Download it and open it in a browser.

## 🚀 Getting started

1. 🛠️ **Install [Claude Code](https://claude.com/claude-code)**, clone this repo, and run `claude` inside it. Python 3.9+ is needed for the helper scripts (standard library only, nothing to install).
2. 📄 **Add your CV.** Put it as a PDF in `grantfinder/input/`. Optionally add `grantfinder/input/notes.md` with facts that are not in your CV: nationality or residence, career breaks, planned host, funders to skip. Everything in that folder except its README is gitignored.
3. 🎛️ **Set the scope (optional).** Edit `grantfinder/references/search-config.yaml`: horizon, regions, call types, a free-text focus, and the number of calls to verify.
4. ▶️ **Run it:**
   ```
   /grantfinder
   ```
   It pauses once after reading your CV so you can correct the profile. Then it searches, verifies, scores, writes ideas and publishes the report. You can also ask for parts on their own, such as "only search EU calls", "re-score the calls", or "add ideas for erc-stg-2027".
5. 📊 **Open the report.** It is at `grantfinder/runs/<date>/report.html`, or follow the private artifact link Claude gives you.

> ⏳ A full run takes a while and makes many web requests. Each scout is capped at about 40 requests, and the analysts verify at most `max_calls_analysed` calls (80 by default).

## 🏗️ How it's put together

```
.claude/skills/
  grantfinder/            🎼 orchestrator
  gf-profile/             🧬 CV ➜ profile
  gf-scout-nwo/           🏛️ NWO · ZonMw · KNAW · TKI
  gf-scout-foundations/   ❤️ Dutch health & charity funds
  gf-scout-eu/            🌍 EU programmes + international
  gf-scout-open/          🕵️ open web
  gf-analyst/             🧾 verify each call
  gf-matcher/             ⚖️ eligibility & fit
  gf-ideas/               💡 proposal ideas
  gf-report/              📊 build & publish
grantfinder/
  input/                  🔒 your CV (gitignored)
  references/
    funders.yaml          📇 seed registry of ~45 funders: add your own
    search-config.yaml    🎛️ scope, horizon, thresholds
    profile-format.md     call-schema.md   scoring-rubric.md   ideas-format.md   scout-procedure.md
  scripts/
    pipeline.py           🧹 init run · dedupe leads into batches · merge calls · list calls needing ideas
    eu_search.py          🌐 EU Funding & Tenders search API → raw leads
    validate.py           ✅ schema and cross-file checks (scores must match subscores, etc.)
    build_report.py       🏗️ run folder → report.html
  templates/report.html   🎨 the report (plain HTML/CSS/JS)
  runs/<date>/            📁 one folder per run (gitignored)
example/                  🧪 fictional CV and a sample run
```

## 🎛️ Design rules

1. 🧾 **No invented facts.** Every deadline, budget and eligibility rule comes from the funder's own page, with a source quote and a `last_verified` date. Anything that could not be confirmed is shown in orange on the report, never guessed.
2. 🎣 **Recall and precision are separate jobs.** Scouts cast a wide net and never judge fit. The matcher judges, and never searches. Analysts verify calls without seeing your profile, so that reading the call stays neutral.
3. ⏳ **Eligibility is computed at the deadline, not today.** It uses each funder's own extension rules for care leave, and an unknown fact makes a call "borderline", never "eligible".
4. 💡 **One ideas agent per call.** No agent sees another call's ideas, so you do not get the same idea recycled across ten calls.
5. 🔒 **Your CV stays local.** `input/` and `runs/` are gitignored. Scouts send only research keywords to search engines and the EU API, never your name. The published report is a private artifact until you choose to share it.

## ⚠️ Before you trust any of this

- 📜 Always check the **official call text** before you apply. Funders change rules between rounds, and web pages lag behind the PDFs.
- 🎯 Fit scores are a reading aid, not a prediction of success.
- 🔗 The funder registry is a starting point, and URLs change. Scouts fall back to web search and report broken links in the run's notes, so you can update `funders.yaml`.
- 🏷️ Not affiliated with NWO, ZonMw, the European Commission or any funder named here.

## 📄 License

Copyright 2026 Sina Amirrajab. Licensed under the [Apache License, Version 2.0](LICENSE).

---

🫀 Built by Sina Amirrajab, as a companion to [VeniAgent](https://github.com/sinaamirrajab/VeniAgent).
