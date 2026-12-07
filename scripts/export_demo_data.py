from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.common.database import get_database_engine


EXPORTS = {
    "finance_monthly.csv": """
        SELECT *
        FROM marts.mart_cfo_finance_monthly
        ORDER BY reporting_month
    """,
    "finance_quarterly.csv": """
        SELECT *
        FROM marts.mart_cfo_finance_quarterly
        ORDER BY quarter_start
    """,
    "exceptions.csv": """
        SELECT *
        FROM audit.exception_issues
        ORDER BY issue_id
    """,
    "reconciliation.csv": """
        SELECT *
        FROM marts.mart_reconciliation_exceptions
        ORDER BY exception_severity, exception_record_id
    """,
    "exception_history.csv": """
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
    """,
}


def main():
    output_dir = ROOT / "data" / "demo"
    output_dir.mkdir(parents=True, exist_ok=True)

    engine = get_database_engine()

    try:
        for filename, query in EXPORTS.items():
            df = pd.read_sql_query(query, engine)
            output_file = output_dir / filename
            df.to_csv(output_file, index=False)

            print(
                f"Created {filename}: "
                f"{len(df)} rows, {len(df.columns)} columns"
            )
    finally:
        engine.dispose()

    print("\nAll reporting snapshots exported successfully.")


if __name__ == "__main__":
    main()
