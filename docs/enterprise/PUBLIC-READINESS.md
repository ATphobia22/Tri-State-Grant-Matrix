# Public Readiness — i-CARE GODFirst Edition

Checked 2026-12-25. Site: https://tri-state-grant-matrix.pages.dev/
Repo: https://github.com/ATphobia22/Tri-State-Grant-Matrix (public, owner-only write)

## Verdict
Ready for public use as a free research and preparation platform, with the
honest limits below. It is not a government site, does not determine
eligibility, and does not submit applications.

## Checklist
| Area | Status | Evidence |
|---|---|---|
| Pages live (home, dashboard, lighthouses, US Grant Matrix, apply, help, privacy, terms) | PASS | HTTP 200 verified after deploy; smoke script `scripts/public_readiness_smoke.py` |
| Broken internal links / data indexes | PASS | Crawl 2026-12-25: 0 broken internal links, 21/21 data indexes 200 |
| 404 / robots / sitemap / favicon / manifest / canonical / OG | PASS | Real files replace SPA soft-404 fallback; branded 404 |
| Error states | PASS | Failed JSON/API loads show UNAVAILABLE with snapshot fallback, never silent empty |
| Accessibility WCAG 2.2 AA (source audit) | PASS with limits | Contrast all AA (worst 5.08:1), skip links, focus rings, 44px targets, reduced motion, 375px; real screen-reader/iPhone check still owed |
| Security headers / CSP | PASS with limit | `_headers` CSP + frame deny + permissions policy + HSTS; `unsafe-inline` kept honestly until inline JS/CSS extraction |
| Secrets / PII scan | PASS | 0 credentials/PII in live pages; repo tree scan clean (history scan recommended in CI) |
| Privacy / terms | PASS | No accounts, no analytics/tracking verified, local drafts; not-government disclaimer, 911/988/211 |
| Licensing / TLS | PASS | GPL-3 + THIRD_PARTY.md; Cloudflare free TLS now, Caddy/Let's Encrypt home tier documented |
| App icon / installability | PASS | PNG icon set 192/512/maskable/apple-touch/favicon + OG image, PWA manifest, Help & Install page |
| Performance / free limits | PASS with limit | Lazy shards; "all states" defaults are heaviest views (~128-157KB gzip); federal-first default is an owner decision |
| Community | PASS | Issue templates (grant/source/accessibility), CONTRIBUTING, README quickstart + how-to-use/install/capabilities/guardrails/goals; Discussions welcome drafted, not posted |
| Worker API | PASS | v2.3.0 /readyz warnings [], USA routes live, sync locked 503 until owner token |

## GODFirst AI Guardrails (summary)
Human authority final; evidence labels OBSERVED/DERIVED/SCENARIO/UNAVAILABLE;
no fabricated data; listed/connected is never verified eligibility; human
approval gates for consequential changes; all welcome, no belief gate;
privacy by design; federated credentials only. Full text:
`docs/enterprise/GODFIRST-AI-GUARDRAILS.md`.

## Goals
No one left behind: every state, county, township, and city with equal
capability, zero-dollar, open source, owned outright by the community.

## Remaining limits / owner calls
- Real iPhone + screen-reader verdict owed.
- Inline JS/CSS extraction to drop CSP `unsafe-inline`.
- Federal-first defaults for lighthouses/matrix performance.
- Discussions welcome post awaits owner word.
- ~70 listed beacons re-verify queue; state program depth = pathways until
  state packs human-verify programs.
