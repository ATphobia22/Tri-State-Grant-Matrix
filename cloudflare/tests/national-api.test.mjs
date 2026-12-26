// Tests for Worker v2.4.0 national APIs (src/national.mjs) plus
// handler integration. All snapshot fetches are mocked with small
// fixtures shaped like the published Pages snapshots; no network, no
// D1. Run: npm test   (from cloudflare/)
import test from "node:test";
import assert from "node:assert/strict";
import {
  routeNational,
  NATIONAL_VERSION,
  LIGHTHOUSE_DIMENSIONS,
  _resetNationalCacheForTests,
} from "../src/national.mjs";
import { createHandler, SOURCE_VERSION } from "../src/handler.mjs";
import { CONNECTORS_VERSION } from "../src/connectors.mjs";

const FIXTURES = {
  "data/lighthouse/assessments.json": {
    schema: "icare.lighthouse.assessments.v1",
    as_of: "2026-12-26",
    status: "historical_incomplete",
    dimensions: [...LIGHTHOUSE_DIMENSIONS],
    counts: { total_records: 3, scored: 2, unscored_candidates: 1 },
    assessments: [
      {
        id: "business.mckims-iga.mount-vernon-in", name: "McKim's IGA", state: "IN",
        location: "Mount Vernon, IN", scored: true, assessment_status: "historical", vintage: "2026-11",
        dimensions: { financial: 78, psychological_emotional: 80, physical: 82, vocational: 72, spiritual: 74 },
        lighthouse_score: 78, net_score: 77, net_verdict: "Positive", source_url: null, source_url_status: "UNAVAILABLE",
      },
      {
        id: "business.roadhouse-liquor.mount-vernon-in", name: "Roadhouse Liquor", state: "IN",
        location: "Mount Vernon, IN", scored: true, assessment_status: "historical", vintage: "2026-11",
        dimensions: { financial: 34, psychological_emotional: 30, physical: 26, vocational: 52, spiritual: 32 },
        lighthouse_score: 18, net_score: 35, net_verdict: "Negative", source_url: null, source_url_status: "UNAVAILABLE",
      },
      {
        id: "business.hawg-n-sauce.mount-vernon-in", name: "Hawg N Sauce", state: "IN",
        location: "Mount Vernon, IN", scored: false, assessment_status: "candidate_unscored", vintage: null,
        dimensions: null, lighthouse_score: null, net_score: null, net_verdict: null,
      },
    ],
  },
  "data/coverage-scores.json": {
    schema: "icare.coverage_scores.v1", as_of: "2026-12-26",
    formula: { basis: "14 core categories" },
    states: [{ code: "IN", name: "Indiana", score: 96.4, band: "Covered", unavailable_categories: [] }],
  },
  "data/registry/source-ledger.json": {
    schema_version: "1.0.0",
    registry_id: "icare-godfirst-usa-source-ledger",
    purpose: "fixture",
    policy: { deduplication: "canonical URL" },
    source_records: [
      { source_id: "federal.grants.gov.search2", jurisdiction: "US", canonical_url: "https://www.grants.gov/api/api-guide" },
      { source_id: "state.IN.example", jurisdiction: "IN", canonical_url: "https://www.in.gov/example/" },
      { source_id: "state.OH.example", jurisdiction: "OH", canonical_url: "https://ohio.gov/example/" },
    ],
    research_queue: [{ queue_id: "queue.us.all-states.lighthouse-test-businesses", status: "not_started" }],
    audit_events: [{ event_id: "audit.2026-12-25.001", action: "created_source_ledger_baseline" }],
    entity_discoveries: [{ candidate_id: "business.hawg-n-sauce.mount-vernon-in", name: "Hawg N Sauce" }],
    state_coverage: [
      { state_code: "IN", state_fips: "18", state_package_status: "not_started" },
      { state_code: "OH", state_fips: "39", state_package_status: "not_started" },
    ],
    funding_opportunities: [
      { opportunity_id: "opportunity.federal.fema.fy2026-fma", title: "FY2026 FMA", closing_date: "2027-02-26", status_as_of: "2026-12-25" },
    ],
    canonical_framework: { framework_id: "icare-godfirst-positive-community-impact" },
  },
  "data/state-packages/index.json": {
    schema: "icare.state_packages.index.v1", as_of: "2026-12-26", count: 2,
    packages: [
      { code: "IN", name: "Indiana", fips: "18", status: "complete", county_count: 92, source_count: 33, verification_counts: { human_verified: 25, connected: 6, listed: 2 } },
      { code: "PR", name: "Puerto Rico", fips: "72", status: "complete", county_count: 78, source_count: 20, verification_counts: { human_verified: 10, listed: 10 } },
    ],
  },
  "data/state-packages/IN/counties.json": {
    schema: "icare.state_package.counties.v1", state_code: "IN", state_fips: "18", as_of: "2026-12-25",
    source: { name: "U.S. Census Bureau 2024 Gazetteer Files", vintage: 2024, provenance: "OBSERVED" },
    count: 2,
    counties: [
      { id: "county:18129", geoid: "18129", name: "Posey County", usps: "IN", provenance: "OBSERVED" },
      { id: "county:18001", geoid: "18001", name: "Adams County", usps: "IN", provenance: "OBSERVED" },
    ],
  },
  "data/state-packages/IN/state.json": {
    schema: "icare.state_package.v1", state_code: "IN", state_fips: "18", name: "Indiana",
    as_of: "2026-12-26", county_count: 92, source_count: 33, package_status: "complete",
  },
  "data/state-packages/IN/sources.json": {
    schema: "icare.state_package.sources.v1", state_code: "IN", state_fips: "18", as_of: "2026-12-26",
    count: 2, verification_counts: { human_verified: 1, unavailable: 1 },
    sources: [
      { id: "us-in-grants-spoc", state: "IN", category: "grants_spoc", name: "Indiana grants portal", url: "https://www.in.gov/sba/grants/", verification_level: "human_verified" },
      { id: "us-in-open-data", state: "IN", category: "open_data", name: null, url: null, verification_level: "unavailable" },
    ],
  },
  "data/us-grant-matrix/federal.json": {
    schema: "icare.us-grant-matrix.v1", as_of: "2026-12-25",
    records: [
      { id: "grantsgov:364124", layer: "federal_opportunity", title: "Fiscal Year 2026 Flood Mitigation Assistance", agency: "FEMA", state: "US", category: "flood mitigation", category_label: "Flood Mitigation", close_date: "2027-02-26", status: "open", verification_level: "connected", eligibility_verified: false },
      { id: "us-fed-grants-spoc", layer: "federal_pathway", title: null, agency: null, state: "US", category: "grants_spoc", category_label: "State grant portal / SPOC", close_date: null, status: "pathway", verification_level: "listed", eligibility_verified: false },
    ],
  },
  "data/us-grant-matrix/states/18.json": {
    schema: "icare.us-grant-matrix.v1", state: "IN", state_fips: "18", as_of: "2026-12-25",
    records: [
      { id: "us-in-housing-community", layer: "state_pathway", title: "Indiana housing", agency: "IHCDA", state: "IN", category: "housing_community", category_label: "Housing & community development (CDBG)", close_date: null, status: "pathway", verification_level: "human_verified", eligibility_verified: false },
    ],
  },
  "data/national/sources/index.json": {
    schema: "tristate.sources.v1", as_of: "2026-12-25",
    categories: ["grants_spoc", "open_data"],
    totals: { states: 52, entries: 728, unavailable: 26 },
    coverage: {
      IN: { grants_spoc: "human_verified", open_data: "unavailable" },
      OH: { grants_spoc: "listed", open_data: "connected" },
    },
  },
};

function mockFetcher(fixtures = FIXTURES) {
  const calls = [];
  const fetcher = async (url) => {
    calls.push(url);
    const path = Object.keys(fixtures).find((k) => url.endsWith(k));
    if (!path) return new Response("not found", { status: 404 });
    return new Response(JSON.stringify(fixtures[path]), {
      status: 200,
      headers: { "content-type": "application/json" },
    });
  };
  fetcher.calls = calls;
  return fetcher;
}

const env = { PUBLIC_SITE_URL: "https://tri-state-grant-matrix.pages.dev/" };
const call = (path, fetcher = mockFetcher()) => {
  _resetNationalCacheForTests();
  const url = new URL("https://worker.example" + path);
  return routeNational(url.pathname, url.searchParams, { env, fetcher });
};

test("version is 2.4.0 consistently", () => {
  assert.equal(NATIONAL_VERSION, "2.4.0");
  assert.equal(SOURCE_VERSION, "2.4.0");
  assert.equal(CONNECTORS_VERSION, "2.4.0");
});

test("lighthouse assessments: five dimensions, separate score/verdict, historical", async () => {
  const { status, body } = await call("/api/lighthouse/assessments");
  assert.equal(status, 200);
  assert.equal(body.total, 3);
  assert.equal(body.historical, true);
  assert.equal(body.incomplete, true);
  assert.deepEqual(body.dimensions, [...LIGHTHOUSE_DIMENSIONS]);
  const scored = body.items.find((i) => i.scored);
  assert.equal(Object.keys(scored.dimensions).length, 5);
  assert.equal(scored.lighthouse_score, 78);
  assert.equal(scored.net_verdict, "Positive");
  assert.equal(scored.eligibility_verified, false);
  const candidate = body.items.find((i) => !i.scored);
  assert.equal(candidate.dimensions, null); // never fabricated
  assert.equal(candidate.net_verdict, null);
});

test("lighthouse filters + separate state coverage context", async () => {
  const { body } = await call("/api/lighthouse/assessments?state=IN&verdict=negative");
  assert.equal(body.total, 1);
  assert.equal(body.items[0].name, "Roadhouse Liquor");
  assert.equal(body.state_coverage_context.score, 96.4);
  assert.equal(body.state_coverage_context.is_lighthouse_assessment, false);
  const unscored = await call("/v1/lighthouse/assessments?scored=false");
  assert.equal(unscored.body.total, 1);
  assert.equal((await call("/api/lighthouse/assessments?verdict=maybe")).status, 400);
  assert.equal((await call("/api/lighthouse/assessments?state=XX")).status, 404);
});

test("lighthouse snapshot missing -> honest 503 UNAVAILABLE", async () => {
  const { status, body } = await call("/api/lighthouse/assessments", mockFetcher({}));
  assert.equal(status, 503);
  assert.equal(body.status, "UNAVAILABLE");
  assert.equal(body.total, 0);
});

test("research ledger: canonical IDs, matrix, candidates, leads, audit", async () => {
  const { status, body } = await call("/api/usa/research/ledger");
  assert.equal(status, 200);
  assert.equal(body.registry_id, "icare-godfirst-usa-source-ledger");
  assert.equal(body.counts.canonical_sources, 3);
  assert.equal(body.counts.candidates, 1);
  assert.equal(body.counts.funding_leads, 1);
  assert.equal(body.counts.audit_events, 1);
  assert.equal(body.state_package_matrix.length, 2); // incl. PR beyond ledger 50
  assert.equal(body.counts.package_sources_total, 53);
  assert.match(body.audit_trail, /append-only/);
  assert.equal(body.sources.items[0].source_id, "federal.grants.gov.search2");
});

test("research ledger section + state filter + pagination", async () => {
  const { body } = await call("/v1/usa/research/ledger?section=sources&state=IN&limit=1");
  assert.equal(body.section, "sources");
  assert.equal(body.total, 2); // IN + US, not OH
  assert.equal(body.items.length, 1);
  assert.equal((await call("/api/usa/research/ledger?section=nope")).status, 400);
});

test("research ledger missing snapshot -> fail-open derived matrix", async () => {
  const fixtures = { ...FIXTURES };
  delete fixtures["data/registry/source-ledger.json"];
  const { status, body } = await call("/api/usa/research/ledger", mockFetcher(fixtures));
  assert.equal(status, 200);
  assert.equal(body.status, "UNAVAILABLE");
  assert.equal(body.state_package_matrix.length, 2);
  assert.equal(body.candidates, null);
});

test("usa states joins packages with coverage", async () => {
  const { status, body } = await call("/api/usa/states");
  assert.equal(status, 200);
  assert.equal(body.total, 2);
  const indiana = body.items.find((s) => s.state === "IN");
  assert.equal(indiana.coverage_score, 96.4);
  assert.equal(indiana.package_route, "/api/usa/state/IN/package");
  const pr = body.items.find((s) => s.state === "PR");
  assert.equal(pr.coverage_score, null);
  assert.equal(pr.coverage_status, "UNAVAILABLE");
  assert.equal(body.totals.human_verified, 35);
});

test("usa counties by state_fips", async () => {
  const { status, body } = await call("/api/usa/counties?state_fips=18");
  assert.equal(status, 200);
  assert.equal(body.state, "IN");
  assert.equal(body.total, 2);
  assert.equal(body.county_match_is_eligibility_decision, false);
  const q = await call("/v1/usa/counties?state_fips=18&q=posey");
  assert.equal(q.body.total, 1);
  assert.equal((await call("/api/usa/counties")).status, 400);
  assert.equal((await call("/api/usa/counties?state_fips=99")).status, 400);
});

test("funding search: q/state/category, federal included for a state", async () => {
  const all = await call("/api/usa/funding/search");
  assert.equal(all.body.total, 2);
  const indiana = await call("/api/usa/funding/search?state=IN");
  assert.equal(indiana.body.total, 3); // state shard + federal shard
  assert.equal(indiana.body.filter_is_eligibility_decision, false);
  const flood = await call("/v1/usa/funding/search?q=flood&state=IN");
  assert.equal(flood.body.total, 1);
  assert.equal(flood.body.items[0].id, "grantsgov:364124");
  assert.equal(flood.body.items[0].eligibility_verified, false);
  const cat = await call("/api/usa/funding/search?state=IN&category=housing_community");
  assert.equal(cat.body.total, 1);
  assert.equal((await call("/api/usa/funding/search?state=XX")).status, 404);
  assert.equal((await call("/api/usa/funding/search?limit=0")).status, 400);
});

test("usa sources: state package records with filters", async () => {
  const { status, body } = await call("/api/usa/sources?state=IN&verification=unavailable");
  assert.equal(status, 200);
  assert.equal(body.total, 1);
  assert.equal(body.items[0].url, null); // UNAVAILABLE, never guessed
  const cat = await call("/api/usa/sources?state=18&category=grants_spoc");
  assert.equal(cat.body.total, 1);
  assert.equal((await call("/api/usa/sources?state=IN&verification=verified")).status, 400);
});

test("usa sources: national coverage cells without state", async () => {
  const { status, body } = await call("/v1/usa/sources?verification=listed");
  assert.equal(status, 200);
  assert.equal(body.total, 1);
  assert.equal(body.items[0].state, "OH");
  assert.equal(body.items[0].url_status, "UNAVAILABLE");
  assert.equal(body.items[0].detail_route, "/api/usa/sources?state=OH&category=grants_spoc");
});

test("state package full + include trimming", async () => {
  const { status, body } = await call("/api/usa/state/IN/package");
  assert.equal(status, 200);
  assert.equal(body.package.state.name, "Indiana");
  assert.equal(body.package.counties.counties.length, 2);
  assert.equal(body.package.sources.sources.length, 2);
  assert.equal(body.package.sources.sources[0].eligibility_verified, false);
  assert.equal(body.package.coverage.score, 96.4);
  const trimmed = await call("/v1/usa/state/18/package?include=state");
  assert.equal(trimmed.body.state, "IN");
  assert.equal(trimmed.body.package.counties, undefined);
  assert.equal((await call("/api/usa/state/XX/package")).status, 404);
  assert.equal((await call("/api/usa/state/IN/package?include=nope")).status, 400);
});

test("snapshot cache: second call within TTL does not refetch", async () => {
  _resetNationalCacheForTests();
  const fetcher = mockFetcher();
  const url = new URL("https://worker.example/api/usa/states");
  await routeNational(url.pathname, url.searchParams, { env, fetcher });
  const firstCalls = fetcher.calls.length;
  const second = await routeNational(url.pathname, url.searchParams, { env, fetcher });
  assert.equal(fetcher.calls.length, firstCalls);
  assert.equal(second.body.sources.state_packages_index.cached, true);
});

test("unknown national path returns null for v2.3 routing", async () => {
  assert.equal(await call("/api/usa/IN/overview"), null);
  assert.equal(await call("/healthz"), null);
});

test("handler integration: national routes need no D1, aliases identical", async () => {
  _resetNationalCacheForTests();
  const catalog = { schema: "tristate.grants.v2", as_of: "2026-12-19", counties: [], programs: [], resources: [], readme: "" };
  const h = createHandler({ catalog, archive: null, fetcher: mockFetcher() });
  const noDbEnv = { PUBLIC_SITE_URL: env.PUBLIC_SITE_URL };
  const res = await h.fetch(new Request("https://worker.example/api/usa/counties?state_fips=18"), noDbEnv);
  assert.equal(res.status, 200);
  assert.equal(res.headers.get("x-grant-matrix-source"), "2.4.0");
  const body = await res.json();
  assert.equal(body.total, 2);
  assert.equal(body.source_version, "2.4.0");
  const alias = await h.fetch(new Request("https://worker.example/v1/usa/states"), noDbEnv);
  assert.equal(alias.status, 200);
  // v2.3 per-state route still wins over the national router.
  const v23 = await h.fetch(new Request("https://worker.example/v1/usa/IN/sources"), noDbEnv);
  assert.equal(v23.status, 200);
  const v23Body = await v23.json();
  assert.equal(v23Body.state, "IN");
  assert.ok("state_sources" in v23Body);
  // Non-GET stays read-only 405.
  const post = await h.fetch(new Request("https://worker.example/api/usa/states", { method: "POST" }), noDbEnv);
  assert.equal(post.status, 405);
});
