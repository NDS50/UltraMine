// Where the prices come from: every price in use, searchable, with old and undated quotes marked.

import { $, h, text } from "./dom.js";
import { fmt } from "./format.js";
import { getJSON } from "./api.js";

const MONEY = new Set(["new", "used", "labour"]);
let T;
let rows = [];
let loaded = false;

export function initPrices(boot) {
  T = boot.text;
  const cols = T.prices_cols;
  $("#prices-head").replaceChildren(...["part", "channel", "applies_to", "new", "used", "labour", "source", "date", "status"]
    .map((key) => h("th", { scope: "col", class: MONEY.has(key) ? "is-money" : null }, cols[key])));
  $("#p-status").replaceChildren(...[["all", T.prices_filter_all], ["flagged", T.prices_filter_flagged]]
    .map(([value, label]) => h("label", { class: "option" },
      h("input", { type: "radio", name: "p-status", value, checked: value === "all" }),
      h("span", { class: "option__face" }, label))));
  $("#p-channel").append(...boot.channels.map((c) => h("option", { value: c.key }, c.label)));
  let timer = 0;
  $("#p-search").addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(filter, 120);
  });
  $("#p-channel").addEventListener("change", filter);
  $("#p-status").addEventListener("change", filter);
}

/** Called by the router; the register loads the first time it's opened. */
export async function showPrices() {
  if (loaded) return;
  loaded = true;
  try {
    const data = await getJSON("/api/prices");
    text($("#prices-loaded"), data.loaded);
    text($("#prices-fresh"), data.fresh);
    rows = data.rows.map((r) => ({
      r,
      el: row(r, data.status),
      haystack: [r.part, r.channel_label, r.applies_to, r.source, r.date].join(" ").toLowerCase(),
    }));
    $("#prices-rows").replaceChildren(...rows.map((x) => x.el));
    filter();
  } catch (err) {
    loaded = false;
    const box = $("#prices-fresh");
    box.className = "panel panel--error";
    text(box, err.offline ? T.error_offline : err.message);
  }
}

function row(r, status) {
  return h("tr", {},
    h("td", {}, r.part), h("td", {}, r.channel_label), h("td", {}, r.applies_to),
    h("td", { class: "is-money" }, r.new), h("td", { class: "is-money" }, r.used), h("td", { class: "is-money" }, r.labour),
    h("td", {}, r.source), h("td", { class: "is-date" }, r.date),
    h("td", {}, h("span", { class: `badge badge--${r.status}` }, status[r.status])));
}

function filter() {
  const query = $("#p-search").value.trim().toLowerCase();
  const channel = $("#p-channel").value;
  const flaggedOnly = $('input[name="p-status"]:checked')?.value === "flagged";
  let shown = 0;
  for (const x of rows) {
    const visible = (!query || x.haystack.includes(query)) && (!channel || x.r.channel === channel)
      && (!flaggedOnly || x.r.status !== "ok");
    x.el.hidden = !visible;
    if (visible) shown += 1;
  }
  $("#prices-none").hidden = shown > 0;
  text($("#prices-count"), fmt(T.prices_count, { shown, total: rows.length }));
}
