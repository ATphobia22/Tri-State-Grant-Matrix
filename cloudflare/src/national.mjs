// i-CARE GODFirst Edition — national APIs, Worker v2.4.0 (new module).
//
// Read-only, anonymous aggregation over already-published snapshots on
// the Cloudflare Pages site ({PUBLIC_SITE_URL}data/...). No D1, no
// credential, no live upstream beyond the Pages snapshots. Responses
// are cached per-isolate for 5 minutes; a missing snapshot is reported
// UNAVAILABLE (fail-open), never invented and never a hard 500.
//
// Routes (each also under the /v1 alias with identical payloads):
//   GET /api/lighthouse/assessments   historical Lighthouse Test
//                                     scorecards + unscored candidates
//   GET /api/usa/research/ledger      canonical source-ledger summary,
//                                     52-state matrix, candidates,
//                                     funding leads, audit events
//   GET /api/usa/states               52 state/DC/PR packages + coverage
//   GET /api/usa/counties?state_fips=18
//   GET /api/usa/funding/search?q=&state=&category=
//   GET /api/usa/sources?state=&category=&verification=
//   GET /api/usa/state/IN/package     full state package
//
// Honesty contract (same as handler.mjs / connectors.mjs):
// eligibility_verified is false everywhere; listed/connected/
// human_verified describe source identity/category evidence only and
// are never proof of facilities, coverage, eligibility, deadlines, or
// amounts. Missing data is UNAVAILABLE, never zero or invented.
// Lighthouse scores are editorial public-offer assessments preserved
// as supplied (historical/incomplete), never government ratings and
// never recalculated here.
//
// This module imports only constants/helpers from connectors.mjs.
// Route handlers return plain { status, body } objects; handler.mjs
// wraps them with its existing CORS/response helpers.

import { STATE_FIPS, STATE_NAMES, normalizeState } from "./connectors.mjs";

export const NATIONAL_VERSION = "2.4.0";

const DEFAULT_SITE = "https://tri-state-grant-matrix.pages.dev/";
const MAX_SNAPSHOT_BYTES = 2 * 1024 * 1024; // ledger snapshot is ~310 KB
const CACHE_TTL_MS = 5 * 60 * 1000;
const HONESTY_NOTE =
  "Listed/connected/human_verified describe source identity/category evidence only — " +
  "never proof of facilities, coverage, program eligibility, deadlines, or amounts. " +
  "Verify in the official NOFO/source. Missing = UNAVAILABLE, never invented.";
export const LIGHTHOUSE_DIMENSIONS = Object.freeze([
  "financial",
  "psychological_emotional",
  "physical",
  "vocational",
  "spiritual",
]);
export const VERIFICATION_LEVELS = Object.freeze([
  "human_verified",
  "connected",
  "listed",
  "unavailable",
]);

const FIPS_TO_STATE = Object.freeze(
  Object.fromEntries(Object.entries(STATE_FIPS).map(([code, fips]) => [fips, code])),
);

// ---- snapshot loading with per-isolate cache ---------------------------

const cache = new Map(); // url -> { at, data }
export function _resetNationalCacheForTests() {
  cache.clear();
}

function siteBase(env) {
  const base = String(env?.PUBLIC_SITE_URL || DEFAULT_SITE);
  return base.endsWith("/") ? base : base + "/";
}

async function loadSnapshot(fetcher, env, path, now = Date.now()) {
  const url = siteBase(env) + "data/" + path;
  const hit = cache.get(url);
  if (hit && now - hit.at < CACHE_TTL_MS) return { data: hit.data, url, cached: true, error: null };
  try {
    const res = await fetcher(url, { headers: { Accept: "application/json" } });
    if (!res.ok) throw Error("snapshot unavailable: " + path + " (HTTP " + res.status + ")");
    const length = Number(res.headers?.get?.("content-length") || 0);
    if (length > MAX_SNAPSHOT_BYTES) throw Error("snapshot exceeds byte cap: " + path);
    const bytes = await res.arrayBuffer();
    if (bytes.byteLength > MAX_SNAPSHOT_BYTES) throw Error("snapshot exceeds byte cap: " + path);
    const data = JSON.parse(new TextDecoder().decode(bytes));
    cache.set(url, { at: now, data });
    return { data, url, cached: false, error: null };
  } catch (err) {
    return { data: null, url, cached: false, error: err?.message || "snapshot unavailable: " + path };
  }
}

function sourceRef(snap, asOf = null) {
  return {
    url: snap.url,
    status: snap.data ? "OBSERVED" : "UNAVAILABLE",
    as_of: asOf ?? snap.data?.as_of ?? null,
    cached: snap.cached,
    ...(snap.error ? { reason: snap.error } : {}),
  };
}

// ---- parameter helpers ---------------------------------------------------

function get(params, key) {
  const v = params instanceof URLSearchParams ? params.get(key) : params?.[key];
  return v == null ? "" : String(v);
}

// Returns null on invalid pagination (caller 400s), else {limit, offset}.
function page(params, defaultLimit = 50, maxLimit = 500) {
  const rawLimit = get(params, "limit");
  const rawOffset = get(params, "offset");
  const limit = rawLimit === "" ? defaultLimit : Number(rawLimit);
  const offset = rawOffset === "" ? 0 : Number(rawOffset);
  if (!Number.isInteger(limit) || limit < 1 || limit > maxLimit) return null;
  if (!Number.isInteger(offset) || offset < 0 || offset > 100000) return null;
  return { limit, offset };
}

function paginate(items, { limit, offset }) {
  return { total: items.length, limit, offset, items: items.slice(offset, offset + limit) };
}

function bad(detail) {
  return { status: 400, body: { detail, status: 400, eligibility_verified: false } };
}
function notFound(detail) {
  return { status: 404, body: { detail, status: 404, eligibility_verified: false } };
}

function validQuery(q, max = 140) {
  return q.length <= max;
}

function base(route) {
  return {
    route,
    source_version: NATIONAL_VERSION,
    retrieved_at: new Date().toISOString(),
    eligibility_verified: false,
    listed_is_verified: false,
    note: HONESTY_NOTE,
  };
}

function countBy(items, key) {
  const out = {};
  for (const item of items) {
    const k = item?.[key] || "unknown";
    out[k] = (out[k] || 0) + 1;
  }
  return out;
}

// ---- GET /api/lighthouse/assessments -------------------------------------
// Historical November 2026 scorecards (12 businesses, five dimensions
// 0–100, separate Lighthouse score + Net verdict, preserved as
// supplied) plus discovered-but-unscored candidates. Snapshot:
// data/lighthouse/assessments.json. Optional ?state= adds the state's
// coverage-score context as a SEPARATE field — coverage of source
// categories is not a Lighthouse assessment and is never merged into
// dimension scores.

export async function handleLighthouseAssessments({ env = {}, fetcher = fetch, params = null } = {}) {
  const pg = page(params, 50, 200);
  if (!pg) return bad("Invalid pagination (limit 1-200, offset >= 0)");
  const stateRaw = get(params, "state").trim();
  const verdict = get(params, "verdict").trim().toLowerCase();
  const scoredRaw = get(params, "scored").trim().toLowerCase();
  const q = get(params, "q").trim().toLowerCase();
  if (!validQuery(q)) return bad("Search too long");
  if (verdict && !["positive", "negative"].includes(verdict)) return bad("Invalid verdict (positive|negative)");
  if (scoredRaw && !["true", "false"].includes(scoredRaw)) return bad("Invalid scored (true|false)");
  let state = null;
  if (stateRaw) {
    state = normalizeState(stateRaw);
    if (!state) return notFound("Unknown state: " + stateRaw.slice(0, 20));
  }
  const snap = await loadSnapshot(fetcher, env, "lighthouse/assessments.json");
  if (!snap.data || !Array.isArray(snap.data.assessments)) {
    return {
      status: 503,
      body: {
        ...base("/api/lighthouse/assessments"),
        status: "UNAVAILABLE",
        detail: "Lighthouse assessments snapshot is not published yet",
        dimensions: LIGHTHOUSE_DIMENSIONS,
        dimension_labels: {
          financial: "Financial",
          psychological_emotional: "Psychological / Emotional",
          physical: "Physical",
          vocational: "Vocational",
          spiritual: "Spiritual",
        },
        scale_per_dimension: [0, 100],
        items: [],
        total: 0,
        sources: { assessments: sourceRef(snap) },
      },
    };
  }
  let items = snap.data.assessments.filter((a) => a && typeof a === "object");
  if (state) items = items.filter((a) => a.state === state);
  if (verdict) items = items.filter((a) => String(a.net_verdict || "").toLowerCase() === verdict);
  if (scoredRaw) items = items.filter((a) => a.scored === (scoredRaw === "true"));
  if (q) items = items.filter((a) => (a.name + " " + a.location + " " + (a.kind || "")).toLowerCase().includes(q));
  const body = {
    ...base("/api/lighthouse/assessments"),
    schema: snap.data.schema || "icare.lighthouse.assessments.v1",
    as_of: snap.data.as_of || null,
    assessment_status: snap.data.status || "historical_incomplete",
    historical: true,
    incomplete: true,
    dimensions: snap.data.dimensions || LIGHTHOUSE_DIMENSIONS,
    dimension_labels: snap.data.dimension_labels || null,
    scale_per_dimension: snap.data.scale_per_dimension || [0, 100],
    provenance: snap.data.provenance || null,
    honesty: snap.data.honesty || null,
    counts: snap.data.counts || null,
    filters: { state, verdict: verdict || null, scored: scoredRaw || null, q: q || null },
    ...paginate(items.map((a) => ({ ...a, eligibility_verified: false })), pg),
    sources: { assessments: sourceRef(snap) },
  };
  if (state) {
    // Separate context only: how completely this state's source
    // categories are verified. Never a Lighthouse dimension score.
    const cov = await loadSnapshot(fetcher, env, "coverage-scores.json");
    const row = (cov.data?.states || []).find((s) => s.code === state) || null;
    body.state_coverage_context = row
      ? { ...row, context_only: true, is_lighthouse_assessment: false }
      : { status: "UNAVAILABLE", context_only: true, is_lighthouse_assessment: false };
    body.sources.coverage_scores = sourceRef(cov);
  }
  return { status: 200, body };
}

// ---- GET /api/usa/research/ledger ----------------------------------------
// Canonical research ledger (data/registry/source-ledger.json, copied
// verbatim from ATphobia22/I-CARE-GODFirst): canonical source IDs with
// URL deduplication, research queue, append-only audit events, entity
// discoveries (candidates), 50-state coverage, dated funding leads.
// The response joins the live 52-package index so DC/PR and current
// package verification appear alongside the ledger's 50-state matrix;
// the two layers are labeled, never silently merged. ?section= picks
// one list (sources|candidates|funding_leads|audit_events|
// research_queue|state_coverage); default returns all, paginated.

const LEDGER_SECTIONS = {
  sources: "source_records",
  candidates: "entity_discoveries",
  funding_leads: "funding_opportunities",
  audit_events: "audit_events",
  research_queue: "research_queue",
  state_coverage: "state_coverage",
};

export async function handleResearchLedger({ env = {}, fetcher = fetch, params = null } = {}) {
  const pg = page(params, 100, 500);
  if (!pg) return bad("Invalid pagination (limit 1-500, offset >= 0)");
  const section = get(params, "section").trim();
  if (section && !LEDGER_SECTIONS[section]) return bad("Invalid section (" + Object.keys(LEDGER_SECTIONS).join("|") + ")");
  const stateRaw = get(params, "state").trim();
  let state = null;
  if (stateRaw) {
    state = normalizeState(stateRaw);
    if (!state) return notFound("Unknown state: " + stateRaw.slice(0, 20));
  }
  const [ledgerSnap, indexSnap] = await Promise.all([
    loadSnapshot(fetcher, env, "registry/source-ledger.json"),
    loadSnapshot(fetcher, env, "state-packages/index.json"),
  ]);
  const packages = Array.isArray(indexSnap.data?.packages) ? indexSnap.data.packages : [];
  const packageMatrix = packages.map((p) => ({
    state: p.code,
    state_name: p.name,
    state_fips: p.fips,
    package_status: p.status || null,
    county_count: p.county_count ?? null,
    source_count: p.source_count ?? null,
    verification_counts: p.verification_counts || null,
    package_route: "/api/usa/state/" + p.code + "/package",
  }));
  if (!ledgerSnap.data) {
    // Fail-open: the derived package matrix still serves; every
    // ledger-only section is explicitly UNAVAILABLE, not empty-faked.
    return {
      status: 200,
      body: {
        ...base("/api/usa/research/ledger"),
        status: "UNAVAILABLE",
        detail: "Canonical source ledger snapshot is not published yet; package matrix below is derived from the live state-packages index",
        ledger: null,
        state_package_matrix: packageMatrix,
        candidates: null,
        funding_leads: null,
        audit_events: null,
        sources: { ledger: sourceRef(ledgerSnap), state_packages_index: sourceRef(indexSnap) },
      },
    };
  }
  const ledger = ledgerSnap.data;
  const lists = {};
  for (const [name, key] of Object.entries(LEDGER_SECTIONS)) {
    let rows = Array.isArray(ledger[key]) ? ledger[key] : [];
    if (state && name === "state_coverage") rows = rows.filter((r) => r.state_code === state);
    if (state && name === "sources")
      rows = rows.filter((r) => r.jurisdiction === state || r.jurisdiction === "US");
    lists[name] = rows;
  }
  const body = {
    ...base("/api/usa/research/ledger"),
    schema_version: ledger.schema_version || null,
    registry_id: ledger.registry_id || null,
    purpose: ledger.purpose || null,
    policy: ledger.policy || null,
    canonical_framework: ledger.canonical_framework || null,
    audit_trail: "append-only: corrections append a new audit event; prior evidence is never overwritten silently",
    counts: {
      canonical_sources: lists.sources.length,
      candidates: lists.candidates.length,
      funding_leads: lists.funding_leads.length,
      audit_events: lists.audit_events.length,
      research_queue: lists.research_queue.length,
      ledger_state_coverage: lists.state_coverage.length,
      state_packages: packageMatrix.length,
      package_sources_total: packageMatrix.reduce((n, p) => n + (p.source_count || 0), 0),
      package_human_verified_total: packageMatrix.reduce(
        (n, p) => n + (p.verification_counts?.human_verified || 0), 0),
    },
    filters: { section: section || null, state },
    state_package_matrix: packageMatrix,
    sources: { ledger: sourceRef(ledgerSnap), state_packages_index: sourceRef(indexSnap) },
  };
  if (section) {
    body.section = section;
    Object.assign(body, paginate(lists[section], pg));
  } else {
    for (const [name, rows] of Object.entries(lists)) body[name] = paginate(rows, pg);
  }
  return { status: 200, body };
}

// ---- GET /api/usa/states ---------------------------------------------------
// All 52 packages (50 states + DC + PR) joined with coverage scores.

export async function handleUsaStates({ env = {}, fetcher = fetch, params = null } = {}) {
  const pg = page(params, 52, 100);
  if (!pg) return bad("Invalid pagination (limit 1-100, offset >= 0)");
  const q = get(params, "q").trim().toLowerCase();
  if (!validQuery(q)) return bad("Search too long");
  const [indexSnap, covSnap] = await Promise.all([
    loadSnapshot(fetcher, env, "state-packages/index.json"),
    loadSnapshot(fetcher, env, "coverage-scores.json"),
  ]);
  if (!indexSnap.data || !Array.isArray(indexSnap.data.packages)) {
    return {
      status: 503,
      body: {
        ...base("/api/usa/states"),
        status: "UNAVAILABLE",
        detail: "State-packages index snapshot is not published yet",
        items: [],
        total: 0,
        sources: { state_packages_index: sourceRef(indexSnap) },
      },
    };
  }
  const coverage = new Map((covSnap.data?.states || []).map((s) => [s.code, s]));
  let items = indexSnap.data.packages.map((p) => {
    const cov = coverage.get(p.code) || null;
    return {
      state: p.code,
      state_name: p.name,
      state_fips: p.fips,
      package_status: p.status || null,
      county_count: p.county_count ?? null,
      source_count: p.source_count ?? null,
      verification_counts: p.verification_counts || null,
      coverage_score: cov ? cov.score : null,
      coverage_band: cov ? cov.band : null,
      coverage_status: cov ? "OBSERVED" : "UNAVAILABLE",
      unavailable_categories: cov ? cov.unavailable_categories : null,
      package_route: "/api/usa/state/" + p.code + "/package",
      counties_route: "/api/usa/counties?state_fips=" + p.fips,
      eligibility_verified: false,
    };
  });
  if (q) items = items.filter((s) => (s.state + " " + s.state_name).toLowerCase().includes(q));
  items.sort((a, b) => String(a.state_fips).localeCompare(String(b.state_fips)));
  return {
    status: 200,
    body: {
      ...base("/api/usa/states"),
      as_of: indexSnap.data.as_of || null,
      coverage_as_of: covSnap.data?.as_of || null,
      coverage_formula: covSnap.data?.formula || null,
      totals: {
        states: items.length,
        sources: items.reduce((n, s) => n + (s.source_count || 0), 0),
        human_verified: items.reduce((n, s) => n + (s.verification_counts?.human_verified || 0), 0),
      },
      ...paginate(items, pg),
      sources: {
        state_packages_index: sourceRef(indexSnap),
        coverage_scores: sourceRef(covSnap),
      },
    },
  };
}

// ---- GET /api/usa/counties?state_fips=18 -----------------------------------
// County equivalents from the state package (Census 2024 Gazetteer).
// Geography/routing only; a county match is never eligibility.

export async function handleUsaCounties({ env = {}, fetcher = fetch, params = null } = {}) {
  const pg = page(params, 200, 1000);
  if (!pg) return bad("Invalid pagination (limit 1-1000, offset >= 0)");
  const fipsRaw = get(params, "state_fips").trim();
  const stateRaw = get(params, "state").trim();
  const q = get(params, "q").trim().toLowerCase();
  if (!validQuery(q)) return bad("Search too long");
  let state = null;
  if (fipsRaw) {
    if (!/^\d{2}$/.test(fipsRaw) || !FIPS_TO_STATE[fipsRaw])
      return bad("Invalid state_fips (2-digit state FIPS, e.g. 18 for Indiana)");
    state = FIPS_TO_STATE[fipsRaw];
  } else if (stateRaw) {
    state = normalizeState(stateRaw);
    if (!state) return notFound("Unknown state: " + stateRaw.slice(0, 20));
  } else {
    return bad("state_fips is required (e.g. /api/usa/counties?state_fips=18)");
  }
  const snap = await loadSnapshot(fetcher, env, "state-packages/" + state + "/counties.json");
  if (!snap.data || !Array.isArray(snap.data.counties)) {
    return {
      status: 503,
      body: {
        ...base("/api/usa/counties"),
        status: "UNAVAILABLE",
        detail: "Counties snapshot for " + state + " is not published yet",
        state,
        state_fips: STATE_FIPS[state],
        items: [],
        total: 0,
        sources: { counties: sourceRef(snap) },
      },
    };
  }
  let items = snap.data.counties.filter((c) => c && typeof c === "object");
  if (q) items = items.filter((c) => String(c.name || "").toLowerCase().includes(q));
  return {
    status: 200,
    body: {
      ...base("/api/usa/counties"),
      state,
      state_name: STATE_NAMES[state],
      state_fips: STATE_FIPS[state],
      as_of: snap.data.as_of || null,
      geography_source: snap.data.source || null,
      disclaimer: snap.data.disclaimer || "Geography/routing only; county type match is never grant eligibility.",
      county_match_is_eligibility_decision: false,
      ...paginate(items, pg),
      sources: { counties: sourceRef(snap) },
    },
  };
}

// ---- GET /api/usa/funding/search -------------------------------------------
// United States Grant Matrix records: federal shard (federal
// opportunities + federal pathways + curated federal programs) plus,
// when ?state= names a state, that state's shard (state pathways +
// curated state programs). Filters are search filters, never
// eligibility determinations; pathway records carry no deadline or
// amount unless an official source published one.

export async function handleFundingSearch({ env = {}, fetcher = fetch, params = null } = {}) {
  const pg = page(params, 50, 200);
  if (!pg) return bad("Invalid pagination (limit 1-200, offset >= 0)");
  const q = get(params, "q").trim().toLowerCase();
  const category = get(params, "category").trim().toLowerCase();
  const layer = get(params, "layer").trim();
  const status = get(params, "status").trim().toLowerCase();
  const stateRaw = get(params, "state").trim();
  if (!validQuery(q) || !validQuery(category, 100)) return bad("Search too long");
  let state = null;
  if (stateRaw && stateRaw.toUpperCase() !== "US" && stateRaw.toUpperCase() !== "FED") {
    state = normalizeState(stateRaw);
    if (!state) return notFound("Unknown state: " + stateRaw.slice(0, 20));
  }
  const loads = [loadSnapshot(fetcher, env, "us-grant-matrix/federal.json")];
  if (state) loads.push(loadSnapshot(fetcher, env, "us-grant-matrix/states/" + STATE_FIPS[state] + ".json"));
  const [federalSnap, stateSnap] = await Promise.all(loads);
  const federalRecords = Array.isArray(federalSnap.data?.records) ? federalSnap.data.records : [];
  const stateRecords = Array.isArray(stateSnap?.data?.records) ? stateSnap.data.records : [];
  if (!federalRecords.length && !stateRecords.length) {
    return {
      status: 503,
      body: {
        ...base("/api/usa/funding/search"),
        status: "UNAVAILABLE",
        detail: "United States Grant Matrix snapshots are not published yet",
        items: [],
        total: 0,
        sources: {
          federal: sourceRef(federalSnap),
          ...(stateSnap ? { state_shard: sourceRef(stateSnap) } : {}),
        },
      },
    };
  }
  let items = [...stateRecords, ...federalRecords].filter((r) => r && typeof r === "object");
  if (category)
    items = items.filter((r) =>
      String(r.category || "").toLowerCase() === category ||
      String(r.category_label || "").toLowerCase().includes(category));
  if (layer) items = items.filter((r) => r.layer === layer);
  if (status) items = items.filter((r) => String(r.status || "").toLowerCase() === status);
  if (q)
    items = items.filter((r) =>
      (String(r.title || "") + " " + String(r.agency || "") + " " +
        String(r.category_label || r.category || "") + " " + String(r.id || ""))
        .toLowerCase().includes(q));
  items.sort((a, b) =>
    String(a.close_date || "9999").localeCompare(String(b.close_date || "9999")) ||
    String(a.title || "").localeCompare(String(b.title || "")));
  return {
    status: 200,
    body: {
      ...base("/api/usa/funding/search"),
      as_of: federalSnap.data?.as_of || stateSnap?.data?.as_of || null,
      filters: { q: q || null, state: state || "US", category: category || null, layer: layer || null, status: status || null },
      filter_is_eligibility_decision: false,
      by_layer: countBy(items, "layer"),
      ...paginate(items.map((r) => ({ ...r, eligibility_verified: false })), pg),
      sources: {
        federal: sourceRef(federalSnap),
        ...(state
          ? { state_shard: sourceRef(stateSnap || { data: null, url: "", cached: false, error: "not loaded" }) }
          : {}),
      },
    },
  };
}

// ---- GET /api/usa/sources ----------------------------------------------------
// With ?state=IN: that state package's full source records, filtered
// by category / verification / q. Without state: the national
// registry coverage matrix expanded to state×category cells (the
// 1,922 package source records are per-state files; cell URLs are
// UNAVAILABLE here by design — open the state package for records).

export async function handleUsaSourcesNational({ env = {}, fetcher = fetch, params = null } = {}) {
  const pg = page(params, 100, 500);
  if (!pg) return bad("Invalid pagination (limit 1-500, offset >= 0)");
  const category = get(params, "category").trim();
  const verification = get(params, "verification").trim();
  const q = get(params, "q").trim().toLowerCase();
  const stateRaw = get(params, "state").trim();
  if (!validQuery(q) || !validQuery(category, 100)) return bad("Search too long");
  if (verification && !VERIFICATION_LEVELS.includes(verification))
    return bad("Invalid verification (" + VERIFICATION_LEVELS.join("|") + ")");
  let state = null;
  if (stateRaw) {
    state = normalizeState(stateRaw);
    if (!state) return notFound("Unknown state: " + stateRaw.slice(0, 20));
  }
  if (state) {
    const snap = await loadSnapshot(fetcher, env, "state-packages/" + state + "/sources.json");
    if (!snap.data || !Array.isArray(snap.data.sources)) {
      return {
        status: 503,
        body: {
          ...base("/api/usa/sources"),
          status: "UNAVAILABLE",
          detail: "Sources snapshot for " + state + " is not published yet",
          state,
          items: [],
          total: 0,
          sources: { package_sources: sourceRef(snap) },
        },
      };
    }
    let items = snap.data.sources.filter((s) => s && typeof s === "object");
    if (category) items = items.filter((s) => s.category === category);
    if (verification) items = items.filter((s) => s.verification_level === verification);
    if (q)
      items = items.filter((s) =>
        (String(s.name || "") + " " + String(s.category || "") + " " + String(s.domain || ""))
          .toLowerCase().includes(q));
    return {
      status: 200,
      body: {
        ...base("/api/usa/sources"),
        state,
        state_name: STATE_NAMES[state],
        state_fips: STATE_FIPS[state],
        as_of: snap.data.as_of || null,
        verification_counts: snap.data.verification_counts || null,
        filters: { state, category: category || null, verification: verification || null, q: q || null },
        ...paginate(items.map((s) => ({ ...s, eligibility_verified: false })), pg),
        sources: { package_sources: sourceRef(snap) },
      },
    };
  }
  const snap = await loadSnapshot(fetcher, env, "national/sources/index.json");
  if (!snap.data || typeof snap.data.coverage !== "object" || !snap.data.coverage) {
    return {
      status: 503,
      body: {
        ...base("/api/usa/sources"),
        status: "UNAVAILABLE",
        detail: "National source-registry index snapshot is not published yet",
        items: [],
        total: 0,
        sources: { registry_index: sourceRef(snap) },
      },
    };
  }
  let cells = [];
  for (const [code, byCategory] of Object.entries(snap.data.coverage)) {
    for (const [cat, level] of Object.entries(byCategory || {})) {
      cells.push({
        state: code,
        state_name: STATE_NAMES[code] || null,
        state_fips: STATE_FIPS[code] || null,
        category: cat,
        verification_level: level,
        url: null,
        url_status: "UNAVAILABLE",
        detail_route: "/api/usa/sources?state=" + code + "&category=" + cat,
        eligibility_verified: false,
      });
    }
  }
  if (category) cells = cells.filter((c) => c.category === category);
  if (verification) cells = cells.filter((c) => c.verification_level === verification);
  if (q) cells = cells.filter((c) => (c.state + " " + c.state_name + " " + c.category).toLowerCase().includes(q));
  cells.sort((a, b) => a.state_fips.localeCompare(b.state_fips) || a.category.localeCompare(b.category));
  return {
    status: 200,
    body: {
      ...base("/api/usa/sources"),
      as_of: snap.data.as_of || null,
      scope: "state×category coverage cells from the national registry index; full source records live in each state package (?state=XX)",
      registry_totals: snap.data.totals || null,
      categories: snap.data.categories || null,
      filters: { state: null, category: category || null, verification: verification || null, q: q || null },
      by_verification: countBy(cells, "verification_level"),
      ...paginate(cells, pg),
      sources: { registry_index: sourceRef(snap) },
    },
  };
}

// ---- GET /api/usa/state/{state}/package --------------------------------------
// Full four-file state package (state.json + counties.json +
// sources.json) plus its coverage-score row. ?include=state,counties,
// sources,coverage trims sections; default is all.

export async function handleStatePackage({ state, env = {}, fetcher = fetch, params = null } = {}) {
  const code = normalizeState(state || "");
  if (!code) return notFound("Unknown state: " + String(state || "").slice(0, 20) + " (use a 2-letter code incl. DC/PR, or 2-digit state FIPS)");
  const includeRaw = get(params, "include").trim();
  const include = includeRaw
    ? includeRaw.split(",").map((s) => s.trim()).filter(Boolean)
    : ["state", "counties", "sources", "coverage"];
  const allowed = ["state", "counties", "sources", "coverage"];
  if (include.some((i) => !allowed.includes(i))) return bad("Invalid include (" + allowed.join(",") + ")");
  const loads = {};
  if (include.includes("state")) loads.state = loadSnapshot(fetcher, env, "state-packages/" + code + "/state.json");
  if (include.includes("counties")) loads.counties = loadSnapshot(fetcher, env, "state-packages/" + code + "/counties.json");
  if (include.includes("sources")) loads.sources = loadSnapshot(fetcher, env, "state-packages/" + code + "/sources.json");
  if (include.includes("coverage")) loads.coverage = loadSnapshot(fetcher, env, "coverage-scores.json");
  const snaps = {};
  await Promise.all(Object.entries(loads).map(async ([k, p]) => { snaps[k] = await p; }));
  const anyData = Object.values(snaps).some((s) => s.data);
  const body = {
    ...base("/api/usa/state/" + code + "/package"),
    state: code,
    state_name: STATE_NAMES[code],
    state_fips: STATE_FIPS[code],
    include,
    package: {},
    sources: {},
  };
  if (snaps.state) {
    body.package.state = snaps.state.data || { status: "UNAVAILABLE" };
    body.sources.state = sourceRef(snaps.state);
  }
  if (snaps.counties) {
    body.package.counties = snaps.counties.data || { status: "UNAVAILABLE", counties: [] };
    body.sources.counties = sourceRef(snaps.counties);
  }
  if (snaps.sources) {
    body.package.sources = snaps.sources.data
      ? {
          ...snaps.sources.data,
          sources: (snaps.sources.data.sources || []).map((s) => ({ ...s, eligibility_verified: false })),
        }
      : { status: "UNAVAILABLE", sources: [] };
    body.sources.package_sources = sourceRef(snaps.sources);
  }
  if (snaps.coverage) {
    const row = (snaps.coverage.data?.states || []).find((s) => s.code === code) || null;
    body.package.coverage = row || { status: "UNAVAILABLE" };
    body.sources.coverage_scores = sourceRef(snaps.coverage);
  }
  if (!anyData) {
    body.status = "UNAVAILABLE";
    body.detail = "State package snapshots for " + code + " are not published yet";
    return { status: 503, body };
  }
  return { status: 200, body };
}

// ---- router ------------------------------------------------------------------
// Returns { status, body } for national routes, or null when the path
// is not one of ours (handler.mjs then continues with v2.3 routing).
// /api/... and /v1/... are aliases with identical payloads. Note the
// v2.3 per-state routes /v1/usa/{state}/overview|opportunities|sources
// are matched by handler.mjs before this router is consulted for
// those exact shapes; /api/usa/sources (no state segment) is new here.

export async function routeNational(pathname, params, { env = {}, fetcher = fetch } = {}) {
  const m = pathname.match(/^\/(?:api|v1)\/(.+)$/);
  if (!m) return null;
  const rest = m[1];
  if (rest === "lighthouse/assessments") return handleLighthouseAssessments({ env, fetcher, params });
  if (rest === "usa/research/ledger") return handleResearchLedger({ env, fetcher, params });
  if (rest === "usa/states") return handleUsaStates({ env, fetcher, params });
  if (rest === "usa/counties") return handleUsaCounties({ env, fetcher, params });
  if (rest === "usa/funding/search") return handleFundingSearch({ env, fetcher, params });
  if (rest === "usa/sources") return handleUsaSourcesNational({ env, fetcher, params });
  const pkg = rest.match(/^usa\/state\/([^/]+)\/package$/);
  if (pkg) {
    let state = pkg[1];
    try { state = decodeURIComponent(state); } catch { /* validation 404s it */ }
    return handleStatePackage({ state, env, fetcher, params });
  }
  return null;
}
