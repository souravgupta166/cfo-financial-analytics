import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, inspect, text

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

database_url = os.getenv("DATABASE_URL")

if not database_url:
    raise RuntimeError("DATABASE_URL is missing from .env")

engine = create_engine(database_url, pool_pre_ping=True)

with engine.connect() as connection:
    result = connection.execute(
        text("SELECT current_database(), current_user, version()")
    ).fetchone()

    print("DATABASE:", result[0])
    print("USER:", result[1])
    print("CONNECTION: SUCCESS")

    schemas = inspect(engine).get_schema_names()
    print("\nAVAILABLE SCHEMAS:")
    for schema in schemas:
        print("-", schema)

engine.dispose()
