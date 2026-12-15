// Check a phone: collect the phone, ask the server, lay out the answer. No number is computed here.

import { $, $$, h, text, reducedMotion } from "./dom.js";
import { fmt, inr } from "./format.js";
import { Problem, downloadSlip, postJSON } from "./api.js";
import * as R from "./render.js";
import { initPhotoCheck } from "./photo.js";

const STORE = "urbanmine.phone";
const state = { phone: null, discounts: {} };
let T;
let boot;
let timer = 0;
let busyTimer = 0;
let seq = 0;
let controller = null;
let last = null; // the last result on screen
let placardInView = true;
let active = false;
let photo = null; // the photo check, for resetting it when another phone loads

export function initCheck(bootstrap) {
  boot = bootstrap;
  T = boot.text;
  const saved = restore();
  state.phone = saved?.phone ?? structuredClone(boot.defaults);
  state.discounts = saved?.discounts ?? {};
  R.buildPlacard($("#placard"), T);
  $("#cases").replaceChildren(...boot.cases.map((c, i) => h("li", {}, R.caseCard(c, i, T, () => loadCase(c)))));
  buildChoices();
  wireFields();
  wireAnswer();
  $("#brands").replaceChildren(...[...new Set(boot.catalog.map((r) => r.brand))].map((b) => h("option", { value: b })));
  R.renderRecyclers($("#recyclers-body"), boot.recyclers);
  // the photo check writes accepted fields into state.phone; the form then redraws and asks for a new answer
  photo = initPhotoCheck(state, () => {
    sync();
    changed(0);
  }, T);
  sync();
  run();
}

/** Called by the router whenever the view changes. */
export function showCheck(on) {
  active = on;
  updateReadout();
}

/** Load a saved phone by id (used by the home page's buttons). */
export function openCase(id) {
  const item = boot?.cases.find((c) => c.id === id);
  if (item) loadCase(item);
}

function loadCase(item) {
  photo?.reset(); // a new phone: its photos and boxes go
  state.phone = structuredClone(item.phone);
  state.discounts = {}; // each saved phone starts from the placeholder discounts, as in app.py
  sync();
  for (const card of $$("#cases .case")) card.classList.toggle("is-loaded", card.dataset.case === item.id);
  text($("#case-note"), `${fmt(T.case_loaded, { title: item.title })} ${item.note}`);
  run();
}

/* ---------- inputs ---------- */

function option(type, name, value, label, extra = "") {
  return h("label", { class: `option ${extra}`.trim() },
    h("input", { type, name, value }),
    h("span", { class: "option__face" }, label));
}

function buildChoices() {
  $("#channel-options").replaceChildren(...boot.channels.map((c, i) => h("label", { class: "choice-plate" },
    h("input", { type: "radio", name: "channel", value: c.key }),
    h("span", { class: "choice-plate__face" },
      h("span", { class: "choice-plate__key", "aria-hidden": "true" }, String.fromCharCode(65 + i)),
      h("span", { class: "choice-plate__label" }, c.label)))));
  $("#screen-options").replaceChildren(...Object.entries(T.screen_options).map(([v, label]) => option("radio", "screen", v, label)));
  $("#fault-options").replaceChildren(...Object.entries(T.fault_options).map(([v, label]) => option("checkbox", "faults", v, label, "option--fault")));
  $("#board-options").replaceChildren(...Object.entries(T.board_options).map(([v, label]) => option("radio", "board", v, label)));

  for (const name of ["channel", "screen", "board"]) {
    for (const input of $$(`input[name="${name}"]`)) {
      input.addEventListener("change", () => {
        state.phone[name] = input.value;
        changed(0);
      });
    }
  }
  for (const input of $$('input[name="faults"]')) {
    input.addEventListener("change", () => {
      state.phone.faults = $$('input[name="faults"]:checked').map((i) => i.value);
      changed(0);
    });
  }
}

function wireFields() {
  for (const input of $$(".tool__inputs input[data-key]")) {
    const key = input.dataset.key;
    input.addEventListener("input", () => {
      if (input.type === "range") {
        state.phone[key] = Number(input.value);
        R.paintSlider(input);
        text($("#f-battery-out"), `${input.value}%`);
        changed(120);
      } else if (input.type === "text") {
        state.phone[key] = input.value;
        if (key === "brand") fillModels();
        changed(350);
      } else {
        if (validate(input)) state.phone[key] = Number(input.value);
        changed(350);
      }
    });
  }
}

/** Mark a number field that is empty or out of range, and say the range. */
function validate(input) {
  const ok = input.validity.valid && input.value !== "";
  input.setAttribute("aria-invalid", String(!ok));
  const error = $(`#${input.id}-err`);
  if (error) {
    const limit = (v) => (input.hasAttribute("data-money") ? inr(Number(v)) : Number(v).toLocaleString("en-IN"));
    error.hidden = ok;
    text(error, fmt(T.field_range, { min: limit(input.min), max: limit(input.max) }));
  }
  return ok;
}

const formValid = () => $$(".tool__inputs input[type=number]").every((i) => i.validity.valid && i.value !== "");

function fillModels() {
  const brand = state.phone.brand.trim().toLowerCase();
  const models = boot.catalog.filter((r) => !brand || r.brand.toLowerCase() === brand).map((r) => r.model);
  $("#models").replaceChildren(...models.map((m) => h("option", { value: m })));
}

/** Put the state into the controls (after a saved phone loads, or on start). */
function sync() {
  const p = state.phone;
  for (const input of $$(".tool__inputs input[data-key]")) {
    input.value = p[input.dataset.key] ?? "";
    if (input.type === "number") validate(input);
  }
  for (const input of $$('input[name="channel"], input[name="screen"], input[name="board"]')) input.checked = p[input.name] === input.value;
  for (const input of $$('input[name="faults"]')) input.checked = p.faults.includes(input.value);
  const battery = $("#f-battery");
  R.paintSlider(battery);
  text($("#f-battery-out"), `${battery.value}%`);
  fillModels();
  drawCondition();
}

function changed(delay) {
  drawCondition();
  clearTimeout(timer);
  timer = setTimeout(run, delay);
}

/* ---------- the condition drawing reflects what was entered ---------- */

function drawCondition() {
  const p = state.phone;
  const faults = new Set(p.faults);
  const noPower = faults.has("no_power");
  const worn = !noPower && (last?.assumptions.conditions ?? []).includes("battery_worn");
  const battery = $("#f-battery");
  battery.disabled = noPower;
  $("#battery-off").hidden = !noPower;

  const svg = $("#diagram");
  const screen = $("#dg-screen", svg);
  screen.classList.toggle("is-cracked", p.screen === "cracked_glass");
  screen.classList.toggle("is-dark", noPower || p.screen === "display_dead");
  $("#dg-cracks", svg).style.display = p.screen === "cracked_glass" ? "" : "none";
  text($("#dg-screen-text", svg), noPower ? T.fig_no_power : p.screen === "display_dead" ? T.screen_options.display_dead : "");
  const marked = {
    speaker: faults.has("speaker"), camera: faults.has("camera"), port: faults.has("port"),
    back: faults.has("back"), board: p.board === "yes",
  };
  for (const part of $$("[data-part]", svg)) part.classList.toggle("is-fault", Boolean(marked[part.dataset.part]));
  for (const el of $$('[data-show="water"]', svg)) el.style.display = faults.has("water") ? "" : "none";
  for (const el of $$('[data-show="back"]', svg)) el.style.display = faults.has("back") ? "" : "none";
  $("#dg-board-unknown", svg).style.display = p.board === "unknown" ? "" : "none";
  const level = $("#dg-level", svg);
  level.style.setProperty("--level", noPower ? 0 : p.battery / 100);
  level.classList.toggle("is-worn", worn);

  const names = [];
  if (p.screen !== "ok") names.push(T.screen_options[p.screen]);
  for (const f of p.faults) names.push(T.fault_options[f]);
  if (p.board !== "no") names.push(`${T.board}: ${T.board_options[p.board]}`);
  text($("#diagram-summary"), names.length ? names.join(" · ") : T.condition_none);
  svg.setAttribute("aria-label", fmt(T.diagram_label, { faults: names.length ? names.join(", ") : T.condition_none }));
}

/* ---------- ask the model ---------- */

async function run() {
  clearTimeout(timer);
  if (!formValid()) {
    setStale(true);
    return;
  }
  setStale(false);
  const id = ++seq;
  controller?.abort();
  controller = new AbortController();
  clearTimeout(busyTimer);
  busyTimer = setTimeout(() => $("#answer").classList.add("is-busy"), 200);
  try {
    const result = await postJSON("/api/recommend", { ...state.phone, discounts: state.discounts }, controller.signal);
    if (id !== seq) return;
    show(result);
    save();
  } catch (err) {
    if (err.name === "AbortError" || id !== seq) return;
    showProblem(err);
  } finally {
    if (id === seq) {
      clearTimeout(busyTimer);
      $("#answer").classList.remove("is-busy");
    }
  }
}

function setStale(stale) {
  $("#answer").classList.toggle("is-stale", stale);
  $(".placard__stale", $("#placard")).hidden = !stale;
  for (const button of $$("#slip-html, #slip-txt")) button.disabled = stale;
}

function show(result) {
  const before = last?.answer.best;
  last = result;
  const { answer, assumptions, channels } = result;
  $("#problem").hidden = true;
  $("#answer-body").hidden = false;
  if (R.updatePlacard($("#placard"), answer, T, { custom: assumptions.changed.length > 0 })) {
    text($("#answer-live"), R.summary(answer, T)); // announce only when the route or the too-close state changes
  }
  showAssumptions(assumptions);
  R.updateInstrument($("#instrument"), answer, T);
  R.renderPlates($("#plates"), channels, T, useChannel);
  $("#compare-same").hidden = !result.channels_same;
  R.renderWhy($("#why"), $("#notes"), answer);
  const recyclers = $("#recyclers");
  text($("#recyclers-summary"), answer.best === "recycle" ? T.recyclers_heading_best : T.recyclers_heading);
  if (answer.best === "recycle" && before !== "recycle") recyclers.open = true;
  drawCondition(); // a worn battery is known only once the model has looked at it
  updateReadout();
}

function showProblem(err) {
  const box = $("#problem");
  const offline = err instanceof Problem && err.offline;
  text($("#problem-title"), offline ? box.dataset.offlineTitle : err.heading || T.error_heading);
  text($("#problem-text"), offline ? box.dataset.offlineText : err.message);
  box.hidden = false;
  $("#answer-body").hidden = true;
  last = null;
  updateReadout();
}

/* ---------- the unmeasured as-is discounts ---------- */

function showAssumptions(a) {
  const list = $("#assume-list");
  $("#assume").hidden = a.sliders.length === 0;
  const keep = new Set(a.sliders.map((s) => s.key));
  for (const row of [...list.children]) if (!keep.has(row.dataset.key)) row.remove();
  for (const s of a.sliders) {
    let row = list.querySelector(`[data-key="${s.key}"]`);
    if (!row) {
      row = sliderRow(s);
      list.append(row);
    }
    row.style.setProperty("--base", s.base);
    row.dataset.base = s.base;
    const input = row.querySelector("input");
    if (document.activeElement !== input) input.value = s.value; // never move a slider under the finger
    R.paintSlider(input);
    text(row.querySelector("output"), `${input.value}%`);
    text(row.querySelector(".assume__base"), fmt(T.assume_base, { pct: s.base }));
    row.querySelector(".link-button").hidden = Number(input.value) === s.base;
  }
  $("#assume-changed").hidden = a.changed.length === 0;
}

function sliderRow(s) {
  const id = `disc-${s.key}`;
  const input = h("input", { class: "slider", id, type: "range", min: 0, max: 90, step: 1, value: s.value, "aria-describedby": `${id}-meta` });
  const output = h("output", { for: id }, `${s.value}%`);
  const row = h("div", { class: "assume__row", dataset: { key: s.key } },
    h("label", { for: id }, s.label),
    h("div", { class: "assume__control" },
      h("div", { class: "assume__track" }, input, h("span", { class: "assume__mark", "aria-hidden": "true" })),
      output),
    h("p", { class: "assume__meta", id: `${id}-meta` },
      h("span", { class: "assume__base" }),
      h("button", { class: "link-button", type: "button", onclick: reset }, T.assume_reset)));
  input.addEventListener("input", () => {
    state.discounts[s.key] = Number(input.value);
    R.paintSlider(input);
    text(output, `${input.value}%`);
    changed(90);
  });
  function reset() {
    delete state.discounts[s.key];
    input.value = row.dataset.base;
    R.paintSlider(input);
    text(output, `${input.value}%`);
    input.focus();
    changed(0);
  }
  return row;
}

/* ---------- actions on the answer ---------- */

function useChannel(channel) {
  state.phone.channel = channel;
  sync();
  run();
  $("#plates").focus({ preventScroll: true });
}

function wireAnswer() {
  new IntersectionObserver(([entry]) => {
    placardInView = entry.isIntersecting;
    updateReadout();
  }, { threshold: 0.2 }).observe($("#placard"));
  $("#readout-btn").addEventListener("click", () => {
    $("#placard").scrollIntoView({ behavior: reducedMotion() ? "auto" : "smooth", block: "center" });
  });
  $("#slip-html").addEventListener("click", () => slip("html"));
  $("#slip-txt").addEventListener("click", () => slip("txt"));
  $("#print").addEventListener("click", () => window.print());
}

/** The pinned bar shows the answer only while the placard itself is out of sight. */
function updateReadout() {
  const bar = $("#readout");
  const on = Boolean(active && last);
  bar.hidden = !on;
  document.body.classList.toggle("has-readout", on);
  const visible = on && !placardInView;
  bar.classList.toggle("is-off", !visible);
  bar.inert = !visible;
  if (!last) return;
  const a = last.answer;
  bar.classList.toggle("is-close", a.uncertain);
  text($("#readout-kicker"), a.uncertain ? T.verdict_close : T.verdict_recommended);
  text($("#readout-route"), a.uncertain ? `${T.verdict_leaning} ${a.best_label}` : a.best_label);
  text($("#readout-value"), a.likely_inr);
  text($("#readout-runs"), fmt(T.verdict_runs, { n: a.wins }));
}

async function slip(format) {
  const button = $(`#slip-${format}`);
  button.disabled = true;
  try {
    await downloadSlip({ ...state.phone, discounts: state.discounts }, format);
  } catch (err) {
    showProblem(err);
  } finally {
    button.disabled = false;
  }
}

/* ---------- the phone survives a reload of the page (this browser tab only) ---------- */

function save() {
  try {
    sessionStorage.setItem(STORE, JSON.stringify(state));
  } catch {
    // private mode or storage off: nothing to keep
  }
}

function restore() {
  try {
    const saved = JSON.parse(sessionStorage.getItem(STORE) ?? "null");
    const p = saved?.phone;
    const known = p && Object.keys(boot.defaults).every((k) => k in p)
      && boot.channels.some((c) => c.key === p.channel) && p.screen in T.screen_options && p.board in T.board_options;
    return known ? saved : null;
  } catch {
    return null;
  }
}
