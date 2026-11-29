# Phase 8A.1 — implementation and validation

**Status:** implemented, automated regression validated, **development candidate only**. Source: supplied `single-step-forward 11-28-26(1).zip`, Phase 7 demo. No production deployment.

## Changelog and decisions

| Before | After |
|---|---|
| Always visible skip link | Visually clipped until focused; focusable main target |
| Multi-row header with visible appearance select and accessibility disclosure | Brand, Dawn, Calm, theme icon and menu; wrap only when space is insufficient |
| Appearance dropdown | System → Dark → Light → System, same validated local display key, current/next labels in English/Spanish where supported |
| Distributed language and settings controls | In-flow menu with existing navigation/language and all five other settings, native details and reset |
| No header Dawn shortcut | Existing `dawn-portait.webp` artwork and `#guide` link; same-page finder links retain query/area; standalone root 404 embeds identical artwork |
| Large page sections and headings | Screen-only compact spacing, smaller fluid headings, reduced card padding and decorative guide-panel pseudo-element; 44px header targets and emergency copy retained |

Design choices: keep the existing separate Calm dark/motion override; hide decorative Dawn artwork only when Calm is active, but retain link label. Use an in-flow menu rather than overlay to avoid clipped long text. Preserve original language scope rather than imply full translations. Root 404 is a special self-contained recovery page with a native accessibility disclosure and existing recovery actions. Forty-two historical unstyled pages remain unchanged. No map interaction/geometry changes; no content or geographic expansion. No new storage keys or network services. Source and original baselines remain immutable.

## Actual results

| Check | Result |
|---|---|
| `python scripts/phase7-run.py` | Exit 0; all 7 command groups (43 existing regression checks) pass, including 30/30 Phase 5 checks |
| `python scripts/phase8a1-header.py <input ZIP>` | Exit 0; 24 styled routes; unique Dawn and theme controls, menu/Calm independence, five settings, valid fragment/skip targets, retained original files and exact frozen input parity |
| Immutable data and record checks | 201 protected files, 106 guides, 3,487 listing placements, complete field/order, emergency targets, geographic relationships, both original baseline snapshots unchanged |
| Project-subpath HTTP checks | 318 exact finder query responses across 3 canonical/legacy routes; 26 startup assets per finder (one intentional additional stylesheet), 4 local optional assets |
| Preferences DOM simulation | System/Dark/Light cycle, reset, Spanish label, blocked storage, OS preference and independent Calm; old behavior checks retained |
| Actual PDF fixtures and software render | Exit 0; standard 1 page / 83,450 bytes; large 5 pages / 118,834 bytes; 18 link annotations; 15/15 QR targets decoded, source text and bounds pass |
| Independent urgent-language probe | **Exit 2**; 6/11 match, 5 previously documented discrepancies remain; no classifier/target changes |
| Playwright Chromium | **Exit 1**, `net::ERR_BLOCKED_BY_ADMINISTRATOR` at initial local navigation; no browser interactions/layout assertions executed |

Raw logs: `qa/phase8a1-regression.txt`, `qa/phase8a1-header.txt`, `qa/phase8a1-urgent-review.txt`, `qa/phase8a1-browser.txt`, `qa/phase8a1-pdf.txt`. The earlier HTTP asset-count expectation was updated from 25 to 26 for the new stylesheet, explicitly checking one Phase 8 stylesheet and verifying actual bytes for every asset. The old browser test was updated for the new menu/cycle contract. The original CI configuration and every original file path are retained. No generated PDF fixture is deployed.

## Outstanding limitations / release gate

Browser policy blocks actual desktop/mobile computed layout, keyboard focus, Back/Forward, browser zoom, native print, download, forced colors, no-JS rendering and visual inspection. Static/DOM/HTTP/actual PDF alternatives do not establish WCAG conformance or human acceptance. Verify on authorized hosted demo and physical iOS/Android devices with assistive technology. Root 404 no-JS links at an arbitrary invalid nested path retain the documented original recovery limitation. Phase 7's five urgent-language discrepancies require explicit approved safety review before release. No production or Florida expansion authorized. Phase 8A.2 is not implemented.

Rollback: restore the supplied Phase 7 ZIP; do not regenerate either integrity baseline. For the next edit, run Phase 7 and Phase 8A.1 checks and preserve raw QA history.
