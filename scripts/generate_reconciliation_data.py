from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

source_file = ROOT / "warehouse/seeds/finance_performance.csv"
output_file = ROOT / "data/synthetic/gl_reconciliation_source.csv"

df = pd.read_csv(source_file)

source = df[
    [
        "record_id",
        "period_start",
        "business_segment",
        "revenue_usd",
        "operating_expense_usd",
    ]
].copy()

source = source.rename(
    columns={
        "revenue_usd": "source_revenue_usd",
        "operating_expense_usd": "source_operating_expense_usd",
    }
)

source["source_system"] = "SYNTHETIC_GL"
source["data_classification"] = "SYNTHETIC"

# Inject controlled discrepancies for reconciliation testing.
source.loc[source["record_id"].isin([5, 25, 65, 105]), "source_revenue_usd"] += 250000
source.loc[source["record_id"].isin([35, 85]), "source_operating_expense_usd"] -= 175000

# Simulate one missing source record.
source = source[source["record_id"] != 120]

# Simulate one duplicate source record.
duplicate = source[source["record_id"] == 130].copy()
source = pd.concat([source, duplicate], ignore_index=True)

source.to_csv(output_file, index=False)

print("Synthetic GL reconciliation source generated.")
print(f"Output: {output_file}")
print(f"Total source records: {len(source)}")
print(f"Unique record IDs: {source['record_id'].nunique()}")
print(f"Duplicate records: {source['record_id'].duplicated().sum()}")
print("Injected revenue discrepancies: 4")
print("Injected expense discrepancies: 2")
print("Injected missing records: 1")
print("Injected duplicate records: 1")
