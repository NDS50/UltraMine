// Photo check: a photo of the front (screen on) and of the back suggest the visible damage, and the person confirms it
// before anything is valued. The quality check is measured here in the browser. The damage check asks the server
// (POST /api/inspect) and, whenever that isn't available, goes straight to marking the damage by hand. Nothing is
// guessed, photos and boxes live in memory only, and a sample is always labelled as one.

import { $, $$, h, text, reducedMotion } from "./dom.js";
import { fmt } from "./format.js";
import { getJSON, postForm } from "./api.js";

const BLUR_MIN = 60; // variance of the Laplacian on a 256 px grey copy; below this the photo is too blurry
const DARK_BELOW = 0.2; // mean luminance, 0 to 1
const BRIGHT_ABOVE = 0.9;
const QUALITY_SIDE = 256;
const LONG_SIDE = 1280; // photos are redrawn at this size before upload, which also drops EXIF data
const JPEG_QUALITY = 0.85;
const TIMEOUT_MS = 15000;
const SUGGEST_AT = 0.6; // the /api/inspect contract: suggest at 0.6 or above, unsure from 0.35, ignore below
const UNSURE_FROM = 0.35;
const SLOTS = ["front", "back"];
const LABELS = ["screen_crack", "display_dark", "back_crack", "camera_lens_crack"];
const FIELD = {
  screen_crack: ["screen", "cracked_glass"],
  display_dark: ["screen", "display_dead"],
  back_crack: ["faults", "back"],
  camera_lens_crack: ["faults", "camera"],
};
const SAMPLE = { image: "/assets/img/sample_cracked_front.jpg", annotation: "/assets/data/sample_annotation.json" };
const SVG = "http://www.w3.org/2000/svg";

let T = {};
let P = {}; // the photo check's text (ui/text.py, "photo")
let state = null;
let onApply = () => {};
let result = null; // the last answer from /api/inspect, or the sample
let busy = false;
let draft = null; // the box being drawn by hand
let nextMark = 1;
const shots = {};
const els = {};

/**
 * Build the photo check into #photo-check. `onApply` runs after accepted fields are written into state.phone, so the
 * form can redraw its inputs and ask for a new answer. Returns { reset } for "new phone".
 */
export function initPhotoCheck(appState, apply, words) {
  state = appState;
  onApply = apply;
  T = words;
  P = words.photo;
  for (const slot of SLOTS) shots[slot] = emptyShot();
  const root = $("#photo-check");
  root.replaceChildren(
    h("h2", { class: "block__title", id: "photo-title" }, P.heading, h("span", { class: "photo__optional" }, P.optional)),
    h("p", { class: "block__help" }, P.help),
    h("div", { class: "photo__slots" }, ...SLOTS.map(buildSlot)),
    h("div", { class: "actions photo__actions" },
      els.analyse = h("button", { class: "btn btn--primary", type: "button", onclick: analyse }, P.analyse),
      els.clear = h("button", { class: "btn btn--quiet", type: "button", onclick: reset }, P.clear),
      h("button", { class: "link-button photo__sample", type: "button", onclick: loadSample }, P.sample)),
    els.status = h("p", { class: "photo__status", role: "status" }),
    els.notes = h("ul", { class: "photo__notes" }),
    els.flag = h("div", { class: "panel panel--error photo__flag", hidden: true },
      h("p", { class: "panel__title" }, P.inspect), h("p", {}, P.inspect_text)),
    buildSuggest(),
    h("p", { class: "panel panel--note photo__cannot" }, P.cannot, " ",
      h("button", { class: "link-button", type: "button", onclick: toChecks }, P.cannot_link)),
  );
  refresh();
  return { reset };
}

/** Blur (variance of the Laplacian) and brightness of a photo, measured on a 256 px grey copy. */
export function qualityOf(bitmap) {
  const scale = Math.min(1, QUALITY_SIDE / Math.max(bitmap.width, bitmap.height));
  const w = Math.max(3, Math.round(bitmap.width * scale));
  const ht = Math.max(3, Math.round(bitmap.height * scale));
  const canvas = Object.assign(document.createElement("canvas"), { width: w, height: ht });
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  ctx.drawImage(bitmap, 0, 0, w, ht);
  const { data } = ctx.getImageData(0, 0, w, ht);
  const grey = new Float32Array(w * ht);
  let sum = 0;
  for (let i = 0, p = 0; p < grey.length; i += 4, p++) {
    grey[p] = 0.299 * data[i] + 0.587 * data[i + 1] + 0.114 * data[i + 2];
    sum += grey[p];
  }
  // 3×3 Laplacian (0 1 0 / 1 −4 1 / 0 1 0) over the inner pixels; running mean and variance
  let n = 0;
  let mean = 0;
  let m2 = 0;
  for (let y = 1; y < ht - 1; y++) {
    for (let x = 1; x < w - 1; x++) {
      const p = y * w + x;
      const lap = grey[p - w] + grey[p + w] + grey[p - 1] + grey[p + 1] - 4 * grey[p];
      n += 1;
      const d = lap - mean;
      mean += d / n;
      m2 += d * (lap - mean);
    }
  }
  const blur = n ? m2 / n : 0;
  const brightness = sum / grey.length / 255;
  const issues = [];
  if (blur < BLUR_MIN) issues.push("too_blurry");
  if (brightness < DARK_BELOW) issues.push("too_dark");
  if (brightness > BRIGHT_ABOVE) issues.push("too_bright");
  return { ok: issues.length === 0, blur: Math.round(blur * 10) / 10, brightness: Math.round(brightness * 100) / 100, issues };
}

/** Draw detection boxes, each with a label chip, over a photo. The SVG's viewBox is the photo's size in pixels. */
export function drawBoxes(svg, detections) {
  const { width: W, height: H } = svg.viewBox.baseVal;
  const size = Math.max(W, H) * 0.026;
  svg.replaceChildren(...detections.map((d) => {
    const [x1, y1, x2, y2] = d.box;
    const x = x1 * W;
    const y = y1 * H;
    const g = svgEl("g", { class: `box box--${d.kind ?? "model"}` });
    if (d.kind !== "draft") {
      g.setAttribute("role", "img");
      g.setAttribute("aria-label", fmt(P.box_label, { label: P.labels[d.label], confidence: confidenceText(d) }));
    }
    g.append(svgEl("rect", { class: "box__frame", x, y, width: (x2 - x1) * W, height: (y2 - y1) * H }));
    if (d.kind !== "draft") {
      const caption = boxCaption(d);
      const cw = caption.length * size * 0.62 + size * 0.8;
      const ch = size * 1.5;
      const cx = Math.max(0, Math.min(x, W - cw));
      const cy = y - ch >= 0 ? y - ch : y;
      g.append(svgEl("rect", { class: "box__chip", x: cx, y: cy, width: cw, height: ch }),
        svgEl("text", { class: "box__text", x: cx + size * 0.4, y: cy + ch * 0.72, "font-size": size }, caption));
    }
    return g;
  }));
}

/* ---------- building the slots ---------- */

function emptyShot() {
  return { blob: null, url: "", width: 0, height: 0, quality: null, marks: [], sample: false };
}

function buildSlot(slot) {
  const name = P[`slot_${slot}`];
  const e = (els[slot] = {});
  const picker = (camera) => {
    const input = h("input", { type: "file", accept: "image/*", hidden: true, capture: camera ? "environment" : null });
    input.addEventListener("change", () => {
      if (input.files[0]) addPhoto(slot, input.files[0]);
      input.value = "";
    });
    return input;
  };
  e.camera = picker(true);
  e.file = picker(false);
  e.img = h("img", { class: "shot__img", alt: fmt(P.photo_alt, { slot: name }), hidden: true });
  e.svg = svgEl("svg", { class: "shot__boxes", viewBox: "0 0 1 1" });
  e.banner = h("p", { class: "shot__banner", hidden: true }, P.sample_banner);
  e.empty = h("p", { class: "shot__empty" }, P.drop);
  e.frame = h("div", { class: "shot__frame", tabindex: "0", role: "button", "aria-label": fmt(P.add_label, { slot: name }) },
    e.banner, h("div", { class: "shot__stage" }, e.img, e.svg), e.empty);
  e.chip = h("span", { class: "qchip", hidden: true });
  e.mark = h("button", { class: "btn btn--small btn--quiet", type: "button", "aria-pressed": "false", onclick: () => setMarking(slot) }, P.mark);
  e.marker = buildMarker(slot);
  e.marks = h("ul", { class: "shot__marks" });
  e.root = h("div", { class: "shot", dataset: { slot } },
    h("div", { class: "shot__head" }, h("h3", { class: "shot__title" }, name), e.chip),
    e.frame,
    h("ul", { class: "shot__guide" }, ...P[`guide_${slot}`].map((line) => h("li", {}, line))),
    h("div", { class: "shot__buttons" },
      h("button", { class: "btn btn--small btn--quiet", type: "button", onclick: () => e.camera.click() }, P.take),
      h("button", { class: "btn btn--small btn--quiet", type: "button", onclick: () => e.file.click() }, P.choose),
      e.mark, e.camera, e.file),
    e.marker, e.marks);

  // the empty frame is the drop zone: click, Enter or Space opens the file chooser
  e.frame.addEventListener("click", () => {
    if (!shots[slot].url) e.file.click();
  });
  e.frame.addEventListener("keydown", (ev) => {
    if (ev.target === e.frame && (ev.key === "Enter" || ev.key === " ")) {
      ev.preventDefault();
      e.file.click();
    }
  });
  e.frame.addEventListener("dragover", (ev) => {
    ev.preventDefault();
    e.frame.classList.add("is-over");
  });
  e.frame.addEventListener("dragleave", () => e.frame.classList.remove("is-over"));
  e.frame.addEventListener("drop", (ev) => {
    ev.preventDefault();
    e.frame.classList.remove("is-over");
    const file = ev.dataTransfer?.files?.[0];
    if (file) addPhoto(slot, file);
  });

  // marking by hand: pointer events, so a finger works as well as a mouse
  e.svg.addEventListener("pointerdown", (ev) => startDraw(slot, ev));
  e.svg.addEventListener("pointermove", (ev) => moveDraw(slot, ev));
  e.svg.addEventListener("pointerup", () => endDraw(slot));
  e.svg.addEventListener("pointercancel", () => endDraw(slot));
  return e.root;
}

function buildMarker(slot) {
  const name = `photo-mark-${slot}`;
  const first = slot === "back" ? "back_crack" : "screen_crack";
  return h("fieldset", { class: "group shot__marker", hidden: true },
    h("legend", { class: "group__label" }, P.mark_which),
    h("p", { class: "field__help" }, P.mark_help),
    h("div", { class: "segmented" }, ...LABELS.map((label) => h("label", { class: "option" },
      h("input", { type: "radio", name, value: label, checked: label === first }),
      h("span", { class: "option__face" }, P.labels[label])))),
    h("div", { class: "actions" },
      h("button", { class: "btn btn--small btn--primary", type: "button", onclick: () => addMark(slot) }, P.mark_add),
      h("button", { class: "btn btn--small btn--quiet", type: "button", onclick: () => setMarking(slot, false) }, P.mark_cancel)));
}

function buildSuggest() {
  els.from = h("p", { class: "photo__from" });
  els.screen = h("dd", {});
  els.faults = h("dd", {});
  els.accept = h("button", { class: "btn btn--primary", type: "button", onclick: accept }, P.accept);
  els.suggest = h("section", { class: "photo__suggest", "aria-labelledby": "photo-suggest-title", hidden: true },
    h("h3", { class: "photo__suggest-title", id: "photo-suggest-title" }, P.suggest_heading),
    els.from,
    h("dl", { class: "photo__fields" }, h("dt", {}, P.suggest_screen), els.screen, h("dt", {}, P.suggest_faults), els.faults),
    h("div", { class: "actions" },
      els.accept,
      h("button", { class: "btn btn--quiet", type: "button", onclick: toChecks }, P.edit)));
  return els.suggest;
}

/* ---------- photos ---------- */

/** Redraw at 1280 px on the longest side and re-encode as JPEG: smaller to send, and no EXIF data. */
async function prepare(file) {
  const bitmap = await createImageBitmap(file, { imageOrientation: "from-image" });
  try {
    const scale = Math.min(1, LONG_SIDE / Math.max(bitmap.width, bitmap.height));
    const width = Math.round(bitmap.width * scale);
    const height = Math.round(bitmap.height * scale);
    const canvas = Object.assign(document.createElement("canvas"), { width, height });
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#fff"; // a transparent PNG gets a plain background rather than black
    ctx.fillRect(0, 0, width, height);
    ctx.drawImage(bitmap, 0, 0, width, height);
    const blob = await new Promise((resolve, reject) =>
      canvas.toBlob((b) => (b ? resolve(b) : reject(new Error("encode"))), "image/jpeg", JPEG_QUALITY));
    return { blob, width, height, quality: qualityOf(bitmap) };
  } finally {
    bitmap.close();
  }
}

async function addPhoto(slot, file) {
  let prepared;
  try {
    prepared = await prepare(file);
  } catch {
    say(P.unreadable);
    return;
  }
  if (SLOTS.some((s) => shots[s].sample)) clearShots(); // a real photo replaces the sample
  put(slot, prepared, false);
  result = null; // an answer belongs to the photos it was given
  say("");
  refresh();
}

function put(slot, prepared, sample) {
  const old = shots[slot];
  if (old.url) URL.revokeObjectURL(old.url);
  shots[slot] = { ...emptyShot(), ...prepared, url: URL.createObjectURL(prepared.blob), sample };
  if (draft?.slot === slot) draft = null;
}

function clearShots() {
  for (const slot of SLOTS) {
    if (shots[slot].url) URL.revokeObjectURL(shots[slot].url);
    shots[slot] = emptyShot();
    setMarking(slot, false);
  }
}

/** Forget every photo and box (new phone, or Clear photos). */
function reset() {
  clearShots();
  result = null;
  draft = null;
  say("");
  refresh();
}

/* ---------- asking the server, with the fallback that always works ---------- */

async function analyse() {
  const form = new FormData();
  for (const slot of SLOTS) {
    if (shots[slot].blob && !shots[slot].sample) form.append(slot, shots[slot].blob, `${slot}.jpg`);
  }
  if (![...form.keys()].length) {
    say(P.need_photo);
    return;
  }
  busy = true;
  say(P.analysing);
  refresh();
  let answer = null;
  try {
    answer = clean(await postForm("/api/inspect", form, TIMEOUT_MS));
  } catch {
    answer = null; // offline, 404, 5xx, timeout or an unreadable answer: all mean "not available"
  }
  busy = false;
  if (!answer || answer.source === "unavailable" || answer.source === "sample") {
    result = null;
    say(P.unavailable);
    const slot = SLOTS.find((s) => shots[s].url);
    if (slot) setMarking(slot, true);
  } else {
    result = answer;
    say(fmt(P.source_line, { source: sourceName(answer) }));
  }
  refresh();
}

/** Keep only what the contract allows, so a malformed answer can't put anything odd on screen. */
function clean(answer) {
  if (!answer || typeof answer !== "object" || typeof answer.source !== "string") return null;
  const unit = (v) => Math.min(1, Math.max(0, Number(v)));
  const detections = (Array.isArray(answer.detections) ? answer.detections : [])
    .filter((d) => d && LABELS.includes(d.label) && SLOTS.includes(d.image) && Array.isArray(d.box) && d.box.length === 4)
    .map((d) => ({
      image: d.image,
      label: d.label,
      confidence: typeof d.confidence === "number" ? unit(d.confidence) : null,
      box: d.box.map(unit),
    }))
    .filter((d) => d.box[2] > d.box[0] && d.box[3] > d.box[1]);
  const s = answer.suggested ?? {};
  return {
    source: answer.source,
    model_version: typeof answer.model_version === "string" ? answer.model_version : null,
    detections,
    suggested: {
      screen: ["cracked_glass", "display_dead"].includes(s.screen) ? s.screen : null,
      faults: (Array.isArray(s.faults) ? s.faults : []).filter((f) => f === "back" || f === "camera"),
    },
    evidence: answer.evidence === "sufficient" ? "sufficient" : "insufficient",
    notes: (Array.isArray(answer.notes) ? answer.notes : []).filter((n) => typeof n === "string"),
  };
}

function sourceName(answer) {
  if (answer.source === "model") return fmt(P.source.model, { version: answer.model_version ?? "" }).trim();
  return P.source[answer.source] ?? answer.source;
}

/* ---------- the sample, for a demo with no server: always labelled ---------- */

async function loadSample() {
  let prepared;
  let annotation;
  try {
    const response = await fetch(SAMPLE.image);
    if (!response.ok) throw new Error("no sample photo");
    prepared = await prepare(await response.blob());
    annotation = clean(await getJSON(SAMPLE.annotation));
    if (!annotation) throw new Error("no sample annotation");
  } catch {
    say(P.sample_missing);
    return;
  }
  clearShots();
  put("front", prepared, true); // the quality chip is still measured on the real sample photo
  result = { ...annotation, source: "sample" };
  draft = null;
  say(fmt(P.source_line, { source: P.source.sample }));
  refresh();
}

/* ---------- marking by hand ---------- */

function setMarking(slot, on) {
  const e = els[slot];
  if (!e) return;
  const next = on ?? !e.root.classList.contains("is-marking");
  const marking = next && Boolean(shots[slot].url);
  e.root.classList.toggle("is-marking", marking);
  e.marker.hidden = !marking;
  e.mark.setAttribute("aria-pressed", String(marking));
  text(e.mark.querySelector(".btn__label") ?? e.mark, marking ? P.mark_stop : P.mark);
  if (!marking && draft?.slot === slot) {
    draft = null;
    paintSlot(slot);
  }
}

function point(svg, ev) {
  const r = svg.getBoundingClientRect();
  const clamp = (v) => Math.min(1, Math.max(0, v));
  return [clamp((ev.clientX - r.left) / r.width), clamp((ev.clientY - r.top) / r.height)];
}

function startDraw(slot, ev) {
  if (!els[slot].root.classList.contains("is-marking")) return;
  ev.preventDefault();
  els[slot].svg.setPointerCapture(ev.pointerId);
  const p = point(els[slot].svg, ev);
  draft = { slot, origin: p, box: [p[0], p[1], p[0], p[1]], drawing: true };
  paintSlot(slot);
}

function moveDraw(slot, ev) {
  if (!draft?.drawing || draft.slot !== slot) return;
  const [x, y] = point(els[slot].svg, ev);
  const [ox, oy] = draft.origin;
  draft.box = [Math.min(x, ox), Math.min(y, oy), Math.max(x, ox), Math.max(y, oy)];
  paintSlot(slot);
}

function endDraw(slot) {
  if (!draft?.drawing || draft.slot !== slot) return;
  draft.drawing = false;
  const [x1, y1, x2, y2] = draft.box;
  if (x2 - x1 < 0.02 || y2 - y1 < 0.02) draft = null; // a tap, not an outline
  paintSlot(slot);
}

function addMark(slot) {
  const label = $(`input[name="photo-mark-${slot}"]:checked`, els[slot].marker)?.value ?? LABELS[0];
  const box = draft?.slot === slot ? draft.box : [0.03, 0.03, 0.97, 0.97]; // no outline: the whole photo
  shots[slot].marks.push({ id: nextMark++, label, box });
  draft = null;
  setMarking(slot, false);
  refresh();
  els[slot].mark.focus();
}

function removeMark(slot, id) {
  shots[slot].marks = shots[slot].marks.filter((m) => m.id !== id);
  refresh();
}

/* ---------- what the photos and the marks suggest ---------- */

function suggestion() {
  let screen = null;
  const faults = new Set();
  const sources = [];
  const worse = (a, b) => (a === "display_dead" || b === "display_dead" ? "display_dead" : a || b);
  // the photo check's own suggestion counts only when its evidence is sufficient
  if (result && result.evidence === "sufficient") {
    if (result.suggested.screen) screen = result.suggested.screen;
    for (const f of result.suggested.faults) faults.add(f);
    if (screen || faults.size) sources.push(sourceName(result));
  }
  const marks = SLOTS.flatMap((s) => shots[s].marks);
  for (const m of marks) {
    const [field, value] = FIELD[m.label];
    if (field === "screen") screen = worse(screen, value);
    else faults.add(value);
  }
  if (marks.length) sources.push(P.marked_by_you);
  return { screen, faults: [...faults], sources, any: Boolean(screen || faults.size) };
}

function accept() {
  const s = suggestion();
  if (!s.any) return;
  if (s.screen) state.phone.screen = s.screen;
  state.phone.faults = [...new Set([...state.phone.faults, ...s.faults])];
  onApply();
  say(P.accepted);
}

function toChecks() {
  const checks = $("#screen-options")?.closest("fieldset.block");
  if (!checks) return;
  checks.scrollIntoView({ block: "start", behavior: reducedMotion() ? "auto" : "smooth" });
  ($('input[name="screen"]:checked', checks) ?? $("input", checks))?.focus({ preventScroll: true });
}

/* ---------- drawing ---------- */

function refresh() {
  for (const slot of SLOTS) paintSlot(slot);
  const any = SLOTS.some((s) => shots[s].blob && !shots[s].sample);
  els.analyse.disabled = busy || !any;
  els.clear.disabled = busy || !SLOTS.some((s) => shots[s].url);
  els.notes.replaceChildren(...(result?.notes ?? []).map((n) => h("li", {}, n)));
  els.flag.hidden = !(result && result.evidence === "insufficient");

  const s = suggestion();
  els.suggest.hidden = !s.any && !result;
  text(els.from, s.sources.length ? fmt(P.suggest_from, { sources: s.sources.join(" · ") }) : "");
  text(els.screen, s.screen ? T.screen_options[s.screen] : P.suggest_keep);
  text(els.faults, s.faults.length ? s.faults.map((f) => T.fault_options[f]).join(", ") : P.suggest_none);
  els.accept.disabled = !s.any;
}

function paintSlot(slot) {
  const shot = shots[slot];
  const e = els[slot];
  e.root.classList.toggle("has-photo", Boolean(shot.url));
  e.img.hidden = !shot.url;
  e.empty.hidden = Boolean(shot.url);
  if (shot.url && e.img.getAttribute("src") !== shot.url) e.img.src = shot.url;
  if (!shot.url) e.img.removeAttribute("src");
  e.svg.setAttribute("viewBox", `0 0 ${shot.width || 1} ${shot.height || 1}`);
  e.banner.hidden = !shot.sample;
  e.mark.disabled = !shot.url;

  e.chip.hidden = !shot.quality;
  if (shot.quality) {
    e.chip.classList.toggle("is-bad", !shot.quality.ok);
    text(e.chip, shot.quality.ok ? P.quality_ok : shot.quality.issues.map((i) => P.issues[i]).join(" · "));
    e.chip.title = `blur ${shot.quality.blur}, brightness ${shot.quality.brightness}`;
  }

  const found = (result?.detections ?? [])
    .filter((d) => d.image === slot && (d.confidence === null || d.confidence >= UNSURE_FROM))
    .map((d) => ({ ...d, kind: result.source === "sample" ? "sample" : d.confidence < SUGGEST_AT ? "unsure" : "model" }));
  const marks = shot.marks.map((m) => ({ ...m, kind: "manual" }));
  const pending = draft?.slot === slot ? [{ ...draft, label: LABELS[0], kind: "draft" }] : [];
  drawBoxes(e.svg, shot.url ? [...found, ...marks, ...pending] : []);

  e.marks.replaceChildren(...shot.marks.map((m) => h("li", {},
    h("span", {}, `${P.labels[m.label]} · ${P.marked_by_you}`),
    h("button", { class: "link-button", type: "button", onclick: () => removeMark(slot, m.id) }, P.mark_remove))));
}

function confidenceText(d) {
  if (d.kind === "manual") return P.marked_by_you;
  if (d.kind === "sample" || d.confidence === null) return P.source.sample;
  return fmt(P.confidence, { pct: Math.round(d.confidence * 100) });
}

function boxCaption(d) {
  const label = P.labels[d.label];
  if (d.kind === "manual") return `${label} · ${P.marked_by_you}`;
  if (d.kind === "sample" || d.confidence === null) return `${label} · ${P.sample_tag}`;
  const pct = `${Math.round(d.confidence * 100)}%`;
  return d.kind === "unsure" ? `${label} ${pct} · ${P.unsure}` : `${label} ${pct}`;
}

function say(message) {
  text(els.status, message);
}

function svgEl(tag, attrs = {}, content) {
  const el = document.createElementNS(SVG, tag);
  for (const [key, value] of Object.entries(attrs)) el.setAttribute(key, String(value));
  if (content != null) el.textContent = content;
  return el;
}
