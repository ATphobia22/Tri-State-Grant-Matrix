# City of Mount Vernon, IN — official site as a Grant Matrix source

Verified 2026-12-24 from the City of Mount Vernon CivicPlus site:
https://in-mountvernon.civicplus.com (sitemap: /sitemap.xml, 73 URLs).
Minutes/documents resolve under the same CivicPlus system at
mountvernonin.gov; those exact URLs are cited where used.

Honesty contract: this is a routing/source record, not a program list.
No programs, deadlines, or eligibility were inferred from city pages.
A jurisdiction-type match is not eligibility — verify in the NOFO.
Public office contacts only; no personal emails or mobile numbers.

## What was wired into the data

`site/data/jurisdictions.json`, unit `in-posey-city-mount-vernon`
(as_of 2026-12-24) now carries:

- `official_website`: https://in-mountvernon.civicplus.com/
- `city_hall`: 520 Main St., Mt. Vernon, IN 47620 · 812-838-5576 ·
  Mon–Fri 8:00AM–4:00PM (closed lunch 11:45AM–1:00PM)
  (source: https://in-mountvernon.civicplus.com/1/Home footer)
- `grant_routing[]`: topic → office → detail → exact source_url for
  Clerk-Treasurer (fiscal/budgets/claims/records), Mayor, Common
  Council, Board of Public Works, Water Department/Utility Board,
  Wastewater, Street Department (incl. storm sewer maintenance),
  Parks & Recreation/Parks Board, Building Commissioner,
  Redevelopment Commission/MVEDC/MVRDA, Bids module, Agenda Center.

The picker (`site/jurisdictions.js`) shows the official website and
City Hall contact when Mount Vernon is selected.

## Grant-relevant facts verified on the city site

- Clerk-Treasurer is the fiscal hub: bills/claims/accounts payable,
  annual budgets and financial reports, council and Board of Works
  minutes, ordinances, public records requests
  (https://in-mountvernon.civicplus.com/192/Clerk-Treasurer).
- Water Utility Board = the five council members; Water Department
  123 College Avenue, 812-838-2136
  (https://in-mountvernon.civicplus.com/215/Water-Department).
- Wastewater: 4.1 mgd dry / 9.2 mgd wet plant, 18 lift stations,
  138 miles of gravity sewer; 410 Old Hwy 69, 812-838-3396
  (https://in-mountvernon.civicplus.com/225/Wastewater-Department).
- Street Department owns storm sewer maintenance; 406 Old Highway 69
  South, 812-838-2352
  (https://in-mountvernon.civicplus.com/214/Street-Department).
- Parks: Mt. Vernon-Black Township Parks & Recreation, 716 Locust
  Street, 812-838-3691
  (https://in-mountvernon.civicplus.com/203/Parks-Recreation-Department).
- Redevelopment Commission (5 appointees: 3 mayoral, 2 council),
  MVEDC and MVRDA are listed on the Boards page with no department
  page, contacts, incentives, or TIF maps
  (https://in-mountvernon.civicplus.com/233/Boards). RDC Annual
  Spending Plan commitments (Hagemann Event Center, Library, Park
  Department, Façade Grant) appear in Dec 2, 2026 council minutes:
  https://www.mountvernonin.gov/AgendaCenter/ViewFile/Minutes/_12022026-141
- Bids: "There are no open bid postings at this time" (2026-12-24)
  (https://in-mountvernon.civicplus.com/Bids.aspx).
- Agenda Center carries Dec 2026 agendas/minutes for Board of Works,
  Common Council, Parks Board, Utility Board, Tree Board
  (https://in-mountvernon.civicplus.com/AgendaCenter).

## Capital projects mentioned (context only — not catalog programs)

- Tile Factory Road reconstruction: SR 62 to Mockingbird Lane /
  Posey County Bridge 65-00132, 0.75 mi, contract $5,640,528.48,
  47.65% complete Oct 2026, final completion May 15, 2027, INDOT
  Contract R-42808-A
  (https://www.mountvernonin.gov/DocumentCenter/View/493/Tile-Factory-Road_October-2026 ;
  project page https://in-mountvernon.civicplus.com/185/Tile-Factory-Road-Project
  returned no body text).
- Hagemann Park Event Center + skatepark + pickleball: completion
  targeted April/spring 2027; $800,000 READI2 award reported in
  Oct 15, 2026 Board of Works minutes; project total $13,329,191
  after Change Order #7 (Nov 12, 2026 minutes). No skatepark funding
  source found on the site.
  (https://in-mountvernon.civicplus.com/195/Mayor ;
  https://www.mountvernonin.gov/AgendaCenter/ViewFile/Minutes/_10152026-125 ;
  https://www.mountvernonin.gov/AgendaCenter/ViewFile/Minutes/_11122026-137)
- Brittlebank Pool: closed for 2026, new pool design begun, funding
  not yet secured; grant-writer help being sought (Sept–Oct 2026
  minutes). (https://in-mountvernon.civicplus.com/209/Parks-Pool-Community-Center)
- Façade Grant: named only as an RDC spending-plan commitment; no
  amounts or eligibility published. Not added as a program.
- Wastewater capital: truck-hauled waste receiving tank funding
  "rejected through the state" (Oct 15, 2026 minutes) — a live
  capital need, recorded here as context, not as a program.

## Deliberately NOT used, and why

- No floodplain page exists on the city site: no floodplain
  administrator, NFIP/FIRM, elevation-certificate, or LOMA routing,
  and no stormwater utility/MS4 page. Floodplain routing for the
  city is therefore UNAVAILABLE from this source — do not guess;
  verify with city/county. Only Street Department storm-sewer
  maintenance is stated.
- No grants page, no open bids/RFPs, no plans library (comprehensive
  / parks master / capital improvement / budget) in the sitemap.
- News Flash is stale (single item, May 2023); Alert Center empty.
- Project pages /185, /251, /224, /252 returned no body text in
  fetch (image/widget content unverified) — project facts above come
  from the Mayor page, Document Center PDFs, and minutes instead.
- A Lilly/ICDP $50,000 parks-planning grant mentioned in Sept 2026
  minutes had an Oct 30 deadline — past; not treated as open.
- Individual officeholders' personal contact details were not copied.
