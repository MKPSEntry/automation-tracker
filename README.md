# Automation and Improvement Tracker

A self-contained dashboard that shows which process improvements and automations are live, the time they save, and how confident we are in each estimate. It is a rebuild of a tracker I keep in real life. **All improvements, volumes and savings here are invented**, and named generically.

**Open `dashboard/index.html` in any browser.** It needs no installation, internet connection or account.

## The question
How do you report the value of a programme of small improvements honestly, when "hours saved" is always an estimate?

## What is in the project
| Step | File | What it does |
|---|---|---|
| Raw data | `src/generate_raw_data.py` | A hand-kept style tracker with label variants, hours as text, two date formats, a duplicate and blank confidence ratings |
| Cleaning | `src/clean_data.py` | Logged rules; blank confidence becomes "Low" (cautious) and is logged |
| Exports | `src/build_exports.py` | Tableau-ready CSV files, with payback and confidence-adjusted hours |
| Dashboard | `src/build_dashboard.py` | Builds one HTML page with the data embedded; the filters recalculate every chart |
| Tests | `tests/test_pipeline.py` | 10 checks, including the browser calculation against Python |
| Tableau | `docs/tableau_guide.md` | Step-by-step guide to rebuild it in Tableau Public |
| Summary | `docs/portfolio_summary.md` | One-page write-up |

## How to run
1. `pip install -r requirements.txt`
2. `python src/generate_raw_data.py`
3. `python src/clean_data.py`
4. `python src/build_exports.py`
5. `python src/build_dashboard.py`
6. `python -m pytest`

## Tracker fields
Team helped, type (automation or process improvement), status (live, in build, planned), launch or target date, monthly volume, minutes saved each time, estimated hours saved per month, build effort in hours, **confidence** (high, medium or low) and how the estimate was made.

## Assumptions (shown on the dashboard)
- Hours saved = monthly volume x minutes saved each time. They are estimates, not measurements.
- Savings start the month after launch.
- The confidence-adjusted figure weights High at 100%, Medium at 75% and Low at 50%. These weights are assumptions.
- There is deliberately **no full-time-equivalent figure**: a saved hour is not always a reallocated hour, so converting it would imply more precision than the data supports.

## What the (invented) data shows
- 17 improvements are live, saving an estimated 316 hours a month. Just over half of that (169 hours) is rated high confidence.
- Applying the confidence weights gives 273 hours a month, so the headline is better shown as a range than as one number.
- Cumulative savings to date are about 2,230 estimated hours against about 1,000 hours of build effort on the live improvements.
- On these estimates every live improvement repays its build effort within seven months (median 4.1).
- Nine more improvements are in build or planned, worth about 112 hours a month if delivered on plan, and eight of the nine are rated low confidence (including some that had no rating and were set to Low, as the cleaning log shows).

## Hosting
The dashboard is a single file. To publish it on GitHub Pages, put `index.html` in the `docs/` folder of a repository (or its root) and turn on Pages in the repository settings. Nothing in it is loaded from elsewhere.

## Limitations
- Invented data, so the figures show what the dashboard can display, not what any real programme achieved.
- Estimates are not measured outcomes, and the dashboard does not track whether saved time was put to use.
- Work may move between teams rather than disappear, which a single "hours saved" figure can hide.

## Questions I would want challenged
- Who benefits from each improvement, and does any of them move work onto a particular role?
- Which of the estimates would I be comfortable defending to someone who tried to measure the saving?
