// Grant Matrix connector architecture — Worker v2.4.0 (module added in v2.3.0).
//
// Two kinds of work live here, kept deliberately separate:
//
//   1. USA aggregation (read-only, anonymous): GET /v1/usa/{state}/...
//      joins three already-published inputs — the national source
//      registry shard for the state, the federal registry shard, and
//      the bundled curated catalog (programs filtered by scope) — and
//      labels every fact with provenance. No live upstream call, no
//      credential, no D1 requirement: two subrequests to the Pages
//      site per request, both fail-open (a missing shard is reported
//      UNAVAILABLE, never invented and never a hard 500).
//
//   2. Connectors (live, no-auth upstreams): Grants.gov search2 and
//      OpenFEMA. They run only from the admin-gated POST
//      /v1/sync/{source_id} route or the 6-hour cron refresh, never
//      inline on a public page view, so public traffic cannot stampede
//      an upstream or burn the free-tier subrequest budget. Results
//      are normalized and written as SourceEvidence rows to D1 table
//      source_evidence when the binding + table exist; otherwise the
//      response says so honestly instead of pretending to persist.
//
// Honesty contract (same as handler.mjs): connected is not verified.
// eligibility_verified is false in every payload this module returns.
// A registry "listed" entry was found in a directory/search, not
// opened live by this request, so it is labeled DERIVED; "connected"
// (opened live on verified_live_date) is OBSERVED; "unavailable" is
// UNAVAILABLE with a null URL — never a guessed link. Discovery /
// sync rows are observations, never eligibility determinations; the
// awarding agency notice (NOFO) controls.
//
// This module imports nothing from handler.mjs (no import cycle).
// Route handlers return plain { status, body } objects; handler.mjs
// wraps them with its existing CORS/response helpers.

export const CONNECTORS_VERSION = "2.4.0";

// 50 states + DC + PR = 52. Values are 2-digit state FIPS codes; the
// published registry shards are named by them:
//   {PUBLIC_SITE_URL}data/national/sources/<FIPS>.json
//   {PUBLIC_SITE_URL}data/national/sources/federal.json
//   {PUBLIC_SITE_URL}data/national/sources/index.json
export const STATE_FIPS = Object.freeze({
  AL: "01", AK: "02", AZ: "04", AR: "05", CA: "06", CO: "08",
  CT: "09", DE: "10", DC: "11", FL: "12", GA: "13", HI: "15",
  ID: "16", IL: "17", IN: "18", IA: "19", KS: "20", KY: "21",
  LA: "22", ME: "23", MD: "24", MA: "25", MI: "26", MN: "27",
  MS: "28", MO: "29", MT: "30", NE: "31", NV: "32", NH: "33",
  NJ: "34", NM: "35", NY: "36", NC: "37", ND: "38", OH: "39",
  OK: "40", OR: "41", PA: "42", RI: "44", SC: "45", SD: "46",
  TN: "47", TX: "48", UT: "49", VT: "50", VA: "51", WA: "53",
  WV: "54", WI: "55", WY: "56", PR: "72",
});

export const STATE_NAMES = Object.freeze({
  AL: "Alabama", AK: "Alaska", AZ: "Arizona", AR: "Arkansas",
  CA: "California", CO: "Colorado", CT: "Connecticut", DE: "Delaware",
  DC: "District of Columbia", FL: "Florida", GA: "Georgia",
  HI: "Hawaii", ID: "Idaho", IL: "Illinois", IN: "Indiana",
  IA: "Iowa", KS: "Kansas", KY: "Kentucky", LA: "Louisiana",
  ME: "Maine", MD: "Maryland", MA: "Massachusetts", MI: "Michigan",
  MN: "Minnesota", MS: "Mississippi", MO: "Missouri", MT: "Montana",
  NE: "Nebraska", NV: "Nevada", NH: "New Hampshire", NJ: "New Jersey",
  NM: "New Mexico", NY: "New York", NC: "North Carolina",
  ND: "North Dakota", OH: "Ohio", OK: "Oklahoma", OR: "Oregon",
  PA: "Pennsylvania", RI: "Rhode Island", SC: "South Carolina",
  SD: "South Dakota", TN: "Tennessee", TX: "Texas", UT: "Utah",
  VT: "Vermont", VA: "Virginia", WA: "Washington", WV: "West Virginia",
  WI: "Wisconsin", WY: "Wyoming", PR: "Puerto Rico",
});

const FIPS_TO_STATE = Object.freeze(
  Object.fromEntries(Object.entries(STATE_FIPS).map(([code, fips]) => [fips, code])),
);

// States with curated state-scope programs in the bundled catalog.
// Every other state gets federal-scope catalog programs plus its
// registry shard; state-scope catalog coverage there is UNAVAILABLE
// (not zero — the catalog simply does not curate it yet).
export const CATALOG_STATE_SCOPES = Object.freeze(["IN", "IL", "KY"]);

const DEFAULT_SITE = "https://tri-state-grant-matrix.pages.dev/";
const MAX_SHARD_BYTES = 1024 * 1024; // same cap as handler snapshots
const MAX_SYNC_ROWS = 100; // free-tier CPU / D1 batch guard
const HONESTY_NOTE =
  "Listed/connected only; not proof of verified facilities, coverage, or eligibility. " +
  "Connected is not verified — verify eligibility, geography, and deadlines in the current NOFO / agency guidance.";

// Accept "IN", "in", or the 2-digit FIPS "18". Returns null if unknown.
export function normalizeState(value) {
  if (typeof value !== "string") return null;
  const v = value.trim().toUpperCase();
  if (STATE_FIPS[v]) return v;
  if (/^\d{2}$/.test(v) && FIPS_TO_STATE[v]) return FIPS_TO_STATE[v];
  return null;
}

function siteBase(env) {
  const base = String(env?.PUBLIC_SITE_URL || DEFAULT_SITE);
  return base.endsWith("/") ? base : base + "/";
}

function clampInt(value, fallback, min, max) {
  const n = Number(value);
  if (!Number.isInteger(n)) return fallback;
  return Math.min(max, Math.max(min, n));
}

function str(value, max = 500) {
  return typeof value === "string" && value.trim() ? value.trim().slice(0, max) : null;
}

// Small deterministic FNV-1a hash for evidence ids. Ids only need to
// be stable so a re-sync upserts instead of duplicating; this is not
// a security hash and is never presented as one.
function fnv1a(text) {
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h.toString(16).padStart(8, "0");
}

// ---- evidence -----------------------------------------------------------

export const EVIDENCE_LABELS = Object.freeze(["OBSERVED", "DERIVED", "SCENARIO", "UNAVAILABLE"]);

// One SourceEvidence row. `payload` is the normalized record object;
// `payload_json` is its serialized form for the D1 column of the same
// name (see migrations/0002_source_evidence.sql).
export function makeEvidence({
  source_id,
  jurisdiction_code = null,
  source_url = null,
  verified_at = new Date().toISOString(),
  notes = null,
  evidence_label = "OBSERVED",
  payload = null,
} = {}) {
  if (!source_id || typeof source_id !== "string") throw Error("makeEvidence: source_id required");
  const label = EVIDENCE_LABELS.includes(evidence_label) ? evidence_label : "UNAVAILABLE";
  const payloadJson = payload == null ? null : JSON.stringify(payload);
  // Day-granularity verified_at in the id: re-running a sync the same
  // day upserts the same row; a later day adds a fresh observation.
  const day = String(verified_at).slice(0, 10);
  const id =
    source_id + ":" + (jurisdiction_code || "US") + ":" +
    fnv1a([source_id, jurisdiction_code || "", source_url || "", day, payloadJson || ""].join("|"));
  return {
    id,
    source_id,
    jurisdiction_code,
    source_url,
    verified_at,
    notes: notes ? String(notes).slice(0, 1000) : null,
    evidence_label: label,
    payload,
    payload_json: payloadJson,
    eligibility_verified: false,
  };
}

// Write evidence rows to D1 if the binding exists. Never throws:
// returns an honest { configured, written, note } so callers can
// report PARTIAL instead of pretending persistence happened. A
// missing table (migration 0002 not applied yet) lands here too.
export async function writeEvidenceToD1(env, rows) {
  const db = env?.GRANTS_DB;
  if (!db) return { configured: false, written: 0, note: "D1 binding GRANTS_DB not configured; evidence not persisted" };
  if (!rows?.length) return { configured: true, written: 0, note: "no evidence rows to write" };
  const sql =
    "INSERT OR REPLACE INTO source_evidence" +
    "(id,source_id,jurisdiction_code,source_url,verified_at,notes,evidence_label,payload_json) " +
    "VALUES(?,?,?,?,?,?,?,?)";
  try {
    const statements = rows.map((r) =>
      db.prepare(sql).bind(
        r.id, r.source_id, r.jurisdiction_code, r.source_url,
        r.verified_at, r.notes, r.evidence_label, r.payload_json,
      ),
    );
    if (typeof db.batch === "function") {
      for (let i = 0; i < statements.length; i += 20) await db.batch(statements.slice(i, i + 20));
    } else {
      for (const s of statements) await s.run();
    }
    return { configured: true, written: rows.length, note: "evidence rows upserted into source_evidence" };
  } catch (err) {
    return {
      configured: true,
      written: 0,
      note: "source_evidence write failed (" + (err?.name || "Error") +
        "); table may not exist yet — apply migrations/0002_source_evidence.sql",
    };
  }
}

// ---- Grants.gov connector (no-auth search2) -----------------------------

export const GRANTS_GOV_SEARCH_URL = "https://api.grants.gov/v1/api/search2";

// Grants.gov dates arrive as MM/DD/YYYY. Returns ISO yyyy-mm-dd or null.
export function parseUsDate(value) {
  if (typeof value !== "string") return null;
  const m = value.trim().match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);
  if (!m) return null;
  const date = new Date(Date.UTC(Number(m[3]), Number(m[1]) - 1, Number(m[2])));
  return Number.isNaN(date.getTime()) ? null : date.toISOString().slice(0, 10);
}

export function normalizeGrantsGovHit(hit, observedAt = new Date().toISOString()) {
  if (!hit || !/^\d+$/.test(String(hit.id ?? ""))) return null;
  const title = str(hit.title, 500);
  if (!title) return null;
  const id = String(hit.id);
  return {
    id: "grantsgov:" + id,
    source_id: "grants_gov",
    opportunity_number: str(hit.number, 120),
    title,
    agency: str(hit.agency, 300),
    agency_code: str(hit.agencyCode, 60),
    status: str(hit.oppStatus, 60),
    doc_type: str(hit.docType, 60),
    opens_at: parseUsDate(hit.openDate),
    closes_at: parseUsDate(hit.closeDate),
    assistance_listings: Array.isArray(hit.cfdaList)
      ? hit.cfdaList.filter((x) => typeof x === "string").slice(0, 20)
      : [],
    source_url: "https://www.grants.gov/search-results-detail/" + id,
    observed_at: observedAt,
    provenance: "OBSERVED",
    evidence_label: "OBSERVED",
    eligibility_verified: false,
    review_state: "DISCOVERED",
  };
}

// POST https://api.grants.gov/v1/api/search2 — public, no API key.
// params: { keyword|query, rows|limit, startRecordNum|offset,
//           oppStatuses|statuses, agencies, fundingCategories,
//           eligibilities, timeoutMs }
export async function fetchGrantsGov(fetcher = fetch, params = {}) {
  const rows = clampInt(params.rows ?? params.limit, 25, 1, MAX_SYNC_ROWS);
  const body = {
    keyword: str(params.keyword ?? params.query, 200) || "",
    oppStatuses: str(params.oppStatuses ?? params.statuses, 80) || "posted|forecasted",
    rows,
    startRecordNum: clampInt(params.startRecordNum ?? params.offset, 0, 0, 10000),
  };
  for (const key of ["agencies", "fundingCategories", "eligibilities"]) {
    const v = str(params[key], 300);
    if (v) body[key] = v;
  }
  const res = await fetcher(GRANTS_GOV_SEARCH_URL, {
    method: "POST",
    headers: { "content-type": "application/json", Accept: "application/json" },
    body: JSON.stringify(body),
    signal: timeoutSignal(params.timeoutMs),
  });
  if (!res.ok) throw Error("Grants.gov search2 HTTP " + res.status);
  const data = await res.json();
  const hits = data?.data?.oppHits;
  if (!Array.isArray(hits)) throw Error("Grants.gov search2 returned no oppHits array");
  const observedAt = new Date().toISOString();
  const items = hits.map((h) => normalizeGrantsGovHit(h, observedAt)).filter(Boolean);
  return {
    source_id: "grants_gov",
    fetched_at: observedAt,
    hit_count: Number.isInteger(data?.data?.hitCount) ? data.data.hitCount : null,
    fetched: hits.length,
    items,
    eligibility_verified: false,
  };
}

// ---- OpenFEMA connector (no-auth) ---------------------------------------

export const OPENFEMA_BASE = "https://www.fema.gov/api/open/v2/";
// Allowlisted datasets only — a sync caller cannot point the Worker
// at an arbitrary FEMA path. Disaster declarations are the default:
// they are the OpenFEMA signal that HMGP-style mitigation money may
// follow in a state (an observation, never an eligibility call).
export const OPENFEMA_DATASETS = Object.freeze([
  "DisasterDeclarationsSummaries",
  "PublicAssistanceFundedProjectsDetails",
  "HazardMitigationAssistanceMitigatedProperties",
]);

export function normalizeOpenFemaRecord(record, observedAt = new Date().toISOString()) {
  if (!record || typeof record !== "object") return null;
  const disaster = record.disasterNumber ?? record.disaster_number;
  const state = normalizeState(record.state) ||
    (record.fipsStateCode ? FIPS_TO_STATE[String(record.fipsStateCode).padStart(2, "0")] || null : null);
  const title = str(record.declarationTitle ?? record.title, 500);
  if (disaster == null && !title) return null;
  const programs = [];
  if (record.ihProgramDeclared) programs.push("IH");
  if (record.iaProgramDeclared) programs.push("IA");
  if (record.paProgramDeclared) programs.push("PA");
  if (record.hmProgramDeclared) programs.push("HM");
  return {
    id: "openfema:" + [disaster ?? "unknown", state || "US", record.designatedArea || ""]
      .join("-").replace(/\s+/g, "_").slice(0, 160),
    source_id: "openfema",
    disaster_number: disaster == null ? null : String(disaster),
    title,
    state,
    designated_area: str(record.designatedArea, 200),
    incident_type: str(record.incidentType, 120),
    declaration_type: str(record.declarationType, 40),
    declaration_date: str(record.declarationDate, 40),
    incident_begin_date: str(record.incidentBeginDate, 40),
    incident_end_date: str(record.incidentEndDate, 40),
    fips_state_code: record.fipsStateCode == null ? null : String(record.fipsStateCode).padStart(2, "0"),
    fips_county_code: record.fipsCountyCode == null ? null : String(record.fipsCountyCode).padStart(3, "0"),
    programs_declared: programs,
    source_url: "https://www.fema.gov/disaster/" + (disaster ?? ""),
    observed_at: observedAt,
    provenance: "OBSERVED",
    evidence_label: "OBSERVED",
    eligibility_verified: false,
    review_state: "DISCOVERED",
  };
}

// GET https://www.fema.gov/api/open/v2/<dataset>?$top=..&$filter=..
// params: { dataset, state, top|limit, skip|offset, filter, orderby,
//           select, timeoutMs }
export async function fetchOpenFema(fetcher = fetch, params = {}) {
  const dataset = OPENFEMA_DATASETS.includes(params.dataset)
    ? params.dataset
    : "DisasterDeclarationsSummaries";
  const url = new URL(OPENFEMA_BASE + dataset);
  url.searchParams.set("$top", String(clampInt(params.top ?? params.limit, 25, 1, MAX_SYNC_ROWS)));
  url.searchParams.set("$skip", String(clampInt(params.skip ?? params.offset, 0, 0, 10000)));
  url.searchParams.set("$inlinecount", "allpages");
  url.searchParams.set("$orderby", str(params.orderby, 120) || "declarationDate desc");
  const state = normalizeState(params.state);
  const filter = str(params.filter, 300) || (state ? "state eq '" + state + "'" : null);
  if (filter) url.searchParams.set("$filter", filter);
  const select = str(params.select, 500);
  if (select) url.searchParams.set("$select", select);
  const res = await fetcher(url.toString(), {
    headers: { Accept: "application/json" },
    signal: timeoutSignal(params.timeoutMs),
  });
  if (!res.ok) throw Error("OpenFEMA HTTP " + res.status);
  const data = await res.json();
  const records = Array.isArray(data?.[dataset])
    ? data[dataset]
    : Object.values(data || {}).find((v) => Array.isArray(v));
  if (!Array.isArray(records)) throw Error("OpenFEMA returned no record array for " + dataset);
  const observedAt = new Date().toISOString();
  const items = records.map((r) => normalizeOpenFemaRecord(r, observedAt)).filter(Boolean);
  return {
    source_id: "openfema",
    dataset,
    fetched_at: observedAt,
    hit_count: Number.isInteger(data?.metadata?.count) ? data.metadata.count : null,
    fetched: records.length,
    items,
    eligibility_verified: false,
  };
}

function timeoutSignal(timeoutMs) {
  const ms = clampInt(timeoutMs, 8000, 1000, 25000);
  try {
    return AbortSignal.timeout(ms);
  } catch {
    return undefined; // older runtime: fetcher default applies
  }
}

// ---- connector registry --------------------------------------------------

export const CONNECTOR_SOURCES = Object.freeze({
  grants_gov: { id: "grants_gov", auth: "none", run: fetchGrantsGov },
  openfema: { id: "openfema", auth: "none", run: fetchOpenFema },
});

export function normalizeSourceId(value) {
  const v = String(value || "").trim().toLowerCase().replace(/[.\-]/g, "_");
  if (["grants_gov", "grantsgov"].includes(v)) return "grants_gov";
  if (["openfema", "open_fema", "fema"].includes(v)) return "openfema";
  return null;
}

function evidenceForItems(sourceId, items, fetchedAt, jurisdictionCode = null) {
  return items.map((item) =>
    makeEvidence({
      source_id: sourceId,
      jurisdiction_code: item.state || jurisdictionCode,
      source_url: item.source_url,
      verified_at: fetchedAt,
      notes: item.title,
      evidence_label: "OBSERVED",
      payload: item,
    }),
  );
}

// ---- USA aggregation -----------------------------------------------------

async function fetchShard(fetcher, env, name) {
  const url = siteBase(env) + "data/national/sources/" + name;
  const res = await fetcher(url, { headers: { Accept: "application/json" } });
  if (!res.ok) throw Error("registry shard unavailable: " + name + " (HTTP " + res.status + ")");
  const length = Number(res.headers.get("content-length") || 0);
  if (length > MAX_SHARD_BYTES) throw Error("registry shard exceeds byte cap: " + name);
  const bytes = await res.arrayBuffer();
  if (bytes.byteLength > MAX_SHARD_BYTES) throw Error("registry shard exceeds byte cap: " + name);
  const data = JSON.parse(new TextDecoder().decode(bytes));
  if (!data || !Array.isArray(data.entries)) throw Error("registry shard has no entries array: " + name);
  return { ...data, _url: url };
}

// Fail-open shard load: a missing/unpublished shard is UNAVAILABLE
// data with a reason, not a failed request. The rest of the
// aggregation (federal shard, catalog) still serves.
async function loadShard(fetcher, env, name) {
  try {
    return { shard: await fetchShard(fetcher, env, name), error: null };
  } catch (err) {
    return { shard: null, error: err?.message || "registry shard unavailable: " + name };
  }
}

function provenanceForEntry(entry) {
  if (entry?.verification_level === "connected") return "OBSERVED";
  if (entry?.verification_level === "listed") return "DERIVED";
  return "UNAVAILABLE";
}

function normalizeRegistryEntry(entry) {
  const provenance = provenanceForEntry(entry);
  return {
    id: entry.id || null,
    state: entry.state || null,
    state_fips: entry.state_fips || null,
    category: entry.category || null,
    name: entry.name || null,
    url: entry.url || null,
    domain: entry.domain || null,
    official: entry.official === true,
    verification_level: entry.verification_level || "unavailable",
    verified_live_date: entry.verified_live_date || null,
    discovered_via: entry.discovered_via || null,
    notes: entry.notes || null,
    provenance,
    evidence_label: provenance,
    eligibility_verified: false,
  };
}

function countBy(items, key) {
  const out = {};
  for (const item of items) {
    const k = item[key] || "unknown";
    out[k] = (out[k] || 0) + 1;
  }
  return out;
}

// Catalog programs relevant to a state: federal scope always, plus
// the state's own scope when the catalog curates it (IN/IL/KY).
// scope is a search filter, never an eligibility determination.
export function filterCatalogPrograms(catalog, state) {
  const programs = Array.isArray(catalog?.programs) ? catalog.programs : [];
  return programs.filter((p) => p && (p.scope === "FED" || p.scope === state));
}

function normalizeCatalogProgram(p) {
  return {
    id: p.id || null,
    name: p.name || null,
    scope: p.scope || null,
    sector: p.sector || null,
    status: p.status || null,
    deadline: p.deadline || null,
    funding_type: p.funding_type || null,
    applicants: p.applicants || null,
    applicant_types: Array.isArray(p.applicant_types) ? p.applicant_types : null,
    official: p.official || null,
    documents: p.documents || null,
    source_url: p.official || null,
    reviewed: p.reviewed || null,
    notes: p.notes || null,
    provenance: "OBSERVED",
    evidence_label: "OBSERVED",
    eligibility_verified: false,
  };
}

async function loadUsaContext({ state, env, fetcher, catalog }) {
  const code = normalizeState(state);
  if (!code) return null;
  const fips = STATE_FIPS[code];
  // Two subrequests, in parallel. Free tier allows 50/request; the
  // rest of the budget stays untouched by USA routes.
  const [stateShard, federalShard] = await Promise.all([
    loadShard(fetcher, env, fips + ".json"),
    loadShard(fetcher, env, "federal.json"),
  ]);
  const validEntry = (e) => e && typeof e === "object";
  const stateEntries = (stateShard.shard?.entries || []).filter(validEntry).map(normalizeRegistryEntry);
  const federalEntries = (federalShard.shard?.entries || []).filter(validEntry).map(normalizeRegistryEntry);
  const programs = filterCatalogPrograms(catalog, code).map(normalizeCatalogProgram);
  const registryAsOf = stateShard.shard?.as_of || federalShard.shard?.as_of || null;
  return {
    code,
    fips,
    stateShard,
    federalShard,
    stateEntries,
    federalEntries,
    programs,
    base: {
      state: code,
      state_name: STATE_NAMES[code],
      state_fips: fips,
      // last_checked is the registry as_of (when the shard was last
      // curated/verified), not this request's clock.
      last_checked: registryAsOf,
      registry_as_of: registryAsOf,
      catalog_as_of: catalog?.as_of || null,
      retrieved_at: new Date().toISOString(),
      eligibility_verified: false,
      provenance: registryAsOf ? "DERIVED" : "UNAVAILABLE",
      evidence_label: registryAsOf ? "DERIVED" : "UNAVAILABLE",
      note: HONESTY_NOTE,
      sources: {
        state_shard: {
          url: siteBase(env) + "data/national/sources/" + fips + ".json",
          status: stateShard.shard ? "OBSERVED" : "UNAVAILABLE",
          as_of: stateShard.shard?.as_of || null,
          entries: stateEntries.length,
          ...(stateShard.error ? { reason: stateShard.error } : {}),
        },
        federal_shard: {
          url: siteBase(env) + "data/national/sources/federal.json",
          status: federalShard.shard ? "OBSERVED" : "UNAVAILABLE",
          as_of: federalShard.shard?.as_of || null,
          entries: federalEntries.length,
          ...(federalShard.error ? { reason: federalShard.error } : {}),
        },
        catalog: {
          status: catalog?.programs ? "OBSERVED" : "UNAVAILABLE",
          as_of: catalog?.as_of || null,
          schema: catalog?.schema || null,
          coverage: "nine-county curated catalog; state-scope programs curated for IN/IL/KY only",
        },
      },
    },
  };
}

function unknownState(state) {
  return {
    status: 404,
    body: {
      detail: "Unknown state: " + String(state || "").slice(0, 20) +
        " (use a 2-letter code incl. DC/PR, or 2-digit state FIPS)",
      status: 404,
      eligibility_verified: false,
    },
  };
}

export async function handleUsaOverview({ state, env = {}, fetcher = fetch, catalog = null } = {}) {
  const ctx = await loadUsaContext({ state, env, fetcher, catalog });
  if (!ctx) return unknownState(state);
  const federalPrograms = ctx.programs.filter((p) => p.scope === "FED");
  const statePrograms = ctx.programs.filter((p) => p.scope === ctx.code);
  const curated = CATALOG_STATE_SCOPES.includes(ctx.code);
  return {
    status: 200,
    body: {
      ...ctx.base,
      counts: {
        state_sources: ctx.stateEntries.length,
        state_sources_by_category: countBy(ctx.stateEntries, "category"),
        state_sources_by_verification: countBy(ctx.stateEntries, "verification_level"),
        federal_sources: ctx.federalEntries.length,
        federal_sources_by_verification: countBy(ctx.federalEntries, "verification_level"),
        catalog_programs: ctx.programs.length,
        catalog_federal_programs: federalPrograms.length,
        catalog_state_programs: curated ? statePrograms.length : null,
        catalog_state_programs_status: curated ? "OBSERVED" : "UNAVAILABLE",
        catalog_programs_by_sector: countBy(ctx.programs, "sector"),
      },
      unavailable_categories: ctx.stateEntries
        .filter((e) => e.verification_level === "unavailable")
        .map((e) => e.category),
      next_deadlines: ctx.programs
        .filter((p) => p.deadline)
        .sort((a, b) => String(a.deadline).localeCompare(String(b.deadline)))
        .slice(0, 10)
        .map((p) => ({ id: p.id, name: p.name, scope: p.scope, deadline: p.deadline, source_url: p.source_url })),
    },
  };
}

export async function handleUsaOpportunities({
  state, env = {}, fetcher = fetch, catalog = null, params = null,
} = {}) {
  const ctx = await loadUsaContext({ state, env, fetcher, catalog });
  if (!ctx) return unknownState(state);
  const get = (k) => (params instanceof URLSearchParams ? params.get(k) : params?.[k]) || "";
  const scope = String(get("scope") || "").toUpperCase();
  const sector = String(get("sector") || "");
  const q = String(get("q") || "").trim().toLowerCase();
  const limit = clampInt(get("limit"), 100, 1, 200);
  const offset = clampInt(get("offset"), 0, 0, 10000);
  let items = ctx.programs;
  if (scope === "FED" || scope === ctx.code) items = items.filter((p) => p.scope === scope);
  if (sector) items = items.filter((p) => p.sector === sector);
  if (q) items = items.filter((p) => (p.name + " " + p.sector + " " + p.status).toLowerCase().includes(q));
  const entryPoints = [...ctx.stateEntries, ...ctx.federalEntries]
    .filter((e) => ["grants_spoc", "emergency_management"].includes(e.category));
  return {
    status: 200,
    body: {
      ...ctx.base,
      total: items.length,
      limit,
      offset,
      items: items.slice(offset, offset + limit),
      // Where to look beyond the curated catalog for this state.
      source_entry_points: entryPoints,
      catalog_state_programs_status: CATALOG_STATE_SCOPES.includes(ctx.code) ? "OBSERVED" : "UNAVAILABLE",
      scope_filter_is_eligibility_decision: false,
    },
  };
}

export async function handleUsaSources({ state, env = {}, fetcher = fetch, catalog = null } = {}) {
  const ctx = await loadUsaContext({ state, env, fetcher, catalog });
  if (!ctx) return unknownState(state);
  return {
    status: 200,
    body: {
      ...ctx.base,
      total: ctx.stateEntries.length + ctx.federalEntries.length,
      state_sources: ctx.stateEntries,
      federal_sources: ctx.federalEntries,
      by_category: countBy([...ctx.stateEntries, ...ctx.federalEntries], "category"),
      by_verification: countBy([...ctx.stateEntries, ...ctx.federalEntries], "verification_level"),
    },
  };
}

// ---- admin sync ----------------------------------------------------------

function timingSafeEqual(a, b) {
  if (typeof a !== "string" || typeof b !== "string" || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

// POST /v1/sync/{source_id} — the only non-GET route. Fails closed:
// no SYNC_ADMIN_TOKEN configured => 503 UNAVAILABLE (the route is
// inert until the owner sets the secret; it never runs open).
// Token is a Worker secret, compared against Authorization: Bearer,
// never logged, never echoed.
export async function handleSync({ sourceId, request, env = {}, fetcher = fetch } = {}) {
  if (!env.SYNC_ADMIN_TOKEN) {
    return {
      status: 503,
      body: {
        status: "UNAVAILABLE",
        reason: "admin token not configured",
        detail: "SYNC_ADMIN_TOKEN secret is not set; sync is disabled",
        eligibility_verified: false,
      },
    };
  }
  const auth = request?.headers?.get?.("Authorization") || "";
  const presented = auth.startsWith("Bearer ") ? auth.slice("Bearer ".length) : "";
  if (!timingSafeEqual(presented, String(env.SYNC_ADMIN_TOKEN))) {
    return {
      status: 401,
      body: { status: "UNAUTHORIZED", detail: "Valid Authorization: Bearer token required", eligibility_verified: false },
    };
  }
  const id = normalizeSourceId(sourceId);
  if (!id) {
    return {
      status: 404,
      body: {
        status: "UNAVAILABLE",
        detail: "Unknown sync source: " + String(sourceId || "").slice(0, 40),
        known_sources: Object.keys(CONNECTOR_SOURCES),
        eligibility_verified: false,
      },
    };
  }
  // Params: query string first, JSON body overrides (both optional).
  const params = {};
  try {
    for (const [k, v] of new URL(request.url).searchParams) params[k] = v;
  } catch { /* request without a parseable URL: query params skipped */ }
  if (request?.method === "POST" && typeof request.clone === "function") {
    try {
      const body = await request.clone().json();
      if (body && typeof body === "object" && !Array.isArray(body)) Object.assign(params, body);
    } catch { /* no JSON body is fine */ }
  }
  let result;
  try {
    result = await CONNECTOR_SOURCES[id].run(fetcher, params);
  } catch (err) {
    return {
      status: 502,
      body: {
        status: "UNAVAILABLE",
        source_id: id,
        reason: "connector fetch failed: " + (err?.message || "unknown error"),
        eligibility_verified: false,
      },
    };
  }
  const evidence = evidenceForItems(id, result.items, result.fetched_at, normalizeState(params.state));
  const d1 = await writeEvidenceToD1(env, evidence);
  return {
    status: 200,
    body: {
      status: d1.written === evidence.length ? "OK" : "PARTIAL",
      source_id: id,
      fetched_at: result.fetched_at,
      counts: {
        upstream_hit_count: result.hit_count,
        fetched: result.fetched,
        normalized: result.items.length,
        evidence_rows: evidence.length,
        evidence_written: d1.written,
      },
      d1,
      items: result.items,
      evidence,
      eligibility_verified: false,
      note: "Sync rows are DISCOVERED observations, never eligibility determinations.",
    },
  };
}

// ---- cron refresh (stampede-guarded) -------------------------------------

export const CONNECTOR_REFRESH_AFTER_MS = 6 * 60 * 60 * 1000;
let lastConnectorRefreshAttemptMs = 0;

// Test hook only; production code never calls this.
export function _resetConnectorRefreshGuardForTests() {
  lastConnectorRefreshAttemptMs = 0;
}

// Refresh both no-auth connectors at most once per 6 hours per
// isolate, and (when D1 + table exist) not if source_evidence was
// already refreshed inside that window by another isolate. Without
// a D1 binding there is nowhere honest to persist evidence, so this
// is a no-op that spends zero subrequests and says why.
// options: { now, inline } — inline runs the work in the returned
// promise (cron wraps it in ctx.waitUntil); otherwise ctx.waitUntil
// is used when available.
export async function maybeRefreshConnectors(env = {}, ctx = null, fetcher = fetch, options = {}) {
  const now = options.now instanceof Date ? options.now : new Date();
  if (!env.GRANTS_DB) {
    return {
      triggered: false,
      status: "UNAVAILABLE",
      reason: "D1 binding GRANTS_DB not configured; connector refresh is a no-op",
      checked_at: now.toISOString(),
    };
  }
  if (now.getTime() - lastConnectorRefreshAttemptMs < CONNECTOR_REFRESH_AFTER_MS) {
    return {
      triggered: false,
      status: "SKIPPED",
      reason: "connector refresh already attempted within 6 hours (stampede guard)",
      next_eligible_at: new Date(lastConnectorRefreshAttemptMs + CONNECTOR_REFRESH_AFTER_MS).toISOString(),
      checked_at: now.toISOString(),
    };
  }
  // Cross-isolate guard via the evidence table itself. A missing
  // table throws here and is treated as "no prior refresh recorded"
  // (the write below will then report the missing table honestly).
  try {
    const row = await env.GRANTS_DB
      .prepare("SELECT max(verified_at) AS latest FROM source_evidence")
      .bind()
      .first();
    const latestMs = row?.latest ? Date.parse(row.latest) : NaN;
    if (Number.isFinite(latestMs) && now.getTime() - latestMs < CONNECTOR_REFRESH_AFTER_MS) {
      lastConnectorRefreshAttemptMs = latestMs;
      return {
        triggered: false,
        status: "SKIPPED",
        reason: "source_evidence refreshed within 6 hours (stampede guard)",
        latest_evidence_at: new Date(latestMs).toISOString(),
        checked_at: now.toISOString(),
      };
    }
  } catch { /* table missing / unreadable: proceed, write reports it */ }

  lastConnectorRefreshAttemptMs = now.getTime();
  const work = (async () => {
    const results = {};
    for (const id of Object.keys(CONNECTOR_SOURCES)) {
      try {
        const result = await CONNECTOR_SOURCES[id].run(fetcher, { limit: 25 });
        const evidence = evidenceForItems(id, result.items, result.fetched_at);
        const d1 = await writeEvidenceToD1(env, evidence);
        results[id] = { fetched: result.fetched, normalized: result.items.length, evidence_written: d1.written, d1_note: d1.note };
      } catch (err) {
        results[id] = { error: err?.message || "connector fetch failed" };
      }
    }
    console.log(JSON.stringify({ event: "connector_refresh", results }));
    return results;
  })();

  if (!options.inline && ctx?.waitUntil) {
    ctx.waitUntil(work.catch((err) =>
      console.error(JSON.stringify({ event: "connector_refresh_failed", error: err?.name || "Error" })),
    ));
    return { triggered: true, status: "TRIGGERED", checked_at: now.toISOString() };
  }
  const results = await work;
  return { triggered: true, status: "OK", results, checked_at: now.toISOString() };
}
