"""
Checks for the automation tracker. Run from the project root:  python -m pytest
"""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import build_dashboard  # noqa: E402
import build_exports as bx  # noqa: E402
import clean_data  # noqa: E402
import generate_raw_data as gen  # noqa: E402


@pytest.fixture(scope="module")
def cleaned():
    raw, truth = gen.generate(seed=42)
    df, log = clean_data.clean(raw)
    return raw, truth, df, log


def test_raw_tracker_really_is_messy(cleaned):
    raw, truth, *_ = cleaned
    assert len(raw) == len(truth) + 1                       # one duplicate row
    assert raw["confidence"].isna().sum() == 3
    assert raw["team"].nunique() > truth["team"].nunique()
    assert raw["hours_saved_per_month"].map(lambda v: isinstance(v, str)).any()


def test_cleaning_recovers_the_truth(cleaned):
    _, truth, df, _ = cleaned
    assert df["id"].is_unique and len(df) == len(truth)
    t = truth.set_index("id").loc[df["id"]]
    c = df.set_index("id")
    for col in ["team", "type", "status", "launch_date", "monthly_volume", "minutes_saved_each", "build_effort_hours"]:
        assert (c[col].astype(str) == t[col].astype(str)).all(), col
    assert (c["hours_saved_per_month"] - t["hours_saved_per_month"]).abs().max() < 1e-9


def test_blank_confidence_is_cautiously_set_to_low_and_logged(cleaned):
    raw, truth, df, log = cleaned
    blank_ids = raw.loc[raw["confidence"].isna(), "id"]
    assert (df.set_index("id").loc[blank_ids, "confidence"] == "Low").all()
    assert log.set_index("rule").loc["Blank confidence set to Low (cautious)", "rows_affected"] == 3
    other = df[~df["id"].isin(blank_ids)].set_index("id")["confidence"]
    assert (other == truth.set_index("id").loc[other.index, "confidence"]).all()


def test_hours_equal_volume_times_minutes(cleaned):
    *_, df, _ = cleaned
    assert ((df["monthly_volume"] * df["minutes_saved_each"] / 60 - df["hours_saved_per_month"]).abs() < 0.1).all()


def test_status_matches_dates_relative_to_as_of(cleaned):
    *_, df, _ = cleaned
    live = df["status"] == "Live"
    assert (df.loc[live, "launch_date"] <= bx.AS_OF).all()
    assert (df.loc[~live, "launch_date"] > bx.AS_OF).all()


def test_savings_start_the_month_after_launch(cleaned):
    *_, df, _ = cleaned
    imp = bx.improvements_table(df)
    ms = bx.monthly_savings(imp)
    first = ms.groupby("id")["month"].min()
    for _, r in imp.iterrows():
        expected = (pd.Period(r["launch_date"][:7]) + 1)
        if expected <= bx.MONTHS[-1]:
            assert first[r["id"]] == str(expected)


def test_totals_add_up(cleaned):
    *_, df, _ = cleaned
    imp = bx.improvements_table(df)
    ms = bx.monthly_savings(imp)
    tot = bx.monthly_totals(ms)
    assert abs(tot["cumulative_hours"].iloc[-1] - ms["hours_saved"].sum()) < 0.5
    assert (tot["cumulative_adjusted_hours"] <= tot["cumulative_hours"] + 1e-9).all()
    assert tot["cumulative_hours"].is_monotonic_increasing


def test_payback_is_effort_over_monthly_saving(cleaned):
    *_, df, _ = cleaned
    imp = bx.improvements_table(df)
    assert ((imp["build_effort_hours"] / imp["hours_saved_per_month"]).round(1) == imp["payback_months"]).all()


def test_dashboard_is_self_contained_and_matches_the_data(cleaned):
    *_, df, _ = cleaned
    html = build_dashboard.build().read_text(encoding="utf-8")
    assert "Synthetic data" in html
    assert not re.search(r"(src|href)=[\"']https?://", html)          # no external files or libraries
    start = html.index("const DATA = ") + len("const DATA = ")
    end = html.index(";\n/*CALC-START*/")
    payload = json.loads(html[start:end])
    emb = pd.DataFrame(payload["rows"]).set_index("id")
    assert len(emb) == len(df)
    assert (emb["hours_saved_per_month"] == df.set_index("id")["hours_saved_per_month"]).all()


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_browser_calculation_matches_python(cleaned):
    *_, df, _ = cleaned
    html = build_dashboard.build().read_text(encoding="utf-8")
    calc = html[html.index("/*CALC-START*/"):html.index("/*CALC-END*/")]
    rows = json.loads(df.to_json(orient="records"))
    js = calc + f"""
const rows={json.dumps(rows)};const W={json.dumps(bx.WEIGHTS)};
const months=monthsList("2026-01","2027-06");
console.log(JSON.stringify(monthlySeries(rows,W,months).map(d=>[d.full,d.adj])));"""
    out = subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout
    got = json.loads(out)
    tot = bx.monthly_totals(bx.monthly_savings(bx.improvements_table(df)))
    for (full, adj), (_, r) in zip(got, tot.iterrows()):
        assert abs(full - r["cumulative_hours"]) < 0.5
        assert abs(adj - r["cumulative_adjusted_hours"]) < 0.5
