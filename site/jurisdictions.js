"use strict";
/*
 * Jurisdiction picker — county -> city/town/village/township -> applicant-type filter.
 *
 * Honesty contract (see docs/jurisdictions.md):
 *   A jurisdiction-type match is a search filter, never an eligibility
 *   determination. Programs whose applicant_types have not been reviewed
 *   are shown separately as "not yet reviewed" — never guessed, never
 *   silently hidden. Kentucky has no civil townships and Wabash County,
 *   IL has precincts, not townships; the picker says so instead of
 *   inventing a unit.
 *
 * Static-first: works from ./data/jurisdictions.json + the catalog alone,
 * with no Worker dependency. The Worker mirrors the same data at
 * GET /v1/jurisdictions for API consumers.
 *
 * Pure helpers are exported for Node tests; DOM wiring only runs in a
 * browser (or a test harness that provides document/window/fetch).
 */
(function (global) {
  var JURISDICTION_TYPES = ["county", "city", "town", "village", "township"];
  var APPLICANT_TYPES = [
    "county", "city", "town", "village", "township",
    "special_district", "nonprofit", "tribal", "state_agency",
    "individual", "business"
  ];
  var GROUP_LABELS = {
    county: "County government",
    city: "Cities",
    town: "Towns",
    village: "Villages",
    township: "Townships"
  };
  var TYPE_LABELS = {
    county: "County", city: "City", town: "Town", village: "Village",
    township: "Township", special_district: "Special district",
    nonprofit: "Nonprofit", tribal: "Tribal", state_agency: "State agency",
    individual: "Individual", business: "Business"
  };
  var HONESTY_LABEL =
    "Programs that accept this type of applicant. " +
    "A type match is not eligibility — verify eligibility in the NOFO.";

  function unitsForCounty(data, countyFips) {
    return (data.jurisdictions || []).filter(function (u) {
      return u.county_fips === countyFips;
    });
  }

  // Group one county's units by type, each group sorted by name.
  // Every type key is present (possibly empty) so callers can render
  // "townships: []" honestly for Kentucky / Wabash County, IL.
  function groupUnits(data, countyFips) {
    var groups = { county: [], city: [], town: [], village: [], township: [] };
    unitsForCounty(data, countyFips).forEach(function (u) {
      if (groups[u.type]) groups[u.type].push(u);
    });
    JURISDICTION_TYPES.forEach(function (t) {
      groups[t].sort(function (a, b) { return a.name.localeCompare(b.name); });
    });
    return groups;
  }

  function countyMeta(data, countyFips) {
    return (data.counties || []).find(function (c) {
      return c.county_fips === countyFips;
    }) || null;
  }

  // "match" | "unreviewed" | "exclude" | "none" (no unit selected).
  function matchState(program, jurisdictionType) {
    if (!jurisdictionType) return "none";
    if (!program || !Array.isArray(program.applicant_types)) return "unreviewed";
    return program.applicant_types.indexOf(jurisdictionType) >= 0 ? "match" : "exclude";
  }

  function applicantTypeLabels(program) {
    if (!program || !Array.isArray(program.applicant_types)) return null;
    return program.applicant_types.map(function (t) { return TYPE_LABELS[t] || t; });
  }

  // Routing notes that keep people from applying through the wrong door.
  function routingNote(unit, meta) {
    if (!unit) return "";
    var notes = [];
    if (unit.multi_county && unit.note) notes.push(unit.name + " crosses a county line (" + unit.note + ").");
    if (unit.state === "IN" && unit.type === "township") {
      notes.push("Indiana OCRA CDBG: townships are not eligible units — unincorporated-area projects apply through the county or an incorporated town. Other programs (e.g. USDA Community Facilities, FEMA subapplicant routes) may accept townships. Verify in the NOFO.");
    }
    if (unit.state === "IL" && unit.type === "township") {
      notes.push("Illinois CDBG names townships as eligible, but a township application must not include incorporated areas — cities and villages apply on their own behalf. Verify in the NOFO.");
    }
    if (unit.state === "KY" && unit.type === "county") {
      notes.push("Kentucky has no civil townships. Unincorporated-area projects apply through the county fiscal court.");
    }
    if (meta && meta.note && unit.type === "county") notes.push(meta.note);
    return notes.join(" ");
  }

  // Structural contract for site/data/jurisdictions.json.
  // Returns a list of error strings; empty means valid.
  function validateJurisdictions(data) {
    var errors = [];
    if (!data || typeof data !== "object") return ["not an object"];
    if (data.schema !== "tristate.grants.jurisdictions.v1") errors.push("unexpected schema: " + data.schema);
    var counties = data.counties || [], units = data.jurisdictions || [];
    if (counties.length !== 9) errors.push("expected 9 counties, got " + counties.length);
    var ids = new Set();
    units.forEach(function (u) {
      if (ids.has(u.id)) errors.push("duplicate id: " + u.id);
      ids.add(u.id);
      if (JURISDICTION_TYPES.indexOf(u.type) < 0) errors.push(u.id + ": bad type " + u.type);
      if (!Array.isArray(u.sources) || !u.sources.length) errors.push(u.id + ": missing sources");
      if (!u.as_of) errors.push(u.id + ": missing as_of");
      if (u.state === "KY" && u.type === "township") errors.push(u.id + ": Kentucky has no civil townships");
      if (u.county_fips === "17185" && u.type === "township") errors.push(u.id + ": Wabash County IL has precincts, not townships");
    });
    counties.forEach(function (c) {
      var mine = unitsForCounty(data, c.county_fips);
      ["city", "town", "village", "township"].forEach(function (t) {
        var n = mine.filter(function (u) { return u.type === t; }).length;
        if (c.counts && c.counts[t] !== n) {
          errors.push(c.name + " " + t + " count " + (c.counts && c.counts[t]) + " != units " + n);
        }
      });
      if (mine.filter(function (u) { return u.type === "county"; }).length !== 1) {
        errors.push(c.name + ": expected exactly one county-government unit");
      }
      if (c.counts && c.counts.township === 0 && !(Array.isArray(c.townships) && c.townships.length === 0)) {
        errors.push(c.name + ": zero-township county must carry explicit townships: []");
      }
    });
    return errors;
  }

  var api = {
    JURISDICTION_TYPES: JURISDICTION_TYPES,
    APPLICANT_TYPES: APPLICANT_TYPES,
    GROUP_LABELS: GROUP_LABELS,
    TYPE_LABELS: TYPE_LABELS,
    HONESTY_LABEL: HONESTY_LABEL,
    unitsForCounty: unitsForCounty,
    groupUnits: groupUnits,
    countyMeta: countyMeta,
    matchState: matchState,
    applicantTypeLabels: applicantTypeLabels,
    routingNote: routingNote,
    validateJurisdictions: validateJurisdictions,
    data: null,
    selected: null, // {county_fips, jurisdiction_id, type, name} | null
    ready: null     // Promise resolving when jurisdictions.json is loaded (or failed)
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
    return;
  }
  global.GrantJurisdictions = api;

  // ---- Browser wiring -------------------------------------------------
  var doc = global.document;
  if (!doc || typeof doc.querySelector !== "function") return;
  var $ = function (s) { return doc.querySelector(s); };

  function notify() {
    if (typeof global.__jurisdictionChanged === "function") global.__jurisdictionChanged(api.selected);
  }

  function setNote(text) {
    var el = $("#jur-note");
    if (el) el.textContent = text;
  }

  function fillUnitOptions(countyFips) {
    var select = $("#jur-unit");
    if (!select) return;
    select.replaceChildren();
    var placeholder = new Option(
      countyFips ? "I am / I live in… (choose a unit)" : "Choose a county first", "");
    select.appendChild(placeholder);
    select.value = "";
    if (!api.data || !countyFips) return;
    var groups = groupUnits(api.data, countyFips);
    ["county", "city", "town", "village", "township"].forEach(function (type) {
      if (!groups[type].length) return; // e.g. no township group for KY / Wabash IL
      var group = doc.createElement("optgroup");
      group.label = GROUP_LABELS[type];
      groups[type].forEach(function (u) {
        var label = u.name + (u.multi_county ? " (multi-county)" : "");
        group.appendChild(new Option(label, u.id));
      });
      select.appendChild(group);
    });
    var meta = countyMeta(api.data, countyFips);
    if (meta && meta.counts && meta.counts.township === 0 && meta.note) {
      setNote(meta.note + " " + HONESTY_LABEL);
    } else {
      setNote(HONESTY_LABEL);
    }
  }

  function selectUnit(unitId) {
    if (!api.data || !unitId) {
      api.selected = null;
      return;
    }
    var unit = api.data.jurisdictions.find(function (u) { return u.id === unitId; });
    if (!unit) { api.selected = null; return; }
    api.selected = {
      county_fips: unit.county_fips,
      jurisdiction_id: unit.id,
      type: unit.type,
      name: unit.name
    };
    var meta = countyMeta(api.data, unit.county_fips);
    var routing = routingNote(unit, meta);
    var official = "";
    if (unit.official_website) {
      official += " Official website: " + unit.official_website;
    }
    if (unit.city_hall) {
      official += " City Hall: " + unit.city_hall.address + ", " +
        unit.city_hall.phone + ", " + unit.city_hall.hours + ".";
    }
    if (Array.isArray(unit.grant_routing) && unit.grant_routing.length) {
      official += " Grant-routing offices verified " + unit.as_of +
        " from the official city site are in the jurisdiction data" +
        " (grant_routing) and docs/mount-vernon-civicplus.md.";
    }
    setNote(
      unit.name + " (" + TYPE_LABELS[unit.type] + ", " + unit.county + " County, " + unit.state + "). " +
      HONESTY_LABEL + (routing ? " " + routing : "") + official);
  }

  // Called by the page when its own county filter changes, so the two
  // county controls never disagree. Does not notify (caller re-renders).
  api.setCounty = function (countyFips) {
    var countySelect = $("#jur-county");
    if (countySelect) countySelect.value = countyFips || "";
    if (!api.selected || api.selected.county_fips !== countyFips) api.selected = null;
    fillUnitOptions(countyFips || "");
    if (api.selected) {
      var unitSelect = $("#jur-unit");
      if (unitSelect) unitSelect.value = api.selected.jurisdiction_id;
    }
  };

  api.clear = function () {
    api.selected = null;
    var countySelect = $("#jur-county");
    if (countySelect) countySelect.value = "";
    fillUnitOptions("");
    setNote(HONESTY_LABEL);
  };

  function init() {
    var countySelect = $("#jur-county");
    var unitSelect = $("#jur-unit");
    if (!countySelect || !unitSelect) return;
    countySelect.addEventListener("change", function () {
      api.selected = null;
      fillUnitOptions(countySelect.value);
      var pageCounty = $("#county");
      if (pageCounty) pageCounty.value = countySelect.value;
      notify();
    });
    unitSelect.addEventListener("change", function () {
      selectUnit(unitSelect.value);
      notify();
    });
    setNote(HONESTY_LABEL);
    api.ready = fetch("./data/jurisdictions.json", { cache: "no-store" })
      .then(function (r) { if (!r.ok) throw Error("HTTP " + r.status); return r.json(); })
      .then(function (data) {
        var errors = validateJurisdictions(data);
        if (errors.length) throw Error(errors[0]);
        api.data = data;
        data.counties.forEach(function (c) {
          countySelect.appendChild(new Option(c.name + " County, " + c.state, c.county_fips));
        });
        // Honor a county the page already selected before data arrived.
        var pageCounty = $("#county");
        if (pageCounty && pageCounty.value) api.setCounty(pageCounty.value);
        return data;
      })
      .catch(function () {
        // Picker is an enhancement: catalog browsing must keep working.
        setNote("Jurisdiction list unavailable right now — county and program filters below still work. " + HONESTY_LABEL);
        return null;
      });
  }

  init();
})(typeof window !== "undefined" ? window : globalThis);
