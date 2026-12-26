# Runbook — Tri-State Grant Matrix

> For the maintainer (and any successor). If it's 2 a.m. and something is
> wrong, start at §1. Honest status beats fast status: tell communities
> what is known, what is not, and when the next update comes.

## 0. Quick checks (2 minutes)

```bash
curl -s https://tri-state-grant-matrix.pages.dev/ -o /dev/null -w "%{http_code}\n"
# Worker routes (base = site origin unless a separate Worker origin is configured):
curl -s https://tri-state-grant-matrix.pages.dev/version
curl -s https://tri-state-grant-matrix.pages.dev/readyz
curl -s "https://tri-state-grant-matrix.pages.dev/v1/audits/latest"
```

Record: HTTP codes, Worker version (expect v2.2.1 until superseded),
catalog `as_of`, audit warnings. Compare against
[DEPLOYMENT-READY.md](DEPLOYMENT-READY.md).

## 1. Incident triage

| Symptom | Likely cause | First move |
|---|---|---|
| Site down (5xx / unreachable) | Pages deploy failure or Cloudflare incident | Check Cloudflare dashboard → Pages → latest deployment; check Cloudflare status page |
| Site up, data stale | Monitor snapshot didn't deploy (`[skip ci]` bug until workflow fix lands) | Check latest repo commit vs deployed `as_of`; manual deploy trigger (§3) |
| API errors, static fine | Worker quota (100k/day free) or D1 daily limit | Check Worker analytics; static site is the fallback — announce API degradation, wait for 00:00 UTC reset or reduce API load |
| Wrong fact live | Curation error | §5 correction procedure — fix fast, disclose plainly |
| Suspected compromise | Unexpected commits/deploys | §6 |

Severity: wrong eligibility/deadline data live = highest (communities act on
it). API down with static up = medium. Cosmetic = low.

## 2. Deploy (normal path)

1. Catalog/code change reviewed and committed to `main` (human gate).
2. Pages + Workers Builds deploy automatically on push.
3. Verify: §0 checks; confirm `as_of` advanced; confirm audit warnings `[]`
   or explained.
4. Note the deploy in [CHANGELOG.md](../../CHANGELOG.md) if user-visible.

Known gap until workflow fix lands: monitor bot commits ending `[skip ci]`
do **not** deploy. After each monitor snapshot, either confirm a deployment
happened or trigger one (§3). Durable fix: remove `[skip ci]` from bot
commit messages in `monitor.yml` / `public-records.yml` and land
`cloudflare.yml` via GitHub web editor (owner step).

## 3. Manual deploy trigger

Options, in order of preference:

1. Push an empty or docs commit to `main` (proven 2026-12-24, commit
   `004b64f` cleared staleness).
2. Cloudflare dashboard → Pages project → retry/redeploy latest deployment.
3. Wrangler/`cf` CLI deploy from a trusted machine, if configured.

Verify with §0 after any trigger. A deploy that "succeeded" but didn't
advance `as_of` did not fix staleness.

## 4. Rollback

- **Site/Worker:** Cloudflare dashboard → Pages/Workers → deployments →
  roll back to previous known-good deployment. Then fix forward in repo;
  never leave dashboard state diverged from `main` without a note here.
- **Catalog data:** `git revert` the bad catalog commit, push, re-seed D1
  (§7), verify `as_of` and audits.
- **D1:** restore from export (§7) or re-seed from repo catalog (repo is
  source of truth). D1 Time Travel may be available depending on plan —
  verify at source before relying on it:
  https://developers.cloudflare.com/d1/reference/time-travel/

## 5. Wrong-fact correction

1. Verify against primary source.
2. Fix catalog, commit citing source, deploy, re-seed if needed.
3. Changelog entry: what was wrong, dates it was live, what is correct now.
4. If a deadline was misstated and may have caused a missed opportunity,
   say so plainly and link the next cycle / related programs. Forgiveness
   and honesty over reputation management.

## 6. Suspected compromise

1. Rotate/revoke tokens (GitHub, Cloudflare) from a trusted device.
2. Review recent commits, Actions runs, and deployments; revert anything
   unrecognized.
3. Force re-deploy from known-good `main`.
4. Disclose in changelog once contained: what happened, what data (if any)
   was affected. Catalog is public data; the risk is tampering, so audit
   catalog diffs for the exposure window field by field.

## 7. Backup, export, restore drill

- **Backup = the repo.** `git clone` is a full export of code + catalog +
  docs. Keep at least one clone off GitHub (owner machine / Drive).
- **D1 export:** use Wrangler D1 export or the dashboard to dump SQL;
  store with date in filename alongside the repo clone. (Exact command:
  verify against current Wrangler docs at run time —
  https://developers.cloudflare.com/d1/ )
- **Restore drill (quarterly, and before each roadmap phase gate):**
  1. Clone repo to a clean directory.
  2. Seed a fresh local SQLite/D1 from catalog using `scripts/`.
  3. Serve `site/` statically; run §0 checks against the local copy.
  4. Record drill date + result below. A backup never restored is a hope,
     not a backup.

| Drill date | Performed by | Result | Notes |
|---|---|---|---|
| — | — | Not yet performed | First drill due before public flip is announced as deployment-ready |

## 8. Routine cadence

- Daily: monitor snapshot lands; confirm deploy (until `[skip ci]` fix,
  manual confirmation).
- Weekly: check audit warnings, `as_of` age, Dependabot alerts.
- Monthly: coverage-parity spot check (any jurisdiction stale/missing?),
  free-tier usage vs ceilings ([ZERO-DOLLAR.md](ZERO-DOLLAR.md)).
- Quarterly: restore drill, threat-model review, accessibility spot check
  on a real phone.
