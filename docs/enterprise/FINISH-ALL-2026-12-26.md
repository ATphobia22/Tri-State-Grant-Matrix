# Finish-all integration — 2026-12-26

Anthony John Tucker's blanket approval, integrated on `main`. Site:
https://tri-state-grant-matrix.pages.dev/ · Worker v2.4.0. Dedication to Bill
and Beverly Tucker, the Point Township Community and Church Family, preserved
on every public page. Faith is our charter, never a gate: all are welcome.
Listed/connected/human_verified = source identity/category evidence only —
never proof of facilities, coverage, services, hours, eligibility, deadlines,
or amounts. Missing = UNAVAILABLE, never invented.

## Landed in this integration

- **Beacon round 2: +190 sources** across all 52 state/DC/PR packages
  (14 human_verified, 176 listed; recovery/NAMI, Head Start associations,
  faith communities of all traditions, disability/The Arc, senior, housing,
  mutual aid). Deduped against the 1,922 baseline (21 duplicates dropped).
  Merged into `site/data/state-packages/<XX>/sources.json` and mirrored
  `data/states/<XX>/sources.json`; `state.json` counts, package `index.json`
  (with `totals`), and `manifest.json` SHA-256 hashes regenerated.
- **Listed re-open sample: 13 upgrades** to human_verified on opened-page
  identity/category evidence (AK YMCA of Alaska; CA/FL Second Harvest;
  HI Lanakila Pacific; IL/MN/OH Boys & Girls Clubs; NC YMCA of the Triangle
  + NC Council of Churches; NE American Legion; OR Episcopal Church in
  Western Oregon; SC YMCA of Columbia; TN-Western KY UMC), evidence notes
  appended in-record. **8 kept listed** with dated reasons (fetch failed /
  robot challenge / AR SBDC URL HTTP 404 — needs a current URL before any
  upgrade). **83 listed remain not re-opened** — re-open in batches; never
  pre-upgrade.
- **Recount from data (not assumed): 2,112 sources — 1,661 human_verified,
  267 listed, 162 connected, 22 unavailable.** Dashboard/index, catalog,
  help, README and NATIONAL-APIS counts updated. Coverage recomputed with
  the unchanged 14-core-category formula: **47 Covered · 5 Thin · 0 Gap,
  mean 95.2** (unchanged bands).
- **Care layer:** `site/data/care/love-grace-mercy-tags.json` (also at
  `site/data/love-grace-mercy-tags.json`), `timeline.json`,
  `positive-beacons.json`. care.html pillar cards aligned to the tagging
  scheme (Love = provision, Grace = open door/welcome, Mercy = restoration);
  Positive News First beacons, Love/Grace/Mercy timeline, and public-domain
  Amazing Grace verse 1 (John Newton, *Olney Hymns*, 1779; tune NEW BRITAIN)
  added beside "Oak Grove Mercy" by Anthony Tucker — tap-to-play generated
  tones only, **no autoplay**. Dashboard map/list/print-packet
  Love·Grace·Mercy pillar filter added (fail-open: if the tags JSON fails to
  load the filter hides and the map works as before; untagged = UNAVAILABLE,
  shown under All only). Service worker bumped to v18 with care JSON precached.
- **Archive:** the 3 formerly quarantined address-bearing source files landed
  redacted at `source-archive/I-CARE-GODFirst/data/seed/MANIFEST.json`,
  `scripts/validate-seed.py`, `tests/test_seed_data.py`
  ([REDACTED-STREET-ADDRESS] placeholders; general location "Point Township,
  Posey County, Indiana" only; JSON parses, Python compiles).

## Remaining disposition — Anthony-tap items (not done by agents)

1. **Binaries (browser/GitHub web upload; the GitHub App push is text-only):**
   Oak Grove Mercy MP3 → `site/audio/oak-grove-mercy.mp3` (source download
   link live meanwhile), app-icon PNG set (SVG interim wired), and source
   archive binaries (hero.webp, beacons-map.png).
2. **Workflow patch (web editor; workflow files cannot be written by the
   Muse GitHub App):** `.github/workflows/usa-source-refresh.yml` — add
   steward rotation (`python scripts/agents/steward.py`, safe-redirect
   auto-apply stays OFF until Anthony decides), agent/search rebuild, and
   deadline-feed regen steps after "Regenerate registry manifests", extend
   `git add`/dry-run paths with `site/data/agents site/data/search
   site/data/national/sources site/alerts.xml site/deadlines.ics`. Cron,
   permissions and the no-`[skip ci]` commit message unchanged. Compare
   against the live file first; land via GitHub web editor on `main`, then
   Actions → USA source refresh → Run workflow (dry_run first, then real),
   and verify Cloudflare Pages deployed the bot commit. Do **not** also add
   feed regen to `monitor.yml` (duplicate/racing bot commits) — one home only.
3. **`SYNC_ADMIN_TOKEN` (Cloudflare Worker secret):** generate 32+ chars in
   your password manager (never paste in chat/repo); Cloudflare → Workers &
   Pages → i-CARE Worker → Settings → Variables and Secrets → Add Secret
   named exactly `SYNC_ADMIN_TOKEN` → Deploy. Verify: `POST
   /v1/sync/grants_gov` without a token returns 401/403, not 503. Worker
   secret only — not a GitHub Actions secret.
4. **`FED_SAM_GOV_API_KEY` (GitHub Actions secret):** request a public API
   key at SAM.gov under your own account; GitHub repo → Settings → Secrets
   and variables → Actions → New repository secret named exactly
   `FED_SAM_GOV_API_KEY`. Verify via a dry-run USA source refresh showing
   SAM.gov results instead of `UNAVAILABLE / not_connected`. Never in repo,
   chat, or Worker.
5. **Source branch-unique content: UNAVAILABLE.** The branch walk of
   I-CARE-GODFirst's 13 non-main branches stopped on a GitHub 429 signal
   (2026-12-26); no branch-unique files were staged and none are claimed.
   Resume with a single serial check after the limit window, comparing
   directory SHAs against main and descending only differing directories.
6. **83 listed beacons** still need re-opening in batches (see above);
   embeddings upgrade and safe-redirect auto-apply decision remain Anthony's.
7. **iPhone/screen-reader verdict** owed: dashboard pillar filter + map,
   care.html sections, Amazing Grace tones listen-check (or remove button).

## Honest status

Enterprise foundation on a zero-dollar stack; national grant-program depth is
pathways until state packs human-verify programs. A source catalog or API
response is never proof of facilities, coverage, or eligibility.
