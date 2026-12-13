"""End-to-end reproducible analytics pipeline entrypoint."""

from __future__ import annotations

import json

from src.build_database import build_sqlite_database, run_analysis_queries
from src.cancellation_model import train_and_evaluate
from src.dashboard import render_dashboard
from src.data_cleaning import run_cleaning_pipeline
from src.eda_visualizations import generate_all_figures


def main() -> None:
    """Execute cleaning, SQLite loading, visual generation, dashboard, and baseline model."""
    print("1/5 Running data cleaning & feature engineering...")
    _, audit = run_cleaning_pipeline()
    print(json.dumps(audit, indent=2))

    print("\n2/5 Building SQLite database & validating analytical SQL queries...")
    db_path = build_sqlite_database()
    results = run_analysis_queries(db_path)
    print(f"Executed {len(results)} SQL queries successfully against {db_path}.")

    print("\n3/5 Generating publication-grade EDA figures...")
    figures = generate_all_figures()
    for fig_path in figures:
        print(f" - {fig_path}")

    print("\n4/5 Rendering corrected executive dashboard...")
    dash_path = render_dashboard()
    print(f" - {dash_path}")

    print("\n5/5 Training & evaluating leakage-free baseline cancellation model...")
    metrics = train_and_evaluate()
    print(
        f"ROC AUC (2017 holdout): {metrics['roc_auc']:.4f} | "
        f"Top-decile lift: {metrics['top_decile_lift']:.2f}x"
    )

    print("\nPipeline finished successfully.")


if __name__ == "__main__":
    main()
