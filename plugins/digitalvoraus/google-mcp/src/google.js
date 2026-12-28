import { accessToken } from "./auth.js";

export const GA_DATA = "https://analyticsdata.googleapis.com/v1beta/";
export const GA_ADMIN = "https://analyticsadmin.googleapis.com/v1beta/";
export const GTM = "https://tagmanager.googleapis.com/tagmanager/v2/";
// Google schaltet Versionen nach ca. einem Jahr ab. Neuere per Env setzbar.
export const ADS = `https://googleads.googleapis.com/${process.env.DV_GOOGLE_ADS_VERSION || "v26"}/`;

export async function call(url, { method = "GET", query, body, headers } = {}) {
  const u = new URL(url);
  for (const [k, v] of Object.entries(query || {})) if (v !== undefined) u.searchParams.set(k, v);
  for (let attempt = 0; ; attempt++) {
    const res = await fetch(u, {
      method,
      headers: {
        Authorization: `Bearer ${await accessToken()}`,
        ...(body && { "Content-Type": "application/json" }),
        ...headers,
      },
      body: body && JSON.stringify(body),
      signal: AbortSignal.timeout(60_000),
    });
    if (res.ok) return res.json();
    // 429 wurde nie ausgeführt. 503 nur bei GET wiederholen, sonst droht doppeltes Schreiben.
    if (attempt < 3 && (res.status === 429 || (res.status === 503 && method === "GET"))) {
      await new Promise((r) => setTimeout(r, 2000 * 2 ** attempt));
      continue;
    }
    const text = await res.text();
    let msg = text.slice(0, 1000);
    try {
      const { error } = JSON.parse(text);
      msg = error.message + (error.details ? `\n${JSON.stringify(error.details, null, 1).slice(0, 4000)}` : "");
    } catch {}
    throw new Error(`Google API ${res.status}: ${msg}`);
  }
}

/** Holt alle Seiten einer Liste. */
export async function listAll(url, key, query = {}) {
  const items = [];
  let pageToken;
  do {
    const page = await call(url, { query: { ...query, pageToken } });
    items.push(...(page[key] || []));
    pageToken = page.nextPageToken;
  } while (pageToken);
  return items;
}

export const digits = (id) => id.replaceAll("-", "");

export async function adsSearch(customerId, query, managerId, maxRows = Infinity) {
  const rows = [];
  let pageToken;
  do {
    const page = await call(`${ADS}customers/${digits(customerId)}/googleAds:search`, {
      method: "POST",
      headers: adsHeaders(managerId),
      body: { query, pageToken },
    });
    rows.push(...(page.results || []));
    pageToken = page.nextPageToken;
  } while (pageToken && rows.length < maxRows);
  return { rows: rows.slice(0, maxRows), truncated: Boolean(pageToken) || rows.length > maxRows };
}

export const adsHeaders = (managerId) => (managerId ? { "login-customer-id": digits(managerId) } : {});
