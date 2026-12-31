# Product specification — Single Step Forward 2.0

## Mission and scope

Help visitors recognize possible assistance, learn the names of services, discover a relevant starting point, and prepare a realistic next action. Every page must answer: **Where am I? What options are here? What can I do next? What if that fails?** This is awareness, education, and navigation; **not** emergency response, legal/clinical advice, eligibility determination, a promise that a service is open, or a substitute for a provider.

## Audience and design constraints

Prioritize people in distress; older visitors; young visitors with ordinary reading ability; visitors with low literacy or cognitive load; low vision, motor, hearing, and reading impairments; screen-reader/switch/voice users; visitors without precise geographic knowledge; advocates helping someone else; multilingual visitors; budget phones, spotty networks, damaged screens, outdoor conditions, and one-handed use. **No map, hover gesture, fine-point drag, advanced vocabulary, persistent selection, or language preference may be required to find help.**

## Functional product requirements

| Area | Planned requirement / invariant |
|---|---|
| Safety | Unambiguous jurisdiction-specific crisis guidance, direct emergency route, general preparedness versus live verified alerts clearly distinguished |
| Orientation | Always-visible brand/navigation; headings, breadcrumbs, Back/Reset, clear reviewed/unreviewed indicators; recovery from dead ends |
| Search | Direct location entry independent of map; accessible category navigation; plain-language descriptions and deterministic intent-to-topic mapping |
| Homepage | Concise mission and location entry; large world map *after* primary navigation and direct location search; topics, preparation, learning, methodology/support |
| Geography | Configurable administrative hierarchy by country (not hard-coded state/county/ZIP); aliases, diacritics, persistent selection panel, keyboard and list equivalent, exact shareable routes |
| Region panel | Name, parent area, reviewed guides/count, verified municipality/postal associations, status, service-area caveat, direct guide action or discovery fallback |
| Resource cards | Recognition (title, who/where), immediate action (verified phone/site/urgent caveat), expanded preparation/eligibility/source/handout details |
| Preparation | Before You Call or Visit; Before You Travel; address/phone copy; interpreters, appointment, fees, documents, return trip, rejection fallback |
| Appearance | Light/dark/system modes; accessibility button by menu; text size/spacing, high contrast, Calm View, motion, density, list preference, reset |
| Language | Plain-language UI + official terms explained; accurate localized interfaces; no machine-translation claim for provider details |
| Handouts | Accurate chosen resources, phone/website/source dates, print and mobile download fallback, readable large print, QR, sensitive privacy defaults |
| Trust | Visible source provenance, last reviewed, limitation notices, correction channel, no fabricated results |
| Performance | Serve global navigation metadata separately from local records; lazy region data; static hosting; resilient offline/error states |

## Exact map interaction requirements

- Desktop pointer hover and keyboard focus show a **short label** (name, coverage status). Selection visibly persists and opens a separate nonblocking details region.
- Touch: first tap selects and reveals a readable persistent panel; explicit Open guide/Explore further button performs navigation. No hover-only essential data. Pan and zoom controls must be labeled and keyboard operable; map reset and accessible location list are peers, not fallbacks hidden in a menu.
- Full region details: parent areas; reviewed guide count/links; optional city/postal lists (expandable); stable official identifier; service-area qualification; discovery even when no reviewed guide exists.
- A small region must be selectable from an accessible text list regardless of SVG area size. Multi-county ZIP and city overlap must display choices rather than silently assigning one county.
- Treat coverage as **guide presence** rather than guaranteed ability to serve residents. Do not invent ZIP-to-county mappings or classify US ZCTAs as USPS delivery ZIPs.

## Content rules

Use plain language *before* institutional terminology: “Who can get help (eligibility),” “How to begin (intake),” “Where they help (service area),” “Does someone need to send you (referral).” Examples: groceries, disconnection, shelter, dental, transport, helping someone else. Explain missing results and suggested broader routes. “Available now,” “free,” “qualifies,” “open,” “verified,” and time-sensitive claims require appropriate current evidence.

## Explicit exclusions and decisions

No AI requirement for ordinary searches, third-party accessibility overlay, mandatory consent wall, unsolicited audio/geolocation, ad tracking, unverified live weather feed, decoy website, child-safe-mode claim, or stealth Quick Exit claim. Child-oriented and discreet-access designs require separate specialist risk assessment. Florida expansion follows stabilization and regression acceptance, not a Florida-specific rewrite. See `ROADMAP.md`.

## Definition of done

Each feature advances from planned → implemented → validated → browser-verified → user-accepted. Meet WCAG 2.2 AA development targets, but do not claim conformance without documented manual and assistive-technology evaluation. Preserve every existing valuable route and record or provide a tested redirect/equivalent. Accessibility is a property of the default interface, not a toggle users must discover.

## Phase 5 implementation status

Directory recognition and safe progressive disclosure, local deterministic topic/situation search, recovery and public preparation tools implemented. Keep full sourced next step visible, guide source check not availability, no inferred provider type, no mandatory AI or private query retention. Release remains gated on browser/AT/human validation.

## Phase 8A.1 implementation

Default compact header: brand, Dawn Assistance (situation section), independent Calm View, System/Dark/Light cycle, Menu. Menu contains existing secondary navigation, language where supported, and accessibility settings; all prior display choices and reset behavior persist. Small/large-text screens may wrap rather than shrink touch targets. Skip link is focus-only. Screen spacing is reduced without removing essential emergency, scope, source or preparation information. Phase 8A.2 map interaction redesign is explicitly excluded. Development candidate pending real-browser and safety acceptance.

## Phase 8A.2 map-first and browse-first interface

This intentionally supersedes the Phase 3 explicit-action-only map activation rule: first pointer activation selects a place; second activation of the same shape navigates to its existing next route. The explicit action remains available, and keyboard activation selects and focuses that action. Reviewed selections use brighter gold and dashed borders; uncovered selections retain their neutral fill and receive a gold outline, so selection cannot imply guide coverage. Where exactly one existing county guide is mapped, Continue opens that guide directly (including the Atlanta city-only caveat); zero/multiple guides retain the geographic route and list choices. No new geography is implied. Existing map panels precede filters and guide results in DOM order; text navigation and a complete no-JS guide list remain. Finder opens in browse-first mode with Dawn's native disclosure closed unless requested via `#guide`; emergency routes and scope warnings stay visible. Universal discovery keeps its US scope visible while optional explanation is expandable. No production release authorized.

## Phase 8B implementation

Canonical home uses a short intro, single ZIP entry, compact Dawn link, independent map/guide disclosures and visible topic grid; longer educational/share/feedback content is optional. Shared screen design tokens refine 24 styled routes. Finder/map/discovery behavior remains Phase 8A.2; no change to protected data or urgency. See DESIGN_SYSTEM.md and PHASE8B_TEST_RESULTS.md. Browser and human acceptance remain mandatory; this is a demonstration candidate.

## Phase 8D boundary

Research and publication are separate. Stage regional services and independently evidenced county placements outside website, reuse stable IDs and preserve original public aliases. Existing guide data and map geometry stay immutable. Candidate data cannot be assumed reviewed/public; new geographic publication requires approved additive baseline and routing migration plus safety/accessibility acceptance.

## Phase 8E geographic expansion
Separate geographic catalog/shape availability from reviewed guide and provider eligibility. Generate county equivalents from authoritative Census data and load only state-specific geometry; preserve state, county and existing guide routes. Stage all new data offline and retain source provenance. No new polygon activation in the current candidate because the national archive was unavailable. See `PHASE8E_COUNTY_MAPS.md` for the acquisition and acceptance workflow.

## Phase 8F.2
Integrated research workspace and explicit development/production artifacts; see `PHASE8F2_OPERATIONS.md` and `PHASE8F2_TEST_RESULTS.md`. Existing safety and protected data unchanged; no deployment authorized.

## Georgia county guides — 2026-12-31

See [Georgia release](../GEORGIA-RELEASE.md). All 159 Georgia and 67 Florida map and list entries must open matching guides, including via Enter. Preserve pending status and legacy guides. Run node scripts/validate-explore-map.cjs and the manifest stage before release.
