# Problem statement, objectives and hypotheses

## Problem

When a phone is damaged or replaced, someone has to decide what happens to it: repair and resell, sell as-is, strip it for parts, or send it to an authorised recycler. In practice the decision is made quickly, by habit or a single buyback quote, and the other routes are never priced. A cracked phone can be worth more as tested parts than as a whole device, and a cheap repair can lift a phone back into a higher price band. Neither shows up in a single quote.

Three things make the choice hard:

1. **Four routes, four different cost structures.** Repair has a parts bill and a chance of failure; parts recovery has dismantling labour and untested-part risk; recycling pays by weight.
2. **Local prices.** Part prices, labour charges and recycler rates differ by city and change month to month. National buyback apps do not use local repair-shop prices.
3. **Uncertainty.** A quote is a single number. Nobody tells the owner how sure that number is, or when the routes are too close to call.

Globally, 62 million tonnes of e-waste were generated in 2022 and only 22.3 % was documented as formally collected and recycled (Global E-waste Monitor 2024). Phones are small, but they are among the items most likely to be kept in drawers or sold informally. Better route decisions at the point of repair keep more devices in reuse and send the rest to authorised channels.

## Research question

Can a transparent, cost-aware decision model estimate the net value of each recovery route for a used phone, and choose a route more consistently with local technicians than common rules of thumb?

## Objectives

1. Build a model that gives, for each phone, the net value of four routes (repair and resell, sell as-is, parts recovery, authorised recycling) with a low / typical / high range and the chance each route is best.
2. Collect 20–30 consented device records in Chhatrapati Sambhajinagar, each with the condition, local part prices and a technician's route and values.
3. Compare the model with three baselines on held-out devices: the fifty-percent repair rule, a questionnaire buyback price, and a regression trained on the same data.
4. Measure decision time with and without the tool.
5. Find which local inputs change decisions most, so the tool knows what to measure first in a new city.

## Hypotheses (fixed before results; see docs/05_ANALYSIS_PLAN.md)

- **H1, route choice.** On test devices, UrbanMine agrees with the technician's route more often than the fifty-percent rule (B1).
- **H2, valuation.** UrbanMine's as-is value is closer to the technician's as-is value than the questionnaire price (B2).
- **H3, structure vs fit.** With 20–30 devices, a model built on cost structure is at least as accurate as a regression fitted to the same few devices (B3).
- **H4, speed.** Operators reach a route decision faster with the tool than with their usual method.

Each hypothesis can fail, and a failure is a finding worth reporting.

## Scope

In scope: smartphones; the four routes above; prices in INR from one city; decisions at a repair counter.

Out of scope: board-level (chip) repair; data wiping and its certification; environmental impact numbers (no defensible method within the timeline); automatic damage grading from photos.
