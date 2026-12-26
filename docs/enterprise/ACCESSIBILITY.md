# Accessibility & Inclusion — Tri-State Grant Matrix

> Equal capability means a clerk on a cracked phone screen on rural
> bandwidth, a screen-reader user, and a Spanish-speaking resident all get
> the same grants, the same deadlines, and the same respect. Accessibility
> is not a feature; it is the mission applied to the interface.

## Target standard

**WCAG 2.2 AA** for the site and any generated documents. Status honesty:
as of 2026-12-25 no formal audit has been performed, so conformance is a
target, **not a claim**. The audit is a roadmap phase-1 exit gate
([ROADMAP-NATIONAL.md](ROADMAP-NATIONAL.md)).

Reference: https://www.w3.org/TR/WCAG22/ (verify current version at source).

## Non-negotiables

1. **375px first.** Design and test at 375px width (small phones) before
   desktop. The jurisdiction picker must be fully usable one-handed at
   375px — real-device check pending (DEPLOYMENT-READY #26); the owner's
   iPhone is the verdict device, emulators are advisory.
2. **Low bandwidth.** Static-first, minimal JavaScript, no heavy frameworks
   required to read core content. Core grant lists must render on slow 3G
   and degrade gracefully with JavaScript disabled where feasible.
3. **Offline path.** Target: a downloadable static pack (per state/county)
   a clerk can save and use without connectivity, clearly stamped with
   `as_of`. Roadmap phase 1.
4. **Keyboard & screen reader.** Full keyboard operability, visible focus,
   semantic HTML, labelled controls, sufficient contrast (AA), no
   information conveyed by color alone, text alternatives for map content
   (the list view is always equivalent to the map view — see
   [MAPS.md](MAPS.md)).
5. **Plain language.** Reading level aimed at a busy resident, not a grant
   professional. Every program explains in one plain sentence what it is,
   who it is for, and what to do next. Jargon is defined or removed.
6. **No dead ends.** Every jurisdiction — including one with zero current
   matches — shows a useful next step (next cycle, related programs, who
   to contact), never a blank page.

## Spanish i18n plan

- Phase 1: internationalize UI strings (extract to locale files; no
  hard-coded UI text in components). English remains source.
- Phase 2: professional-quality Spanish translation of UI + plain-language
  program summaries, human-reviewed (AI draft + human review gate, same as
  catalog facts). Machine translation alone never publishes.
- Phase 3: additional languages by community need, same gate.
- Dates, numbers, and currency formatted per locale; deadlines always show
  timezone explicitly.
- Language choice persists, is reachable in one tap, and never changes
  which programs a community sees — equal capability across languages.

## Testing checklist (per release touching UI)

- [ ] 375px real phone: picker, program list, program detail, audit/`as_of`
- [ ] Keyboard-only walkthrough of the same flows
- [ ] Screen reader pass (at least one: VoiceOver or NVDA) on picker + detail
- [ ] Contrast check on changed colors; 200% zoom without horizontal scroll
- [ ] Slow-network throttle (3G profile): core content readable
- [ ] JavaScript disabled: core content still reachable or honest fallback
- [ ] Plain-language read: a non-specialist can state the next step

Record results with date + device in the changelog or release notes.
Failures are defects with the same priority as wrong data when they block
a community from its grants.

## Feedback

Accessibility barriers are bugs. Report via repo issues (once public) or
the contact in `SECURITY.md`/README. Fixes are credited in the changelog.
No one should have to disclose a disability to get equal capability.
