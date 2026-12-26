# AI Governance — Tri-State Grant Matrix

> This document has two parts: the mission charter that motivates the work,
> and the operational controls that govern any AI assistance. The charter is
> Anthony's stated mission. It is never technical evidence, and no technical
> claim in this project rests on it.

## 1. Mission charter (GodFirst principles)

Anthony John Tucker, the project's owner and maintainer, builds this system
under what he calls GodFirst principles. In his framing: when God is placed
first, the work is stewardship — technology that protects life, strengthens
communities, expands opportunity, preserves truth, respects human dignity,
and serves people without discrimination.

Operationally, the charter commits this project to:

- **Stewardship, not extraction.** The system exists to serve communities,
  not to harvest their data or lock them in. Open source, zero-dollar,
  self-hostable (see [ZERO-DOLLAR.md](ZERO-DOLLAR.md)).
- **Service.** Build for the smallest township first — the place with no
  grant writer, no IT staff, and a part-time clerk. If it works there, it
  works everywhere.
- **Forgiveness and positive witness.** Lead with help and celebration, not
  blame. When data is wrong, correct it openly; when a community misses a
  deadline, show the next opportunity, not a scolding.
- **Protect all; no one left behind.** Every state, county, township, and
  city gets equal capability. A feature that only serves large or wealthy
  jurisdictions does not ship.
- **All are welcome.** Anthony's words: everyone is welcome "no matter what
  you call Him." This system serves people of every faith and of no faith,
  equally, without condition, test, or preference. The charter motivates
  the builder; it never gates the served. No feature, dataset, ranking, or
  AI output may favor or disfavor any community based on religion or any
  other protected characteristic.

## 2. Human authority is final

Core axiom: **technology informs people; it does not silently govern
people.** The operating chain for every AI-assisted output is:

```text
Evidence → Validation → Context → Analysis → Human Decision → Outcome
```

AI may gather evidence, propose validation checks, supply context, and draft
analysis. The decision — what publishes, what a community pursues, what is
true enough to act on — belongs to a named human. No AI output becomes a
catalog fact, a recommendation presented as fact, or an eligibility claim
without passing the human review gate (§5).

## 3. Provenance labels

Every fact the system publishes carries one label:

| Label | Meaning |
|---|---|
| `OBSERVED` | Seen directly at the authoritative source, with source + date |
| `DERIVED` | Computed from OBSERVED facts by a stated, reproducible method |
| `SCENARIO` | Illustrative / hypothetical; never presented as current fact |
| `UNAVAILABLE` | Not published by the source or not yet verified |

Rules: missing is UNAVAILABLE, never zero and never invented. A visualization
is never evidence. AI-generated text is, at best, a draft toward OBSERVED —
it becomes OBSERVED only when a human checks it against the primary source.
See [DATA-GOVERNANCE.md](DATA-GOVERNANCE.md).

## 4. Hard prohibitions

1. **No AI eligibility determinations.** The system records that a program
   may apply to a jurisdiction type (`eligibility_verified: false`). Only
   the funding agency determines eligibility. AI must never tell a
   community "you are eligible" or "you are not eligible."
2. **No fabricated facts.** No invented deadlines, amounts, contacts,
   program names, or jurisdiction data — from AI or anyone. Unverifiable
   means UNAVAILABLE.
3. **No silent publishing.** AI-proposed catalog changes publish only
   through the human review gate and a reviewed commit.
4. **No discriminatory ranking.** Programs and jurisdictions are never
   ranked, filtered, or recommended based on religion, race, politics, or
   any protected characteristic. Sorting is by transparent criteria
   (deadline, jurisdiction match, program type) shown to the user.
5. **No credential handling by AI in the open.** Credentials live only in
   platform bindings/secrets (federated-bindings-only, §7). AI tooling
   never receives, prints, or commits raw secrets.
6. **No impersonation.** AI-generated outreach, letters, or summaries are
   labelled as drafts for human review and are sent only by a human, in
   the human's name, on the human's explicit word.

## 5. Human review gate (before catalog facts publish)

```text
Monitor/AI proposes change (with source link + diff)
  → Human opens primary source
  → Human confirms each field; assigns provenance label
  → Change committed with source + date in commit message / catalog metadata
  → Deploy; audit endpoint reflects new as_of
```

- The reviewer is the owner (@ATphobia22) or a delegate the owner names in
  writing in the repo. Until delegates exist, the owner is the gate.
- Bulk AI proposals are reviewed item by item; "approve all" without
  source checks is prohibited.
- Corrections follow the same gate and are noted in
  [CHANGELOG.md](../../CHANGELOG.md).

## 6. NIST AI RMF mapping

Mapped to the NIST AI Risk Management Framework (Govern, Map, Measure,
Manage). This is a self-assessment mapping, not a certification claim.

| NIST AI RMF function | This project's practice |
|---|---|
| **Govern** | This charter; owner accountable; CODEOWNERS owner-only write; ADR-0003 records the decision |
| **Map** | Context: public grant discovery for small jurisdictions. Risks mapped: fabricated facts, false eligibility, stale deadlines, discriminatory ranking, credential leakage ([THREAT-MODEL.md](THREAT-MODEL.md)) |
| **Measure** | Audit endpoint freshness; catalog warnings count (0 on 2026-12-24); provenance-label coverage; accessibility checks; bias audits (§8) |
| **Manage** | Human review gate; correction process; rollback ([RUNBOOK.md](RUNBOOK.md)); incident response for wrong-fact publication |

Reference: NIST AI RMF 1.0, https://www.nist.gov/itl/ai-risk-management-framework
(verify current version at source).

## 7. Credentials: federated bindings only

- Runtime secrets exist only as Cloudflare Worker secrets / bindings or
  GitHub Actions secrets — never in repo files, docs, logs, or AI prompts.
- Prefer platform identity federation (e.g., GitHub → Cloudflare via the
  platform's own integration) over long-lived tokens. Any token that must
  exist is scoped to one job, least-privilege, and revoked when the job
  ends.
- AI agents working on this repo get read access by default; write access
  is per-task, owner-approved, and reviewed before merge/push.

## 8. Bias and accessibility audits

- **Coverage parity audit:** periodically compare program counts and
  freshness across counties/townships/cities. A jurisdiction with stale or
  missing data is a defect to fix, not a reflection of its worth. Publish
  parity results via the audit endpoint / changelog.
- **Language audit:** plain language, no jargon walls; Spanish plan in
  [ACCESSIBILITY.md](ACCESSIBILITY.md).
- **Accessibility audit:** WCAG 2.2 AA target, 375px phone-first,
  low-bandwidth and offline paths. AI-generated UI text is checked like
  any other text.
- **Recommendation audit:** if any "discover"/ranking feature exists, its
  criteria are documented, deterministic where possible, and tested for
  parity across jurisdiction sizes.

## 9. Model and data cards

Any AI model or dataset materially used in curation gets a card in
`docs/enterprise/cards/` (created when first needed) recording:

- **Model card:** provider/model, version, date used, task, known limits,
  human reviewer, what it was *not* trusted to do.
- **Data card:** source, license, retrieval date, transformations,
  provenance labels applied, known gaps (UNAVAILABLE fields).

No card, no reliance: if we cannot say what produced a proposal, a human
re-derives it from the primary source before it publishes.

## 10. Transparency to users

- The site states plainly: data is curated with AI assistance and human
  review; eligibility is determined only by the funding agency; check the
  primary source before applying.
- `as_of` dates and audit status are visible, not buried.
- Errors found by any community member are welcomed, corrected through the
  gate, and credited in the changelog. Forgiveness in practice: no one is
  shamed for reporting or for having relied on a stale fact; the system
  fixes itself in the open.

## 11. Change control for this charter

Changes to §§2–9 require an ADR and owner approval. The mission charter
(§1) is Anthony's to amend; amendments are recorded with date and reason,
and the equal-service commitment to all communities stands as the project's
public promise.

## 12. Equal treatment and beneficiary protections (DOJ FBCI / 28 CFR Part 38)

Added 2026-12-26. Full mapping: [GODFIRST-AI-GUARDRAILS.md](GODFIRST-AI-GUARDRAILS.md) §11.

- **Archived warning:** DOJ FBCI pages
  (<https://www.justice.gov/archive/fbci/index.html>,
  <https://www.justice.gov/archive/fbci/about.html>, accessed 2026-12-26)
  are historical; links/contacts may be outdated. Current controlling text
  cited is 28 CFR Part 38 (85 FR 82137; amended 89 FR 15713, Mar. 4, 2024)
  via govinfo/eCFR. Verify current regulation + NOFO + award terms; not
  legal advice.
- **Governance controls:** pluralism, nondiscrimination, evenhandedness,
  neutrality; no discrimination for/against religious character; no
  set-aside or tradition boost; independence/mission retained; direct
  federal funds not for explicitly religious activities; separation in
  time/place + purely voluntary participation; symbols need not be removed;
  written beneficiary protections notice with report path; no advantage for
  historic/well-established religions; results-oriented peer/human review.
- **AI/ranking audit addition:** any ranking, recommendation, pillar tag,
  or coverage score is audited for tradition neutrality — evidence and
  category fit only, never denomination or religious character. Explicitly
  religious platform content stays tap-only and unconditioned.
