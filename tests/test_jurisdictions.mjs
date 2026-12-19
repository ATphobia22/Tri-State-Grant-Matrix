// Jurisdiction picker logic + applicant-types backfill tests.
// Pure helpers and a fake-DOM harness only; no network.
// Run: node --test tests/test_jurisdictions.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";
import { dirname, resolve } from "node:path";
import vm from "node:vm";
import { backfillApplicantTypes } from "../scripts/backfill-applicant-types.mjs";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const require = createRequire(import.meta.url);
const picker = require(resolve(root, "site/jurisdictions.js"));
const data = JSON.parse(readFileSync(resolve(root, "site/data/jurisdictions.json"), "utf8"));
const reviewedDoc = JSON.parse(
  readFileSync(resolve(root, "scripts/applicant-types-reviewed.json"), "utf8"));

test("jurisdictions data contract: 120 units, KY/Wabash have no townships", () => {
  assert.deepEqual(picker.validateJurisdictions(data), []);
  assert.equal(data.jurisdictions.length, 120);
  assert.equal(data.counties.length, 9);
  for (const fips of ["21101", "21225", "17185"]) {
    assert.deepEqual(picker.groupUnits(data, fips).township, [], fips);
    assert.deepEqual(picker.countyMeta(data, fips).townships, [], fips);
  }
  const posey = picker.groupUnits(data, "18129");
  assert.equal(posey.township.length, 10);
  assert.equal(posey.city.length, 1);
  assert.equal(posey.town.length, 4);
  assert.ok(posey.township.some((u) => u.name === "Point Township"));
  // Multi-county places are flagged, never silently single-county.
  const grayville = data.jurisdictions.find((u) => u.name === "Grayville");
  assert.equal(grayville.multi_county, true);
});

test("validateJurisdictions catches an invented Kentucky township", () => {
  const tampered = JSON.parse(JSON.stringify(data));
  tampered.jurisdictions.push({
    id: "ky-henderson-township-fake", name: "Fake Township", type: "township",
    county: "Henderson", county_fips: "21101", state: "KY", geoid: null,
    population: null, multi_county: false, note: "",
    sources: ["https://example.gov/"], as_of: "2026-12-17",
  });
  const errors = picker.validateJurisdictions(tampered);
  assert.ok(errors.some((e) => /Kentucky has no civil townships/.test(e)), errors.join("; "));
});

test("matchState: match / exclude / unreviewed / none, never a guess", () => {
  const ocra = { applicant_types: ["county", "city", "town"] };
  assert.equal(picker.matchState(ocra, "township"), "exclude");
  assert.equal(picker.matchState(ocra, "town"), "match");
  assert.equal(picker.matchState({ applicant_types: null }, "township"), "unreviewed");
  assert.equal(picker.matchState({}, "city"), "unreviewed");
  assert.equal(picker.matchState(ocra, ""), "none");
  assert.deepEqual(picker.applicantTypeLabels(ocra), ["County", "City", "Town"]);
  assert.equal(picker.applicantTypeLabels({ applicant_types: null }), null);
  assert.match(picker.HONESTY_LABEL, /not eligibility/);
});

test("routing notes send people through the right door", () => {
  const point = data.jurisdictions.find((u) => u.id === "in-posey-township-point");
  assert.match(picker.routingNote(point, picker.countyMeta(data, "18129")),
    /OCRA CDBG: townships are not eligible/);
  const hendersonCounty = data.jurisdictions.find((u) => u.id === "ky-henderson-county");
  assert.match(picker.routingNote(hendersonCounty, picker.countyMeta(data, "21101")),
    /no civil townships/);
  const gray = data.jurisdictions.find((u) => u.county_fips === "17193" && u.type === "township");
  assert.match(picker.routingNote(gray, picker.countyMeta(data, "17193")),
    /must not include incorporated areas/);
});

test("backfill: reviewed types applied, rest null, idempotent, strict ids", () => {
  const catalog = { programs: [
    { id: "IN-OCRA-CDBG-2026-R2", deadline: "2026-12-13" },
    { id: "SOME-UNREVIEWED", deadline: null },
  ] };
  const doc = { reviewed: { "IN-OCRA-CDBG-2026-R2": reviewedDoc.reviewed["IN-OCRA-CDBG-2026-R2"] } };
  const { catalog: next, report } = backfillApplicantTypes(catalog, doc);
  assert.deepEqual(next.programs[0].applicant_types, ["county", "city", "town"]);
  assert.ok(next.programs[0].applicant_types_reviewed);
  assert.equal(next.programs[1].applicant_types, null);
  assert.equal(next.programs[1].applicant_types_reviewed, null);
  assert.equal(report.reviewed, 1);
  assert.equal(report.unreviewed, 1);
  const again = backfillApplicantTypes(next, doc).catalog;
  assert.equal(JSON.stringify(again), JSON.stringify(next), "idempotent");
  assert.throws(
    () => backfillApplicantTypes(catalog, { reviewed: { "NOPE-404": {
      applicant_types: ["city"], applicant_types_reviewed: "2026-12-17" } } }),
    /unknown program/);
  assert.throws(
    () => backfillApplicantTypes(catalog, { reviewed: { "SOME-UNREVIEWED": {
      applicant_types: ["parish"], applicant_types_reviewed: "2026-12-17" } } }),
    /outside vocabulary/);
});

// Fake-DOM drive of the picker wiring in site/jurisdictions.js.
test("picker DOM: county -> grouped units, KY omits townships, honest note", async () => {
  class El {
    constructor(tag) {
      this.tagName = tag.toUpperCase(); this.children = []; this.value = "";
      this.textContent = ""; this.label = ""; this.events = new Map();
    }
    appendChild(n) { this.children.push(n); return n; }
    replaceChildren(...n) { this.children = n; }
    addEventListener(ev, fn) { this.events.set(ev, [...(this.events.get(ev) || []), fn]); }
    dispatch(ev) { for (const fn of this.events.get(ev) || []) fn({ type: ev, target: this }); }
  }
  const elements = {
    "#jur-county": new El("select"), "#jur-unit": new El("select"),
    "#jur-note": new El("p"), "#county": new El("select"),
  };
  const changed = [];
  const window = { __jurisdictionChanged: (sel) => changed.push(sel) };
  window.document = { querySelector: (s) => elements[s] || null,
    createElement: (tag) => new El(tag) };
  const context = vm.createContext({
    window,
    document: window.document,
    Option: function (text, value) {
      const o = new El("option"); o.textContent = text; o.value = value; return o;
    },
    fetch: async (url) => {
      assert.equal(url, "./data/jurisdictions.json");
      return { ok: true, json: async () => data };
    },
    console,
  });
  vm.runInContext(readFileSync(resolve(root, "site/jurisdictions.js"), "utf8"), context);
  await window.GrantJurisdictions.ready;
  assert.equal(elements["#jur-county"].children.length, 9);

  // Kentucky: cities + county, no township group, explanatory note.
  elements["#jur-county"].value = "21101";
  elements["#jur-county"].dispatch("change");
  assert.equal(elements["#county"].value, "21101", "page county filter stays in sync");
  const kyLabels = elements["#jur-unit"].children.map((c) => c.label).filter(Boolean);
  assert.ok(kyLabels.includes("Cities") && kyLabels.includes("County government"));
  assert.ok(!kyLabels.includes("Townships"));
  assert.match(elements["#jur-note"].textContent, /no civil townships/);

  elements["#jur-unit"].value = "ky-henderson-city-henderson";
  elements["#jur-unit"].dispatch("change");
  assert.equal(window.GrantJurisdictions.selected.type, "city");
  assert.match(elements["#jur-note"].textContent, /not eligibility/);
  assert.equal(changed.at(-1).jurisdiction_id, "ky-henderson-city-henderson");

  // Posey: township group present; Point Township routes OCRA via county.
  elements["#jur-county"].value = "18129";
  elements["#jur-county"].dispatch("change");
  const poseyLabels = elements["#jur-unit"].children.map((c) => c.label).filter(Boolean);
  assert.ok(poseyLabels.includes("Townships") && poseyLabels.includes("Towns"));
  elements["#jur-unit"].value = "in-posey-township-point";
  elements["#jur-unit"].dispatch("change");
  assert.equal(window.GrantJurisdictions.selected.type, "township");
  assert.match(elements["#jur-note"].textContent, /apply through the county/);

  window.GrantJurisdictions.clear();
  assert.equal(window.GrantJurisdictions.selected, null);
  assert.equal(elements["#jur-county"].value, "");
});
