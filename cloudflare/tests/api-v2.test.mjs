// Tests for Worker source v2 handler logic with a fake D1.
// Run: npm test   (from cloudflare/)
import test from "node:test";
import assert from "node:assert/strict";
import {
  createHandler,
  filterDiscoverySnapshot,
  parseCloseDate,
  isUsableOpportunity,
  SOURCE_VERSION,
} from "../src/handler.mjs";

const catalog = {
  schema: "tristate.grants.v2",
  as_of: "2026-11-22",
  counties: [],
  programs: [],
  resources: [{ label: "Grants.gov", url: "https://www.grants.gov/search-grants" }],
  readme: "fixture",
};
const archive = { as_of: "2026-11-22", counties: [] };

// Minimal D1 stub: pattern-matches the SQL the handler issues.
function fakeDb({ counties = 9, programs = 101, opportunities = 3 } = {}) {
  const calls = [];
  const stmt = (sql, params = []) => ({
    bind: (...p) => stmt(sql, p),
    async all() {
      calls.push({ sql, params });
      if (sql.includes("FROM counties")) return { results: Array.from({ length: counties }, (_, i) => ({ fips: String(10000 + i), name: "C" + i, state: "IN", communities: "" })) };
      if (sql.includes("record_json FROM programs")) return { results: Array.from({ length: programs }, (_, i) => ({ record_json: JSON.stringify({ id: "P" + i }) })) };
      if (sql.includes("FROM source_checks")) return { results: [{ url: "https://example.gov/", checked_at: "2026-12-16T21:43:24+00:00", http_status: 200, state: "REACHABLE", content_sha256: null, changed: 0, error: null }] };
      if (sql.includes("FROM opportunities")) return { results: [{ id: "grantsgov:364124", title: "FMA", agency: "FEMA", status: "posted", closes_at: "2027-02-26", source_url: "https://www.grants.gov/search-results-detail/364124", observed_at: "2026-12-16T21:43:40+00:00", review_state: "DISCOVERED" }] };
      return { results: [] };
    },
    async first() {
      calls.push({ sql, params });
      if (sql.includes("count(*) AS n FROM counties")) return { n: counties };
      if (sql.includes("count(*) AS n FROM programs")) return { n: programs };
      if (sql.includes("count(*) AS n FROM opportunities")) return { n: opportunities };
      if (sql.includes("max(imported_at) AS latest")) return { latest: "2026-12-16 15:30:10" };
      if (sql.includes("max(imported_at)")) return { last_import: "2026-12-16 15:30:10" };
      if (sql.includes("max(observed_at)")) return { latest: "2026-12-16T21:43:40+00:00" };
      if (sql.includes("FROM audit_runs")) return { id: 1, origin: params[0], observed_at: "2026-12-16T21:43:24+00:00", imported_at: "2026-12-16 15:30:10", source_url: "x", entries: 10 };
      return null;
    },
    async run() {
      calls.push({ sql, params });
      return { success: true };
    },
  });
  return {
    calls,
    prepare: (sql) => stmt(sql),
    async batch(stmts) {
      for (const s of stmts) await s.run();
      return stmts.map(() => ({ success: true }));
    },
  };
}

const env = (db) => ({ GRANTS_DB: db, PUBLIC_ORIGIN: "https://atphobia22.github.io" });
const req = (path, init) => new Request("https://tri-state-grants-api.atphobia22.workers.dev" + path, init);

test("version endpoint is honest about verification", async () => {
  const h = createHandler({ catalog, archive });
  const res = await h.fetch(req("/version"), env(fakeDb()));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.source_version, SOURCE_VERSION);
  assert.equal(body.eligibility_verified, false);
  assert.equal(body.catalog_as_of, "2026-11-22");
});

test("readyz reports ready with freshness fields", async () => {
  const h = createHandler({ catalog, archive });
  const res = await h.fetch(req("/readyz"), env(fakeDb()));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.status, "ready");
  assert.equal(body.counties, 9);
  assert.equal(body.programs, 101);
  assert.equal(body.opportunities, 3);
});

test("audits/latest defaults to grant_links and filters by origin", async () => {
  const db = fakeDb();
  const h = createHandler({ catalog, archive });
  const res = await h.fetch(req("/v1/audits/latest?limit=5"), env(db));
  const body = await res.json();
  assert.equal(body.origin, "grant_links");
  assert.equal(body.last_run.origin, "grant_links");
  const checkQuery = db.calls.find((c) => c.sql.includes("FROM source_checks"));
  assert.match(checkQuery.sql, /WHERE origin=\?/);
  assert.equal(checkQuery.params[0], "grant_links");
});

test("audits/latest rejects unknown origin", async () => {
  const h = createHandler({ catalog, archive });
  const res = await h.fetch(req("/v1/audits/latest?origin=everything"), env(fakeDb()));
  assert.equal(res.status, 400);
});

test("discover keeps the frontend id/url contract", async () => {
  const h = createHandler({ catalog, archive });
  const res = await h.fetch(req("/v1/discover?limit=5"), env(fakeDb()));
  const body = await res.json();
  assert.match(body.items[0].id, /^grantsgov:\d+$/);
  assert.match(body.items[0].source_url, /^https:\/\/www\.grants\.gov\/search-results-detail\/\d+$/);
  assert.equal(body.eligibility_verified, false);
});

test("read-only: POST is refused, CORS locked to Pages origin", async () => {
  const h = createHandler({ catalog, archive });
  const post = await h.fetch(req("/v1/catalog", { method: "POST" }), env(fakeDb()));
  assert.equal(post.status, 405);
  const evil = await h.fetch(req("/healthz", { headers: { Origin: "https://evil.example" } }), env(fakeDb()));
  assert.equal(evil.headers.get("access-control-allow-origin"), null);
  const good = await h.fetch(req("/healthz", { headers: { Origin: "https://atphobia22.github.io" } }), env(fakeDb()));
  assert.equal(good.headers.get("access-control-allow-origin"), "https://atphobia22.github.io");
});

test("discovery filter drops noise, keeps real local pathways", () => {
  const now = new Date("2026-12-17T12:00:00Z");
  const snapshot = {
    "flood mitigation": {
      checked: "2026-12-16T21:43:40+00:00",
      hits: [
        { id: "364124", title: "Fiscal Year 2026 Flood Mitigation Assistance", agency: "FEMA", closeDate: "02/26/2027" },
        { id: "103313", title: "Climate Program Office for FY 2012", agency: "DOC", closeDate: "" },
        { id: "346203", title: "GRANTED", agency: "NSF", closeDate: "10/02/2076" },
      ],
    },
    "water infrastructure": {
      checked: "2026-12-16T21:43:41+00:00",
      hits: [
        { id: "364343", title: "Annual Program Statement for Fiscal Year 2027 - U.S. Mission to Tunisia", agency: "State", closeDate: "01/08/2027" },
        { id: "364124", title: "Fiscal Year 2026 Flood Mitigation Assistance", agency: "FEMA", closeDate: "02/26/2027" },
        { id: "364019", title: "Technical Assistance and Training Grant Program", agency: "Rural Utilities Service", closeDate: "12/31/2026" },
      ],
    },
  };
  const rows = filterDiscoverySnapshot(snapshot, now);
  assert.deepEqual(rows.map((r) => r.id), ["grantsgov:364019", "grantsgov:364124"]);
  assert.deepEqual(rows[1].topics, ["flood mitigation", "water infrastructure"]);
  assert.equal(rows[1].closes_at, "2027-02-26");
});

test("refresh-on-use triggers background re-import when stale, serves now", async () => {
  const waits = [];
  const ctx = { waitUntil: (p) => waits.push(p) };
  const fetcher = async () => ({ ok: false, headers: new Headers() });
  const h = createHandler({ catalog, archive, fetcher });
  const res = await h.fetch(req("/v1/discover?limit=5"), env(fakeDb()), ctx);
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.freshness.stale, true);
  assert.equal(body.freshness.refresh_triggered, true);
  assert.equal(waits.length, 1);
  await Promise.allSettled(waits);
});

test("close-date parsing and usability edges", () => {
  assert.equal(parseCloseDate("02/26/2027"), "2027-02-26");
  assert.equal(parseCloseDate(""), null);
  assert.equal(parseCloseDate("2027-02-26"), null);
  const now = new Date("2026-12-17T12:00:00Z");
  assert.equal(isUsableOpportunity({ id: "1", title: "Past", closeDate: "01/01/2020" }, now), false);
  assert.equal(isUsableOpportunity({ id: "x", title: "Bad id", closeDate: "01/01/2027" }, now), false);
  assert.equal(isUsableOpportunity({ id: "2", title: "Good", closeDate: "06/01/2027" }, now), true);
});
