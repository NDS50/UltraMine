# Cost analysis

Judged under **Cost effectiveness (10 points)**. Fill the "Actual" column with real receipts; the "Estimate" column holds planning guesses only.

## 1. Cost to build the prototype

| Item | Estimate (INR) | Actual (INR) | Note |
|---|---|---|---|
| Software (Python, Streamlit, NumPy, pandas, Matplotlib) | 0 | | Open source |
| Laptop, phones for testing | 0 | | Already owned; not bought for the project |
| Hosting the demo | 0 | | Runs offline on a laptop; free hosting tiers exist if needed |
| Travel to shops for data collection | ____ | | Local travel, several shops |
| Printing consent sheets and forms | ____ | | A few pages |
| Poster printing for the zonal round | ____ | | Ask a local print shop for a quote |
| Thank-you for technicians (optional) | ____ | | Tea or snacks; not payment for answers |
| **Total** | **____** | | The team dossier estimated INR 500–2,000 excluding existing equipment |

Competition costs, kept separate because they are not project costs: zonal registration fee INR 800 per student (Anveshan Guideline 10g); travel to the West Zone round at Jalgaon.

## 2. Cost per decision in use

| Item | Cost | Note |
|---|---|---|
| Computation | ≈ 0 | `evaluate.py` reports the model's computation time per device |
| Operator time | measured | Decision-time study (docs/04); compare with the manual method |
| Price-list upkeep | a few hours per month per city | Re-quote parts monthly; one sheet serves every shop in the city |

## 3. Value side: what a better decision is worth

Use the test results, not assumptions:

- For each test device where UrbanMine and the technician agree but B1 does not, the gap between the two routes' technician values is the money B1 would have lost: `per_device.csv` has every value needed.
- Report the median of that gap, with the number of devices, as "value at stake per decision".

Do not extrapolate this to the whole city or country without data on how many phones pass through a shop.

## 4. Comparison with alternatives

| Option | Upfront cost | Per-decision cost | Covers all four routes |
|---|---|---|---|
| Technician's judgement alone | 0 | Technician time; inconsistent | Sometimes |
| National buyback app | 0 | Lower payout to owner (buyer's margin) | No (as-is only) |
| Kiosk or trade-in diagnostic systems | High (hardware, licences) | Licence fees | No |
| UrbanMine | ≈ 0 (runs on an existing laptop or phone) | ≈ 0 plus price-list upkeep | Yes |
