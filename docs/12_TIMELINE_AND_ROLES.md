# Timeline and roles

## Key dates

| Date | Event | Note |
|---|---|---|
| 5 Dec 2026 | Registration | Done |
| 11 Dec 2026 | Department analysis round | Format to confirm with the coordinator |
| 15 Dec 2026 | University round, MGM University | The event poster once said 12 Dec; confirm with the coordinator |
| After the university round | Coordinator endorses the project on the portal | Required before the zonal round (Guideline 10a) |
| 3 days before the zonal round | Request any special equipment from the host coordinator | Guideline 10e |
| 7–8 Jan 2027 | West Zone round, KBC North Maharashtra University, Jalgaon | Poster plus podium |

## Plan to the university round

| Day | Work | Output |
|---|---|---|
| Tue 8 Dec | Confirm dates and the 11 Dec format; native-speaker check of the Hindi and Marathi consent forms; fill working prices on the scenario cards where known; print cards, consent forms and quote sheets | Printed field kit |
| Wed 9 Dec | Field day: 2–3 local shops and one Xiaomi or Samsung service centre. Local price for every part (new, used, labour); as-is discount survey; technicians rate the scenario cards alone; record real phones with consent | `price_list.csv`, `asis_survey.csv`, rating sheets, first devices |
| Thu 10 Dec | Enter data; `assign_splits.py`; calibrate on dev only (with `--asis-survey`); sensitivity; build the 11 Dec deck | Pilot numbers, deck |
| Fri 11 Dec | Department round: channel finding, worked example, pilot numbers presented as pilot | |
| Sat 12 – Mon 14 Dec | Reach 10–15 real phones and 15–20 cards rated by at least two technicians; timing study on 8–10 phones; recycler list; `make all` once on the locked test set; freeze figures; rehearse 7 min plus Q&A | `results/`, figures, filled docs/07 |
| Tue 15 Dec | University round | |

## Roles for a team of three

The team dossier suggested four roles; with three members, presentation duties are shared.

| Role | Member | Owns |
|---|---|---|
| Model and evaluation lead | Member A | Price list entry, calibration, evaluation, statistics, sensitivity, the `urbanmine/` package and scripts |
| Front end and demo lead | Member B | `app.py` and the demo screen, offline backup of the demo |
| Field and analysis lead | Member C | Shops and technicians, consent, scenario cards, as-is survey, timing study, figures, poster |
| Lead presenter | Choose one; confirm with the organiser in advance | Story, timing, first answer in Q&A |

Every member should be able to run the demo and answer docs/11.

## After the university round, if selected

- Add phones and a second city if possible; re-run the full plan with the new phones as an extra test set.
- Run a one-week pilot in one shop.
- Prepare the zonal poster (docs/10) and print it.
- Pay the zonal fee and confirm travel to Jalgaon.
