// Motion layer: the condensing masthead, the hero entrance and depth, scroll reveals, the exploded phone taking itself
// apart, card tilt, button pull and smooth wheel scrolling. Built on GSAP, ScrollTrigger and Lenis, bundled in
// /static/vendor. Without them, or with reduced motion, nothing here runs and the CSS-only motion stays as it was.

import { $, $$, h } from "./dom.js";

const root = document.documentElement;
// The current run: the matched conditions, their context, and `home`, a gsap.context with everything on the home view
// while it's open. A breakpoint change ends one run and starts another; each run cleans up only what it made.
let env = null;
let view = null;
let entrance = true; // play the hero entrance the next time home starts (not after a breakpoint change)
let lenis = null; // smooth wheel scrolling, while a mouse or trackpad is the pointer

/** Start the layer. Called once, before the first view opens. */
export function initMotion(firstView) {
  view = firstView;
  if (window.gsap && window.ScrollTrigger) {
    gsap.registerPlugin(ScrollTrigger);
    splitTitle();
    gsap.matchMedia().add({
      any: "(min-width: 0px)", // the setup runs only while some condition matches, so one always does
      motion: "(prefers-reduced-motion: no-preference)",
      fine: "(hover: hover) and (pointer: fine)",
      wide: "(min-width: 961px)",
      sticky: "(min-width: 721px)",
    }, (ctx) => {
      if (!ctx.conditions.motion) return undefined;
      const run = { ...ctx.conditions, ctx, home: null };
      env = run;
      root.classList.add("fx");
      const off = [];

      // the masthead condenses and frosts after the first 24 px of scroll
      if (run.sticky) ScrollTrigger.create({ start: 24, end: "max", toggleClass: { targets: ".masthead", className: "is-condensed" } });

      if (run.fine) {
        smoothScroll(off);
        tiltCards(off, run);
        pullButtons(off, run);
      }
      if (view === "home") startHome(run);
      return () => {
        // a breakpoint change can revert a run more than once, so this is safe to repeat
        stopHome(run);
        for (const fn of off.splice(0)) fn();
        if (env === run) {
          root.classList.remove("fx");
          env = null;
        }
      };
    });
    document.fonts?.ready.then(() => ScrollTrigger.refresh());
  }
  root.classList.add("fx-ready");
}

/** Called by the router whenever the view changes. */
export function showMotion(next) {
  if (next === view) return;
  view = next;
  if (!env) return;
  stopHome(env);
  lenis?.stop(); // drop any glide in progress, so the router's jump to the top sticks
  lenis?.start();
  if (view === "home") {
    entrance = true;
    startHome(env);
  }
  ScrollTrigger.refresh();
}

/** Glide to a section of the open view. Returns false when the layer is off, so the router jumps instead. */
export function glideTo(el) {
  if (!env) return false;
  const top = el.getBoundingClientRect().top + scrollY - (parseFloat(getComputedStyle(root).scrollPaddingTop) || 0);
  if (lenis) lenis.scrollTo(top, { duration: 1.4 });
  else scrollTo({ top, behavior: "smooth" });
  return true;
}

/* ---------- home ---------- */

function startHome(run) {
  const play = entrance;
  entrance = false;
  run.home = gsap.context((self) => {
    const off = [];
    const { fine, wide } = run;

    /* hero: eyebrow, the headline word by word, the lede, the buttons; the plate settles in, then floats */
    const hero = $(".hero");
    const copy = $(".hero__copy", hero);
    const figure = $(".hero__figure", hero);
    const plate = $(".specimen__plate", hero);
    const buttons = $$(".hero__actions .btn", copy);
    const float = () => self.add(() => gsap.to(plate, { y: -6, duration: 3.5, ease: "sine.inOut", yoyo: true, repeat: -1 }));
    gsap.set(plate, { transformPerspective: 1300 });
    if (play) {
      for (const el of [plate, ...buttons]) el.dataset.fxHold = "1";
      gsap.timeline({ defaults: { ease: "expo.out" } })
        .from($(".eyebrow", copy), { y: 14, opacity: 0, duration: 1 }, 0.05)
        .from($$(".fx-wi", hero), { yPercent: 115, duration: 1.3, stagger: 0.055 }, 0.12)
        .from($(".hero__lede", copy), { y: 20, opacity: 0, duration: 1.2 }, 0.5)
        .from(buttons, { y: 18, opacity: 0, duration: 1.1, stagger: 0.08, onComplete: () => buttons.forEach((b) => delete b.dataset.fxHold) }, 0.62)
        .from(plate, { y: 28, rotationX: 8, duration: 1.9, onComplete: () => { delete plate.dataset.fxHold; float(); } }, 0.05);
    } else {
      float();
    }

    // scroll parallax: the plate travels faster than the copy, so it reads as nearer
    const heroEnd = () => hero.offsetTop + hero.offsetHeight;
    gsap.to(figure, { y: wide ? -64 : -22, ease: "none", scrollTrigger: { start: 0, end: heroEnd, scrub: true, invalidateOnRefresh: true } });
    if (wide) gsap.to(copy, { y: -18, ease: "none", scrollTrigger: { start: 0, end: heroEnd, scrub: true, invalidateOnRefresh: true } });

    if (fine) {
      // the plate turns toward the pointer; the drawing, the branch lines and the tags sit at different depths,
      // and the light behind the plate follows
      const tiltX = follow(plate, "rotationX", 1.1);
      const tiltY = follow(plate, "rotationY", 1.1);
      const layers = [[".specimen__grid", 3], [".specimen__branches", 4.5], [".specimen__routes", 7]]
        .map(([selector, depth]) => ({ depth, x: follow($(selector, plate), "x", 1.1), y: follow($(selector, plate), "y", 1.1) }));
      const light = { x: 0, y: 0 };
      const glow = () => {
        figure.style.setProperty("--hx", `${light.x.toFixed(2)}px`);
        figure.style.setProperty("--hy", `${light.y.toFixed(2)}px`);
      };
      layers.push({ depth: 18, x: follow(light, "x", 1.6, glow), y: follow(light, "y", 1.6, glow) });
      let box = null;
      listen(off, hero, "pointermove", (e) => {
        if (plate.dataset.fxHold) return;
        box ||= plate.getBoundingClientRect();
        hero.classList.add("is-hot");
        const px = gsap.utils.clamp(-1, 1, (e.clientX - (box.left + box.width / 2)) / (hero.clientWidth / 2));
        const py = gsap.utils.clamp(-1, 1, (e.clientY - (box.top + box.height / 2)) / (box.height * 0.75));
        tiltY(px * 6);
        tiltX(-py * 5);
        for (const l of layers) {
          l.x(px * l.depth);
          l.y(py * l.depth * 0.6);
        }
        plate.style.setProperty("--lx", `${50 + px * 40}%`);
        plate.style.setProperty("--ly", `${40 + py * 40}%`);
      });
      listen(off, hero, "pointerleave", () => {
        box = null;
        hero.classList.remove("is-hot");
        tiltX(0);
        tiltY(0);
        for (const l of layers) {
          l.x(0);
          l.y(0);
        }
      });
      listen(off, window, "scroll", () => (box = null), { passive: true });
      off.push(() => {
        hero.classList.remove("is-hot");
        for (const name of ["--hx", "--hy"]) figure.style.removeProperty(name);
        for (const name of ["--lx", "--ly"]) plate.style.removeProperty(name);
      });
    }

    /* section headings: eyebrow, title and lede, one after another */
    for (const head of $$(".view--home .section__head")) {
      gsap.from(head.children, { y: 30, opacity: 0, duration: 1.15, ease: "expo.out", stagger: 0.09,
        scrollTrigger: { trigger: head, start: "top 86%", once: true } });
    }
    const closing = $(".closing");
    gsap.from($$(":scope > .section__title, :scope > .section__lede", closing), { y: 30, opacity: 0, duration: 1.15, ease: "expo.out", stagger: 0.09,
      scrollTrigger: { trigger: closing, start: "top 86%", once: true } });

    /* cards and rows rise one by one as they reach the screen (the finding plates arrive later, via riseIn) */
    rise(".four__list > .exhibit", "exhibit", run);
    rise(".steps > li", "step", run);
    rise("#finding-plates > li", "plate", run);
    rise(".finding__foot", "foot", run);
    rise(".honest__list > li", "note", run);
    rise(".honest__more", "more", run);
    rise("#closing-cases > li", "case", run);
    rise(".closing > .btn", "button", run);

    /* the special moment: the exploded phone comes apart as you read the steps beside it, then its labels draw in */
    const fig = $("#explode");
    const leads = $$(".layer .lead", fig);
    const dots = $$(".layer .lead-dot", fig);
    const labels = $$(".explode__labels li", fig);
    fig.classList.add("is-in");
    for (const path of leads) path.setAttribute("pathLength", "1");
    off.push(() => leads.forEach((path) => path.removeAttribute("pathLength")));
    gsap.set(fig, { "--gap": 12 });
    gsap.set(leads, { strokeDasharray: 1, strokeDashoffset: 1 });
    gsap.set([...dots, ...labels], { opacity: 0 });
    gsap.timeline({
      defaults: { ease: "none" },
      scrollTrigger: wide
        ? { trigger: ".how__grid", start: "top 68%", end: "center 22%", scrub: 0.9 }
        : { trigger: fig, start: "top 85%", end: "center 50%", scrub: 0.9 },
    })
      .to(fig, { "--gap": 88, duration: 1, ease: "power2.inOut" })
      .to(leads, { strokeDashoffset: 0, duration: 0.3, stagger: 0.05 }, 0.72)
      .to(dots, { opacity: 1, duration: 0.15, stagger: 0.05 }, 0.72)
      .to(labels, { opacity: 1, duration: 0.25, stagger: 0.06 }, 0.82);

    return () => {
      for (const fn of off.splice(0)) fn();
      for (const el of $$("[data-fx-hold]")) delete el.dataset.fxHold;
    };
  });
}

function stopHome(run) {
  run?.home?.revert();
  if (run) run.home = null;
}

/** Home renders the saved phones and the main finding after the page opens; they rise in like the rest. */
export function riseIn(elements, kind) {
  const run = env;
  run?.home?.add(() => rise(elements, kind, run));
}

// How far each kind of item travels, whether it leans back (wide screens), whether its rule draws in, and the stagger.
const RISE = {
  exhibit: { y: 56, lean: 14, draw: true, each: 0.12 },
  step: { y: 24, draw: true, each: 0.09 },
  plate: { y: 48, lean: 12, each: 0.12 },
  foot: { y: 20 },
  note: { y: 24, draw: true, each: 0.1 },
  more: { y: 16 },
  case: { y: 28, each: 0.08 },
  button: { y: 18 },
};

function rise(targets, kind, run) {
  const { y, lean = 0, draw = false, each = 0.1 } = RISE[kind];
  const items = gsap.utils.toArray(targets);
  if (!items.length) return;
  gsap.set(items, { opacity: 0, y, rotationX: run.wide ? lean : 0, transformPerspective: 1000, transformOrigin: "50% 100%" });
  if (draw) gsap.set(items, { "--draw": 0 });
  for (const item of items) item.dataset.fxHold = "1"; // no tilt or pull until it has arrived
  ScrollTrigger.batch(items, {
    start: "top 90%",
    once: true,
    onEnter: (batch) => run.home?.add(() => {
      gsap.to(batch, { opacity: 1, y: 0, rotationX: 0, duration: 1.25, ease: "expo.out", stagger: each, overwrite: "auto",
        onComplete: () => batch.forEach((item) => delete item.dataset.fxHold) });
      if (draw) gsap.to(batch, { "--draw": 1, duration: 1.4, ease: "power3.inOut", stagger: each });
    }),
  });
}

/* ---------- mouse and trackpad only ---------- */

function smoothScroll(off) {
  if (!window.Lenis) return;
  const smooth = new Lenis({ lerp: 0.1 });
  lenis = smooth;
  smooth.on("scroll", ScrollTrigger.update);
  const tick = (time) => smooth.raf(time * 1000);
  gsap.ticker.add(tick);
  gsap.ticker.lagSmoothing(0);
  off.push(() => {
    gsap.ticker.remove(tick);
    gsap.ticker.lagSmoothing(500, 33);
    smooth.destroy();
    if (lenis === smooth) lenis = null;
  });
}

// Buttons lean a few pixels toward the pointer, the label a touch further, and press in softly.
function pullButtons(off, run) {
  const pulls = new WeakMap();
  let btn = null;
  let box = null;
  let pressed = null;
  const clamp = gsap.utils.clamp;
  const pullOf = (el) => {
    if (!pulls.has(el)) {
      let label = $(":scope > .btn__label", el);
      if (!label) {
        label = h("span", { class: "btn__label" });
        label.append(...el.childNodes);
        el.append(label);
      }
      run.ctx.add(() => pulls.set(el, { x: follow(el, "x", 0.8), y: follow(el, "y", 0.8), lx: follow(label, "x", 0.8), ly: follow(label, "y", 0.8) }));
    }
    return pulls.get(el);
  };
  const release = () => {
    if (!pressed) return;
    const el = pressed;
    pressed = null;
    run.ctx.add(() => gsap.to(el, { scale: 1, duration: 0.5, ease: "expo.out" }));
  };
  const leave = () => {
    if (!btn) return;
    if (pressed === btn) release();
    const p = pullOf(btn);
    p.x(0);
    p.y(0);
    p.lx(0);
    p.ly(0);
    btn = box = null;
  };
  listen(off, document, "pointermove", (e) => {
    const next = e.target.closest?.(".btn") ?? null;
    if (next !== btn) leave();
    if (!next || next.dataset.fxHold) return;
    const p = pullOf(next);
    btn = next;
    box ||= btn.getBoundingClientRect();
    const dx = e.clientX - (box.left + box.width / 2);
    const dy = e.clientY - (box.top + box.height / 2);
    p.x(clamp(-7, 7, dx * 0.14));
    p.y(clamp(-5, 5, dy * 0.3));
    p.lx(clamp(-3, 3, dx * 0.06));
    p.ly(clamp(-2, 2, dy * 0.12));
  }, { passive: true });
  listen(off, document, "pointerdown", (e) => {
    const target = e.target.closest?.(".btn");
    if (!target) return;
    pressed = target;
    run.ctx.add(() => gsap.to(target, { scale: 0.97, duration: 0.14, ease: "power2.out" }));
  });
  listen(off, document, "pointerup", release);
  listen(off, document, "pointercancel", release);
  listen(off, document.documentElement, "pointerleave", leave);
  listen(off, window, "scroll", () => (box = null), { passive: true });
  off.push(() => (btn = box = pressed = null)); // the context's revert puts every button back
}

// Cards turn toward the pointer, lift 6 px and light up where it rests. One listener covers every card on every view,
// including the ones drawn later.
function tiltCards(off, run) {
  const cards = ".exhibit, .case, .fplate";
  const tilts = new WeakMap();
  let card = null;
  let box = null;
  const tiltOf = (el) => {
    if (!tilts.has(el)) {
      run.ctx.add(() => {
        gsap.set(el, { transformPerspective: 1000 });
        tilts.set(el, { x: follow(el, "rotationX", 0.9), y: follow(el, "rotationY", 0.9), lift: follow(el, "y", 0.9) });
      });
    }
    return tilts.get(el);
  };
  const leave = () => {
    if (!card) return;
    const t = tiltOf(card);
    t.x(0);
    t.y(0);
    t.lift(0);
    card.classList.remove("is-hot");
    card = box = null;
  };
  listen(off, document, "pointermove", (e) => {
    const next = e.target.closest?.(cards) ?? null;
    if (next !== card) leave();
    if (!next || next.dataset.fxHold) return;
    const t = tiltOf(next);
    if (!card) {
      card = next;
      box = card.getBoundingClientRect();
      card.classList.add("is-hot");
      t.lift(-6);
    }
    const px = (e.clientX - box.left) / box.width;
    const py = (e.clientY - box.top) / box.height;
    const max = card.classList.contains("case") ? 4 : 6;
    t.y((px - 0.5) * max * 2);
    t.x(-(py - 0.5) * max * 2);
    card.style.setProperty("--mx", `${(px * 100).toFixed(1)}%`);
    card.style.setProperty("--my", `${(py * 100).toFixed(1)}%`);
  }, { passive: true });
  listen(off, document.documentElement, "pointerleave", leave);
  listen(off, window, "scroll", () => card && (box = card.getBoundingClientRect()), { passive: true });
  off.push(() => { // the context's revert puts every card back
    card?.classList.remove("is-hot");
    card = box = null;
  });
}

/* ---------- helpers ---------- */

// The headline, word by word, each word in its own mask. Only the markup changes; the text reads the same.
function splitTitle() {
  const title = $(".hero__title");
  const words = title.textContent.trim().split(/\s+/);
  title.replaceChildren(...words.flatMap((word, i) => [i ? " " : "", h("span", { class: "fx-w" }, h("span", { class: "fx-wi" }, word))]));
}

const follow = (target, prop, duration, onUpdate) => gsap.quickTo(target, prop, { duration, ease: "power3.out", onUpdate });

function listen(off, el, type, fn, options) {
  el.addEventListener(type, fn, options);
  off.push(() => el.removeEventListener(type, fn, options));
}
