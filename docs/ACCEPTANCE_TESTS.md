# Acceptance tests and evidence requirements

## Automated offline commands (Phase 1 executable)

```sh
python scripts/phase1-data-baseline.py
node scripts/validate-data.js
node scripts/validate-explore-map.cjs
python validate-guides.py
python scripts/validate-demo-links.py
node scripts/audit-resources.js --offline
```

`audit-resources.js --offline` **rewrites** `output/resource-audit.*`; run in a scratch copy during reproducibility checks and do not confuse old live check reports with new data checks. `validate-guides.py` may rewrite `validation-report.json`. `scripts/import-city-review-sheets.js` generates the runtime data; use it only when intentionally validating/generating it, ideally in scratch, and check output byte identity. CI (`.github/workflows/phase1-ci.yml`) runs deterministic offline checks; it does not browse or verify third-party providers.

## User-journey manual acceptance matrix

| Scenario | Steps / expected outcome | Phase 1 status |
|---|---|---|
| World → country → US state → Georgia county → guide | Open map, choose each; see selection, source/coverage caveat, valid link; Back/Forward, direct refresh and reset | Automated map simulator passed; real browser pending |
| No map | Start from homepage search/guide picker or category; reach same supported guide | Source-observed; user verification pending |
| No reviewed guide | Choose uncovered country/region; explain absence of reviewed guide, offer alternative discovery, no false “no help exists” | Map simulator partial; manual pending |
| Ordinary question | Search “cannot afford groceries,” “electricity will be disconnected,” “need a ride,” “dental costs,” or help for someone else; relevant deterministic suggestions, critical route first when appropriate | Existing urgent-language checks; manual pending |
| Search recovery | Invalid/zero-result query, clear filters one-by-one, reset and recover without lost state | Partial source observation; manual pending |
| Critical safety | Different jurisdictions and wrong-language assumptions; never give unverified local number | Human content review pending |
| Card expand/collapse | Tab, Space/Enter, screen reader, focus state, Expand all, Collapse all; crucial contact/warnings always visible | Future revised cards; planned |
| Call/visit & travel | Find preparation tools from resource card, guide and handout; copy questions and contact; clear sensitive input | Current standalone pages; integration planned |
| Selected handout | Select resources, leave/return, print full/selected, download PDF, QR, source date, large print; no unwanted sensitive text | Existing code present; iOS browser verification pending |
| Appearance/accessibility | Light/dark/system; font/spacing/density/Calm View/reduced motion/high contrast; reset; 200% text | Calm View current; other settings planned |
| Keyboard and AT | All routes, nav, map, search, handout, dialog states; screen-reader labels & changes | Partial map scripted test; human AT pending |
| Phone and zoom | 320 CSS px, 390 CSS px, portrait/landscape, 200% text, 400% zoom where applicable; no obscured content | Not performed |
| Poor network | Throttled connection, missing boundary JS, disabled images, JS disabled; core text routes remain | Map simulator tests missing geometry; real browser pending |
| Sensitive preference clearing | Confirm location/language/handout selections and explicit clear actions; shared-device recovery | Current storage inventory; proposed clearing UI pending |
| Project Pages subpath | Host under `/<repo>/` and open deep links, 404, images, CSS, print assets, direct refresh | Static link scan passed; real hosted test pending |
| Privacy and external requests | Inspect DevTools requests, cookies, local/session storage, URL query parameters and outbound prepared search destinations | Code inventory only; real network observation pending |

## Objective release gates

- No loss of original edition IDs, resource entries, sources or provenance without explicitly logged editorial approval.
- Local/static checks green, no unintended project-root paths, no production CNAME, all source/brand checksums preserved for pure UI refactors.
- Critical user journeys verified on desktop/mobile, with keyboard and screen reader; not merely screenshots.
- Browser-level print (iOS Safari/Chrome, Android Chrome, desktop Edge/Chrome/Firefox) tested with fallback as necessary.
- Content claims/source freshness human-reviewed; emergency guidance checked by locale; legal/privacy text reviewed for changed data flows.
- Production migration requires separate human acceptance and rollback drill, never automatic promotion from demo.

## Status definitions

**Planned** requirements, **Implemented** code, **Validated** automated pass, **Verified** actual environment exercise, **Accepted** human usefulness signoff. Every test report must name scope, tool/runtime/browser, date, result, defect, and conditions not tested. Automated accessibility tools cannot independently confer WCAG AA compliance.

## Phase 2 executable gates

```sh
node scripts/phase2-data.cjs
node scripts/phase2-picker.cjs
python scripts/phase2-http-smoke.py
python scripts/validate-demo-links.py --strict-legacy
```

The record comparison checks ordered guide/listing identities and full serializable values, routing and source dates; generated index and fallback list must be byte-current. Homepage and map must not reference any of the seven complete resource scripts; finder must retain them in dependency order. Failed coverage must leave an unfiltered 106-guide list and explicit status, not false uncovered status. Optional `python scripts/phase2-browser-smoke.py` needs locally installed Python Playwright and Chromium (`CHROMIUM_PATH` override); it attempts both desktop and phone-sized viewport, history/refresh, guide picker, urgent query, handout, ZIP, Calm View, language and missing-index/no-JS. Not part of mandatory offline CI. The execution environment blocked browser HTTP navigation; run on your own machine before signoff. Actual native print, mobile Safari/Chrome, AT, zoom, hosted project and arbitrary missing URL behavior need additional testing. See `PHASE2_TEST_RESULTS.md` for evidence and limitations.

## Phase 3 gates

```sh
python scripts/phase3-nav.py
node scripts/phase3-postal.cjs
node scripts/phase3-region-search.cjs
node scripts/phase3-interactions.cjs
python scripts/phase3-http-smoke.py
```

Run these in addition to all Phase 1/2 gates. Verify all 106 finder emergency destinations and explicit invalid-guide failure; no heavy data on home/map; exact routes and existing county/borough targets; pointer/focus/select/continue and clear/zoom; unreviewed region versus missing geometry; explicit guide-level ZIP scope; 404 recovery and no sensitive-path email. Local HTTP and DOM simulations do not establish native browser behavior. Real desktop/mobile/keyboard/AT, 320 CSS px, direct refresh/history, hosted nested 404, no-JS in browser and print remain release gates. See `PHASE3_TEST_RESULTS.md`.

## Phase 4 executable gates

```sh
python scripts/phase4-template.py
node scripts/phase4-preferences.cjs
node scripts/phase4-handout.cjs
python scripts/phase4-contrast.py
```

Run all earlier checks and syntax checks of modified JS. Test system/light/dark, forced colors and OS contrast/motion, 125%/150% text, relaxed spacing, compact density, invalid/blocked storage, isolated reset preserving guide/language/Calm/handout, Back/Forward persisted state, keyboard Escape/Close and menu focus, map labels/ZIP caveats, QR and original selected preview. Optional `python scripts/phase4-browser-smoke.py` requires authorized local Playwright/Chromium; blocked at initial local navigation in this environment. Manual real 320/390, landscape, 200% text, browser zoom/AT/contrast, forced-colors, native iOS/Android print, QR, actual hosted demo and human acceptance still required. Static color checks cover 17 selected opaque pairs, not computed page styles. See PHASE4_TEST_RESULTS.md.

## Phase 5 gates

Run `python scripts/phase5-run.py final` (30 commands). Includes real-source finder DOM simulation (424 urgent cases across 106 guides), visible original fields, expansion and filter recovery, handout API state, aliases, unknown route, unnamed form, clipboard failure and ten project-subpath HTTP paths. Phase 4 real handout simulation also remains required. Browser tests remain open; verify actual native details, keyboard focus, list layout/reflow 320/390, forced colors, AT, direct refresh/history, native print/PDF/QR and clipboard in authorized environment. Confirm no query leakage when JS disabled or navigation fails; no full WCAG or release claim.

## Phase 6 acceptance additions

Run `python scripts/phase6-run.py` (30 prior + 7 new), `python scripts/phase6-http-smoke.py`, and optional `node scripts/phase6-pdf.cjs <scratch>` / `python scripts/phase6-render-check.py <scratch>`. Independent browser tasks: selected pairs/order across guides, Back/Forward and clear isolation, QR fallback, nested asset retry, empty/repeat/large/credit PDF, native iPhone Share/Print and long directory URLs, black-on-white urgent guidance, physical QR scan, private sentinel absent from URL/storage/clipboard/outbound/PDF, suggestion no-JS safety, location clear leaves display/handout. Distinguish source/simulations from actual browser, AT, native print and human results. No release signoff until open gates resolved.

## Phase 7 release gate (open)

Run `python scripts/phase7-run.py` for deterministic regression checks, and separately `node scripts/phase7-urgent-review.cjs` for safety probes (current exit 2, **failed**). Use `docs/PHASE7_EXTERNAL_QA.md` for actual devices, browser, privacy, printing, AT and hosting; `docs/PHASE8_PROTOCOL.md` for controlled human usability. Legacy finder parity and 318 exact local HTTP query responses are not runtime browser verification. Active urgent print override is a source-level correction, native preview must confirm. No release until open safety issue resolved through explicit approved review and actual acceptance gates pass.

## Phase 8A.1 header gates

Run `python scripts/phase7-run.py`, `python scripts/phase8a1-header.py [original-zip]`, and independent `node scripts/phase7-urgent-review.cjs`. Regenerate only intentional template changes (`phase3-nav.py --write`, `phase4-template.py --write`, `phase7-legacy.py --write`); check all three by default. Actual device/keyboard: verify one row at desktop, wrapping at 320/390/large text without horizontal overflow, at least 44px controls, focus-only skip, direct Dawn jump from root/nested/finder routes, no-JS links, Menu Escape/outside focus/close, Spanish current/next theme label, System → Dark → Light → System, Calm override without stored-mode change, isolated reset and Back/Forward. Verify emergency bar and card guidance, map list alternatives, actual native print/handout/QR. Root 404 standalone recovery and no-JS invalid-path caveat remain. Browser script `phase4-browser-smoke.py` covers a subset; actual browser/AT/hosted/human acceptance remains open. No release while separate urgent safety gate fails.

## Phase 8A.2 additions

Run `python scripts/phase7-run.py`, `python scripts/phase8a1-header.py` (without the historical Phase 8A.1 frozen-input option, since map behavior is now intentionally changed), `node scripts/phase8a2-finder.cjs`, `python scripts/phase8a2-static.py <Phase-8A.1-ZIP>` and the separate urgent review. Verify in a permitted browser that the visible map precedes filters/results; first click highlights without navigation; second click/explicit action opens the intended route; keyboard activation and text list work without precise pointing; Back/Forward and old county URLs work; Chatham and Liberty open their sole guides, Fulton/DeKalb preserve the Atlanta city caveat, uncovered counties do not appear covered. Verify default collapsed Dawn and guide picker; header Dawn/deep link and Start over reopen correctly; emergency links remain visible outside disclosures; no-JS list and native summaries work; inspect 320/390/960/1366 widths, text zoom, forced colors, Calm, both languages, native print and PDF. Geometry is available only in existing mapped regions. No production release while safety and external acceptance gates remain open.

## Phase 8B checks

Run Phase 7 regression plus `python scripts/phase8b-static.py [input ZIP]`, `node scripts/phase8b-home.cjs`, `python scripts/phase8a2-static.py`, `python scripts/phase8a1-header.py` and `node scripts/phase8a2-finder.cjs`. On authorized real browsers verify independent home map/picker and direct old anchors, no horizontal overflow, readable tiles at all requested sizes and text preferences, correct no-JS alternatives, Dawn link and selected guide jurisdiction, light/dark/Calm, keyboard and assistive technology. Compare native print and PDF. Measure task completion rather than screenshot density. The independent urgent-language gate remains blocking. See Phase 8B report for actual versus pending evidence.

## Phase 8C

Run `node scripts/phase8c-share.cjs <scratch-dir>`, `python scripts/phase8c-render.py <scratch-dir>` (optional renderer), `node scripts/phase8c-safety.cjs`, `python scripts/phase8c-static.py` plus existing regression gates. Verify manually with actual browser/device: stacked home disclosure, exact field copy, permission denial and native share cancellation, linked card focus and QR scanning, isolated single-card printing/direct PDF, unchanged multi-resource sheet, and Quick Exit limitations. Maintain no new storage and no visitor text in share URLs. Independently review safeguarding/medical content and retain the five open urgent-language cases. Demo-only CNAME guard remains in effect; run demo QA in an isolated copy, not by modifying the user's domain association.

## Phase 8D

Run `python scripts/phase8d-test.py`: exact legacy roundtrip, UTF-8/BOM/multiline, parallel package merge, duplicate/conflict quarantine, repeat import and prior-stage replay, explicit legacy adoption, county evidence/geometry checks, staging path protection and synthetic scaling. Run Phase 7 offline suite, 8A/B checks and 8C sharing/safety/render checks. Test optional email/provenance fields in future resource card; verify existing copied/printed fields and QR links remain unchanged. Candidate records must never enter active registries automatically. Verify actual source/service-area claims independently; keep original baseline and safety gate. Actual map activation and per-guide runtime sharding require separate migration QA, not implied by staged output.

## Phase 8E geography
Run `python scripts/phase8e-geography-test.py` and `node scripts/validate-explore-map.cjs` in addition to inherited gates. Before activating new polygons, check source vintage/record identity and visually inspect pilot and exception jurisdictions in an actual browser, keyboard/touch alternatives, state-specific loading, missing geometry fallback, direct routes and separation of geography from service eligibility. Current Florida text routes do not satisfy polygon-map acceptance. Historical tests do not satisfy current source acceptance.

## Phase 8E.1
Run `python scripts/phase8e1-national-test.py` in addition to Phase 8E and inherited tests. All 50 new asset hashes, parent state IDs, 3,144 total US/DC GEOIDs, qualified Cook association, adjacency references and nested-path HTTP asset checks must pass. Preserve all original data hashes. Inspect actual map UI on permitted desktop/mobile browser, including Alaska/Hawaii distant islands, independent cities, Connecticut planning regions, pointer/keyboard, list fallback, history, no-JS and light/dark/Calm. Static contact sheet and simulated DOM are not browser acceptance. No production while open safety and browser gates remain.

## Phase 8F.1 research-only gate
Run `python scripts/phase8f-test.py` and external-workspace `python scripts/phase8f-audit.py --workspace PATH --archive PATH`. Check preserved hashes, stable IDs, candidate-only coverage, assignments, response evidence, conflicts, separate adjudication and blocked publication. Run inherited regressions; retain all failures and browser limitations. No publication based on model agreement or unverified candidate records. No deployment authorized.

## Phase 8F.2
Integrated research workspace and explicit development/production artifacts; see `PHASE8F2_OPERATIONS.md` and `PHASE8F2_TEST_RESULTS.md`. Existing safety and protected data unchanged; no deployment authorized.

## Private county browsing preview

- Each Florida county shape and county list entry opens the dedicated county URL. All 67 pages use the selected GEOID and title; Volusia preserves existing guide access.
- Every new directory or organization lead shows the warning triangle, readable status, and correction link. Do not expose withheld candidate contact fields or assert publication approval.
- Confirm desktop/mobile and dark/light/high contrast presentation, first click and keyboard activation, Back/Forward, deep-link refresh, and print. Browser/manual testing remains a release gate.
- Execute research/county-preview/check.cjs within the built preview and research/county-preview/extra.py with repository and preview paths. Preserve existing immutable data and production allowlist checks.

## Unified finder revision

All Florida counties must use the gold guide-availability class and route to the same finder. Verify the warning remains in every unverified card and in portable content. No unconfirmed provider URLs, telephone or addresses should be generated for organization-only leads. Their copy, print, share and QR must still resolve to their own SSF card. Execute the route, finder/map, share, handout and HTTP test scripts listed in research/county-preview/README.md. Confirm mobile/desktop and actual-browser accessibility before deployment.

## Georgia county guides — 2026-12-31

See [Georgia release](../GEORGIA-RELEASE.md). All 159 Georgia and 67 Florida map and list entries must open matching guides, including via Enter. Preserve pending status and legacy guides. Run node scripts/validate-explore-map.cjs and the manifest stage before release.
