# Ethics, privacy and safety

## Principles

1. Consent comes first; no consent, no record.
2. Record the device, never the person.
3. Nobody is put at risk by handling damaged phones.
4. Claim only what the data shows.

## Consent text (read aloud or show before recording)

> We are students doing a research project on how to get the most value out of used and damaged phones. We would like to note down your phone's model and condition, and ask a technician what it is worth. We will not record your name, phone number, IMEI or anything stored on the phone, and we will not open or keep the phone. The notes will be used only for this project and may appear as numbers in our presentation. You can say no, or ask us to delete the record later by quoting this device ID: ____. Do you agree?

Record `consent_given = yes` only after a clear yes. Draft Marathi and Hindi versions are in `docs/consent_mr.md` and `docs/consent_hi.md`; have a native speaker check them before the field visit.

For shops and technicians: ask permission before recording prices or opinions, and record them only as codes (S1, T1). If a shop asks not to be included, do not include it.

## Privacy

- Never record IMEI, serial numbers, phone numbers, owner names, photos of the screen content or account details.
- Do not unlock or browse a phone. If a check needs the phone unlocked (battery health), the owner does it.
- Shop and technician identities stay as codes in the data, in the code and on the slides.
- Real data files (`data/devices.csv`, `data/price_list.csv`, `data/recyclers.csv`, `data/timing.csv`) are excluded from git by `.gitignore`. Share them only within the team.
- Delete a record on request using its device ID.

## Physical safety

- Do not dismantle, puncture, bend, heat or charge a phone with a swollen, damaged or leaking battery. Note it and stop.
- No dismantling is needed for this project; all checks are external or in software.
- Water-damaged phones: do not power them on just to test; record `powers_on` as the owner reports it.
- Any phone found with a swollen battery should go to an authorised collection point, not a dustbin.

## Honesty in claims

- The model reports money only. Do not claim CO₂ saved, kilograms diverted or "lives impacted" without a defensible method and data.
- Placeholder prices and synthetic data are never presented as results.
- Do not imply that UrbanMine replaces a technician; it supports one, and it says so when it is unsure.

## Declaration of no funding (Anveshan Guideline 6c)

This project has not been submitted to any agency for funding and has not received funding for its execution. All costs are borne by the team (docs/07_COST_ANALYSIS.md).

## Credit

Every outside source, dataset and idea is listed in SOURCES.md. No third-party code is copied into this repository.
