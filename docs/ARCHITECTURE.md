# Architecture — observed state and target

## Observed Phase 1 architecture

Static GitHub Pages site, no build step, root HTML routes. `index.html`, `discover.html`, `find-help.html`, `explore-map.html`, `before-you-call.html`, `before-you-travel.html`, `learn.html`, and folder-based learning/legal/support pages provide entry points. `assets/styles.css` holds global visual styles; `assets/*.js` are classic browser scripts with globals.

`assets/resources.js` and regional modules define early editions. `assets/expanded-editions.js` and generated `assets/city-resources.js` provide additional editions; `review-sheets/locations.json` is the **106-edition manifest**. `review-sheets/*-review.csv` maintain human source review, and `scripts/import-city-review-sheets.js` is the authorized generated-edition importer. Do not edit generated `city-resources.js` in isolation. `assets/area.js` manages guide and country chooser; `assets/guide.js` manages directory search/filters, `assets/urgent.js` is deterministic urgent-language routing, and `assets/discovery*.js` governs US ZIP-based universal discovery.

`assets/explore-map.js` drives country and state/Georgia/London maps, with geometry in `assets/maps/*.js`. Details: `assets/maps/*-SOURCE.md`. Map scripts have both initial geometry and conditional geometry loading. The tested route model uses query parameters and browser history. `assets/handout.js`, `assets/sheet-pdf.js`, `assets/vendor/qr.js` and bundled pdf-lib/font components implement selected handouts/PDF. `assets/calm.js`, `assets/i18n.js`, and global CSS provide existing Calm View and English/Spanish controls.

**Important separation:** `location-plan.json`, `research-ledger.json`, `source-registry.json`, `research-checklist.csv`, and `review-sheets/pending/` form an additional **41-location research workflow**, marked `source_checked_local_review_pending`; they are not an extra 41 publishable guides. See `DATA_DICTIONARY.md`.

## Architectural problems (confirmed or inspection-derived)

1. Heavy classic-script/global coupling: homepage loads about **3.3 MiB raw JS** (indicative local gzip estimate ~402 KiB; not a network measurement), including ~2.09 MiB `city-resources.js`. Map page also loads all guide data even for world-only view. Separate coverage index is preferable.
2. Source ZIP had `CNAME` at root and inside `assets`, root-relative links, a public sitemap/robots policy, and production-domain canonical metadata incompatible with an independent project-subpath demo. Phase 1 includes reversible demo-specific normalization.
3. Extra HTML copies inside `assets/` and `find-help/` existed with broken asset paths, increasing route maintenance complexity; they have been repaired **where direct references could be mapped unambiguously**, but are not established as supported entry points.
4. Research artifacts, generated runtime JS, and reviewer worksheets coexist; accidental regeneration/editing could silently change stable IDs or sources.
5. Workflow in source archive was `github/workflows/resource-audit.yml` (not GitHub’s `.github/workflows`); a network-free demo CI workflow now lives at `.github/workflows/phase1-ci.yml`. The original scheduled source audit is preserved under `reference/production-metadata/` but disabled for demo.
6. Geography layer mixes national/territorial/state/county-specific logic; international expansion needs a stable region data contract.

## Proposed target — static-first

```text
content/          # authored educational pages and plain-language strings
geo/              # country index, administrative hierarchy, aliases, coverage crosswalks
geo/boundaries/   # licensed, versioned simplified SVG geometry by region
data/guides/      # canonical edition metadata and per-guide resources
src/components/   # shared accessible header, map, details panel, resource card, handout
src/search/       # deterministic tokenization, synonyms, safe urgent intents
src/styles/       # brand tokens, contrast variants, density, typography, print
scripts/          # importer, safe build, ID/URL/data validation, link tests
public/           # generated static HTML/JSON/JS/CSS for GitHub Pages
```

This is a proposal, **not** the current tree; Phase 2 may use a simpler equivalent. A small build-time generation step is acceptable if its output is deterministic and can be deployed without a server. Do not adopt a large SPA/framework unless a measured necessity justifies complexity.

## Proposed data contracts

- `Place`: `{id, countryCode, adminLevel, localName, aliases[], parentId, stableAuthorityId?, postalCodeType?, geometryKey?}`; IDs stable, diacritics preserved.
- `Coverage`: `{placeId, guideIds[], coverageKind, status, provenance?, reviewedAt?}`; reviewed guide presence **not** service eligibility.
- `Guide`: `{id, title, locationIds[], reviewedOn, categories[], resourceBundleUrl, published, sourcePolicy}`.
- `Resource`: `{id, name, categories[], summary, scope, officialUrl?, phone?, nextStep?, limitations?, sourceRefs[], sourceCheckedOn?}`.
- Postal association: `{code, postalSystem, placeIds[], source, checkedOn, confidence, caveats}`. Distinguish USPS ZIP from Census ZCTA; preserve multiple jurisdiction associations.
- Geometry: compressed/simplified independent assets, attribution/license/version mandatory. No runtime requirement to load all polygons or resource bundles.

## Routing and path contract

Legacy links that must continue working: `find-help.html?area=<id>`, `discover.html?zip=<5digits>` where currently supported, `explore-map.html?country=US&state=GA&county=<GEOID>`, country and region map routes, city shortcuts, learning/legal/support routes. Inspect actual query names before changing any (the above represent observed/current contract candidates, not a claim every combination is valid). Use relative URLs generated from a configurable `basePath`. Never concatenate leading `/` for project-site links. Preserve `history.pushState` + `popstate`, direct refresh, and safe 404 recovery. Explicit public share links should not include sensitive situation descriptions.

## Migration stages / rollback

1. Freeze/record the Phase 1 201-file hash baseline and run both existing validator families.
2. Introduce stable metadata/coverage index **in parallel**, without altering the published registry; compare all guide IDs, categories, row counts, and links.
3. Replace loading for one noncritical page, then the world map, then regional maps, with request/failure and keyboard tests before broader rollout.
4. Build shared reusable components behind route-level parity tests, with old HTML preserved until URLs are proven equivalent.
5. Only then remove duplicate files; retain a redirect manifest, change log, provenance and rollback point.
6. Production cutover is a separate authorized step after user acceptance; never deploy demo `robots.txt`, noindex, demo banner, or absence of production `CNAME` into production accidentally.

Static publishing: commit repository content to a separate new repository; configure Pages branch/root. Demo is publicly accessible even if `noindex` is present. Use a repository URL such as `https://<account>.github.io/<demo-repo>/` without assuming the account or repo name in code. No current external source availability or real browser performance was proven by Phase 1 baseline validators.

## Phase 2 implemented architecture (supersedes proposed tree where different)

See `PHASE2_ADR.md` for decision alternatives, contract and rollback. Keep root static layout and the existing JS lifecycle. Home and map now use `assets/coverage-index.js`; finder alone among these primary routes uses the ordered complete data scripts. Discovery remains self-contained with `discovery-data.js`. Data build is `node scripts/phase2-data.cjs --generate`; validation is the same command without arguments. `reference/place-catalog.json` is for engineering, not a runtime payload. `baseline/record-integrity.json` complements the Phase 1 byte digest. No build step on GitHub Pages, no new mandatory dependency. Existing regional geometry still lazy loads on demand. Legacy duplicates retained pending a tested redirect manifest. Details and measured bytes: `PHASE2_TEST_RESULTS.md`.

## Phase 3 implemented navigation layer

See `PHASE3_ADR.md`. Static navigation is maintained by `scripts/phase3-nav.py`; `assets/phase3.css` is the shared extension. `phase3-home.js` uses `coverage-index.js`, original world geometry and generated `phase3-region-search.js`. `phase3-map-ui.js` centralizes selection, action and preview behavior for home/world/state/county shapes; `explore-map.js` retains original route and lazy boundary contracts, including London/Caribbean. `phase3-postal.js` is an existing guide-suggestion projection. `404.html` is standalone and computes recovery destinations at runtime for project sites. Directory resource loading and handout implementation remain intact. No new framework, dependencies or full-registry import on home/map.

## Phase 4 display architecture

`assets/phase4-preferences.js` applies allow-listed local display state early, controls native disclosure, system media queries, scoped reset and Calm event. `assets/phase4.css` provides screen appearance/reflow with shared existing tokens/Calm palette. `scripts/phase4-template.py` generates/checks markup for 24 styled pages, including inline root 404 without external path dependency. No runtime fetching; home/map stay metadata-only. Handout review shortcuts reuse original preview/QR and storage, restoring origin focus. Legacy redirect-only pages unchanged. See PHASE4_ADR.md and PHASE4_TEST_RESULTS.md.

## Phase 5 discovery boundary

`guide.js` consumes the existing selected guide and handout API, `phase5-vocabulary.js` supplies presentation-only intent aliases, `phase5.css` uses Phase 4 semantic tokens, `phase5-prep.js` copies only public static text by explicit action. Urgent classifier and routing are unchanged. OR topic filters, list layout, expansion and query exist only in the current document; public legacy `?need=` is read, removed on explicit new filter/search. No new records or route contracts. Complete registry remains on finder for handouts; home/map stay lightweight. See `PHASE5_ADR.md`.

## Phase 6

Keep full directory registry for original cross-guide selection/urgent contract; home/map remain metadata-only. Direct PDF uses local PDFLib/font template only on demand, independent parallel promises and script-relative asset resolution; revision guards and object URL cleanup; native print alternative and local nonpersisted large print. QR local and optional preview fallback. `phase6-privacy.js` only clears two existing location keys on deliberate click. See PHASE6_ADR.md. No new runtime framework or network service.

## Phase 7

Static canonical finder alias generator avoids runtime redirects/fetches and drift. Existing `guide.js` requires urgency classifier before enabling situation matching. Topic browsing, public route semantics, full registry dependency on finder and optional PDF loading retained. No backend, new data or storage. See PHASE7_ADR for rollback and open release gate.

## Phase 8A.1 presentation-only layer

`assets/phase8a.css` is loaded last on the 23 regular styled pages and embedded in standalone 404. `scripts/phase4-template.py` generates the static header quick controls and the menu's accessibility disclosure; `scripts/phase3-nav.py` preserves the generated settings block and shared navigation. Canonical finder copies are generated by `scripts/phase7-legacy.py --write`. The existing preference controller owns the new icon cycle and current/next labels; Calm still uses its own original key/event and overrides effective color only while active. The appearance preference is never overwritten by Calm. CSS remains screen-scoped except hiding new non-print controls; no map engine changes. Menu is an in-flow disclosure, not a modal, to preserve reading order and reflow. Root 404 uses its established standalone path-aware recovery and native accessibility disclosure, not a guessed asset path. Existing language availability is preserved, not extended to untranslated pages. See Phase 8A.1 results.

## Phase 8A.2 map and disclosure boundary

`assets/phase3-map-ui.js` now navigates only on repeated pointer activation of its current selection, or via the original explicit action. `assets/explore-map.js` resolves the county action from the immutable four-county guide association (one guide → direct route, otherwise county URL), retains all geographic hrefs and list equivalents, and implements the equivalent London selection. `assets/phase8a2.css` is a screen-only compact layout layer loaded after Phase 8A.1 on the four primary pages and two canonical finder aliases. `assets/phase8a2-finder.js` opens the native Dawn disclosure on the old `#guide` deep link or reset; it does not read or persist situation text. The existing location and explanation disclosures are native details/summary. Template and asset validators explicitly account for the two additional finder startup assets. No map geometry, data, preferences keys, classifier, PDF engine or infrastructure changes.

## Phase 8B presentation boundary

`phase8b.css` is a screen-only final layer using existing semantic tokens, included by the display template and inlined for root 404. `phase8b-home.js` reveals existing home anchor destinations inside native disclosures; no new data dependencies, storage, network or history replacement. Home still uses metadata-only coverage, map and picker. `phase7-legacy.py` maintains canonical finder alias parity. No map, search, emergency, print or resource data refactor.

## Phase 8C portability and education

`assets/phase8c-share.js` is an optional finder module loaded before `guide.js` and attaches controls to sourced records only. Stable link contract uses existing area and resource IDs, script-relative root, and a resource hash; rendering resets filters only if a valid linked resource is absent from current cards. Existing `SSFHandout` selection remains independent. Single-card print preview lives outside the directory DOM and reuses `buildSheetPDF` and the local QR/font/PDF assets on explicit activation. Object URLs are revoked on preview close or pagehide; no new storage. `phase8c.css` owns stacking and new UI; `phase8c-safety.js` owns the new sensitive-page Quick Exit, not privacy guarantees. Two new static Learn pages require no JS for content and link to specialist sources. Existing demo guards remain active; user-supplied CNAME is preserved and conflicts with demo-only checks. See PHASE8C_TEST_RESULTS.md.

## Phase 8D — offline expansion boundary

`expansion/README.md` defines three UTF-8 CSV sheets and explicit publication gate. `scripts/expansion.py` extracts immutable runtime content via `scripts/phase8d-export.cjs`, groups exact payloads and preserves legacy placement IDs, date provenance and ordering, stages approved research with explicit source and county-scope evidence, and emits candidate data and per-county shards outside the site. No public runtime dependency on staging. New optional email and evidence links/dates are propagated by `guide.js`, `phase8c-share.js` and `handout.js`. See `docs/PHASE8D_EXPANSION_READINESS.md` for future baseline extension and lazy loading requirements.

## Phase 8E additive geography
The state county metadata lives in `assets/county-index.js`; the generalized map engine loads `assets/maps/counties/{STATE}.js` only on the relevant state view. Legacy GA remains separate and immutable. A missing geometry file is not lack of service coverage. Official-source generation and candidate patching are offline operations outside the repo. See `PHASE8E_COUNTY_MAPS.md`.

## Phase 8F.1 — offline distributed research
External discovery archives, source provenance, normalized candidates, duplicate heuristics, geographic claims, claim-level verification and adjudication are processed outside the website by `scripts/research_ingest.py`. Existing Phase 8D staging schemas and immutable legacy registry are reused. No public routes, runtime dependencies or source data change. See `PHASE8F1_RESEARCH_OPERATIONS.md`.

## Phase 8F.2
Integrated research workspace and explicit development/production artifacts; see `PHASE8F2_OPERATIONS.md` and `PHASE8F2_TEST_RESULTS.md`. Existing safety and protected data unchanged; no deployment authorized.
