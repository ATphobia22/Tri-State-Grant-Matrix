// Connector architecture tests (v2.4.0) — node:test, no network.
// Run from the repo root:  node --test cloudflare/tests/connectors.test.mjs
// Imports resolve inside the staged tree (../src/...), so no temp
// copy is needed: handler.mjs imports only ./connectors.mjs, and
// neither module imports the bundled catalog (it is injected).

import assert from "node:assert/strict";
import test from "node:test";

import {
  STATE_FIPS,
  _resetConnectorRefreshGuardForTests,
  fetchGrantsGov,
  fetchOpenFema,
  handleSync,
  handleUsaOpportunities,
  handleUsaOverview,
  handleUsaSources,
  makeEvidence,
  maybeRefreshConnectors,
  normalizeGrantsGovHit,
  normalizeOpenFemaRecord,
  normalizeState,
} from "../src/connectors.mjs";
import { SOURCE_VERSION, createHandler } from "../src/handler.mjs";

// ---- fixtures (shapes copied from the live catalog + registry shards) ----

const catalog = {
  schema: "tristate.grants.v2",
  as_of: "2026-12-19",
  counties: [{ fips: "18129", name: "Posey", state: "IN", communities: "Mount Vernon" }],
  programs: [
    {
      id: "IN-OCRA-CDBG-2026-R2", name: "Indiana OCRA CDBG", scope: "IN",
      sector: "Water & utilities", official: "https://www.in.gov/ocra/",
      documents: "https://www.in.gov/ocra/doc.pdf", deadline: "2026-12-13",
      status: "Closed", funding_type: "Grant", applicants: "IN counties/cities/towns",
      applicant_types: ["county", "city", "town"], reviewed: "2026-12-19", notes: "Round 2.",
    },
    {
      id: "EPA-BF-2027-ASSESS", name: "EPA Brownfields Assessment", scope: "FED",
      sector: "Economic development", official: "https://www.epa.gov/brownfields",
      documents: "https://www.epa.gov/brownfields", deadline: "2027-01-21",
      status: "Open — federal deadline", funding_type: "Grant",
      applicants: "Local governments", applicant_types: ["county", "city"],
      reviewed: "2026-12-19", notes: "FY2027 ARC.",
    },
    {
      id: "KY-EXAMPLE", name: "Kentucky Example", scope: "KY",
      sector: "Transportation", official: "https://transportation.ky.gov/",
      documents: null, deadline: null, status: "Program pathway",
      funding_type: "Grant", applicants: "KY counties", applicant_types: null,
      reviewed: null, notes: null,
    },
  ],
  resources: [],
  readme: "",
};

const inShard = {
  state: "IN", state_fips: "18", as_of: "2026-12-25", schema: "tristate.sources.v1",
  honesty: "Listed/connected only; not proof of verified facilities, coverage, or eligibility.",
  entries: [
    {
      id: "us-in-grants-spoc", state: "IN", state_fips: "18", category: "grants_spoc",
      name: null, url: null, domain: null, official: false,
      discovered_via: "OMB/HHS EO 12372 SPOC list", verified_live_date: null,
      verification_level: "unavailable", notes: "No SPOC URL asserted.",
    },
    {
      id: "us-in-emergency-management", state: "IN", state_fips: "18",
      category: "emergency_management", name: "Indiana DHS",
      url: "https://www.in.gov/dhs/", domain: "in.gov", official: true,
      discovered_via: "browser.search", verified_live_date: "2026-12-25",
      verification_level: "connected", notes: "Mitigation grants.",
    },
    {
      id: "us-in-transportation", state: "IN", state_fips: "18",
      category: "transportation", name: "INDOT", url: "https://www.in.gov/indot/",
      domain: "in.gov", official: true, discovered_via: "browser.search",
      verified_live_date: null, verification_level: "listed", notes: "Local programs.",
    },
  ],
};

const federalShard = {
  state: "US", state_fips: "00", as_of: "2026-12-25", schema: "tristate.sources.v1",
  honesty: inShard.honesty,
  entries: [
    {
      id: "us-fed-grants-gov-search", state: "US", state_fips: "00",
      category: "grants_spoc", name: "Grants.gov — Search Grants",
      url: "https://www.grants.gov/", domain: "grants.gov", official: true,
      discovered_via: "browser.open", verified_live_date: "2026-12-25",
      verification_level: "connected", notes: "Central federal doorway.",
    },
  ],
};

const grantsGovPayload = {
  errorcode: 0, msg: "success",
  data: {
    hitCount: 2,
    oppHits: [
      {
        id: "123456", number: "EPA-2027-01", title: "Brownfields Assessment",
        agencyCode: "EPA", agency: "Environmental Protection Agency",
        openDate: "11/01/2026", closeDate: "01/21/2027",
        oppStatus: "posted", docType: "synopsis", cfdaList: ["66.818"],
      },
      { id: "not-a-number", title: "Broken hit is dropped" },
    ],
  },
};

const openFemaPayload = {
  metadata: { count: 1 },
  DisasterDeclarationsSummaries: [
    {
      disasterNumber: 4700, declarationTitle: "SEVERE STORMS AND FLOODING",
      state: "IN", designatedArea: "Posey (County)", incidentType: "Flood",
      declarationType: "DR", declarationDate: "2026-12-01T00:00:00.000Z",
      incidentBeginDate: "2026-11-20T00:00:00.000Z",
      incidentEndDate: "2026-11-22T00:00:00.000Z",
      fipsStateCode: "18", fipsCountyCode: "129",
      ihProgramDeclared: false, iaProgramDeclared: true,
      paProgramDeclared: true, hmProgramDeclared: true,
    },
  ],
};

function jsonResponse(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status, headers: { "content-type": "application/json" },
  });
}

// Stub fetcher routing by URL; records calls for assertions.
function stubFetcher(calls = []) {
  return async (url, init = {}) => {
    calls.push({ url: String(url), init });
    const u = String(url);
    if (u.endsWith("data/national/sources/18.json")) return jsonResponse(inShard);
    if (u.endsWith("data/national/sources/federal.json")) return jsonResponse(federalShard);
    if (u === "https://api.grants.gov/v1/api/search2") return jsonResponse(grantsGovPayload);
    if (u.startsWith("https://www.fema.gov/api/open/v2/")) return jsonResponse(openFemaPayload);
    return jsonResponse({ detail: "not found" }, 404);
  };
}

// Minimal D1 stub: captures batch statements, answers freshness query.
function stubD1({ latest = null, failWrite = false } = {}) {
  const written = [];
  return {
    written,
    prepare(sql) {
      return {
        bind(...args) {
          return {
            sql, args,
            async first() { return { latest }; },
            async run() {
              if (failWrite) throw Error("no such table: source_evidence");
              written.push(args);
              return { success: true };
            },
          };
        },
      };
    },
    async batch(statements) {
      if (failWrite) throw Error("no such table: source_evidence");
      for (const s of statements) written.push(s.args);
      return statements.map(() => ({ success: true }));
    },
  };
}

const env = { PUBLIC_SITE_URL: "https://tri-state-grant-matrix.pages.dev/" };

// ---- state map / normalizers ---------------------------------------------

test("STATE_FIPS covers 52 jurisdictions incl. DC and PR", () => {
  assert.equal(Object.keys(STATE_FIPS).length, 52);
  assert.equal(STATE_FIPS.IN, "18");
  assert.equal(STATE_FIPS.DC, "11");
  assert.equal(STATE_FIPS.PR, "72");
  assert.equal(normalizeState("in"), "IN");
  assert.equal(normalizeState("18"), "IN");
  assert.equal(normalizeState("72"), "PR");
  assert.equal(normalizeState("XX"), null);
  assert.equal(normalizeState(""), null);
});

test("makeEvidence is deterministic per day and never eligibility-verified", () => {
  const args = {
    source_id: "grants_gov", jurisdiction_code: "IN",
    source_url: "https://www.grants.gov/search-results-detail/123456",
    verified_at: "2026-12-25T10:00:00.000Z", notes: "hit",
    evidence_label: "OBSERVED", payload: { id: "grantsgov:123456" },
  };
  const a = makeEvidence(args);
  const b = makeEvidence({ ...args, verified_at: "2026-12-25T23:59:59.000Z" });
  assert.equal(a.id, b.id); // same day upserts
  assert.equal(a.eligibility_verified, false);
  assert.equal(JSON.parse(a.payload_json).id, "grantsgov:123456");
  assert.equal(makeEvidence({ source_id: "x", evidence_label: "BOGUS" }).evidence_label, "UNAVAILABLE");
  assert.throws(() => makeEvidence({}), /source_id/);
});

test("normalizeGrantsGovHit maps search2 fields and drops broken hits", () => {
  const item = normalizeGrantsGovHit(grantsGovPayload.data.oppHits[0], "2026-12-25T00:00:00.000Z");
  assert.equal(item.id, "grantsgov:123456");
  assert.equal(item.closes_at, "2027-01-21");
  assert.equal(item.opens_at, "2026-11-01");
  assert.equal(item.source_url, "https://www.grants.gov/search-results-detail/123456");
  assert.equal(item.eligibility_verified, false);
  assert.equal(item.review_state, "DISCOVERED");
  assert.equal(normalizeGrantsGovHit({ id: "abc", title: "x" }), null);
  assert.equal(normalizeGrantsGovHit(null), null);
});

test("normalizeOpenFemaRecord maps declaration fields", () => {
  const item = normalizeOpenFemaRecord(openFemaPayload.DisasterDeclarationsSummaries[0]);
  assert.equal(item.disaster_number, "4700");
  assert.equal(item.state, "IN");
  assert.deepEqual(item.programs_declared, ["IA", "PA", "HM"]);
  assert.equal(item.eligibility_verified, false);
  assert.equal(normalizeOpenFemaRecord({}), null);
});

// ---- connector fetches -----------------------------------------------------

test("fetchGrantsGov POSTs search2 without auth and normalizes", async () => {
  const calls = [];
  const result = await fetchGrantsGov(stubFetcher(calls), { keyword: "flood", limit: 10 });
  assert.equal(calls.length, 1);
  assert.equal(calls[0].init.method, "POST");
  assert.equal(calls[0].init.headers.Authorization, undefined);
  const body = JSON.parse(calls[0].init.body);
  assert.equal(body.keyword, "flood");
  assert.equal(body.rows, 10);
  assert.equal(body.oppStatuses, "posted|forecasted");
  assert.equal(result.fetched, 2);
  assert.equal(result.items.length, 1); // broken hit dropped
  assert.equal(result.hit_count, 2);
});

test("fetchOpenFema builds a state-filtered OpenFEMA query", async () => {
  const calls = [];
  const result = await fetchOpenFema(stubFetcher(calls), { state: "IN", limit: 5 });
  const url = new URL(calls[0].url);
  assert.equal(url.pathname, "/api/open/v2/DisasterDeclarationsSummaries");
  assert.equal(url.searchParams.get("$filter"), "state eq 'IN'");
  assert.equal(url.searchParams.get("$top"), "5");
  assert.equal(result.items.length, 1);
  assert.equal(result.items[0].state, "IN");
  // Non-allowlisted dataset falls back to the default, never arbitrary paths.
  const calls2 = [];
  await fetchOpenFema(stubFetcher(calls2), { dataset: "../../etc" });
  assert.match(calls2[0].url, /DisasterDeclarationsSummaries/);
});

// ---- USA aggregation --------------------------------------------------------

test("handleUsaOverview aggregates shard + federal + catalog with provenance", async () => {
  const { status, body } = await handleUsaOverview({ state: "IN", env, fetcher: stubFetcher(), catalog });
  assert.equal(status, 200);
  assert.equal(body.state, "IN");
  assert.equal(body.state_fips, "18");
  assert.equal(body.last_checked, "2026-12-25"); // registry as_of
  assert.equal(body.catalog_as_of, "2026-12-19");
  assert.equal(body.eligibility_verified, false);
  assert.equal(body.counts.state_sources, 3);
  assert.equal(body.counts.federal_sources, 1);
  assert.equal(body.counts.catalog_programs, 2); // IN + FED, KY excluded
  assert.equal(body.counts.catalog_state_programs, 1);
  assert.equal(body.counts.catalog_state_programs_status, "OBSERVED");
  assert.deepEqual(body.unavailable_categories, ["grants_spoc"]);
  assert.equal(body.next_deadlines[0].id, "IN-OCRA-CDBG-2026-R2");
});

test("handleUsaOverview for a non-curated state reports UNAVAILABLE, not zero", async () => {
  // GA shard (13.json) is not stubbed -> 404 shard -> fail-open UNAVAILABLE.
  const { status, body } = await handleUsaOverview({ state: "GA", env, fetcher: stubFetcher(), catalog });
  assert.equal(status, 200);
  assert.equal(body.sources.state_shard.status, "UNAVAILABLE");
  assert.equal(body.counts.catalog_state_programs, null);
  assert.equal(body.counts.catalog_state_programs_status, "UNAVAILABLE");
  assert.equal(body.counts.catalog_federal_programs, 1);
  assert.equal(body.eligibility_verified, false);
});

test("handleUsaOpportunities filters by scope and keeps eligibility false", async () => {
  const all = await handleUsaOpportunities({ state: "18", env, fetcher: stubFetcher(), catalog });
  assert.equal(all.body.total, 2);
  assert.ok(all.body.items.every((p) => p.eligibility_verified === false));
  assert.ok(all.body.source_entry_points.length >= 2); // state EM + federal SPOC
  const fed = await handleUsaOpportunities({
    state: "IN", env, fetcher: stubFetcher(), catalog,
    params: new URLSearchParams("scope=FED"),
  });
  assert.equal(fed.body.total, 1);
  assert.equal(fed.body.items[0].scope, "FED");
});

test("handleUsaSources labels listed DERIVED / connected OBSERVED / unavailable UNAVAILABLE", async () => {
  const { body } = await handleUsaSources({ state: "IN", env, fetcher: stubFetcher(), catalog });
  const byId = Object.fromEntries(body.state_sources.map((e) => [e.id, e]));
  assert.equal(byId["us-in-emergency-management"].evidence_label, "OBSERVED");
  assert.equal(byId["us-in-transportation"].evidence_label, "DERIVED");
  assert.equal(byId["us-in-grants-spoc"].evidence_label, "UNAVAILABLE");
  assert.equal(byId["us-in-grants-spoc"].url, null);
  assert.equal(body.federal_sources.length, 1);
  assert.equal(body.eligibility_verified, false);
});

test("USA handlers 404 unknown states", async () => {
  for (const fn of [handleUsaOverview, handleUsaOpportunities, handleUsaSources]) {
    const { status, body } = await fn({ state: "XX", env, fetcher: stubFetcher(), catalog });
    assert.equal(status, 404);
    assert.equal(body.eligibility_verified, false);
  }
});

// ---- sync gate ---------------------------------------------------------------

function syncRequest(token, url = "https://api.example/v1/sync/grants_gov?keyword=flood") {
  return new Request(url, {
    method: "POST",
    headers: token ? { Authorization: "Bearer " + token } : {},
  });
}

test("handleSync returns 503 UNAVAILABLE when admin token is not configured", async () => {
  const { status, body } = await handleSync({
    sourceId: "grants_gov", request: syncRequest("anything"), env: {}, fetcher: stubFetcher(),
  });
  assert.equal(status, 503);
  assert.equal(body.status, "UNAVAILABLE");
  assert.match(body.reason, /admin token not configured/);
});

test("handleSync returns 401 without / with wrong Bearer token", async () => {
  const e = { SYNC_ADMIN_TOKEN: "correct-token" };
  for (const token of [null, "wrong-token"]) {
    const { status, body } = await handleSync({
      sourceId: "grants_gov", request: syncRequest(token), env: e, fetcher: stubFetcher(),
    });
    assert.equal(status, 401);
    assert.equal(body.eligibility_verified, false);
  }
});

test("handleSync success writes evidence to D1 and returns counts", async () => {
  const db = stubD1();
  const { status, body } = await handleSync({
    sourceId: "grants_gov", request: syncRequest("correct-token"),
    env: { SYNC_ADMIN_TOKEN: "correct-token", GRANTS_DB: db }, fetcher: stubFetcher(),
  });
  assert.equal(status, 200);
  assert.equal(body.status, "OK");
  assert.equal(body.counts.normalized, 1);
  assert.equal(body.counts.evidence_written, 1);
  assert.equal(db.written.length, 1);
  assert.equal(db.written[0][1], "grants_gov"); // source_id column
  assert.equal(body.eligibility_verified, false);
});

test("handleSync is PARTIAL (honest) when the evidence table is missing", async () => {
  const db = stubD1({ failWrite: true });
  const { status, body } = await handleSync({
    sourceId: "openfema",
    request: syncRequest("t", "https://api.example/v1/sync/openfema?state=IN"),
    env: { SYNC_ADMIN_TOKEN: "t", GRANTS_DB: db }, fetcher: stubFetcher(),
  });
  assert.equal(status, 200);
  assert.equal(body.status, "PARTIAL");
  assert.equal(body.counts.evidence_written, 0);
  assert.match(body.d1.note, /0002_source_evidence/);
});

test("handleSync 404s unknown sources after auth, 502s upstream failure", async () => {
  const e = { SYNC_ADMIN_TOKEN: "t" };
  const unknown = await handleSync({
    sourceId: "nope", request: syncRequest("t"), env: e, fetcher: stubFetcher(),
  });
  assert.equal(unknown.status, 404);
  const down = await handleSync({
    sourceId: "grants_gov", request: syncRequest("t"), env: e,
    fetcher: async () => jsonResponse({}, 503),
  });
  assert.equal(down.status, 502);
  assert.equal(down.body.status, "UNAVAILABLE");
});

// ---- cron refresh guard --------------------------------------------------------

test("maybeRefreshConnectors no-ops honestly without D1", async () => {
  _resetConnectorRefreshGuardForTests();
  const calls = [];
  const result = await maybeRefreshConnectors({}, null, stubFetcher(calls));
  assert.equal(result.triggered, false);
  assert.equal(result.status, "UNAVAILABLE");
  assert.equal(calls.length, 0); // zero subrequests spent
});

test("maybeRefreshConnectors runs once, then the 6h guard skips", async () => {
  _resetConnectorRefreshGuardForTests();
  const db = stubD1();
  const now = new Date("2026-12-25T12:00:00.000Z");
  const first = await maybeRefreshConnectors(
    { GRANTS_DB: db }, null, stubFetcher(), { now, inline: true },
  );
  assert.equal(first.triggered, true);
  assert.equal(first.results.grants_gov.evidence_written, 1);
  assert.equal(first.results.openfema.evidence_written, 1);
  const second = await maybeRefreshConnectors(
    { GRANTS_DB: db }, null, stubFetcher(),
    { now: new Date(now.getTime() + 60 * 60 * 1000), inline: true },
  );
  assert.equal(second.triggered, false);
  assert.equal(second.status, "SKIPPED");
  _resetConnectorRefreshGuardForTests();
});

// ---- handler wiring --------------------------------------------------------------

test("handler serves USA routes + /api alias without D1, version bumped", async () => {
  assert.equal(SOURCE_VERSION, "2.4.0");
  const handler = createHandler({ catalog, archive: null, jurisdictions: null, fetcher: stubFetcher() });
  for (const path of ["/v1/usa/IN/overview", "/api/usa/IN/overview"]) {
    const res = await handler.fetch(new Request("https://api.example" + path), { ...env }, null);
    assert.equal(res.status, 200, path);
    const body = await res.json();
    assert.equal(body.state, "IN");
    assert.equal(body.eligibility_verified, false);
  }
  const sources = await handler.fetch(
    new Request("https://api.example/v1/usa/IN/sources"), { ...env }, null,
  );
  assert.equal(sources.status, 200);
});

test("handler keeps non-sync writes 405 and sync POST-only", async () => {
  const handler = createHandler({ catalog, archive: null, jurisdictions: null, fetcher: stubFetcher() });
  const postCatalog = await handler.fetch(
    new Request("https://api.example/v1/catalog", { method: "POST" }), { ...env, GRANTS_DB: stubD1() }, null,
  );
  assert.equal(postCatalog.status, 405);
  const getSync = await handler.fetch(
    new Request("https://api.example/v1/sync/grants_gov"), { ...env }, null,
  );
  assert.equal(getSync.status, 405);
  // Sync POST reaches the token gate even without D1 configured.
  const postSync = await handler.fetch(
    new Request("https://api.example/v1/sync/grants_gov", { method: "POST" }), { ...env }, null,
  );
  assert.equal(postSync.status, 503);
  assert.equal((await postSync.json()).status, "UNAVAILABLE");
});
