# Repo Inventory — All Branches, Files, Portals & Services (2026-12-25)

i-CARE GODFirst Edition / United States Grant Matrix. Anthony directive 2026-12-25 18:18 CST:
search all branches, files and folders; get all state portals and services routed, wired, registered.
Method: GitHub connector/API + live Pages/Worker reads as text; no clone, no repo code executed,
root zip/patch name/size only. Listed/connected is never verified facilities, coverage, or eligibility.

## Branches (14)
main `02c61bc` (protected, default) + 2 human branches from 2026-11-23
(`audit/official-deadline-sources` +10/-151, `fix/discovery` +5/-149, discovery/deadline work;
all touched filenames exist on main, exact-content equivalence UNAVAILABLE) + 11 Dependabot
branches (workflow/backend version bumps only). **No branch carries unmerged portal, service,
or state-package work.** No branches deleted (Anthony's word required).

## Files (main snapshot)
496 files, 85 directories: site/ 288, data/ 87 (registry states 52 + federal 34 + index),
scripts/ 27, docs/ 26, backend/ 19, cloudflare/ 13, .github/ 8, tests/ 6, schemas/ 5, root 14
(incl. unapplied zip 98,456 B + patch 222,909 B, metadata only).

## URL reconcile (2,139 unique normalized URLs, 699 domains; 333/338 in-scope blobs read)
- Already registered exact: 725 (728 state + 34 federal + 1 GA supplemental = 763 sources, 0 duplicate IDs, 14 shared-URL groups dispositioned)
- Duplicate/deep-link on registered domains: 199 (program detail pages — not portals, do not register)
- **Unregistered candidates: 46 — now registered** in `site/data/national/sources/supplemental.json`
  with coordinator-owned `supp-*` IDs (31 connected by live check 2026-12-25,
  15 listed incl. 403 bot-walls and 404/unreachable labeled, none deleted).
  Includes BJA/OJP, COPS, NOAA Fisheries, MARAD/FRA/FTA, USACE, NRCS, EPA ECHO, FEMA MSC,
  USGS Water Data, Simpler.Grants.gov, Census API/Gazetteer, IL GATA/DNR/Ready/Fire Marshal,
  KY KIA/Homeland Security, IN IFA SRF/HoosierData/STATS, AR/TX/KS pathway doors, 11 county/city
  public-records portals, 211.org + Atlanta Community Food Bank supplementals.
- Out of scope: ~1,169 (952 county meeting-document links, fixtures, localhost, own site, docs/schema/CDN, citations)
- Dead/unverifiable: ~15 (staging/shortlink/stale variants) — labeled, not registered as live
- No live RSS/CSV feed URL exists in repo outside fixtures; live APIs api.grants.gov,
  api.usaspending.gov, api.sam.gov already registered.

## Liveness + routing
Stratified 168 entries/166 URLs, all 52 states + federal, all 14 categories:
136 pass (81%), 19 blocked/auth 403 (bot wall, not dead), 13 hard failures labeled
(404: IL broadband, OH energy/broadband; 400 UT open data; 503 WY governor;
unreachable GA/PR/WY hosts may be egress filtering — browser tiebreaker before calling dead).
Worker USA routes IN/GA/TX/PR/WY/CA/NY/OH/FL/WA x overview/sources/opportunities:
30/30 HTTP 200, 30/30 count-matched (14 state + 34 federal = 48). Opportunities outside
IN/IL/KY are federal-catalog only — not state coverage. Pages returns 200+home HTML for
nonexistent paths, so existence checks must inspect body/content-type.

## Wiring verdict
Auto today: a portal in a source shard appears on Pages deploy in Lighthouses, Dashboard,
Worker overview/sources. Gaps (prioritized, owners = platform): US Grant Matrix rebuild not in
6h workflow; manifests generated from live Pages with 6-12h lag and refresh-before-regen order;
supplemental/second-doorway portals need the supplemental registry (this change) wired into
manifest builder + matrix builder; generic CSV/RSS connectors have no feed_url/list_path/field_map
emission; USASpending/Census ready_no_auth without runners; SAM keyed path absent; matrix
pathways labeled OBSERVED should be DERIVED; manual_review (758/763) has no reachability loop.
Workflow-file changes (.github/workflows/*) require browser web-editor landing with Anthony approval.

## Registry totals after this change
728 state (702 registered + 26 UNAVAILABLE) + 34 federal (33 + 1 UNAVAILABLE) + 46 supplemental
= **808 registered sources**, 0 duplicate IDs. UNAVAILABLE gaps: 19 grants_spoc (EO 12372
non-participants), energy AZ/SD, open_data AZ/NH/WV/WY, broadband HI, Great Lakes Authority.
