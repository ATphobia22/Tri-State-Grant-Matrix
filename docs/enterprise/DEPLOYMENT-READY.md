# Deployment-Ready Checklist — Tri-State Grant Matrix

> Enterprise-grade means honest: every line is PASS, FAIL, or PENDING with
> evidence and a date. Nothing is marked PASS on intention. Last assessed
> 2026-12-25. Owner: @ATphobia22 (sole writer).

## Verdict

**Live and serving at zero dollars; not yet fully deployment-ready.**
Three owner-gated items remain: the public flip, the workflow edits, and the
real-phone check. All three are named below with their unblock step.

## Checklist

### Source control & ownership

| # | Item | Status | Evidence |
|---|---|---|---|
| 1 | Repo exists with license | PASS | `LICENSE`, `README.md`, `SECURITY.md` in repo root (checked 2026-12-25) |
| 2 | Public repo, owner-only write | **PENDING** | Flip staged 2026-12-24, blocked at GitHub confirm-access (owner tap); repo still private |
| 3 | CODEOWNERS (`* @ATphobia22`) | PASS (staged 2026-12-25) | `.github/CODEOWNERS` in this change set; effective once pushed |
| 4 | Branch protection on `main` | PENDING | Apply after public flip; requires owner settings tap |
| 5 | No secrets in repo (pre-flip scan) | PASS with limits | Scan 2026-12-24 found no real secret/private data; limits: no full-history grep, zip/patch not extracted |
| 6 | CONTRIBUTING / CODE_OF_CONDUCT / CHANGELOG / .editorconfig | PASS (staged 2026-12-25) | This change set |

### Build & deploy

| # | Item | Status | Evidence |
|---|---|---|---|
| 7 | Site deploys to Cloudflare Pages | PASS | https://tri-state-grant-matrix.pages.dev/ live 2026-12-24 |
| 8 | Worker deploys via Workers Builds | PASS | Worker v2.2.1, 2026-12-24 audit |
| 9 | D1 seeded and serving | PASS | Catalog served via `/v1/*`, 2026-12-24 |
| 10 | Daily monitor snapshots land | PASS | Monitor commits in repo history |
| 11 | Snapshot commits trigger deploy | **FAIL** | Bot commits end `[skip ci]`; Pages honors it; staleness proven 2026-12-24, cleared once by manual commit `004b64f` |
| 12 | Durable deploy fix (`[skip ci]` removal + `cloudflare.yml`) | **PENDING** | Needs GitHub web editor / workflow-scope push (owner step) |
| 13 | GitHub Pages disabled (Pages is Cloudflare) | PASS | Do not re-enable GitHub Pages (standing directive) |
| 14 | Rollback path documented | PASS (staged 2026-12-25) | [RUNBOOK.md](RUNBOOK.md) |

### Data quality

| # | Item | Status | Evidence |
|---|---|---|---|
| 15 | Catalog counts | PASS | 101 programs, 120 jurisdictions, 74 opportunities, warnings `[]` (2026-12-24) |
| 16 | Catalog freshness label | PASS | `as_of` 2026-12-19 in catalog metadata |
| 17 | Audit endpoint | PASS | `/v1/audits/latest` (origin param) |
| 18 | Provenance labels on facts | PARTIAL → target | Policy in [DATA-GOVERNANCE.md](DATA-GOVERNANCE.md); field-level backfill is roadmap work |
| 19 | `eligibility_verified: false` semantics documented | PASS (staged 2026-12-25) | [openapi.yaml](openapi.yaml), [AI-GOVERNANCE.md](AI-GOVERNANCE.md) §4 |

### Security & governance

| # | Item | Status | Evidence |
|---|---|---|---|
| 20 | SECURITY.md present | PASS | Repo root (not overwritten by this set) |
| 21 | Threat model | PASS (staged 2026-12-25) | [THREAT-MODEL.md](THREAT-MODEL.md) |
| 22 | AI governance charter + controls | PASS (staged 2026-12-25) | [AI-GOVERNANCE.md](AI-GOVERNANCE.md), ADR-0003 |
| 23 | Credentials only in platform bindings | PASS | No secrets in repo per item 5; policy in THREAT-MODEL |
| 24 | Dependabot | PASS | `.github/dependabot.yml` present (checked 2026-12-25) |

### Accessibility & reach

| # | Item | Status | Evidence |
|---|---|---|---|
| 25 | Responsive site | PASS | Live site |
| 26 | Real-phone jurisdiction-picker check (375px) | **PENDING** | Owed; owner's iPhone is the verdict device |
| 27 | WCAG 2.2 AA audit | PENDING | Plan in [ACCESSIBILITY.md](ACCESSIBILITY.md); not yet audited — do not claim conformance |
| 28 | Offline / low-bandwidth pack | PENDING | Roadmap phase 1 exit gate |
| 29 | Spanish i18n | PENDING | Plan in ACCESSIBILITY.md |

### Cost

| # | Item | Status | Evidence |
|---|---|---|---|
| 30 | Zero-dollar operation | PASS | Free tiers only; no payment method on file for R2/Access (owner decision 2026-12-23) |
| 31 | Free-tier ceilings + escape hatches documented | PASS (staged 2026-12-25) | [ZERO-DOLLAR.md](ZERO-DOLLAR.md) with verify-at-source links |

## Pending items — exact unblock steps

1. **Public flip (owner tap).** GitHub → repo Settings → change visibility to
   public → confirm access. Immediately after: apply owner-only lockdown
   (branch protection, CODEOWNERS enforcement). Note: forks cannot be
   disabled on a public repo; owner-only means only @ATphobia22 can write to
   this repo, not that copies cannot exist. The license governs copies.
2. **Workflow edits (web editor).** In `.github/workflows/monitor.yml` and
   `public-records.yml`, remove `[skip ci]` from bot commit messages; add the
   prepared `cloudflare.yml`. Verify: next monitor snapshot produces a Pages
   deployment and `/version` / audit timestamps advance without a manual
   commit.
3. **Phone picker check (owner device).** Open the site on the iPhone, run
   the jurisdiction picker at 375px, confirm every county/township/city is
   reachable and readable. Record pass/fail here with date.

## Definition of deployment-ready (exit criteria)

All FAIL/PENDING rows above resolved or explicitly waived by the owner in
this file with a date and reason. Until then, describe the system as
"live, zero-dollar, three owner-gated items pending" — never "fully
deployment-ready."
