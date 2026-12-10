"""Every piece of screen text in one place, so Marathi and Hindi can be added later.

Wording follows docs/FRONTEND_GUIDE.md section 6: written for a shop owner,
statistical terms only in footnotes.
"""

from __future__ import annotations

EN = {
    "page_title": "UrbanMine",
    "tagline": "One damaged phone, four ways to turn it into money. Which leaves the most in your hand?",

    "placeholder_banner": (
        "Local shop prices are placeholders, made up for testing. Brand service-centre and repair-chain "
        "prices are the published ones from 8 Dec 2026. Put the field price list at data/price_list.csv "
        "before showing any result as real."
    ),

    "tab_check": "Check a phone",
    "tab_prices": "Where the prices come from",

    "demo_heading": "Saved phones",
    "demo_help": "Load a saved phone in one tap.",

    "channel_heading": "Who will do the repair?",
    "channel_help": "The same repair can cost very different amounts depending on who does it.",

    "phone_heading": "The phone",
    "brand": "Brand",
    "model": "Model",
    "age": "Age in months",
    "launch": "Launch price (₹)",
    "working": "Same model, working, used (₹)",
    "working_help": "What a working phone of this model sells for second-hand today.",
    "weight": "Weight (g)",

    "checks_heading": "What's wrong with it?",
    "checks_help": "Tap every fault you find. Most phones have none or one.",
    "screen": "Screen",
    "screen_options": {"ok": "Works fine", "cracked_glass": "Glass cracked", "display_dead": "Display dead"},
    "faults": "Other faults",
    "fault_options": {
        "no_power": "Won't power on",
        "port": "Charging port",
        "camera": "Camera",
        "speaker": "Speaker or mic",
        "back": "Back panel damaged",
        "water": "Water damage",
    },
    "board": "Main board",
    "board_options": {"no": "Fine", "yes": "Faulty", "unknown": "Not sure"},
    "battery": "Battery health (%)",
    "battery_off": "Battery can't be read while the phone won't power on.",

    "verdict_recommended": "Recommended",
    "verdict_close": "Too close to call. Ask a technician.",
    "verdict_leaning": "Leaning to",
    "verdict_in_hand": "What you'd likely get in hand",
    "verdict_range": "Could be anywhere from {low} to {high}",
    "verdict_runs": "Wins in {n} of 100 runs",
    "verdict_channel": "Repair priced at: {channel}",
    "verdict_seal": "Best<br>route",

    "routes_heading": "All four routes, side by side",
    "routes_help": "Each bar runs from a low to a high outcome. The upright mark is the likely value; the dashed line is ₹0.",
    "route_low": "low",
    "route_likely": "likely",
    "route_high": "high",
    "route_not_possible": "Not possible for this phone",
    "route_nothing_to_fix": "Nothing to repair on this phone",
    "route_best_tag": "Recommended",
    "route_lean_tag": "Leaning",
    "route_wins": "wins in {n} of 100 runs",
    "zero": "₹0",
    "routes_footnote": (
        "Low, likely and high are the 10th, 50th and 90th percentiles of {n:,} simulated price scenarios "
        "(P10, P50, P90). \"Wins in N of 100 runs\" is the share of those scenarios in which the route came out on top. "
        "Every value is net of parts, labour and handling."
    ),

    "why_heading": "Why",
    "notes_heading": "Notes on the prices used",

    "compare_toggle": "Show this phone at all three repair channels",
    "compare_heading": "Same phone, same fault, three repair channels",
    "compare_help": "Only the repair channel changes. Everything else is the phone you entered.",
    "compare_repair": "Repair and resell, likely",
    "compare_entered": "as entered",
    "compare_same": "All three channels fall back to the same prices here, so the answers match. "
                    "Add service-centre and repair-chain quotes to the price list to see them differ.",

    "recyclers_heading": "Where to take it: authorised recyclers",
    "recyclers_heading_best": "Where to take it: authorised recyclers (best route for this phone)",
    "recyclers_empty": "data/recyclers.csv has no recycler with an authorisation reference yet.",
    "recyclers_missing": (
        "No recycler list yet. Copy data/recyclers_template.csv to data/recyclers.csv and fill it from the "
        "state pollution control board list. Only recyclers with an authorisation reference are shown."
    ),

    "print_heading": "Hand it to the customer",
    "print_html": "Download printable slip",
    "print_md": "Download as text",
    "slip_phone": "Phone",
    "slip_unnamed": "Unnamed phone",
    "slip_cols": ("Route", "Low", "Likely", "High", "Wins in"),
    "slip_runs": "{n} of 100",
    "slip_not_possible": "not possible",
    "slip_placeholder": "PLACEHOLDER PRICES: not real quotes. Do not hand this to a customer.",

    "error_heading": "This phone can't be priced yet",
    "error_fix": "Fill the missing price in the price list, or change the phone details, and the result will appear.",

    "prices_heading": "Prices in use",
    "prices_file": "Loaded from {file}. Settings from {params}.",
    "prices_fresh": "{old} of {total} quotes are older than {days} days and {undated} have no date.",
    "prices_all_fresh": "All {total} quotes are dated and newer than {days} days.",
    "prices_filter": "Show only",
    "prices_filter_all": "All quotes",
    "prices_filter_flagged": "Old or undated quotes",
    "prices_cols": {
        "part": "Part", "channel": "Channel", "applies_to": "Model or tier", "new": "New part (₹)",
        "used": "Used part resale (₹)", "labour": "Labour (₹)", "source": "Source", "date": "Quote date",
        "status": "Status",
    },
    "status_ok": "Current",
    "status_old": "Old quote",
    "status_undated": "No date",
    "tier_word": "{tier} tier",

    "assume_heading": "Assumption: what buyers knock off for each fault",
    "assume_help": "Not measured yet. These are placeholders until the shop survey gives real numbers, and "
                   "for a cracked screen the best route can change between 25% and 50%. Move a slider and "
                   "the same model runs again with your value.",
    "assume_slider": "Buyers knock off for {fault}",
    "assume_changed": "Using your values, not the placeholders. Say so if you show this result.",
    "footer": "UrbanMine. A transparent cost model: every number on this screen comes from the same model as the report card.",
}

T = EN
