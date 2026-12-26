# Data Governance — Tri-State Grant Matrix

> Data is the product. A wrong deadline can cost a small town a year of
> funding; governance exists so that never happens silently.

## Sources of truth (in order)

1. **Primary source** — the funding agency's own program page / NOFO /
   official notice. Only this can make a fact OBSERVED.
2. **Catalog in repo** — versioned JSON, `as_of` dated, human-reviewed.
   This is the system's source of truth for serving.
3. **D1** — a serving copy seeded from the catalog. Never edited directly;
   if D1 and repo disagree, repo wins and D1 is re-seeded.
4. **Monitor snapshots** — proposals and diffs. Never authoritative.

## Provenance and freshness

- Labels: `OBSERVED` / `DERIVED` / `SCENARIO` / `UNAVAILABLE`
  (definitions in [AI-GOVERNANCE.md](AI-GOVERNANCE.md) §3).
- Every program record carries: source URL, source retrieval date,
  catalog `as_of`, and reviewer confirmation via the commit that landed it.
- Missing fields are UNAVAILABLE. Never zero-fill amounts, never guess
  deadlines, never copy a neighboring jurisdiction's data.
- Staleness is displayed, not hidden: `as_of` on the site and
  `/v1/audits/latest` for machines. A stale-but-labelled fact is honest;
  a fresh-looking stale fact is a defect.

## Jurisdiction registry

- The registry (state → county → township/city) derives from U.S. Census
  Bureau geography (TIGER/Line, gazetteer files — public domain). Verify
  file vintages at source:
  https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html
- Every jurisdiction in coverage gets a registry entry even if it currently
  has zero matching programs. "No programs found yet" is shown honestly;
  absence from the picker is prohibited — no one left behind starts with
  being listed.
- Local names are respected: registry entries keep official names and note
  common local variants where verified.

## Program records

Minimum fields: program name, administering agency, level
(federal/state/local), eligible jurisdiction types, source URL, deadline
(or UNAVAILABLE / rolling, as the source states), `eligibility_verified:
false` semantics (see [openapi.yaml](openapi.yaml)), provenance label,
`as_of`.

- Amounts are recorded only as the source states them (range, cap, or
  UNAVAILABLE). No inflation adjustments or estimates without DERIVED
  labelling and a stated method.
- Deadlines that pass are marked closed, not deleted — history helps
  communities plan for the next cycle.

## Change control

- All catalog changes are commits through the human review gate
  ([AI-GOVERNANCE.md](AI-GOVERNANCE.md) §5). Commit messages cite the
  source.
- Corrections are first-class: fix, note in
  [CHANGELOG.md](../../CHANGELOG.md), and if a wrong fact was live, say so
  plainly with the dates it was live.
- Schema changes require an ADR and a migration note; the API stays
  versioned (`/v1`) so existing consumers never break silently.

## Privacy

- The catalog contains public program and jurisdiction data only. No
  personal data about residents, applicants, or officials beyond public
  office contact information published by the office itself.
- No tracking of which communities search for what in a way that could
  disadvantage them. Aggregate, anonymous usage counts for capacity
  planning only; no sale or sharing of usage data, ever.
- If a future feature accepts user submissions (e.g., "report an error"),
  it collects the minimum needed, states retention plainly, and is covered
  by an updated threat model before launch.

## Licensing and reuse

- Code and catalog are open source under the repo `LICENSE`. Communities
  may copy, mirror, and self-host the whole system.
- Source material remains its owners'; we record facts and link to sources,
  we do not republish copyrighted program text wholesale.
- Map data attribution: see [MAPS.md](MAPS.md).

## Retention and export

- Full export = `git clone`. Catalog history is git history.
- D1 backups/exports and restore drills: [RUNBOOK.md](RUNBOOK.md).
- Snapshots are retained per the monitor's policy in-repo; pruning
  snapshots never prunes catalog history.
