# Scalability

Scalability is the Anveshan tie-breaker when two projects have equal scores. The design keeps everything local-specific in data, not code, so growth means adding data.

| Dimension | What changes | Effort | Already in the repo |
|---|---|---|---|
| New city | A new `price_list.csv` and `recyclers.csv`; recalibrate on a few local devices | About a day of quotes; `calibrate.py` | Price list and recycler directory are separate files |
| More shops in a city | Nothing; they share the city price list | None | Offline app, batch mode |
| Many devices at once | Run batch mode over an intake list | None | `scripts/batch.py` |
| New device class (tablets, laptops) | A parts list and price rows for that class; part weights | A parts schema change in `schema.py` | Route logic is device-agnostic |
| Per-model prices instead of tiers | More price rows keyed by model | More data; the `PriceList` lookup changes | Tiers today (budget, mid, premium) |
| Languages | Marathi and Hindi labels in the app | Translation | English today |
| Integration | Call `recommend()` from a web API or another app | A thin API layer | Pure-Python engine with no UI dependency |
| What to measure first in a new place | The sensitivity analysis ranks inputs by how many decisions they flip | None | `scripts/sensitivity.py` |

## Limits to scaling

- Prices must be re-quoted regularly; stale prices give stale decisions.
- Technician validation in each new city is needed before trusting the calibration there.
- Board-level repair and data-wiping services are outside the model.
