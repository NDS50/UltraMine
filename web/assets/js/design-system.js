// Design-system page: tokens measured live, and every answer component drawn from a real model run.

import { $, $$, h, text } from "./dom.js";
import { getJSON, postJSON } from "./api.js";
import * as R from "./render.js";

const TOKENS = [
  ["--ivory", "The page"], ["--paper", "Placards, cards, fields"], ["--edge", "Slab edges, quiet fills"],
  ["--ink", "All text"], ["--ink-soft", "Secondary text"],
  ["--forest", "Recommended route, primary action, selected"], ["--forest-deep", "Hover on forest, the dark section"],
  ["--forest-wash", "Tint behind selected things"],
  ["--amber", "Too close to call and faults. Fills only"], ["--amber-wash", "Hatching for too close"],
  ["--amber-ink", "Amber text on light surfaces"],
  ["--pink", "Unverified: the placeholder label. Fills only"], ["--pink-wash", "Placeholder banner"],
  ["--lavender", "Routes that aren't the answer. Fills only"], ["--lavender-wash", "Price notes"],
];

function luminance(hex) {
  const [r, g, b] = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255)
    .map((c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function ratio(a, b) {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return ((hi + 0.05) / (lo + 0.05)).toFixed(1);
}

function swatches() {
  const css = getComputedStyle(document.documentElement);
  const value = (name) => css.getPropertyValue(name).trim();
  const ink = value("--ink");
  const ivory = value("--ivory");
  $("#ds-swatches").replaceChildren(...TOKENS.map(([name, role]) => {
    const hex = value(name);
    return h("li", { class: "ds__swatch" },
      h("span", { class: "ds__chip", style: { background: `var(${name})` } }),
      h("code", { class: "mono" }, name), h("span", { class: "mono" }, ` ${hex}`),
      h("p", {}, role),
      h("p", { class: "ds__ratio mono" }, `ink on it ${ratio(ink, hex)}:1 · it on ivory ${ratio(hex, ivory)}:1`));
  }));
}

async function components() {
  const boot = await getJSON("/api/bootstrap");
  const T = boot.text;
  const redmi = boot.cases.find((c) => c.id === "redmi_cracked") ?? boot.cases[0];
  const [ok, close, prices] = await Promise.all([
    postJSON("/api/recommend", { ...boot.defaults }),
    postJSON("/api/recommend", { ...redmi.phone, discounts: { cracked_glass: 45 } }),
    getJSON("/api/prices"),
  ]);
  text($("#ds-answer-note"), `Left: the starting phone (${boot.defaults.brand} ${boot.defaults.model}). Right: the saved ${redmi.title} `
    + "with buyers knocking 45% off for cracked glass, an assumption until the shop survey measures it.");
  R.updatePlacard(R.buildPlacard($("#ds-ok"), T), ok.answer, T);
  R.updatePlacard(R.buildPlacard($("#ds-close"), T), close.answer, T, { custom: true });
  R.updateInstrument($("#ds-routes"), close.answer, T);
  R.renderPlates($("#ds-plates"), close.channels, T, null);
  R.renderWhy($("#ds-why"), $("#ds-notes"), close.answer);
  R.renderRecyclers($("#ds-recyclers"), boot.recyclers);
  // a saved phone opens in the tool: the tool picks it up from this tab's session storage
  $("#ds-cases").replaceChildren(...boot.cases.map((c, i) => h("li", {}, R.caseCard(c, i, T, () => {
    try {
      sessionStorage.setItem("urbanmine.phone", JSON.stringify({ phone: c.phone, discounts: {} }));
    } catch {
      // storage off: the tool opens with its starting phone
    }
    location.href = "/#/check";
  }))));
  const cols = T.prices_cols;
  $("#ds-register-head").replaceChildren(...["part", "channel", "applies_to", "new", "source", "date", "status"].map((k) => h("th", { scope: "col" }, cols[k])));
  $("#ds-register").replaceChildren(...prices.rows.slice(0, 6).map((r) => h("tr", {},
    h("td", {}, r.part), h("td", {}, r.channel_label), h("td", {}, r.applies_to), h("td", { class: "is-money" }, r.new),
    h("td", {}, r.source), h("td", { class: "is-date" }, r.date), h("td", {}, h("span", { class: `badge badge--${r.status}` }, prices.status[r.status])))));
}

swatches();
for (const input of $$(".slider")) {
  R.paintSlider(input);
  input.addEventListener("input", () => {
    R.paintSlider(input);
    text(input.parentElement.querySelector("output"), `${input.value}%`);
  });
}
components().catch((err) => {
  text($("#ds-answer-note"), err.offline ? "The server isn't answering: start python server.py." : String(err.message ?? err));
});
