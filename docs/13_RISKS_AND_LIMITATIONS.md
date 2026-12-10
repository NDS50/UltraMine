# Risks and limitations

## Project risks

| Risk | Likelihood | Effect | What we do |
|---|---|---|---|
| Not enough phones by 10 Dec | Medium | Weak evaluation | Start with own and family phones; shop dead stock recorded in place; report the actual n |
| Only one technician available | Medium | No inter-rater ceiling | Ask a second shop for at least 5 phones; if impossible, say so |
| Phones cluster in one route (mostly "sell as-is") | High | Agreement looks high but means little | Sampling quotas in docs/04; report per-route counts and kappa, not only agreement |
| Technician sees the app first | Low | Biased ground truth | Recorder collects values before opening the app |
| Prices change between shops | High | Noisy price list | Median of 2+ shops; dates recorded; sensitivity analysis shows the effect |
| Model loses to a baseline | Possible | Weaker story | Report it; explain why; the honest result still scores on scientific thought |
| Demo fails at the venue | Low | Lost marks | Offline app, screenshots, screen recording, USB backup |
| Identification marks left on slides | Low | Disqualification risk (Guideline 20) | Checklist in docs/10; second member checks |
| Category not confirmed | Medium | Wrong track | Ask the coordinator before the round |
| Shops will not answer the as-is discount questions | Medium | Placeholder discounts stay, and the answer depends on them | Ask about one common model only; a cracked-glass answer from three shops is enough to replace the placeholder |
| Service centre will not give labour charges | Medium | Service-centre repairs fall back to local prices | The tool says so on every affected result; record the refusal |

## Limitations of the method

- **Small sample from one city.** Results are a feasibility study and may not hold elsewhere.
- **Technicians as ground truth.** Technicians disagree; their values are estimates, not sale prices. Agreement is read against technician–technician agreement.
- **Tiered prices.** Parts are priced by tier (budget, mid, premium) unless a model-specific row exists. A phone with no model row gets the tier average, and the result says so.
- **The as-is discount drives the answer.** For a cracked screen the best route can change between a 25 % and a 50 % discount. Until the shop survey replaces the placeholders, results for damaged phones are illustrative.
- **Channel prices from outside the city.** Third-party chain prices are Cashify's Pune prices, because Cashify offers no repair service in Chhatrapati Sambhajinagar. Official prices are national list prices; Samsung and Xiaomi do not publish labour.
- **Recycling rate.** INR 250/kg is a seller's asking price for phone scrap in another city, so it is an upper bound on what an owner is paid. An authorised recycler's quote should replace it. A whole-phone scrap price per piece (INR 1,200 in one listing) is really a parts-buyer price and belongs to the parts route, not recycling.
- **Xiaomi "LCD module".** Xiaomi lists an LCD module for the Redmi Note 13 5G and 13 Pro, which have AMOLED panels; confirm part and price at a service centre.
- **Board faults.** A confirmed board fault makes repair infeasible; board-level repair is not modelled.
- **Failed repairs** fall back to the recycling value; in reality some parts could still be sold, so repair is valued conservatively.
- **Uncertainty bands** are set by judgement (±20 % prices, ±0.10 probabilities), not estimated from data; the sensitivity analysis shows how much this matters.
- **No environmental accounting.** The model reports money only.
- **No photo grading.** Screen condition is entered by a person.
- **Placeholder settings** in `config/params.json` and `data/price_list_placeholder.csv` are not local data; they must be replaced before any result is reported.
