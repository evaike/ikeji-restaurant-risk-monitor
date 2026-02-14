import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

def generate_dataset():
    branches = ["Branch A", "Branch B", "Branch C"]
    shifts = ["AM", "PM", "NIGHT"]

    start_date = datetime(2025, 8, 1)
    end_date = datetime(2026, 1, 31)

    rows = []
    current = start_date

    while current <= end_date:
        is_weekend = current.weekday() >= 5

        for branch in branches:
            branch_factor = {"Branch A": 1.05, "Branch B": 0.95, "Branch C": 1.00}[branch]
            day_factor = 1.25 if is_weekend else 1.0

            for shift in shifts:
                shift_factor = {"AM": 0.8, "PM": 1.1, "NIGHT": 0.6}[shift]

                revenue = max(300, np.random.normal(1800 * day_factor * branch_factor * shift_factor, 250))

                food_cost_pct = np.clip(np.random.normal(0.34, 0.04), 0.25, 0.50)
                cogs = revenue * food_cost_pct

                voids = np.random.poisson(1)
                refunds = np.random.poisson(1 if is_weekend else 0)
                discounts = np.random.poisson(2)

                inventory_expected = cogs * np.random.normal(1.02, 0.03)
                inventory_actual = inventory_expected * np.random.normal(1.00, 0.05)

                staff_id = f"{branch.replace(' ', '')}_S{np.random.randint(1,15):02d}"

                rows.append({
                    "date": current.date().isoformat(),
                    "branch": branch,
                    "shift": shift,
                    "staff_id": staff_id,
                    "revenue": round(revenue, 2),
                    "cogs": round(cogs, 2),
                    "food_cost_pct": round(cogs / revenue, 4),
                    "voids": int(voids),
                    "refunds": int(refunds),
                    "discounts": int(discounts),
                    "inventory_expected": round(inventory_expected, 2),
                    "inventory_actual": round(inventory_actual, 2),
                })

        current += timedelta(days=1)

    df = pd.DataFrame(rows)

    # Inject realistic anomalies (profit leakage patterns)
    # Branch B food cost spike (portion/supplier issue)
    mask = (df["branch"] == "Branch B") & (df["date"] >= "2025-11-01") & (df["date"] <= "2025-11-30")
    df.loc[mask, "cogs"] = df.loc[mask, "cogs"] * 1.18
    df.loc[mask, "food_cost_pct"] = (df.loc[mask, "cogs"] / df.loc[mask, "revenue"]).round(4)

    # One staff member with unusual voids (possible abuse)
    suspect_staff = df["staff_id"].value_counts().index[3]
    mask2 = (df["staff_id"] == suspect_staff) & (df["shift"] == "PM")
    df.loc[mask2, "voids"] = df.loc[mask2, "voids"] + np.random.poisson(3, size=mask2.sum())

    # Branch A inventory variance increases in December (shrinkage)
    mask3 = (df["branch"] == "Branch A") & (df["date"] >= "2025-12-01") & (df["date"] <= "2025-12-31")
    df.loc[mask3, "inventory_actual"] = df.loc[mask3, "inventory_expected"] * np.random.normal(1.08, 0.05, size=mask3.sum())

    # Derived metrics
    df["gross_profit"] = (df["revenue"] - df["cogs"]).round(2)
    df["inventory_variance"] = (df["inventory_actual"] - df["inventory_expected"]).round(2)
    df["inventory_variance_pct"] = (
        (df["inventory_variance"] / df["inventory_expected"])
        .replace([np.inf, -np.inf], np.nan)
        .fillna(0)
        .round(4)
    )

    os.makedirs("data", exist_ok=True)
    df.to_csv("data/restaurant_data.csv", index=False)
    print("Dataset created: data/restaurant_data.csv")

if __name__ == "__main__":
    generate_dataset()
