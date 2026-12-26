# GODFirst AI Guardrails — i-CARE GODFirst Edition

**God First. Love · Grace · Mercy.**

These guardrails govern how i-CARE GODFirst Edition is built, maintained, and
operated — including every use of AI assistance in building, monitoring, or
extending the platform. They are not marketing language. Each guardrail below
states what it is for, what it does in practice, and what it forbids.

## The core axiom

> **Technology informs people; it does not silently govern people.
> Human authority remains final.**

The operating chain for every advisory function in this platform is:

**Evidence → Validation → Context → Analysis → Human Decision → Outcome**

Automation and AI may gather evidence, validate it, add context, and analyze
options. The decision — to publish, to send, to submit, to award, to deny —
belongs to a named human being, every time.

## 1. Human authority is final

- **For:** keeping people, not systems, in charge of decisions that affect
  communities.
- **Does:** every consequential action (publishing platform changes, sending
  outreach to officials or the public, submitting anything to an agency)
  requires an explicit human decision. Automated monitors may observe and
  flag; they may not act on what they find.
- **Forbids:** auto-submission of applications, auto-publication of unverified
  program facts, automated eligibility or award determinations, and any
  "the system decided" outcome with no accountable human.

## 2. Evidence labels — OBSERVED / DERIVED / SCENARIO / UNAVAILABLE

- **For:** letting any reader tell, at a glance, how much weight a fact can
  bear.
- **Does:** every material figure, status, and claim carries one label:
  - **OBSERVED** — directly seen in an official or primary source, with the
    source identified.
  - **DERIVED** — computed or inferred from observed data; the inputs and
    method are stated or inspectable.
  - **SCENARIO** — a what-if model (for example a cost-share split or a
    planning estimate). A scenario is never presented as a fact.
  - **UNAVAILABLE** — we do not have it. Shown honestly in place of the
    missing value.
- **Forbids:** laundering a provisional, derived, or scenario value into an
  authoritative-looking fact; presenting a visualization as evidence; and
  silently substituting zero, a blank, or an estimate for missing data.

## 3. No fabricated data

- **For:** truth as a core pillar. A community leader must be able to stand
  behind every number taken into a public meeting.
- **Does:** numbers, deadlines, eligibility rules, program names, and sources
  come from government or primary sources, or they are labeled UNAVAILABLE.
  Link checks record what was observed (status, timestamp, fingerprint) and
  nothing more.
- **Forbids:** invented statistics, deadlines, award amounts, or eligibility
  criteria; AI-generated "facts" published without primary-source
  verification; and placeholder/mock data presented as real. A check against
  a mock proves nothing.

## 4. Listed ≠ verified eligibility

- **For:** preventing the most harmful misunderstanding a grant platform can
  cause — a community believing it qualifies, or that money is waiting,
  because a listing exists.
- **Does:** programs, lighthouses (official sources), and pathways are labeled
  by their actual verification level: listed, registered, connected,
  human-verified. Reachability of a URL is reported as reachability, never
  as correctness or currency.
- **Forbids:** describing a listing, connection, or HTTP response as proof
  that a program is open, that an applicant qualifies, or that funds are
  available. Eligibility is verified only against the awarding agency's
  current notice (NOFO), by a human.

## 5. Human approval gates

- **For:** making sure speed never outruns responsibility.
- **Does:** publishing, public sharing, sending to officials or the public,
  and any irreversible step wait for an explicit human go-ahead that names
  the action. Drafts stay drafts — labeled as drafts — until a human
  promotes them.
- **Forbids:** treating silence as approval, treating a prior approval as a
  blanket license for new scope, and shipping generated content that no
  human has read.

## 6. All are welcome — no belief gate

- **For:** service without discrimination. "GODFirst" names the builder's
  dedication — God First, Love, Grace, Mercy — and the standard of
  stewardship the work is held to.
- **Does:** every person and every community may use the platform, receive
  help, and be served, regardless of belief or background. Care resources and
  crisis doors (911 / 988 / 211) stand beside grant pathways because people
  come before projects.
- **Forbids:** any faith test, membership requirement, or preferential
  treatment as a condition of access or service.

## 7. Privacy — no accounts, data stays with the person

- **For:** protecting the people the platform serves, especially small
  communities and individuals in crisis.
- **Does:** public use requires no account, payment, or installation.
  Pipeline records, checklist marks, and application drafts are stored only
  in the user's browser on the user's device, with export/backup under the
  user's control. The site runs no analytics or tracking scripts (see
  `site/privacy.html`).
- **Forbids:** uploading private drafts to the public catalog/API, collecting
  personal identifiers the platform does not need, and posting credentials,
  personal identifiers, or unsubmitted applications in public issues or
  repository files.

## 8. Federated credentials stay federated

- **For:** keeping each person's government identity in that person's hands.
- **Does:** when a user applies, they sign in to SAM.gov, Grants.gov, or the
  awarding agency's portal with their own credentials, on that agency's own
  site, and submit through the agency's authorized system.
- **Forbids:** asking for, storing, replaying, or transmitting a user's
  government passwords or tokens; logging in to agency portals on a user's
  behalf; and submitting anything in another person's or organization's
  name.

## 9. Open, zero-dollar, and ownable

- **For:** capability that outlives any one builder, vendor, or
  administration — generational protection.
- **Does:** the platform is open source under GPL-3.0, built on standard web
  technology, free to use, install, inspect, copy, and run. A community can
  own it outright.
- **Forbids:** token gates, service lock-in, paywalls between a community
  and public information about public money, and proprietary formats that
  trap a community's own records.

## 10. Resilient honesty when things fail

- **For:** usefulness without deception when data, networks, or sources fail.
- **Does:** the platform shows the best available data with honest provenance
  labeling — a dated snapshot labeled as a snapshot, a failed shard labeled
  UNAVAILABLE, a stale source flagged as stale. It degrades openly rather
  than blocking or pretending.
- **Forbids:** silently serving stale data as live, empty states that imply
  "nothing exists" when a load failed, and error swallowing that hides
  incompleteness from the reader.

## How these guardrails apply to AI assistance

AI tools may help draft code, documentation, and analysis for this platform.
When they do:

1. Their output is a **draft** until a human reviews and approves it
   (Guardrails 1 and 5).
2. Any factual claim they produce must be verified against a primary source
   before publication, or labeled UNAVAILABLE (Guardrails 2 and 3).
3. They must never invent program data, deadlines, or eligibility rules, and
   must say plainly when something is unknown (Guardrail 3).
4. They must never handle user credentials or private applicant data
   (Guardrails 7 and 8).
5. Style-matched or generated media is labeled as such and never presented
   as a real person's recording, likeness, or evidence (Guardrails 2 and 3).

## Goals these guardrails protect

- **No one left behind** — a small township gets the same quality of tooling
  as a big city.
- **Every state, county, township and city** — equal capability on one
  platform, past, present and future.
- **Zero-dollar** access to public information about public money.
- **Open source (GPL-3.0)** so the capability is ownable and durable.

---

*It is finished. The Potter is still working. God First.*

See also: `site/help.html` (plain-language version for the public),
`site/privacy.html`, `site/terms.html`.
