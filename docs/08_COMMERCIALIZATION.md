# Scope for commercialisation

Judged under **Scope for commercialisation (10 points)**. Everything below is a hypothesis to test in the field (docs/04, market questions), not a finding.

## Who would use it

| Segment | Problem today | What UrbanMine gives them |
|---|---|---|
| Independent repair shops | Quick guesses at the counter; lose money on repairs that do not pay back, or buy dead phones too cheaply or too dearly | A consistent price for all four routes in under a minute, with a "check this one" flag |
| Refurbishers and used-phone dealers | Deciding which intake phones to fix and which to strip | Batch mode (`scripts/batch.py`) over a whole intake list |
| Phone owners | Do not know a damaged phone's worth, so it sits in a drawer | A fair estimate before visiting a shop |
| Authorised recyclers and producer take-back programmes | Need more phones reaching formal channels under the E-Waste (Management) Rules, 2022 | A route to receive phones that are truly not worth repairing, with a record of the decision |

## Revenue options (to be tested)

1. **Shop subscription**: a small monthly fee per shop for the app and the city price list. Ask willingness to pay in the field.
2. **Recycler referral**: authorised recyclers pay per kilogram or per device referred. This also helps them reach phones that today go to informal channels.
3. **Licensing the engine**: buyback or refurbishing companies license the route model with their own prices (API built on `urbanmine/model.py`).
4. **City price index**: the monthly local price list itself has value to shops and dealers.

## Why it can be cheap to run

No hardware, open-source stack, near-zero computation per decision. The main ongoing cost is keeping each city's price list current, and that cost is shared across every shop in the city (docs/07).

## Go-to-market sketch

1. **Pilot**: 3–5 repair shops in Chhatrapati Sambhajinagar use the app for a month; measure decisions, time and any disagreements.
2. **Price-list network**: shops contribute quotes in return for free use, which keeps the price list fresh.
3. **Recycler tie-up**: one MPCB-authorised recycler receives "recycle" phones from pilot shops.
4. **Next cities**: one new price list per city (docs/09).

## Competition and differentiation

National buyback apps buy the phone and set the price; UrbanMine shows the owner and the shop every route, including the ones a buyer has no reason to mention. Kiosk and diagnostic systems are expensive and built for large chains; UrbanMine runs on a laptop or phone at a small counter.

## Risks to the business

- Shops may prefer their own judgement: the low-confidence flag and explanations are there to build trust.
- Price lists go stale: monthly re-quoting and contributor shops.
- Low willingness to pay: the recycler-referral model does not need shops to pay.

## Intellectual property

The code is the team's original work and is protected by copyright. A transparent cost model is unlikely to be patentable on its own; the defensible assets are the local price data, the validation results and the shop relationships. Choose an open-source or proprietary licence as a team before publishing the repository.

## Regulation

Recycling routes must lead only to recyclers authorised under the E-Waste (Management) Rules, 2022; the app shows only recyclers with an authorisation reference (`urbanmine/recyclers.py`). Data protection: no personal data is collected (docs/06).
