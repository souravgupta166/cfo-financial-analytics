import csv
import random
from datetime import date

random.seed(42)

OUTPUT_FILE = "warehouse/seeds/finance_performance.csv"

SEGMENTS = {
    "Consumer Banking": {
        "revenue": 2_200_000_000,
        "expense": 1_400_000_000,
        "provision": 350_000_000,
        "deposits": 1_100_000_000_000,
        "loans": 900_000_000_000,
        "aum": 150_000_000_000,
    },
    "Global Wealth & Investment Management": {
        "revenue": 1_300_000_000,
        "expense": 900_000_000,
        "provision": 20_000_000,
        "deposits": 250_000_000_000,
        "loans": 50_000_000_000,
        "aum": 1_600_000_000_000,
    },
    "Global Banking": {
        "revenue": 1_600_000_000,
        "expense": 800_000_000,
        "provision": 100_000_000,
        "deposits": 600_000_000_000,
        "loans": 450_000_000_000,
        "aum": 100_000_000_000,
    },
    "Global Markets": {
        "revenue": 1_800_000_000,
        "expense": 1_200_000_000,
        "provision": 50_000_000,
        "deposits": 50_000_000_000,
        "loans": 80_000_000_000,
        "aum": 20_000_000_000,
    },
}

FIELDS = [
    "record_id",
    "period_start",
    "business_segment",
    "revenue_usd",
    "operating_expense_usd",
    "provision_for_credit_losses_usd",
    "deposits_usd",
    "loans_usd",
    "assets_under_management_usd",
    "budget_revenue_usd",
]

rows = []
record_id = 1

for year in range(2024, 2027):
    for month in range(1, 13):
        if year == 2026 and month > 11:
            break

        period = date(year, month, 1)
        seasonal_factor = 1 + 0.025 * ((month % 4) - 1.5)

        for segment, base in SEGMENTS.items():
            growth = 1 + (year - 2024) * 0.045 + (month - 1) * 0.0015

            revenue = int(
                base["revenue"] * growth * seasonal_factor
                * random.uniform(0.96, 1.04)
            )

            expense = int(
                base["expense"] * growth
                * random.uniform(0.97, 1.03)
            )

            provision = int(
                base["provision"] * random.uniform(0.85, 1.20)
            )

            deposits = int(
                base["deposits"] * growth
                * random.uniform(0.99, 1.01)
            )

            loans = int(
                base["loans"] * growth
                * random.uniform(0.99, 1.01)
            )

            aum = int(
                base["aum"] * growth * seasonal_factor
                * random.uniform(0.97, 1.03)
            )

            budget_revenue = int(
                revenue * random.uniform(0.97, 1.04)
            )

            rows.append({
                "record_id": record_id,
                "period_start": period.isoformat(),
                "business_segment": segment,
                "revenue_usd": revenue,
                "operating_expense_usd": expense,
                "provision_for_credit_losses_usd": provision,
                "deposits_usd": deposits,
                "loans_usd": loans,
                "assets_under_management_usd": aum,
                "budget_revenue_usd": budget_revenue,
            })

            record_id += 1

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(rows)

print("Synthetic finance dataset generated successfully.")
print(f"Output file: {OUTPUT_FILE}")
print(f"Total records: {len(rows)}")
print(f"Business segments: {len(SEGMENTS)}")
print("Coverage: January 2024 - November 2026")
print("Data classification: SYNTHETIC")
