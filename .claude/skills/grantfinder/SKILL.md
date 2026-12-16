---
name: grantfinder
description: "GrantFinder orchestrator - runs the whole multi-agent pipeline: CV profile -> four parallel scouts (NWO/ZonMw, Dutch foundations, EU/international, open web) -> parallel call analysts -> eligibility & fit matcher -> per-call proposal ideas -> interactive HTML report published as a private artifact. Use when the user says /grantfinder, 'find grants for me', 'run GrantFinder', 'which grants can I apply to'. Prefer this over invoking the gf-* agents one by one: it keeps each agent in its own context."
---

# GrantFinder orchestrator

You coordinate the run and never do the agents' work yourself. Each agent runs as a **separate subagent** (Agent tool, `general-purpose`), so its context holds only what its skill allows it to read. That isolation is the point of the design: the scouts do not judge, the analysts do not see the profile, and each ideas agent sees one call.

Every subagent prompt follows this pattern:

> Invoke the `<skill-name>` skill and follow it exactly. Run folder: `grantfinder/runs/<run>`. Today is `<YYYY-MM-DD>`. `<step-specific input>`. Read only the files that skill allows. Reply in the format the skill specifies.

## Step 0: set up

1. **Check for a CV.** Check that `grantfinder/input/` contains a PDF. If it does not, stop and tell the user where to put the CV.
2. **Create the run folder.** Run `python grantfinder/scripts/pipeline.py init`. It creates the folder and prints its path, which is `<run>` below. It also copies `search-config.yaml` into the folder.
3. **Check the config.** If the user's message gives a focus, scope or horizon, edit the **run copy** of `search-config.yaml` to match.

## Step 1: profile (one subagent)

1. **Dispatch** `gf-profile`.
2. **Show the user** the returned summary and the `verify` list. Then **ask once** whether to correct anything before searching. Use AskUserQuestion with the options "Looks right, start the search" and "I'll correct it first".
3. **Apply corrections.** If the user gives corrections, edit `profile.json` and `profile.md` accordingly, then re-run `validate.py <run> --only profile`.

If the user said "don't ask" or "run everything", skip the pause and note the open `verify` items in the final reply.

## Step 2: scouting (four subagents, all in ONE message)

1. **Dispatch in parallel** `gf-scout-nwo`, `gf-scout-foundations`, `gf-scout-eu` and `gf-scout-open`, in the same message so they run at the same time.
2. **Wait for all four.** If a scout fails, re-dispatch it once. If it fails again, continue and record the gap.
3. **Dedupe the leads.** Run `python grantfinder/scripts/pipeline.py dedupe <run> --max <max_calls_analysed from config>`. It prints the batch files it created.

## Step 3: analysis (one subagent per batch, all in ONE message)

1. **Dispatch** one `gf-analyst` per `calls/leads-N.json` batch, in parallel. Each prompt gives its batch path.
2. **Merge the results.** Run `python grantfinder/scripts/pipeline.py merge-calls <run>`, then `python grantfinder/scripts/validate.py <run> --only calls`. Send any batch with errors back to its analyst once.

## Step 4: matching (one subagent)

Dispatch `gf-matcher`. Relay its tier A list and its borderline questions to the user in your progress note. Do not stop to ask here.

## Step 5: ideas (one subagent per tier A/B call, in ONE message)

1. **List the calls.** Run `python grantfinder/scripts/pipeline.py ideas-todo <run>` to get the call IDs.
2. **Dispatch the agents.** For each ID, copy that single record out of `calls.json` and paste it into the prompt of its own `gf-ideas` subagent. Dispatch all of them in one message, up to 12. If there are more than 12, run the highest-scoring 12 first, then the rest.

## Step 6: report (one subagent)

Dispatch `gf-report`. It builds `report.html`, checks it renders, and publishes or updates the private artifact.

## Final reply to the user

- The artifact link and the local path `grantfinder/runs/<run>/report.html`.
- Counts: leads found, calls verified, eligible, shortlisted (A/B/C).
- The top 5 calls, each with score, deadline and budget.
- Open `verify` items and borderline calls that need the user's input.
- Gaps: scouts that failed, funders not covered, and the `overflow` count from `leads.json`.

## Partial runs

The user can ask for any part on its own. Reuse an existing run folder by giving its path:
- "only re-score": step 4, then steps 5 and 6.
- "rebuild the report": step 6.
- "add ideas for <call>": one `gf-ideas` subagent, then step 6.
- "search EU only": step 2 with only `gf-scout-eu`, then steps 3-6.
