# GrantFinder

A multi-agent grant search built as Claude Code skills. Entry point: the `grantfinder` skill (`/grantfinder`).

- Agents live in `.claude/skills/gf-*`. Each one reads only the files its SKILL.md allows, and that isolation is deliberate. When running the pipeline, dispatch agents as separate subagents, as the orchestrator describes. Do not do their work inline.
- Schemas and rules are in `grantfinder/references/`. Keep the skills, `validate.py`, `build_report.py` and `templates/report.html` consistent with them when changing a field.
- Scripts use the Python standard library only. Run them from the repo root.
- Never commit anything from `grantfinder/input/` or `grantfinder/runs/`. Send only research keywords to external search services, never the applicant's name or other personal details.
- Never fill in a call fact that was not read on the funder's page. Use `"unknown"` and `unverified_fields` instead.
