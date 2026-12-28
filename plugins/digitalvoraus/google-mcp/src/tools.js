import { z } from "zod";
import { ADS, GA_ADMIN, GA_DATA, GTM, adsHeaders, adsSearch, call, digits, listAll } from "./google.js";

const property = z.string().regex(/^\d+$/).describe("GA4 Property-ID, nur Ziffern (aus ga_list_properties)");
const customer = z.string().regex(/^(\d{10}|\d{3}-\d{3}-\d{4})$/);
const managerId = customer.optional().describe("Verwaltungskonto (MCC). Nötig, wenn Zugriff über ein MCC läuft (aus ads_list_accounts)");
const container = z.string().regex(/^accounts\/\d+\/containers\/\d+$/).describe("accounts/X/containers/Y");
const workspace = z.string().regex(/^accounts\/\d+\/containers\/\d+\/workspaces\/\d+$/).describe("accounts/X/containers/Y/workspaces/Z");
const version = z.string().regex(/^accounts\/\d+\/containers\/\d+\/versions\/\d+$/).describe("accounts/X/containers/Y/versions/N");
const obj = z.record(z.string(), z.any());

// API-Pfad -> Schlüssel in der Listen-Antwort
const GTM_TYPES = {
  tags: "tag",
  triggers: "trigger",
  variables: "variable",
  built_in_variables: "builtInVariable",
  folders: "folder",
  templates: "template",
  clients: "client",
  transformations: "transformation",
};
const EDITABLE = ["tags", "triggers", "variables", "folders", "templates", "clients", "transformations"];

const reportFields = {
  property,
  metrics: z.array(z.string()).min(1).describe("z.B. sessions, activeUsers, keyEvents, totalRevenue"),
  dimensions: z.array(z.string()).default([]).describe("z.B. date, sessionDefaultChannelGroup, pagePath"),
  dimensionFilter: obj.optional().describe("GA4 FilterExpression"),
  metricFilter: obj.optional().describe("GA4 FilterExpression"),
  orderBys: z.array(obj).optional().describe('GA4 OrderBy, z.B. [{"metric":{"metricName":"sessions"},"desc":true}]'),
  limit: z.number().int().min(1).max(10000).default(100),
};

const names = (list) => list.map((name) => ({ name }));

function flatten(r) {
  const dims = (r.dimensionHeaders || []).map((h) => h.name);
  const mets = (r.metricHeaders || []).map((h) => h.name);
  return {
    rowCount: r.rowCount || 0,
    rows: (r.rows || []).map((row) =>
      Object.fromEntries([
        ...dims.map((n, i) => [n, row.dimensionValues[i].value]),
        ...mets.map((n, i) => [n, row.metricValues[i].value]),
      ]),
    ),
    metadata: r.metadata,
  };
}

export const readTools = {
  ga_list_properties: {
    description: "Google Analytics: alle GA4 Konten und Properties auflisten.",
    schema: {},
    run: () => listAll(`${GA_ADMIN}accountSummaries`, "accountSummaries", { pageSize: 200 }),
  },
  ga_run_report: {
    description: "Google Analytics: GA4 Bericht abrufen. Unbekannte Feldnamen vorher mit ga_search_fields prüfen.",
    schema: {
      ...reportFields,
      dateRanges: z
        .array(z.object({ startDate: z.string(), endDate: z.string(), name: z.string().optional() }))
        .min(1).max(4)
        .default([{ startDate: "28daysAgo", endDate: "yesterday" }])
        .describe("YYYY-MM-DD, NdaysAgo, yesterday, today"),
      offset: z.number().int().min(0).default(0),
    },
    run: async ({ property, metrics, dimensions, ...rest }) =>
      flatten(await call(`${GA_DATA}properties/${property}:runReport`, {
        method: "POST",
        body: { ...rest, metrics: names(metrics), dimensions: names(dimensions) },
      })),
  },
  ga_run_realtime: {
    description: "Google Analytics: Echtzeit, letzte 30 Minuten. Gut zum Prüfen, ob Events ankommen (Dimension eventName, Metrik eventCount).",
    schema: reportFields,
    run: async ({ property, metrics, dimensions, ...rest }) =>
      flatten(await call(`${GA_DATA}properties/${property}:runRealtimeReport`, {
        method: "POST",
        body: { ...rest, metrics: names(metrics), dimensions: names(dimensions) },
      })),
  },
  ga_search_fields: {
    description: "Google Analytics: verfügbare Dimensionen und Metriken einer Property suchen, inkl. benutzerdefinierter.",
    schema: { property, search: z.string().describe("Suchwort, englisch, z.B. source") },
    run: async ({ property, search }) => {
      const m = await call(`${GA_DATA}properties/${property}/metadata`);
      const s = search.toLowerCase();
      const pick = (list = []) =>
        list
          .filter((f) => `${f.apiName} ${f.uiName}`.toLowerCase().includes(s))
          .map(({ apiName, uiName, description }) => ({ apiName, uiName, description }));
      return { dimensions: pick(m.dimensions), metrics: pick(m.metrics) };
    },
  },
  ga_get_config: {
    description: "Google Analytics: Einrichtung einer Property (Datenstreams, Key Events, benutzerdefinierte Dimensionen/Metriken, Google Ads Verknüpfungen).",
    schema: { property },
    run: async ({ property }) => {
      const keys = ["dataStreams", "keyEvents", "customDimensions", "customMetrics", "googleAdsLinks"];
      const lists = await Promise.all(keys.map((k) => listAll(`${GA_ADMIN}properties/${property}/${k}`, k)));
      return Object.fromEntries(keys.map((k, i) => [k, lists[i]]));
    },
  },

  ads_list_accounts: {
    description: "Google Ads: alle erreichbaren Konten auflisten, inkl. Kundenkonten unter Verwaltungskonten (MCC).",
    schema: {},
    run: async () => {
      const { resourceNames = [] } = await call(`${ADS}customers:listAccessibleCustomers`);
      return Promise.all(
        resourceNames.map(async (r) => {
          const id = r.split("/")[1];
          try {
            const { rows } = await adsSearch(
              id,
              "SELECT customer_client.id, customer_client.descriptive_name, customer_client.manager, customer_client.level, customer_client.currency_code, customer_client.status FROM customer_client",
              id,
            );
            return { accessVia: id, accounts: rows.map((x) => x.customerClient) };
          } catch (e) {
            return { accessVia: id, error: e.message };
          }
        }),
      );
    },
  },
  ads_query: {
    description:
      "Google Ads: beliebige GAQL-Abfrage (Kampagnen, Anzeigen, Keywords, Suchbegriffe, Conversions, Änderungsverlauf). Beträge in *_micros durch 1.000.000 teilen. Feldnamen bei Unsicherheit mit ads_search_fields prüfen.",
    schema: {
      customerId: customer,
      managerId,
      query: z.string().describe("z.B. SELECT campaign.name, metrics.clicks, metrics.cost_micros FROM campaign WHERE segments.date DURING LAST_30_DAYS"),
      maxRows: z.number().int().min(1).max(10000).default(200),
    },
    run: ({ customerId, managerId, query, maxRows }) => adsSearch(customerId, query, managerId, maxRows),
  },
  ads_search_fields: {
    description: "Google Ads: GAQL-Felder nachschlagen (Name, Typ, erlaubte Werte, filterbar, sortierbar).",
    schema: { prefix: z.string().regex(/^[a-z0-9_.]+$/).describe("Anfang des Feldnamens, z.B. campaign. oder metrics.conv") },
    run: async ({ prefix }) =>
      (await call(`${ADS}googleAdsFields:search`, {
        method: "POST",
        body: { query: `SELECT name, category, data_type, selectable, filterable, sortable, enum_values WHERE name LIKE '${prefix}%'` },
      })).results || [],
  },

  gtm_list_containers: {
    description: "Tag Manager: alle Konten und Container auflisten.",
    schema: {},
    run: async () => {
      const out = [];
      // Nacheinander, weil die Tag Manager API ein knappes Limit pro Minute hat.
      for (const a of await listAll(`${GTM}accounts`, "account")) {
        const containers = await listAll(`${GTM}${a.path}/containers`, "container");
        out.push({
          account: a.name,
          path: a.path,
          containers: containers.map(({ name, publicId, path, usageContext, domainName }) => ({ name, publicId, path, usageContext, domainName })),
        });
      }
      return out;
    },
  },
  gtm_list_workspaces: {
    description: "Tag Manager: Arbeitsbereiche eines Containers.",
    schema: { container },
    run: ({ container }) => listAll(`${GTM}${container}/workspaces`, "workspace"),
  },
  gtm_list_items: {
    description: "Tag Manager: Tags, Trigger, Variablen usw. eines Arbeitsbereichs mit voller Konfiguration.",
    schema: { workspace, type: z.enum(Object.keys(GTM_TYPES)) },
    run: ({ workspace, type }) => listAll(`${GTM}${workspace}/${type}`, GTM_TYPES[type]),
  },
  gtm_workspace_status: {
    description: "Tag Manager: unveröffentlichte Änderungen und Konflikte eines Arbeitsbereichs.",
    schema: { workspace },
    run: ({ workspace }) => call(`${GTM}${workspace}/status`),
  },
  gtm_live_version: {
    description: "Tag Manager: aktuell veröffentlichte Version eines Containers, komplett. Gut für Audits.",
    schema: { container },
    run: ({ container }) => call(`${GTM}${container}/versions:live`),
  },
};

export const writeTools = {
  ga_create_key_event: {
    description: "Google Analytics: Event als Key Event (Conversion) markieren.",
    schema: {
      property,
      eventName: z.string(),
      countingMethod: z.enum(["ONCE_PER_EVENT", "ONCE_PER_SESSION"]).default("ONCE_PER_EVENT"),
    },
    run: ({ property, ...body }) => call(`${GA_ADMIN}properties/${property}/keyEvents`, { method: "POST", body }),
  },
  ga_create_custom_dimension: {
    description: "Google Analytics: benutzerdefinierte Dimension anlegen.",
    schema: {
      property,
      parameterName: z.string(),
      displayName: z.string(),
      scope: z.enum(["EVENT", "USER", "ITEM"]).default("EVENT"),
      description: z.string().optional(),
    },
    run: ({ property, ...body }) => call(`${GA_ADMIN}properties/${property}/customDimensions`, { method: "POST", body }),
  },
  ads_mutate: {
    description:
      "Google Ads: Änderungen am Konto. Standard ist Testlauf ohne Wirkung (dryRun=true). Erst Testlauf, dann dem Nutzer Änderung samt Budgetfolgen zeigen, erst nach dessen Ja dryRun=false. Neue Kampagnen immer mit status PAUSED anlegen.",
    destructive: true,
    schema: {
      customerId: customer,
      managerId,
      operations: z.array(obj).min(1).describe(
        'MutateOperation-Liste, z.B. [{"campaignOperation":{"update":{"resourceName":"customers/1/campaigns/2","status":"PAUSED"},"updateMask":"status"}}]',
      ),
      dryRun: z.boolean().default(true),
    },
    run: async ({ customerId, managerId, operations, dryRun }) => {
      const result = await call(`${ADS}customers/${digits(customerId)}/googleAds:mutate`, {
        method: "POST",
        headers: adsHeaders(managerId),
        body: { mutateOperations: operations, validateOnly: dryRun },
      });
      return { dryRun, status: dryRun ? "Gültig. Nichts geändert." : "Geändert.", result };
    },
  },
  gtm_create_item: {
    description: "Tag Manager: Tag, Trigger, Variable usw. im Arbeitsbereich anlegen. Geht erst mit gtm_publish live.",
    schema: { workspace, type: z.enum(EDITABLE), item: obj.describe("GTM API v2 Ressource") },
    run: ({ workspace, type, item }) => call(`${GTM}${workspace}/${type}`, { method: "POST", body: item }),
  },
  gtm_update_item: {
    description: "Tag Manager: vorhandenes Element ändern. Nur geänderte Felder der obersten Ebene angeben, Listen wie parameter immer vollständig. Geht erst mit gtm_publish live.",
    destructive: true,
    schema: {
      path: z.string()
        .regex(new RegExp(`^accounts/\\d+/containers/\\d+/workspaces/\\d+/(${EDITABLE.join("|")})/\\d+$`))
        .describe("Pfad des Elements (Feld path)"),
      changes: obj,
    },
    run: async ({ path, changes }) => {
      const current = await call(GTM + path);
      return call(GTM + path, {
        method: "PUT",
        query: { fingerprint: current.fingerprint },
        body: { ...current, ...changes },
      });
    },
  },
  gtm_create_version: {
    description: "Tag Manager: Version aus Arbeitsbereich erstellen. Noch nicht live. Google entfernt dabei den Arbeitsbereich.",
    destructive: true,
    schema: { workspace, name: z.string(), notes: z.string().optional() },
    run: async ({ workspace, ...body }) => {
      const r = await call(`${GTM}${workspace}:create_version`, { method: "POST", body });
      if (r.compilerError) throw new Error("Version hat Fehler (compilerError). Tags im Arbeitsbereich prüfen.");
      return { version: r.containerVersion?.path, syncStatus: r.syncStatus, newWorkspace: r.newWorkspacePath };
    },
  },
  gtm_publish: {
    description: "Tag Manager: Version LIVE auf der Website veröffentlichen. Nur nach ausdrücklichem Ja des Nutzers. Zurückrollen: ältere Version veröffentlichen.",
    destructive: true,
    schema: { version },
    run: async ({ version }) => {
      const r = await call(`${GTM}${version}:publish`, { method: "POST" });
      if (r.compilerError) throw new Error("Veröffentlichung fehlgeschlagen (compilerError).");
      return { published: r.containerVersion?.path };
    },
  },
};
