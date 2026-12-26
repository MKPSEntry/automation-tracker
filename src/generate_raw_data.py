"""
Generate a synthetic, deliberately messy automation tracker.

All improvements, teams' volumes and savings are invented, and named generically.
No real change numbers, systems or figures are used.

The tracker is the sort of thing kept by hand, so it has the faults hand-kept
trackers have: label variants, hours stored as text ("~12 hrs"), two date
formats, a duplicated row and some blank confidence ratings.

Outputs (data/raw/):  tracker_raw.csv, truth_tracker.csv (correct values, for tests only)

Run from the project root:  python src/generate_raw_data.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
AS_OF = "2026-12-01"

# id, improvement, team, type, status, launch or target date, volume per month, minutes saved each,
# build effort (hours), confidence, basis of the estimate
ITEMS = [
    ("Scheduled batch release of orders to the warehouse", "Warehouse", "Automation", "Live", "2026-02-09", 4300, 0.9, 120, "High", "Orders per month x minutes saved per order"),
    ("Single-step pick and pack for small orders", "Warehouse", "Process improvement", "Live", "2026-05-18", 650, 1.5, 40, "Medium", "Small orders per month x minutes saved per order"),
    ("Suggested stock moves for replenishment", "Warehouse", "Automation", "Live", "2026-07-06", 120, 6, 60, "Medium", "Stock moves per month x minutes saved per move"),
    ("Returns restock reminder email", "Warehouse", "Automation", "In build", "2027-01-18", 140, 3, 25, "Low", "Returns per month x minutes saved per return"),
    ("Cycle count schedule by item class", "Warehouse", "Process improvement", "Live", "2026-10-12", 40, 12, 50, "Medium", "Counts per month x minutes saved per count"),
    ("Automatic print of packing documents", "Warehouse", "Automation", "Planned", "2027-03-01", 4300, 0.4, 70, "Low", "Orders per month x minutes saved per order"),
    ("Automatic order confirmation emails", "Sales and Information", "Automation", "Live", "2026-01-19", 1800, 2, 35, "High", "Orders per month x minutes saved per order"),
    ("Order cancellation notification", "Sales and Information", "Automation", "Live", "2026-06-22", 110, 4, 30, "High", "Cancellations per month x minutes saved each"),
    ("Online ordering for selected trade customers", "Sales and Information", "Process improvement", "Live", "2026-09-14", 220, 8, 200, "Medium", "Orders per month x minutes saved per order"),
    ("Standard quote-to-order template", "Sales and Information", "Process improvement", "Live", "2026-03-16", 90, 10, 20, "Medium", "Quotes per month x minutes saved per quote"),
    ("Address check at order entry", "Sales and Information", "Automation", "In build", "2027-02-01", 300, 3, 45, "Low", "Corrected orders per month x minutes saved each"),
    ("Enquiry triage rules in the shared inbox", "Sales and Information", "Process improvement", "Planned", "2027-04-12", 800, 1.5, 30, "Low", "Enquiries per month x minutes saved per enquiry"),
    ("Purchase order approval routing with absence cover", "Buying and Merchandising", "Automation", "Live", "2026-11-02", 260, 5, 110, "Medium", "Purchase orders per month x minutes saved each"),
    ("Amend expected dates without re-approval", "Buying and Merchandising", "Process improvement", "Live", "2026-11-16", 180, 4, 55, "Medium", "Amendments per month x minutes saved each"),
    ("Automatic status change for discontinued items", "Buying and Merchandising", "Automation", "In build", "2027-01-11", 60, 10, 65, "Medium", "Items per month x minutes saved per item"),
    ("Supplier delivery chaser emails", "Buying and Merchandising", "Automation", "Live", "2026-04-27", 150, 6, 40, "Low", "Chasers per month x minutes saved per chaser"),
    ("Self-service monthly sales report", "Buying and Merchandising", "Automation", "Live", "2026-08-03", 4, 180, 80, "High", "Reports per month x minutes saved per report"),
    ("Chargeback handling workflow", "Finance", "Process improvement", "Live", "2026-09-28", 25, 20, 45, "Medium", "Chargebacks per month x minutes saved each"),
    ("Approval for new suppliers and bank detail changes", "Finance", "Automation", "In build", "2027-01-25", 35, 15, 90, "Medium", "Changes per month x minutes saved each"),
    ("Bank reconciliation matching rules", "Finance", "Automation", "Live", "2026-03-30", 1500, 0.5, 60, "High", "Transactions per month x minutes saved each"),
    ("Month-end accrual template", "Finance", "Process improvement", "Live", "2026-06-01", 1, 480, 24, "High", "Month-ends x minutes saved per month-end"),
    ("Payment run checklist", "Finance", "Process improvement", "Planned", "2027-02-15", 4, 90, 12, "Low", "Payment runs per month x minutes saved per run"),
    ("Weekly status report template", "General Operations", "Process improvement", "Live", "2026-02-23", 4, 75, 10, "High", "Reports per month x minutes saved per report"),
    ("Change request intake form", "General Operations", "Process improvement", "Live", "2026-08-17", 12, 45, 20, "Medium", "Requests per month x minutes saved per request"),
    ("Training record updates from the learning platform", "General Operations", "Automation", "Planned", "2027-05-10", 150, 5, 85, "Low", "Records per month x minutes saved per record"),
    ("Meeting actions logged automatically", "General Operations", "Automation", "In build", "2027-02-08", 20, 12, 30, "Low", "Actions per month x minutes saved each"),
]
COLUMNS = ["improvement", "team", "type", "status", "launch_date", "monthly_volume", "minutes_saved_each",
           "build_effort_hours", "confidence", "estimate_basis"]


def build_truth() -> pd.DataFrame:
    df = pd.DataFrame(ITEMS, columns=COLUMNS)
    df.insert(0, "id", [f"IMP-{i + 1:03d}" for i in range(len(df))])
    df["hours_saved_per_month"] = (df["monthly_volume"] * df["minutes_saved_each"] / 60).round(1)
    return df


def make_messy(truth: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    d = truth.copy()
    team_variants = {
        "Warehouse": ["Warehouse", "warehouse", "Warehouse team"],
        "Sales and Information": ["Sales and Information", "Sales & Information", "Sales and info"],
        "Buying and Merchandising": ["Buying and Merchandising", "Buying & Merch", "buying and merchandising"],
        "Finance": ["Finance", "finance ", "FINANCE"],
        "General Operations": ["General Operations", "General Ops", "general operations"],
    }
    d["team"] = [rng.choice(team_variants[t]) if rng.random() < 0.35 else t for t in truth["team"]]
    status_variants = {"Live": ["Live", "live ", "LIVE", "Launched"], "In build": ["In build", "In Build", "in-build"],
                       "Planned": ["Planned", "planned", "Planned "]}
    d["status"] = [rng.choice(status_variants[s]) if rng.random() < 0.35 else s for s in truth["status"]]
    d["type"] = [t.lower() if rng.random() < 0.15 else t for t in truth["type"]]

    dates = pd.to_datetime(truth["launch_date"])
    uk = rng.random(len(d)) < 0.30
    d["launch_date"] = np.where(uk, dates.dt.strftime("%d/%m/%Y"), dates.dt.strftime("%Y-%m-%d"))

    hrs = truth["hours_saved_per_month"]
    d["hours_saved_per_month"] = [
        rng.choice([f"{h}", f"{h} hrs", f"~{h}", f"{h}h"]) if rng.random() < 0.40 else h for h in hrs]

    blank = rng.choice(len(d), 3, replace=False)
    d.loc[blank, "confidence"] = np.nan
    d["confidence"] = [c.lower() if isinstance(c, str) and rng.random() < 0.2 else c for c in d["confidence"]]

    dup = d.sample(1, random_state=3)
    return pd.concat([d, dup]).sample(frac=1, random_state=5).reset_index(drop=True)


def generate(seed: int = SEED):
    rng = np.random.default_rng(seed)
    truth = build_truth()
    return make_messy(truth, rng), truth


if __name__ == "__main__":
    raw, truth = generate()
    (ROOT / "data/raw").mkdir(parents=True, exist_ok=True)
    raw.to_csv(ROOT / "data/raw/tracker_raw.csv", index=False)
    truth.to_csv(ROOT / "data/raw/truth_tracker.csv", index=False)
    print(f"{len(raw)} raw rows ({len(truth)} real improvements)")
