"""Build SQLite analytical database from cleaned CSV and execute SQL validation."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

from src.data_cleaning import DEFAULT_CLEAN_PATH, REPO_ROOT, run_cleaning_pipeline

DEFAULT_DB_PATH = REPO_ROOT / "data" / "processed" / "hotel_bookings.db"
SCHEMA_SQL_PATH = REPO_ROOT / "sql" / "01_schema_and_validation.sql"
ANALYSIS_SQL_PATH = REPO_ROOT / "sql" / "02_business_analysis_queries.sql"


def _split_sql_statements(sql_text: str) -> list[str]:
    """Split a SQL script into individual non-empty statements."""
    statements: list[str] = []
    current: list[str] = []
    for line in sql_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("--") or not stripped:
            continue
        current.append(line)
        if stripped.endswith(";"):
            stmt = "\n".join(current).strip()
            if stmt:
                statements.append(stmt)
            current = []
    leftover = "\n".join(current).strip()
    if leftover:
        statements.append(leftover)
    return statements


def build_sqlite_database(
    clean_csv_path: Path = DEFAULT_CLEAN_PATH,
    db_path: Path = DEFAULT_DB_PATH,
    schema_sql_path: Path = SCHEMA_SQL_PATH,
) -> Path:
    """Create SQLite schema and load cleaned hotel bookings data."""
    if not clean_csv_path.exists():
        run_cleaning_pipeline(output_path=clean_csv_path)

    df_clean = pd.read_csv(clean_csv_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    schema_sql = schema_sql_path.read_text(encoding="utf-8")
    # Split DDL into pre-load (DROP/CREATE TABLE) and post-load (INDEX/VIEW)
    statements = _split_sql_statements(schema_sql)
    pre_load = [s for s in statements if "CREATE INDEX" not in s.upper() and "VIEW" not in s.upper()]
    post_load = [s for s in statements if s not in pre_load]

    with sqlite3.connect(db_path) as conn:
        for stmt in pre_load:
            conn.execute(stmt)
        df_clean.to_sql("bookings", conn, if_exists="append", index=False, chunksize=5000)
        for stmt in post_load:
            conn.execute(stmt)
        conn.commit()

    return db_path


def run_analysis_queries(
    db_path: Path = DEFAULT_DB_PATH,
    analysis_sql_path: Path = ANALYSIS_SQL_PATH,
) -> list[tuple[str, pd.DataFrame]]:
    """Execute all analytical SELECT statements and return DataFrames."""
    sql_text = analysis_sql_path.read_text(encoding="utf-8")
    statements = _split_sql_statements(sql_text)
    results: list[tuple[str, pd.DataFrame]] = []

    with sqlite3.connect(db_path) as conn:
        for idx, stmt in enumerate(statements, start=1):
            df_res = pd.read_sql_query(stmt, conn)
            results.append((f"Q{idx}", df_res))
    return results


if __name__ == "__main__":
    db_file = build_sqlite_database()
    print(f"SQLite database built at: {db_file}")
    query_outputs = run_analysis_queries(db_file)
    for name, df_out in query_outputs:
        print(f"\n=== {name} ({len(df_out)} rows) ===")
        print(df_out.to_string(index=False))
