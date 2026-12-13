// Tiny DOM helpers. Text always goes in as text, never as HTML, so nothing typed on screen can become markup.

export const $ = (selector, root = document) => root.querySelector(selector);
export const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

/** h("p", {class: "x", onclick: fn}, "text", child) */
export function h(tag, props = {}, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(props ?? {})) {
    if (value == null || value === false) continue;
    if (key === "class") el.className = value;
    else if (key === "dataset") Object.assign(el.dataset, value);
    else if (key === "style") for (const [name, v] of Object.entries(value)) el.style.setProperty(name, v);
    else if (key.startsWith("on")) el.addEventListener(key.slice(2), value);
    else el.setAttribute(key, value === true ? "" : value);
  }
  el.append(...children.flat().filter((child) => child != null && child !== false));
  return el;
}

/** Set text only when it changed, so screen readers and transitions aren't disturbed for nothing. */
export function text(el, value) {
  if (el.textContent !== value) el.textContent = value;
}

export const reducedMotion = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
