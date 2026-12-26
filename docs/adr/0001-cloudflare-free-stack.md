# ADR-0001: Cloudflare free stack (Pages + Workers + D1), zero-dollar

- Status: Accepted (in effect; documented 2026-12-25)
- Date: 2026-12-25
- Decider: @ATphobia22 (owner)

## Context

The Grant Matrix must serve every community including those with no IT
budget, at zero dollars to operate, with no payment method required.
It previously ran with GitHub Pages involvement; on 2026-12-23/24 it moved
to Cloudflare Pages (site) + Workers Builds (Worker v2.2.1) + D1, serving
101 programs / 120 jurisdictions across 9 IN/KY/IL counties.

## Decision

- Static site on Cloudflare Pages; API on a Cloudflare Worker; catalog
  serving copy in D1 (SQLite). Repo remains source of truth.
- Static-first design: catalog, registry shards, docs, and map packs are
  static files (free/unlimited static requests); Worker/D1 handle only
  filtered queries and audits.
- No card-required services. R2 and Zero Trust Access stay off (owner
  decision 2026-12-23); use no-card equivalents.
- GitHub Pages stays disabled for this project; Cloudflare Pages is the
  site host.

## Consequences

Positive: $0 operation; global edge serving; SQLite portability (export =
self-host); no server to patch.
Negative: free-tier ceilings (Worker 100k req/day, 10 ms CPU; D1 5M rows
read/day, 100k written/day, 5 GB — verify at source, see
../enterprise/ZERO-DOLLAR.md); no SLA; platform dependency mitigated by
static/open design and documented escape hatches.
Known defect at acceptance: monitor `[skip ci]` commits don't deploy;
durable workflow fix pending (DEPLOYMENT-READY #11–12).

## Alternatives considered

- GitHub Pages only: no API/database story; superseded by owner directive.
- Paid VPS/cloud: violates zero-dollar directive; excludes poorest users
  from replicating the system.
- Self-host only: kept as escape hatch, not primary (availability burden
  on one maintainer).
