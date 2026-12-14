# Decisions

Newest last. "Team lead" is the person directing this work in the 13 Dec session. Decisions that override
docs/FRONTEND_GUIDE.md are marked; the guide itself is unchanged.

| # | Date | Decision | Who | Why |
|---|---|---|---|---|
| 1 | 13 Dec | Phase 1 was a report only; no code changed | Team lead | Master prompt Part 17 |
| 2 | 13 Dec | **Name on screen: UrbanMine.** UltraMine stays the repository name | Team lead | Guide §2: "UrbanMine is the only name"; the slides, slip and package already use it |
| 3 | 13 Dec | **Replace Streamlit now**, ahead of the 15 Dec demo. *Overrides guide §2 ("stay on Streamlit until 15 Dec")* | Team lead | Streamlit can't host the master prompt's interactions; the conflict was raised in the audit and decided by the team lead |
| 4 | 13 Dec | Keep the Streamlit screen as a fallback (`make demo-streamlit`) until the team signs off | Team lead | A working fallback for the demo |
| 5 | 13 Dec | Branch `web-app` starts from `origin/main`, not from `design-skills-polish` | Team lead | The polish branch stays separate for its own pull request |
| 6 | 13 Dec | FastAPI server plus plain HTML, CSS and JavaScript; no React, npm or build step | Proposed and accepted with decision 3 | Works offline with nothing to build; calls the same Python model without touching it |
| 7 | 13 Dec | No GSAP or Three.js; the three moments are SVG and CSS | Implementation | No timelines or 3D the demo needs; fewer dependencies; works offline as plain files |
| 8 | 13 Dec | Bebas Neue, Inter and IBM Plex Mono as local woff2 files, plus Mukta for Devanagari | Master prompt; team lead's context | Offline rule; Marathi and Hindi are planned for January |
| 9 | 13 Dec | Colour roles: forest = recommended; amber = too close or a fault (fills only); pink = unverified; lavender = not the answer | Implementation | Guide §5: "colour has meaning or isn't used"; contrast measured |
| 10 | 13 Dec | No dashboard, impact figures, sign-in or photographs | Team lead's rules | Nothing real to show; inventing it breaks the "never invent data" rule |
| 11 | 13 Dec | The too-close stamp sits first on the placard, full width, in display type sized to one line | Implementation | At the route's size it wrapped and pushed the value below the fold at 1366×768; full width in amber is as prominent as the route |
| 12 | 13 Dec | Saved phones become one strip above the tool; the repair channel is the first step | Implementation | Keeps the channel and the whole answer above the fold at 1366×768 |
| 13 | 13 Dec | The assumption sliders sit right under the placard, always open | Implementation | They are the demo path for "too close" and the flip; cause next to effect |
| 14 | 13 Dec | A readout bar pins the current answer to the bottom whenever the placard is off screen | Implementation | On phones and long pages the answer stays visible while editing |
| 15 | 13 Dec | Home's main finding shows the saved iPhone 13's repair value at each channel, computed live | Implementation | At placeholder settings it's the clearest true statement; the flip itself needs an assumption, which the tool shows openly |
| 16 | 13 Dec | Slider labels read "Buyers knock off for: {fault}" | Implementation | The model's labels ("does not power on") read badly without the colon. Also changes the Streamlit label |
| 17 | 14 Dec | **A motion layer on GSAP, ScrollTrigger and Lenis**, bundled in `static/vendor/`: the hero entrance and depth, scroll arrivals, parallax, the exploded phone following the scroll, card tilt and button pull. *Replaces decision 7* | Team lead, after approving a preview | The screen felt flat. The libraries are local files, so it still works offline; the layer is off with reduced motion and lighter on phones, and the page works the same without it |

## Open

| Question | Recommendation |
|---|---|
| Merge `design-skills-polish`? | Yes, through its own pull request, so the fallback is the polished one |
| Align the slides and poster with forest and ivory? | Yes if there is time before the round, otherwise accept the difference knowingly |
| When to remove the Streamlit fallback? | After the 15 Dec demo, once the web app has run on the demo laptop with Wi-Fi off |
| Pin package versions for the demo laptop? | Yes: `pip freeze > requirements-lock.txt` on the machine that works |
