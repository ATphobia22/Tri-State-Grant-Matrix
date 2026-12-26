# ADR-0003: AI governance gates (human authority final)

- Status: Accepted (documented 2026-12-25)
- Date: 2026-12-25
- Decider: @ATphobia22 (owner)

## Context

AI assistance accelerates monitoring and curation, but a fabricated
deadline or a false eligibility claim harms exactly the small communities
this system exists to serve. The owner's GodFirst mission charter
(stewardship, service, forgiveness, protect all, no one left behind, all
welcome regardless of faith) motivates the work; operational controls must
stand on their own as engineering practice.

## Decision

Adopt ../enterprise/AI-GOVERNANCE.md in full, in particular:

- Chain: Evidence → Validation → Context → Analysis → **Human Decision** →
  Outcome. AI proposes; a named human publishes.
- Provenance labels OBSERVED / DERIVED / SCENARIO / UNAVAILABLE on every
  published fact; missing is UNAVAILABLE, never invented.
- No AI eligibility determinations (`eligibility_verified: false`
  semantics); only funding agencies determine eligibility.
- Human review gate before any catalog fact publishes; item-by-item
  source checks, no bulk approval.
- Federated-bindings-only credentials; AI tooling never holds raw secrets.
- Bias/coverage-parity and accessibility audits; model/data cards for
  material AI use; NIST AI RMF mapping (self-assessment, not certification).

## Consequences

Positive: trustworthy catalog; auditable decisions; equal service enforced
by parity audits; communities can verify every fact at its source.
Negative: curation is slower than full automation — accepted deliberately.
Throughput scales by adding human curators (roadmap phase 3), not by
removing the gate.

## Alternatives considered

- Fully automated ingestion/publishing: rejected — silent fabrication and
  stale-fact risk.
- No AI assistance at all: rejected — monitor/diff assistance is valuable
  inside the gate; the gate, not the tool, is the safeguard.
