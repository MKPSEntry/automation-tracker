# Portfolio Summary: Automation and Improvement Tracker

*Draft in my own voice. Please review before publishing.*

## Overview
- A dashboard for a programme of process improvements and automations, rebuilt from a tracker I keep in real life, using invented data so nothing confidential is shown.
- It answers three questions: what is live, what time does it save, and how sure are we?
- Skills shown: Python (pandas), data cleaning with logged rules, automated tests, a hand-built interactive dashboard (HTML, JavaScript and SVG) and a Tableau version for comparison.

## What I found (invented data)
- 17 improvements are live, saving an estimated 316 hours a month, of which around 169 hours are rated high confidence.
- Weighting each estimate by confidence gives 273 hours a month, so I show the headline as a range rather than one number.
- Cumulative savings to date are about 2,230 estimated hours against around 1,000 hours of build effort, and every live improvement repays its build effort within seven months on these estimates.
- Nine more improvements are in build or planned. Together they are worth around 112 hours a month if delivered on plan, although eight of the nine are rated low confidence, which is the cautious reading of ratings that were missing.

## How I built it
- Started with a deliberately messy, hand-kept style tracker and cleaned it with a logged script, treating missing confidence cautiously as "Low" rather than guessing.
- Built one self-contained HTML page with the data embedded, so it can be shared without any account or software.
- Tested that the browser calculations match the Python ones, and that the page loads nothing from outside.
- Left out a full-time-equivalent figure on purpose, as it would imply more certainty than an estimate of hours can support.

## Results and Reflections
- **What worked.** Putting a confidence rating on every estimate changed the conversation from "how many hours?" to "how sure are we?", and showing a range felt more honest than a single total.
- **What I was pleased with.** The dashboard is one file with no dependencies, and its numbers are tested against an independent calculation.
- **What I would do differently.** On reflection, I would record actual measured savings alongside the estimates after launch, so that confidence ratings could be checked against what really happened.
- **A question I would ask others.** Hours saved can hide who benefits and where work moves to, so it is worth asking which roles gain time, and whether any improvement shifts work onto someone else.
