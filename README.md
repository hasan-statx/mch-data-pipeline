# MCH data pipeline — questionnaire to QA report

An end-to-end pipeline for maternal and child health (MCH) household
surveys: questionnaire design → field data collection → a **live,
QA-focused Power BI dashboard** → an automated, reproducible quality
assurance report. Built to mirror the workflow used in large-scale
public health surveillance research (e.g. JiVitA / Johns Hopkins
Bloomberg School of Public Health, icddr,b).

All data in this repo is **synthetic** — generated to resemble a real
KoboToolbox/ODK export, including realistic data-quality problems
(duplicates, outlier interview durations, implausible values, missing
fields) so the QA tooling has something genuine to catch. No real
respondent data is included anywhere in this repository.

## Why this exists

Field survey data quality usually gets checked *after* collection ends —
by which point it's too late to retrain an enumerator or revisit a
household. This pipeline pushes quality monitoring **into the collection
window itself**: a dashboard that updates while fieldwork is still
running, plus an automated report that locks in the final QA sign-off
once collection closes.

## Pipeline overview

```
questionnaire/          →  data_collection/         →  dashboard_powerbi/   →  qa_report/
XLSForm (.xlsx)            API pull + cleaning          Power BI QA            R Markdown
Kobo/ODK/SurveyCTO          (Python)                     dashboard               (HTML/PDF)
  compatible                                            (live monitoring)       (end-of-collection)
```

| Stage | Tool | Why this tool |
|---|---|---|
| Questionnaire design | **XLSForm** standard (KoboToolbox / ODK / SurveyCTO-compatible) | Free, open standard, version-controllable in plain `.xlsx` |
| Field collection | KoboCollect / ODK Collect (mobile app) | Offline-first, syncs when connectivity returns — essential for rural fieldwork |
| ETL / cleaning | Python (`pandas`, `requests`) | Pulls from the Kobo/ODK REST API, flags (never silently drops) data issues |
| **Live dashboard** | **Power BI** | QA-focused star-schema model with DAX measures for flag rates, duration outliers, enumerator performance |
| QA report | R Markdown | Reproducible — re-knit after every data pull for an updated, signed-off summary |

## Repository structure

```
mch-data-pipeline/
├── questionnaire/
│   ├── build_xlsform.py        # generates the XLSForm
│   └── mch_questionnaire.xlsx  # survey / choices / settings sheets
├── data_collection/
│   ├── generate_synthetic_data.py  # builds the demo dataset
│   └── pull_and_clean.py           # Kobo/ODK API pull + cleaning + flagging
├── sample_data/
│   ├── mch_raw_export.csv      # synthetic raw export (Kobo/ODK-shaped)
│   └── mch_clean.csv           # cleaned + flagged, what Power BI/R read
├── dashboard_powerbi/
│   ├── data_model.md           # star schema design
│   ├── dax_measures.dax        # all DAX measures, commented
│   └── SETUP_GUIDE.md          # step-by-step Power BI Desktop walkthrough
├── qa_report/
│   ├── qa_report.Rmd           # the QA report source
│   └── r_requirements.txt
├── docs/screenshots/           # add dashboard screenshots here
├── requirements.txt
└── LICENSE
```

## Quickstart

```bash
git clone <this-repo>
cd mch-data-pipeline
pip install -r requirements.txt

# 1. (Re)generate the questionnaire
python questionnaire/build_xlsform.py

# 2. (Re)generate the synthetic raw dataset
python data_collection/generate_synthetic_data.py

# 3. Clean + flag it (offline demo mode - no API credentials needed)
cd data_collection && python pull_and_clean.py --mode offline && cd ..

# 4. Open dashboard_powerbi/SETUP_GUIDE.md and build the .pbix in Power BI Desktop

# 5. Knit the QA report
cd qa_report && Rscript -e "rmarkdown::render('qa_report.Rmd')"
```

## Going live (real deployment)

Swap the offline demo for a real one in three changes:

1. Build the actual form in KoboToolbox/ODK Central by uploading
   `questionnaire/mch_questionnaire.xlsx` directly (it's already a valid
   XLSForm).
2. Run `pull_and_clean.py --mode api --asset-uid <your_form_uid>` on a
   schedule (cron / GitHub Actions / Task Scheduler) instead of
   `--mode offline`.
3. Point Power BI's scheduled refresh at wherever that script writes to
   (a small database table is more robust than a flat file at scale).

Everything downstream — the DAX measures, the star schema, the QA report
logic — is unchanged. The synthetic-vs-live distinction lives entirely in
one script.

## Data quality checks implemented

- Duplicate household IDs
- Biologically implausible values (mother's age, ANC visit counts)
- "Speeding" interviews (suspiciously short duration)
- Broken skip-logic (consent given but dependent fields missing)
- Missingness rates on key indicators (birth weight, MUAC)
- Enumerator-level flag rates and interview-duration outliers (IQR-style
  bound, not a fixed cutoff)

## Author

**Hasan Mahmud Sujan** — Research Statistician, JiVitA (Johns Hopkins
Bloomberg School of Public Health) / icddr,b. 7+ years in applied
statistics and public health research; this pipeline structure reflects
patterns used in large-scale health surveillance data management.

[GitHub](https://github.com/hasan-statx)

## License

MIT — see [LICENSE](LICENSE).
