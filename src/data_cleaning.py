"""Data cleaning, validation, and feature engineering pipeline for hotel bookings."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RAW_PATH = REPO_ROOT / "data" / "raw" / "hotel_bookings.csv"
DEFAULT_CLEAN_PATH = REPO_ROOT / "data" / "processed" / "hotel_bookings_cleaned.csv"
DEFAULT_AUDIT_PATH = REPO_ROOT / "data" / "processed" / "cleaning_audit_summary.json"

MONTH_ORDER = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
MONTH_TO_NUM = {name: idx + 1 for idx, name in enumerate(MONTH_ORDER)}


def _classify_guest_segment(df: pd.DataFrame) -> pd.Series:
    """Categorize bookings into operational party types."""
    has_kids = (df["children"] + df["babies"]) > 0
    conditions = [
        has_kids,
        (df["adults"] == 1) & (~has_kids),
        (df["adults"] == 2) & (~has_kids),
        (df["adults"] > 2) & (~has_kids),
    ]
    choices = ["Family", "Solo", "Couple", "Group/Other"]
    return pd.Series(np.select(conditions, choices, default="Other"), index=df.index)


def clean_hotel_bookings(df_raw: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Clean raw hotel booking records and engineer analytical features.

    Cleaning rules are documented explicitly to preserve analytical integrity:
    1. Impute structural missing values (`children`, `country`, `agent`, `company`).
    2. Normalize `meal == 'Undefined'` to `'SC'` (Self-Catering) per dataset spec.
    3. Drop physically invalid records: zero-guest bookings and erroneous ADRs
       (< 0 or > 1000 EUR).
    4. Flag (rather than blindly drop) exact duplicate rows because the PMS extract
       lacks a booking_id and legitimate multi-room group/TA blocks appear identical.
    """
    raw_rows = int(len(df_raw))
    df = df_raw.copy()

    null_counts_before = {k: int(v) for k, v in df.isnull().sum().items() if v > 0}
    raw_exact_duplicates = int(df.duplicated(keep="first").sum())

    # 1. Impute structural missing values
    df["children"] = df["children"].fillna(0).astype(int)
    df["country"] = df["country"].fillna("Unknown").astype(str).str.strip()
    df["agent"] = df["agent"].fillna(0).astype(int)
    df["company"] = df["company"].fillna(0).astype(int)

    # 2. Standardize categoricals per PMS schema documentation
    df["meal"] = df["meal"].replace({"Undefined": "SC"})

    # 3. Identify and remove invalid records
    total_guests_raw = df["adults"] + df["children"] + df["babies"]
    zero_guest_mask = total_guests_raw <= 0
    negative_adr_mask = df["adr"] < 0
    extreme_adr_mask = df["adr"] > 1000

    valid_mask = (~zero_guest_mask) & (~negative_adr_mask) & (~extreme_adr_mask)
    df = df.loc[valid_mask].copy()

    # 4. Flag edge cases for transparent sensitivity analysis
    df["is_exact_duplicate_row"] = df.duplicated(keep="first").astype(int)
    df["total_nights"] = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    df["is_zero_night_stay"] = (df["total_nights"] == 0).astype(int)
    df["has_room_type_change"] = (
        df["reserved_room_type"] != df["assigned_room_type"]
    ).astype(int)

    # 5. Engineer temporal, guest, and revenue features
    df["total_guests"] = df["adults"] + df["children"] + df["babies"]
    df["arrival_month_num"] = df["arrival_date_month"].map(MONTH_TO_NUM).astype(int)
    arrival_dt = pd.to_datetime(
        df["arrival_date_year"].astype(str)
        + "-"
        + df["arrival_month_num"].astype(str).str.zfill(2)
        + "-"
        + df["arrival_date_day_of_month"].astype(str).str.zfill(2),
        format="%Y-%m-%d",
    )
    df["arrival_date"] = arrival_dt.dt.strftime("%Y-%m-%d")
    df["arrival_year_month"] = arrival_dt.dt.strftime("%Y-%m")

    df["estimated_revenue"] = (df["adr"] * df["total_nights"]).round(2)
    df["realized_revenue"] = np.where(
        df["is_canceled"] == 0, df["estimated_revenue"], 0.0
    ).round(2)
    df["revenue_lost_to_cancellation"] = np.where(
        df["is_canceled"] == 1, df["estimated_revenue"], 0.0
    ).round(2)

    df["lead_time_bucket"] = pd.cut(
        df["lead_time"],
        bins=[-1, 7, 30, 90, 180, 10000],
        labels=["0-7d", "8-30d", "31-90d", "91-180d", "181+d"],
    ).astype(str)
    df["guest_segment"] = _classify_guest_segment(df)

    audit_summary: dict[str, Any] = {
        "raw_rows": raw_rows,
        "cleaned_rows": int(len(df)),
        "rows_removed_total": int(raw_rows - len(df)),
        "rows_removed_zero_guests": int(zero_guest_mask.sum()),
        "rows_removed_negative_adr": int(negative_adr_mask.sum()),
        "rows_removed_extreme_adr_gt_1000": int(extreme_adr_mask.sum()),
        "null_counts_before": null_counts_before,
        "null_counts_after": int(df.isnull().sum().sum()),
        "raw_exact_duplicate_rows": raw_exact_duplicates,
        "cleaned_exact_duplicate_rows": int(df["is_exact_duplicate_row"].sum()),
        "zero_night_stay_rows": int(df["is_zero_night_stay"].sum()),
        "overall_cancellation_rate_pct": round(float(df["is_canceled"].mean() * 100), 2),
        "realized_revenue_eur": round(float(df["realized_revenue"].sum()), 2),
        "lost_revenue_eur": round(float(df["revenue_lost_to_cancellation"].sum()), 2),
    }
    return df, audit_summary


def run_cleaning_pipeline(
    raw_path: Path = DEFAULT_RAW_PATH,
    output_path: Path = DEFAULT_CLEAN_PATH,
    audit_path: Path = DEFAULT_AUDIT_PATH,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load raw CSV, clean records, and save cleaned dataset + audit JSON."""
    df_raw = pd.read_csv(raw_path)
    df_clean, audit_summary = clean_hotel_bookings(df_raw)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df_clean.to_csv(output_path, index=False)

    audit_path.parent.mkdir(parents=True, exist_ok=True)
    audit_path.write_text(json.dumps(audit_summary, indent=2), encoding="utf-8")

    return df_clean, audit_summary


if __name__ == "__main__":
    _, summary = run_cleaning_pipeline()
    print("Data cleaning completed successfully:")
    print(json.dumps(summary, indent=2))
