# Changelog — Tri-State Grant Matrix

All notable changes to this project are documented here. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) in spirit.
Dates are when a change landed or was verified; unverified items are
labelled as such rather than backdated.

## [Unreleased]

### Added — I-CARE-GODFirst woven in (2026-12-25)
- Care, Beacons & Song module (`site/care.html`): Franchise of Grace,
  Beacons of Light coverage method, Crisis Watch 5×3, Positive News First,
  Lighthouse Test, One Front Door, Neighbors Across Borders, Historical
  Evidence / Generational Integrity framework, client-side Document Center,
  How to Be a Beacon, and accessible no-autoplay player for Anthony Tucker's
  "Oak Grove Mercy" (audio binary upload pending; source link provided).
- Merge record `docs/enterprise/ICARE-GODFIRST-MERGE.md` reconciling every
  source feature/data/backend/workflow area: integrated, already present,
  or not integrated with reason. Source repo untouched.


### Pending (owner-gated, not yet landed)
- Public repository flip with owner-only write (blocked at GitHub
  confirm-access, 2026-12-24).
- Workflow fix: remove `[skip ci]` from monitor bot commits and land
  `cloudflare.yml` so daily snapshots deploy automatically.
- Real-phone (375px) jurisdiction-picker verification.

## [2026-12-25] — Enterprise foundation

### Added
- Enterprise documentation set in `docs/enterprise/`: architecture,
  deployment-ready checklist, zero-dollar design, AI governance (GodFirst
  mission charter + operational controls), data governance, threat model,
  runbook, accessibility, maps, national roadmap, and OpenAPI 3.1 contract
  for the Worker API.
- Architecture decision records `docs/adr/0001`–`0003` (Cloudflare free
  stack; sharded national data; AI governance gates).
- `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, this `CHANGELOG.md`,
  `.github/CODEOWNERS` (`* @ATphobia22`), `.editorconfig`.
- Directive recorded: enterprise-grade, deployment-ready, zero-dollar,
  every state/county/township/city equal capability, no one left behind,
  all welcome.

### Notes
- Existing `README.md` and `SECURITY.md` unchanged.

## Prior milestones (summarized honestly)

- **2026-12-24** — Catalog audit: 101 programs, 120 jurisdictions,
  74 opportunities, warnings `[]`; Worker v2.2.1. Root-caused stale
  deploys to monitor `[skip ci]` commits honored by Cloudflare Pages;
  manual enrichment commit `004b64f` (Mount Vernon CivicPlus data)
  triggered a fresh deploy and cleared the staleness warning. Public-flip
  attempt blocked at GitHub confirm-access; repo remained private.
  Pre-flip scan found no real secret/private data (limits: no
  full-history grep; zip/patch not extracted).
- **2026-12-23** — Migration to Cloudflare Pages + Workers Builds + D1
  completed at $0; owner decision: R2 and Zero Trust Access stay off
  (no payment method), GitHub Pages not to be re-enabled. Site:
  https://tri-state-grant-matrix.pages.dev/
- **2026-12-19** — Catalog `as_of` date for the current 9-county
  (IN/KY/IL) dataset.
- **Earlier** — Initial build of the 9-county grant matrix (site, Worker
  API routes `/version`, `/readyz`, `/v1/*`, D1 catalog, daily monitor
  snapshots) and topic docs in `docs/` (jurisdictions, public records,
  Cloudflare deployment/agent setup, AI tooling evaluation, Mount Vernon
  CivicPlus). Detailed pre-2026-12-19 history lives in git log; it is not
  reconstructed here to avoid inventing dates.
