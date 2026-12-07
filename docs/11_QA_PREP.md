# Questions judges are likely to ask

Fill the blanks with real results before the round. Keep each answer under 30 seconds.

## Science and method

1. **Why should we trust the technician as ground truth?**
   Technicians are the people who make this decision today, so they are the right reference for a decision-support tool. We also measured how often two technicians agree (__ % on __ phones); our model's agreement should be read against that ceiling.
2. **Only 20–30 phones: is that enough?**
   No for proving small differences; yes for a feasibility study. We fixed the analysis plan before looking at results, kept a held-out test set, and report intervals and exact tests rather than only point values.
3. **Did you tune the model on the test phones?**
   No. Three settings were tuned on dev phones only and then frozen. The split was assigned by a seeded script before analysis, and the plan's commit date is in the git history.
4. **Why not machine learning or deep learning?**
   We did test a regression (B3) trained on the same phones. With so few phones a model built on real costs generalises better and can be checked line by line by a technician. Result: ___.
5. **Where do the uncertainty ranges come from?**
   Each price and probability varies within a stated band; 2,000 simulated scenarios give a low, typical and high value and the chance each route is best.
6. **What was the model worst at?**
   Read from the confusion matrix: ___. Likely reasons: ___.
7. **Which inputs matter most?**
   The sensitivity analysis shows ___ and ___ flip the most decisions, so those are measured first in a new city.

## Creativity and novelty

8. **Cashify and others already price phones. What is new?**
   They give one as-is price because they are buying the phone. We price all four routes for the owner or shop, show uncertainty, and validated against local technicians.
9. **Hackathon projects do repair-or-recycle verdicts. How is this different?**
   We found none that values each route separately with local prices, shows uncertainty, and is tested against real quotes on held-out phones.

## Relevance

10. **Who benefits?**
    Owners get a fair price; repair shops make faster, more consistent decisions; more phones are reused, and the rest can go to authorised recyclers.
11. **Do you claim environmental savings?**
    No. We report money only, because we have no defensible method to convert decisions into emissions within this study. That is listed as future work.

## Cost and commercialisation

12. **What does it cost?**
    The prototype cost INR ___ (receipts in docs/07); it runs offline on an existing laptop, with near-zero cost per decision.
13. **Would anyone pay?**
    __ of __ shop owners we asked said ___ (field notes). A recycler-referral model does not need shops to pay at all.
14. **How do you keep prices current?**
    Monthly quotes from contributing shops; one price list serves the whole city.

## Scalability

15. **Can this work in another city or for laptops?**
    A new city needs a new price list and a short recalibration; a new device class needs a parts list. Route logic does not change.

## Ethics and practicalities

16. **What about privacy?**
    No IMEI, names, numbers or phone contents are recorded; shops and technicians are coded; consent comes first.
17. **Did you open phones?**
    No. All checks are external or in software, and damaged batteries are never handled.
18. **What did each member do?**
    Lead presenter answers from docs/12_TIMELINE_AND_ROLES.md, without naming the institution.
19. **What would you do with more time?**
    More phones and technicians, per-model prices, a shop pilot, Marathi and Hindi interface, photo-based screen grading.
20. **What is your main limitation?**
    Small sample from one city, and technicians themselves disagree. We state both on the slides.
