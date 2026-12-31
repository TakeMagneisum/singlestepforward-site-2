# Change log

## 2026-11-24 — Phase 1 demonstration baseline

**Implemented (demo copy only):**

- Audited 401 original ZIP entries and documented observed directory, features, data, map routes, storage behavior, review provenance, performance estimates, and migration risks.
- Added root `AGENTS.md` and 12 permanent engineering/specification documents in `docs/`.
- Added `baseline/data-integrity.json`, with byte size + SHA-256 for **201** protected source-data, geographic and brand asset files; `scripts/phase1-data-baseline.py` verifies unchanged files, including additions and removals.
- Added `scripts/validate-demo-links.py` to check local HTML asset/link resolution and project-path-safe navigation. Added `scripts/prepare-demo-html.py` to make independently reproducible demo HTML normalization.
- Converted root-relative internal HTML links to project-path-safe relative links; repaired unambiguous broken relative references in copied legacy HTML pages.
- Added `noindex,nofollow,noarchive` to all 66 HTML files, demo notice to applicable primary pages, and `assets/demo.css`; removed production canonical/OG URL metadata from HTML pages where present.
- Removed active root and `assets/` CNAME; kept exact values as inactive text in `reference/production-metadata/`. Switched demo `robots.txt` to `Disallow: /`; archived original production `sitemap.xml` under `reference/production-metadata/`.
- Moved incorrectly located source workflow to `reference/production-metadata/resource-audit.yml` instead of enabling scheduled live HTTP audits on the demonstration repository. Added `.github/workflows/phase1-ci.yml` for offline push/PR/manual validation.
- No resource content or source-review/brand image was changed.

**Validated (local):** existing data, geo-map, 41-guide ledger, offline source audit and deterministic importer passed; new 201-file digest verification and demo HTML static link checker passed. Regenerated importer output matched original byte-for-byte. **Not yet verified/accepted:** hosted GitHub Pages subpath, independent browser/AT/mobile navigation, contrast, iOS print, real-provider availability.

**Known defects/technical debt:** globally loaded resource bundles; legacy duplicate HTML editions; original production README count 105 versus 106 in actual manifest; source audit 1 stale result; source workflow mislocated; sensitivity of persisted selected-guide history; WCAG and mobile print not yet independently checked. Source `github/gitkeep.txt` is a historical placeholder; the active demo workflow is in `.github/workflows/`.

**Change control:** Every future feature change must update this log with what was modified, tests actually run, affected public routes, data approvals, and rollback. Never “fix” a red data-integrity test by regenerating its baseline automatically.

**Follow-up QA:** The original validator depended on root `sitemap.xml` and production canonical URLs; its demo branch now validates preserved archived sitemap coverage and requires demo noindex instead. Local HTTP responses were 200 for six tested project-subpath URLs; Chromium headless DOM test timed out, with no browser acceptance claimed. Full log: `docs/TEST_RESULTS.md`.

## 2026-11-24 — Phase 2 metadata-first demo foundation

- Introduced deterministic metadata-only `assets/coverage-index.js` (106 guides, 5 country/territory groups, 35 registry region groups); home/map no longer load seven complete resource scripts. Directory stays on canonical full registry. Existing query/history logic retained.
- Generated static fallback list of all 106 exact guide links; hide map filters until data available, explicit failure status, homepage alternative link. Retained legacy copies and paths; fixed direct `404.html` home links; cache-busted changed shared assets.
- Added semantic tokens and inactive alternate palette candidates to global CSS; base/focus/critical and map surfaces/fills consume tokens without rebranding. No user-facing theme toggles.
- Added `scripts/phase2-data.cjs`, immutable `baseline/record-integrity.json`, generated `reference/place-catalog.json`, all-guide picker simulator, optional local Chromium and HTTP smoke scripts. Extended CI and adapted original validator to enforce metadata loading instead of requiring the old heavy scripts.
- Preserved all protected data and brand assets byte-for-byte; no content updates, new postal geography, live source checks or production changes. Original offline audit reports kept unchanged; current rerun recorded separately. See `PHASE2_TEST_RESULTS.md` and `PHASE2_ADR.md`. Browser policy blocked access; native/device/AT/hosted validation remains open. Rollback via original Phase 1 ZIP, never by overwriting baselines.

## 2026-11-24 — Phase 3 navigation and geography demo

Implemented static shared navigation on 18 primary pages, prominent home world map, lightweight place-name search, reusable selection/continue panels, map focus/pointer previews and zoom/reset, explicit zero-coverage/failure copy, Georgia county guide-level ZIP suggestions, neutral unknown-jurisdiction emergency guidance, safe invalid-guide load state, standalone project-subpath 404 and privacy-minimized correction links. Added deterministic navigation/postal/region projection checks, interaction simulations, custom-error HTTP simulation and CI gates. No original resource, geographic source, review dates or protected brand data changed. No legacy routes removed. No new appearance preference modes, card redesign, or Florida expansion. See Phase 3 ADR/test results for tradeoffs, exact measurements and unverified gates.

## 2026-11-24 — Phase 4 display preferences and mobile reflow

- Functional system/light/dark and native accessibility disclosure with six validated local preference enums and isolated reset. Existing Calm View keeps dark/motion/decorative suppression, language and selected guide/handout storage unchanged. Controls generated on 24 styled routes, 404 self-contained. No backend, account, tracking or external component fetch.
- Reused existing dark palette in screen-only CSS, strengthened focus/contrast/forced colors, typography/spacing/density, wrapping, non-sticky header, mobile grids, unbounded state/county lists, selected-card review and inline print tray. Added Spanish settings and key dynamic map messages; remaining translation partial. Preserve print/QR and existing guide safety scope.
- Added deterministic preferences, handout, contrast and template checks; updated old map simulator to scope options to actual country selector, CI and cache tokens. 24 final commands passed; both immutable baseline snapshots byte-identical. Offline audit scratch: one preexisting stale item; Omaha gap remains. Real-browser policy blocked initial/final attempts; no device/AT/native print/hosted/human acceptance. No production changes. Rollback: supplied Phase 3 ZIP, do not rewrite baselines. See PHASE4_ADR.md and PHASE4_TEST_RESULTS.md.

## 2026-11-24 — Phase 5 resource cards, discovery and preparation

- Native resource detail disclosure, list layout, visible source/area/category/purpose/next/contact/urgent/guide-date and handout actions; supplementary links only collapsed. Original records retained. Added OR topic filters, removal and clear recovery, counts, deterministic vocabulary and full positive-score results; urgent classifier/routing unchanged, unknown guide neutral. Read legacy need links; no new sensitive URL/history/storage state. Disabled native form submission and removed field name on all three finder routes. No new record routes or data.
- Integrated public prep questions and static copy scripts on call/travel/handout preview; clipboard failure fallback, no auto transmission. Added localized controls, token-based card CSS and new tests/CI. Kept legacy paths, original PDF/QR engines, Phase 4 preference and handout keys. 30 final offline commands pass, browser policy still blocks real verification. See Phase 5 ADR/results for exact evidence, limitations and rollback.

## 2026-11-24 — Phase 6 (demo only)

- Hardened already-lazy direct PDF dependencies (script-relative root/nested paths, parallel independent retry, timeout/global checks, stale-revision guard, Blob URL cleanup on pagehide/change/repeat). Corrected nested credit image and dynamic legacy map link.
- Added large print, source type/urgency and scope/caveats, black-on-white native print rules, long public URL/annotation and diacritic handling; native printing instructions and QR text fallback. Preserve optional original credit and no auto-send.
- Kept cross-guide ordered pair/session model; restore from current session on BFCache, retain in-memory fallback; clear independent. Added privacy-page location-only clear, no-referrer on editable pages, prevented suggestion GET fallback and show reviewable note. No new data storage keys or resource data edits.
- Updated cache tokens and existing validator expected versions without weakening checks; added actual PDF bytes/annotation tests, optional render/QR decoding, controller, privacy, handout and subpath tests. Initial incremental cache mismatch corrected. Browser blocked; feature freeze pending Phase 7 independent QA.

## Phase 7 — independent QA, feature freeze

- Corrected legacy finder parity at both existing URLs, without redirects or data changes; full canonical picker, scripts, handout, neutral/US-scoped emergency copy and static fallback. 318 exact HTTP query responses plus asset checks.
- Missing urgent classifier no longer silently downgrades situation search to ordinary matching; disable form and quick examples, keep browse available. Active urgent guidance restored in directory print CSS. Share clipboard failure now accurately reported; helper cleaned up. Clarified browser/device retention caveat.
- 43 regression checks pass; independent 11-phrase release probe reports five discrepancies (exit 2), immutable classifier and routing targets unchanged. Real browser blocked; no release acceptance. Actual PDF fixture/render/QR evidence repeated. Added QA matrix, human protocol, CI, ADR and rollback. No deployment, provider refresh or expansion.

## 2026-11-28 — Phase 8A.1 compact interface (development candidate)

- Shared static single-row-when-space-permits header on 23 styled pages, plus standalone recovery header on root 404. Dawn artwork/link jumps to `#guide`; finder aliases preserve their current area/query with local fragment links. Existing Calm button stays independent; three-state appearance icon cycles System → Dark → Light → System using the original key, with current/next accessible labels. Menu disclosure contains navigation, language where previously supported, and all five remaining preference selectors with isolated reset. No-JS navigation remains visible.
- Focus-only skip links, focusable main/guide targets, screen-only spacing/heading/card refinements and compact default layout. Emergency text and links retained. Root 404 embeds unchanged Dawn artwork; historic unstyled redirect pages untouched. No map engine, data, privacy, print/PDF or production infrastructure change.
- Phase 7 regression suite passes; new header static/source parity checks and actual PDF rendering/QR checks pass. Chromium navigation blocked by administrator; independent urgent gate remains failed (5 discrepancies). Not release-approved. See `PHASE8A1_TEST_RESULTS.md` and raw `qa/phase8a1-*` logs. Roll back to supplied ZIP, not regenerated integrity baselines.

## 2026-11-28 — Phase 8A.2 map-first, browse-first development candidate

Implemented map-first DOM order on Explore by Map and moved the home map ahead of the large location picker; compact breadcrumbs, region list disclosures, explicit action and repeated pointer selection. Sole county-guide action routes directly to the guide; county URLs and direct text-list alternatives remain. Existing geometry and coverage data untouched. Finder collapses Dawn, guide picker and explanatory text, opens Dawn via existing deep links, keeps emergency cards visible side by side when space permits and compacts topic controls and headings. Discovery hero no longer reserves 500px; optional explanation expandable and US scope visible. Added Phase 8A.2 CSS, finder disclosure controller, Spanish labels and tests. Old cache/asset/template checks adjusted only for intended assets; Phase 7 regression, immutable data, HTTP and PDF checks pass; separate urgent and real browser gates remain open. Rollback: restore supplied Phase 8A.1 ZIP, never regenerate baselines. See `docs/PHASE8A2_TEST_RESULTS.md`.

## Phase 8B — professional utility presentation (2026-11-28)

- Reorganized canonical home around one ZIP form, three task entries, eight topic links and optional explanatory sections; all example descriptions retained. Native independent map and guide picker disclosures, fragment reveal script, existing route and safety behavior preserved.
- Added shared screen-only Phase 8B typography/spacing/button/card layer; responsive category grid and more comfortable finder, discovery, map, header and learning-page rhythm. Extended Spanish UI labels. Regenerated styled templates and canonical finder aliases.
- Added strict home structural and fragment simulation checks; registered exact versioned assets and the new finder asset count. No data, classifier, geometry, PDF engine, baseline or production changes.
- Full offline regression passed; PDF software render and QR decode passed. Browser/AT, native print, human acceptance and independent urgent-language release gate remain open. See PHASE8B_TEST_RESULTS.md.

## Phase 8C — resource portability and helping others (2026-11-29)

- Permanently stack three homepage navigation panels; add compact learning shortcut.
- Add local copy/contact/address/provider URL, whole-card text, stable guide-scoped links, native share, expandable SVG QR and individual print/PDF preview to reviewed cards; no new storage or private inputs exported.
- Add English source-linked recognition/respond/connect and digital-safety guides with contextual Quick Exit and honest history/privacy warnings; independent review pending.
- Preserve original data, classifier, geometry, selected-resource printing, CNAME, and workflow configuration. No production release. See PHASE8C_TEST_RESULTS.md and raw logs for exact results, prior CNAME conflict and browser/safety blockers.

## Phase 8D — 2026-12-01
- Restored saved Phase 8C patch over supplied 8B demo input; did not import production CNAME, static deployment workflow or .gitattributes.
- Added offline regional/county research workbench: exact inherited record inventory, draft exports, three CSV templates, bulk staging, conflict and evidence review, stable aliases, candidate area/shards and maintenance queue.
- Added generic offline state county candidate builder, six reusable prompts and Central Florida pilot strategy.
- Future email copying and per-service/per-scope evidence in cards, sharing and handouts; narrow long-text reflow rules.
- Preserved all protected data, maps, existing routes, original integrity baselines and demo release safeguards. No live guide expansion or infrastructure changes. See Phase 8D reports for actual checks and blockers.

## Phase 8E — 2026-12-01 (partial geographic delivery)
- Generalized Georgia's county navigation to a compact state metadata index and lazy state-specific geometry. Added Florida 67-name/GEOID text navigation, county-specific discovery and exact Volusia guide association. No new assistance claims.
- Added national Census shapefile builder, staged review/patch workflow, optional adjacency validation and draft research packages. Official archive acquisition blocked; historical fixture only used for testing, not delivered or activated.
- Original protected data and release gates remain unchanged. See `PHASE8E_COUNTY_MAPS.md`, `PHASE8E_TEST_RESULTS.md`, and `expansion/geography/state-completion.csv`.

## Phase 8E.1 — nationwide county maps
- Integrated supplied Census 2025 county boundaries for 49 states plus DC; preserved Georgia 2024 geometry and all existing routes. Installed 50 lazy geometry assets and catalog metadata, nationwide adjacency, source provenance and state inventory.
- Added explicitly qualified Suburban Cook County guide association; no new verified services. Bumped index/map script cache tokens. Added national offline integrity/HTTP test and rendered map contact sheet.
- All inherited and focused offline tests pass; actual browser and independent urgent-language release gates remain open. See `PHASE8E1_COMPLETION.md` and `PHASE8E1_TEST_RESULTS.md`.

## 2026-12-02 — Phase 8F.1
Add offline research ingestion, provenance, deterministic candidate identity and duplicate review, risk queue, geographic reconciliation, portable blind-first assignments, verification response and adjudication imports, and external workspace audit. Florida input: 25 CSVs/1,047 rows; zero independent verification or approvals. Existing website/runtime/data unchanged. Research remains outside site root; inherited CNAME/nested-copy/safety/browser release blockers retained. Rollback: remove Phase 8F.1 additions and revert these documentation appendices; original source ZIP remains immutable. No production deployment.

## Phase 8F.2
Integrated research workspace and explicit development/production artifacts; see `PHASE8F2_OPERATIONS.md` and `PHASE8F2_TEST_RESULTS.md`. Existing safety and protected data unchanged; no deployment authorized.

## 2026-12-30 — Private county browsing preview revision

Implemented single-click Florida map navigation to a dedicated county page, using existing guide card styles with upper-right yellow triangle and accessible plain-text status. County leads remain within the prior minimized dataset. Preserved original hashed production files; generated preview lives in local-preview and is rebuildable with scripts/build-county-preview.py. Archived automated deployment workflow to avoid publishing private data inadvertently. See START-COUNTY-PREVIEW.md and research/county-preview/test-results.txt. Rollback is to retain the unchanged pinned source and discard local-preview and the new builder. Physical browser acceptance and release approval remain pending.

## 2026-12-30 — Unified Florida finder presentation

All 67 Florida county map shapes use the gold browsable-guide class and route to the existing finder. Added 556 pending placements as generated editions, reusing card, filtering, QR, copy, print, PDF, share and handout controls. Verification text is included in printed/shared data, and name-only leads omit contact/website actions. Preserved original pinned files and archived deployment workflow. See START-COUNTY-PREVIEW.md and current test logs in research/county-preview. Browser and release acceptance remain pending.

## Georgia county guides — 2026-12-31

See [Georgia release](../GEORGIA-RELEASE.md). All 159 Georgia and 67 Florida map and list entries must open matching guides, including via Enter. Preserve pending status and legacy guides. Run node scripts/validate-explore-map.cjs and the manifest stage before release.
