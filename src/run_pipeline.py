"""End-to-end reproducible analytics pipeline entrypoint."""

from __future__ import annotations

import json

from src.build_database import build_sqlite_database, run_analysis_queries
from src.data_cleaning import run_cleaning_pipeline
from src.eda_visualizations import generate_all_figures


def main() -> None:
    """Execute cleaning, SQLite loading + query verification, and figure generation."""
    print("1/3 Running data cleaning & feature engineering...")
    _, audit = run_cleaning_pipeline()
    print(json.dumps(audit, indent=2))

    print("\n2/3 Building SQLite database & validating analytical SQL queries...")
    db_path = build_sqlite_database()
    results = run_analysis_queries(db_path)
    print(f"Executed {len(results)} SQL queries successfully against {db_path}.")

    print("\n3/3 Generating publication-grade EDA figures...")
    figures = generate_all_figures()
    for fig_path in figures:
        print(f" - {fig_path}")

    print("\nPipeline finished successfully.")


if __name__ == "__main__":
    main()
