from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
import os

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

database_url = os.getenv("DATABASE_URL")
if not database_url:
    raise RuntimeError("DATABASE_URL is missing from .env")

file_path = ROOT / "data/synthetic/gl_reconciliation_source.csv"
df = pd.read_csv(file_path, parse_dates=["period_start"])

engine = create_engine(database_url, pool_pre_ping=True)

try:
    with engine.begin() as connection:
        connection.execute(
            text("DROP TABLE IF EXISTS raw.gl_reconciliation_source")
        )

    df.to_sql(
        name="gl_reconciliation_source",
        con=engine,
        schema="raw",
        if_exists="replace",
        index=False,
        method="multi",
        chunksize=500,
    )

    with engine.connect() as connection:
        count = connection.execute(
            text("SELECT COUNT(*) FROM raw.gl_reconciliation_source")
        ).scalar_one()

    print("Reconciliation source loaded successfully.")
    print(f"Rows loaded: {count}")
    print("Table: raw.gl_reconciliation_source")

finally:
    engine.dispose()
