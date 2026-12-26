# National Source Registry — the Lighthouses

Anthony's directive, 2026-12-25: find all available lighthouses, sources,
and resources for each state and register them all so no one duplicates
work. This registry is that register.

## What a lighthouse is

A lighthouse is an authoritative official entry point a community or agent
checks first for a state: the grant single point of contact, emergency
management, housing/CDBG administration, transportation, environment and
water, agriculture, education, health and human services, economic
development, library/archives, energy, broadband, governor/legislature,
and the state open-data portal. Fourteen categories, every state, DC,
and Puerto Rico. One entry per state per category, registered once.

## Honesty rule (standing, 2026-12-25)

A source catalog or a successful API response is not proof that
facilities, coverage, or government-program eligibility have been
verified. Registry entries carry a verification ladder:

- `listed` — found via search/directory evidence, dated.
- `connected` — the official page itself was opened and answered, dated.
- `human_verified` — a human reviewed the source's content and scope.
- `unavailable` — searched, no official source found; the search note is
  recorded. Never a guessed URL.

Type match is not eligibility. A lighthouse tells you where to ask; the
awarding agency's notice decides.

## No-duplicate-work protocol

1. Before researching any state, check `site/data/national/sources/`
   (`index.json` is the coverage matrix: state × category).
2. If an entry exists, use it. Improve it in place (raise its
   verification level, fix a moved URL) instead of re-searching.
3. New state-specific program packages are built on a state branch and
   integrated back into `main`; this registry itself is shared platform
   work and lives on `main`.
4. IDs are stable (`us-<state>-<category>`) and never reused. Dedupe is
   by normalized URL + domain at build time; duplicates are removed and
   counted, never silently merged.

## Layout

- `site/data/national/sources/<state-fips>.json` — one shard per state.
- `site/data/national/sources/index.json` — coverage matrix + totals.
- `site/data/national/sources/manifest.json` — SHA-256 per shard.
- `scripts/national/build_source_registry.py` — builder/validator:
  schema checks, dedupe, coverage counts, manifest hashing.

## Refresh cadence

- Link-liveness re-check: monthly (monitor workflow pattern).
- Full re-discovery: annually, or when a state reorganizes.
- Any entry whose page moves: update URL, keep ID, note the redirect.

## Limits

Official entry points only; association directories (NEMA, NASDA,
AASHTO, ECOS, NCSHA) are pointers to official pages, never the source of
record. Island Areas beyond Puerto Rico are not in this registry yet.
Spanish-language official pages are noted where they are the source.

## Federal lighthouses + the map page (2026-12-25 expansion)

Anthony, 2026-12-25: "Continue putting God First and help show where the
lighthouses are and the state / federal grant sources and resources. Do
not stop, no snippets, no placeholders, no stubs... look for
opportunity's or info that out positives the negatives."

- `site/data/national/sources/federal.json` — federal entry points
  (Grants.gov, SAM.gov, USASpending, FEMA, HUD, USDA, DOT, EPA, EDA,
  DOE, HHS/HRSA, Education, DOL, DOI, NTIA, FCC/USAC, SBA, NEA/NEH/IMLS,
  regional commissions, CDFI, AmeriCorps, EO 12372 SPOC directory,
  Census, data.gov), same schema and verification ladder.
- `site/lighthouses.html` — full working page: opportunities first
  (Grants.gov discovery snapshot + catalog deadlines), state map from
  Census Gazetteer internal points (placement DERIVED, not facility
  locations), search/filter by state/category/level, coverage matrix.
  Mobile-first 375px, accessible, honest labels.
- Skills/connectors used: web research (browser.search/open, varied
  engines/routes per region), USA.gov + association directories as
  pointers, Census Gazetteer data already in the registry, GitHub App
  snapshot push, Cloudflare Pages/Workers live verification. No paid
  services; zero-dollar throughout.
