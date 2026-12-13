// Screen text in ui/text.py uses Python-style {name} and {name:,} placeholders, so the page fills them the same way.

export function fmt(template, values = {}) {
  return template.replace(/\{(\w+)(?::([^}]*))?\}/g, (whole, key, spec) => {
    if (!(key in values)) return whole;
    const value = values[key];
    return spec === "," ? Number(value).toLocaleString("en-IN") : String(value);
  });
}

// Indian-style rupees, no decimals (₹1,20,000, −₹40). Only for axis ticks and field limits: every value
// the model returns arrives already formatted by the server with ui/render.py inr().
export function inr(value) {
  const n = Math.round(value);
  return (n < 0 ? "−₹" : "₹") + Math.abs(n).toLocaleString("en-IN");
}
