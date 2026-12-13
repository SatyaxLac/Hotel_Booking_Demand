"""Baseline cancellation-risk model (logistic regression) without target leakage.

Design choices:
- Only features known when the booking is made are used. Columns that are set or
  updated after booking are excluded:
    * reservation_status, reservation_status_date  -> directly reveal the outcome
    * assigned_room_type, has_room_type_change      -> finalized at check-in
    * required_car_parking_spaces, booking_changes  -> often recorded/updated near arrival
- Temporal split instead of a random split: train on arrivals in 2015-2016 and test on
  arrivals in 2017 (Jan-Aug). This mimics scoring future bookings and stops identical
  group-block rows from landing in both train and test sets.
- Logistic regression keeps the model explainable for business stakeholders
  (coefficients convert to odds ratios).
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.data_cleaning import DEFAULT_CLEAN_PATH, REPO_ROOT, run_cleaning_pipeline

DEFAULT_METRICS_PATH = REPO_ROOT / "reports" / "model_metrics.json"
DEFAULT_FIGURE_PATH = REPO_ROOT / "reports" / "figures" / "06_cancellation_model_drivers.png"

LEAKAGE_COLUMNS = [
    "reservation_status",
    "reservation_status_date",
    "assigned_room_type",
    "has_room_type_change",
    "required_car_parking_spaces",
    "booking_changes",
]
NUMERIC_FEATURES = [
    "lead_time",
    "stays_in_weekend_nights",
    "stays_in_week_nights",
    "adults",
    "children",
    "babies",
    "is_repeated_guest",
    "previous_cancellations",
    "previous_bookings_not_canceled",
    "days_in_waiting_list",
    "adr",
    "total_of_special_requests",
]
CATEGORICAL_FEATURES = [
    "hotel",
    "arrival_date_month",
    "meal",
    "market_segment",
    "distribution_channel",
    "reserved_room_type",
    "deposit_type",
    "customer_type",
    "is_domestic_prt",
]
TARGET = "is_canceled"


def _prepare(df: pd.DataFrame) -> pd.DataFrame:
    """Add the domestic-market flag used instead of the 170+ level country column."""
    out = df.copy()
    out["is_domestic_prt"] = np.where(out["country"] == "PRT", "PRT", "Other")
    return out


def train_and_evaluate(
    clean_csv_path: Path = DEFAULT_CLEAN_PATH,
    metrics_path: Path = DEFAULT_METRICS_PATH,
    figure_path: Path = DEFAULT_FIGURE_PATH,
) -> dict:
    """Train on 2015-2016 arrivals, evaluate on 2017 arrivals, save metrics + driver chart."""
    if not clean_csv_path.exists():
        run_cleaning_pipeline(output_path=clean_csv_path)
    df = _prepare(pd.read_csv(clean_csv_path))

    features = NUMERIC_FEATURES + CATEGORICAL_FEATURES
    assert not set(features) & set(LEAKAGE_COLUMNS), "Leakage column used as a feature"

    train = df[df["arrival_date_year"] <= 2016]
    test = df[df["arrival_date_year"] == 2017]

    model = Pipeline([
        ("prep", ColumnTransformer([
            ("num", StandardScaler(), NUMERIC_FEATURES),
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
        ])),
        ("clf", LogisticRegression(max_iter=2000)),
    ])
    model.fit(train[features], train[TARGET])
    scores = model.predict_proba(test[features])[:, 1]
    y_test = test[TARGET].to_numpy()

    # Business-friendly lift: how concentrated are cancellations among the riskiest 10%?
    top_decile_cut = np.quantile(scores, 0.90)
    top_mask = scores >= top_decile_cut
    baseline_rate = float(y_test.mean())
    top_decile_rate = float(y_test[top_mask].mean())

    metrics = {
        "train_rows_2015_2016": int(len(train)),
        "test_rows_2017": int(len(test)),
        "features_used": features,
        "excluded_leakage_columns": LEAKAGE_COLUMNS,
        "roc_auc": round(float(roc_auc_score(y_test, scores)), 4),
        "average_precision": round(float(average_precision_score(y_test, scores)), 4),
        "test_baseline_cancel_rate_pct": round(baseline_rate * 100, 2),
        "top_decile_cancel_rate_pct": round(top_decile_rate * 100, 2),
        "top_decile_lift": round(top_decile_rate / baseline_rate, 2),
    }

    # Odds ratios for the strongest drivers (per 1 std dev for numeric features)
    names = model.named_steps["prep"].get_feature_names_out()
    coefs = model.named_steps["clf"].coef_[0]
    drivers = (pd.DataFrame({"feature": names, "coef": coefs})
               .assign(odds_ratio=lambda d: np.exp(d["coef"]),
                       feature=lambda d: d["feature"].str.replace("num__", "").str.replace("cat__", ""))
               .reindex(columns=["feature", "coef", "odds_ratio"]))
    top = drivers.reindex(drivers["coef"].abs().sort_values(ascending=False).index).head(12)
    metrics["top_drivers_odds_ratio"] = {r.feature: round(float(r.odds_ratio), 3) for r in top.itertuples()}

    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    plot_df = top.sort_values("coef")
    fig, ax = plt.subplots(figsize=(10, 5.6), dpi=170)
    colors = ["#C1121F" if c > 0 else "#2A9D8F" for c in plot_df["coef"]]
    ax.barh(plot_df["feature"], plot_df["coef"], color=colors, height=0.6)
    ax.axvline(0, color="#5C677D", lw=1)
    ax.set_xlabel("Logistic regression coefficient (log-odds; red = raises cancellation risk)")
    ax.set_title(
        "Top Cancellation Risk Drivers (Trained 2015-16, Tested 2017)\n"
        f"ROC AUC: {metrics['roc_auc']:.2f}  |  Avg Precision: {metrics['average_precision']:.2f}  |  "
        f"Top-Decile Lift: {metrics['top_decile_lift']:.2f}x",
        fontsize=11, fontweight="bold", loc="left", pad=10,
    )
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    plt.tight_layout()
    figure_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(figure_path, bbox_inches="tight")
    plt.close(fig)

    return metrics


if __name__ == "__main__":
    print(json.dumps(train_and_evaluate(), indent=2))
