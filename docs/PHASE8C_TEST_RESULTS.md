# Phase 8C — implementation and validation

**Status:** development candidate, not authorized for production. Source: supplied `singlestepforward-site-2.zip`. Date: 2026-11-29.

## Scope

- Homepage: permanently stacked Dawn, map and reviewed-guide tools; existing independent disclosures and ZIP input retained. New compact English learning shortcut.
- Reviewed finder cards: copy stored contact/dial number, address (if present), official/provider URL, complete public listing text, and stable resource link. Contact qualifiers are retained in complete-card copy; additional contact-copy control appears when extension/multiple-contact delimiters are present. Native sharing with clipboard fallback; cancellation does not copy. Accessible status and manual-copy fallback. No new saved data, private query serialization, network APIs or external QR service.
- Deep links use the actual deployment base, canonical `find-help.html?area=<existing guide ID>#resource-<existing resource ID>`. No location guess, private search text, analytics or new IDs. Direct links expand and focus the matching card; stale IDs show a nonmisleading message. Existing guide and alias routes retained. IDs must remain stable during future data updates. Share URLs are relative to the current site's origin and project path, not hard-coded production URLs.
- QR on demand: existing local encoder generates SVG with black modules, white background and a four-module quiet zone. Direct SSF card link and readable URL included. Individual print preview uses explicit user activation and the existing lazy local PDF builder for an additional direct-PDF option. Multi-resource print/PDF selection system unchanged.
- Learning center: two new pages, `learn/helping-others/` (ten structured topics and practical English questions) and `learn/digital-safety/`. Original Signal for Help referenced with no generated instructional image. Qualified independent review remains pending. Text describes possible signs, not diagnostic certainty, and distinguishes US-specific resources from emergency services in the actual location. Quick Exit on the two new sensitive pages uses explicit same-tab navigation to Google, with no-referrer markup, native no-JS link, and explicit limits. It does not erase history, clipboard, downloads or surveillance records. No global intrusive modal.
- New features apply to source-checked provider/resource cards, not general prepared-search category cards. New educational material and portability labels are English in this pass; existing English/Spanish UI remains in place. Visual art and multilingual/audio work deferred.

## Input archive / deployment

The archive includes a complete root website (551 regular files), a `.git` directory, and a nested `singlestepforward-site/` copy of 548 files. All 548 nested files matched their corresponding root files byte-for-byte at intake. The full deliverable contains the active root website only, excluding Git internal history and the redundant nested snapshot, which remain in the user's original archive. No original active root file was deleted. Original CNAME, existing `.github/workflows/` including static Pages deployment, robots/noindex, and original data baselines are preserved. Do not replace the local `.git` directory. For overlay installs, move the redundant nested directory outside the repository after making a backup and confirming it has not changed; otherwise old recursive QA will still see duplicate HTML. No DNS or live repository changes were made.

## Actual results

| Check | Result |
|---|---|
| Phase 1 protected byte baseline | 201/201 unchanged |
| Phase 2 record parity | 106 guides, 3,487 placements, source fields/order and geographic relationships unchanged |
| Phase 7 full offline suite, isolated clean demo copy (only CNAME removed in scratch) | 43/43 checks, 7/7 command groups passed |
| Phase 7 suite, delivered custom-domain root | 41/43 individual checks; two pre-existing CNAME policy failures (`validate-demo-links.py`, `phase7-source.py`). The suite correctly exits nonzero; no release guard weakened. |
| Canonical finder aliases | 318 exact HTTP 200 guide-route responses, 31 startup assets per finder, unchanged route contracts |
| Phase 8A/B static and DOM simulations | passed, 26 styled routes including two added learning pages |
| Phase 8C sharing DOM simulation | 3,487 distinct links and copied field parity; button copy, manual fallback, share/cancel, QR and deep-link behavior, isolated preview, direct PDF and return-focus simulated |
| Phase 8C actual rendering | Three SVG QR symbols and one individual PDF QR decoded exactly; PDF public fields intact |
| Existing PDF rendering | 15/15 QR targets decoded exactly, original fields and bounds passed |
| Phase 8C safety/static | Quick Exit handler simulation and source contracts passed |
| Real Chromium | blocked by `ERR_BLOCKED_BY_ADMINISTRATOR` before page load, so no screenshot, computed layout, actual mobile/keyboard/clipboard/print/AT assertion |
| Independent urgent-language review | exit 2; 6/11 probes match, five known unresolved discrepancies; no classifier changes |

Raw output: `qa/phase8c-*.txt`. Automated checks do not certify live resource accuracy, browser behavior, safety or accessibility. Native mobile sharing, clipboard permissions, touch layout, Quick Exit/back behavior, printing on iOS, screen-reader announcements, and content review require external acceptance. New safety material is a source-grounded draft for review, not expert-validated training. No third-party links have been added to resource records.

## Educational source references (consulted while drafting)

- Canadian Women's Foundation: https://canadianwomen.org/signal-for-help/ and https://learn.canadianwomen.org/pages/signal-for-help/
- WHO psychological first aid: https://www.who.int/publications/i/item/psychological-first-aid
- U.S. Office on Women's Health: https://womenshealth.gov/relationships-and-safety/get-help/how-help-friend
- U.S. DOT: https://www.transportation.gov/stop-human-trafficking/report
- American Red Cross: https://www.redcross.org/take-a-class/resources/learn-first-aid/unresponsive-and-breathing-person
- 988 Lifeline (US): https://988lifeline.org/help-someone-else/
- Safety Net Project: https://www.techsafety.org/resources-survivors/technology-safety-plan
- National Domestic Violence Hotline: https://www.thehotline.org/plan-for-safety/internet-safety/ and https://www.thehotline.org/get-help/
- U.S. State Department: https://travel.state.gov/en/international-travel/planning/guidance/communication-abroad.html
- ADA.gov: https://www.ada.gov/resources/effective-communication/

## Manual acceptance checklist

1. Open homepage at desktop and mobile widths; all three tools always stacked, map and guide independent, no horizontal scrolling.
2. Open a reviewed guide; copy phone/address/provider URL, complete card, and resource link. Verify exact value and feedback, including denied clipboard behavior. Share to a test recipient only; no private text. Scan a QR from another device; verify correct guide and expanded matching card. Change filter, reopen link, verify focus; test obsolete ID.
3. Print individual card and save direct PDF; confirm readability, original source and qualifiers, correct QR, no other resource cards. Verify native print and PDF on iPhone Safari/Chrome/Edge and Android. Return to original guide and check selected-resource sheet is unchanged.
4. Visit both education pages; test ordinary and keyboard Quick Exit, no JS link fallback, browser Back and history limitations. Test contrast, keyboard, 200% zoom, and assistive technology. Confirm original emergency information remains visible.
5. Review new education text with qualified specialists before public launch. Resolve known Dawn urgent-language issues separately. Do not treat a green deployment workflow as a release authorization.
