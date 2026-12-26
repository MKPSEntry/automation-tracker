"""
Clean the raw tracker into one tidy row per improvement, with a log of each rule.

Missing confidence is set to "Low" (the cautious choice) and logged, not hidden.

Run from the project root:  python src/clean_data.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

TEAMS = {
    "warehouse": "Warehouse", "warehouse team": "Warehouse",
    "sales and information": "Sales and Information", "sales & information": "Sales and Information",
    "sales and info": "Sales and Information",
    "buying and merchandising": "Buying and Merchandising", "buying & merch": "Buying and Merchandising",
    "finance": "Finance",
    "general operations": "General Operations", "general ops": "General Operations",
}
STATUSES = {"live": "Live", "launched": "Live", "in build": "In build", "in-build": "In build", "planned": "Planned"}
TYPES = {"automation": "Automation", "process improvement": "Process improvement"}
CONFIDENCE = {"high": "High", "medium": "Medium", "low": "Low"}


def _map(series: pd.Series, mapping: dict, log, label: str) -> pd.Series:
    key = series.astype(str).str.strip().str.lower()
    out = key.map(mapping)
    assert out.notna().all(), f"{label}: unrecognised value(s) {sorted(series[out.isna()].unique())}"
    log.append((f"{label} labels standardised", int((out != series).sum())))
    return out


def clean(raw: pd.DataFrame):
    log = []
    df = raw.copy()

    n = len(df)
    df = df.drop_duplicates(subset="id")
    log.append(("Duplicate rows removed", n - len(df)))

    df["team"] = _map(df["team"], TEAMS, log, "Team")
    df["status"] = _map(df["status"], STATUSES, log, "Status")
    df["type"] = _map(df["type"], TYPES, log, "Type")

    blank = df["confidence"].isna()
    df.loc[blank, "confidence"] = "Low"
    df["confidence"] = _map(df["confidence"], CONFIDENCE, log, "Confidence")
    log.append(("Blank confidence set to Low (cautious)", int(blank.sum())))

    text = df["hours_saved_per_month"].astype(str)
    messy = text.str.contains(r"[~a-zA-Z]")
    df["hours_saved_per_month"] = pd.to_numeric(text.str.replace(r"[^0-9.]", "", regex=True))
    log.append(("Hours stored as text converted to numbers", int(messy.sum())))

    uk = df["launch_date"].astype(str).str.contains("/")
    iso = pd.to_datetime(df["launch_date"], format="%Y-%m-%d", errors="coerce")
    ukd = pd.to_datetime(df["launch_date"], format="%d/%m/%Y", errors="coerce")
    df["launch_date"] = iso.fillna(ukd).dt.strftime("%Y-%m-%d")
    assert df["launch_date"].notna().all()
    log.append(("Day-first dates converted", int(uk.sum())))

    # consistency check: stated hours should match volume x minutes
    calc = df["monthly_volume"] * df["minutes_saved_each"] / 60
    assert ((df["hours_saved_per_month"] - calc).abs() < 0.1).all(), "hours do not match volume x minutes"

    df = df.sort_values("id").reset_index(drop=True)
    return df, pd.DataFrame(log, columns=["rule", "rows_affected"])


if __name__ == "__main__":
    raw = pd.read_csv(ROOT / "data/raw/tracker_raw.csv")
    df, log = clean(raw)
    (ROOT / "data/clean").mkdir(parents=True, exist_ok=True)
    df.to_csv(ROOT / "data/clean/improvements.csv", index=False)
    log.to_csv(ROOT / "data/clean/cleaning_log.csv", index=False)
    print(log.to_string(index=False))
