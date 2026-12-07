from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import streamlit as st
from sqlalchemy import text

ROOT = Path(__file__).resolve().parents[2]


def get_data_source() -> str:
    try:
        configured = st.secrets.get("DATA_SOURCE")
    except Exception:
        configured = None

    return str(
        configured or os.getenv("DATA_SOURCE", "postgres")
    ).strip().lower()


def is_csv_mode() -> bool:
    return get_data_source() == "csv"


def get_engine():
    from src.common.database import get_database_engine
    return get_database_engine()


def load_snapshot(filename: str) -> pd.DataFrame:
    path = ROOT / "data" / "demo" / filename

    if not path.is_file():
        raise FileNotFoundError(
            f"Missing demo file: {path}. "
            "Run python scripts/export_demo_data.py first."
        )

    df = pd.read_csv(path)

    date_columns = {
        "reporting_month",
        "quarter_start",
        "reporting_period",
        "changed_at",
        "created_at",
        "updated_at",
        "resolved_at",
    }

    for column in date_columns.intersection(df.columns):
        df[column] = pd.to_datetime(df[column], errors="coerce")

    return df


def fetch_data(query: str) -> pd.DataFrame:
    engine = get_engine()

    try:
        with engine.connect() as connection:
            return pd.read_sql_query(text(query), connection)
    finally:
        engine.dispose()


def load_monthly() -> pd.DataFrame:
    if is_csv_mode():
        return load_snapshot("finance_monthly.csv")

    return fetch_data("""
        SELECT *
        FROM marts.mart_cfo_finance_monthly
        ORDER BY reporting_month
    """)


def load_quarterly() -> pd.DataFrame:
    if is_csv_mode():
        return load_snapshot("finance_quarterly.csv")

    return fetch_data("""
        SELECT *
        FROM marts.mart_cfo_finance_quarterly
        ORDER BY quarter_start
    """)


def load_exceptions() -> pd.DataFrame:
    if is_csv_mode():
        return load_snapshot("exceptions.csv")

    return fetch_data("""
        SELECT *
        FROM audit.exception_issues
        ORDER BY
            CASE exception_severity
                WHEN 'HIGH' THEN 1
                WHEN 'MEDIUM' THEN 2
                ELSE 3
            END,
            issue_id
    """)


def load_reconciliation() -> pd.DataFrame:
    if is_csv_mode():
        return load_snapshot("reconciliation.csv")

    return fetch_data("""
        SELECT *
        FROM marts.mart_reconciliation_exceptions
        ORDER BY exception_severity, exception_record_id
    """)


def load_history() -> pd.DataFrame:
    if is_csv_mode():
        return load_snapshot("exception_history.csv")

    return fetch_data("""
        SELECT
            history_id,
            issue_id,
            action_type,
            changed_by,
            changed_at,
            old_values,
            new_values,
            change_comment
        FROM audit.exception_status_history
        ORDER BY changed_at DESC
    """)


def execute_update(query: str, parameters: dict) -> None:
    if is_csv_mode():
        raise RuntimeError(
            "Exception updates are disabled in CSV demo mode."
        )

    engine = get_engine()

    try:
        with engine.begin() as connection:
            connection.execute(text(query), parameters)
    finally:
        engine.dispose()

    fetch_data.clear()
    load_exceptions.clear()
    load_history.clear()


load_monthly = st.cache_data(ttl=300)(load_monthly)
load_quarterly = st.cache_data(ttl=300)(load_quarterly)
load_exceptions = st.cache_data(ttl=300)(load_exceptions)
load_reconciliation = st.cache_data(ttl=300)(load_reconciliation)
load_history = st.cache_data(ttl=300)(load_history)
fetch_data = st.cache_data(ttl=30)(fetch_data)
