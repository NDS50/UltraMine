// UrbanMine screen: three views behind one address, switched by the part after # (#/check, #/prices, #/how).

import { $, $$, text } from "./dom.js";
import { getJSON } from "./api.js";
import { fmt } from "./format.js";
import { initHome, showHome } from "./home.js";
import { initCheck, showCheck } from "./check.js";
import { initPrices, showPrices } from "./prices.js";
import { glideTo, initMotion, showMotion } from "./motion.js";

const VIEWS = ["home", "check", "prices"];
let T = null;
let current = null;

initMotion(parse().view);
reveal();
start();

async function start() {
  try {
    const boot = await getJSON("/api/bootstrap");
    T = boot.text;
    initHome(boot);
    initCheck(boot);
    initPrices(boot);
  } catch (err) {
    // The page text is already there; only the live parts need the server.
    const box = $("#problem");
    text($("#problem-title"), box.dataset.offlineTitle);
    text($("#problem-text"), err.offline ? box.dataset.offlineText : err.message);
    box.hidden = false;
    $("#answer-body").hidden = true;
  }
  addEventListener("hashchange", route);
  route();
}

function parse() {
  const [first = "", second] = location.hash.replace(/^#\/?/, "").split("/");
  return VIEWS.includes(first) ? { view: first, anchor: second } : { view: "home", anchor: first || null };
}

function route() {
  const { view, anchor } = parse();
  const viewEl = $(`[data-view="${view}"]`);
  for (const el of $$("[data-view]")) el.hidden = el !== viewEl;
  for (const link of $$("[data-nav]")) {
    if (link.dataset.nav === view) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  showMotion(view);
  const name = T?.page_title ?? "UrbanMine";
  document.title = view === "home" ? name : fmt(T?.view_title ?? "{view}", { view: viewEl.dataset.title });
  if (T) {
    showCheck(view === "check");
    if (view === "home") showHome();
    if (view === "prices") showPrices();
  }
  const target = anchor ? document.getElementById(anchor) : null;
  if (target) {
    if (view !== current || !glideTo(target)) target.scrollIntoView({ block: "start" }); // glide only within the open view
    target.querySelector("[tabindex='-1']")?.focus({ preventScroll: true });
  } else if (current !== null && view !== current) {
    scrollTo(0, 0);
    viewEl.querySelector("h1")?.focus({ preventScroll: true });
  }
  current = view;
}

/** Home sections ease in once as they reach the screen (CSS keeps them visible without JavaScript). */
function reveal() {
  const items = $$(".reveal");
  if (!("IntersectionObserver" in window)) {
    for (const item of items) item.classList.add("is-in");
    return;
  }
  const observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.add("is-in");
      observer.unobserve(entry.target);
    }
  }, { threshold: 0.12, rootMargin: "0px 0px -6% 0px" });
  for (const item of items) observer.observe(item);
}
