# Maps — Tri-State Grant Matrix

> Maps help a resident see "my township, my county, my programs." They are
> navigation aids, never evidence, and never a barrier: the list view is
> always fully equivalent.

## Stack (zero-dollar, open)

| Layer | Choice | Why |
|---|---|---|
| Base data | OpenStreetMap | Open license, community-maintained, no per-request billing |
| Boundaries | U.S. Census TIGER/Line (county, township/MCD, place) | Public domain, authoritative jurisdiction geometry |
| Rendering | Leaflet (or equivalent open renderer) | Lightweight, works on old phones, no API key |
| Tiles | PMTiles static archives served as files | Single-file tile archive = static hosting, offline-capable, $0 |
| Styling | Local style files in repo | No hosted style dependency |

## Hard rules

1. **No Google / Bing / Mapbox satellite or tile services.** No API keys,
   no per-load billing, no terms that can revoke a small town's map.
   Satellite imagery, if ever needed, comes from public-domain sources
   (e.g., USDA NAIP) with provenance labelled — and only as illustration,
   never as eligibility evidence.
2. **Attribution always visible:** "© OpenStreetMap contributors" with link
   to https://www.openstreetmap.org/copyright , plus Census boundary
   credit where TIGER geometry is shown. Attribution is a license
   obligation and a thank-you; it is never hidden behind interaction.
3. **Respect OSM tile policy.** Do not bulk-scrape the public OSM tile
   servers. Production tiles are self-hosted PMTiles or a provider whose
   terms permit the use. Policy:
   https://operations.osmfoundation.org/policies/tiles/ (verify at source).
4. **List ≡ map.** Every program/jurisdiction reachable on the map is
   reachable in the list with the same information. Screen-reader and
   low-bandwidth users lose nothing ([ACCESSIBILITY.md](ACCESSIBILITY.md)).
5. **Boundaries are reference, not determination.** A point appearing
   inside a boundary on our map does not determine jurisdiction or
   eligibility; the registry and the funding agency do. Label map output
   accordingly.
6. **Offline-friendly.** PMTiles per state/county can ship in the offline
   pack; map must degrade to list view when tiles are unavailable.

## Data pipeline (target)

```text
Census TIGER (state/county/MCD/place) ─┐
OSM extract (region) ──────────────────┼─► tile build (offline, scripted)
Program/jurisdiction catalog ──────────┘        │
                                                ▼
                                     PMTiles per state shard
                                     (static file, versioned, as_of)
                                                │
                                     Pages static hosting ($0)
```

- Tile builds are scripted and reproducible from public inputs; build
  scripts live in `scripts/` when implemented.
- Shard by state to match the data architecture (ADR-0002); a township
  downloads only its state/county pack.
- Boundary vintage is recorded with each pack (TIGER year); annexations
  and boundary changes enter through the human review gate like any fact.

## Current status (2026-12-25)

Map implementation status in the live site should be verified against the
repo before claiming features; this document sets the rules any map work
must follow. Items above marked target/pipeline are roadmap work
([ROADMAP-NATIONAL.md](ROADMAP-NATIONAL.md)), not live claims.
