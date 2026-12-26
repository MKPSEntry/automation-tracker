"""
Build the Tableau-ready CSV files from the clean tracker.

  data/tableau/improvements.csv     one row per improvement, with payback and adjusted hours
  data/tableau/monthly_savings.csv  one row per improvement per month it is saving time
  data/tableau/monthly_totals.csv   running totals by month (full and confidence-adjusted)

Assumptions (also shown on the dashboard):
  - Savings start the month AFTER launch.
  - Confidence weights: High 100%, Medium 75%, Low 50%. These are assumptions, not measurements.

Run from the project root:  python src/build_exports.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
AS_OF = "2026-12-01"
WEIGHTS = {"High": 1.0, "Medium": 0.75, "Low": 0.5}
MONTHS = pd.period_range("2026-01", "2027-06", freq="M")


def improvements_table(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["confidence_weight"] = out["confidence"].map(WEIGHTS)
    out["adjusted_hours_per_month"] = (out["hours_saved_per_month"] * out["confidence_weight"]).round(2)
    out["payback_months"] = (out["build_effort_hours"] / out["hours_saved_per_month"]).round(1)
    out["first_saving_month"] = (pd.to_datetime(out["launch_date"]).dt.to_period("M") + 1).astype(str)
    return out


def monthly_savings(imp: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, r in imp.iterrows():
        for m in MONTHS:
            if str(m) >= r["first_saving_month"]:
                rows.append({"month": str(m), "id": r["id"], "improvement": r["improvement"], "team": r["team"],
                             "type": r["type"], "status": r["status"], "confidence": r["confidence"],
                             "hours_saved": r["hours_saved_per_month"],
                             "adjusted_hours_saved": r["adjusted_hours_per_month"],
                             "is_projected": int(str(m) > AS_OF[:7])})
    return pd.DataFrame(rows)


def monthly_totals(ms: pd.DataFrame) -> pd.DataFrame:
    t = ms.groupby("month")[["hours_saved", "adjusted_hours_saved"]].sum().reindex([str(m) for m in MONTHS], fill_value=0)
    t.columns = ["hours_saved_in_month", "adjusted_hours_saved_in_month"]
    t["cumulative_hours"] = t["hours_saved_in_month"].cumsum().round(1)
    t["cumulative_adjusted_hours"] = t["adjusted_hours_saved_in_month"].cumsum().round(1)
    t["is_projected"] = (t.index > AS_OF[:7]).astype(int)
    return t.reset_index().rename(columns={"index": "month"})


def run():
    imp = improvements_table(pd.read_csv(ROOT / "data/clean/improvements.csv"))
    ms = monthly_savings(imp)
    out = ROOT / "data/tableau"
    out.mkdir(parents=True, exist_ok=True)
    imp.to_csv(out / "improvements.csv", index=False)
    ms.to_csv(out / "monthly_savings.csv", index=False)
    monthly_totals(ms).to_csv(out / "monthly_totals.csv", index=False)
    print(f"{len(imp)} improvements, {len(ms)} monthly rows")


if __name__ == "__main__":
    run()
