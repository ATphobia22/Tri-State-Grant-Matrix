# i-CARE GODFirst Edition — National Community Care & Grant Development Platform

<p align="center"><img src="site/icons/icon-512.png" alt="i-CARE GODFirst Edition app icon — golden lighthouse beacon over the United States" width="160" height="160"></p>

**God First. Love · Grace · Mercy. Care for every community — every state, county, township, and city. Find funding pathways, research official sources, organize a local project, prepare an application draft.**

i-CARE GODFirst Edition is a free, public-interest national community care and grant development platform for **every state, county, township, and city** — 52 states/DC/Puerto Rico, 3,222 counties, 32,333 places, 36,421 townships/subdivisions, 2,112 registered sources, 1,661 human-verified beacons, 201 nonprofit/.edu resources, and 1,306 United States Grant Matrix records (including 362 state funding programs; 367 researched across all 52 jurisdictions, 294 human-verified / 73 listed). Its **United States Grant Matrix** module (https://tri-state-grant-matrix.pages.dev/us-grant-matrix.html) covers all 52 states/DC/PR in one matrix — federal opportunities, 728 state grant pathways, 367 state funding programs (grant vs revolving-loan labeled), and the 101-program curated catalog integrated as verified-depth records (Indiana, Illinois, Kentucky and federal scope tags) — alongside the national dashboard, lighthouses, and USA source routes. See `docs/enterprise/US-GRANT-MATRIX.md`. (The repository now lives at https://github.com/ATphobia22/i-CARE-GODFirst-USA; the former Tri-State-Grant-Matrix URL redirects there.) It brings a curated funding catalog, county-aware discovery, official government resource links, local project tracking, application-draft generation, cost-share arithmetic, public-meeting source indexes, and source-monitoring evidence into one browser-based workspace.

- **Live application:** https://tri-state-grant-matrix.pages.dev/
- **United States Grant Matrix module:** https://tri-state-grant-matrix.pages.dev/us-grant-matrix.html
- **Public API readiness:** https://tri-state-grants-api.atphobia22.workers.dev/readyz
- **Repository:** https://github.com/ATphobia22/i-CARE-GODFirst-USA
- **Issues / corrections / source suggestions:** https://github.com/ATphobia22/i-CARE-GODFirst-USA/issues
- **Deployment history:** https://github.com/ATphobia22/i-CARE-GODFirst-USA/actions/workflows/cloudflare.yml

> **Important:** This is an independent research and preparation tool. It is not a government agency, grant administrator, legal or engineering adviser, eligibility determination service, award database, or application-submission portal. A listing is a research lead—not proof that a program is open, that an applicant qualifies, or that funds are available. The current official notice and awarding agency control.

## About

> This platform is for the entire United States — all states, all communities, all families. Every family is home, because all are God's creations and all His children. All are welcome; faith is our charter, never a gate on who is served.


**i-CARE GODFirst Edition** is a free, open-source (GPL-3.0) national community care and grant development platform stewarded by **Anthony John Tucker**. Its goal: no community left behind — every state, county, township, and city gets the same free access to official grant sources, care resources, application criteria, and preparation tools, whatever its size or finances. God First · Love · Grace · Mercy — all are welcome; there is no belief test to use it.

**Current verified counts (live indexes, 2026-12-25):** 52 states/DC/Puerto Rico, 3,222 counties, 32,333 places, 36,421 townships/subdivisions, 2,112 registered sources, 1,661 human-verified beacons, 201 nonprofit/.edu resources, and 1,306 United States Grant Matrix records (including 362 state funding programs; 367 researched across all 52 jurisdictions, 294 human-verified / 73 listed). Counts are re-verified from the live data indexes before publication; missing data is labeled UNAVAILABLE, never invented.

**Capabilities in brief:** national dashboard with a complete view for every state/DC/PR; Lighthouses registry of official state/federal sources; United States Grant Matrix (federal opportunities + state pathways + curated catalog); Application Criteria Library with calculators and draft templates; nonprofit/.edu resource layer; per-state steward agents that check sources and timestamp evidence; crisis doors (911 / 988 / 211); installable on phone and desktop screens — see [Help & Install](https://tri-state-grant-matrix.pages.dev/help).

**GODFirst AI Guardrails (summary):** technology informs people, it never silently governs them — human authority remains final. Evidence is labeled (listed / connected / human-verified / UNAVAILABLE); a listing or API response is never proof of facilities, coverage, or eligibility; no fabricated data; eligibility and deadlines are verified in the current official NOFO; substantive changes need human review; private data stays private. Full text: [GODFirst AI Guardrails](#godfirst-ai-guardrails) and `docs/enterprise/GODFIRST-AI-GUARDRAILS.md`.

**Honest limits:** this is a research and preparation platform, not a government agency, eligibility determination, or submission portal. Listed ≠ verified; verify eligibility, deadlines, and amounts with the awarding agency and current NOFO.

## Contents

- [About](#about)
- [How to use](#how-to-use)
- [Install on your screen](#install-on-your-screen)
- [Capabilities, features & functions](#capabilities-features--functions)
- [GODFirst AI Guardrails](#godfirst-ai-guardrails)
- [Goals](#goals)
- [Who should use the Matrix](#who-should-use-the-matrix)
- [Geographic coverage](#geographic-coverage)
- [What is included](#what-is-included)
- [Getting started](#getting-started)
- [Feature-by-feature user guide](#feature-by-feature-user-guide)
- [Application preparation workflow](#application-preparation-workflow)
- [Understanding program and source statuses](#understanding-program-and-source-statuses)
- [County public-meeting records](#county-public-meeting-records)
- [Data sources and refresh process](#data-sources-and-refresh-process)
- [Live architecture and offline behavior](#live-architecture-and-offline-behavior)
- [Privacy and data handling](#privacy-and-data-handling)
- [Developer setup and verification](#developer-setup-and-verification)
- [Repository map](#repository-map)
- [Known limitations and responsible use](#known-limitations-and-responsible-use)

## Public quickstart

No account, payment, or installation is required. Pick the door that fits
what you came to do:

| I want to… | Go to |
|---|---|
| Find grants for my community anywhere in the United States and prepare a draft | [Grant Catalog & Tools](https://tri-state-grant-matrix.pages.dev/catalog) |
| See my state or the whole nation at a glance | [Home Dashboard](https://tri-state-grant-matrix.pages.dev/) |
| Find official state/federal sources ("lighthouses") | [Lighthouses](https://tri-state-grant-matrix.pages.dev/lighthouses) |
| Browse federal + every state's grant pathways in one matrix | [United States Grant Matrix](https://tri-state-grant-matrix.pages.dev/us-grant-matrix) |
| Learn application criteria, match/indirect-cost math, and templates | [Application Criteria Library](https://tri-state-grant-matrix.pages.dev/apply) |
| Check whether the public API is up | [API readiness](https://tri-state-grants-api.atphobia22.workers.dev/readyz) |
| Correct a grant fact, a source link, or report an accessibility barrier | [Open an issue](https://github.com/ATphobia22/i-CARE-GODFirst-USA/issues/new/choose) — facts need the agency's own page as source |
| Contribute code, data, curation, or translation | [CONTRIBUTING.md](CONTRIBUTING.md) (owner-only write; contributions arrive as issues and fork pull requests) |

On a small phone or slow connection, start with your state on the
Dashboard or Lighthouses page rather than an "all states" view, and see
[docs/enterprise/PUBLIC-READINESS-PERF.md](docs/enterprise/PUBLIC-READINESS-PERF.md)
for measured page weights and the zero-dollar free-tier guardrails.

> **Important:** This is an independent research and preparation tool. It is not a government agency, grant administrator, legal or engineering adviser, eligibility determination service, award database, or application-submission portal. A listing is a research lead—not proof that a program is open, that an applicant qualifies, or that funds are available. The current official notice and awarding agency control.

## How to use

A plain-language, step-by-step version of this section is published on the site itself: **[Help & Install](https://tri-state-grant-matrix.pages.dev/help)** (`site/help.html`). The short path:

1. **Pick your community.** Use the jurisdiction picker (state → county → township/city) on the [home page](https://tri-state-grant-matrix.pages.dev/), [Home Dashboard](https://tri-state-grant-matrix.pages.dev/), or [US Grant Matrix](https://tri-state-grant-matrix.pages.dev/us-grant-matrix). The picker is a research filter — it narrows state pathways to your state and keeps federal pathways visible; it does not decide eligibility.
2. **Find a pathway.** Search by project topic (`water`, `flood`, `fire`, `broadband`, `roads`, …) and narrow by sector, funding stage, and jurisdiction. On the Dashboard you also get care resources, beacons, crisis doors (911 / 988 / 211), and active opportunities by state; in [Lighthouses](https://tri-state-grant-matrix.pages.dev/lighthouses) you can search the registry of official state and federal sources directly.
3. **Open the official source.** Every promising result links to the agency's own program page and forms/guidance. Eligibility, deadlines, match, registrations, and submission rules live in the agency's current notice (NOFO) — read them there. A listing is a research lead, never proof of eligibility.
4. **Track and prepare.** Add program/county pairs to **My pipeline**, work the preparation checklist, use the [Apply criteria library](https://tri-state-grant-matrix.pages.dev/apply) (SAM.gov, SF-424, NOFO anatomy, budgets, match, indirect costs, procurement, Single Audit, calculators with formulas shown, draft templates), generate a draft narrative/budget from your verified project facts, and model cost-share splits as labeled scenarios.
5. **Back up and submit officially.** Export your pipeline and drafts (they live only in your browser). Submit the real application only through the awarding agency's authorized system, with your own credentials.

## Install on your screen

i-CARE GODFirst Edition is an installable web app — no app store, no account, no payment. Installing puts the lighthouse icon on your screen and opens the platform full-screen; it unlocks nothing and gates nothing, and updates arrive automatically when you reopen it online.

- **iPhone/iPad (Safari):** open [tri-state-grant-matrix.pages.dev](https://tri-state-grant-matrix.pages.dev/) in Safari → tap **Share** → **Add to Home Screen** → **Add**. (Apple requires these manual steps; there is no automatic prompt, and it must be Safari, not an in-app browser.)
- **Android (Chrome):** open the site in Chrome → tap **Install app** if prompted, or **⋮ menu → Install app / Add to Home screen** → confirm.
- **Desktop (Chrome/Edge):** open the site → click the **install icon** in the address bar (or menu → **Install i-CARE GODFirst Edition**) → **Install**. Long-press/right-click the installed icon for Dashboard / Grant Matrix / Apply / Help shortcuts where supported.

**Offline, honestly:** after a connected visit, loaded pages and published snapshots may open from cache and your on-device pipeline/drafts remain available. Live opportunity feeds, fresh source checks, agency websites, and application submission require a network connection; anything that cannot load is labeled **UNAVAILABLE** rather than presented as current.

## Capabilities, features & functions

| Module / capability | Function |
|---|---|
| Home / Find grants | Keyword search + county, jurisdiction, sector, and funding-stage filters over the curated catalog; official program and forms links on every result. |
| Dashboard | Care resources, beacons, crisis doors (911/988/211), active opportunities (live Grants.gov when available, dated snapshot otherwise), coverage and source-status evidence by state. |
| Lighthouses | Searchable registry of official state and federal grant sources for every state, DC, and Puerto Rico, linking to the agency source itself. |
| US Grant Matrix | Federal opportunities and state grant pathways for all 52 states/DC/PR in one matrix, down to county/township/city where recorded; curated verified-depth records integrated by scope tag; depth grows for every state. |
| Apply criteria library | SAM.gov, SF-424, NOFO anatomy, budgets, match, indirect costs, procurement, Single Audit, calculators with formulas shown, printable/copyable draft templates. |
| Jurisdiction picker | State → county → township/city research filtering that keeps federal pathways visible. |
| Pipeline & drafts | Track program/county pairs through preparation stages with a review checklist; document generator for draft narratives/budgets; export/backup. Stored on-device only. |
| Cost-share calculator | Illustrative federal/state/local funding-split scenarios with arithmetic shown. |
| Public-meeting records | Index of official county meeting archives and observed document links, growing state by state. |
| Source monitoring & audit | Published link checks, change flags, and timestamps — reachable is never dressed up as verified. |
| Installable web app | Home-screen/desktop install on iPhone, Android, and desktop; app shortcuts; limited offline reading from cache. |
| Accessibility | Small-phone (375px) layouts, visible keyboard focus, landmarks and skip links, plain-language evidence labels. |

Deliberately **not** provided: eligibility determinations, application submission, agency-portal login, funding guarantees, or a substitute for engineering, legal, financial, or grant-writing review.

## GODFirst AI Guardrails

The guardrails exist so this platform **informs people and never silently governs them**: Evidence → Validation → Context → Analysis → **Human Decision** → Outcome. In brief:

- **Human authority is final** — publishing, outreach, and submission require explicit human decisions; automation observes and flags, it does not decide.
- **Evidence is labeled** — **OBSERVED** (seen in an official source), **DERIVED** (computed from observed data), **SCENARIO** (what-if model), **UNAVAILABLE** (we do not have it — shown honestly, never as zero or a guess). A visualization is never evidence.
- **No fabricated data** — figures, deadlines, and rules come from government/primary sources or are labeled UNAVAILABLE.
- **Listed ≠ verified eligibility** — a listing/connection is a research lead; eligibility is verified only against the awarding agency's current notice, by a human.
- **Human approval gates** — drafts stay drafts until a human promotes them; silence is not approval.
- **All are welcome; no belief gate** — "GODFirst" names the builder's dedication (God First, Love, Grace, Mercy), never a test for who may be served.
- **Privacy: no accounts** — drafts and pipeline stay in your browser; no analytics or tracking scripts.
- **Federated credentials stay federated** — you sign in to SAM.gov/Grants.gov/agency portals with your own credentials on their sites; this platform never asks for, stores, or replays them and never submits in your name.
- **Open and ownable** — GPL-3.0, standard web technology, no token gates or lock-in.

Full text: [`docs/enterprise/GODFIRST-AI-GUARDRAILS.md`](docs/enterprise/GODFIRST-AI-GUARDRAILS.md).

## Goals

- **No one left behind** — a small township with a part-time clerk gets the same quality of grant-research tooling as a big city with a grants department.
- **Every state, county, township and city, equal capability** — one platform, the same honest labels, past, present, and future.
- **Care first, funding second** — crisis doors and care resources stand beside grant pathways, because people come before projects.
- **Zero-dollar** — free to use, install, inspect, and copy; no paywall between a community and public information about public money.
- **Open source as conviction (GPL-3.0)** — inspectable and reusable, so the capability outlives any one builder, vendor, or administration.
- **Truth as a core pillar** — real data with real provenance, or an honest "unavailable."
- **Generational protection** — build what outlasts us, for children and grandchildren.

## Who should use the Matrix

The project is designed to help people research and organize potential funding for public-benefit projects, including:

- City, town, and county governments.
- Townships, special districts, public utilities, and water or wastewater systems.
- Fire departments, EMS providers, law-enforcement agencies, and other public-safety organizations.
- Public-service and community-development organizations.
- Eligible nonprofit organizations and community partners.
- Local officials, clerks, administrators, planners, grant writers, and residents researching public funding.

Typical project subjects include water and wastewater, roads and transportation, flood mitigation, hazard resilience, emergency services, community facilities, broadband, housing, economic development, parks and conservation, health, and related public needs. The catalog's actual sectors and funding types are displayed on each program card.

The Matrix can help a user identify a possible funding route, collect official references, record their own preparation progress, and assemble a preliminary narrative. It does not replace professional engineering, environmental review, procurement, financial controls, governing-board approvals, grant writing review, or agency instructions.

## Geographic coverage

The national geography registry covers **every county in every state**; the applicant-type picker currently carries 120 fully mapped units across Indiana, Illinois, and Kentucky as the worked example each state package follows. County names, state abbreviations, and FIPS identifiers below match the published catalog and county source registry.

| State | County | County FIPS | Example communities shown in the catalog |
|---|---|---:|---|
| Indiana | Posey County | 18129 | Mount Vernon, New Harmony, Cynthiana, Griffin |
| Indiana | Vanderburgh County | 18163 | Evansville, Darmstadt |
| Indiana | Gibson County | 18051 | Princeton, Fort Branch, Owensville, Oakland City |
| Indiana | Warrick County | 18173 | Boonville, Newburgh, Chandler, Elberfeld |
| Illinois | White County | 17193 | Carmi, Norris City, Grayville |
| Illinois | Gallatin County | 17059 | Shawneetown, Ridgway, Equality |
| Illinois | Wabash County | 17185 | Mount Carmel, Allendale, Bellmont |
| Kentucky | Henderson County | 21101 | Henderson, Corydon, Robards |
| Kentucky | Union County | 21225 | Morganfield, Sturgis, Uniontown, Waverly |

**How county selection works:** the county selector narrows state-specific program entries to the selected county's state while retaining federal pathways. It is a geographic research filter. It does not perform parcel-level, census-tract, rural-area, service-territory, applicant-type, ownership, or legal eligibility analysis. A federal program may have additional population, income, disaster-declaration, site, or service-area rules.

## What is included

The published project inventory has documented **101 funding pathways**, **23 government and supporting-data resource links**, and a public-record source registry growing state by state. Those are catalog inventory counts—not counts of open competitions, verified eligible applicants, awards, or available dollars. The catalog snapshot identifies its data date in `site/data/catalog.json`; always check the current agency notice.

| Capability | Purpose |
|---|---|
| County-aware funding catalog | Search funding pathways relevant to Indiana, Illinois, Kentucky, and federal programs. |
| Search and filters | Narrow the catalog by keyword, county, state/federal jurisdiction, subject sector, and funding stage. |
| Official program and document links | Open the agency's program page, forms/guidance page, and any separately recorded deadline source. |
| Personal project pipeline | Track a program/county combination through four user-managed preparation stages. |
| Preparation checklist | Record which general planning prompts you have personally reviewed. |
| Application document generator | Create a draft narrative and preliminary budget summary from user-entered project information. |
| Export and backup | Export catalog results, pipeline records, application drafts, and source-audit data. |
| Cost-share model | Calculate illustrative federal, state, and local/other portions of a project budget. |
| Government resource directory | Search federal, Indiana, Illinois, Kentucky, and supporting-data links. |
| County public-meeting source index | Locate identified county meeting archives and observed document links. |
| Federal opportunity discovery | Display a server-backed result set when available, otherwise a dated published Grants.gov snapshot. |
| Source update and audit view | Review published link checks, source-change flags, and monitoring workflow history. |
| Static fallback and offline cache | Continue to use published static catalog and audit snapshots when the API or network is unavailable, subject to browser cache availability. |

## Getting started

1. Open the **[live Grant Matrix](https://tri-state-grant-matrix.pages.dev/)** in Safari, Chrome, Edge, or another modern browser.
2. Select **Find grants**.
3. Choose your state and community, or leave county unselected to search across the catalog.
4. Enter a search phrase such as `water`, `wastewater`, `roads`, `flood`, `fire`, `broadband`, or a project/program name.
5. Narrow the results using the subject sector, funding stage, and jurisdiction filters.
6. Open the **Official program** and **Forms / guidance** links for each promising result. Check the original notice for applicant type, eligible area, expenses, deadline, match, required registrations, and submission instructions.
7. Use **Track for a county** to add a program/county pair to **My pipeline**, or **Prepare application packet** to start a draft.
8. Use the **Cost-share model** to run a planning scenario and export the records you need to keep.
9. Submit an actual application only through the awarding agency's authorized application system.

### A practical example

A municipal water department in Posey County could select Posey County, search for water and wastewater pathways, review Indiana and federal program sources, record a promising program in its local pipeline, prepare a preliminary project-need and scope narrative, and calculate a hypothetical funding split. The department must still verify its legal applicant status, project service area, engineering requirements, match eligibility, and current application window with the relevant agency.

## Feature-by-feature user guide

The website presents eight primary work areas. The labels below correspond to the application's navigation.

### 1. Find grants

Use this section to discover and compare entries in the curated funding catalog.

**Controls and behavior**

- **Search:** searches program name, sector, jurisdiction, notes, and program identifier.
- **County:** selects a mapped county (national geography for every county is in the Dashboard and US Grant Matrix). Federal catalog entries remain visible alongside programs for the selected state's jurisdiction.
- **Department / purpose (sector):** filters by the catalog's subject-area classification.
- **Funding stage:** narrows entries to deadline-bearing, rolling/ongoing, or other program pathways according to the catalog status and date logic.
- **Funding jurisdiction:** narrows entries to federal or a state jurisdiction.
- **Clear filters:** resets the search, county, sector, stage, and jurisdiction controls.
- **Show more:** reveals additional matching cards in batches of 24.
- **Program card:** displays the program name, jurisdiction, sector, funding type, notes, status/deadline text, program ID, catalog review date when present, and source-check evidence when available.
- **Official program:** opens the primary agency/program reference.
- **Forms / guidance:** opens the recorded document or application-guidance reference.
- **Deadline source:** appears when the catalog has a separate deadline reference and check date.
- **Link not opening? Show and copy addresses:** reveals the full recorded official and document URLs for manual copying.
- **Prepare application packet:** transfers the selected program and current county selection into the document generator.
- **Track for a county:** opens the pipeline workflow so the user can confirm the county and create a local tracking entry.
- **Export filtered grant matrix (CSV):** downloads the currently filtered catalog results, including program identifiers, names, scope, sector, funding type, status, deadline, source URLs, review dates, and notes.

**How to interpret results**

A card may represent a grant, loan, subsidy, tax credit, technical-assistance route, provider-led program, ongoing funding mechanism, or historical/continuing pathway. A card without a closing date is not necessarily open. A date shown in the catalog is a research reference and must be checked against the latest official notice, including any earlier proposal, pre-application, or registration gate.

### 2. My pipeline

Use this section as a personal preparation board. It is not connected to Grants.gov or any state application portal.

**Add a tracked item**

1. Choose a program.
2. Choose the county for the specific project.
3. Select **Track this program**.
4. The application creates a local record for that exact program/county pair.

The same program can be tracked separately for different counties. Duplicate entries for the same program and county are prevented.

**Four user-managed stages**

1. **Prospects** — a possible funding pathway has been identified.
2. **Pre-Qualification** — the user is researching applicant, project, and program requirements.
3. **Drafting & Engineering** — the user is preparing project scope, budget, supporting evidence, and technical materials.
4. **Submitted** — the user records that they believe they have submitted through the actual agency process.

Changing a stage changes only the user's local planning record. The application does not submit, transmit, or verify an agency application.

**Checklist and progress**

- Expand **Review optional application checklist** on a tracked card.
- Mark each item only after you personally review it.
- The progress indicator counts reviewed checklist prompts.
- Checklist prompts are adjusted for the selected state and broad project sector (for example, Illinois GATA, Indiana application systems, Kentucky DLG/KIA, flood mitigation, water/planning/transportation, and economic-development/housing considerations).
- These are prompts, not an official or exhaustive program checklist. The current NOFO and agency guidance determine the actual requirements.

**Manage and export**

- Change the stage using **My application stage**.
- Select **Prepare draft** to move the tracked program and county into the document generator.
- Select **Remove** to delete a local tracking item and its checklist marks.
- Select **Export my pipeline (JSON)** to download a portable backup of all locally tracked records.

The pipeline is stored in the current browser's local storage. It does not synchronize across devices and is not stored in the public grant database.

### 3. Source directory

Use the directory to find official program, registration, application, compliance, and supporting-data portals.

- Search by resource name or URL.
- Filter by Federal, Indiana, Illinois, Kentucky, or Supporting data.
- Review the displayed domain and complete URL.
- Review the last recorded HTTP probe when available.
- Open the official source directly.
- For the Grants.gov resource, the directory also offers **Simpler.Grants.gov** as an alternative search destination.

The directory is a navigation aid. A successful HTTP check only indicates that an address responded to a technical request; it does not validate the accuracy, completeness, current funding status, or legal effect of the page.

### 4. Forms & resources

Use this section as a quick reference to government registration and application systems, state grant offices, federal agency portals, and project-evidence sources.

The directory is grouped into:
- Federal sources, including Grants.gov, SAM.gov, FEMA, and EPA references.
- Indiana offices and grant forms.
- Illinois GATA and agency catalogs.
- Kentucky DLG, KIA, and state forms.
- Supporting data, including flood maps, low-to-moderate income data, USDA rural eligibility mapping, USGS water information, and EPA ECHO.

The exact links are maintained in the published resource catalog. Some agencies require their own accounts, registrations, cookies, or browser features. The Matrix does not create or manage those credentials.

### 5. Document generator

Use this section to prepare an editable **working draft**, not an official application form.

**Available input fields**

- Applicant legal name.
- Applicant type (for example, city/town, county, township, utility/district, fire/EMS, law enforcement, nonprofit, or other).
- County and funding program.
- Project title and service-area/location description.
- Total project cost.
- Requested award amount.
- Proposed nonfederal match.
- Project timeline.
- Statement of need.
- Proposed scope of work.
- Measurable outcomes.
- Supporting evidence, risks, and open questions.

**Generate and review**

Select **Generate / update draft** (or the corresponding draft action) to create a draft containing the entered applicant/project details, a preliminary budget summary, possible application exhibits, and official program/document links. The draft explicitly leaves applicant eligibility undetermined and labels checklist items as possible exhibits to be checked against the notice.

**Save and export**

- **Save draft:** saves the entered fields in the current browser's local storage.
- **Load saved draft:** restores the locally saved fields in that browser.
- **Clear form:** clears the draft fields and refreshes the preview.
- **Download Word-compatible document (.doc):** exports HTML content with a Word-compatible MIME type. It is **not a native .docx package**.
- **Download HTML:** exports the rendered draft as an HTML file.
- **Download Markdown:** exports the draft as Markdown.
- **Download JSON:** exports the structured draft data, including the selected program, applicant/project fields, official links, checklist prompts, and a draft-only caution.
- **Print / Save as PDF:** opens the browser's print workflow; choose a PDF destination if desired.

Exported files may contain sensitive applicant or project details. Store and share them appropriately. No draft is automatically uploaded to the API, GitHub, or a funding agency.

### 6. Cost-share model

Use this tool to calculate a hypothetical funding split.

**Inputs**

- Total project cost.
- Federal share percentage.
- State share percentage.

The application calculates:
- Federal share.
- State share.
- Local/other remainder.
- A visual percentage breakdown.

Input validation requires a positive project cost (up to $1 trillion), each percentage from 0% to 100%, and a combined federal/state percentage no greater than 100%. The remainder is calculated so the components reconcile to the total in whole cents.

**Restore illustrative example** loads a $1,000,000 project with a 75% federal share and 0% state share. The resulting local/other remainder is $250,000.

This is arithmetic only. It does not establish an allowable match rate, eligible match source, grant award, reimbursement amount, or agency commitment. Verify match rules, caps, in-kind restrictions, and timing in the current notice.

### 7. Public meeting records

Use this section to locate county meeting archive indexes and source-listed agenda/minutes attachments.

- Browse the mapped county entries; every county nationwide is in the geography registry.
- Review county FIPS, source authority, and archive-research notes.
- Open official or delegated archive sources.
- Review the most recent published source observation and last successful check where available.
- Expand observed document links and open the original attachment at its source.
- Review source-review flags.
- Reload the committed records snapshot.

The registry identifies official county meeting archives for eight counties. **Wabash County, Illinois has an explicit current county-board archive research gap.** The Illinois State Archives link is historical reference material; Mount Carmel city council records are municipal records, not county-board minutes. They are not substituted for an official county archive.

The monitor checks source indexes and observed document URLs. It does not download and authenticate the content of every linked PDF or DOCX, determine what a board voted, infer a grant award, or guarantee that every meeting is listed. The page displays up to the first 20 observed document links per source when available.

### 8. Source updates

This section combines federal opportunity discovery with official-link and source-change monitoring.

**Federal opportunity discovery**

- Uses a live server-backed Grants.gov cache when qualifying records are available.
- Falls back to a dated, published snapshot when the live collection is empty or unavailable.
- The published snapshot covers four discovery topics: flood mitigation, water infrastructure, community facilities, and rural broadband.
- Opens the original Grants.gov opportunity detail page.
- Displays available agency, closing-date, and last-indexed information.

The fallback is a saved snapshot, not a live browser-side Grants.gov search. Opportunity dates and status must be rechecked at Grants.gov and in the current official notice.

**Official-link audit and change monitoring**

- Displays the latest published HTTP audit time and the number of unique URLs observed.
- Shows links or source changes/problems flagged for human review.
- **Reload published results** retrieves the latest published audit data; it does not start a new crawl.
- **Export link audit JSON** downloads the audit snapshot for independent inspection.
- **View and run update workflow** opens the GitHub Actions workflow for authorized maintainers.

An HTTP response, redirect, blocked request, timeout, or content fingerprint is technical evidence only. Automated monitoring does not silently rewrite program terms, deadlines, eligibility, award amounts, or legal requirements.

## Application preparation workflow

A disciplined project workflow helps keep research separate from formal eligibility and submission decisions.

1. **Define the public need.** Describe the asset, service gap, affected population, location, and consequences of not acting.
2. **Identify the applicant.** Confirm which legal entity would apply: city, county, township, utility, district, nonprofit, or another eligible organization.
3. **Search the Matrix.** Select the county and search by project purpose. Review both federal and relevant state pathways.
4. **Open primary sources.** Read the current NOFO, program rules, forms, amendments, FAQs, and agency-specific instructions.
5. **Verify eligibility.** Check applicant category, geography, ownership/site control, service area, eligible costs, match, registrations, and any pre-application requirements.
6. **Check all dates.** Record registration, letter-of-intent, proposal, pre-application, public hearing, and final submission deadlines—including time zone.
7. **Build the project scope.** Confirm engineering, environmental/historic preservation, procurement, permits, accessibility, and other technical prerequisites where applicable.
8. **Develop the budget.** Separate total cost, requested funds, eligible match, in-kind contributions, and funding sources. Confirm the program's match rules.
9. **Use the pipeline and generator.** Record preparation progress and create a draft from verified project facts.
10. **Review with responsible officials and professionals.** Confirm authorizations, board actions, engineering, finance, legal, and grant compliance as required.
11. **Submit through the official system.** Use the awarding agency's authorized portal and required forms.
12. **Preserve records.** Keep the final notice, submitted package, confirmations, correspondence, and exported Matrix planning records in the organization's approved records system.

## Understanding program and source statuses

| Display or term | What it means | What it does not mean |
|---|---|---|
| Funding pathway / program | A cataloged route to potential assistance. | That an active competition exists or money is available. |
| Grant / loan / subsidy / tax credit / technical assistance | The catalog's description of the type of assistance. | That the assistance is suitable for every applicant. |
| Open / deadline shown | A catalog status or recorded deadline reference. | A guarantee that the solicitation is still open or that earlier gates remain open. |
| Rolling / ongoing | The catalog describes a continuing or recurring route. | A promise of continuous funding or immediate acceptance. |
| Reviewed date | The date a catalog detail was recorded as reviewed, when supplied. | A guarantee that every linked agency page remains current. |
| HTTP reachable | A URL responded to the monitor's request. | Proof that the page is correct, complete, current, or an active grant. |
| Blocked / unavailable / timeout | The automated monitor could not confirm a normal response. | Proof that the source or document does not exist. |
| Changed / fingerprint | A monitored page or observed link set differs from a prior observation. | A verified change in award rules, eligibility, deadline, or government action. |
| County match | The selected county's state is used to filter catalog entries. | A geographic, legal, applicant, or project eligibility determination. |
| Pipeline stage | A user-entered preparation label. | An agency status or proof of submission. |
| Checklist progress | The number of planning prompts the user marked reviewed. | Agency approval or independent verification of required exhibits. |

Before relying on a listing, check the current official notice for the applicant category, service area, eligible expenses, registration requirements, pre-application gates, final deadline and time zone, match rate and restrictions, procurement, engineering/environmental reviews, reporting, and award conditions.

## County public-meeting records

The public-record index is intended to help users reach original county-government sources rather than relying on summaries.

| County | Current registry status |
|---|---|
| Posey, IN | Official county commissioners/council meeting source identified; area-plan source also listed. |
| Vanderburgh, IN | Official delegated Evansville/Vanderburgh Granicus archive identified; users must filter by the relevant board identity. |
| Gibson, IN | Official public-meetings and county council sources identified. |
| Warrick, IN | Official county commissioners page and county-linked meeting archive identified. |
| White, IL | Official county minutes and agendas sources identified. |
| Wabash, IL | Current official county-board archive not located; historical state archive and municipal Mount Carmel sources are explicitly reference-only. |
| Gallatin, IL | Official county board source identified. |
| Henderson, KY | Official Fiscal Court Agenda Center identified. |
| Union, KY | Official Fiscal Court meeting/minutes source identified; automated HTTP access may be blocked. |

The source registry is maintained at [site/data/public-record-sources.json](site/data/public-record-sources.json), the latest committed observation is [site/data/public-records-audit.json](site/data/public-records-audit.json), and the implementation/validation notes are in [docs/public-records.md](docs/public-records.md).

The monitor records index observations, timestamps, selected document URLs, and SHA-256 fingerprints. It does not hash the contents of every linked PDF/DOCX, authenticate every attachment, or determine whether a meeting action approved a grant. A first successful scan establishes a baseline. A blocked fetch, partial page, or disappearing index link must be interpreted cautiously.

## Data sources and refresh process

The Matrix links to original government sources. Examples include:

- [Grants.gov](https://www.grants.gov/) and [Simpler.Grants.gov](https://simpler.grants.gov/search)
- [SAM.gov](https://sam.gov/)
- [Indiana State grant opportunities](https://www.in.gov/sba/grants/state-agency-grant-opportunities/)
- [Illinois GATA](https://gata.illinois.gov/grants/csfa.html)
- [Kentucky Department for Local Government](https://dlg.ky.gov/grants/federal/Pages/default.aspx)
- Federal and state administering agencies and supporting-data portals listed in the source directory.

**The agencies are authoritative.** The Matrix is a discovery and planning layer over public references; it is not the source of legal program rules or funding decisions.

### Published automated processes

| Process | Function | Configured schedule |
|---|---|---|
| Grant/resource URL audit | Checks catalog and resource URLs, records HTTP observations and fingerprints, and publishes `site/data/audit.json`. | GitHub Actions daily at 13:15 UTC |
| Federal discovery snapshot | Collects Grants.gov results for the four discovery topics and publishes a dated snapshot. | Included in the 13:15 UTC workflow |
| County public-record index audit | Checks 12 monitored official/delegated archive indexes and observed document URLs; publishes `site/data/public-records-audit.json`. | GitHub Actions daily at 13:45 UTC |
| Audit receipt import | Imports bounded, deduplicated published audit observations into Cloudflare D1. | Worker Cron daily at 15:30 UTC |
| Website catalog/API read | The browser requests the read-only API when available and uses published static files as fallback. | On page load/reload |

Schedules are configured automation times, not guarantees of third-party availability or successful completion. Review the latest successful timestamps and the [GitHub Actions history](https://github.com/ATphobia22/i-CARE-GODFirst-USA/actions).

The curated catalog is source-controlled. Automated link checks do not silently change program descriptions, award amounts, applicant eligibility, or closing dates. A detected change is a review lead for a human maintainer.

## Live architecture and offline behavior

The public deployment uses a static web frontend with a read-only backend:

- **Frontend:** HTML, CSS, and browser JavaScript published through GitHub Pages from the repository's `site/` directory.
- **Public API:** Cloudflare Worker at `https://tri-state-grants-api.atphobia22.workers.dev`.
- **Database:** Cloudflare D1 for the published catalog and bounded source/audit records.
- **Static fallback:** published catalog, discovery, and audit JSON files under `site/data/`.
- **Offline support:** a service worker caches the application shell and selected published data files after a successful HTTPS visit.

The browser adapter reads `site/data/backend.json` for the API base URL, applies a bounded request timeout, validates the catalog response shape, and falls back to static published files if the API is unavailable or its response does not meet the expected catalog checks. Private draft and pipeline data are not sent to the read-only API.

The API readiness endpoint is a service-health check. A readiness response does not prove that every browser-origin request, external agency site, or opportunity source is available to every user.

### Offline and mobile use

- Visit the application over HTTPS at least once while connected so the service worker can install and cache the supported files.
- Some application views and published snapshots may remain readable from the browser cache when offline.
- Live API reads, fresh source checks, external government links, and agency application submission require network access.
- Opening a downloaded HTML file through `file://` is not the supported offline mode.
- On mobile or in-app browsers, official links may open in the same tab. If a government page does not load inside an embedded browser, copy its displayed URL into Safari or Chrome.

## Privacy and data handling

- Public browsing requires no Matrix account, payment, or installation.
- Pipeline records, checklist marks, and saved application-draft fields are stored in the current browser's local storage.
- Local records do not synchronize between devices and are not uploaded to the public D1 catalog.
- Export pipeline JSON and draft files before clearing browser data, switching devices, using private browsing, or sharing a device.
- Exported documents can contain sensitive applicant/project information. Keep them in an approved private location.
- Do not post credentials, personal identifiers, bank records, nonpublic bids, protected information, or unsubmitted applications in public GitHub issues or repository files.
- GitHub Pages and Cloudflare provide the hosting/API infrastructure and process ordinary network requests under their respective service policies.

## Developer setup and verification

The frontend is intentionally deployable as a static site. No frontend package installation or build bundler is required for the Pages artifact; the deployment workflow uploads `site/` directly.

### Requirements

- Git
- Python 3.12 or later for the repository's Python tests and monitoring scripts.
- Node.js 22 or later for the frontend Node test suite.
- A modern browser for interactive/manual acceptance testing.

### Run the test suites

From the repository root:

```bash
node --test tests/test_frontend.mjs
python -m unittest discover -s tests -v
```

### Run the public-record monitor locally

The documented monitor command is:

```bash
python scripts/monitor_public_records.py
```

The monitor is designed around the approved source registry and produces source-observation evidence. Review its output before committing generated audit changes.

### Deploy

The GitHub Actions workflow **Deploy grant portal** (historical workflow name) runs on relevant pushes to `main`, successful completion of the configured audit workflows, or manual dispatch. It checks out `main`, installs the specified Python and Node runtimes, runs the frontend and Python tests, uploads `site/` as the Pages artifact, and deploys it to GitHub Pages.

- Workflow: [pages.yml](.github/workflows/pages.yml)
- Actions: https://github.com/ATphobia22/i-CARE-GODFirst-USA/actions
- Public root: https://tri-state-grant-matrix.pages.dev/

For API/backend development, inspect the Worker and database migration files in the repository before changing routes or schema. Keep the browser adapter, Worker response contracts, D1 migrations, tests, and `site/data/backend.json` aligned. Never put credentials or private applicant records in the static frontend.

## Repository map

| Path | Responsibility |
|---|---|
| `site/index.html` | Main browser application, navigation, grant catalog view, document generator, and cost-share interface markup. |
| `site/backend-client.js` | Read-only API adapter, timeout handling, response checks, and static fallback behavior. |
| `site/command-center.js` | Local pipeline, preparation checklist, source directory, and cost-share calculations. |
| `site/public-records.js` | County source registry and audit snapshot presentation. |
| `site/discovery.js` | Federal opportunity result rendering and dated-snapshot fallback. |
| `site/data/catalog.json` | Published county, program, and resource catalog. |
| `site/data/backend.json` | Public API base URL configuration. |
| `site/data/discovery.json` | Published federal opportunity discovery snapshot. |
| `site/data/audit.json` | Published official-link audit snapshot. |
| `site/data/public-record-sources.json` | Public-meeting source registry (growing state by state). |
| `site/data/public-records-audit.json` | Latest committed public-record source observations. |
| `site/service-worker.js` | Application-shell and selected static-data caching. |
| `docs/public-records.md` | Public-record source validation and monitoring methodology. |
| `.github/workflows/pages.yml` | Test, package, and GitHub Pages deployment workflow. |
| `tests/` | Frontend and Python regression tests. |
| `scripts/` | Source monitoring and supporting maintenance scripts. |

## Care, Beacons & Song — I-CARE-GODFirst woven in

The ideas and functions of Anthony's I-CARE-GODFirst project now live inside
this national platform at [`site/care.html`](site/care.html) (live:
https://tri-state-grant-matrix.pages.dev/care): Franchise of Grace
(Love · Grace · Mercy), Beacons of Light and Covered/Thin/Gap coverage
method, Crisis Watch 5 dimensions × 3 horizons with forgiveness first,
Positive News First, the Lighthouse Test, One Front Door (911 / 988 / 211),
Neighbors Across Borders, Historical Evidence / Generational Integrity,
a client-side Document Center (letter, flyer, thank-you, sign-up — nothing
uploaded), How to Be a Beacon This Week, and an accessible, no-autoplay
player for Anthony Tucker's song "Oak Grove Mercy" (used with his
permission — it is his song; no lyrics are displayed). Framework data:
`site/data/care-framework.json`. Full reconciliation of every source
feature, dataset, backend route and workflow — integrated, already
present, or not integrated with reason — is in
`docs/enterprise/ICARE-GODFIRST-MERGE.md`. The source repository remains
untouched as the family snapshot and reference. Every family is home,
because all are God's creations and all His children; all are welcome.

## Known limitations and responsible use

1. **No eligibility certification.** County selection is not an eligibility engine. Applicant and project eligibility must be confirmed in the current agency rules.
2. **No grant submission.** The Matrix does not log in to agency portals, transmit applications, or confirm submission.
3. **Catalog status is not an award.** A funding pathway may be ongoing, closed, loan-based, conditional, provider-led, or awaiting a new notice.
4. **Deadlines can have multiple gates.** A final deadline may appear even when an earlier mandatory proposal or pre-application stage has closed. Read the complete notice and amendments.
5. **Federal snapshot may be stale.** When the live server-backed collection is empty or unavailable, discovery displays a dated snapshot. Confirm every result at Grants.gov.
6. **Monitoring is technical, not substantive.** HTTP checks and hashes do not prove the contents of a page, an active funding opportunity, or a change in legal requirements.
7. **Public records are not fully ingested.** Linked PDF/DOCX content is not authenticated or indexed as meeting text. Wabash County, Illinois remains a documented official archive gap.
8. **Local storage is device/browser-specific.** Back up drafts and pipeline data. Clearing browser storage can remove them.
9. **Offline support is limited.** Cached pages and snapshots may be available offline; API calls, source verification, and agency portals are not.
10. **No guarantee of funding.** The Matrix does not guarantee award availability, application success, reimbursement, or a particular funding amount.

When in doubt, rely on the awarding agency's current notice, official program officer, and authorized application system. Treat the Matrix as a research, planning, and record-organization aid.

---

**Project:** i-CARE GODFirst Edition — United States Grant Matrix  
**Geographic scope:** Posey, Vanderburgh, Gibson, Warrick (Indiana); White, Gallatin, Wabash (Illinois); Henderson, Union (Kentucky).  
**Public application:** https://tri-state-grant-matrix.pages.dev/

## Dedication

> Dedicated to my Parents Bill and Beverly Tucker, my Point Township Community and Church Family. Without them showing me Gods Love, Mercy, and Grace, I would have never been able to become the creative person I am today. Unconditional Love, Patience, and Forgiveness shined thru them like the Lighthouses God intended them to be and I AM grateful for them and I will never forget where I came from and appreciate the time they gave me to grow, make mistakes, learn, and heal.
>
> Everything ive coded and tried to do with any of the software projects I'm doing hopefully is a direct reflection of there lights still shining bright thru me!
>
> — Anthony John Tucker
