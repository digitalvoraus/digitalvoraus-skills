import assert from "node:assert/strict";
import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { beforeEach, test } from "node:test";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import { z } from "zod";
import { readTools, writeTools } from "../src/tools.js";

const creds = (write) => {
  const f = join(mkdtempSync(join(tmpdir(), "dv-")), "c.json");
  writeFileSync(f, JSON.stringify({ client_id: "i", client_secret: "s", refresh_token: "r", write }));
  return f;
};
process.env.DV_GOOGLE_CREDENTIALS_FILE = creds(true);

let calls, replies;
beforeEach(() => { calls = []; replies = []; });
globalThis.fetch = async (url, init) => {
  if (String(url).includes("oauth2")) return Response.json({ access_token: "tok", expires_in: 3600 });
  calls.push({ url: String(url), method: init.method, headers: init.headers, body: init.body && JSON.parse(init.body) });
  const r = replies.shift() ?? {};
  return r instanceof Response ? r : Response.json(r);
};
const run = (t, args) => t.run(z.object(t.schema).parse(args));
const WS = "accounts/1/containers/2/workspaces/3";

async function connect(file) {
  const client = new Client({ name: "t", version: "1" });
  await client.connect(new StdioClientTransport({
    command: process.execPath, args: ["dist/server.cjs"], env: { DV_GOOGLE_CREDENTIALS_FILE: file },
  }));
  return client;
}

test("Bundle: Schreib-Tools nur mit write", async () => {
  for (const [file, count] of [
    [creds(true), Object.keys({ ...readTools, ...writeTools }).length],
    [creds(false), Object.keys(readTools).length],
    ["/nope/c.json", Object.keys(readTools).length],
  ]) {
    const c = await connect(file);
    assert.equal((await c.listTools()).tools.length, count);
    if (file.startsWith("/nope")) {
      const r = await c.callTool({ name: "ga_list_properties", arguments: {} });
      assert.ok(r.isError);
      assert.match(r.content[0].text, /Noch nicht mit Google verbunden/);
    }
    await c.close();
  }
});

test("GA Bericht wird flach", async () => {
  replies.push({
    dimensionHeaders: [{ name: "date" }], metricHeaders: [{ name: "sessions" }], rowCount: 1,
    rows: [{ dimensionValues: [{ value: "20260101" }], metricValues: [{ value: "5" }] }],
  });
  const r = await run(readTools.ga_run_report, { property: "9", metrics: ["sessions"], dimensions: ["date"] });
  assert.deepEqual(r.rows, [{ date: "20260101", sessions: "5" }]);
  assert.equal(calls[0].headers.Authorization, "Bearer tok");
});

test("Ads: Seiten, Limit, MCC-Header, kein Developer-Token", async () => {
  replies.push({ results: [1, 2], nextPageToken: "p" }, { results: [3, 4], nextPageToken: "q" });
  const r = await run(readTools.ads_query, { customerId: "123-456-7890", managerId: "111-222-3333", query: "q", maxRows: 3 });
  assert.deepEqual(r, { rows: [1, 2, 3], truncated: true });
  assert.match(calls[0].url, /customers\/1234567890\/googleAds:search$/);
  assert.equal(calls[1].body.pageToken, "p");
  assert.equal(calls[0].headers["login-customer-id"], "1112223333");
  assert.ok(!("developer-token" in calls[0].headers));
});

test("Ads mutate: Standard ist Testlauf", async () => {
  await run(writeTools.ads_mutate, { customerId: "1234567890", operations: [{}] });
  assert.equal(calls[0].body.validateOnly, true);
  await run(writeTools.ads_mutate, { customerId: "1234567890", operations: [{}], dryRun: false });
  assert.equal(calls[1].body.validateOnly, false);
});

test("GTM update behält Felder und nutzt fingerprint", async () => {
  replies.push({ name: "alt", type: "html", fingerprint: "7" });
  await run(writeTools.gtm_update_item, { path: `${WS}/tags/4`, changes: { name: "neu" } });
  assert.equal(calls[1].method, "PUT");
  assert.match(calls[1].url, /fingerprint=7$/);
  assert.deepEqual(calls[1].body, { name: "neu", type: "html", fingerprint: "7" });
});

test("Fremde Pfade abgelehnt", async () => {
  await assert.rejects(async () => run(readTools.gtm_live_version, { container: "accounts/1/containers/2/../3" }));
  assert.equal(calls.length, 0);
});

test("503 beim Schreiben nicht wiederholt", async () => {
  replies.push(Response.json({ error: { message: "weg" } }, { status: 503 }));
  await assert.rejects(run(writeTools.gtm_create_item, { workspace: WS, type: "tags", item: {} }), /503: weg/);
  assert.equal(calls.length, 1);
});
