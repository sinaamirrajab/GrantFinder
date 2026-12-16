# Example: a fictional researcher

This folder shows what GrantFinder produces, without publishing anyone's real CV.

- **`cv-fictional.md`** is the CV of Dr. Noor Verbeek, a made-up postdoc in AI for cardiac MRI. To try the pipeline on it, export it to PDF and put that in `grantfinder/input/`.
- **`sample-run/`** holds a hand-made run folder for that profile: `profile.json`, `calls.json`, `shortlist.json`, `ideas/` and the built `report.html`. Open `sample-run/report.html` in a browser to see the report.

The calls in `sample-run/` are **illustrative**. They name real schemes so the demo reads naturally, but their dates, amounts and rules were not checked. The one exception is the Horizon Europe topic, whose deadline came from the EU portal's search API. The report carries a banner saying this. Do not use it to plan an application. Run `/grantfinder` for verified results.

To rebuild the sample report after changing the template:

```
python grantfinder/scripts/build_report.py example/sample-run --note "Sample data: a fictional researcher and illustrative calls. Dates and amounts are not verified."
```
