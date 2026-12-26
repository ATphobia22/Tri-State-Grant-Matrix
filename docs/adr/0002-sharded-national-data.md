# ADR-0002: Sharded national data (registry + state program packs)

- Status: Accepted as target architecture (documented 2026-12-25; phased
  implementation per ../enterprise/ROADMAP-NATIONAL.md)
- Date: 2026-12-25
- Decider: @ATphobia22 (owner)

## Context

Coverage must grow from 9 counties to every state, county, township, and
city with equal capability, while staying zero-dollar. A single monolithic
catalog/database would breach free-tier ceilings (D1 500 MB/DB, row-scan
quotas; Pages file limits) and force every phone to download national data
to find one township's grants.

## Decision

- **Jurisdiction registry** derived from Census geography, sharded by
  state as static JSON (`data/registry/`), lazy-loaded per state.
- **State program packs** (`data/packs/<state>/`): each state's programs
  curated, provenance-labelled, and human-gated independently.
- **Federal pack** applies nationally by jurisdiction type with
  `eligibility_verified: false` semantics.
- Worker routes by state shard; D1 holds serving copies per region/shard
  as needed, repo remains source of truth.
- Every jurisdiction appears in the registry/picker even before its state
  pack exists — listed with honest UNAVAILABLE/zero-match state, never
  absent.

## Consequences

Positive: linear scaling within free ceilings; small downloads on rural
bandwidth; community curators own one pack without touching others;
parity audits per shard.
Negative: more moving parts; cross-state queries need fan-out or a
precomputed index; registry reconciliation against Census vintages is
recurring work.

## Alternatives considered

- One national D1: breaches per-DB ceiling and row-scan economics.
- Per-county databases: operational explosion, unequal capability risk.
- Third-party grants API as source of truth: lock-in, cost, provenance
  loss; external APIs may inform curation, never replace the gated catalog.
