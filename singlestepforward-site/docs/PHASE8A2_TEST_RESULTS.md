# Phase 8A.2 — map-first and browse-first interface

**Status:** implemented and regression validated; development candidate, not production release. Source: supplied Phase 8A.1 development candidate ZIP. No production infrastructure changes.

| Before | After |
|---|---|
| County map below guide results and filters | Existing world/Caribbean, US, Georgia and London maps precede search/filter and results in actual DOM order; home map moved ahead of the large location picker |
| Single selection then extra county confirmation | First click selects, repeated click opens existing next route; explicit action and keyboard/text alternatives retained. One mapped county guide opens directly; zero/multiple guides retain choices and geographic URLs |
| Covered and selected shapes difficult to distinguish | Selected reviewed place bright gold plus dashed border; uncovered selection outlined gold with neutral fill so coverage cannot be misread |
| Tall location picker, Dawn form and instructional content | Native collapsed guide picker, explanation and Dawn panel; direct `#guide` and Start over reopen the panel. Emergency bar/cards remain visible and scope warning retained |
| Tall discovery hero, stacked filters and headings | Compact fluid sections, side-by-side controls/cards when width permits, native expandable supplementary text, US scope always visible |

Existing non-Georgia state and non-London country routes without geometry remain guide lists rather than inventing maps. Region lists are accessible native disclosures; original county links and direct covered-county guide links coexist. Keyboard selection focuses the explicit action, not a second keypress requirement. Calm View retains its prior independent settings and hides decorative art. The four primary routes and two finder aliases receive the new layout; other legacy pages retain their prior layout. Spanish UI labels for new controls are included; no provider text translation claim.

## Actual validation

- `python scripts/phase7-run.py`: exit 0, all 43 existing regression checks (7/7 grouped commands, 30/30 Phase 5 checks), including all 106 guides, 3,487 placements, 201 immutable files, 51 state routes, 159 Georgia counties, 33 London boroughs and 318 exact finder HTTP responses. 28 startup assets per finder (two new intentional assets), all byte checked.
- `node scripts/validate-explore-map.cjs` and `node scripts/phase3-interactions.cjs`: include first/repeat pointer activation, direct county guide action, uncovered geographic route, clear/reset, existing county text list, all 33 London actions and home world navigation (simulated DOM). Existing route/filter/coverage tests retained.
- `node scripts/phase8a2-finder.cjs`: default closed, direct hash, repeated same hash, reset and hashchange reopen, unrelated click/hash unchanged (simulated DOM).
- `python scripts/phase8a2-static.py <input ZIP>`: DOM source order, all 106 static links, original file retention, frozen file parity, private input and emergency outside disclosures. See exact diff in raw log.
- `python scripts/phase8a1-header.py`: 24 styled routes and existing header/skip/accessibility contracts passed.
- Actual PDF fixtures and software render: 1 standard page, 5 large pages; all 15 QR targets decoded; source text and bounds passed. Native print and physical scans not verified.
- `python scripts/phase4-browser-smoke.py`: exit 1, initial Chromium local navigation blocked by administrator; no computed layout/real browser/AT assertions ran. Static/HTTP/DOM simulation alternatives used; no policy bypass.
- Separate independent urgent-language review: exit 2, 6/11 matched; five preexisting discrepancies remain. Classifier and targets intentionally unchanged. No production or real-world crisis testing until this separate gate is resolved.

Raw logs `qa/phase8a2-*.txt`. Test on authorized demo desktop/mobile, keyboard and assistive technology, large text, both languages, light/dark/Calm, actual map taps, Back/Forward, deep links and native print before acceptance. No WCAG or human-acceptance claim. Rollback by restoring input ZIP, not regenerating integrity baselines.
