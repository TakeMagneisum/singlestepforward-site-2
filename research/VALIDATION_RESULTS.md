# Phase 8F.1 — actual validation results

Executed 2026-12-02. Offline infrastructure and candidate ingestion only. No bulk factual verification, public data integration or deployment. Full console output and exit codes are in `qa/phase8f1/`.

| Command group | Result | Observation |
|---|---|---|
| Original-file comparison | PASS | All 1,281 original non-Git files present; 1,277 byte-identical, four documentation-only changes; no runtime/data changes |
| Phase 1 protected baseline, initial and final | PASS | All 201 unchanged |
| `phase8f-test.py` | PASS | 11 fixture check groups, including malformed schema/rows, idempotence, stable IDs, provenance, partial geography, eligibility, assignments, response validation, conflicts, independent reviewer and publication guard |
| `phase8f-audit.py` actual Florida workspace | PASS | 25 source hashes and bytes, 1,047 unique raw/candidate IDs, 13,611 claims assigned exactly once, all drafts blocked; zero evidence and adjudication rows |
| `phase8e1-national-test.py` | PASS | 3,144 identities, 50 new geometry assets, 159 protected Georgia shapes, HTTP under non-root path |
| `phase8e-geography-test.py` | PASS | Florida catalog and synthetic geography tests |
| `phase8d-test.py` | PASS | Offline expansion and synthetic staging; 3,487 protected aliases |
| `validate-explore-map.cjs` | PASS | All geographic routes, fallback and guide simulation |
| `phase7-run.py` | FAIL (exit 1) | 5/7 command groups; nested Phase 5 27/30 passed, Phase 6 7/8 groups; CNAME guard and nested historical copy stale navigation/display templates; Phase 7 source guard also rejects root CNAME |
| `validate-demo-links.py` | FAIL (exit 1) | Existing production CNAME violates demo-only rule; 134 HTML, 2,720 resolved references, zero legacy reference issues |
| `phase8a1-header.py` | FAIL (exit 1) | Header image path assertion on supplied repository tree with nested historical site; no runtime edits |
| Phase 8A2 static/finder | PASS | Map-first and Dawn disclosure |
| Phase 8B static/home | PASS | Homepage static and interaction simulation |
| Phase 8C static/safety/share | PASS | Static education/controls, quick-exit simulation, 3,487 deep links/field parity and share simulation |
| Phase 8C render (generated scratch fixture) | PASS | Three QR SVGs decoded; one-page individual PDF, exact URL QR and source fields preserved |
| `phase7-urgent-review.cjs` | OPEN (exit 2) | Six of eleven probes matched; five prior discrepancies; classifier unchanged |
| `phase4-browser-smoke.py` | BLOCKED (exit 1) | Chromium local navigation ERR_BLOCKED_BY_ADMINISTRATOR |

The CNAME, nested historical directory, HTML, script and other runtime files are present in the input archive and unchanged. These are inherited snapshot conditions, not introduced website regressions. The existing tests were not weakened to accommodate the input. The Phase 7 failure is **not** a passing full regression. Real browser/AT/mobile/native print/hosted/human acceptance remain outstanding. Actual factual truth and program availability were not tested. Phase 8F fixture evidence uses synthetic invalid domains and is not included in the actual evidence ledger.

## Urgent-language review (separate release blocker)

The existing independent test reported five open probes: negated chest pain and suicide prevention training triggered urgent categories; baby stopped breathing, friend choking, and having a stroke were classified ordinary. See `qa/phase8f1/urgent.txt`. Do not change the protected classifier without a separately approved safety review. This small set is not a population accuracy estimate.

## Reproduction

See `PHASE8F1_RESEARCH_OPERATIONS.md`. The actual workspace has `audit.json`, `run_metadata.json`, source manifest and review tables. Ingestion is deterministic for the same data, provider, state, date and assignment size; no network probes. The raw original archive is a separate byte-identical delivery. Full development ZIP omits original `.git` metadata and transient caches; no deployment configuration changed. The tests do not prove authentic source access, source independence, correct semantic deduplication or jurisdiction-wide eligibility. Those remain review work.
