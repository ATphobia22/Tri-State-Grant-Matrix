# Threat Model — Tri-State Grant Matrix

> Scope: public static site (Cloudflare Pages), Worker API v2.2.1, D1,
> GitHub repo + Actions monitor, catalog data pipeline. Assessed 2026-12-25.
> Security reporting: see `SECURITY.md` in repo root.

## Assets

| Asset | Why it matters |
|---|---|
| Catalog accuracy | Wrong deadlines/eligibility mislead small communities with no staff to double-check |
| Repo write access | Whoever writes the catalog controls what every community sees |
| Cloudflare account | Deploys site + Worker + D1 |
| Availability | A down site during a deadline window is a real harm |
| Community trust | The mission fails if data is seen as rigged, stale, or for sale |

There is deliberately **no** resident personal data, no payment data, and no
application submission in scope. Keeping the asset list small is a security
feature.

## Trust boundaries

```text
Public internet ──► Pages (static)          [no secrets, cacheable]
Public internet ──► Worker API (read-only)  [D1 binding, no user auth]
GitHub Actions ──► repo commits (monitor)   [bot identity, scoped]
Owner ──► GitHub / Cloudflare consoles      [MFA, confirm-access gates]
AI tooling ──► proposals only               [no direct publish, no secrets]
```

## Threats and mitigations (STRIDE-lite)

| Threat | Example | Mitigation | Status |
|---|---|---|---|
| Spoofing | Fake site copying branding to harvest info | Canonical URL published in repo/README; site never asks for credentials or payment; teach users: we never ask | Active |
| Tampering (data) | Malicious or erroneous catalog edit | Owner-only write (CODEOWNERS), human review gate, git history, audit endpoint, corrections in changelog | Active; branch protection pending public flip |
| Tampering (supply chain) | Compromised dependency | Minimal dependencies, Dependabot (`.github/dependabot.yml`), lockfiles, review before merge | Active |
| Repudiation | "Who changed this deadline?" unanswerable | Every change is a signed-in commit citing its source; monitor commits identified as bot | Active |
| Information disclosure | Secret committed to repo | Pre-flip secret scan (2026-12-24, limits noted in DEPLOYMENT-READY), secrets only in platform bindings, `.gitignore` hygiene, rotate on suspicion | Active |
| Denial of service | Traffic flood exhausts free Worker quota (100k req/day) | Static-first serving (unlimited static), Cloudflare edge caching, API pagination; degradation = static site still works | Active by design |
| Elevation of privilege | AI/agent tooling given broad tokens | Federated bindings only, least-privilege scoped tokens, revoke after job, AI proposes / human publishes | Policy active |
| Prompt injection | Source page or issue text instructing AI to alter catalog | AI output is proposal-only; human verifies against primary source; instructions in fetched content are data, never commands | Policy active |
| Stale-data harm | `[skip ci]` deploy block leaves old catalog live | Root-caused 2026-12-24; durable fix pending (workflow edits); `as_of` + audit visibility meanwhile | **Open — see DEPLOYMENT-READY #11–12** |
| Account takeover | Owner GitHub/Cloudflare compromise | MFA, confirm-access (sudo) gates, scoped tokens, no shared passwords | Owner responsibility; verify MFA on both accounts |

## Abuse cases specific to this mission

- **Favoritism injection:** pressure or edits that rank one community,
  faith, or political group above others. Mitigation: transparent sorting
  criteria, parity audits ([AI-GOVERNANCE.md](AI-GOVERNANCE.md) §8),
  owner-only write, public history once repo is public.
- **Deadline sabotage:** altering a deadline so a rival community misses it.
  Mitigation: source-cited commits, human gate, audit diffs.
- **Scraping for resale:** catalog is open source; reuse is allowed under
  the license. The defense against paywalling public data is keeping the
  original free and current.

## Residual risks (accepted, stated plainly)

- Free tiers have no SLA; quota exhaustion degrades the API (static site
  remains). Accepted under zero-dollar directive; escape hatches in
  [ZERO-DOLLAR.md](ZERO-DOLLAR.md).
- Single-maintainer bus factor. Mitigation: everything documented here,
  self-hostable, export = `git clone`; a successor needs only the repo and
  these docs.
- Public repo can be forked; forks are outside our control. The canonical
  site/repo links are the trust anchor.

## Review cadence

Revisit on: public flip, any auth/user-data feature, national scaling phase
gates ([ROADMAP-NATIONAL.md](ROADMAP-NATIONAL.md)), or any security
incident. Record changes with dates.
