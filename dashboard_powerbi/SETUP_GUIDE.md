# Power BI QA dashboard — setup guide

Power BI Desktop is Windows-only, so the `.pbix` file itself isn't built
inside this repo's automated pipeline — you build it once on your own
machine using the files here. Takes about 15-20 minutes the first time.

## Prerequisites

- Power BI Desktop (free, [download from Microsoft](https://www.microsoft.com/en-us/power-platform/products/power-bi/downloads))
- This repo cloned locally

## Step 1 — Load the data

1. Open Power BI Desktop → **Get Data** → **Text/CSV**
2. Select `sample_data/mch_clean.csv`
3. Click **Transform Data** (not Load) — this opens Power Query Editor

## Step 2 — Build the star schema in Power Query

Follow `dashboard_powerbi/data_model.md` exactly — it has the click-by-click
steps and the `dim_date` M code to paste in. You'll end up with 4 queries:
`fact_submissions`, `dim_enumerator`, `dim_cluster`, `dim_date`.

Click **Close & Apply**.

## Step 3 — Set relationships

Go to **Model view** (left sidebar, the diagram icon). Power BI usually
auto-detects the relationships from matching column names, but verify:

- `dim_enumerator[enumerator_id]` → `fact_submissions[enumerator_id]`
- `dim_cluster[cluster_id]` → `fact_submissions[cluster_id]`
- `dim_date[date]` → `fact_submissions[interview_date]`

All should show **1 → *** (one-to-many), single direction arrow.

## Step 4 — Add the DAX measures

Go to **Report view**, click `fact_submissions` in the Fields pane on the
right → **New Measure** in the ribbon. Open `dashboard_powerbi/dax_measures.dax`
and paste each measure one at a time (the file groups them by section with
comments — copy from `Total Submissions =` down through the closing
expression for each one).

## Step 5 — Build the report pages

**Page 1 — Field progress (the "is collection on track" view)**
- KPI cards: `Total Submissions`, `Pct of Target Achieved`, `Active Enumerators`, `Clusters Covered`
- Line chart: `Cumulative Submissions` by `dim_date[date]`
- Bar chart: `Total Submissions` by `dim_enumerator[enumerator_id]`

**Page 2 — Data quality (the core QA page)**
- KPI card: `Pct Flagged Records`, conditionally formatted using
  `Flag Rate Status Color`
- Matrix visual: rows = `enumerator_id`, values = `Enumerator Flag Rate`,
  `Duplicate Household Count`, `Speeding Interview Count` — sort descending
  by flag rate so the worst offenders surface immediately
- Card row: `Missing Birth Weight Pct`, `Missing MUAC Pct`,
  `Consent Refusal Rate`
- Scatter or box-style chart: `duration_minutes` by enumerator, with
  `Duration Outlier Threshold Low/High` as reference lines

**Page 3 — Map**
- Map visual using `gps_lat` / `gps_lon` from `fact_submissions` —
  instantly shows if any cluster is under-covered or if points are
  clustering somewhere implausible (a common GPS-spoofing tell in field
  surveys)

## Step 6 — Make it "live"

For a true live dashboard during active data collection:

1. Set up a scheduled task (cron, Windows Task Scheduler, or a small
   GitHub Action) that runs `data_collection/pull_and_clean.py --mode api`
   every 15-30 minutes against your live Kobo/ODK Central form
2. Publish the `.pbix` to the Power BI Service (powerbi.com) — free for
   individual use
3. In Power BI Service, set up **Scheduled Refresh** pointing at wherever
   `pull_and_clean.py` writes its output (a database table is more
   reliable than a flat file for this — e.g. write to a small
   PostgreSQL/SQLite table instead of CSV in production)
4. Pin the key QA cards to a **Power BI dashboard** (not just a report) —
   dashboards support faster glance-and-go monitoring on a phone, which
   matters when you're checking field status from outside the office

## Talking points for an interview

- "I structured this as a star schema rather than a flat table because
  it scales — adding a new dimension (e.g. supervisor) doesn't touch the
  fact table."
- "The flag measures use DAX `CALCULATE`/`FILTER` patterns rather than
  pre-computing flags in Power Query, so they recalculate correctly
  under any slicer context — filter to one cluster and the flag rate
  updates for just that cluster."
- "The duration outlier threshold uses an IQR-style statistical bound
  rather than a fixed cutoff, because what counts as 'too fast' depends
  on the actual spread of durations in this specific survey."
