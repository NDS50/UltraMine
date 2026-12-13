# User journeys

Built only on what the app does today. There are no accounts, history or dashboards, because there is no user data.

## Who uses it

| Person | Wants | Where they start |
|---|---|---|
| Shop owner or technician at the counter | A fast, defensible answer for the phone in front of them, and a slip for the customer | Check a phone |
| Phone owner | To know whether a repair is worth it, and where to take the phone if not | Home, then Check a phone |
| Judge watching the demo | The three things in guide §1, in about two minutes | Whatever is projected: usually `#/check` |
| Judge or teammate asking "where do the numbers come from?" | Sources and dates for every price | Where the prices come from |

## Journey 1: the two-minute demo (presenter)

1. Open `http://localhost:8000/#/check`. The banner says the prices are placeholders.
2. Tap saved phone **No. 01, Redmi Note 13 5G**. The answer reads "Sell as-is" at the placeholder 25% discount for
   cracked glass, and the note under the cards says what to try.
3. Point at **Same phone, same fault, three repair channels**: all three routes are valued, and the repair value
   differs by channel.
4. Drag **Buyers knock off for: cracked glass** to 45%. The placard turns to "Too close to call. Ask a
   technician." with the route it leans to. The placard says it uses your assumption values.
5. Drag to 50%. The local shop now says repair, the repair chain still says sell as-is: who repairs changes the answer.
6. Optional: **Download printable slip**. The slip carries the placeholder warning and the discount used.

## Journey 2: a phone at the counter (shop owner)

Enter brand and model (suggestions come from the price list) → prices, age and weight → pick who repairs → tap the
faults → read the answer → hand over the slip. When recycling wins, the recyclers panel opens by itself.

## Journey 3: checking the sources (judge)

Open **Where the prices come from** → read the freshness line → filter to "Old or undated quotes" → search a model,
for example "iPhone" → filter to "Brand service centre".

## Journey 4: first visit (phone owner)

Home → **How the numbers are made** (the steps and the exploded drawing) → the main finding, worked out live for
the saved iPhone 13 → **Open this phone in the tool**.

## Views and their states

### Home (`#/`)

| | |
|---|---|
| Objective | Understand what UrbanMine does and why to trust it |
| Information | The four routes and how each is valued; how a value is made; the main finding with live numbers; what it is honest about |
| Primary action | Check a phone |
| Secondary | How the numbers are made; open a saved phone; see where the prices come from |
| Loading | The main-finding plates area keeps its height until the numbers arrive |
| Empty | No saved phones in `data/demo_cases.csv`: the closing cards and the main finding's button are left out |
| Error | Server unreachable: an error panel in place of the main-finding plates; the rest of the page is static text and still reads |
| Success | Plates show the repair value at each channel and the best route there |

### Check a phone (`#/check`)

| | |
|---|---|
| Objective | The best route for this phone, its value and how sure the tool is |
| Information | The verdict, all four routes on one scale, the three channels, why, price notes, recyclers |
| Primary action | Change anything about the phone. There is no submit button; the answer follows |
| Secondary | Load a saved phone; use another channel; move an assumption; download or print the slip |
| Loading | The answer stays on screen; "Updating…" appears only if the model takes longer than 200 ms |
| Empty | No faults marked: "Nothing to repair on this phone" in the repair row. No recycler list: an explanation of how to add one |
| Error | A number out of range: the field says the allowed range, the placard says "Not updated" and the slip buttons wait. A price missing from the list: an error panel naming it. Server unreachable: an error panel saying how to restart |
| Success | The placard, the instrument, the plates and the notes all agree with one `recommend()` call |

### Where the prices come from (`#/prices`)

| | |
|---|---|
| Objective | See every price the model can use, and whether it's current |
| Information | Part, channel, model or tier, new, used and labour prices, source, date, status |
| Primary action | Search |
| Secondary | Show only old or undated quotes; filter by channel |
| Loading | Loaded the first time the view opens |
| Empty | "No quotes match these filters." |
| Error | The freshness line turns into an error panel |
| Success | "Showing N of 113 quotes." |
