# Requirements map

This file maps every Anveshan 2026 rule and judging criterion that applies to this project to the evidence for it in the repository. Use it as the final checklist before each round.

Source: AIU, *Anveshan-2026 International Student Research Convention: Rules & Guidelines* (Research Division, AIU), and the MGM University notice dated 21 October 2026.

## 1. Eligibility and registration

| Rule | What it requires | Status / where |
|---|---|---|
| Eligibility | Bonafide full-time students (UG to PhD), institutional entry, under 30 on the registration date | Each member confirms; keep college ID cards for the venue |
| Team size (Guideline 5) | Up to 4 members: one principal investigator and up to 3 major contributors; only one lead presenter | Team of 3. Name the lead presenter to the organiser in advance (docs/12_TIMELINE_AND_ROLES.md) |
| Registration (Guideline 1) | Online registration on the ProjectSet Anveshan portal before the deadline | Done (registered as "UrbanMine") |
| Endorsement (Guideline 10a) | Project endorsed on the portal by the university Anveshan coordinator before the zonal date | Ask the MGMU coordinator to endorse after the university round |
| Category (Guidelines 4, 7) | One project per category per university goes to the zone | Preferred track: Interdisciplinary Research. Confirm with the coordinator |
| Fee (Guideline 10g) | INR 800 per student at the zonal level, paid to the host university | Budget in docs/07_COST_ANALYSIS.md |

## 2. Content rules for the project

| Rule | What it requires | How this project meets it | Where |
|---|---|---|---|
| Originality and groundwork (Guideline 3) | Original, new or innovative idea with exploration and groundwork that proves feasibility and shows impact | Prior art reviewed and the gap stated; working prototype; field data from local technicians; held-out evaluation against three baselines | docs/02_RELATED_WORK.md, docs/04_DATA_PROTOCOL.md, `scripts/evaluate.py` |
| Credit for reused work | Not a written rule, but needed for originality | All references and datasets credited; no third-party code copied | SOURCES.md |
| No funding (Guideline 6c) | Project not submitted for, or given, funding for its execution | Self-funded; declaration in docs/06_ETHICS_AND_SAFETY.md | |
| No identification marks (Guideline 6a) | Slides carry no student, institution, supervisor or mentor names | Slide checklist; charts from `scripts/figures.py` carry no names or logos | docs/10_PRESENTATION.md |
| Required slide content (Guideline 6b) | Problem statement, objectives, methodology, summary of major findings | Slide plan follows these headings | docs/01_PROBLEM_STATEMENT.md, docs/10_PRESENTATION.md |
| Format (Guidelines 6, 10b, 10c) | Podium presentation with PPT, may include a live demo or prototype; poster at the zonal round; 10 minutes total = 7 presenting + 3 Q&A | 7-minute script, poster layout, live demo script, offline backup | docs/10_PRESENTATION.md, docs/11_QA_PREP.md |
| Special assistance (Guideline 10e) | Request any extra equipment from the host coordinator at least 3 days ahead | Ask for a table and a power point for the demo laptop | docs/12_TIMELINE_AND_ROLES.md |
| Compliance (Guideline 20) | Breaking any rule can lead to disqualification | This file | |

## 3. Judging criteria (100 points; scalability breaks ties)

| Criterion | Weight | What judges look for | Evidence in this repo |
|---|---|---|---|
| Scientific thoughts and principles | 20 | A testable question, a sound method, honest results | Research question and hypotheses (docs/01); written analysis plan, fixed before results are seen (docs/05); held-out test split; three baselines; bootstrap intervals and exact tests; inter-rater ceiling; sensitivity analysis |
| Creativity | 20 | A new angle, not a copy | Compares four recovery routes per device instead of one buyback price; shows uncertainty and says "ask a technician" when unsure; checks itself against local quotes (docs/02) |
| Clarity of thought | 20 | A clear problem, method and conclusion | One-line problem; the four-route equation table; 7-minute script with one idea per slide (docs/03, docs/10) |
| Relevance to society | 20 | Who benefits and how | Owners get fair value; repair shops decide faster and more consistently; more devices reach reuse or authorised recyclers under the E-Waste Rules 2022 (docs/01, docs/08) |
| Cost effectiveness | 10 | Low cost for the result | Open-source software, existing laptop and phones, no hardware; prototype under the dossier's INR 500–2,000 estimate; near-zero cost per decision (docs/07) |
| Scope for commercialisation | 10 | A believable path to users and revenue | Customer segments, revenue hypotheses, willingness-to-pay questions asked in the field (docs/08) |
| Scalability (tie-breaker) | n/a | Can it grow beyond the demo | New city = a new price list; new device class = a new parts list; batch and API-ready code (docs/09) |

## 4. Study plan from the team dossier

| Dossier item | Where it is done |
|---|---|
| 20–30 consented device records | Collection sheet and `python -m urbanmine.checkup`; protocol in docs/04 |
| Condition, quotes, costs and technician recommendation recorded | `devices` and `price_list` columns (docs/04, data dictionary) |
| Separate development and test devices | `scripts/assign_splits.py` (stratified, seeded, never overwritten) |
| Simple baseline vs cost-aware model | B1, B2 and B3 in `urbanmine/baselines.py`, `urbanmine/ml_baseline.py` |
| Mean absolute valuation error, route agreement, decision time | `scripts/evaluate.py`, `scripts/timing_summary.py` |
| Limitations reported | docs/13_RISKS_AND_LIMITATIONS.md and README |
| No damaged-battery dismantling, no IMEI or personal data | docs/06_ETHICS_AND_SAFETY.md |
| No environmental savings claimed without a defensible method | The model reports money only; see docs/13 |
| Data-entry interface, decision engine, results dashboard | `app.py`, `urbanmine/model.py`, `scripts/figures.py` |
