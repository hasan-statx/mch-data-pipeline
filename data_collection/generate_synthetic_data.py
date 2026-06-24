"""
Generates a SYNTHETIC MCH household survey dataset shaped exactly like a
KoboToolbox / ODK Central export (one row per submission).

This is NOT real respondent data - it's fabricated for portfolio/demo
purposes, but deliberately includes realistic data-quality problems
(duplicates, out-of-range values, missing fields, outlier durations,
clustered submission times) so the QA report has something real to catch.
"""
import random
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from faker import Faker

random.seed(42)
np.random.seed(42)
fake = Faker()

N = 600  # total submissions
ENUMERATORS = [f"ENU-{i:02d}" for i in range(1, 13)]
CLUSTERS = [f"cluster_{i:02d}" for i in range(1, 11)]
START_DATE = datetime(2026, 5, 1)
SURVEY_DAYS = 30

EDU = ["none", "primary", "secondary", "higher_secondary", "tertiary"]
EDU_W = [0.12, 0.30, 0.33, 0.17, 0.08]
WATER = ["piped", "tubewell", "pond_river", "other"]
WATER_W = [0.18, 0.65, 0.12, 0.05]
SANI = ["improved", "unimproved", "open"]
SANI_W = [0.55, 0.35, 0.10]
ROOF = ["tin", "concrete", "straw_mud"]
ROOF_W = [0.62, 0.28, 0.10]
VACC = ["fully", "partial", "none", "unknown"]
VACC_W = [0.68, 0.18, 0.06, 0.08]

# give each enumerator a slightly different "behaviour profile" -
# this is what the QA report is designed to surface
enum_profile = {}
for e in ENUMERATORS:
    enum_profile[e] = {
        "speed_bias": np.random.choice([1.0, 1.0, 1.0, 0.4, 1.8]),   # some rush, some pad
        "missing_bias": np.random.choice([0.02, 0.02, 0.02, 0.15]),  # one enumerator skips fields more
        "consent_refuse_rate": np.random.choice([0.03, 0.03, 0.03, 0.12]),
    }

rows = []
hh_id_pool = set()

for i in range(N):
    enum = random.choice(ENUMERATORS)
    prof = enum_profile[enum]
    cluster = random.choice(CLUSTERS)
    day_offset = min(int(np.random.beta(2, 2) * SURVEY_DAYS), SURVEY_DAYS - 1)
    interview_date = START_DATE + timedelta(days=day_offset)

    # household id - inject ~1.5% exact duplicates on purpose
    if hh_id_pool and random.random() < 0.015:
        household_id = random.choice(list(hh_id_pool))
    else:
        household_id = f"HH-{cluster[-2:]}-{i:04d}"
        hh_id_pool.add(household_id)

    consent = "no" if random.random() < prof["consent_refuse_rate"] else "yes"

    mother_age = int(np.clip(np.random.normal(26, 6), 14, 48))
    # inject a few biologically implausible ages on purpose (data entry errors)
    if random.random() < 0.01:
        mother_age = random.choice([3, 91, 0])

    anc_attended = "yes" if random.random() < 0.82 else "no"
    anc_visits = int(np.clip(np.random.poisson(3.2), 0, 12)) if anc_attended == "yes" else 0
    if random.random() < 0.008:
        anc_visits = 47  # entry error outlier

    child_sex = random.choice(["male", "female"])
    dob_days_ago = random.randint(0, 1825)
    child_dob = interview_date - timedelta(days=dob_days_ago)

    birth_weight = round(float(np.clip(np.random.normal(2.9, 0.45), 1.0, 4.8)), 2)
    if random.random() < prof["missing_bias"]:
        birth_weight = np.nan

    bf_1hr = "yes" if random.random() < 0.71 else "no"
    excl_bf = "yes" if random.random() < 0.64 else "no"
    vacc_status = random.choices(VACC, weights=VACC_W)[0]
    muac = round(float(np.clip(np.random.normal(13.8, 1.6), 8, 18)), 1) if dob_days_ago <= 1795 else np.nan
    if random.random() < prof["missing_bias"]:
        muac = np.nan

    hh_size = int(np.clip(np.random.poisson(5.1), 1, 14))
    water_src = random.choices(WATER, weights=WATER_W)[0]
    sani = random.choices(SANI, weights=SANI_W)[0]
    roof = random.choices(ROOF, weights=ROOF_W)[0]
    edu = random.choices(EDU, weights=EDU_W)[0]

    # interview duration in minutes - the key field-monitoring metric
    base_duration = np.random.normal(28, 6)
    duration_min = max(2, base_duration * prof["speed_bias"])
    if random.random() < 0.01:
        duration_min = round(np.random.uniform(1.0, 2.5), 1)  # suspiciously fast - "speeding"

    submission_hour = int(np.clip(np.random.normal(13, 3), 7, 20))
    submission_time = interview_date.replace(
        hour=submission_hour, minute=random.randint(0, 59))

    gps_lat = round(25.73 + np.random.normal(0, 0.05), 6)
    gps_lon = round(89.25 + np.random.normal(0, 0.05), 6)

    respondent_present_full = "no" if random.random() < 0.04 else "yes"

    rows.append({
        "submission_id": f"uuid-{i:06d}",
        "enumerator_id": enum,
        "cluster_id": cluster,
        "household_id": household_id,
        "interview_date": interview_date.date().isoformat(),
        "submission_datetime": submission_time.isoformat(sep=" "),
        "duration_minutes": round(duration_min, 1),
        "gps_lat": gps_lat,
        "gps_lon": gps_lon,
        "consent": consent,
        "mother_age": mother_age if consent == "yes" else np.nan,
        "mother_education": edu if consent == "yes" else None,
        "anc_attended": anc_attended if consent == "yes" else None,
        "anc_visits_count": anc_visits if consent == "yes" else np.nan,
        "child_sex": child_sex if consent == "yes" else None,
        "child_dob": child_dob.date().isoformat() if consent == "yes" else None,
        "birth_weight_kg": birth_weight if consent == "yes" else np.nan,
        "breastfed_within_1hr": bf_1hr if consent == "yes" else None,
        "exclusive_bf_6mo": excl_bf if consent == "yes" else None,
        "vaccination_status": vacc_status if consent == "yes" else None,
        "muac_cm": muac if consent == "yes" else np.nan,
        "household_size": hh_size,
        "drinking_water_source": water_src,
        "sanitation_facility": sani,
        "house_roof_material": roof,
        "respondent_present_full": respondent_present_full,
    })

df = pd.DataFrame(rows)

# inject a handful of fully-duplicated rows (same household, re-submitted)
dup_idx = np.random.choice(df.index, size=6, replace=False)
dups = df.loc[dup_idx].copy()
dups["submission_id"] = [f"uuid-dup-{i:03d}" for i in range(len(dups))]
df = pd.concat([df, dups], ignore_index=True)

# sort by submission time like a real export would be
df = df.sort_values("submission_datetime").reset_index(drop=True)

out_path = "/home/claude/mch-data-pipeline/sample_data/mch_raw_export.csv"
df.to_csv(out_path, index=False)
print(f"Saved {len(df)} rows -> {out_path}")
print(df.isna().sum().sort_values(ascending=False).head(8))
