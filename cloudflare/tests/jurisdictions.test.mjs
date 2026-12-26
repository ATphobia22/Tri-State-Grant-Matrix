// Tests for the v2.2 jurisdiction breakdown: GET /v1/jurisdictions and
// the /v1/programs?jurisdiction_type= applicant-type filter, with a
// fake D1. Run: npm test   (from cloudflare/)
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, resolve } from "node:path";
import { createHandler, groupJurisdictions, APPLICANT_TYPES } from "../src/handler.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const jurisdictions = JSON.parse(
  readFileSync(resolve(here, "../../site/data/jurisdictions.json"), "utf8"));

const catalog = {
  schema: "tristate.grants.v2", as_of: "2026-11-22",
  counties: [], programs: [], resources: [], readme: "fixture",
};
const archive = { as_of: "2026-11-22", counties: [] };

const PROGRAMS = [
  { id: "FEMA-FMA-2026", name: "FEMA FMA", scope: "FED", sector: "Flood & resilience", status: "Open",
    applicant_types: ["county", "city", "town", "village", "township", "special_district"] },
  { id: "IN-OCRA-CDBG", name: "Indiana OCRA CDBG", scope: "IN", sector: "Water & utilities", status: "Open",
    applicant_types: ["county", "city", "town"] },
  { id: "KY-DLG-CDBG", name: "Kentucky CDBG", scope: "KY", sector: "Housing", status: "Open",
    applicant_types: ["county", "city"] },
  { id: "IL-DCEO-CDBG", name: "Illinois CDBG", scope: "IL", sector: "Housing", status: "Open",
    applicant_types: ["county", "city", "village", "township"] },
  { id: "USDA-CF", name: "USDA Community Facilities", scope: "FED", sector: "Community facilities", status: "Open",
    applicant_types: null },
];
const COUNTY_STATE = { "18129": "IN", "21101": "KY", "17193": "IL" };

// Fake D1 that actually applies the handler's program-filter clauses to
// the fixture rows, in the order the clauses appear in the SQL.
function fakeDb({ programsTotal = PROGRAMS.length } = {}) {
  const calls = [];
  function filterPrograms(sql, params) {
    const markers = [
      { key: "countyState", text: "(scope='FED' OR scope=?)" },
      { key: "sector", text: "sector=?" },
      { key: "scope", text: "scope=?" },
      { key: "q", text: "instr(lower(name)" },
      { key: "unreviewed", text: "json_extract(record_json,'$.applicant_types') IS NULL" },
      { key: "type", text: "json_each(record_json,'$.applicant_types') WHERE value=?" },
    ].map((m) => ({ ...m, at: sql.indexOf(m.text) }))
      .filter((m) => m.at >= 0)
      .sort((a, b) => a.at - b.at);
    // "scope=?" also matches inside the county clause; drop the dupe.
    const seen = new Set();
    const clauses = markers.filter((m) => {
      if (m.key === "scope" && seen.has("countyState") &&
          sql.slice(m.at - 16, m.at).includes("scope='FED'")) return false;
      seen.add(m.key);
      return true;
    });
    let rows = [...PROGRAMS];
    let i = 0;
    for (const clause of clauses) {
      if (clause.key === "countyState") {
        const state = params[i++];
        rows = rows.filter((p) => p.scope === "FED" || p.scope === state);
      } else if (clause.key === "sector") {
        const sector = params[i++];
        rows = rows.filter((p) => p.sector === sector);
      } else if (clause.key === "scope") {
        const scope = params[i++];
        rows = rows.filter((p) => p.scope === scope);
      } else if (clause.key === "q") {
        const q = String(params[i]).toLowerCase(); i += 3;
        rows = rows.filter((p) =>
          (p.name + " " + p.sector + " " + p.status).toLowerCase().includes(q));
      } else if (clause.key === "unreviewed") {
        rows = rows.filter((p) => !Array.isArray(p.applicant_types));
      } else if (clause.key === "type") {
        const type = params[i++];
        rows = rows.filter((p) =>
          Array.isArray(p.applicant_types) && p.applicant_types.includes(type));
      }
    }
    return rows.sort((a, b) => a.name.localeCompare(b.name));
  }
  const stmt = (sql, params = []) => ({
    bind: (...p) => stmt(sql, p),
    async all() {
      calls.push({ sql, params });
      if (sql.includes("record_json FROM programs")) {
        const rows = filterPrograms(sql, params);
        const [limit, offset] = params.slice(-2);
        return { results: rows.slice(offset, offset + limit)
          .map((p) => ({ record_json: JSON.stringify(p) })) };
      }
      if (sql.includes("FROM counties")) return { results: [] };
      return { results: [] };
    },
    async first() {
      calls.push({ sql, params });
      if (sql.includes("SELECT state FROM counties")) {
        const state = COUNTY_STATE[params[0]];
        return state ? { state } : null;
      }
      if (sql.includes("count(*) AS n FROM counties")) return { n: 9 };
      if (sql.includes("count(*) AS n FROM programs")) {
        return { n: sql.includes("WHERE") ? filterPrograms(sql, params).length : programsTotal };
      }
      if (sql.includes("count(*) AS n FROM opportunities")) return { n: 3 };
      if (sql.includes("max(imported_at)")) return { last_import: "2026-12-16 15:30:10" };
      return null;
    },
    async run() { calls.push({ sql, params }); return { success: true }; },
  });
  return { calls, prepare: (sql) => stmt(sql),
    async batch(stmts) { for (const s of stmts) await s.run(); return stmts.map(() => ({ success: true })); } };
}

const env = (db) => ({ GRANTS_DB: db, PUBLIC_ORIGIN: "https://atphobia22.github.io" });
const req = (path) => new Request("https://tri-state-grants-api.atphobia22.workers.dev" + path);
const handler = () => createHandler({ catalog, archive, jurisdictions });

test("jurisdictions: Kentucky returns cities + county and explicit townships: []", async () => {
  const res = await handler().fetch(req("/v1/jurisdictions?county=21101"), env(fakeDb()));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.deepEqual(body.townships, []);
  assert.equal(body.cities.length, 3);
  assert.equal(body.county_government.length, 1);
  assert.equal(body.county_government[0].name, "Henderson County");
  assert.match(body.county.note, /no civil townships/);
  assert.deepEqual(body.county.townships, []);
  assert.equal(body.eligibility_verified, false);
  assert.equal(body.jurisdiction_match_is_eligibility_decision, false);
  assert.match(body.note, /not eligibility/);
});

test("jurisdictions: type filter and Wabash County precincts are not townships", async () => {
  const res = await handler().fetch(req("/v1/jurisdictions?county=18129&type=township"), env(fakeDb()));
  const body = await res.json();
  assert.equal(body.townships.length, 10);
  assert.ok(body.townships.some((u) => u.name === "Point Township"));
  assert.deepEqual(body.cities, []);
  assert.equal(body.total, 10);

  const wabash = await (await handler().fetch(req("/v1/jurisdictions?county=17185"), env(fakeDb()))).json();
  assert.deepEqual(wabash.townships, []);
  assert.equal(wabash.county.precincts.length, 8);
  assert.match(wabash.county.note, /precincts/);
});

test("jurisdictions: summary, unknown county 404, invalid type 400", async () => {
  const summary = await (await handler().fetch(req("/v1/jurisdictions"), env(fakeDb()))).json();
  assert.equal(summary.total, 120);
  assert.equal(summary.counties.length, 9);

  const unknown = await handler().fetch(req("/v1/jurisdictions?county=99999"), env(fakeDb()));
  assert.equal(unknown.status, 404);
  const invalid = await handler().fetch(req("/v1/jurisdictions?county=18129&type=parish"), env(fakeDb()));
  assert.equal(invalid.status, 400);
});

test("jurisdictions: missing bundled data is an honest 503, not an empty list", async () => {
  const h = createHandler({ catalog, archive });
  const res = await h.fetch(req("/v1/jurisdictions?county=18129"), env(fakeDb()));
  assert.equal(res.status, 503);
});

test("programs: jurisdiction_type filter matches reviewed types only, counts unreviewed", async () => {
  const res = await handler().fetch(
    req("/v1/programs?jurisdiction_type=township&county=18129"), env(fakeDb()));
  const body = await res.json();
  assert.equal(res.status, 200);
  // IN scope: FEMA FMA (township yes), OCRA (township no), USDA (unreviewed).
  assert.deepEqual(body.items.map((p) => p.id), ["FEMA-FMA-2026"]);
  assert.equal(body.total, 1);
  assert.equal(body.applicant_types_unreviewed_in_scope, 1);
  assert.equal(body.jurisdiction_type, "township");
  assert.equal(body.eligibility_verified, false);
  assert.equal(body.jurisdiction_match_is_eligibility_decision, false);
  assert.match(body.note, /verify eligibility in the NOFO/);
});

test("programs: city filter in Kentucky, invalid type 400, unfiltered shape kept", async () => {
  const ky = await (await handler().fetch(
    req("/v1/programs?jurisdiction_type=city&county=21101"), env(fakeDb()))).json();
  assert.deepEqual(ky.items.map((p) => p.id).sort(), ["FEMA-FMA-2026", "KY-DLG-CDBG"]);
  assert.equal(ky.applicant_types_unreviewed_in_scope, 1);

  const invalid = await handler().fetch(
    req("/v1/programs?jurisdiction_type=parish"), env(fakeDb()));
  assert.equal(invalid.status, 400);

  const all = await (await handler().fetch(req("/v1/programs"), env(fakeDb()))).json();
  assert.equal(all.total, PROGRAMS.length);
  assert.equal(all.county_filter_is_eligibility_decision, false);
  assert.equal(all.eligibility_verified, false);
  assert.equal(all.jurisdiction_type, undefined);
});

test("readyz reports the bundled jurisdiction count", async () => {
  const res = await handler().fetch(req("/readyz"), env(fakeDb({ programsTotal: 101 })));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.jurisdictions, 120);
  assert.equal(body.jurisdictions_as_of, jurisdictions.as_of);
});

test("groupJurisdictions and vocabulary contract", () => {
  const groups = groupJurisdictions(jurisdictions, "21101");
  assert.deepEqual(groups.township, []);
  assert.equal(groups.city.length, 3);
  assert.ok(APPLICANT_TYPES.includes("township"));
  assert.ok(APPLICANT_TYPES.includes("special_district"));
});

test("existing routes keep their contract at v2.4.0", async () => {
  const version = await (await handler().fetch(req("/version"), env(fakeDb()))).json();
  assert.equal(version.source_version, "2.4.0");
  assert.equal(version.eligibility_verified, false);
  const health = await handler().fetch(req("/healthz"), env(fakeDb()));
  assert.equal(health.status, 200);
  const missing = await handler().fetch(req("/v1/nope"), env(fakeDb()));
  assert.equal(missing.status, 404);
});
