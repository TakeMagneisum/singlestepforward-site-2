# Phase 8E test results — 2026-12-01

Historical pre-integration results; see `PHASE8E1_TEST_RESULTS.md` for the completed development candidate.

## Actual outcomes
- 201 protected files unchanged; 106 existing editions and 3,487 resource placements preserved, validated by inherited data checks.
- Inherited Phase 7 regression suite: 7/7 command groups, 43 inherited checks passed. Cache token expectation updated for actual Phase 8E scripts; original baseline verification unchanged. See `qa/phase8e-regression.txt`.
- Map navigation: existing 159 Georgia county paths and routes plus 67 Florida county text routes; state/GEOID search, direct Volusia guide, Orange discovery, mismatched state/GEOID rejection, Back/Forward. All 51 existing US state routes and prior international map checks passed. No new official boundary polygons installed.
- Historical dataset fixture only: generated 50 new state/DC map candidates (2,984 shapes) in 5.635 seconds (excluding acquisition). All five pilot state fixtures passed; 581 shapes total. State-specific asset load simulations across those 50 candidates passed. Georgia preserved; Puerto Rico fixture processed offline, not activated. The historical dataset cannot establish contemporary geography, particularly Connecticut. Fixture patch rejected. No fixture geometry or fixture registry shipped. See `qa/phase8e-historical-generation.txt`, `qa/phase8e-historical-inventory.csv` and `qa/phase8e-map-navigation.txt`.
- Florida research catalog validated against local transcription hash and Phase 8D catalog loader. Seventeen scoped adjacency edges validated for internal consistency. Synthetic polygon with hole, multipolygon, deterministic construction, invalid polygon rejection, adjacency zero/isolation/asymmetry checks and draft template checks passed. See `qa/phase8e-geography.txt`.
- Phase 8C sharing and Phase 8D expansion tests passed (simulated DOM and offline staging). See associated logs. New provider claims: zero.
- Browser smoke test attempted; Chromium local navigation failed `ERR_BLOCKED_BY_ADMINISTRATOR`. No actual browser visual, mobile touch, screen reader, rendering-performance or production acceptance claimed.
- Independent urgent-language gate remains failing; see `qa/phase8e-urgent.txt`. No changes to protected classifier or safety requirements.

## Acquisition blocker
The official 2025 national ZIP is listed on the Census website, but runtime download failed DNS and a secondary file download failed. Complete national polygon generation, visual inspection, official archive hash, full adjacency validation and activation remain outstanding. Only the Florida name table and three-county adjacency excerpt were obtained from current authoritative web sources. No synthetic or historical geography was substituted for current public maps.

## Reproduce and review
See `docs/PHASE8E_COUNTY_MAPS.md`. The original 2025 national archive (and optionally matching official adjacency text) is required. State completion inventory: `expansion/geography/state-completion.csv`. The historical inventory has fixture-only counts and timing, not a current state-by-state coverage claim. Real-browser and safeguarding release gates remain outstanding.
