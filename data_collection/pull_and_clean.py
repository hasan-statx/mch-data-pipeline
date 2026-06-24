"""
ETL layer: pulls submissions from KoboToolbox / ODK Central via REST API
and writes a cleaned, analysis-ready table that Power BI and the QA
R Markdown report both read from.

USAGE
-----
Live mode (real deployment):
    export KOBO_API_TOKEN="your_token_here"
    python pull_and_clean.py --mode api --asset-uid aXXXXXXXXXXXXXXXX

Demo mode (this repo, no credentials needed):
    python pull_and_clean.py --mode offline

In demo mode the script reads sample_data/mch_raw_export.csv instead of
calling the API, so anyone cloning the repo can run the full pipeline
with zero setup. Swap --mode api in a real deployment; the cleaning
logic downstream is identical either way.
"""
import argparse
import os
import sys
import requests
import pandas as pd
import numpy as np

KOBO_BASE_URL = "https://kf.kobotoolbox.org/api/v2"


def pull_from_kobo_api(asset_uid: str, token: str) -> pd.DataFrame:
    """Pulls all submissions for a Kobo asset as JSON and flattens to a DataFrame.
    Works the same way against a self-hosted ODK Central instance with the
    equivalent OData/REST endpoint - only the URL and auth header change."""
    url = f"{KOBO_BASE_URL}/assets/{asset_uid}/data.json"
    headers = {"Authorization": f"Token {token}"}
    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()
    payload = resp.json()
    return pd.json_normalize(payload["results"])


def load_offline(csv_path: str) -> pd.DataFrame:
    return pd.read_csv(csv_path)


def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["submission_datetime"] = pd.to_datetime(df["submission_datetime"])
    df["interview_date"] = pd.to_datetime(df["interview_date"]).dt.date

    # flag (do not silently drop) records with impossible ages -
    # downstream QA report decides what to do with them
    df["flag_implausible_mother_age"] = (
        (df["mother_age"] < 13) | (df["mother_age"] > 49)
    ).fillna(False)

    df["flag_implausible_anc_visits"] = (df["anc_visits_count"] > 20).fillna(False)

    df["flag_speeding_interview"] = df["duration_minutes"] < 5

    dup_mask = df.duplicated(subset=["household_id"], keep=False)
    df["flag_duplicate_household"] = dup_mask

    df["flag_missing_consent_chain"] = (
        (df["consent"] == "yes") & df["child_sex"].isna()
    )

    df["age_at_interview_days"] = (
        pd.to_datetime(df["interview_date"]) - pd.to_datetime(df["child_dob"])
    ).dt.days

    return df


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["api", "offline"], default="offline")
    parser.add_argument("--asset-uid", default=None, help="Kobo/ODK form asset UID (api mode)")
    parser.add_argument(
        "--csv", default="../sample_data/mch_raw_export.csv",
        help="Path to raw CSV export (offline mode)")
    parser.add_argument(
        "--out", default="../sample_data/mch_clean.csv",
        help="Output path for cleaned dataset")
    args = parser.parse_args()

    if args.mode == "api":
        token = os.environ.get("KOBO_API_TOKEN")
        if not token or not args.asset_uid:
            sys.exit("api mode needs KOBO_API_TOKEN env var and --asset-uid")
        raw = pull_from_kobo_api(args.asset_uid, token)
    else:
        raw = load_offline(args.csv)

    cleaned = clean(raw)
    cleaned.to_csv(args.out, index=False)
    print(f"{len(cleaned)} rows -> {args.out}")
    flag_cols = [c for c in cleaned.columns if c.startswith("flag_")]
    print(cleaned[flag_cols].sum())


if __name__ == "__main__":
    main()
