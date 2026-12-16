---
name: gf-report
description: "GrantFinder agent 6 - validates the run's JSON files, builds the self-contained interactive report.html (filters, deadline timeline, fit scores, eligibility, budgets, ideas, CSV/ICS export) from templates/report.html, checks it renders, and publishes it as a private Claude artifact. Use when the grantfinder orchestrator dispatches the final step, or the user asks to 'rebuild / republish the grant report'."
---

# gf-report: report builder and publisher

The report is built by a script, not written by hand. That way every number on the page comes from the run's JSON files.

## Procedure

1. **Validate the run.** Run `python grantfinder/scripts/validate.py grantfinder/runs/<run>`. If it reports errors:
   - Fix data errors yourself only when they are mechanical, such as a bad date format or a missing empty list.
   - For a missing or contradictory fact, report it to the caller instead of inventing a value.
2. **Build the page.** Run `python grantfinder/scripts/build_report.py grantfinder/runs/<run>`. This merges `profile.json`, `calls.json`, `shortlist.json` and `ideas/*.json` into the template and writes `grantfinder/runs/<run>/report.html`.
3. **Check it renders.** Open the file in the browser pane (`file:///<absolute path>`). Confirm that the cards appear and the console shows no errors. If the browser pane is unavailable, skip this step and say so.
4. **Publish it as a private artifact:**
   - Read `grantfinder/runs/.artifact.json` if it exists. It holds `{"slug": "...", "title": "..."}` from an earlier run.
   - If it exists, call `get_artifact` to get the live version, then call `publish_files` with that `slug`, `base_version` and `files: [{"as": "index.html", "path": "<absolute path to report.html>"}]`.
   - If it does not exist, call `publish_files` without a slug, with title "GrantFinder - <name> - <run date>", icon "search", and the same file. Then write the returned slug to `grantfinder/runs/.artifact.json`.
   - Artifacts start private. Never change sharing; tell the user they can share it from claude.ai if they wish.
5. **Reply to the caller** with the local path, the artifact link, and the counts shown in the report header.
