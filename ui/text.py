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
    # Photo check: photos suggest the visible damage, the person confirms it. Nothing here is a model result
    # unless the server says which model produced it.
    "photo": {
        "heading": "Photo check",
        "optional": "Optional",
        "help": "Photograph the front with the screen on, and the back. The photo check suggests the damage it can "
                "see; you confirm it before anything is valued. Photos stay on this device unless you tap "
                "Analyse photos, and nothing is kept.",
        "slot_front": "Front (screen on)",
        "slot_back": "Back",
        "guide_front": ["Plain background", "Screen on, at full brightness", "No glare", "Phone fills the frame"],
        "guide_back": ["Plain background", "No glare", "Phone fills the frame"],
        "drop": "No photo yet. Choose one, or drop it here.",
        "add_label": "Add the {slot} photo",
        "photo_alt": "{slot} photo of the phone",
        "take": "Take photo",
        "choose": "Choose file",
        "unreadable": "That file can't be read as a photo. Use a JPEG, PNG or WebP image.",
        "quality_ok": "Clear enough",
        "issues": {"too_blurry": "Too blurry, retake", "too_dark": "Too dark, retake",
                   "too_bright": "Glare or overexposed, retake"},
        "analyse": "Analyse photos",
        "analysing": "Checking the photos…",
        "clear": "Clear photos",
        "sample": "Load sample",
        "need_photo": "Add at least one photo first.",
        "unavailable": "Automatic photo check is not available. Mark the damage yourself below.",
        "source_line": "Source: {source}",
        "source": {"model": "Model {version}", "heuristic": "Simple edge check",
                   "sample": "Sample annotation, not model output"},
        "sample_banner": "Sample annotation, not model output",
        "sample_tag": "sample",
        "sample_missing": "The sample photo hasn't been added yet. Save the team's photo of a cracked phone as "
                          "web/assets/img/sample_cracked_front.jpg.",
        "labels": {"screen_crack": "Screen crack", "display_dark": "Display dark", "back_crack": "Back crack",
                   "camera_lens_crack": "Camera lens crack"},
        "unsure": "unsure",
        "box_label": "{label}, {confidence}",
        "confidence": "{pct}% confidence",
        "mark": "Mark damage",
        "mark_stop": "Stop marking",
        "mark_which": "What is it?",
        "mark_help": "Drag on the photo to outline the damage, then pick what it is. Or add it without an outline.",
        "mark_add": "Add mark",
        "mark_cancel": "Cancel",
        "mark_remove": "Remove",
        "marked_by_you": "Marked by you",
        "suggest_heading": "Suggested condition",
        "suggest_from": "From: {sources}",
        "suggest_screen": "Screen",
        "suggest_faults": "Other damage",
        "suggest_keep": "Not suggested. Check it yourself",
        "suggest_none": "None suggested",
        "accept": "Accept",
        "edit": "Edit",
        "accepted": "Added to the phone below. Check the other faults by hand.",
        "inspect": "Needs manual inspection",
        "inspect_text": "The photos aren't clear enough, or the photo check isn't sure, so it leaves these fields "
                        "to you. Look at the phone and mark the damage below.",
        "cannot": "A photo can't show water damage, the main board, the charging port, the speaker or mic, or "
                  "whether the phone powers on. Check those by hand.",
        "cannot_link": "Go to the checks",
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
    "assume_slider": "Buyers knock off for: {fault}",
    "assume_changed": "Using your values, not the placeholders. Say so if you show this result.",
    "footer": "UrbanMine. A transparent cost model: every number on this screen comes from the same model as the report card.",

    # ---------- web app (server.py and web/): navigation and shared states ----------
    "meta_description": "Puts a low, likely and high rupee value on four routes for one used or damaged phone, "
                        "and says when the routes are too close to call. Works offline.",
    "skip_link": "Skip to the content",
    "nav_label": "Main",
    "nav_how": "How it works",
    "view_title": "{view} · UrbanMine",
    "banner_tag": "Placeholder prices",
    "noscript": "This page needs JavaScript switched on. Everything runs on this computer; nothing is sent anywhere.",

    # ---------- web app: home ----------
    "hero_eyebrow": "Used-phone value check · works offline",
    "hero_title": "One damaged phone. Four ways to turn it into money.",
    "hero_lede": (
        "Describe the phone and its faults, and pick who would do the repair. UrbanMine puts a low, likely and high "
        "rupee value on all four routes, says which leaves the most in your hand, and says so plainly when the "
        "routes are too close to call."
    ),
    "hero_cta": "Check a phone",
    "hero_cta_how": "How the numbers are made",
    "hero_fig": "Fig. 1. One used phone, four possible routes. Marked: the parts the model prices.",
    "fig_speaker": "Speaker and mic",
    "fig_screen": "Screen",
    "fig_back": "Back panel, behind",
    "fig_camera": "Camera",
    "fig_board": "Main board",
    "fig_battery": "Battery",
    "fig_port": "Charging port",

    "four_eyebrow": "The four routes",
    "four_title": "Every route gets a rupee value, not only repair",
    "four_lede": "Each value is what you'd get in hand: parts, labour and handling are already taken off.",
    "four_means": "What it means",
    "four_valued": "How it's valued",
    "repair_means": "Fix the faults, then sell it as a working phone.",
    "repair_valued": "The repaired resale price if the repair works and the recycling value if it doesn't, weighed by "
                     "the chance it works, minus parts, labour and handling.",
    "asis_means": "Sell it as it is, at a discount for each fault.",
    "asis_valued": "What a working one sells for second-hand, less a discount for each fault, minus handling.",
    "parts_means": "Take it apart and sell the parts that still work.",
    "parts_valued": "The used price of each working part times the share expected to test good, minus dismantling "
                    "labour and handling.",
    "recycle_means": "Hand it to a recycler authorised under the E-Waste (Management) Rules, 2022.",
    "recycle_valued": "Weight times the recycler's rate per kilogram, minus handling. Often close to ₹0, and shown anyway.",

    "how_eyebrow": "How the numbers are made",
    "how_title": "A cost model you can read, run {n} times",
    "how_lede": "No black box. The same sums price every phone; only the prices and the chances move between runs.",
    "how_1_title": "Describe the phone",
    "how_1_body": "Brand and model, age, launch price, what a working one sells for second-hand, weight, and every "
                  "fault you find.",
    "how_2_title": "Pick who repairs it",
    "how_2_body": "Local repair shop, brand service centre or third-party repair chain. Each has its own part and "
                  "labour prices.",
    "how_3_title": "Price every route",
    "how_3_body": "Parts, labour and handling come off each route, so every value is money in hand.",
    "how_4_title": "Run {n} price scenarios",
    "how_4_body": "In each run, prices move up or down by as much as {spread}% and the chance a repair works shifts a "
                  "little. The spread of results gives the low, likely and high values.",
    "how_5_title": "Rank, and admit doubt",
    "how_5_body": "The route with the highest likely value is recommended. If it wins in fewer than {runs} of 100 "
                  "runs, the answer is: too close to call, ask a technician.",
    "how_6_title": "Explain",
    "how_6_body": "Plain sentences say why, and price notes say where each price came from and how old it is.",
    "how_fig": "Fig. 2. What parts recovery takes apart. Each part is priced on its own.",
    "layer_screen": "Screen",
    "layer_frame": "Frame, port, speaker",
    "layer_board": "Main board, battery, camera",
    "layer_back": "Back panel",

    "finding_eyebrow": "The main finding",
    "finding_title": "Who does the repair changes what a repair is worth",
    "finding_lede": "Same phone, same fault: only the repair channel changes. Worked out just now by the same model "
                    "for the saved {phone}.",
    "finding_repair": "Repair and resell, likely",
    "finding_range": "{low} to {high}",
    "finding_best": "Best route at this channel",
    "finding_open": "Open this phone in the tool",
    "finding_more": "Move the as-is discount under Assumption, or try the other saved phones, to see when the "
                    "recommended route itself changes.",

    "honest_eyebrow": "Honest by design",
    "honest_title": "It says what it doesn't know",
    "honest_1_title": "Says when it's unsure",
    "honest_1_body": "When the best route wins in fewer than {runs} of 100 runs, the answer reads “Too close to call. "
                     "Ask a technician.”, in type as large as a confident answer.",
    "honest_2_title": "Every price has a source and a date",
    "honest_2_body": "Part, channel, model, source and quote date for every price in use. Old or undated quotes are "
                     "marked.",
    "honest_3_title": "Placeholder prices are labelled",
    "honest_3_body": "Until the field price list is loaded, a banner says which prices are made up for testing, and "
                     "so does the printed slip.",
    "honest_4_title": "Nothing is hidden",
    "honest_4_body": "All four routes are shown, even recycling at close to ₹0, and every value comes from the same "
                     "model as the printed slip.",
    "honest_link": "See where the prices come from",
    "closing_title": "Start with a saved phone",
    "closing_lede": "Four saved phones load in one tap, so nothing has to be typed.",

    # ---------- web app: check a phone ----------
    "check_lede": "Fill in the phone and its faults. The answer updates as you go.",
    "case_no": "No. {n}",
    "case_loaded": "Loaded: {title}.",
    "field_range": "Use a number from {min} to {max}.",
    "busy": "Updating…",
    "stale": "Not updated: fix the highlighted field.",
    "assume_base": "Placeholder: {pct}%",
    "assume_reset": "Back to the placeholder",
    "assume_custom_tag": "Uses your assumption values",
    "compare_use": "Use this channel",
    "condition_label": "Condition",
    "condition_none": "No faults marked",
    "diagram_label": "Drawing of the phone. Marked: {faults}.",
    "fig_no_power": "No power",
    "print_button": "Print this answer",
    "readout_label": "Current answer",
    "readout_show": "Show the answer",
    "recyclers_cols": {
        "name": "Recycler", "city": "City", "authorisation_ref": "Authorisation", "rate_inr_per_kg": "Rate (₹/kg)",
        "pickup": "Pickup", "contact": "Contact", "verified_on": "Checked on",
    },
    "slip_assumed": "Your own as-is discounts were used, not the placeholders: {values}.",
    "error_invalid_heading": "Check the phone details",
    "error_invalid": "These need a value in range: {fields}.",
    "error_offline_heading": "Can't reach the UrbanMine server",
    "error_offline": "The page is open but the server isn't answering. Start it again with python server.py, then "
                     "reload this page.",

    # ---------- web app: where the prices come from ----------
    "prices_eyebrow": "Provenance register",
    "prices_lede": "Every price the model can use, with where it came from and when.",
    "prices_search": "Search",
    "prices_search_hint": "Part, model or source",
    "prices_channel": "Channel",
    "prices_channel_all": "All channels",
    "prices_count": "Showing {shown} of {total} quotes.",
    "prices_none": "No quotes match these filters.",
}

T = EN
