# Phase 8D validation report — 2026-12-01

Development candidate; no production authorization. Uploaded 8B ZIP is the input; prior 8C patch restored as described in PHASE8D_EXPANSION_READINESS.md. No production-only files added. All original active 8B files retained.

| Check | Actual result |
|---|---|
| Original protected byte baseline | 201/201 unchanged |
| Original record parity | 106 guides, 3,487 placements unchanged |
| Phase 7 regression suite | 43 inherited checks, 7/7 command groups pass |
| Finder HTTP route smoke | 318/318 route responses, inherited suite |
| Phase 8A/B static and disclosure tests | Pass, 26 styled routes |
| Phase 8C static, Quick Exit and sharing simulation | Pass; 3,487 exact distinct links, original public field parity |
| Future email/provenance copy | Pass, synthetic fixture |
| New expansion pipeline | Pass: exact roundtrip, parallel packages, idempotence, replay, malformed/ambiguous/draft/geography rejection, evidence/alias preservation, staged map synthetic test, path guard, scale tests |
| Individual card SVG/PDF QR render/decode | 4/4 pass |
| Existing multi-card PDF QR render/decode | 15/15 pass |
| Independent urgent classifier | Exit 2, 6/11 probes matched, five discrepancies unchanged |
| Real browser | Chromium launches, local page navigation blocked by ERR_BLOCKED_BY_ADMINISTRATOR; no computed layout, AT or native mobile feature verification |

Raw logs: `qa/phase8d-*.txt`. Current original release safety gate remains open; explicit separate approved correction required. No live deployment or independently verified new service claims. Synthetic approvals, places, provider URLs and scaling records created in temporary directories only. No synthetic public resource added. Existing demo CNAME rule remains enforced; uploaded demo archive contains no CNAME. Do not overwrite a live CNAME or treat demo CI as a production release gate. The prior 8C report remains as historical evidence. Candidate data is ready for research and staging; activation remains a separate migration after review.
