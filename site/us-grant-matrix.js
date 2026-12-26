"use strict";
/* United States Grant Matrix module — i-CARE GODFirst Edition.
   Loads generated shards (data/us-grant-matrix/), filters by
   scope/category/search, opportunities first. Snapshot-first with
   optional Worker USA-route status check; eligibility is examples
   only, verify in NOFO. Listed/connected is not verified. */
const $ = (s) => document.querySelector(s);
const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const WORKER = "https://tri-state-grants-api.atphobia22.workers.dev";

let index = null, federal = null, stateCache = new Map(), shown = 24;

async function getJSON(url) {
  const r = await fetch(url, { cache: "no-store" });
  if (!r.ok) throw new Error(url + " " + r.status);
  return r.json();
}

function statusPill(r) {
  const map = {
    open: ["open", "Open" + (r.close_date ? " · closes " + r.close_date : "")],
    closing_soon: ["closing", "Closing soon · " + r.close_date],
    closed: ["closed", "Closed" + (r.close_date ? " · " + r.close_date : "")],
    pathway: ["pathway", "Pathway — check cadence " + (r.refresh_cadence_days || "—") + "d"],
    unavailable: ["unavail", "UNAVAILABLE — no official source registered yet"],
    verify: ["pathway", "Verify current notice"],
    program: ["pathway", "State program — deadline UNAVAILABLE" + (r.cadence ? " · " + r.cadence : "")],
  };
  const [cls, label] = map[r.status] || map.verify;
  return `<span class="pill ${cls}">${esc(label)}</span>`;
}

function card(r) {
  const scope = r.state === "US" || r.state === "FED" ? "Federal" : r.state;
  const link = r.source_url
    ? `<a class="action primary" href="${esc(r.source_url)}" target="_blank" rel="noopener">Official source</a>`
    : `<span class="small">No official URL registered — see notes.</span>`;
  const docs = r.documents_url && r.documents_url !== r.source_url
    ? ` <a class="action" href="${esc(r.documents_url)}" target="_blank" rel="noopener">Forms / guidance</a>` : "";
  return `<article class="grant-card">
    <div class="meta"><span class="pill">${esc(scope)}</span>
    <span class="pill">${esc(r.category_label || r.category || "")}</span>
    <span class="pill">${esc(r.layer.replace(/_/g, " "))}</span>${r.funding_label ? `<span class="pill">${esc(r.funding_label)}</span>` : ""}${statusPill(r)}</div>
    <h3>${esc(r.title || "Untitled source")}</h3>
    <p class="small">${esc(r.agency || "")}</p>
    <div class="details"><strong>Eligibility examples:</strong> ${esc(r.eligibility_examples || "Verify in NOFO")}<br>
    <strong>Verification:</strong> ${esc(r.verification_level)} (${esc(r.evidence_label)}) · <strong>Last checked:</strong> ${esc(r.last_checked || "—")}${r.next_check ? ` · <strong>Next check:</strong> ${esc(r.next_check)}` : ""}${r.layer === "state_program" ? `<br><strong>Deadline:</strong> ${esc(r.close_date || "UNAVAILABLE")} · <strong>Cadence:</strong> ${esc(r.cadence || "UNAVAILABLE")} · <strong>Eligible applicants:</strong> ${esc((r.eligible_applicants || []).join(", ") || "UNAVAILABLE")}${r.amount ? ` · <strong>Amount:</strong> ${esc(r.amount)}` : ""}` : ""}
    ${r.notes ? `<br>${esc(String(r.notes).slice(0, 420))}` : ""}
    ${r.source_url ? `<br><span class="small">${esc(r.source_url)}</span>` : ""}</div>
    <div class="toolrow">${link}${docs}</div></article>`;
}

async function recordsForScope(scope) {
  if (scope === "US") return federal.records;
  if (scope === "ALL") {
    // Federal + curated/state pathways summary: load federal plus every
    // state shard lazily in parallel (small shards, cached after).
    const shards = await Promise.all(index.states.map((s) => loadState(s.state_fips)));
    return federal.records.concat(...shards.map((d) => d.records));
  }
  const meta = index.states.find((s) => s.state === scope);
  if (!meta) return [];
  const shard = await loadState(meta.state_fips);
  // State view = state pathways/curated + federal opportunities & pathways.
  return shard.records.concat(federal.records);
}

async function loadState(fips) {
  if (!stateCache.has(fips)) {
    stateCache.set(fips, await getJSON(`./data/us-grant-matrix/states/${fips}.json`));
  }
  return stateCache.get(fips);
}

const RANK = { open: 0, closing_soon: 0, pathway: 1, verify: 2, unavailable: 3, closed: 4 };
async function render() {
  const scope = $("#usgm-scope").value, cat = $("#usgm-cat").value,
    q = $("#usgm-q").value.trim().toLowerCase(), sort = $("#usgm-sort").value;
  let list;
  try {
    list = await recordsForScope(scope);
  } catch (err) {
    $("#usgm-summary").textContent =
      "United States Grant Matrix data UNAVAILABLE for this view — reload, or browse the generated shards in the repository. " + err.message;
    $("#usgm-cards").innerHTML =
      `<div class="panel"><h3>Data UNAVAILABLE</h3><p class="small">The shard for this view failed to load. Missing data is UNAVAILABLE, never invented.</p></div>`;
    $("#usgm-more").hidden = true;
    return;
  }
  list = list.filter((r) =>
    (!cat || r.category === cat || r.category_label === cat) &&
    (!q || `${r.title} ${r.agency} ${r.category_label} ${r.state} ${r.funding_label || ""} ${r.layer} ${r.notes || ""}`.toLowerCase().includes(q)));
  if (sort === "deadline") {
    list.sort((a, b) => (a.close_date || "9999") < (b.close_date || "9999") ? -1 : 1);
  } else if (sort === "title") {
    list.sort((a, b) => String(a.title).localeCompare(String(b.title)));
  } else {
    list.sort((a, b) => (RANK[a.status] ?? 2) - (RANK[b.status] ?? 2) ||
      ((a.close_date || "9999") < (b.close_date || "9999") ? -1 : 1));
  }
  $("#usgm-cards").innerHTML = list.slice(0, shown).map(card).join("") ||
    `<div class="panel"><h3>No records match</h3><p class="small">Try clearing search/category. Missing data is UNAVAILABLE, never invented.</p></div>`;
  $("#usgm-more").hidden = shown >= list.length;
  const label = scope === "ALL" ? "federal + all 52 states" : scope === "US" ? "federal" : scope;
  $("#usgm-summary").textContent =
    `${list.length} United States Grant Matrix records (${label}). Opportunities first; pathways are doors to check. Eligibility examples only — verify in NOFO.`;
  $("#usgm-dashboard").href = scope.length === 2 && scope !== "US"
    ? `./dashboard.html#${scope}` : "./dashboard.html";
  if (scope.length === 2 && scope !== "US") history.replaceState(null, "", "#" + scope);
}

async function workerStatus(scope) {
  if (scope.length !== 2 || scope === "US") return;
  try {
    const r = await fetch(`${WORKER}/v1/usa/${scope}/opportunities?limit=1`);
    if (r.ok) {
      const d = await r.json();
      $("#usgm-summary").textContent +=
        ` Live Worker route connected for ${scope} (${d.total} aggregated; eligibility_verified: ${d.eligibility_verified}).`;
    } else {
      $("#usgm-summary").textContent +=
        ` Live Worker route UNAVAILABLE for ${scope} (${r.status}) — showing the dated snapshot.`;
    }
  } catch (_) {
    $("#usgm-summary").textContent +=
      ` Live Worker route UNAVAILABLE for ${scope} — showing the dated snapshot.`;
  }
}

async function init() {
  try {
    [index, federal] = await Promise.all([
      getJSON("./data/us-grant-matrix/index.json"),
      getJSON("./data/us-grant-matrix/federal.json"),
    ]);
    $("#st-records").textContent = index.totals.records_total.toLocaleString();
    $("#st-fed").textContent = index.totals.federal_opportunities.toLocaleString();
    $("#st-path").textContent = index.totals.state_pathways.toLocaleString();
    $("#st-cur").textContent = index.totals.curated_programs.toLocaleString();
    $("#st-stateprog").textContent = (index.totals.state_programs || 0).toLocaleString();
    const scopeSel = $("#usgm-scope");
    for (const s of index.states) {
      scopeSel.appendChild(new Option(`${s.state_name} (${s.state})`, s.state));
    }
    const cats = new Map(index.categories.map((c) => [c.id, c.label]));
    for (const [id, label] of [["water_srf","Water / wastewater SRF"],["water_quality_grant","Water quality grant"],["housing_cdbg","Housing / CDBG"],["hazard_mitigation","Hazard mitigation / resilience"],["historic_preservation","Historic preservation"],["rural_community","Rural / community development"]]) cats.set(id, label);
    for (const r of federal.records) if (r.category) cats.set(r.category, r.category_label || r.category);
    for (const [id, label] of [...cats.entries()].sort((a, b) => a[1].localeCompare(b[1]))) {
      $("#usgm-cat").appendChild(new Option(label, id));
    }
    $("#usgm-states").innerHTML = index.states.map((s) =>
      `<button type="button" data-state="${esc(s.state)}">${esc(s.state_name)} (${esc(s.state)})<br><span class="small">${s.registered_pathways} pathways${s.state_programs ? " · " + s.state_programs + " state programs" : ""}${s.curated_programs ? " · " + s.curated_programs + " curated" : ""}</span></button>`).join("");
    for (const b of document.querySelectorAll("#usgm-states button")) {
      b.addEventListener("click", async () => {
        scopeSel.value = b.dataset.state; shown = 24;
        await render(); workerStatus(b.dataset.state);
        $("#usgm-find").scrollIntoView({ behavior: "smooth" });
      });
    }
    const hash = location.hash.replace("#", "").toUpperCase();
    if (index.states.some((s) => s.state === hash)) scopeSel.value = hash;
    for (const id of ["usgm-q", "usgm-scope", "usgm-cat", "usgm-sort"]) {
      $("#" + id).addEventListener(id === "usgm-q" ? "input" : "change", async () => {
        shown = 24; await render(); workerStatus(scopeSel.value);
      });
    }
    $("#usgm-more").addEventListener("click", () => { shown += 24; render(); });
    await render();
    workerStatus(scopeSel.value);
  } catch (err) {
    $("#usgm-summary").textContent =
      "United States Grant Matrix data UNAVAILABLE — reload, or browse the generated shards in the repository. " + err.message;
    console.error(err);
  }
}
init();
