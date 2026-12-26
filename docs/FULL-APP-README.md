# i-CARE GODFirst Edition — Full App Runbook (USA)

Operations runbook for the national platform: **ATphobia22/i-CARE-GODFirst-USA**,
live at <https://tri-state-grant-matrix.pages.dev/> (dashboard is the homepage
`/`; grant catalog & tools at `/catalog`).

> **Provenance.** Adapted 2026-12-26 from `docs/FULL-APP-README.md` in the
> source repo **ATphobia22/I-CARE-GODFirst** (the FastAPI/SQLite full app:
> quick start, Alembic migrations, seed, tests, Docker, verify-live curl
> checklist, deploy, rollback, flood-gauge mapping, known limits), rewritten
> to USA-platform truth. Where the source described a nine-county /
> GitHub-Pages world, this runbook describes what actually runs today:
> Cloudflare Pages + Worker + D1 for all 52 states/DC/PR, with the Docker
> backends kept as self-host/reference paths. Nothing here claims a deploy
> that has not happened.

**Guardrails (every route below):** technology informs people; it never
silently governs them — human authority remains final. Listed / connected /
human-verified describe source identity and category evidence only, never
proof of facilities, coverage, eligibility, deadlines, or amounts.
Missing = **UNAVAILABLE**, never invented. Faith is the charter, never a
gate on who is served. Secret **names** appear below; secret values never
belong in this repo, in chat, or in logs.

## What runs where

| Layer | What | Where |
| --- | --- | --- |
| Site + dashboard | `site/` static HTML/JS/JSON shards; homepage `/` is the full-map national dashboard (`site/index.html`, mirrored at `site/dashboard.html`); tools at `site/catalog.html` | Cloudflare Pages `tri-state-grant-matrix.pages.dev` |
| API | Worker `tri-state-grants-api` (`cloudflare/`, v2.3.0 live; v2.4.0 national APIs staged 2026-12-26) | `tri-state-grants-api.atphobia22.workers.dev` |
| Database | D1 binding `GRANTS_DB`, database `tri-state-grant-matrix`, migrations in `cloudflare/migrations/` | Cloudflare D1 |
| Data shards | `site/data/` — state packages (52), national geography, US Grant Matrix (944 records), catalog (101 curated), discovery, criteria, alerts | Served by Pages; Worker reads snapshots with fallback |
| Reference backend A | `backend/` + root `compose.yaml` — PostgreSQL/FastAPI nine-county service. **Committed and tested as code; NOT publicly deployed** (needs a server, database, approved HTTPS domain) | Self-host only |
| Reference backend B | Source full app (FastAPI + SQLite/Alembic, 61 beacons / 216 directory rows Nov-2026 snapshot, live USGS/NWS) | Self-host / Docker only |
| Automation | `.github/workflows/` — cloudflare verify/deploy, monitor, public-records, site-smoke, usa-source-refresh, backend | GitHub Actions |

Do **not** re-enable GitHub Pages for this repo; the site lives on
Cloudflare Pages. Static hosting cannot run either Python backend.

## Setup (local)

Requirements: Git, Python 3.12+, Node.js 22+, a modern browser. No frontend
bundler: `site/` deploys as-is.

```bash
git clone https://github.com/ATphobia22/i-CARE-GODFirst-USA.git
cd i-CARE-GODFirst-USA

# Static site: any static server over site/ (file:// is NOT supported —
# fetch() of data shards needs http/https)
python3 -m http.server 8000 --directory site
# open http://127.0.0.1:8000/  (dashboard)  and  /catalog.html?state=IN
```

Worker (local dev):

```bash
cd cloudflare
npm install --no-audit --no-fund
npm run check        # node --check on src/*.mjs
npm test             # node --test tests/*.test.mjs
npm run dev          # wrangler dev (local; D1 local by default)
```

Reference backend B (source full app layout, when present in the tree):

```bash
python3.12 -m venv /tmp/icare-venv
/tmp/icare-venv/bin/pip install -r requirements.txt
cp .env.example .env        # placeholders only — never real secrets
/tmp/icare-venv/bin/alembic upgrade head
/tmp/icare-venv/bin/python scripts/seed.py
/tmp/icare-venv/bin/uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

## Migrations

**D1 (production API):** migrations live in `cloudflare/migrations/`,
applied through Wrangler against binding `GRANTS_DB`:

```bash
cd cloudflare
npm run d1:migrate   # wrangler d1 migrations apply GRANTS_DB --remote
```

Rules: migrations are append-only once applied remotely; never edit an
applied migration — add a new one. Take a D1 export/backup before a
destructive migration. A migration that cannot be undone needs a restore
plan, not a hopeful downgrade.

**Alembic (reference backend B):** `backend/alembic/` (migration
`0001_initial`); `DATABASE_URL` comes from env/`.env`, overriding
`alembic.ini`. Autogenerate is off on purpose.

```bash
alembic upgrade head     # apply
alembic downgrade -1     # roll one back (backup first — see Rollback)
alembic revision -m "…"  # new migration, hand-written
```

**PostgreSQL (reference backend A):** `backend/schema.sql` +
`backend/bootstrap.py` are the schema/seed; there is no migration runner —
schema changes are reviewed SQL applied by the operator.

## Seed

**D1 seed** (catalog → D1, generated SQL):

```bash
cd cloudflare
npm run seed         # node scripts/generate-seed.mjs → generated/seed.sql
npm run d1:seed      # seed + wrangler d1 execute GRANTS_DB --remote --file=generated/seed.sql
```

`npm run deploy` chains check → test → migrate → seed → `wrangler deploy`.
Seed data is the published catalog/snapshots; seeding never invents
eligibility, deadlines, or amounts.

**Reference backend B seed:** `python scripts/seed.py [--db …] [--seed-dir data/seed]`
— idempotent upsert by natural key from `data/seed/*.json`; validates
counts, beacon coordinates, URLs. It **never** marks an unverified
directory verified (verified requires `status == "verified"` AND
`verified_on`). Validate without touching the DB:
`python scripts/validate-seed.py` (exit 0 = PASS). Seed never deletes
rows: a bad seed cannot wipe the DB, but also cannot remove rows it added
— restore from backup if rows must go.

**Reference backend A seed:** `backend/bootstrap.py` — deterministic seed
from the source-controlled catalog (101 pathways, nine counties).

## Tests

```bash
# Site / data (repo root)
node --test tests/test_frontend.mjs
python -m unittest discover -s tests -v

# Worker
cd cloudflare && npm run check && npm test

# Reference backend B
ruff check . && mypy backend && python -m pytest tests/ -q
python scripts/validate-seed.py
```

CI mirrors these: `cloudflare.yml` (Worker check/test/dry-run, deploy only
when switched on — below), `site-smoke.yml`, `backend.yml` (temporary
PostgreSQL 17), `monitor.yml`, `public-records.yml`,
`usa-source-refresh.yml`. A green check against a mock proves the mock;
live claims need the verify-live checklist below and, for visuals, a real
phone-width render.

## Docker (backend reference / self-host)

Docker is **not** the production path for the public site (Pages + Worker
is). It is the owned, zero-lock-in self-host path for the backends.

Reference backend A (root `compose.yaml`: PostgreSQL/pgvector + API +
worker + optional Caddy `public` profile):

```bash
cp backend/.env.example .env   # set POSTGRES_PASSWORD + SYNC_ADMIN_TOKEN (names only here)
docker compose up --build -d db api worker
curl http://127.0.0.1:8000/readyz   # expect ready, 9 counties, ≥101 programs
docker compose logs --tail 100 worker
docker compose exec -T db pg_dump -U grantmatrix -d grantmatrix -Fc > grantmatrix.backup
```

API binds `127.0.0.1:8000`; the database port is not published. Never
remove the `postgres_data` volume before a tested backup exists.

Reference backend B (source `Dockerfile`/`docker-compose.yml`):
multi-stage `python:3.12-slim`, non-root user `icare`, entrypoint
`alembic upgrade head && seed && uvicorn` on port 8000, SQLite on the
`icare-data` named volume.

```bash
docker compose up -d --build
curl http://127.0.0.1:8000/health
docker compose down          # data survives in the volume
```

Local-VM quirk (this dev VM only): no bridge networking — `dockerd` needs
`--iptables=false --ip6tables=false --bridge=none` and containers use
`--network host`. That override is a local verification workaround, never
part of the shipped compose files. Docker build/run was **not** verified
on that VM in the source build report; verify on a host that can run
containers before claiming it.

## Deploy routes

1. **Site (Pages):** push to `main` → Cloudflare Pages builds `site/`.
   Verify on the live URL (checklist below), not just a green build.
   Deploy order for Worker v2.4: publish `site/data/lighthouse/assessments.json`
   and `site/data/registry/source-ledger.json` with or before the Worker,
   else those routes honestly serve UNAVAILABLE/derived-only.
2. **Worker — pick ONE route, never both** (both = double deploys):
   - **A) Cloudflare Workers Builds** (dashboard Git integration):
     production branch `main`, root directory `cloudflare`, deploy
     command `npm run deploy`. Leave the Actions switch OFF.
   - **B) GitHub Actions** (`cloudflare.yml`): set repository variable
     `CLOUDFLARE_DEPLOY_VIA_ACTIONS=true` and secrets
     `CLOUDFLARE_API_TOKEN` + `CLOUDFLARE_ACCOUNT_ID`, and disconnect/pause
     Workers Builds. Until the switch is on, the workflow is verify-only
     (tests + dry-run) and safe to merge.
3. **D1:** `npm run d1:migrate` then `npm run d1:seed` (both inside
   `npm run deploy`). Cron trigger `15 */6 * * *` is in `wrangler.jsonc`.
4. **Self-host backends:** Docker routes above, behind a TLS reverse proxy
   (Caddy profile or nginx), `CORS_ORIGINS`/`PUBLIC_ORIGINS` set to the
   public origin, only the proxy reaching port 8000. Do not point
   `site/data/backend.json` at a self-hosted API until its HTTPS endpoint
   is independently verified.
5. **Rollback:** site/Worker — redeploy the previous commit/build; D1 —
   restore from export (migrations are not auto-reversed); reference
   backend B — previous image/checkout, `alembic downgrade -1` **before**
   old code if a migration must roll back, DB file untouched by code
   rollback; bad seed — re-seed from the previous snapshot or restore.

## Verify-live checklist

Run after every deploy; record date/time and results. A build succeeding
is not the visible result.

```bash
# Site + dashboard + tools
curl -sI https://tri-state-grant-matrix.pages.dev/ | head -n 1
curl -s  https://tri-state-grant-matrix.pages.dev/ | grep -o 'Grant Catalog &amp; Tools' | head -n1
curl -sI "https://tri-state-grant-matrix.pages.dev/catalog?state=TX" | head -n 1
curl -s  https://tri-state-grant-matrix.pages.dev/alerts.xml | head -c 300; echo
curl -sI https://tri-state-grant-matrix.pages.dev/deadlines.ics | head -n 1

# Data shards (counts must match the indexes, not memory)
curl -s https://tri-state-grant-matrix.pages.dev/data/state-packages/index.json | head -c 400; echo
curl -s https://tri-state-grant-matrix.pages.dev/data/us-grant-matrix/index.json | head -c 400; echo
curl -s https://tri-state-grant-matrix.pages.dev/data/state-packages/IN/sources.json | head -c 300; echo

# Worker
curl -s https://tri-state-grants-api.atphobia22.workers.dev/version; echo
curl -s https://tri-state-grants-api.atphobia22.workers.dev/readyz; echo
curl -s "https://tri-state-grants-api.atphobia22.workers.dev/v1/usa/IN/opportunities?limit=1" | head -c 400; echo
# v2.4 (only after its deploy): /api/usa/states, /api/lighthouse/assessments

# Reference backend B (self-host only)
curl -s http://127.0.0.1:8000/health; curl -s http://127.0.0.1:8000/ready
curl -s "http://127.0.0.1:8000/api/live/river" | head -c 300; echo  # degraded=200, never invented
```

Then in a browser at phone width (≈375px): homepage map renders, state
click opens that state's dashboard (`#XX`), catalog `?state=XX` loads
jurisdiction/sources/pathways, pipeline add persists after reload,
document draft generates, dedication footer present, no horizontal
scroll. The owner's phone verdict is the real-device proof.

## Free limits (plan around them; verify before relying)

Snapshot checked 2026-12-26 against Cloudflare limit summaries; confirm
on Cloudflare's own pricing/limits pages before committing — limits move.

| Service | Free allowance | What it constrains here |
| --- | --- | --- |
| Pages | 500 builds/mo, 1 concurrent, 20,000 files/site, 25 MiB/file, static requests/bandwidth unmetered | Shard count and binary size; batch site changes |
| Workers | 100,000 requests/day, 10 ms CPU/invocation | API design: snapshot reads, caching, no per-view writes |
| D1 | 5 GB total storage, 5M rows read/day, 100k rows written/day, 10 databases | Seed size; cron writes stay bounded |
| GitHub Actions | Included minutes/storage per plan; $0 budget + stop-usage is the guardrail | Monitor/refresh cadence; artifact retention |

No payment method is required for the current architecture, and none
should be added to chase a limit without an explicit owner decision
(R2 / Zero Trust Access stay off by owner decision; use no-card
alternatives). Static-first design is the budget: Pages serves the data,
the Worker aggregates, D1 holds the bounded catalog.

## Secrets (names only — values never in repo/chat/logs)

| Name | Used by | Notes |
| --- | --- | --- |
| `CLOUDFLARE_API_TOKEN` | Actions deploy route B | Repository secret; absent = verify-only |
| `CLOUDFLARE_ACCOUNT_ID` | Actions deploy route B | Repository secret |
| `SYNC_ADMIN_TOKEN` | Worker sync route; backend A | Route returns 503 until set — that is honest, not broken |
| `POSTGRES_PASSWORD` | Backend A compose | `.env` on the host only |
| `ADMIN_TOKEN` | Reference backend B `/api/admin/*` | Unset = admin disabled (503) |
| `DATABASE_URL`, `CORS_ORIGINS`, `NWS_USER_AGENT`, `LIVE_CACHE_TTL_SECONDS` | Reference backend B | Config, in `.env` |
| `LLM_API_KEY` (+ `LLM_BASE_URL`, `LLM_MODEL`) | Backend A optional AI | Optional; no model weights in repo |
| SAM.gov API key | Connector refresh | Name as configured in the connector environment; not in repo |

`.env.example` files hold placeholders only. Rotate any credential that
ever appears in a document, screenshot, or commit, and revoke lent
GitHub tokens when the work is done.

## Troubleshooting

- **`[skip ci]` ate my deploy.** A commit message containing `[skip ci]`
  skips workflows — including the deploy/refresh you wanted. Bot commits
  that must trigger downstream work must not carry it (this bit the
  steward/alerts regeneration before; the fix was removing `[skip ci]`
  from bot workflows). If a push "did nothing," check the commit message
  first, then the workflow's path filters.
- **Workflow push rejected / workflow file won't land.** Pushing changes
  under `.github/workflows/` requires a token with the `workflow` scope
  (classic PAT) or the GitHub web UI; a token without it gets a refusal
  that looks like a generic permission error. Also: one broken workflow
  file in a batch can block the whole push — isolate the failing file
  instead of resending the batch. Keep workflow edits in their own commit.
- **Binary uploads (PNG icons, MP3 song).** Large binaries do not travel
  well through API/commit tooling: upload via the GitHub web UI (or a
  browser session) in a dedicated commit. Mind Pages' 25 MiB/file limit
  (the Oak Grove Mercy MP3 is ~4.4 MB — fine for Pages, awkward for API
  commits) and keep a source-link interim until the binary lands; never
  claim the binary is live until the live URL serves it.
- **Worker route returns 503 UNAVAILABLE.** Usually a snapshot not yet
  published on Pages (deploy order, above) or `SYNC_ADMIN_TOKEN` unset
  for the sync route. Both are fail-open honesty, not outages — publish
  the shard / set the secret, then re-verify.
- **Counts disagree between pages.** Counts belong to different layers
  (52 packages; 1,922 registered sources; 1,634 human-verified; 944
  matrix records; 101 curated). Never merge layers into one number;
  re-read the live index JSON before quoting any of them.
- **Catalog state tools show UNAVAILABLE.** The per-state shard failed to
  load (offline, mid-deploy, renamed path). Reload; check
  `data/state-packages/{XX}/sources.json` and
  `data/us-grant-matrix/states/{fips}.json` on the live site. Missing
  stays UNAVAILABLE — do not backfill from memory.
- **Rate limits (GitHub API / source sites).** Unauthenticated GitHub API
  is easily exhausted; a 403/429 is a hard stop for that provider in that
  task — wait for reset, work serially, prefer raw file reads. Source
  sites that bot-block stay `listed`/`unavailable` with the reason
  recorded; never upgrade a verification level to make a count look better.
- **Reference backend "live" data degraded.** USGS/NWS unreachable →
  HTTP 200 with `"status":"degraded"` and empty/partial data, by design.
  Check `/metrics` upstream counters. Degraded is honest; invented river
  numbers would not be. Gauges are labeled by their own USGS station;
  Henderson → New Harmony gauge, Mount Vernon → Mt Carmel gauge,
  J.T. Meyers has no USGS IV site and is not a gauge in the API.

## Known limits

- No eligibility certification, no application submission, no award
  guarantee — the awarding agency's current notice controls.
- Pathway records carry no deadline/amount unless an official source
  published one; connector snapshots absent = reported, not faked.
- Pipeline/draft data are browser-local (per state in catalog tools);
  export JSON/Markdown before clearing browser data or switching devices.
- Reference backends are not publicly deployed; Docker paths are
  self-host/reference until an owner-provisioned host exists.
- Lighthouse assessments are historical (Nov 2026) and incomplete by
  design; unscored candidates stay null-scored.

---

*Dedicated to my Parents Bill and Beverly Tucker, my Point Township
Community and Church Family. — Anthony John Tucker*
