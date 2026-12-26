# i-CARE GODFirst Edition redesign — map / print / PWA research notes

- Repo context given: `ATphobia22/i-CARE-GODFirst-USA`, static site on Cloudflare Pages, zero-dollar, GPL-3.
- Requirement: 2D full map, US state polygons + lighthouse markers, **no API key**, free licensing.
- Sources accessed **2026-12-25** (official/project sources preferred; secondary size measurements labelled as such).
- This is engineering research, not legal advice. Keep third-party notices in the repo (`THIRD_PARTY_NOTICES.md`) and re-check provider terms before launch — tile terms change (CARTO changed in Sept 2026, below).

---

## 1. Verdict table — recommended stack

| Layer | Recommendation | License / cost | Why |
|---|---|---|---|
| Map renderer | **MapLibre GL JS 6.x, pinned exact version, vendored/self-hosted in repo** (ESM `maplibre-gl.mjs` + CSS + worker file). CDN only as fallback (see §3). | BSD-3-Clause, $0, no token/account | Vector basemap styling (quiet Positron-style under lighthouse markers), built-in GeoJSON clustering, GeoJSON state-polygon fill/line layers, future PMTiles self-host path. GPL-3 compatible. |
| Basemap tiles/style | **OpenFreeMap public instance**, Positron (quiet) or Liberty style: `https://tiles.openfreemap.org/styles/positron` / `.../styles/liberty` | Project MIT; data ODbL (OSM) + OpenMapTiles attribution; $0, **no key, no registration, no stated view/request limits, commercial use allowed** | Only major hosted option found that is simultaneously production-intended, no-key, unlimited-stated, and free. No SLA (donation-funded, single operator) — mitigate with fallback below. |
| State polygons | **Pre-converted GeoJSON committed to repo**, derived at build time from **us-atlas `states-10m.json`** (TopoJSON) or directly from Census cartographic boundary file (1:5,000,000 or 1:20,000,000 state layer) | us-atlas package ISC; underlying Census data public domain / not copyrighted, acknowledgement required | No runtime dependency, works offline/in PWA/print fallback, tiny after gzip, provenance clean. Pre-convert TopoJSON→GeoJSON offline so no `topojson-client` runtime dep is needed. |
| Lighthouse markers | GeoJSON source in MapLibre with **`cluster: true`** (built-in Supercluster), symbol/circle layers + count labels; HTML marker only for the selected lighthouse if needed | Included in MapLibre (BSD-3); Supercluster itself ISC | No extra plugin/license. Cluster click → `getClusterExpansionZoom`. |
| Accessible equivalent (required, not optional) | **Synced searchable list/table + state `<select>`** beside/below map, same data, same actions (select → detail, “show on map”) | Own code, GPL-3 | Canvas markers are not individually keyboard/screen-reader accessible. WCAG 2.2 equivalent is the list, not alt text on tiles (§8). |
| No-WebGL / tile-failure / print fallback | Static SVG of state polygons (generated from same GeoJSON at build time) + list; show automatically if WebGL2 unavailable or style/tiles fail | Own code/data as above | Covers older devices, blocked tile host, offline first visit, and gives a clean print map. |
| Print / PDF | **`window.print()` + print CSS** as primary; optional lazy-loaded jsPDF only if one-click named PDF file is a hard requirement | $0 / jsPDF MIT | Best CSS fidelity, selectable text, zero bundle cost (§9). |
| PWA | Web app manifest (192+512 icons, `standalone`) + service worker precaching shell + state/lighthouse GeoJSON; runtime-cache viewed basemap tiles with a cap, **no bulk prefetch** | $0 | Installable on Cloudflare Pages HTTPS; offline list/polygons even when tiles are not cached (§10). |
| Plan B renderer | Leaflet 1.9.4 (BSD-2) + Leaflet.markercluster (MIT) + OSM raster tiles | $0, no key | ~6× lighter, DOM markers keyboard-focusable by default, easier print. Rejected as primary only because the no-key raster basemap is donation-funded OSMF tiles with best-effort/no-SLA terms and no style control (§4). Keep as documented fallback if MapLibre proves too heavy on target phones. |

### CSP origins needed (recommended stack, self-hosted MapLibre)

```http
Content-Security-Policy:
  default-src 'self';
  script-src 'self';
  style-src 'self' 'unsafe-inline';
  img-src 'self' data: blob: https://tiles.openfreemap.org;
  connect-src 'self' https://tiles.openfreemap.org;
  worker-src 'self' blob:;
  font-src 'self' https://tiles.openfreemap.org;
  manifest-src 'self';
Referrer-Policy: strict-origin-when-cross-origin
```

Notes:
- `connect-src https://tiles.openfreemap.org` covers style JSON, TileJSON, vector tiles (`.pbf`), glyphs and sprites fetched by MapLibre; `img-src` covers sprite PNGs; `font-src` is defensive for glyph PBFs in some browsers.
- MapLibre docs: with a same-origin worker via `setWorkerUrl()` the required directives include `worker-src 'self'` and `img-src data: blob: 'self'`; CDN-loaded MapLibre auto-detects its worker and launders it through a same-origin Blob URL, so a strict CSP without `blob:` in `worker-src` breaks it — another reason to vendor it. Source: https://maplibre.org/maplibre-gl-js/docs/ (accessed 2026-12-25).
- If MapLibre is loaded from CDN instead: add `script-src https://unpkg.com; style-src https://unpkg.com 'unsafe-inline'; connect-src https://unpkg.com https://tiles.openfreemap.org; worker-src blob:`.
- Plan B (Leaflet + OSM raster): `img-src 'self' data: https://tile.openstreetmap.org;` plus script/style `'self'` if vendored, or `https://cdn.jsdelivr.net` if CDN.
- Do **not** set `Referrer-Policy: no-referrer` — OSMF tile policy requires a valid `Referer` from web pages, and CARTO keys break under `no-referrer` too. `strict-origin-when-cross-origin` sends origin cross-origin and satisfies this.

### Attribution text (visible on map, not hidden behind a toggle; repeat in print footer and About/Credits)

```html
<a href="https://openfreemap.org" target="_blank" rel="noopener">OpenFreeMap</a>
© <a href="https://www.openmaptiles.org/" target="_blank" rel="noopener">OpenMapTiles</a>
Data from <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a>
| State boundaries: U.S. Census Bureau (public domain) via us-atlas
```

- MapLibre adds OpenFreeMap/OpenMapTiles/OSM attribution automatically from the style; verify it renders and do not remove the attribution control. The OpenFreeMap part is stated as optional-but-nice; OpenMapTiles + OSM are required.
- If Plan B OSM raster is used instead: `© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors` (+ Census line). Leaflet’s own attribution prefix is on by default; keep it or credit Leaflet in Credits.

### GPL-3 compatibility

BSD-2-Clause (Leaflet), BSD-3-Clause (MapLibre, Protomaps code), MIT (markercluster, OpenFreeMap project, jsPDF), ISC (us-atlas, topojson-client, Supercluster) are all permissive and GPL-compatible; FSF lists Expat/MIT and modified BSD as GPL-compatible lax permissive licenses: https://www.gnu.org/licenses/license-list.html (accessed 2026-12-25). Conditions: retain copyright/license notices for vendored code. **Data is separate from code:** OSM-derived data remains ODbL (attribution + share-alike for a publicly distributed derivative *database*); do not relicense OSM-derived lighthouse/boundary data as GPL-3. Census geometry is public domain. A rendered map is an ODbL “Produced Work” — attribution required, share-alike applies to derivative databases, not to the site code.

---

## 2. Leaflet — license, version, CDN SRI

- License **BSD-2-Clause** (package.json `license` field; project site). Sources: https://github.com/Leaflet/Leaflet/blob/v1.9.1/package.json ; https://leafletjs.com/install.html (accessed 2026-12-25).
- Current stable **1.9.4** (last 1.x; `npm install leaflet` installs it until 2.0 ships). **Leaflet 2.0.0-beta.6** is a beta ES-module/class rewrite; official install page says stay on 1.9.4 if plugins don’t support 2.0 yet. For a production redesign today: **pin 1.9.4**, revisit 2.0 after stable + markercluster support is proven. Source: https://leafletjs.com/install.html (accessed 2026-12-25).
- Size ~42–43 KB gzipped JS + CSS (secondary measurements, Leaflet 1.9.4). No WebGL required; raster tiles + DOM/SVG/Canvas overlays.
- Official CDN snippet with SRI (jsDelivr; also unpkg/cdnjs). Keep `integrity` + `crossorigin="anonymous"` exactly:

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.css"
  integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="anonymous">
<script src="https://cdn.jsdelivr.net/npm/leaflet@1.9.4/dist/leaflet.js"
  integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin="anonymous"></script>
```

Source: https://leafletjs.com/install.html (accessed 2026-12-25). Vendoring these two files (+ images folder for default icons, or use `divIcon` lighthouse markers to avoid icon-path issues) removes the CDN from CSP and works offline in the PWA — preferred for this project. Container must have explicit height; `leaflet.css` is required or tiles/controls break.

## 3. MapLibre GL JS vs Mapbox GL JS

- **MapLibre GL JS: BSD-3-Clause**, community fork of the last open-source Mapbox GL JS v1.13. “No access token… Tile sources may have their own keys, or none (for example OpenFreeMap).” Official migration guide: https://maplibre.org/maplibre-gl-js/docs/guides/mapbox-migration-guide/ (accessed 2026-12-25).
- **Mapbox GL JS v2.0+ (Dec 2020): proprietary** Mapbox Terms of Service, requires Mapbox account/access token, billed by map loads even with own tiles. **Do not use** for a zero-dollar, no-key, GPL-3 site. Same source as above.
- Current line is **v6** (docs examples pin `maplibre-gl@6.23.1`); v6 ships **ES modules only** (`maplibre-gl.mjs`, no UMD/global script build, no default export) and **requires WebGL2**. Pin an exact version — `@latest` will break on the next major. Sources: https://maplibre.org/maplibre-gl-js/docs/ ; https://maplibre.org/maplibre-gl-js/docs/examples/create-and-style-clusters/ (accessed 2026-12-25).
- Size (secondary measurement of CDN builds, MapLibre 6.x): ~272–290 KB gzipped JS **plus ~145 KB worker**, vs Leaflet ~42 KB. Budget this on iPhone-class/older hardware; lazy-load the map module only on the map view, and keep the list usable before/without it.
- Clustering is built in: GeoJSON source `cluster: true, clusterMaxZoom: 14, clusterRadius: 50`, cluster layer filtered on `point_count`, click → `getClusterExpansionZoom(cluster_id)`. Official example: https://maplibre.org/maplibre-gl-js/docs/examples/create-and-style-clusters/ (accessed 2026-12-25).

## 4. OpenStreetMap data (ODbL) and tile usage policy

Two different things — do not conflate:

1. **Data:** OSM geodata is **ODbL 1.0**. Free for any use including commercial; must attribute OpenStreetMap and make clear data is under ODbL (linking “OpenStreetMap” to https://www.openstreetmap.org/copyright satisfies this); derivative databases distributed publicly must be ODbL share-alike. Requested credit: “© OpenStreetMap contributors” (historical forms “© OpenStreetMap contributors” / “© OpenStreetMap” acceptable). Sources: https://wiki.openstreetmap.org/wiki/Draft_Attribution_Guideline/2021v0.9 ; https://osmfoundation.org/w/index.php?title=Licence/Licence_and_Legal_FAQ&oldid=2133&printable=yes (accessed 2026-12-25).
2. **Tile servers:** “OpenStreetMap data is free for everyone to use. **Our tile servers are not**” — donation/sponsorship funded, limited capacity, **best-effort, no SLA**, access may be blocked without notice if usage degrades service. Official policy: https://operations.osmfoundation.org/policies/tiles/ (accessed 2026-12-25).

**Can a production site use `tile.openstreetmap.org`?** Yes, conditionally — normal interactive human viewing of viewport tiles is permitted use — but it is not a guaranteed production tile service. Requirements from the official policy (accessed 2026-12-25):

- Exact URL `https://tile.openstreetmap.org/{z}/{x}/{y}.png` (HTTPS only; no `{s}` subdomains — other hostnames may be withdrawn).
- Visible licence attribution on the map, not hidden/behind toggles/off-screen.
- Valid `Referer` from web pages (no restrictive `Referrer-Policy`); browsers’ default User-Agent is accepted for websites, apps must send an identifying UA.
- Honour cache headers; cache ≥7 days if headers can’t be read; no `no-cache` headers.
- **No bulk downloading/scraping, no prefetch, no offline-download features** from this host. PWA must not pre-seed OSM tiles.
- Heavy/commercial/donation-seeking services are warned access may be withdrawn at any point.

Verdict for i-CARE: acceptable for a low-traffic interactive map and as Plan B, but a poor primary dependency for a public production redesign when a no-key alternative designed for production use exists (OpenFreeMap). If used: make tile URL a single config constant (policy recommends not hard-coding), add “Report a map issue” link, publish contact email.

## 5. Free basemap alternatives

### CARTO basemaps — now requires an API key (fails no-key requirement)
- As of Sept 2026 CARTO basemaps (Voyager/Positron/Dark Matter, raster `basemaps.cartocdn.com` + vector styles) **require a free API key** (`?key=YOUR_KEY`, requested by email, no account/card). Free tier: **5M tile requests/month non-commercial** (personal/research/teaching/non-profit), 1M commercial; then $500/mo plans. Attribution `© OpenStreetMap contributors, © CARTO` must stay visible; key is per-customer, not shareable across unrelated projects. Raster tiles without a key are no longer served (since 25 Sept 2026 per CARTO docs).
- Sources: https://carto.com/basemaps/ ; https://carto.com/basemaps/apikey/ ; https://carto.com/blog/positron-dark-matter-new-look/ (accessed 2026-12-25).
- Verdict: **excluded by the no-API-key constraint**, despite generous free tier. Old blog posts/snippets showing keyless CARTO URLs are stale — do not copy them.

### OpenFreeMap — recommended hosted basemap
- Public instance: **completely free, no limits on map views/requests stated, no registration, no user database, no API keys, no cookies; commercial use allowed**; donation-funded; project **MIT**, full production setup open source (self-hostable, no open-core). Styles: Liberty, Bright, Positron at `https://tiles.openfreemap.org/styles/<name>`. No geocoding/routing/static-images/raster/satellite by design. Offline downloads capped at 3,000 tiles / 50 MB per download, ≤4 parallel requests, unique UA (mobile/offline context).
- Attribution required; automatic in MapLibre; manual text: “OpenFreeMap © OpenMapTiles Data from OpenStreetMap” (OpenFreeMap part optional).
- No SLA/support guarantee — single-operator risk is real; mitigate with style-URL config constant + SVG/list fallback + documented switch to VersaTiles/Protomaps/self-host.
- Sources: https://openfreemap.org/quick_start/ ; project README via https://raw.githubusercontent.com/tbodt/openfreemap/main/README.md (accessed 2026-12-25). Note: canonical repo is `hyperknot/openfreemap`; verify README at implementation time.

### VersaTiles — credible second hosted option
- Free public tile server `tiles.versatiles.org`, no API key/fees/tracking, MIT/Unlicense stack, Shortbread schema (CC0), attribution only `© OpenStreetMap contributors`; hosted tiles are a demo/best-effort server **without uptime guarantees**, no unapproved CDN/proxy in front, no bulk download. Self-hostable (single Rust binary, planet downloads). Sources: https://versatiles.org/ ; https://docs.versatiles.org/basics/tilesets.html (accessed 2026-12-25).
- Verdict: good fallback style URL to keep in config; OpenFreeMap preferred primary for its explicit unlimited/production positioning and OpenMapTiles schema familiarity.

### Protomaps / PMTiles — best sovereignty path, not zero-effort today
- PMTiles: single-file tile archive read via HTTP Range Requests, no tile server. Licensing layered: **spec CC0/public domain, code BSD-3, basemap design CC0, tilesets ODbL with OSM attribution** (“© OpenStreetMap contributors”). Hosted Protomaps API requires a key (free non-commercial; commercial via GitHub Sponsor) — fails no-key; self-hosting the file does not.
- Hosting reality: needs range-request-capable storage (S3/R2/GitHub Pages ≤1 GB repo). Protomaps recommends Cloudflare R2 (no egress fees) — but R2 requires a payment method on file, which conflicts with this project’s zero-dollar/no-card constraint as given; Cloudflare Pages range support for large `.pmtiles` must be verified before relying on it (do not assume). A US-only extract at moderate maxzoom is far smaller than the ~120 GB planet file, but still needs extract/build/host/update pipeline + glyphs/sprites.
- Sources: https://docs.protomaps.com/pmtiles/ ; https://docs.protomaps.com/pmtiles/cloud-storage ; https://docs.protomaps.com/deploy/cloudflare (accessed 2026-12-25).
- Verdict: **Phase 2 / sovereignty upgrade** if a no-card range-capable host is confirmed; not the launch blocker. Design now so the style/source URL is swappable.

## 6. State polygons — Census, us-atlas, Plotly

- **Census cartographic boundary files**: simplified MAF/TIGER representations designed for small-scale thematic mapping; scales 1:500,000 / 1:5,000,000 / 1:20,000,000 (national all-layers 1:20M ≈2.2 MB shapefile; state layer alone is smaller); shapefile/geodatabase/KML, GeoPackage since 2024. Not for area/perimeter analysis, geocoding, or precise relationships — fine for display polygons. Source: https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.html ; description https://www.census.gov/programs-surveys/geography/technical-documentation/naming-convention/cartographic-boundary-file.html (accessed 2026-12-25).
- **Public domain status**: TIGER/Line products “are not copyrighted… free to use in a product or publication, however **acknowledgement must be given to the U.S. Census Bureau as the source**”; boundaries are for statistical purposes, not legal land descriptions. Source: Census metadata https://meta.geo.census.gov/data/existing/decennial/GEO/GPMB/TIGERline/TIGER2016/state/tl_2016_us_state.shp.iso.xml (accessed 2026-12-25). Keep the acknowledgement line in attribution/Credits and a “boundaries are generalized for display” note.
- **us-atlas (recommended shortcut)**: pre-built TopoJSON redistribution of Census cartographic boundary shapefiles, 2017 edition; package **ISC** (© Michael Bostock), underlying Census data public domain. `states-10m.json` contains `states` + `nation`, quantized/simplified, unprojected (lng/lat — correct for MapLibre/Leaflet); `states-albers-10m.json` is pre-projected for D3/SVG print fallback. CDN: `https://cdn.jsdelivr.net/npm/us-atlas@3/states-10m.json` — but **download once, convert, commit to repo**; do not hotlink at runtime. Source: https://github.com/topojson/us-atlas (accessed 2026-12-25).
- Conversion recipe (build-time only): `topojson-client` (ISC) `feature(topology, topology.objects.states)` → GeoJSON; keep `id` (FIPS) + `properties.name`; optionally simplify further (mapshaper) with shared-border preservation; gzip/brotli via Cloudflare. Record source file, version, date, and SHA-256 in repo data README for provenance.
- **Plotly datasets**: `plotly/datasets` repo is MIT, but it is an examples dataset collection with many “Origin: Unknown” rows; the geo file is counties (`geojson-counties-fips.json`), not a clean states source, and provenance is weaker than Census/us-atlas. **Do not use** for state polygons. Source: https://github.com/plotly/datasets (accessed 2026-12-25).
- Territories/DC: decide explicitly (50 states + DC + PR/territories in us-atlas/Census files). For a USA lighthouse map, include PR and territories if lighthouses exist there; otherwise filter and document. Alaska/Hawaii at true lng/lat will make CONUS small — either fit CONUS bounds by default with AK/HI reachable by pan/zoom, or use Albers-inset SVG only for print fallback. Do not silently drop states.

## 7. Marker clustering plugins

| Option | License | Notes |
|---|---|---|
| MapLibre built-in GeoJSON clustering (Supercluster algorithm in worker) | BSD-3 (MapLibre) / ISC (Supercluster) | **Recommended with MapLibre.** No extra dep. Cluster layers are canvas-drawn — name clusters in the synced list/status text, not only visually. |
| Leaflet.markercluster | **MIT** (`MIT-LICENCE.txt`) | Recommended with Leaflet Plan B. Animated clustering, hundreds of thousands of markers; supports Leaflet 1.9 (and 2.0 per current README). DOM cluster icons can be given accessible names. Source: https://github.com/Leaflet/Leaflet.markercluster (accessed 2026-12-25). |
| Supercluster (standalone, Mapbox) | **ISC** | Use only if custom clustering logic is needed outside MapLibre/Leaflet; otherwise redundant. |
| @maplibre/maplibre-gl-leaflet (OpenFreeMap vector tiles inside Leaflet) | ISC | Hybrid: Leaflet DOM markers + MapLibre WebGL basemap. Two renderers, sync/printing complexity — only if Leaflet UX is required with vector basemap. |

Cluster UX rules either way: cluster click zooms to expansion level (not a dead end), count is text (not colour alone), `clusterMaxZoom` low enough that individual lighthouses appear before street zoom (e.g. 12–14), and the list always shows unclustered truth with result count announced (`aria-live`).

## 8. WCAG 2.2 map accessibility practices

Standard: https://www.w3.org/TR/wcag/ (WCAG 2.2, accessed 2026-12-25). Map-specific application:

- **1.1.1 Non-text Content / 1.3.1 Info & Relationships:** a map is complex non-text content. Provide a **structured equivalent serving the same purpose**: searchable/sortable list or table of lighthouses (name, state, location, status/link) + state filter. Short map label (`role="region"`, `aria-label="Map of lighthouses in the United States"`) + instructions via `aria-describedby`; do not try to alt-text every tile/marker.
- **1.4.1 Use of Color:** state fill / marker status never colour-alone — add labels, patterns/icons, text status.
- **1.4.3 / 1.4.11 Contrast:** text 4.5:1, UI components/focus/marker outlines 3:1 against basemap (halo/outline on lighthouse icons; test over Positron and Liberty).
- **1.4.10 Reflow:** maps are an excepted 2D layout, but the list/controls must reflow at 320 CSS px / 375 px phone width without horizontal scroll; map height must not trap the page.
- **2.1.1 Keyboard / 2.1.4 Character Key Shortcuts:** pan (arrows), zoom (+/− and buttons), reset view, and marker/state selection operable by keyboard; single-key shortcuts only while map has focus. Leaflet ships keyboard pan + focusable markers (`keyboard: true`, marker `title`/`alt`); MapLibre canvas markers do not — hence list equivalence + focusable controls. Never `role="application"` on the map container.
- **2.4.3 / 2.4.7 / 2.4.11 Focus:** logical tab order (controls → map → list, or list first), visible `:focus-visible` outline not obscured by attribution/popups (2.4.11 AA new in 2.2), popup focus moves in on open and returns to marker/list item on close, Esc closes popup.
- **2.5.7 Dragging Movements (AA, new in 2.2):** dragging to pan must have a single-pointer alternative — zoom +/- buttons, directional pan buttons or state/lighthouse select that moves the map.
- **2.5.8 Target Size Minimum (AA, new in 2.2):** controls/markers/clusters ≥24×24 CSS px (aim 44×44 for primary touch targets, SC 2.5.5 AAA); cluster icons and zoom buttons sized accordingly.
- **3.2.6 Consistent Help / 3.3.7 Redundant Entry (new in 2.2):** keep help/contact and filter behaviour consistent; don’t make users re-enter state/search.
- **4.1.2 Name, Role, Value / 4.1.3 Status Messages:** every control/marker/cluster has an accessible name (“12 lighthouses near Maine, activate to zoom” in list/status), selected state via `aria-pressed`/`aria-current`, result counts and map moves announced politely (`aria-live="polite"`), not on every pan frame.
- **Motion/zoom:** honour `prefers-reduced-motion` (no `flyTo` animation, instant `jumpTo`), disable scroll-wheel zoom trapping page scroll on touch/small screens or require cooperative gestures with a visible hint, attribution links keyboard-reachable and legible.

## 9. Print CSS / PDF generation

**Primary: `window.print()` + print stylesheet ($0, no library).**
- Browser print engine follows CSS best, text stays selectable/searchable, table headers repeat. User chooses “Save as PDF”; script cannot capture the file, filename, or headers/footers — acceptable for a public “Print / Save as PDF” button.
- Print stylesheet essentials: `@page { size: letter; margin: 0.6in; }`, `@media print { nav, .map-controls, button { display:none } … }`, `break-inside: avoid` on lighthouse cards/rows, `thead { display: table-header-group }`, expand list/table fully (print the data, not only the viewport), show attribution + source URL + date in footer, force light background (`print-color-adjust: exact` only where colour is meaningful).
- Map in print: Leaflet raster tiles print as loaded images (ensure tiles for the print view are loaded; attribution visible). MapLibre WebGL canvas may print blank unless `preserveDrawingBuffer: true` (performance cost) or you capture `map.getCanvas().toDataURL()` after the `idle`/`render` event into an `<img>` shown only in print. Safer: print the **static SVG state-polygon map + list**, with a note that the interactive map is online. Test in Chrome + Safari iOS print preview.

**Optional: jsPDF (MIT) — only for one-click named PDF download.**
- jsPDF is MIT-licensed client-side PDF generation: https://github.com/parallax/jsPDF (accessed 2026-12-25). Drawing API places text by coordinates (selectable text, manual layout); `doc.html()` needs **html2canvas** as well and reconstructs DOM approximately (CSS fidelity, page-break and cross-origin image limits; ignores some print CSS like `break-inside`).
- Size: ~300 KB+ bundle with plugins (secondary comparison figure); plus html2canvas if using HTML mode. **Lazy-load on button click only**, never in the main bundle; pin version + SRI if CDN, or vendor with MIT notice.
- Verdict: do not add jsPDF for launch. Add later only if users need a direct `.pdf` file (e.g. a one-page lighthouse sheet generated from data with the drawing API, embedding the SVG/PNG map snapshot + attribution).

## 10. PWA (static, Cloudflare Pages)

- Installability (Chromium): HTTPS (Pages provides it), linked manifest with `name`/`short_name`, **192px + 512px icons** (include maskable), `start_url`, `display: standalone` (or fullscreen/minimal-ui), `prefer_related_applications` absent/false; user engagement (tap + ~30s) before install prompt. A service worker is **no longer required for installability** in current Chrome/MDN guidance, but is required for offline behaviour — ship one anyway. Sources summarising web.dev/MDN criteria (accessed 2026-12-25): https://web.dev/articles/install-criteria via search result https://darkcorepwa.com/blog/pwa-install-prompt-not-showing/ — verify against web.dev/MDN at implementation.
- iOS Safari: add `apple-touch-icon` (180px), `apple-mobile-web-app-capable`/theme-color meta; install is via Share → Add to Home Screen (no `beforeinstallprompt`).
- Service worker strategy: precache app shell, CSS/JS (vendored MapLibre/Leaflet), state GeoJSON, lighthouse GeoJSON, SVG fallback, icons, offline page — versioned cache, clean old caches on activate. Runtime-cache basemap style/tiles **stale-while-revalidate with entry/age cap** for viewed areas only; **never bulk-prefetch** OSMF tiles (prohibited) and stay within OpenFreeMap offline limits (3,000 tiles/50 MB) — in practice, cache-on-view only. Attribution must remain visible offline; cached tiles do not remove ODbL attribution duty.
- Update UX: `skipWaiting` only with user-visible “update available — reload” prompt for data-bearing pages, so lighthouse data doesn’t change mid-session silently. Test install + offline (airplane mode: list, polygons, search work; basemap may be blank with honest message + SVG fallback).

---

## 11. Risks / open checks before implementation

1. **OpenFreeMap no-SLA / single operator** — config-constant style URL, fallback SVG/list, documented VersaTiles switch; consider donation link in Credits (not required).
2. **MapLibre v6 ESM + worker vendoring** — verify exact pinned version files (`maplibre-gl.mjs`, CSS, worker) and `setWorkerUrl()` under the CSP above on iPhone Safari + desktop Chrome/Firefox; measure real load on target phone before committing (Plan B Leaflet if too heavy).
3. **CARTO/OSM stale snippets** — grep repo/designs for keyless `basemaps.cartocdn.com` and `{s}.tile.openstreetmap.org` URLs; both are broken/non-compliant patterns now.
4. **Data provenance** — lighthouse dataset source/license must be recorded separately; if any coordinates/descriptions are OSM-derived, ODbL attribution/share-alike analysis applies to that dataset. Census acknowledgement + generalized-boundary note included.
5. **Print proof** — Chrome + iOS Safari print-to-PDF of map page (attribution, list completeness, no blank canvas) is a launch gate, not an afterthought.
6. Re-verify all provider terms at launch; this note is dated 2026-12-25 and tile terms have changed within the last quarter (CARTO).

## Sources (all accessed 2026-12-25)

- Leaflet install/SRI/versions: https://leafletjs.com/install.html
- Leaflet license field: https://github.com/Leaflet/Leaflet/blob/v1.9.1/package.json
- MapLibre migration/license/no-token: https://maplibre.org/maplibre-gl-js/docs/guides/mapbox-migration-guide/
- MapLibre docs/CSP/worker/v6 ESM: https://maplibre.org/maplibre-gl-js/docs/
- MapLibre clustering example: https://maplibre.org/maplibre-gl-js/docs/examples/create-and-style-clusters/
- OSMF tile usage policy: https://operations.osmfoundation.org/policies/tiles/
- OSM attribution guideline: https://wiki.openstreetmap.org/wiki/Draft_Attribution_Guideline/2021v0.9
- OSM licence FAQ: https://osmfoundation.org/w/index.php?title=Licence/Licence_and_Legal_FAQ&oldid=2133&printable=yes
- CARTO basemaps/key/pricing: https://carto.com/basemaps/ · https://carto.com/basemaps/apikey/ · https://carto.com/blog/positron-dark-matter-new-look/
- OpenFreeMap quick start: https://openfreemap.org/quick_start/
- VersaTiles: https://versatiles.org/ · https://docs.versatiles.org/basics/tilesets.html
- Protomaps PMTiles: https://docs.protomaps.com/pmtiles/ · https://docs.protomaps.com/pmtiles/cloud-storage · https://docs.protomaps.com/deploy/cloudflare
- Census cartographic boundary files: https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.html
- Census boundary description: https://www.census.gov/programs-surveys/geography/technical-documentation/naming-convention/cartographic-boundary-file.html
- Census TIGER not-copyrighted/acknowledgement metadata: https://meta.geo.census.gov/data/existing/decennial/GEO/GPMB/TIGERline/TIGER2016/state/tl_2016_us_state.shp.iso.xml
- us-atlas: https://github.com/topojson/us-atlas
- Plotly datasets: https://github.com/plotly/datasets
- Leaflet.markercluster: https://github.com/Leaflet/Leaflet.markercluster
- WCAG 2.2: https://www.w3.org/TR/wcag/
- jsPDF: https://github.com/parallax/jsPDF
- GNU license list (GPL compatibility): https://www.gnu.org/licenses/license-list.html

## Implementation decision (2026-12-25)
Shipped Leaflet 1.9.4 (BSD-2, jsDelivr + SRI) + OpenStreetMap raster tiles
(ODbL attribution visible; interactive viewport use only, no bulk prefetch)
+ committed Census cartographic state boundaries GeoJSON
(`site/data/us-states.geojson`, public domain via us-atlas ISC).
MapLibre/OpenFreeMap and Protomaps remain documented upgrade paths.
Print/PDF uses `window.print()` + print stylesheet (no jsPDF weight).
CSP amended only for jsDelivr script/style, OSM tile images, and the
song's source origin for the corner player until the MP3 is self-hosted.
Accessible equivalent: searchable state table + state selector + filters.
