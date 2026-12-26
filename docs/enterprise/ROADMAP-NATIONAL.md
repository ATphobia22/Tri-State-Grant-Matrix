# Roadmap to National — Tri-State Grant Matrix

> Destination: every state, county, township, and city in the United States
> with equal grant-discovery capability, at zero dollars, no one left
> behind. Each phase has entry and exit gates; a phase does not start
> until the previous exit gate passes, and no gate passes on intention —
> evidence with dates, recorded here or in
> [DEPLOYMENT-READY.md](DEPLOYMENT-READY.md).

## Phase 0 — Where we are (2026-12-25)

9 counties (IN/KY/IL), 120 jurisdictions, 101 programs, 74 opportunities,
catalog `as_of` 2026-12-19, Worker v2.2.1, live on Cloudflare Pages at $0.
Repo private pending owner confirm-access; `[skip ci]` deploy bug open;
phone picker check owed.

## Phase 1 — 9-county hardening

**Entry:** enterprise docs landed (this set).
**Work:**
- Public flip + owner-only lockdown (branch protection, CODEOWNERS).
- Workflow fix: `[skip ci]` removal + `cloudflare.yml`; monitor snapshots
  deploy without manual commits.
- Real-phone 375px picker verdict; WCAG 2.2 AA audit + fixes.
- Provenance labels backfilled on catalog fields; audit warnings stay `[]`.
- Offline static pack for the 9 counties; restore drill performed.
- OpenAPI contract tested against live Worker routes.

**Exit gate (all required):**
- [ ] Repo public, owner-only write verified
- [ ] Three consecutive monitor snapshots deployed automatically
- [ ] Phone check passed on a real device, dated
- [ ] Accessibility audit report filed; AA blockers fixed
- [ ] Restore drill passed and recorded in RUNBOOK
- [ ] Zero-dollar usage within free ceilings for 30 days

## Phase 2 — IN / KY / IL statewide

**Entry:** Phase 1 exit gate passed.
**Work:**
- Jurisdiction registry for all IN/KY/IL counties, townships (MCDs), and
  places from Census data; every jurisdiction listed even with zero
  programs yet.
- State program packs for IN, KY, IL (ADR-0002 shard layout).
- Spanish UI + plain-language summaries (human-reviewed).
- Coverage-parity audit published (freshness by jurisdiction).

**Exit gate:**
- [ ] 100% of IN/KY/IL jurisdictions in picker (registry count reconciled
      to Census source, dated)
- [ ] State packs reviewed through human gate; parity audit published
- [ ] Still $0: usage within free ceilings or escape hatch exercised
      without data loss
- [ ] Spanish UI live with human review sign-off

## Phase 3 — National registry

**Entry:** Phase 2 exit gate passed.
**Work:**
- Registry for every US state/county/township/city, sharded by state,
  static-served, lazy-loaded.
- Federal program pack applies nationally by jurisdiction type
  (`eligibility_verified: false` semantics unchanged).
- Contribution guide for state-pack curators; reviewer delegate process
  (owner-named, in-repo) so the human gate scales without lowering it.

**Exit gate:**
- [ ] Every state shard loads within low-bandwidth budget at 375px
- [ ] Registry reconciliation report vs Census published
- [ ] At least one external state pack contributed and gated end-to-end
- [ ] Threat model + AI governance reviewed for multi-curator operation

## Phase 4 — State program packs, all 50 states

**Entry:** Phase 3 exit gate passed.
**Work:**
- State-by-state program packs, prioritized by need (smallest/rural
  jurisdictions first), each through the human gate.
- Per-state PMTiles map packs ([MAPS.md](MAPS.md)).
- Parity audits per state; stale-pack alerts.

**Exit gate (per state, then overall):**
- [ ] Pack live with provenance + `as_of`; parity audit clean or gaps
      honestly labelled UNAVAILABLE
- [ ] All 50 states have a pack or a published, dated plan with a named
      curator — no state silently absent

## Phase 5 — Every township and city, sustained

**Entry:** Phase 4 substantially complete.
**Work:**
- Local program layer (county/township/city programs) where communities
  contribute them.
- Sustained operations: curator network, quarterly restore drills,
  annual governance/threat/accessibility reviews.
- Self-host kits so any community can run its own copy on its own hardware.

**Exit gate:** this phase is stewardship, not a finish line. Success =
parity audits stay clean, corrections stay fast and honest, cost stays $0,
and the smallest township's experience equals the largest city's.

## Principles at every phase

- Zero-dollar or redesign ([ZERO-DOLLAR.md](ZERO-DOLLAR.md)).
- Human authority final; AI proposes, humans publish
  ([AI-GOVERNANCE.md](AI-GOVERNANCE.md)).
- Equal capability; all communities welcome regardless of faith or size.
- Honest labels: OBSERVED / DERIVED / SCENARIO / UNAVAILABLE. A phase is
  done when its gate evidence says so, not when the calendar does.
