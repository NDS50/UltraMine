# Design system

**Direction: scientific museum × technology laboratory.** The phone is treated as a specimen: the home page mounts it
on a plate with labelled parts, the tool records its condition, and the answer is shown as an exhibit placard with
its measurements. Every museum or lab device maps to something the app really does; none is decoration alone.

See it live at **http://localhost:8000/design-system**: every token and component, with the answer components drawn
from the model at that moment.

## Colour

Forest and ivory carry the identity. Each accent has exactly one job, and none of them is ever used for text on a
light surface.

| Token | Hex | Job | Contrast |
|---|---|---|---|
| `--ivory` | `#F3EBDD` | The page | Ink on it 13.4:1 |
| `--paper` | `#FFF9F0` | Placards, cards, fields | Ink on it 15.2:1 |
| `--edge` | `#E8DFCE` | Slab edges, quiet fills | Ink on it 12.0:1 |
| `--ink` | `#20231F` | All text | |
| `--ink-soft` | `#4E5149` | Secondary text | 6.1:1 or better on every light surface |
| `--forest` | `#183D32` | Recommended route, primary actions, the selected state | 10.1:1 on ivory; ivory on it 10.1:1 |
| `--forest-deep` | `#0F2A22` | Hover on forest, the dark section | Ivory on it 12.9:1 |
| `--forest-wash` | `#E1E7DD` | Tint behind selected and loaded things | Ink on it 12.6:1 |
| `--amber` | `#D69A43` | Too close to call, marked faults. Fills and borders only | Ink on it 6.5:1; amber on ivory only 2.1:1, so never text |
| `--amber-wash` | `#F5E3C3` | Hatching on the too-close placard and plates | Ink on it 12.6:1 |
| `--amber-ink` | `#7A4B0E` | Amber-coloured text: assumption labels, field errors | 6.3:1 on ivory |
| `--pink` | `#DFA6A8` | Unverified: the placeholder label. Fills only | Ink on it 7.7:1 |
| `--pink-wash` | `#F6E1E0` | The placeholder banner | Ink on it 12.7:1 |
| `--lavender` | `#B7A8C8` | Range bars of routes that aren't the answer. Fills only | Ink on it 7.2:1 |
| `--lavender-wash` | `#ECE7F2` | Price notes (lighter than the "why" list, as the brief asks) | Ink on it 13.1:1 |

State never relies on colour alone, so it survives a black-and-white printout and colour blindness:

- **Recommended:** a double forest rule, a "Best route" seal and a tick.
- **Too close to call:** a solid ink border, diagonal hatching and the full-width stamp text.
- **Selected choices:** a filled block with a tick.
- **Marked faults:** hatching in the drawing and a tick on the chip.

## Type

| Role | Family | Use |
|---|---|---|
| Display | Bebas Neue 400 | Page and section titles, route names, the too-close stamp. Capitals only, so never for sentences |
| Interface | Inter 400–700 (variable) | Reading text, labels, buttons |
| Technical | IBM Plex Mono 400 and 600 | Money, run counts, field values, labels, dates, figure captions |
| Devanagari | Mukta 400 (already bundled) | Fallback for Marathi and Hindi, which none of the three above covers |

- Fonts are served from `static/fonts/`, with their OFL licences next to them, as latin and latin-ext subsets.
- ₹ was checked in the browser and is present in all three families. Mukta also carries ₹, as a last fallback.
- Base size runs from 16 px on phones to 18 px on wide screens.
- The answer's likely value is Plex Mono 600, up to about 70 px, so it reads from the back of a hall.

## Surfaces

- **Paper grain:** a faint noise tile drawn once by the browser. It doesn't touch contrast in any meaningful way.
- **Crop marks** at the corners of the answer placard and the specimen plate, as on a mounted exhibit.
- **Hatching** for "too close", for faults, and for routes that aren't possible.
- **One torn-paper edge**, above and below the dark main-finding section. Nowhere else.
- **Rules instead of shadows** almost everywhere. The radius is 3 px, so there are no pill shapes.

## Components

| Component | Where | States |
|---|---|---|
| Placeholder banner | Under the masthead, every page | Shown only while placeholder prices are loaded |
| Saved-phone cards | Strip above the tool; closing section of home | Default, loaded |
| Channel plates (A, B, C) | Tool, step 01 | Unselected, selected, focus |
| Fields | Tool, step 02 | Default, focus, invalid (amber, with the allowed range in rupees) |
| Choice blocks and fault chips | Tool, step 03 | Unselected, selected (forest), fault marked (amber), disabled |
| Condition drawing | Tool, step 03 | Cracked or dead screen, no power, faulty parts hatched, board unknown "?", battery level, worn battery, water line |
| Answer placard | Tool, top of the answer column | Recommended, too close to call, uses your assumption values, updating, not updated |
| Assumption sliders | Under the placard | Placeholder marked on the track, changed, back to the placeholder |
| Range instrument | All four routes | Recommended bar (forest), leaning bar (amber hatch), others (lavender), not possible (hatched with the reason), ₹0 datum line |
| Comparison plates | Same phone at three channels | As entered, too close, use this channel |
| Why list and price notes | Under the plates | Numbered notes; notes hidden when there are none |
| Recyclers | Details panel | Open by itself when recycling wins; missing-list and empty states |
| Readout bar | Pinned to the bottom of the tool | Appears only when the placard is off screen; forest, or amber when too close |
| Register | Prices view | Badges: current, old quote, no date; search, status and channel filters; no matches |
| Panels | Anywhere | Note, empty, error (server unreachable, missing price) |

## Motion

Three moments carry the story. Everything else is feedback. The CSS-only motion is the base. A motion layer
(`web/assets/js/motion.js` and `web/assets/css/motion.css`, on GSAP, ScrollTrigger and Lenis from `static/vendor/`)
adds depth and scroll on top when the device allows motion. Without the layer the page looks and works the same.

1. **Discovery (home hero).** The specimen's outline and leader lines draw themselves, labels fade in, then the
   four route tags appear. About 1.7 s, each time the home view opens. Pure CSS. The layer adds the headline rising
   word by word out of masks, then the lede and buttons; the plate settles in and floats 6 px. With a mouse or
   trackpad the plate turns up to 6° toward the pointer, with the drawing, the branch lines and the tags at three
   depths and a paper-white light behind it that follows. On scroll the plate travels faster than the copy.
2. **Investigation (how it works).** The isometric phone comes apart into screen, frame, board and back panel, and
   labels appear once the layers have separated. Without the layer this plays once when it scrolls into view. With
   it, the separation follows the scroll: on wide screens the phone stays pinned beside the six steps and comes
   apart as they're read, then its leader lines draw and the labels appear. Scrolling back reverses it.
3. **Transformation (the tool).** When the recommended route or the too-close state changes, the placard's route
   and value settle in (260 ms). The range bars glide to their new positions, so the effect of a slider or a channel is
   visible as movement.

- **Arrivals (layer):** section headings, the route cards, the steps, the main-finding plates, the honesty notes and
  the saved phones rise one by one as they reach the screen (ease-out, about 1.2 s, 0.08 to 0.12 s apart). The rules
  above the route cards, the steps and the notes draw in from the left. Without the layer, sections fade up once.
- **Masthead (layer, 721 px and wider, where it's sticky):** after 24 px of scroll the bar shortens by a fifth, the
  wordmark scales to 84% and the bar turns frosted ivory. Only the bar's background moves, so nothing below shifts.
- **Cards (layer, mouse or trackpad):** route cards, saved phones and main-finding plates tilt up to 6° toward the
  pointer (saved phones 4°), lift 6 px and light up in forest wash where it rests (ivory on the dark section). Route
  cards also get a glint along their forest rule.
- **Buttons:** they scale to 0.97 on press; colour changes take 150 ms; hover effects exist only on devices that can
  hover. The layer makes the hover colour rise from the base with one sheen pass, and with a mouse or trackpad the
  button leans up to 7 px toward the pointer. On touch the fill shows at once on press.
- **Scrolling (layer, mouse or trackpad):** smooth wheel scrolling, and a glide to a section within the open view.
- **Phones and tablets:** no tilt, pull or smooth scrolling. The entrance, the arrivals, the exploded phone, a lighter
  parallax and a light drifting slowly behind the plate remain.
- **Reduced motion:** with `prefers-reduced-motion`, the layer doesn't start, every animation and transition is cut
  to 1 ms and the drawings appear finished.

## Accessibility

- Real `<fieldset>`, `<legend>`, radios, checkboxes and range inputs, so arrow keys and screen readers work without
  extra code.
- Keyboard focus is always visible: a 3 px forest outline, offset from the element.
- A skip link at the top of every page.
- When the view changes, focus moves to its heading.
- A polite live region announces the answer only when the route or the too-close state changes, not on every value.
- Touch targets are at least 44 px on coarse pointers.
- Page text inputs are at least 16 px, so phones don't zoom.
- Both drawings carry text equivalents: the condition drawing has an `aria-label` listing the marked faults, and the
  decorative drawings are hidden from screen readers next to their captions.

## Layout

- **1366×768 (the projector budget):** the repair-channel choice and the whole placard, including the too-close
  stamp, sit above the fold on the tool view. The hero, including both buttons, fits on the first screen of home.
- **Breakpoints:**
  - At 1024 px, the tool goes from two columns to one.
  - At 900 px, the plates stack and the saved phones go two across.
  - At 720 px, the masthead stacks and stops being sticky.
  - At 480 px, the channel plates become rows.
- **No horizontal page scroll** at 375, 768 or 1366 px. The price register scrolls inside its own frame.
