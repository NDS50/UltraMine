// Calls to the local server (server.py). Nothing else is ever contacted: the page works with Wi-Fi off.

export class Problem extends Error {
  constructor({ heading = "", message = "", fields = [], offline = false } = {}) {
    super(message);
    Object.assign(this, { heading, fields, offline });
  }
}

async function send(url, options = {}) {
  let response;
  try {
    response = await fetch(url, options);
  } catch (err) {
    if (err.name === "AbortError") throw err;
    throw new Problem({ offline: true });
  }
  if (response.ok) return response;
  let body = {};
  try {
    body = await response.json();
  } catch {
    // not JSON: the status line is all there is
  }
  throw new Problem({
    heading: body.error?.heading ?? String(response.status),
    message: body.error?.message ?? response.statusText,
    fields: body.fields ?? [],
  });
}

export async function getJSON(url) {
  return (await send(url, { headers: { Accept: "application/json" } })).json();
}

export async function postJSON(url, body, signal) {
  const response = await send(url, {
    method: "POST",
    headers: { "Content-Type": "application/json", Accept: "application/json" },
    body: JSON.stringify(body),
    signal,
  });
  return response.json();
}

/** Send a form (the photo check's photos) and read JSON back; gives up after `timeout` milliseconds. */
export async function postForm(url, form, timeout) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeout);
  try {
    const response = await send(url, { method: "POST", headers: { Accept: "application/json" }, body: form, signal: controller.signal });
    return await response.json();
  } finally {
    clearTimeout(timer);
  }
}

/** Ask the server for the customer slip and hand it to the browser as a download. */
export async function downloadSlip(phone, format) {
  const response = await send(`/api/slip?format=${format}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(phone),
  });
  const name = /filename="([^"]+)"/.exec(response.headers.get("Content-Disposition") ?? "")?.[1] ?? `urbanmine_slip.${format}`;
  const url = URL.createObjectURL(await response.blob());
  const link = Object.assign(document.createElement("a"), { href: url, download: name });
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
