# Phase 8E.1 test results

- Original input boundary ZIP CRC and SHA-256 matched generated manifest. Pilot 5/5; 50 new state/DC assets and 159 preserved Georgia shapes, 3,144 US/DC identities, all 50 new asset hashes verified. Territory candidates offline only. National generation 8.283 seconds (not browser load time).
- All 50 new maps rendered with CairoSVG and visually inspected together. No gross missing state or unusable shape observed; detailed topology, map touch interactions, contrast and screen reader acceptance remain outstanding. Independent render does not verify website UI.
- `qa/phase8e1-national-test.txt`: national identity, hash, adjacency reciprocity, non-root HTTP asset checks passed.
- `qa/phase8e1-map-navigation.txt`: existing 106 guide routes, Georgia 159, Florida 67, all 50 newly integrated state/DC asset loading, directory and selection simulations, failed geometry fallback, Cook partial scope passed.
- `qa/phase8e1-regression.txt`: 7/7 command groups, 43 inherited checks, including 201 protected files unchanged. Existing 106 editions and 3,487 placements preserved.
- `qa/phase8e1-phase8e-geography-test.txt`, `qa/phase8e1-phase3-interactions.txt`, `qa/phase8e1-phase8c-share.txt`, `qa/phase8e1-phase8d-test.txt`: offline/simulated checks passed.
- `qa/phase8e1-phase4-browser-smoke.txt`: actual Chromium attempt blocked by administrator on local navigation. No desktop/mobile browser, assistive technology or native print acceptance claimed.
- `qa/phase8e1-phase7-urgent-review.txt`: existing 5/11 discrepancies remain, exit 2. Classifier unchanged, release blocked. No production deployment or new provider research.
