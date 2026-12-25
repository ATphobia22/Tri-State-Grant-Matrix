# Contributing — Tri-State Grant Matrix

Thank you for helping every community — every state, county, township, and
city — find the grants it can pursue. All are welcome here, whatever your
background or faith. No one is left behind, including contributors: if any
step below is unclear, open an issue and ask.

## Ground rules

1. **Owner-only write.** Only @ATphobia22 can write to this repository
   (see `.github/CODEOWNERS`). Contributions arrive as issues and pull
   requests from forks; the owner reviews and merges. This protects the
   catalog every community relies on.
2. **Facts need sources.** Every program/jurisdiction fact must cite its
   primary source (funding agency page/notice) with retrieval date.
   Unverifiable = UNAVAILABLE, never guessed. See
   [docs/enterprise/DATA-GOVERNANCE.md](docs/enterprise/DATA-GOVERNANCE.md).
3. **No eligibility determinations.** We record that a program may apply
   to a jurisdiction type (`eligibility_verified: false`). Only the
   funding agency determines eligibility — never state otherwise in code,
   data, or docs.
4. **Human gate.** AI-assisted contributions are welcome and must be
   disclosed as such; a human verifies each fact against its source
   before merge. See [docs/enterprise/AI-GOVERNANCE.md](docs/enterprise/AI-GOVERNANCE.md).
5. **Zero-dollar.** Changes must keep the system operable on free tiers
   with no payment method. See [docs/enterprise/ZERO-DOLLAR.md](docs/enterprise/ZERO-DOLLAR.md).
6. **Equal capability.** Features must work for a township of 300 on a
   375px phone and slow connection, not only for large cities on desktop.
   See [docs/enterprise/ACCESSIBILITY.md](docs/enterprise/ACCESSIBILITY.md).
7. **No secrets, ever.** No tokens, keys, or personal data in commits,
   issues, or PRs. Security issues: see [SECURITY.md](SECURITY.md).

## Ways to contribute

- **Report a wrong/stale fact** — issue with program name, what's wrong,
  and the primary-source link. Corrections are credited in the changelog.
- **Add a program or jurisdiction** — PR with source-cited catalog entry,
  provenance label, and `as_of` update.
- **Curate a state pack** — see the national roadmap:
  [docs/enterprise/ROADMAP-NATIONAL.md](docs/enterprise/ROADMAP-NATIONAL.md).
- **Code, docs, accessibility, translation** — Spanish translation help
  especially welcome (human-reviewed; see ACCESSIBILITY.md).

## Pull request checklist

- [ ] Sources cited for every new/changed fact
- [ ] Provenance labels applied; UNAVAILABLE where unverified
- [ ] Tests pass (`tests/`); new behavior has a test or a stated reason
- [ ] 375px + low-bandwidth considered for UI changes
- [ ] No secrets, no personal data, no eligibility claims
- [ ] Changelog entry under Unreleased for user-visible changes

## Code of conduct

See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Kindness is infrastructure.
