// Tri-State Grant Matrix public API — Worker source v2.
//
// Drop-in successor to cloudflare/src/index.mjs. Same routes, same D1
// schema, same read-only contract. Changes from v1:
//   * /v1/audits/latest is origin-separated (grant_links vs county_archives);
//     v1 mixed both origins under one mismatched last_run.
//   * Cron also imports the published Grants.gov discovery snapshot into
//     D1 opportunities, with date/relevance sanity filters, so
//     /v1/discover stops returning empty. Rows stay review_state
//     DISCOVERED — discovery is never eligibility verification.
//   * /version + richer /readyz (audit freshness, opportunity count,
//     warnings) so a deploy can be verified from outside.
//   * Honest metadata: connected is not verified. eligibility_verified
//     stays false everywhere.
//   * Structured JSON logs for cron imports and failures.
//
// No AI agent can publish awards, applicant eligibility, or private
// drafts through this API. It is anonymous and read-only.
//
// v2.2 adds the jurisdiction breakdown: GET /v1/jurisdictions serves the
// bundled site/data/jurisdictions.json (120 units: 9 counties, cities,
// towns, villages, townships; Kentucky cities + county only — Kentucky
// has no civil townships), and GET /v1/programs gains a
// jurisdiction_type applicant-type filter. A type match is a search
// filter, never an eligibility determination; unreviewed programs
// (applicant_types: null) are counted and reported, never guessed.
//
// i-CARE GODFirst Edition v2.3 adds connector architecture (src/connectors.mjs): anonymous
// read-only USA aggregation GET /v1/usa/{state}/overview|opportunities|
// sources (alias /api/usa/...) joining the national source-registry
// shards with the bundled catalog, plus the single non-GET route
// POST /v1/sync/{source_id} (admin-token gated, fails closed with
// 503 until SYNC_ADMIN_TOKEN is set) running the no-auth Grants.gov /
// OpenFEMA connectors into D1 source_evidence. Cron also refreshes
// those connectors behind a 6-hour stampede guard. All v2.2 routes
// and semantics are preserved unchanged.
//
// v2.4 adds national APIs (src/national.mjs), read-only aggregation
// over published Pages snapshots, no D1 required, /api/... with /v1/...
// aliases: GET /api/lighthouse/assessments (historical Lighthouse Test
// scorecards + unscored candidates), /api/usa/research/ledger
// (canonical source ledger + 52-state package matrix),
// /api/usa/states, /api/usa/counties?state_fips=18,
// /api/usa/funding/search, /api/usa/sources, and
// /api/usa/state/{state}/package. All v2.3 routes preserved.

import {
  handleSync,
  handleUsaOpportunities,
  handleUsaOverview,
  handleUsaSources,
  maybeRefreshConnectors,
} from "./connectors.mjs";
import { routeNational } from "./national.mjs";

export const SOURCE_VERSION = "2.4.0";

// Frontend + published snapshots live on Cloudflare Pages (free tier).
// The GitHub repo is private, so GitHub Pages no longer serves the site;
// Cloudflare Pages deploys site/ from the private repo on every push to
// main, including the daily monitor-workflow snapshot commits.
const SITE = "https://tri-state-grant-matrix.pages.dev/";
const ORIGIN = "https://tri-state-grant-matrix.pages.dev";
// Legacy GitHub Pages origin stays authorized during the transition so
// any cached copy of the old frontend keeps working.
const LEGACY_ORIGIN = "https://atphobia22.github.io";
const FIPS = ["18129", "18163", "18051", "18173", "17193", "17059", "17185", "21101", "21225"];
const ACCEPTED = new Set(["REACHABLE", "CHANGED", "BLOCKED", "MISSING", "UNAVAILABLE", "REDIRECT", "PARTIAL", "ACCESS_RESTRICTED", "NOT_FOUND"]);
const AUDIT_ORIGINS = new Set(["grant_links", "county_archives"]);
const MAX_SNAPSHOT_BYTES = 1024 * 1024;
const MIN_PROGRAMS = 101;
export const JURISDICTION_TYPES = ["county", "city", "town", "village", "township"];
export const APPLICANT_TYPES = [
  "county", "city", "town", "village", "township",
  "special_district", "nonprofit", "tribal", "state_agency",
  "individual", "business",
];

// Group one county's jurisdiction units by type. Every type key is
// present (possibly empty) so Kentucky / Wabash County, IL return an
// explicit townships: [] instead of a silently missing group.
export function groupJurisdictions(jurisdictions, countyFips, type = "") {
  const groups = { county: [], city: [], town: [], village: [], township: [] };
  for (const unit of jurisdictions?.jurisdictions || []) {
    if (unit.county_fips !== countyFips) continue;
    if (type && unit.type !== type) continue;
    if (groups[unit.type]) groups[unit.type].push(unit);
  }
  for (const t of JURISDICTION_TYPES) groups[t].sort((a, b) => a.name.localeCompare(b.name));
  return groups;
}

function log(event, fields = {}) {
  console.log(JSON.stringify({ event, source_version: SOURCE_VERSION, ...fields }));
}

function corsHeaders(request, env) {
  const headers = {
    "content-type": "application/json; charset=utf-8",
    "cache-control": "public, max-age=60",
    "x-content-type-options": "nosniff",
    "x-grant-matrix-source": SOURCE_VERSION,
  };
  const origin = request.headers.get("Origin");
  // PUBLIC_ORIGIN may be a comma-separated allowlist.
  const authorized = String(env.PUBLIC_ORIGIN || ORIGIN + "," + LEGACY_ORIGIN)
    .split(",").map((o) => o.trim()).filter(Boolean);
  if (origin && authorized.includes(origin)) {
    headers["access-control-allow-origin"] = origin;
    headers["access-control-allow-methods"] = "GET, HEAD, POST, OPTIONS";
    headers["access-control-allow-headers"] = "Content-Type, Authorization";
    headers["vary"] = "Origin";
  }
  return headers;
}

function response(request, env, data, status = 200) {
  return new Response(request.method === "HEAD" ? null : JSON.stringify(data), {
    status,
    headers: corsHeaders(request, env),
  });
}

function problem(request, env, status, detail) {
  return response(request, env, { detail, status }, status);
}

function safePage(params, max = 100) {
  const n = Number(params.get("limit") || 30);
  const offset = Number(params.get("offset") || 0);
  if (!Number.isInteger(n) || n < 1 || n > max || !Number.isInteger(offset) || offset < 0 || offset > 10000) return null;
  return { n, offset };
}

function safeFips(v) {
  return v === "" || FIPS.includes(v);
}

async function all(db, sql, params = []) {
  return (await db.prepare(sql).bind(...params).all()).results || [];
}

async function first(db, sql, params = []) {
  return await db.prepare(sql).bind(...params).first();
}

function details(row) {
  return JSON.parse(row.record_json);
}

function safeDecode(value) {
  try {
    return decodeURIComponent(value);
  } catch {
    return value; // malformed encoding: downstream validation 404s it
  }
}

function validQuery(value, max) {
  return typeof value === "string" && value.length <= max;
}

// ---- discovery snapshot filtering -------------------------------------
// The published snapshot is raw Grants.gov keyword search. Without a
// sanity filter it contains foreign-aid programs, research facilities,
// empty close dates, and close dates in 2076. This filter is a
// heuristic gate for display, never an eligibility determination.

const NON_US_MARKERS = /\b(Tunisia|Ukraine|Kenya|Nigeria|Pakistan|Bangladesh|Philippines|Indonesia|Vietnam|Cambodia|Nepal|Ethiopia|Mozambique|Zambia|Uganda|Tanzania|Ghana|Senegal|Mali|Haiti|Guatemala|Honduras|Colombia|Peru|Ecuador|Bolivia|Paraguay|Armenia|Azerbaijan|Moldova|Serbia|Kosovo|Bosnia|Albania|Montenegro|Kyrgyzstan|Tajikistan|Uzbekistan|Kazakhstan|Mongolia|Sri Lanka|Myanmar|Laos|Papua|Solomon|Vanuatu|Fiji|Samoa|Tonga)\b/i;

export function parseCloseDate(value) {
  if (typeof value !== "string") return null;
  const m = value.trim().match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/);
  if (!m) return null;
  const [, mm, dd, yyyy] = m;
  const date = new Date(Date.UTC(Number(yyyy), Number(mm) - 1, Number(dd)));
  if (Number.isNaN(date.getTime())) return null;
  return date.toISOString().slice(0, 10);
}

export function isUsableOpportunity(hit, now = new Date()) {
  if (!hit || !/^\d+$/.test(String(hit.id))) return false;
  if (typeof hit.title !== "string" || !hit.title.trim()) return false;
  if (NON_US_MARKERS.test(hit.title)) return false;
  const closes = parseCloseDate(hit.closeDate);
  if (!closes) return false;
  const closeMs = Date.parse(closes + "T00:00:00Z");
  const dayMs = 24 * 60 * 60 * 1000;
  if (closeMs < now.getTime() - dayMs) return false; // already closed
  if (closeMs > now.getTime() + 5 * 365 * dayMs) return false; // absurd horizon
  return true;
}

export function filterDiscoverySnapshot(snapshot, now = new Date()) {
  const byId = new Map();
  for (const [topic, saved] of Object.entries(snapshot || {})) {
    if (!Array.isArray(saved?.hits)) continue;
    for (const hit of saved.hits) {
      if (!isUsableOpportunity(hit, now)) continue;
      const id = String(hit.id);
      const existing = byId.get(id);
      if (existing) {
        existing.topics.push(topic);
        continue;
      }
      byId.set(id, {
        id: "grantsgov:" + id,
        title: hit.title.trim().slice(0, 500),
        agency: typeof hit.agency === "string" ? hit.agency.slice(0, 300) : null,
        closes_at: parseCloseDate(hit.closeDate),
        source_url: "https://www.grants.gov/search-results-detail/" + id,
        observed_at: typeof saved.checked === "string" ? saved.checked : now.toISOString(),
        topics: [topic],
      });
    }
  }
  return [...byId.values()].sort((a, b) => a.closes_at.localeCompare(b.closes_at));
}

// ---- audit snapshot import ---------------------------------------------

function isValidStamp(date) {
  return typeof date === "string" && date.length >= 19 && Number.isFinite(Date.parse(date));
}

function shaOrNull(value) {
  return typeof value === "string" && /^[0-9a-f]{64}$/i.test(value) ? value : null;
}

function trustedUrl(v) {
  try {
    return typeof v === "string" && new URL(v).protocol === "https:" && v.length <= 2000;
  } catch {
    return false;
  }
}

function mapAuditRows(origin, raw) {
  const changeUrls = new Set(
    (raw.changes || [])
      .filter((e) => e && typeof e === "object" && (e.type || "").includes("CHANGED"))
      .map((e) => (origin === "grant_links" ? e.url : e.source_id))
      .filter(Boolean),
  );
  const source = origin === "grant_links" ? raw.links : raw.sources;
  if (!source || typeof source !== "object" || Array.isArray(source)) throw Error("Invalid snapshot structure");
  const rows = [];
  for (const [key, value] of Object.entries(source).slice(0, 250)) {
    if (!value || !ACCEPTED.has(value.status)) continue;
    const url = origin === "grant_links" ? key : value.url;
    if (!trustedUrl(url) || !isValidStamp(value.checked_at)) continue;
    rows.push({
      origin,
      url,
      checked_at: value.checked_at,
      state: value.status,
      http_status: Number.isInteger(value.http_status) ? value.http_status : null,
      content_sha256: shaOrNull(origin === "grant_links" ? value.fingerprint : value.content_sha256),
      changed: changeUrls.has(key) ? 1 : 0,
      error: typeof value.error_type === "string" ? value.error_type.slice(0, 120) : null,
    });
  }
  return rows;
}

function siteBase(env) {
  const base = String(env?.PUBLIC_SITE_URL || SITE);
  return base.endsWith("/") ? base : base + "/";
}

async function fetchSnapshot(fetcher, path, env) {
  const res = await fetcher(siteBase(env) + "data/" + path, { headers: { Accept: "application/json" } });
  if (!res.ok) throw Error("Published snapshot unavailable: " + path);
  const length = Number(res.headers.get("content-length") || 0);
  if (length > MAX_SNAPSHOT_BYTES) throw Error("Published snapshot exceeds byte cap");
  const bytes = await res.arrayBuffer();
  if (bytes.byteLength > MAX_SNAPSHOT_BYTES) throw Error("Published snapshot exceeds byte cap");
  return JSON.parse(new TextDecoder().decode(bytes));
}

export async function importPublishedAudits(env, fetcher = fetch) {
  if (!env.GRANTS_DB) throw Error("D1 binding not configured");
  let successful = 0, failed = 0, observed = 0;
  for (const entry of [
    { origin: "grant_links", path: "audit.json" },
    { origin: "county_archives", path: "public-records-audit.json" },
  ]) {
    try {
      const data = await fetchSnapshot(fetcher, entry.path, env);
      if (!isValidStamp(data.last_run)) throw Error("Published audit has no dated run");
      const rows = mapAuditRows(entry.origin, data);
      if (!rows.length) throw Error("Empty published source observations");
      const d = env.GRANTS_DB;
      await d
        .prepare("INSERT OR IGNORE INTO audit_runs(origin,observed_at,source_url,entries) VALUES(?,?,?,?)")
        .bind(entry.origin, data.last_run, siteBase(env) + "data/" + entry.path, rows.length)
        .run();
      for (let i = 0; i < rows.length; i += 20) {
        await d.batch(
          rows.slice(i, i + 20).map((x) =>
            d
              .prepare(
                "INSERT OR IGNORE INTO source_checks(origin,url,checked_at,state,http_status,content_sha256,changed,error) VALUES(?,?,?,?,?,?,?,?)",
              )
              .bind(x.origin, x.url, x.checked_at, x.state, x.http_status, x.content_sha256, x.changed, x.error),
          ),
        );
      }
      observed += rows.length;
      successful++;
      log("audit_import_ok", { origin: entry.origin, rows: rows.length, observed_at: data.last_run });
    } catch (err) {
      failed++;
      console.error(JSON.stringify({ event: "audit_import_failed", origin: entry.origin, error: err?.name || "Error" }));
    }
  }
  return { successful, failed, observed };
}

export async function importDiscoverySnapshot(env, fetcher = fetch, now = new Date()) {
  if (!env.GRANTS_DB) throw Error("D1 binding not configured");
  const snapshot = await fetchSnapshot(fetcher, "discovery.json", env);
  const rows = filterDiscoverySnapshot(snapshot, now);
  if (!rows.length) throw Error("Discovery snapshot produced no usable opportunities");
  const d = env.GRANTS_DB;
  for (let i = 0; i < rows.length; i += 20) {
    await d.batch(
      rows.slice(i, i + 20).map((x) =>
        d
          .prepare(
            "INSERT INTO opportunities(id,title,agency,status,source_url,closes_at,raw_json,observed_at,review_state) " +
              "VALUES(?,?,?,?,?,?,?,?, 'DISCOVERED') " +
              "ON CONFLICT(id) DO UPDATE SET title=excluded.title,agency=excluded.agency," +
              "source_url=excluded.source_url,closes_at=excluded.closes_at,raw_json=excluded.raw_json," +
              "observed_at=excluded.observed_at " +
              "WHERE opportunities.review_state='DISCOVERED'",
          )
          .bind(
            x.id,
            x.title,
            x.agency,
            "posted",
            x.source_url,
            x.closes_at,
            JSON.stringify({ topics: x.topics, snapshot: "discovery.json" }),
            x.observed_at,
          ),
      ),
    );
  }
  // Prune stale unreviewed discoveries only after a successful import.
  const cutoff = new Date(now.getTime() - 21 * 24 * 60 * 60 * 1000).toISOString();
  await d
    .prepare("DELETE FROM opportunities WHERE review_state='DISCOVERED' AND observed_at < ?")
    .bind(cutoff)
    .run();
  log("discovery_import_ok", { rows: rows.length });
  return { imported: rows.length };
}

// Refresh-on-use: every page visit checks freshness. If the imported
// discovery/audit data is older than REFRESH_AFTER_MS, a background
// re-import of the published snapshots starts via ctx.waitUntil and
// the current data is served immediately (stale-while-revalidate), so
// visitors never wait on upstream fetches. No credential is involved:
// the snapshots are public files on the Cloudflare Pages site, and the
// GitHub monitor workflows (not this Worker) refresh those files by
// committing to the private repo, which Pages then redeploys.
// A per-isolate attempt guard stops visitor stampedes.
export const REFRESH_AFTER_MS = 6 * 60 * 60 * 1000;
const REFRESH_ATTEMPT_GUARD_MS = 15 * 60 * 1000;
let lastRefreshAttemptMs = 0;

function stampMs(value) {
  if (typeof value !== "string" || !value) return null;
  const ms = Date.parse(value.includes("T") ? value : value.replace(" ", "T") + "Z");
  return Number.isFinite(ms) ? ms : null;
}

export async function maybeRefreshOnUse(env, ctx, fetcher = fetch, now = new Date()) {
  const db = env.GRANTS_DB;
  const opp = await first(db, "SELECT max(observed_at) AS latest FROM opportunities");
  const audit = await first(db, "SELECT max(imported_at) AS latest FROM audit_runs");
  const latestMs = Math.max(stampMs(opp?.latest) || 0, stampMs(audit?.latest) || 0);
  const stale = !latestMs || now.getTime() - latestMs > REFRESH_AFTER_MS;
  let refresh_triggered = false;
  if (stale && ctx?.waitUntil && now.getTime() - lastRefreshAttemptMs > REFRESH_ATTEMPT_GUARD_MS) {
    lastRefreshAttemptMs = now.getTime();
    refresh_triggered = true;
    ctx.waitUntil(
      runScheduledImports(env, fetcher).catch((err) =>
        console.error(JSON.stringify({ event: "refresh_on_use_failed", error: err?.name || "Error" })),
      ),
    );
    log("refresh_on_use_triggered", { latest_import: latestMs ? new Date(latestMs).toISOString() : null });
  }
  return {
    stale,
    refresh_triggered,
    latest_import: latestMs ? new Date(latestMs).toISOString() : null,
    checked_at: now.toISOString(),
  };
}

export async function runScheduledImports(env, fetcher = fetch) {
  const audits = await importPublishedAudits(env, fetcher);
  let discovery = { imported: 0 };
  try {
    discovery = await importDiscoverySnapshot(env, fetcher);
  } catch (err) {
    console.error(JSON.stringify({ event: "discovery_import_failed", error: err?.name || "Error" }));
  }
  return { audits, discovery };
}

// ---- HTTP handler --------------------------------------------------------

export function createHandler({ catalog, archive, jurisdictions = null, fetcher = fetch }) {
  async function handle(request, env, ctx) {
    const path = new URL(request.url);
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: corsHeaders(request, env) });
    // v2.3: the only non-GET route. Admin-token gated inside
    // handleSync (503 UNAVAILABLE until SYNC_ADMIN_TOKEN is set,
    // 401 without a matching Bearer token). Every other non-GET/HEAD
    // request keeps the v2.2 read-only 405.
    const syncMatch = path.pathname.match(/^\/v1\/sync\/([^/]+)$/);
    if (syncMatch) {
      if (request.method !== "POST") return problem(request, env, 405, "Sync requires POST");
      const sync = await handleSync({
        sourceId: safeDecode(syncMatch[1]),
        request,
        env,
        fetcher,
      });
      return response(request, env, sync.body, sync.status);
    }
    if (!["GET", "HEAD"].includes(request.method)) return problem(request, env, 405, "Read-only public API");
    // v2.3 USA aggregation: registry shards (Pages) + bundled
    // catalog, no D1 required, fail-open per shard. /api/usa/... is
    // an alias of /v1/usa/... with identical payloads.
    const usaMatch = path.pathname.match(/^\/(?:v1|api)\/usa\/([^/]+)\/(overview|opportunities|sources)$/);
    if (usaMatch) {
      const args = {
        state: safeDecode(usaMatch[1]),
        env,
        fetcher,
        catalog,
        params: path.searchParams,
      };
      const usa =
        usaMatch[2] === "overview"
          ? await handleUsaOverview(args)
          : usaMatch[2] === "opportunities"
            ? await handleUsaOpportunities(args)
            : await handleUsaSources(args);
      return response(request, env, usa.body, usa.status);
    }
    // v2.4 national APIs: published-snapshot aggregation, no D1
    // required. Matched after the v2.3 per-state USA routes above so
    // /v1/usa/{state}/sources keeps its v2.3 meaning; /api/usa/sources
    // (no state segment) is the new national sources route.
    const national = await routeNational(path.pathname, path.searchParams, { env, fetcher });
    if (national) return response(request, env, national.body, national.status);
    if (!env.GRANTS_DB) return problem(request, env, 503, "D1 database binding not configured");
    const db = env.GRANTS_DB;
    try {
      const pathname = path.pathname;
      // Page-use freshness check on the routes the Grant Matrix page
      // calls. Serves current data now; re-imports in background if stale.
      let freshness = null;
      if (["/v1/catalog", "/v1/discover", "/v1/opportunities", "/v1/audits/latest"].includes(pathname)) {
        freshness = await maybeRefreshOnUse(env, ctx, fetcher).catch(() => null);
      }

      if (pathname === "/healthz") {
        return response(request, env, {
          status: "alive",
          service: "tristate-grants-cloudflare",
          source_version: SOURCE_VERSION,
        });
      }

      if (pathname === "/version") {
        return response(request, env, {
          service: "tri-state-grants-api",
          source_version: SOURCE_VERSION,
          catalog_as_of: catalog.as_of,
          catalog_schema: catalog.schema,
          eligibility_verified: false,
          note: "Connected is not verified. The awarding agency notice controls.",
        });
      }

      if (pathname === "/readyz") {
        const c = await first(db, "SELECT count(*) AS n FROM counties");
        const p = await first(db, "SELECT count(*) AS n FROM programs");
        const a = await first(db, "SELECT max(imported_at) AS last_import FROM audit_runs");
        const o = await first(db, "SELECT count(*) AS n FROM opportunities");
        const ready = c?.n === 9 && p?.n >= MIN_PROGRAMS;
        const jurisdictionCount = jurisdictions?.jurisdictions?.length || 0;
        const warnings = [];
        if (!jurisdictionCount) warnings.push("jurisdictions data not bundled");
        if (!a?.last_import) warnings.push("no audit import recorded");
        else if (Date.now() - Date.parse(a.last_import.replace(" ", "T") + "Z") > 48 * 60 * 60 * 1000)
          warnings.push("audit import older than 48 hours");
        if (!o?.n) warnings.push("opportunities table empty; discovery uses static snapshot");
        return response(
          request,
          env,
          {
            status: ready ? "ready" : "unseeded",
            counties: c?.n || 0,
            programs: p?.n || 0,
            jurisdictions: jurisdictionCount,
            jurisdictions_as_of: jurisdictions?.as_of || null,
            opportunities: o?.n || 0,
            last_audit_import: a?.last_import || null,
            catalog_as_of: catalog.as_of,
            source_version: SOURCE_VERSION,
            warnings,
          },
          ready ? 200 : 503,
        );
      }

      if (pathname === "/v1/counties") {
        const c = await all(db, "SELECT fips,name,state,communities FROM counties ORDER BY fips");
        return response(request, env, { counties: c, eligibility_verified: false });
      }

      if (pathname === "/v1/jurisdictions") {
        if (!jurisdictions?.jurisdictions?.length)
          return problem(request, env, 503, "Jurisdictions data not bundled in this deployment");
        const fips = path.searchParams.get("county") || "";
        const type = path.searchParams.get("type") || "";
        if (type && !JURISDICTION_TYPES.includes(type))
          return problem(request, env, 400, "Invalid jurisdiction type");
        const honesty = {
          eligibility_verified: false,
          jurisdiction_match_is_eligibility_decision: false,
          note: "Programs that accept this type of applicant. A type match is not eligibility — verify eligibility in the NOFO.",
        };
        if (!fips) {
          return response(request, env, {
            schema: jurisdictions.schema,
            as_of: jurisdictions.as_of,
            total: jurisdictions.jurisdictions.length,
            counties: jurisdictions.counties,
            ...honesty,
          });
        }
        if (!safeFips(fips)) return problem(request, env, 404, "County outside nine-county coverage");
        const meta = (jurisdictions.counties || []).find((c) => c.county_fips === fips);
        if (!meta) return problem(request, env, 404, "Unknown county");
        const groups = groupJurisdictions(jurisdictions, fips, type);
        return response(request, env, {
          schema: jurisdictions.schema,
          as_of: jurisdictions.as_of,
          county: meta,
          county_government: groups.county,
          cities: groups.city,
          towns: groups.town,
          villages: groups.village,
          townships: groups.township,
          total: JURISDICTION_TYPES.reduce((n, t) => n + groups[t].length, 0),
          ...honesty,
        });
      }

      if (pathname === "/v1/catalog") {
        const c = await all(db, "SELECT fips,name,state,communities FROM counties ORDER BY fips");
        const p = await all(db, "SELECT record_json FROM programs ORDER BY id");
        if (c.length !== 9 || p.length < MIN_PROGRAMS) return problem(request, env, 503, "D1 catalog has not been seeded");
        return response(request, env, {
          schema: catalog.schema,
          as_of: catalog.as_of,
          counties: c,
          programs: p.map(details),
          resources: catalog.resources,
          readme: catalog.readme,
          metadata: {
            backend: "cloudflare-d1",
            source_version: SOURCE_VERSION,
            retrieved_at: new Date().toISOString(),
            eligibility_verified: false,
            note: "Seeded copy of the source-controlled catalog. Connected is not verified.",
          },
        });
      }

      if (pathname === "/v1/programs") {
        const page = safePage(path.searchParams);
        if (!page) return problem(request, env, 400, "Invalid pagination");
        const fips = path.searchParams.get("county") || "";
        const scope = path.searchParams.get("scope") || "";
        const sector = path.searchParams.get("sector") || "";
        const q = (path.searchParams.get("q") || "").trim();
        const jurisdictionType = path.searchParams.get("jurisdiction_type") || "";
        if (!safeFips(fips)) return problem(request, env, 404, "County outside nine-county coverage");
        if (scope && !["FED", "IN", "IL", "KY"].includes(scope)) return problem(request, env, 400, "Invalid scope");
        if (jurisdictionType && !APPLICANT_TYPES.includes(jurisdictionType))
          return problem(request, env, 400, "Invalid jurisdiction_type");
        if (!validQuery(sector, 100) || !validQuery(q, 140)) return problem(request, env, 400, "Search too long");
        const clauses = [], args = [];
        if (scope) { clauses.push("scope=?"); args.push(scope); }
        if (sector) { clauses.push("sector=?"); args.push(sector); }
        if (fips) {
          const county = await first(db, "SELECT state FROM counties WHERE fips=?", [fips]);
          if (!county) return problem(request, env, 404, "Unknown county");
          clauses.push("(scope='FED' OR scope=?)");
          args.push(county.state);
        }
        if (q) {
          clauses.push("(instr(lower(name),lower(?))>0 OR instr(lower(sector),lower(?))>0 OR instr(lower(status),lower(?))>0)");
          args.push(q, q, q);
        }
        // Applicant-type filter over the seeded record_json. Programs
        // with applicant_types: null (not yet reviewed) never match a
        // type filter and are never guessed; their count within the
        // same scope/county/sector/search is reported alongside so a
        // short match list is not mistaken for "nothing exists".
        let unreviewed = null;
        if (jurisdictionType) {
          const baseWhere = clauses.length ? " WHERE " + clauses.join(" AND ") : "";
          const unreviewedRow = await first(
            db,
            "SELECT count(*) AS n FROM programs" + baseWhere +
              (baseWhere ? " AND" : " WHERE") +
              " json_extract(record_json,'$.applicant_types') IS NULL",
            args,
          );
          unreviewed = unreviewedRow?.n ?? null;
          clauses.push(
            "EXISTS (SELECT 1 FROM json_each(record_json,'$.applicant_types') WHERE value=?)",
          );
          args.push(jurisdictionType);
        }
        const where = clauses.length ? " WHERE " + clauses.join(" AND ") : "";
        const count = await first(db, "SELECT count(*) AS n FROM programs" + where, args);
        const rows = await all(
          db,
          "SELECT record_json FROM programs" + where + " ORDER BY name LIMIT ? OFFSET ?",
          args.concat([page.n, page.offset]),
        );
        return response(request, env, {
          total: count.n,
          items: rows.map(details),
          county_filter_is_eligibility_decision: false,
          eligibility_verified: false,
          jurisdiction_match_is_eligibility_decision: false,
          ...(jurisdictionType
            ? {
                jurisdiction_type: jurisdictionType,
                applicant_types_unreviewed_in_scope: unreviewed,
                note: "Programs that accept this type of applicant. A type match is not eligibility — verify eligibility in the NOFO.",
              }
            : {}),
        });
      }

      if (pathname.startsWith("/v1/programs/")) {
        const id = decodeURIComponent(pathname.slice("/v1/programs/".length));
        if (!/^[A-Za-z0-9._-]{1,120}$/.test(id)) return problem(request, env, 400, "Invalid program ID");
        const p = await first(db, "SELECT record_json,updated_at FROM programs WHERE id=?", [id]);
        if (!p) return problem(request, env, 404, "Program not found");
        const program = details(p);
        const checks = await all(
          db,
          "SELECT url,checked_at,http_status,state,content_sha256 FROM source_checks WHERE url=? OR url=? ORDER BY checked_at DESC LIMIT 12",
          [program.official, program.documents],
        );
        return response(request, env, { program, last_imported_at: p.updated_at, source_checks: checks, eligible: null });
      }

      if (pathname === "/v1/records") {
        const fips = path.searchParams.get("fips") || "";
        if (!safeFips(fips)) return problem(request, env, 404, "County outside nine-county coverage");
        const sql = "SELECT county_fips,source_id,title,source_url,authority,record_json FROM county_sources";
        const rows = await all(db, sql + (fips ? " WHERE county_fips=?" : "") + " ORDER BY county_fips,source_id", fips ? [fips] : []);
        return response(request, env, {
          records: rows.map((row) => ({ ...row, record: JSON.parse(row.record_json), record_json: undefined })),
          nine_counties_only: true,
          registry_as_of: archive?.as_of || null,
        });
      }

      if (pathname === "/v1/opportunities" || pathname === "/v1/discover") {
        const page = safePage(path.searchParams, 200);
        if (!page) return problem(request, env, 400, "Invalid pagination");
        const q = (path.searchParams.get("q") || "").trim();
        if (!validQuery(q, 120)) return problem(request, env, 400, "Search too long");
        const where = q ? " WHERE instr(lower(title),lower(?))>0 OR instr(lower(agency),lower(?))>0" : "";
        const args = q ? [q, q] : [];
        const rows = await all(
          db,
          "SELECT id,title,agency,status,closes_at,source_url,observed_at,review_state FROM opportunities" +
            where +
            " ORDER BY closes_at ASC,observed_at DESC,id LIMIT ? OFFSET ?",
          args.concat([page.n, page.offset]),
        );
        // Frontend contract: id grantsgov:<digits>, source_url grants.gov detail.
        const items = rows.map((r) => ({ ...r, last_seen_at: r.observed_at }));
        if (pathname === "/v1/discover")
          return response(request, env, {
            items,
            source: "Grants.gov published discovery snapshot, sanity-filtered",
            cache_only: true,
            eligibility_verified: false,
            freshness,
          });
        return response(request, env, {
          items,
          source: "Grants.gov published discovery snapshot, sanity-filtered",
          review_notice: "Unverified applicant eligibility",
        });
      }

      if (pathname === "/v1/audits/latest") {
        const limit = safePage(path.searchParams, 250);
        if (!limit) return problem(request, env, 400, "Invalid audit limit");
        const origin = path.searchParams.get("origin") || "grant_links";
        if (!AUDIT_ORIGINS.has(origin)) return problem(request, env, 400, "Invalid audit origin");
        const run = await first(
          db,
          "SELECT * FROM audit_runs WHERE origin=? ORDER BY observed_at DESC,id DESC LIMIT 1",
          [origin],
        );
        const rows = await all(
          db,
          "SELECT url,checked_at,http_status,state,content_sha256,changed,error FROM source_checks WHERE origin=? ORDER BY checked_at DESC,id DESC LIMIT ?",
          [origin, limit.n],
        );
        return response(request, env, {
          origin,
          last_run: run ? { ...run, completed_at: run.observed_at } : null,
          checks: rows,
          notice: "Source index HTTP observations are not eligibility or meeting-action verification",
        });
      }

      if (pathname.startsWith("/v1/evidence/")) {
        const id = pathname.slice("/v1/evidence/".length);
        if (!/^[A-Za-z0-9._-]{1,120}$/.test(id)) return problem(request, env, 400, "Invalid program ID");
        const rows = await all(
          db,
          "SELECT field_name,value_json,verbatim_quote,page_locator,review_state,source_url,source_sha256,model_name,created_at FROM evidence_claims WHERE program_id=? ORDER BY created_at DESC LIMIT 100",
          [id],
        );
        return response(request, env, {
          items: rows.map((row) => ({ ...row, extracted_value: JSON.parse(row.value_json), value_json: undefined })),
          notice: "Candidate quotes never establish legal grant eligibility",
        });
      }

      return problem(request, env, 404, "Not found");
    } catch (err) {
      // Do not expose database errors, credentials, or SQL to anonymous callers.
      console.error(JSON.stringify({ event: "worker_failed", path: pathname, error: err?.name || "Error" }));
      return problem(request, env, 503, "Public grant database is temporarily unavailable");
    }
  }

  return {
    fetch(request, env, ctx) {
      return handle(request, env, ctx);
    },
    scheduled(_controller, env, ctx) {
      // Existing snapshot imports, plus the v2.3 no-auth connector
      // refresh (Grants.gov / OpenFEMA -> source_evidence) behind its
      // own 6-hour stampede guard. allSettled: one failing leg never
      // blocks the other, and failures are logged, never silent.
      ctx.waitUntil(
        Promise.allSettled([
          runScheduledImports(env),
          maybeRefreshConnectors(env, ctx, fetcher, { inline: true }),
        ]).then((results) => {
          for (const r of results) {
            if (r.status === "rejected")
              console.error(JSON.stringify({ event: "scheduled_leg_failed", error: r.reason?.name || "Error" }));
          }
        }),
      );
    },
    handle,
  };
}
