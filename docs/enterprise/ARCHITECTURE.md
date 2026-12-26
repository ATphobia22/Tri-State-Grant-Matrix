# Architecture — Tri-State Grant Matrix

> Status: enterprise foundation, 2026-12-25. Current state is described from the
> live system; target state is a plan, not a claim. Where a fact is not
> verified, it is labelled UNAVAILABLE rather than guessed.

## Mission in one line

Every state, county, township, and city gets equal capability to find the
grants it is eligible to pursue — no community left behind because it is
small, rural, or under-staffed. See [AI-GOVERNANCE.md](AI-GOVERNANCE.md) for
the mission charter (Anthony's GodFirst principles) that motivates this;
the charter is mission, never technical evidence.

## Current state (verified 2026-12-24/25)

| Fact | Value | Evidence |
|---|---|---|
| Repository | `ATphobia22/Tri-State-Grant-Matrix` (private, pending owner's GitHub confirm-access tap to go public, owner-only write) | 2026-12-24 flip attempt blocked at confirm-access |
| Site | https://tri-state-grant-matrix.pages.dev/ | Live 2026-12-24 |
| Worker | v2.2.1 | 2026-12-24 audit |
| Catalog | 101 programs, 120 jurisdictions, 74 opportunities, warnings `[]` | 2026-12-24 audit |
| Coverage | 9 counties across IN / KY / IL (Ohio–Wabash River Valley) | Catalog |
| Catalog `as_of` | 2026-12-19 | Catalog metadata |
| Hosting | Cloudflare Pages (site) + Workers Builds (Worker), D1 database | 2026-12-23/24 migration |
| Freshness | Daily monitor snapshots committed to the repo | Monitor workflows |

Known current-state defects (see [DEPLOYMENT-READY.md](DEPLOYMENT-READY.md)):

1. Monitor bot commits end in `[skip ci]`, which Cloudflare Pages honors, so
   snapshot commits do not deploy. Root cause proven 2026-12-24; a manual
   enrichment commit (`004b64f`) cleared staleness once. Durable fix pending:
   remove `[skip ci]` from bot commit messages and land `cloudflare.yml`
   (needs GitHub web editor / workflow-scope push).
2. Repository is still private; public flip awaits the owner's confirm-access.
3. Phone jurisdiction-picker check still owed on a real device.

## System diagram (current + target seams)

```mermaid
flowchart TB
    subgraph Sources["Authoritative sources (human-verified)"]
        FED["Federal programs<br/>(Grants.gov, agency NOFOs)"]
        STATE["State programs<br/>(IN / KY / IL agencies)"]
        LOCAL["County / township / city<br/>official pages"]
        CENSUS["Census TIGER / gazetteer<br/>jurisdiction registry"]
    end

    subgraph Pipeline["Curation pipeline (human-gated)"]
        MON["Daily monitor<br/>snapshot + diff"]
        REVIEW["Human review gate<br/>provenance labels"]
        CAT["Catalog (versioned JSON in repo)<br/>as_of dated, hashed"]
    end

    subgraph Edge["Cloudflare free tier (zero-dollar)"]
        PAGES["Pages — static site<br/>tri-state-grant-matrix.pages.dev"]
        WORKER["Worker v2.2.1 — API<br/>/version /readyz /v1/*"]
        D1[("D1 (SQLite)<br/>catalog + audits")]
    end

    subgraph Clients["Clients — equal capability"]
        PHONE["Phone browser (375px)<br/>low-bandwidth first"]
        DESK["Desktop browser"]
        API["API consumers<br/>openapi.yaml"]
        OFFLINE["Offline pack<br/>(target: static export)"]
    end

    FED --> MON
    STATE --> MON
    LOCAL --> MON
    CENSUS --> CAT
    MON --> REVIEW
    REVIEW -->|approved facts only| CAT
    CAT --> PAGES
    CAT --> D1
    D1 --> WORKER
    PAGES --> PHONE
    PAGES --> DESK
    WORKER --> API
    WORKER --> PHONE
    CAT -.-> OFFLINE
```

## Data flow

1. **Discover** — the daily monitor snapshots program/jurisdiction sources and
   diffs them against the catalog. The monitor proposes; it never publishes
   facts on its own.
2. **Validate** — a human reviews each proposed change against the primary
   source. Every field carries a provenance label:
   `OBSERVED` (seen at source), `DERIVED` (computed from observed),
   `SCENARIO` (illustrative), `UNAVAILABLE` (not published / not verified).
   Missing is UNAVAILABLE — never zero, never invented.
3. **Publish** — approved catalog JSON is committed (versioned, `as_of`
   dated), seeded into D1, and deployed via Pages + Workers Builds.
4. **Serve** — the static site is the primary surface (free, unlimited static
   requests); the Worker API serves filtered queries (`/v1/programs`,
   `/v1/jurisdictions`, `/v1/discover`, `/v1/opportunities`,
   `/v1/audits/latest`). See [openapi.yaml](openapi.yaml).
5. **Audit** — `/v1/audits/latest` exposes the latest freshness/quality audit
   so any community can check how current its data is. Equal capability
   includes equal visibility into data quality.

Eligibility semantics: `eligibility_verified: false` means the catalog records
that a program *may* apply to a jurisdiction type; it is **not** an eligibility
determination. Only the funding agency determines eligibility. See
[AI-GOVERNANCE.md](AI-GOVERNANCE.md) §4.

## Target repository layout

Current top level (2026-12-24): `backend/`, `cloudflare/`, `docs/`, `postman/`,
`scripts/`, `site/`, `tests/`, `compose.yaml`, `README.md`, `SECURITY.md`,
`LICENSE`. Target layout adds enterprise docs and national data shards without
moving existing code until a phase gate requires it:

```text
Tri-State-Grant-Matrix/
├── README.md                  # existing — not overwritten
├── SECURITY.md                # existing — not overwritten
├── LICENSE                    # existing
├── CONTRIBUTING.md            # new 2026-12-25
├── CODE_OF_CONDUCT.md         # new 2026-12-25
├── CHANGELOG.md               # new 2026-12-25
├── .editorconfig              # new 2026-12-25
├── .github/
│   ├── CODEOWNERS             # * @ATphobia22 (owner-only write)
│   ├── dependabot.yml         # existing
│   └── workflows/             # monitor, public-records, cloudflare (pending)
├── backend/                   # existing
├── cloudflare/                # existing Worker + D1 migrations
├── site/                      # existing static site (Pages)
├── scripts/                   # existing monitor / seed / audit scripts
├── tests/                     # existing
├── data/                      # TARGET: sharded national data (ADR-0002)
│   ├── registry/              # jurisdiction registry (Census-derived)
│   │   └── us.json            # state -> county -> township/city index
│   └── packs/                 # state program packs, one dir per state
│       ├── in/  ky/  il/      # current coverage first
│       └── <state>/           # added per ROADMAP-NATIONAL gates
└── docs/
    ├── *.md                   # existing topic docs
    ├── adr/                   # architecture decision records
    └── enterprise/            # this documentation set
```

Rules for the layout:

- **Static-first.** Anything that can be a static file is a static file.
  Dynamic Worker calls are the exception (see [ZERO-DOLLAR.md](ZERO-DOLLAR.md)).
- **Data is code-reviewed.** Catalog changes land as commits with provenance,
  never as unreviewed database edits. D1 is a serving copy, not the source
  of truth; the repo is.
- **No secrets in repo.** Credentials live only in platform bindings/secrets
  (see [THREAT-MODEL.md](THREAT-MODEL.md)).

## Scaling: 9 counties → national

The scaling unit is the **state shard**, not the row (ADR-0002):

| Stage | Coverage | Serving shape |
|---|---|---|
| Now | 9 counties, IN/KY/IL, 120 jurisdictions, 101 programs | One catalog, one D1, one Worker |
| Statewide | All IN + KY + IL counties/townships/cities | Per-state packs; registry-driven jurisdiction picker |
| National registry | Every US state/county/place in registry; programs where curated | Registry static JSON sharded by state; lazy-load per state |
| National packs | State program pack per state, community-contributed, human-gated | One D1 per region or static packs; Worker routes by state shard |

Why this fits zero-dollar: static shards are free and unlimited to serve;
only filtered API queries consume Worker/D1 quotas, and those quotas are
per-account daily allowances that a read-mostly catalog fits inside
(verified limits in [ZERO-DOLLAR.md](ZERO-DOLLAR.md)). If a shard outgrows
free D1, the escape hatch is static-pack serving or self-hosting the same
open code — no rewrite, no lock-in.

Equal-capability invariant at every stage: a township of 300 people gets the
same picker, the same API, the same audit visibility, and the same plain-
language explanations as a city of 300,000. Features that only work for
large jurisdictions do not ship.

## Current vs target

| Concern | Current | Target |
|---|---|---|
| Repo visibility | Private; flip pending owner tap | Public, owner-only write (CODEOWNERS + branch protection) |
| Deploys | Pages + Workers Builds; `[skip ci]` staleness bug | Bot commits deploy; `cloudflare.yml` landed; deploy verified per snapshot |
| Data | Single 9-county catalog | Registry + state packs (ADR-0002) |
| API contract | Worker routes, undocumented | OpenAPI 3.1 ([openapi.yaml](openapi.yaml)), versioned `/v1` |
| AI use | Monitor assistance, informal | Governed: human gate, provenance, no eligibility determinations (ADR-0003) |
| Accessibility | Responsive site; phone check owed | WCAG 2.2 AA verified, 375px, offline pack, Spanish plan |
| Cost | $0 (free tiers, no payment method) | $0 by design, with documented escape hatches |

## Related documents

[DEPLOYMENT-READY.md](DEPLOYMENT-READY.md) · [ZERO-DOLLAR.md](ZERO-DOLLAR.md) ·
[AI-GOVERNANCE.md](AI-GOVERNANCE.md) · [DATA-GOVERNANCE.md](DATA-GOVERNANCE.md) ·
[THREAT-MODEL.md](THREAT-MODEL.md) · [RUNBOOK.md](RUNBOOK.md) ·
[ACCESSIBILITY.md](ACCESSIBILITY.md) · [MAPS.md](MAPS.md) ·
[ROADMAP-NATIONAL.md](ROADMAP-NATIONAL.md) · [../adr/](../adr/)
