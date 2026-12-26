# ADR 0004 — i-CARE GODFirst Edition: registry-driven connectors on the zero-dollar stack

- **Status:** Accepted (2026-12-25)
- **Deciders:** Anthony John Tucker (owner); implemented by contributors/agents
  only within the scope he names
- **Supersedes:** none. Extends the existing static-snapshot + Worker/D1
  architecture; does not replace it.
- **Companion guide:** [`docs/enterprise/CONNECTORS.md`](../enterprise/CONNECTORS.md)

## Context

The i-CARE GODFirst Edition platform (Tri-State Grant Matrix) serves grant discovery for the Ohio–Wabash River
Valley and, through the source registry, every U.S. state. As of 2026-12-25
the live system is:

- a **source registry** of 728 entries plus 34 federal entries, and a live
  "lighthouses" page built from it;
- **static snapshots** served by Cloudflare Pages;
- a **thin Cloudflare Worker + D1** layer (`tri-state-grants-api`, v2.2.1,
  moving to v2.3.0 with `/v1/usa/...` routes and an `/api/...` alias);
- **GitHub Actions** for scheduled refresh/build work;
- a hard **zero-dollar** constraint: no paid services, no payment method on
  file for free tiers.

Anthony proposed a registry-driven connector architecture:

- declarative manifests under `data/registry/` (federal + per-state);
- a base adapter contract — `fetch` / `normalize` / `write_evidence` —
  producing `SourceEvidence` records;
- unified routes `/api/usa/{state}/overview|opportunities|sources`;
- an admin `POST /api/sync/{source_id}`;
- a 6-hour refresh cadence;
- `.env.example` naming: `FED_*` for federal keys, `STATE_<XX>_*` per state;
- secrets in a vault / GitHub Actions secrets, **never** in browser JS.

The question this ADR answers: how to adopt that proposal **without**
abandoning the zero-dollar stack that already works, and without inventing a
second production system to operate.

Standing rules that bind this decision (Anthony's, non-negotiable):

- **God First, opportunities first, all welcome.** The system leads with
  opportunity and serves every person; it does not gatekeep.
- **A catalog or API listing is not verified eligibility.** Only the awarding
  agency's current notice (NOFO/FOA) and guidance determine eligibility.
- **Provenance labels everywhere:** `OBSERVED` / `DERIVED` / `SCENARIO` /
  `UNAVAILABLE`. Missing data is `UNAVAILABLE`, never zero, never invented.
- **Main is shared; a state branch carries only that state's package.**
  Shared contracts, adapters, and routes land on `main`; per-state manifests
  and state-specific connectors are the only state-branch content.
- **Evidence over theater.** A successful fetch, a green check, or a rendered
  page is not proof of eligibility, coverage, or a live deadline.

## Decision

Adopt the registry-driven connector model, implemented on the existing
zero-dollar stack:

1. **Manifests are the registry.** Each source is declared once in a manifest
   under `data/registry/` (federal manifest + one manifest per state, 52
   jurisdictions: 50 states + DC + PR/territories as registered). A manifest
   names the source, its official URL/domain, category, connector type,
   auth mode, and the **name** (never the value) of any secret it needs.
   Adding a source is a config drop-in, not a code change, whenever an
   existing connector type fits.

2. **One adapter contract, two runtimes.**
   - **Worker JS connectors** for no-auth public APIs that are safe and cheap
     to call at request/sync time: Grants.gov, OpenFEMA, USASpending, Census.
   - **Python connectors in `scripts/connectors/`** run by GitHub Actions for
     everything else: keyed APIs, heavier normalization, snapshot building.
   - A **generic fallback connector** (manifest-only: link + metadata +
     reachability evidence) covers sources with no API, so every registry
     entry is represented honestly instead of dropped.
   - Every connector implements `fetch → normalize → write_evidence` and
     emits `SourceEvidence` (source id, fetched-at, status, provenance label,
     hash/counts where applicable, error/`UNAVAILABLE` reason when not).

3. **Unified routes on the Worker.** v2.3.0 adds
   `GET /v1/usa/{state}/overview|opportunities|sources` with `/api/usa/...`
   as an alias, plus admin-only `POST /api/sync/{source_id}`. Reads are
   public and read-only; the sync route is the only write path and is
   token-gated (below).

4. **Evidence lands in D1 and in snapshots.** Migration `0002` adds the
   `source_evidence` table. Actions-built snapshots under
   `site/data/connectors/` remain the durable, reviewable record that Pages
   serves; D1 holds the Worker's queryable evidence/index layer. Neither is
   presented as an eligibility determination.

5. **Sync is admin-only and fails honest.** `POST /api/sync/{source_id}`
   requires the `SYNC_ADMIN_TOKEN` Worker secret. If the secret is unset,
   the route returns **503 `UNAVAILABLE`** — it never runs open, and it never
   pretends a sync happened. Setting the secret is Anthony's step
   (`wrangler secret put SYNC_ADMIN_TOKEN`); the value never enters the repo,
   a manifest, or browser JS.

6. **Refresh every 6 hours, for free.** A scheduled GitHub Actions workflow
   (`usa-source-refresh`, prepared separately because workflow files cannot
   be pushed through the GitHub App) runs the Python connectors and the
   snapshot builder, and commits changed snapshots **without** `[skip ci]`
   so Cloudflare Pages actually deploys them. (Root cause on record,
   2026-12-24: bot commits ending in `[skip ci]` are honored by Cloudflare
   Pages, which silently froze snapshot deploys. That suffix is banned on
   snapshot commits.)

7. **Secrets by name only.** `.env.example` lists names with empty values:
   `FED_*` (e.g. `FED_SAM_GOV_API_KEY`), `STATE_<XX>_*` per state, and
   `SYNC_ADMIN_TOKEN`. Real values live only in GitHub Actions secrets,
   Worker secrets, or Anthony's vault. SAM.gov is **not-connected** until
   Anthony supplies a key through that channel; until then its evidence is
   `UNAVAILABLE` with reason `not-connected`, not faked.

8. **FastAPI/Postgres is reference/self-host only.** The proposal's
   FastAPI + Postgres shape is kept as a documented reference implementation
   for anyone who wants to self-host with their own infrastructure. It is
   **not** production, is not deployed by this project, and must not be
   described as the live system.

## Alternatives considered

### A. FastAPI + Postgres as production — rejected

- **Cost:** a always-on Python service plus a managed Postgres needs a paid
  host or a home server with uptime obligations. The project rule is
  zero-dollar with no payment method; a production database server breaks it.
- **Operations:** patching, backups, TLS, monitoring, and abuse handling for
  a public API become Anthony's unpaid job. The current stack (Pages +
  Worker + D1 + Actions) has no server to babysit.
- **No capability gain for the mission:** the workload is read-mostly
  discovery over slowly changing public data. Static snapshots + a thin
  Worker serve it faster and cheaper than a database-backed app server.
- **Lock-in/ownership:** standard open code on free tiers he owns outright
  beats a bespoke deployment. FastAPI remains welcome as a self-host
  reference (Decision §8), where the operator knowingly accepts the cost.

### B. Hardcoded per-state / per-source routes — rejected

- 52 jurisdictions × growing sources means route code multiplies; every new
  state becomes a code review instead of a manifest drop-in.
- Hardcoding invites drift: one state's route quietly behaves differently
  from another's, breaking the "equal capability for every state" rule.
- The registry already exists (728 + 34 entries). Routes should read it, not
  duplicate it in code.

### C. Browser-side fetching with embedded keys — rejected outright

- Any key in browser JS is public. Secrets never ship to the browser; the
  browser only reads public snapshots and public read-only routes.
- Client-side fetching also makes evidence non-reproducible: what one
  visitor saw cannot be hashed, reviewed, or corrected.

### D. Do nothing (registry as static list only) — rejected

- A list without connectors/evidence goes stale silently. The evidence
  ladder (listed → connected → verified-live) is what keeps the registry
  honest; connectors are how entries climb it.

## Consequences

**Positive**

- Adding a state or federal source is usually a manifest edit + evidence
  run, reviewable in a diff, identical in shape for every jurisdiction.
- Zero marginal cost: Pages, Worker, D1, and Actions free tiers carry the
  whole design; no card, no paid API, no server.
- Provenance is structural: every connector run writes `SourceEvidence`
  with an honest label, including failures (`UNAVAILABLE` + reason).
- The public surface stays read-only; the single write route is token-gated
  and closed by default (503 until Anthony sets the secret).

**Negative / accepted costs**

- Freshness is bounded by the 6-hour cadence and free-tier limits; this is
  a discovery tool, not a real-time alerting system. Pages must say so via
  `as_of` timestamps.
- Two connector runtimes (Worker JS + Actions Python) must both honor the
  same contract; the contract tests, not goodwill, keep them aligned.
- Keyed sources (SAM.gov first) stay `not-connected` until Anthony provides
  keys through secrets channels. That gap is displayed, not hidden.
- Snapshot commits every 6 hours add repo history noise; accepted, because
  the history *is* the audit trail. Commits happen only when snapshots
  actually change.

**Risks and mitigations**

- *Free-tier exhaustion* → connectors are budgeted (see CONNECTORS.md
  refresh/limits section); degradation is `UNAVAILABLE`, never a surprise
  bill, because no payment method exists to bill.
- *Upstream API changes* → evidence records status/error verbatim; a broken
  connector shows as broken instead of serving stale data as fresh.
- *Eligibility misreading* → every opportunities payload carries
  `eligibility_verified: false` semantics and the agency-notice-controls
  disclaimer; see CONNECTORS.md evidence ladder.

## Divergences: proposal → zero-dollar implementation

| Proposal element | As proposed | As adopted (zero-dollar) | Why |
|---|---|---|---|
| Runtime | FastAPI service | Cloudflare Worker (thin) + static Pages snapshots | No paid host; no server to operate |
| Database | Postgres | D1 (`source_evidence`, migration `0002`) + committed JSON snapshots | Free tier; snapshots are reviewable evidence |
| Connector execution | In-process adapters in the API service | Split: Worker JS (no-auth APIs) + Python in GitHub Actions (keyed/heavy) + generic manifest fallback | Keys and heavy work stay out of the request path; Actions is free |
| Routes | `/api/usa/{state}/overview\|opportunities\|sources` | Same shape, canonical under `/v1/usa/...` with `/api/...` alias | Matches existing Worker v2.x versioning |
| Admin sync | `POST /api/sync/{source_id}` | Same route; `SYNC_ADMIN_TOKEN` Worker secret; unset ⇒ 503 `UNAVAILABLE` | Closed by default; Anthony holds the token |
| Refresh | Every 6 hours | Every 6 hours via scheduled Actions workflow; snapshot commits **without** `[skip ci]` | `[skip ci]` froze Pages deploys (2026-12-24 root cause) |
| Secrets | `.env` / vault | Names in `.env.example`; values only in Actions secrets, Worker secrets, or vault; never browser JS | A committed or shipped secret is a public secret |
| SAM.gov | Connector with `FED_SAM_GOV_API_KEY` | Manifest + connector present, **not-connected** until Anthony supplies the key | No key exists yet; honest `UNAVAILABLE` beats a mock |
| FastAPI/Postgres | Production backend | Reference/self-host only, documented, not deployed | Cost + operations; see Alternative A |
| State packages | Per-state manifests | Same; shared code on `main`, state branch carries only the state package | Anthony's branch rule; equal capability per state |

## Verification notes

- Registry counts (728 + 34), Worker version path (2.2.1 → 2.3.0), route
  names, `SYNC_ADMIN_TOKEN` semantics, migration `0002`, and the Georgia
  entity checks (GEFA, DCA, DBHDD) are taken from the 2026-12-25 project
  record supplied with this work; see the claim-by-claim table in
  `docs/enterprise/CONNECTORS.md` for what was independently re-verified
  and what rests on that record.
- Nothing in this ADR authorizes pushing code, changing repo settings, or
  setting secrets. Those remain Anthony's explicit calls.
