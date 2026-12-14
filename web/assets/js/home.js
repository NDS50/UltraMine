// Home: the saved phones as a way in, the exploded drawing, and the main finding worked out live by the model.

import { $, h, text } from "./dom.js";
import { fmt } from "./format.js";
import { postJSON } from "./api.js";
import { caseCard } from "./render.js";
import { openCase } from "./check.js";
import { riseIn } from "./motion.js";

let T;
let example = null; // the saved phone the main finding is shown for
let loaded = false;

export function initHome(boot) {
  T = boot.text;
  $("#closing-cases").replaceChildren(...boot.cases.map((c, i) => h("li", {}, caseCard(c, i, T, () => open(c.id)))));
  riseIn($("#closing-cases").children, "case");
  // The iPhone shows the channel effect most plainly; any phone with a fault will do if it's gone.
  example = boot.cases.find((c) => c.id === "iphone_cracked") ?? boot.cases.find((c) => c.phone.screen !== "ok") ?? boot.cases[0];
  if (example) {
    text($("#finding-lede"), fmt(T.finding_lede, { phone: example.title }));
    const button = $("#finding-open");
    button.hidden = false;
    button.addEventListener("click", () => open(example.id));
  }
  const figure = $("#explode");
  whenSeen(figure, () => figure.classList.add("is-in"), 0.35);
}

/** Called by the router each time the home view opens. */
export function showHome() {
  if (!loaded && example) {
    loaded = true;
    loadFinding();
  }
}

function open(id) {
  location.hash = "#/check";
  openCase(id);
}

async function loadFinding() {
  const list = $("#finding-plates");
  try {
    const { channels } = await postJSON("/api/recommend", { ...example.phone, discounts: {} });
    list.replaceChildren(...channels.map((c) => h("li", { class: "fplate" },
      h("p", { class: "fplate__channel" }, c.label),
      c.error ? h("p", { class: "fplate__range" }, c.error) : [
        h("p", { class: "fplate__cap" }, T.finding_repair),
        h("p", { class: "fplate__value" }, c.repair_feasible ? c.repair_inr : T.route_not_possible),
        c.repair_feasible && h("p", { class: "fplate__range" }, fmt(T.finding_range, { low: c.repair_low_inr, high: c.repair_high_inr })),
        h("p", { class: "fplate__best" }, h("span", {}, T.finding_best),
          `${c.uncertain ? `${T.verdict_close} ${T.verdict_leaning}: ` : ""}${c.best_label} · ${fmt(T.verdict_runs, { n: c.wins })}`),
      ])));
    riseIn(list.children, "plate");
  } catch (err) {
    loaded = false; // try again next time the page opens
    list.replaceChildren(h("li", { class: "panel panel--error" }, h("p", {}, err.offline ? T.error_offline : err.message)));
  }
}

/** Run once when an element first comes into view. */
export function whenSeen(el, callback, threshold = 0.2) {
  if (!("IntersectionObserver" in window)) {
    callback();
    return;
  }
  const observer = new IntersectionObserver((entries) => {
    if (entries.some((e) => e.isIntersecting)) {
      callback();
      observer.disconnect();
    }
  }, { threshold });
  observer.observe(el);
}
