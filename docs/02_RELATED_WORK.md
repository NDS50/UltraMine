# Related work and the gap

Reference numbers point to SOURCES.md.

## What already exists

| Group | Examples | What they do | What they leave out |
|---|---|---|---|
| Rules of thumb | Swappa fifty-percent rule [11]; carrier 20–30 % rule [12] | Repair if the bill is under a share of the replacement price | Only two routes; ignore parts and recycling; no uncertainty |
| Questionnaire buyback | Cashify [9], Cashkr [10] | Condition questions lead to a single as-is price | Only one route (they buy the phone); national prices; no repair or parts value shown to the owner |
| Kiosks and trade-in software | ecoATM [4–8]; Blancco, nSys, PhoneCheck [48–50] | Automated diagnostics and grading, then a price | Closed source; built for the buyer's margin; one price per device |
| Hackathon projects | TechExtract, REBYTE, EcoVision, CHAKRIX, EcoMarket, ScrapMitra, E-Zero [13–19] | Photo or questions lead to a repair / recycle verdict or a value range | Demos without validation against real quotes; values not split by route; no uncertainty |
| Open data and code | Open Repair data [20–24]; ReCell price data [25]; SSGD and crack datasets [26–27]; Fairphone Checkup [28] | Repair outcomes, used-price prediction, screen defects, diagnostics | Each covers one input, not the decision |
| Research | Routing end-of-life phones with multi-criteria optimisation [29]; OR-based repair / reuse / cannibalisation routing [51]; value from images [30]; value leakage from not repairing [31]; refurbished price prediction [33]; screen grading [34]; Mumbai repair-shop field study [35] | Models and evidence that route choice matters | Mostly firm- or network-level, not a tool at a repair counter; little Indian price data |

Evidence that the decision matters: SellCell's analysis found that, on average, repairing a phone screen before trading it in lost money [52], while a cheap battery or port fix can move a phone into a better price band [11]. The right route depends on the specific device and local prices.

It also depends on who does the repair. Third-party repair chains such as Cashify publish model-wise repair prices [9]; brands publish official part prices (`data/reference/`). Compared on the same repairs in December 2026, the chain was 63–84 % dearer than the Xiaomi service centre for Redmi screens and batteries and 60–68 % cheaper than Apple for iPhone 13–15. Cashify offers no repair service in Chhatrapati Sambhajinagar, and local shops we found online (directory listings, IndiaMART) publish no model-wise prices, so local repair prices exist only as field quotes.

## The gap UrbanMine fills

No open tool we found does all three of the following:

1. **Values every route separately** (repair, as-is, parts, recycling) for one device, net of parts, labour and handling, using **local** prices.
2. **Shows uncertainty**: a low / typical / high range per route, the chance each route is best, and an explicit "ask a technician" when routes are too close.
3. **Is validated against local technicians** on held-out devices, against simple and learned baselines, with the statistics reported honestly.

Claim this carefully in the presentation: "no open implementation we could find combines route-wise valuation, uncertainty and local validation". Do not claim that nothing similar exists.

## What we reuse and how

| Item | Use | Licence note |
|---|---|---|
| Fifty-percent rule | Baseline B1 | Public guidance, cited |
| Questionnaire depreciation | Baseline B2 (our own simple version, not any company's formula) | Cited as the type of method |
| Used-price regression idea | Baseline B3 (our own ridge regression) | Cited |
| Open Repair outcomes | Sanity check on repair-success settings (`urbanmine/openrepair.py`) | CC BY-SA 4.0: cite when using numbers |
| Fairphone Checkup | Shape of the checkup questions (`urbanmine/checkup.py`) | Idea only, no code reused |
| SSGD and crack datasets | Not used (photo grading is out of scope) | SSGD is academic use only |
