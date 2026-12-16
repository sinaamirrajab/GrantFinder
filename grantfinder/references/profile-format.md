# profile.json format

Written by `gf-profile` to `grantfinder/runs/<run>/profile.json`. It is the only description of the applicant that the other agents see. They never read the CV.

## Rules

- **Facts only from the sources.** The sources are the CV PDF and `grantfinder/input/notes.md`, if present. Never infer nationality from a name or a university, and never infer a PhD date from a first publication.
- **Unknown stays unknown.** A field the sources do not settle gets the string `"unknown"`, plus an entry in `verify` that says what to ask.
- **Dates** are ISO, `YYYY-MM-DD`. When only a month is known use `YYYY-MM-01`, and when only a year is known use `YYYY-07-01`. Either way, add a `verify` entry.
- `years_since_phd` is computed against today's date from `phd_date` (the date of the defence or the date on the diploma) and rounded to one decimal. Career breaks are listed but **not** subtracted here; the matcher applies each funder's own extension rules.
- Keywords come in English and Dutch, because Dutch foundations often publish calls in Dutch only.

## Schema

```json
{
  "name": "string",
  "generated": "YYYY-MM-DD",
  "source_files": ["grantfinder/input/cv.pdf"],
  "career": {
    "phd_date": "YYYY-MM-DD | unknown",
    "phd_institution": "string | unknown",
    "years_since_phd": 0.0,
    "career_stage": "phd-candidate | postdoc | assistant-professor | associate-professor | full-professor | clinician-scientist | industry | unknown",
    "current_position": "string",
    "current_institution": "string",
    "current_country": "NL",
    "contract_end": "YYYY-MM-DD | unknown",
    "nationality": "string | unknown",
    "residence_history": [{"country": "NL", "from": "YYYY-MM-DD", "to": "YYYY-MM-DD | present"}],
    "career_breaks": [{"reason": "parental leave | illness | care | other", "months": 0}]
  },
  "research": {
    "summary": "3-4 sentences in plain language: what problem, what approach, what impact",
    "disciplines": ["e.g. medical imaging", "machine learning"],
    "methods": ["e.g. generative models", "MRI simulation"],
    "application_domains": ["e.g. cardiology", "oncology"],
    "keywords_en": ["10-25 search terms"],
    "keywords_nl": ["10-25 Dutch search terms"],
    "future_directions": ["research lines stated in the CV or notes"]
  },
  "track_record": {
    "publications_total": 0,
    "first_or_last_author": 0,
    "top_publications": [{"title": "", "venue": "", "year": 0, "role": "first | last | co"}],
    "grants": [{"funder": "", "title": "", "year": 0, "role": "PI | co-PI | co-applicant | contributor", "amount_eur": 0}],
    "awards": [{"name": "", "year": 0}],
    "supervision": [{"level": "PhD | MSc | BSc", "count": 0}],
    "teaching": ["short items"],
    "service": ["reviewing, organising, committees"]
  },
  "network": {
    "academic_collaborators": ["institution or group names, no private contact details"],
    "clinical_partners": [],
    "industry_partners": [],
    "international_mobility": [{"country": "", "institution": "", "from": "YYYY-MM-DD", "to": "YYYY-MM-DD", "type": "PhD | postdoc | visit"}]
  },
  "preferences": {
    "wanted_types": ["from notes.md, else empty"],
    "skip_funders": [],
    "planned_host": "string | unknown"
  },
  "verify": ["Each item is a question for the applicant, e.g. 'PhD defence date: CV says 2022, exact date needed for Veni eligibility.'"]
}
```

## profile.md

This is a one-page readable summary of the same content, for the applicant to check. Start it with a **Please check** list that copies every `verify` item.
