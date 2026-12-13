# Project context

The short version of what the UrbanMine screen is for and the rules it lives under. The team's brief,
[docs/FRONTEND_GUIDE.md](../FRONTEND_GUIDE.md), stays the source of truth; this folder records how the web app follows it.

## What it is

UrbanMine helps someone decide what to do with **one used or damaged phone**. It values four routes (repair and resell,
sell as-is, parts recovery, authorised recycling) as a low, likely and high rupee amount, says which leaves the most in
hand, and says "Too close to call. Ask a technician." when the best route wins in fewer than 60 of 100 simulated runs.
The person also picks **who does the repair** (local shop, brand service centre, third-party chain), because that changes
the answer. Every number comes from `recommend()` in `urbanmine/model.py`.

**Who uses it:** a repair-shop owner or technician at the counter, a phone owner, and competition judges watching a
two-minute demo.

**What judges must get without help** (guide §1): all four routes get a rupee value; who repairs changes the answer;
the tool says when it is unsure.

## Names

- On screen, in the page title, the slip and the Python package: **UrbanMine** (guide §2: "UrbanMine is the only name").
- The repository is called UltraMine. That name never appears on screen.

## Rules the screen keeps

| Rule | Where it comes from |
|---|---|
| No number computed in the browser; every value comes from `recommend()` | Guide §2 |
| Works with Wi-Fi off: no CDN, no remote fonts or scripts | Guide §2 |
| No team names, college, mentor or logos; no "AI", "smart" or "intelligent" | Guide §2 |
| "Too close to call" is as visible as a confident answer | Guide §2 |
| Placeholder prices always carry a banner | Guide §2 |
| Money in Indian rupees, no decimals (₹1,20,000) | Guide §5 |
| Readable on a projector: large type, strong contrast | Guide §5 |
| Never invent data: no impact counters, testimonials or dashboards | Master prompt Part 16 |
| `urbanmine/` and `scripts/` are not edited by the front end | Guide §2 (Member A owns them) |

## Dates

| When | What |
|---|---|
| 15 Dec 2026 | Competition demo. The guide asked to stay on Streamlit until then; the team lead decided on 13 Dec to replace it now and keep Streamlit as a fallback ([DECISIONS.md](DECISIONS.md)). |
| 7–8 Jan 2027 | Zonal round. Marathi and Hindi, the results page and batch mode are candidates (guide §4C). |

## Where to read next

- [ARCHITECTURE.md](ARCHITECTURE.md): how the server, the page and the model fit together, and the API.
- [DESIGN_SYSTEM.md](DESIGN_SYSTEM.md): the scientific museum × technology laboratory look, as tokens and components.
- [USER_JOURNEYS.md](USER_JOURNEYS.md): who does what on each view, with loading, empty and error states.
- [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md): what is done, partial or not started.
- [DECISIONS.md](DECISIONS.md): decisions made, by whom and why.
- [TESTING.md](TESTING.md): automated tests and the manual checks run so far.
- [../REDESIGN_AUDIT.md](../REDESIGN_AUDIT.md): the Phase 1 audit that came before this work.
