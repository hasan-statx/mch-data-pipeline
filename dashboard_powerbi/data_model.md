# Power BI data model — MCH quality assurance dashboard

This dashboard is QA-focused: it answers "is data collection happening on
target, and is the data we're getting trustworthy?" — not the health
outcomes themselves (that's a separate analytical dashboard).

## Data source

Point Power BI's **Get Data → Text/CSV** at:
```
sample_data/mch_clean.csv
```
In a live deployment, replace this with **Get Data → Web** pointed at your
ODK Central / KoboToolbox REST API endpoint (see
`data_collection/pull_and_clean.py` for the equivalent Python call), or use
**Power BI's built-in scheduled refresh** against a database that
`pull_and_clean.py` writes to on a cron job.

## Star schema

Power BI works best as a star schema, not one flat table. Split
`mch_clean.csv` into one fact table and four dimension tables using
**Power Query** (all done with clicks, no DAX needed for this part):

```
                    ┌──────────────────┐
                    │  dim_enumerator   │
                    │  enumerator_id PK │
                    └─────────┬─────────┘
                              │
┌──────────────────┐         │         ┌──────────────────┐
│   dim_cluster     │         │         │     dim_date      │
│  cluster_id PK    │         │         │  date PK          │
└─────────┬─────────┘         │         └─────────┬─────────┘
          │                   │                   │
          └───────────┬───────┴───────────┬───────┘
                       │                   │
                ┌──────▼───────────────────▼──────┐
                │       fact_submissions            │
                │  submission_id PK                 │
                │  household_id, enumerator_id FK,  │
                │  cluster_id FK, interview_date FK, │
                │  duration_minutes,                 │
                │  flag_implausible_mother_age,      │
                │  flag_implausible_anc_visits,      │
                │  flag_speeding_interview,          │
                │  flag_duplicate_household,         │
                │  flag_missing_consent_chain, ...   │
                └────────────────────────────────────┘
```

### Power Query steps (per table)

**fact_submissions**: load `mch_clean.csv` as-is, keep every column. This is
your fact table — one row per submission.

**dim_enumerator**: reference `fact_submissions` → keep only
`enumerator_id` → Remove Duplicates. Add a manual `target_per_day` column
later if you want to track quotas per enumerator.

**dim_cluster**: same pattern, keep only `cluster_id` → Remove Duplicates.
Add `target_sample_size` per cluster manually if your sampling plan has one.

**dim_date**: build a proper calendar table rather than reusing
`interview_date` directly (so week/month grouping works correctly):
```
Power Query > New Source > Blank Query > Advanced Editor, paste:

let
    StartDate = #date(2026, 5, 1),
    EndDate = #date(2026, 6, 30),
    DayCount = Duration.Days(EndDate - StartDate) + 1,
    DateList = List.Dates(StartDate, DayCount, #duration(1,0,0,0)),
    ToTable = Table.FromList(DateList, Splitter.SplitByNothing(), {"date"}),
    AddCols = Table.AddColumn(ToTable, "day_name", each Date.DayOfWeekName([date]))
in
    AddCols
```

### Relationships (Model view)

- `dim_enumerator[enumerator_id]` (1) → `fact_submissions[enumerator_id]` (*)
- `dim_cluster[cluster_id]` (1) → `fact_submissions[cluster_id]` (*)
- `dim_date[date]` (1) → `fact_submissions[interview_date]` (*)

All single-direction, fact table on the many side — standard star schema,
no bidirectional filtering needed for this use case.

## Why this structure (for the interview / portfolio writeup)

A flat single-table model would technically work for 600 rows, but a star
schema is what's actually used in production BI — it's the thing that
demonstrates you understand dimensional modeling, not just "I can make a
chart." `dim_date` in particular is the detail that separates a BI
practitioner from someone who learned chart-building from a tutorial.
