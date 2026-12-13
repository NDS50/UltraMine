// Components shared by the tool and the design-system page. Every number arrives formatted from the server;
// this file only decides where it goes. The one exception is the range chart's axis, which is drawing, not data.

import { h, text, reducedMotion } from "./dom.js";
import { fmt, inr } from "./format.js";

/* ---------- saved phones ---------- */

/** "Cracked glass, works normally. Compare…" → the first sentence for the card, the rest for later. */
export function splitNote(note) {
  const match = /^(.*?\.)\s+(.+)$/s.exec(note);
  return match ? [match[1], match[2]] : [note, ""];
}

export function caseCard(item, index, T, onclick) {
  return h("button", { class: "case", type: "button", dataset: { case: item.id }, onclick },
    h("span", { class: "case__head" },
      h("span", { class: "case__no" }, fmt(T.case_no, { n: String(index + 1).padStart(2, "0") })),
      h("span", { class: "case__title" }, item.title)),
    h("span", { class: "case__note" }, splitNote(item.note)[0]));
}

/* ---------- the answer placard ---------- */

export function buildPlacard(root, T) {
  const id = root.id || "placard";
  const [sealTop, sealBottom = ""] = T.verdict_seal.split(/<br\s*\/?>/i);
  root.setAttribute("aria-labelledby", `${id}-route`);
  root.replaceChildren(
    h("p", { class: "placard__stamp", hidden: true }, T.verdict_close),
    h("div", { class: "placard__top" },
      h("p", { class: "placard__kicker" }, T.verdict_recommended),
      h("p", { class: "placard__custom", hidden: true }, T.assume_custom_tag)),
    h("h2", { class: "placard__route", id: `${id}-route` }, " "),
    h("p", { class: "placard__cap" }, T.verdict_in_hand),
    h("p", { class: "placard__value" }, " "),
    h("p", { class: "placard__range" }, " "),
    h("ul", { class: "placard__facts" }, h("li", { class: "placard__runs" }, " "), h("li", { class: "placard__channel" })),
    h("p", { class: "placard__stale", hidden: true }, T.stale),
    h("p", { class: "placard__seal", "aria-hidden": "true" }, sealTop, h("br"), sealBottom),
    h("p", { class: "placard__busy", "aria-hidden": "true" }, T.busy),
  );
  return root;
}

/** Fill the placard. Returns true when the recommended route or the too-close state changed. */
export function updatePlacard(root, answer, T, { custom = false } = {}) {
  const q = (selector) => root.querySelector(selector);
  const route = q(".placard__route");
  const changed = route.textContent !== answer.best_label || root.classList.contains("is-close") !== answer.uncertain;
  root.classList.toggle("is-close", answer.uncertain);
  q(".placard__stamp").hidden = !answer.uncertain;
  text(q(".placard__kicker"), answer.uncertain ? T.verdict_leaning : T.verdict_recommended);
  text(route, answer.best_label);
  text(q(".placard__value"), answer.likely_inr);
  text(q(".placard__range"), fmt(T.verdict_range, { low: answer.low_inr, high: answer.high_inr }));
  text(q(".placard__runs"), fmt(T.verdict_runs, { n: answer.wins }));
  text(q(".placard__channel"), fmt(T.verdict_channel, { channel: answer.channel_label }));
  q(".placard__custom").hidden = !custom;
  if (changed && !reducedMotion()) {
    for (const el of [route, q(".placard__value")]) {
      el.animate([{ opacity: 0.3, transform: "translateY(6px)" }, { opacity: 1, transform: "none" }],
        { duration: 260, easing: "cubic-bezier(.23,1,.32,1)" });
    }
  }
  return changed;
}

/** One sentence for screen readers. */
export function summary(answer, T) {
  return answer.uncertain
    ? `${T.verdict_close} ${T.verdict_leaning}: ${answer.best_label}, ${answer.likely_inr}.`
    : `${T.verdict_recommended}: ${answer.best_label}, ${answer.likely_inr}. ${fmt(T.verdict_runs, { n: answer.wins })}.`;
}

/* ---------- four routes on one scale ---------- */

// A round step for the axis, about four ticks across the range.
function niceStep(span) {
  const raw = span / 4;
  const magnitude = 10 ** Math.floor(Math.log10(raw));
  const norm = raw / magnitude;
  return (norm < 1.5 ? 1 : norm < 3 ? 2 : norm < 7 ? 5 : 10) * magnitude;
}

function buildInstrument(root, routes, T) {
  root.replaceChildren(
    h("div", { class: "instrument__axis", "aria-hidden": "true" }, h("span"), h("div", { class: "instrument__scale" })),
    ...routes.map((route, i) => h("div", { class: "instrument__row", dataset: { route: route.key } },
      h("div", { class: "instrument__name" },
        h("span", { class: "instrument__no" }, String(i + 1).padStart(2, "0")),
        h("span", {}, route.label),
        h("span", { class: "instrument__meta" },
          h("span", { class: "instrument__wins" }),
          h("span", { class: "instrument__tag", hidden: true }))),
      h("div", { class: "instrument__track", role: "img" },
        h("div", { class: "instrument__lines", "aria-hidden": "true" }),
        h("div", { class: "instrument__zero", title: T.zero }),
        h("div", { class: "instrument__bar" }),
        h("div", { class: "instrument__needle" }),
        h("div", { class: "instrument__likely" }),
        h("div", { class: "instrument__reason", hidden: true })),
      h("div", { class: "instrument__ends" }, h("span", { class: "instrument__low" }), h("span", { class: "instrument__high" })))),
  );
}

/** The nodes persist between answers, so bars and marks glide to their new places. */
export function updateInstrument(root, answer, T) {
  if (!root.firstChild) buildInstrument(root, answer.routes, T);
  const live = answer.routes.filter((r) => r.feasible);
  let lo = Math.min(0, ...live.map((r) => r.low));
  let hi = Math.max(1, ...live.map((r) => r.high));
  const step = niceStep(hi - lo);
  hi = Math.ceil(hi / step) * step;
  // a small dip below ₹0 (recycling often lands at −₹10) gets just enough room to show, not a whole step
  lo = lo < -step / 2 ? Math.floor(lo / step) * step : lo < 0 ? lo - (hi - lo) * 0.03 : 0;
  const pos = (v) => ((v - lo) / (hi - lo)) * 100;

  const ticks = [];
  for (let v = Math.ceil(lo / step) * step; v <= hi + step / 2; v += step) ticks.push(v);
  root.querySelector(".instrument__scale").replaceChildren(
    ...ticks.map((v) => h("span", { class: "instrument__tick", style: { left: `${pos(v)}%` } }, inr(v))));
  for (const lines of root.querySelectorAll(".instrument__lines")) {
    lines.replaceChildren(...ticks.map((v) => h("span", { style: { left: `${pos(v)}%` } })));
  }

  for (const route of answer.routes) {
    const row = root.querySelector(`[data-route="${route.key}"]`);
    const q = (selector) => row.querySelector(selector);
    const marks = [".instrument__bar", ".instrument__needle", ".instrument__likely", ".instrument__zero"].map(q);
    row.classList.toggle("is-best", route.best && !answer.uncertain);
    row.classList.toggle("is-lean", route.best && answer.uncertain);
    row.classList.toggle("is-none", !route.feasible);
    const tag = q(".instrument__tag");
    tag.hidden = !route.best;
    text(tag, answer.uncertain ? T.route_lean_tag : T.route_best_tag);
    q(".instrument__reason").hidden = route.feasible;
    q(".instrument__ends").hidden = !route.feasible;
    for (const mark of marks) mark.hidden = !route.feasible;
    if (!route.feasible) {
      text(q(".instrument__reason"), route.reason);
      text(q(".instrument__wins"), "");
      q(".instrument__track").setAttribute("aria-label", `${route.label}: ${route.reason}`);
      continue;
    }
    const [bar, needle, likely, zero] = marks;
    const left = pos(route.low);
    const mid = pos(route.likely);
    bar.style.left = `${left}%`;
    bar.style.width = `${Math.max(pos(route.high) - left, 0.4)}%`;
    needle.style.left = `${mid}%`;
    likely.style.left = `${mid}%`;
    likely.classList.toggle("is-start", mid < 12);
    likely.classList.toggle("is-end", mid > 82);
    zero.style.left = `${pos(0)}%`;
    text(likely, route.likely_inr);
    text(q(".instrument__wins"), fmt(T.route_wins, { n: route.wins }));
    text(q(".instrument__low"), `${T.route_low} ${route.low_inr}`);
    text(q(".instrument__high"), `${T.route_high} ${route.high_inr}`);
    q(".instrument__track").setAttribute("aria-label",
      `${route.label}: ${T.route_low} ${route.low_inr}, ${T.route_likely} ${route.likely_inr}, ${T.route_high} ${route.high_inr}`);
  }
}

/* ---------- same phone at the three repair channels ---------- */

export function renderPlates(list, channels, T, onUse) {
  list.replaceChildren(...channels.map((c) => {
    if (c.error) {
      return h("li", { class: "plate" }, h("h3", { class: "plate__channel" }, c.label), h("p", { class: "plate__runs" }, c.error));
    }
    return h("li", { class: `plate${c.current ? " is-current" : ""}${c.uncertain ? " is-close" : ""}` },
      c.current && h("p", { class: "plate__here" }, T.compare_entered),
      h("h3", { class: "plate__channel" }, c.label),
      c.uncertain && h("p", { class: "plate__flag" }, T.verdict_close),
      h("p", { class: "plate__lead" }, c.uncertain ? T.verdict_leaning : T.verdict_recommended),
      h("p", { class: "plate__route" }, c.best_label),
      h("p", { class: "plate__value" }, c.likely_inr),
      h("p", { class: "plate__runs" }, fmt(T.verdict_runs, { n: c.wins })),
      h("p", { class: "plate__repair" }, `${T.compare_repair}: `, h("b", {}, c.repair_feasible ? c.repair_inr : T.route_not_possible)),
      !c.current && onUse && h("button", {
        class: "btn btn--small", type: "button", "aria-label": `${T.compare_use}: ${c.label}`, onclick: () => onUse(c.channel),
      }, T.compare_use),
    );
  }));
}

/* ---------- why, and the price notes kept apart ---------- */

export function renderWhy(list, notes, answer) {
  list.replaceChildren(...answer.why.map((line) => h("li", {}, line)));
  notes.hidden = answer.notes.length === 0;
  notes.querySelector(".marginalia__list").replaceChildren(...answer.notes.map((note) => h("p", {}, note)));
}

/* ---------- where to take it ---------- */

export function renderRecyclers(body, recyclers) {
  if (recyclers.state !== "ok") {
    body.replaceChildren(h("p", { class: "panel panel--empty" }, recyclers.message));
    return;
  }
  body.replaceChildren(h("div", { class: "register-wrap" }, h("table", { class: "mini-table" },
    h("thead", {}, h("tr", {}, ...recyclers.columns.map((c) => h("th", { scope: "col" }, c)))),
    h("tbody", {}, ...recyclers.rows.map((row) => h("tr", {}, ...row.map((cell) => h("td", {}, cell))))))));
}

/* ---------- sliders paint their filled part ---------- */

export function paintSlider(input) {
  const share = (Number(input.value) - Number(input.min)) / (Number(input.max) - Number(input.min));
  input.style.setProperty("--fill", `${share * 100}%`);
}
