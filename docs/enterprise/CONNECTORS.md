# i-CARE GODFirst Edition — Connectors: registry-driven source architecture

Complete guide to how the i-CARE GODFirst Edition platform (Tri-State Grant Matrix) connects to federal and
state funding sources. Decision record:
[`docs/adr/0004-registry-driven-connectors.md`](../adr/0004-registry-driven-connectors.md).

**Mission rules that govern everything below** (Anthony's standing rules):

- **God First, opportunities first, all welcome.** Lead with opportunity;
  serve every person and every jurisdiction equally.
- **A catalog/API listing is not verified eligibility.** Only the awarding
  agency's current notice and guidance determine eligibility. Every
  opportunities payload is discovery information with
  `eligibility_verified: false` semantics.
- **Provenance labels:** `OBSERVED` (directly fetched from the official
  source), `DERIVED` (computed from observed data, method stated),
  `SCENARIO` (hypothetical/modelled, never presented as fact),
  `UNAVAILABLE` (missing/not-connected/failed — never zero, never invented).
- **Zero-dollar production:** static snapshots on Cloudflare Pages + thin
  Worker/D1 + GitHub Actions. No paid services, no payment method. FastAPI/
  Postgres is a reference/self-host shape only, never production.
- **Main is shared; a state branch carries only that state's package.**

Current state (2026-12-25): source registry live with **728 entries + 34
federal entries**; lighthouses page live; Worker **v2.2.1 → v2.3.0** adding
`/v1/usa/...` routes with `/api/...` alias; D1 `source_evidence` via
migration `0002`; sync gated by `SYNC_ADMIN_TOKEN` (unset ⇒ 503
`UNAVAILABLE`); SAM.gov not-connected pending Anthony's key.

---

## 1. Architecture

```mermaid
flowchart TD
    subgraph Registry["data/registry/ — manifests (config, names only, no secrets)"]
        FED["federal manifest<br/>34 entries"]
        ST["per-state manifests<br/>52 jurisdictions, 728 entries"]
    end

    subgraph Runtimes["Connector runtimes — one contract: fetch → normalize → write_evidence"]
        WJS["Worker JS connectors<br/>no-auth APIs: Grants.gov,<br/>OpenFEMA, USASpending, Census"]
        PY["Python connectors<br/>scripts/connectors/<br/>keyed APIs + heavy normalization"]
        GEN["Generic fallback connector<br/>manifest-only: link, metadata,<br/>reachability evidence"]
    end

    subgraph Evidence["Evidence layer"]
        D1[("D1 source_evidence<br/>migration 0002")]
        SNAP["Committed snapshots<br/>site/data/connectors/*.json"]
    end

    subgraph Serving["Zero-dollar serving"]
        PAGES["Cloudflare Pages<br/>static site + snapshots"]
        WORKER["Worker tri-state-grants-api v2.3.0<br/>/v1/usa/{state}/... + /api alias"]
    end

    ACTIONS["GitHub Actions<br/>usa-source-refresh, every 6h<br/>secrets: FED_* / STATE_*_*"]
    ADMIN["Anthony (admin)<br/>POST /api/sync/{source_id}<br/>SYNC_ADMIN_TOKEN"]
    VISITOR["Visitor browser<br/>read-only, no keys, ever"]

    FED --> WJS & PY & GEN
    ST --> WJS & PY & GEN
    ACTIONS -->|"runs on schedule"| PY
    ACTIONS -->|"commits changed snapshots<br/>(never [skip ci])"| SNAP
    WJS --> D1
    PY --> SNAP
    GEN --> SNAP
    SNAP --> PAGES
    SNAP --> WORKER
    D1 --> WORKER
    ADMIN -->|"token-gated; unset secret ⇒ 503"| WORKER
    PAGES --> VISITOR
    WORKER --> VISITOR
```

Reading the diagram:

- **Manifests declare; connectors execute; evidence records; snapshots and
  the Worker serve.** No layer invents data the layer below did not observe.
- The browser only ever reads public, read-only surfaces. No secret, key, or
  token exists in browser JS — by design, not by obfuscation.
- The single write path into the Worker is the admin sync route. Everything
  else is a committed snapshot (reviewable in git history) or a D1 evidence
  row written by a connector run.

---

## 2. Manifest schema

Schema: `tristate.connector-registry.v1`, machine-readable at
`schemas/connector-manifest.schema.json`. Layout:

- **Federal:** one file per source, `data/registry/federal/<slug>.json`
  (34 sources), each a wrapper (`schema`, `manifest_type: federal_source`,
  `generated_at`, `as_of`, `honesty`) around one flat source object.
- **States:** one file per jurisdiction, `data/registry/states/<XX>.json`
  (52 jurisdictions), wrapper (`manifest_type: state_sources`, `counts`)
  around a `sources` array of the same flat source objects.
- `data/registry/index.json` aggregates counts by connector, connection
  status, verification level, and evidence label.

Flat source fields (all required; `registry_url`/`verified_live_date`/
`env_key_name` may be null):

| Field | Meaning |
|---|---|
| `source_id` | Stable unique id: `us-fed-<slug>` federal, `us-<xx>-<slug>` state (e.g. `us-fed-sam-gov-assistance-listings`, `us-ga-energy`). Never reused after retirement. |
| `jurisdiction_code` / `jurisdiction_fips` | `US`/`00` federal; else USPS code + two-digit FIPS (`GA`/`13`, `IN`/`18`). |
| `category` | One of: `grants_spoc`, `emergency_management`, `housing_community`, `transportation`, `environment_water`, `agriculture`, `education`, `health_human_services`, `economic_development`, `library_archives`, `energy`, `broadband`, `governor_legislature`, `open_data`. New categories need a registry-wide decision. |
| `name` | Official name as the agency styles it. |
| `base_url` | Connector/doorway base URL (https, no keys in query strings ever). |
| `registry_url` | Official registry/landing URL, or null. |
| `auth_type` | `none` \| `api_key` \| `oauth2`. |
| `env_key_name` | **Name only** of the secret env var (e.g. `FED_SAM_GOV_API_KEY`), or null. A value here is a credential exposure: revoke/rotate, don't just delete. |
| `refresh_hours` | Per-source cadence; the 6-hour workflow refreshes whatever is due. Slow/manual sources use larger values (e.g. 24, 168). |
| `target_tables` | Where normalized output lands, e.g. `["ProgramCatalog", "SourceEvidence"]`, `["FundingOpportunity", "SourceEvidence"]`, or `["SourceEvidence"]` for doorway-only sources. |
| `connector` | Adapter id: `grants_gov` \| `openfema` \| `usaspending` \| `census` \| `generic_rest` \| `generic_csv` \| `generic_rss` \| `manual_review`. |
| `verification_level` | `connected` \| `listed` \| `unavailable` — see §7 ladder. |
| `evidence_label` | `OBSERVED` \| `DERIVED` \| `UNAVAILABLE` for the registry claim itself (`connected`⇒OBSERVED, `listed`⇒DERIVED, `unavailable`⇒UNAVAILABLE). |
| `connection_status` | `ready_no_auth` \| `not_connected` \| `manual_review` \| `unavailable`. |
| `supplemental` | `true` for real agencies outside the standard category grid (e.g. Georgia DBHDD); they supplement, never silently replace, the category primary. |
| `official` | `true` only for the agency's own domain. |
| `discovered_via` | Method + date the entry was found/checked, for audit. |
| `verified_live_date` | Date the official page was opened and confirmed, or null. |
| `notes` / `registry_notes` | Opportunity summary, coverage, honesty caveat (listing ≠ eligibility), cross-references. |

Example (federal, keyed, not yet connected — abridged from the staged
`data/registry/federal/sam_gov.json`):

```json
{
  "schema": "tristate.connector-registry.v1",
  "manifest_type": "federal_source",
  "as_of": "2026-12-25",
  "source_id": "us-fed-sam-gov-assistance-listings",
  "jurisdiction_code": "US",
  "jurisdiction_fips": "00",
  "category": "grants_spoc",
  "name": "SAM.gov Assistance Listings",
  "base_url": "https://api.sam.gov/",
  "registry_url": "https://sam.gov/",
  "auth_type": "api_key",
  "env_key_name": "FED_SAM_GOV_API_KEY",
  "refresh_hours": 24,
  "target_tables": ["ProgramCatalog", "SourceEvidence"],
  "connector": "generic_rest",
  "verification_level": "listed",
  "evidence_label": "DERIVED",
  "connection_status": "not_connected",
  "supplemental": false,
  "official": true,
  "verified_live_date": null
}
```

Validation (schema + builder): unique `source_id`s; `env_key_name` matches
`^(FED|STATE_[A-Z]{2})_[A-Z0-9_]+$` or is null; no field contains a secret
value; `verification_level` rises only on evidence (§7).

---

## 3. Adding a source (config drop-in)

### 3.1 Add a federal source

1. **Verify the entity first.** Open the agency's official page. Confirm the
   name, domain, and that it is a real funding doorway. Record method/date
   in `discovered_via`. If you cannot open it, the entry is `listed` at best
   with `verified_live_date: null` — never guess.
2. **Check for duplicates** (§8): search all manifests for the domain and
   for name variants. One canonical entry per doorway; aliases go in
   `notes`, not in a second entry.
3. **Append the entry** to `data/registry/federal/<slug>.json` with
   `source_id: us-fed-<slug>`. Choose the connector:
   - documented no-auth public API → its named adapter (`grants_gov`,
     `openfema`, `usaspending`, `census`) or `generic_rest`/`generic_csv`/
     `generic_rss`, `connection_status: ready_no_auth`;
   - keyed API → `generic_rest` (or a named adapter) + `auth_type: api_key`
     + `env_key_name: FED_<NAME>_API_KEY`, `connection_status:
     not_connected` until Anthony adds the secret;
   - no API → `manual_review`. This is a first-class outcome, not a failure.
4. **If a new adapter is needed**, implement `fetch → normalize →
   write_evidence` in the runtime the manifest declares, with tests against
   recorded fixtures. Never test against a mock and call it verified — a
   check against a mock proves nothing; label fixture results as such.
5. **Run the refresh locally / via workflow_dispatch**, inspect the
   `SourceEvidence` row and snapshot diff, confirm labels are honest.
6. **Land on `main`** (federal/shared work). Snapshot commits must not carry
   `[skip ci]`.

### 3.2 Add a state source

Same steps, with state rules:

1. Entry goes in the `sources` array of `data/registry/states/<XX>.json`,
   `source_id: us-<xx>-<slug>`, secret names `STATE_<XX>_<NAME>_API_KEY`.
2. **Branch rule:** a state branch carries **only** that state's package
   (its manifest + any state-specific adapter). Shared contract/route/builder
   changes land on `main` first; the state branch rebases onto them.
3. Every state gets the same categories and the same routes — equal
   capability. A state with fewer connected APIs shows more `manual_review`/
   `UNAVAILABLE` evidence; it never gets a lesser page shape.
4. Supplemental entities (real agencies outside the standard category grid,
   e.g. Georgia DBHDD for health) are added as entries with their true
   category and a `notes` line saying they supplement the grid — they do
   not silently replace the category's primary entry.

### 3.3 What "done" means

A source is done when: manifest entry validates; connector (or `manual_review`
fallback) runs; evidence row exists with an honest label; snapshot diff is
reviewed; routes serve it; and the entry's `verification_level` matches the
evidence — no higher.

---

## 4. Connector runtimes

One contract, three executors. Every adapter implements:

```
fetch(manifest_entry)        -> raw payload + fetch metadata (status, time, URL)
normalize(raw)               -> opportunity/source records in the shared shape
write_evidence(result)       -> SourceEvidence row/snapshot entry
```

`SourceEvidence` fields: `source_id`, `fetched_at` (UTC ISO-8601),
`status` (`ok` \| `error` \| `unavailable` \| `not_connected`),
`provenance` (`OBSERVED`/`DERIVED`/`SCENARIO`/`UNAVAILABLE`), `record_count`,
`payload_sha256` (where a payload exists), `http_status`, `error` (verbatim
upstream message, secrets redacted), `connector` (runtime + adapter),
`as_of` for the snapshot it fed.

| Runtime | Runs where | Use for | Secrets | Examples |
|---|---|---|---|---|
| **Worker JS** | Cloudflare Worker, at sync/request time | Documented **no-auth** public APIs; small, fast, cacheable responses | None. Ever. If it needs a key, it is not a Worker JS connector. | Grants.gov `search2`/`fetchOpportunity`, OpenFEMA, USASpending, Census |
| **Actions Python** | GitHub Actions, `scripts/connectors/run_refresh.py`, every 6h | Keyed APIs, bulk downloads, heavy normalization, snapshot building | `FED_*` / `STATE_<XX>_*` from Actions secrets | SAM.gov (once keyed), state portals with keys, bulk CSV/JSON feeds |
| **Generic fallback** | Actions builder | Sources with no API: official link + metadata + reachability check | None | Most state agency doorways (GEFA, DCA, DBHDD today) |

Rules for all runtimes:

- **Fail honest.** Timeout, 4xx/5xx, schema change, or missing secret ⇒
  evidence `status: error|unavailable|not_connected`, provenance
  `UNAVAILABLE`, prior snapshot retained and labeled with its original
  `as_of`. Never serve stale as fresh; never fabricate a record to fill a
  gap.
- **Respect upstream limits and terms.** Honor documented rate limits,
  `Retry-After`, and attribution requirements (e.g. Grants.gov API
  attribution notice). Back off; the 6-hour cadence is a ceiling, not a
  quota to spend.
- **No scraping around access controls.** If a source requires auth we don't
  have, it is `not_connected` until Anthony provides credentials through
  the secrets channel. Public pages may be link-checked; login walls are
  not bypassed.
- **Redact secrets from logs/evidence.** URLs with `api_key=` query params
  (SAM.gov style) must never be logged or stored with the key present.

---

## 5. Routes

Canonical versioned routes on the Worker; `/api/...` is an alias of the
`/v1/...` shape (same handlers, same payloads). `{state}` is a lowercase
USPS code or `us` for federal. All reads are public and read-only.

| Route | Method | Auth | Returns |
|---|---|---|---|
| `/v1/usa/{state}/overview` | GET | none | Jurisdiction summary: source counts by category/verification level, evidence freshness (`as_of` per source), provenance labels. Alias: `/api/usa/{state}/overview`. |
| `/v1/usa/{state}/opportunities` | GET | none | Normalized opportunity records from connected connectors + doorway links from `manual_review` sources. Carries `eligibility_verified: false` semantics and agency-notice disclaimer. Alias: `/api/usa/{state}/opportunities`. |
| `/v1/usa/{state}/sources` | GET | none | Registry entries for the jurisdiction with connector type, verification level, last evidence status/`as_of`. Alias: `/api/usa/{state}/sources`. |
| `/api/sync/{source_id}` | POST | `SYNC_ADMIN_TOKEN` | Triggers one source's connector (Worker JS sources immediately; Actions Python sources are queued/reported as scheduled — the response says which). Unset secret ⇒ **503 `UNAVAILABLE`**. Wrong/missing token ⇒ 401. Unknown `source_id` ⇒ 404. |
| `/version`, `/readyz`, existing `/v1/...` | GET | none | Unchanged from v2.2.1; v2.3.0 reports the new version string. |

Payload conventions: every response carries `as_of`, `source_version`, and
per-record provenance; missing values are `null` with an `UNAVAILABLE`
label/reason, never `0` or `""` dressed as data. Errors are JSON with a
stable `error` code and a human message; no stack traces, no secret hints.

---

## 6. Sync admin + token setup

`POST /api/sync/{source_id}` is the only write route. It exists so Anthony
can force one source to refresh without waiting for the 6-hour cycle.

**Protection model**

- Token lives only as the Worker secret `SYNC_ADMIN_TOKEN`.
- **Unset ⇒ 503 `UNAVAILABLE`** for every sync call. The route is closed by
  default; there is no default or fallback token.
- Callers send `Authorization: Bearer <token>`. Comparison is constant-time;
  failures return 401 without revealing whether the source exists.
- The token is never in the repo, a manifest, `.env` committed anywhere, or
  browser JS. `.env.example` carries the **name only**, empty value.

**Setup (Anthony's step — agents do not set this secret):**

```bash
# From the cloudflare/ directory of a local checkout, signed in as Anthony:
npx wrangler secret put SYNC_ADMIN_TOKEN
# Paste a long random value at the prompt. It is stored encrypted by
# Cloudflare and is not readable back — keep the original in your vault.
```

Then verify: `POST /api/sync/us-fed-grants-gov-search` with the bearer token
returns a sync result; without it, 401; before setup, 503. To rotate, run
`wrangler secret put` again with a new value; to disable sync entirely,
`npx wrangler secret delete SYNC_ADMIN_TOKEN` (route returns to 503).

**External-provider credentials in the Worker:** federated bindings only
(see `SECURITY.md`). No provider API key, GitHub token, or Cloudflare API
token is stored as a Worker secret. Keyed source APIs run in Actions
Python instead; that split is deliberate.

---

## 7. Refresh cadence and free limits

- **Cadence:** every **6 hours** (`usa-source-refresh` Actions workflow:
  schedule + manual `workflow_dispatch`), plus Anthony-triggered single
  source syncs. Per-source `refresh_hours` in the manifest may slow a
  source down; nothing refreshes faster than the workflow without a budget
  justification.
- **Snapshot commits:** only when `site/data/connectors/` actually changes;
  commit messages never contain `[skip ci]` (Cloudflare Pages honors it and
  would skip the deploy — the 2026-12-24 stale-snapshot root cause).
  Concurrency guard prevents overlapping refresh runs.
- **Free-tier budget discipline:** the design assumes Cloudflare Pages/
  Worker/D1 free tiers and GitHub Actions free minutes, with **no payment
  method** attached, so overage degrades to `UNAVAILABLE` rather than
  billing. Exact current limits must be re-verified against provider docs
  before raising cadence or adding a chatty connector; this guide does not
  hard-code quota numbers that providers can change.
- **Upstream budgets:** each adapter documents its provider limit in
  `rate_limit_note`. Keyed APIs with small daily quotas (SAM.gov personal
  keys are the known example) get batched, cached, 6-hourly calls — never
  per-visitor calls.
- **Freshness honesty:** every page/payload shows `as_of`. A source whose
  last evidence is old or failed says so; the UI never implies real-time.

---

## 8. Evidence and verification ladder

Two orthogonal label sets; both are shown, neither is inflated.

**Provenance** (per fact/record): `OBSERVED` → fetched from the official
source in a recorded run. `DERIVED` → computed from observed inputs, method
stated. `SCENARIO` → hypothetical, clearly fenced. `UNAVAILABLE` → missing,
failed, or not-connected, with reason.

**Verification level** (per registry entry):

| Level | Means | Evidence required |
|---|---|---|
| `unavailable` | Entry known but currently unreachable/not-connected | Failed/absent evidence row with reason |
| `listed` | Real official doorway recorded in the registry | Manifest entry with official domain; page not yet independently confirmed live, or confirmed only at registry build |
| `connected` | A connector successfully fetches/normalizes from it | `SourceEvidence` with `status: ok`, hash/count, timestamp |
| (dated check) | A human/agent opened the official page and confirmed identity/content — recorded as `verified_live_date`, orthogonal to the three levels above | Dated check in `discovered_via`/`verified_live_date` |

Ladder rules:

- Levels only rise on evidence; a connector regression drops the served
  status to its last honest state with `as_of` shown.
- **No level means "eligibility verified."** Even a dated live check verifies
  the doorway, not any applicant's eligibility, deadline, or award.
- Reachability (HTTP 200) alone is `connected` evidence for the generic/manual-review
  connector; it does not verify deadlines, amounts, or eligibility text.

**No-duplicate protocol**

1. Before adding: search every manifest for the `domain`, then for name
   variants/abbreviations (e.g. "GEFA" vs "Georgia Environmental Finance
   Authority").
2. One canonical entry per official doorway. Sub-programs live in `notes`
   or, if they are distinct doorways with distinct URLs, as entries whose
   `notes` cross-reference the parent id.
3. Federal vs state overlap (e.g. a state page describing a federal
   program): the federal entry is canonical for the program; the state
   entry is canonical for the state doorway; each notes the other. Neither
   duplicates the other's records.
4. Duplicates found later: merge into the older id, retire the newer id
   (never reuse it), and record the merge in `notes`. Snapshot/evidence
   history stays under the surviving id.

---

## 9. Claim-by-claim verification of the proposal

Checked 2026-12-25. "Record" = the project record supplied with this work
(registry build + Anthony's directives); "re-verified" = independently
checked for this guide.

| # | Proposal claim | Verdict | Basis |
|---|---|---|---|
| 1 | Georgia GEFA (`gefa.georgia.gov`) is a real state energy doorway | **Confirmed** — already in registry as `us-ga-energy` (category `energy`) | Registry shard GA (13), read for this guide; entity per project record |
| 2 | Georgia DCA (`dca.georgia.gov`) is the housing/community doorway | **Confirmed** — already in registry as `us-ga-housing-community` | Registry shard GA (13), read for this guide |
| 3 | Georgia DBHDD (`dbhdd.georgia.gov`) belongs in the GA package (health) | **Confirmed as supplemental** — staged GA manifest carries it as `us-ga-dbhdd-health-human-services` (`supplemental: true`, `manual_review`, `verified_live_date: 2026-12-25`) alongside the 14 registry entries (health primary remains DPH, `dph.georgia.gov`); GA counts: 14 registry + 1 supplemental = 15 sources | Staged `data/registry/states/GA.json`, read for this guide |
| 4 | Grants.gov search API needs no auth | **Confirmed** — `search2` and `fetchOpportunity` require no authentication/API key | Grants.gov API guide (grants.gov/api/api-guide), re-verified 2026-12-25. Note: other/newer Grants.gov APIs may require keys; only these two are claimed no-auth |
| 5 | SAM.gov API requires an `api_key` | **Confirmed** — every call carries `api_key`; personal keys have small daily limits | GSA SAM.gov API documentation as summarized in multiple 2026 guides, re-verified 2026-12-25; exact quota to re-confirm at connect time. Status here: **not-connected**, `FED_SAM_GOV_API_KEY` unset |
| 6 | EPA WIFIA is a federal manifest source | **Confirmed as manifest source** — real EPA federal credit program for water/wastewater infrastructure (epa.gov/wifia); loan/credit assistance, not a grant — manifest `notes` must say so. No public no-auth API claimed; `manual_review` connector unless/until one is documented | EPA WIFIA pages, re-verified 2026-12-25; federal registry already carries EPA grants/SRF (`us-fed-epa-grants-srf`) — WIFIA is a distinct doorway, cross-reference, don't duplicate |
| 7 | USDA Rural Development is a federal manifest source | **Confirmed** — already in registry as `us-fed-usda-rural-development` (`rd.usda.gov`, `listed`) | Federal registry (34 entries), read for this guide; USDA RD program pages re-verified 2026-12-25 |
| 8 | FastAPI/Postgres backend | **Divergence (deliberate)** — reference/self-host only, **not production**. Production is Pages + Worker/D1 + Actions at $0 | ADR 0004, Alternative A |
| 9 | Unified `/api/usa/{state}/...` routes | **Adopted with versioning** — canonical `/v1/usa/{state}/overview\|opportunities\|sources`, `/api/...` alias, Worker v2.3.0 | Project record (Worker 2.2.1 → 2.3.0) |
| 10 | `POST /api/sync/{source_id}` admin + 6h refresh | **Adopted** — `SYNC_ADMIN_TOKEN` Worker secret, unset ⇒ 503 `UNAVAILABLE`; 6h Actions workflow, no `[skip ci]` on snapshot commits | Project record; `[skip ci]` root cause 2026-12-24 |
| 11 | Registry scale: 728 state entries + 34 federal; lighthouses live | **Per project record**; federal 34 and GA 14 spot-read for this guide. Full 728 count not independently recounted here | Project record + spot reads |
| 12 | OpenFEMA / USASpending / Census as no-auth Worker JS connectors | **Per project record** (adapter assignment). Auth terms not independently re-verified for this guide — re-check each provider's docs before first production call and record in `rate_limit_note` | Project record |
| 13 | D1 `source_evidence` migration `0002` | **Per project record** (companion work piece); this guide documents the contract it must satisfy (§4) | Project record |

---

## 10. Honest limits

- **Discovery, not determination.** This system finds doorways and
  opportunities. It does not determine eligibility, predict awards, or
  replace the agency notice, a grants officer, or legal/financial advice.
- **Freshness is hours, not seconds.** 6-hour refresh + snapshot deploys.
  A deadline that moved an hour ago will not be reflected; `as_of` says so.
- **Coverage is uneven by nature.** States/agencies with public APIs get
  `connected` evidence; the rest are honest `manual_review`/`listed` doorways.
  Equal page shape ≠ equal upstream data.
- **Keyed sources wait on keys.** SAM.gov and any `STATE_<XX>_*` keyed
  source stay `not_connected`/`UNAVAILABLE` until Anthony supplies secrets
  through Actions/Worker/vault channels. No mock data fills the gap.
- **Free tiers are a budget, not a guarantee.** Provider limit changes can
  force slower cadence or fewer connected sources; degradation is labeled
  `UNAVAILABLE`, and no payment method exists to silently absorb overage.
- **Upstream truth can change.** Agencies move pages, rename programs, and
  close NOFOs. Evidence timestamps and hashes make changes visible; they
  do not prevent them.
- **No user accounts, no private data.** Pipeline records stay in the
  visitor's browser (see `SECURITY.md`). Connectors fetch public source
  data only.
