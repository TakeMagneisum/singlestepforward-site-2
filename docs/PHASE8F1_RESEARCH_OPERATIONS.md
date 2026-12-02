# Phase 8F.1 — distributed research ingestion and verification

**Development-only. No source access, publication approval, deployment or production migration.**

## Architecture decision

Extend the existing Phase 8D `scripts/expansion.py` workbench rather than replace it. The new `scripts/research_ingest.py` imports external research into an external workspace and reuses the existing catalog, stable legacy registry, hashing, schemas and path guard. It does not write to the website, network or staging registry. `scripts/expansion.py stage` remains a separate approval-gated offline process. No production website, resource, classifier, geometry or runtime files were edited. New Python tools use the standard library and the existing Node-based legacy export; no AI, database or paid API dependency.

The source ZIP has a root `CNAME`, an auto-deployment workflow on main, a nested `singlestepforward-site` copy and Git metadata. Keep research outside **every** site repository. Do not push this development package to a production-connected branch. The supplied configuration and nested copy were preserved, not activated. The deliverable omits `.git` metadata (remote/history/index) and transient Python cache files; retain the original ZIP as rollback reference. Apply changed files to an isolated clone or local folder. GitHub Pages publishing the whole repository is why a subdirectory is not a privacy boundary.

## Initial Florida ingestion — 2026-12-02

25 CSVs, 1,047 raw research rows, 1,047 exact-normalized candidate groups, zero exact repeated normalized groups in this batch. This does NOT mean 1,047 distinct services. 4,794 duplicate-review links (individual matching bases, not unique duplicate pairs); 127 candidates match at least one existing legacy record on a heuristic, all 127 also match the 158 Florida inherited draft groups regenerated in memory using the same scope as Phase 8D. Existing legacy registry: 106 guides, 3,487 placements, 2,108 exact-content groups. No legacy ID replaced. Existing national and regional records were included in comparison.

67/67 Florida counties have at least one explicitly named candidate (including enumerated regional additions); 53 rows use the exact all-67 statewide phrase, producing 3,551 statewide candidate relationships. These are candidate claims, not verified eligibility. Total candidate geographic relationships 5,548; 4,862 named/explicit regional/statewide rows exported in the compatible draft placement sheet. Qualified, partial, municipality and ZIP-specific rows remain in `candidate_geography.csv` only. No adjacency or address inference. County-level named candidate counts range 9–46; Charlotte and Collier have 9 each. Coverage does not establish category completeness or sufficient local capacity. No county has newly verified placements.

465 higher-risk and 582 standard-risk candidates; 13 claim types per candidate, 13,611 review items; 48 assignments (24 high and 24 standard), 20 max high-risk and 25 max standard; last groups smaller. 3,090 structural/review flags: 1,047 unverified eligibility claims, 880 possible combined-service names (broad heuristic, many false positives), 679 missing/unknown field flags, 379 qualified/unresolved geography flags, 84 unmapped category flags, 21 ambiguous phone flags. Counts are flags, not distinct records or confirmed errors. Zero independently verified claims, zero approved candidates.

## Operator steps (Windows PowerShell or other shell)

1. Extract the repository ZIP to an isolated folder. Extract the research workspace ZIP to a **different sibling folder**, never inside the site. The original archive is provided unchanged separately. Preserve snapshots; restrict access if a future batch contains sensitive material. Run commands from repository root; Python 3.9+ (tested 3.13) and Node are required. Use normal Python, not `-O`. No network required for ingestion, tests or evidence imports.
2. Verify the supplied workspace:

```sh
python scripts/phase8f-audit.py --workspace ../SSF_Phase8F1_Research --archive "../SSF_Phase8F1_Original_Research.zip"
```

3. To reproduce ingestion into a NEW external directory (adjust paths; workspace already supplied):

```sh
python scripts/research_ingest.py ingest --archive "../SSF_Phase8F1_Original_Research.zip" --provider Gemini --state FL --size 25 --date 2026-12-02 --out ../SSF_FL_rebuild
```

For new ingestion omit `--date` to use current local machine date. The explicit historical date above is for reproduction, not a current source-check. Multiple `--archive` flags share provider attribution; multiple `--source "Gemini=../a.zip" --source "Claude=../b.zip"` flags preserve separate provider attribution. Existing directories are refused. Same-provider identical file/member content within the run is idempotent; same source from a different provider preserves separate provenance. Use a fresh workspace for another state or schema. Do not overwrite a reviewed workspace; this version does not migrate existing verification history when rebatching. Maintain separate snapshots and explicitly map claim IDs in a later migration. The input adapter expects the exact 14-column research header, UTF-8 or UTF-8 BOM; alternate formats need an adapter and original archive preservation. ZIP input only. Country-specific administrative models, international telephone normalization and complex geography wording are not implemented. Non-FL US state catalogs can be selected when present; not field-tested with another state. Exact statewide recognition requires explicit all-counties phrase. Other statewide wording, nested parentheses, unnamed regions, connector routes and scope qualifications remain review-required. Never treat `regional_named_claim` or `named_county_claim` as verified full county coverage. Review the original phrase before any promotion.

4. Begin with a pilot of one assignment. Each folder contains `identities.csv`, `blind_claims.csv`, `claims.csv`, `geography.csv`, `response.csv`, `README.md`. For independent-first review, upload identities and blind claims only initially, then upload remaining files for comparison. Do not upload the repository or other providers' responses. The assignment README is the master prompt; continuation prompt included. For a true blind pass, do not upload the entire assignment ZIP to the agent until independent observations are recorded. A full assignment has up to 325 claims; split the work into smaller claim slices when the agent cannot provide sourced evidence within its context. Re-run ingestion with `--size 5` in a separate pilot workspace if smaller batches are desired. Never mark inaccessible or unchecked claims as supported. Each additional agent uses a distinct reviewer identifier. Do not reuse another agent's evidence as independent sourcing.
5. Save the returned CSV outside the repository and import:

```sh
python scripts/research_ingest.py receive --workspace ../SSF_Phase8F1_Research --response ../returned_verification.csv
```

Repeat `--response` for multiple files. Repeated identical responses are ignored. Keep original response files separately; `evidence.csv` is the accepted append-style ledger and `evidence_index.csv` supplies stable evidence IDs. `response_rejections.csv` reports the most recent import; save it with the returned original before the next import. The parser checks assignment membership, status, required supporting fields, dates and reviewer identity string, not factual truth or actual reviewer authentication. Malformed file encoding/header can require operator repair or rerun. Back up workspace before writes; this is a single-operator filesystem tool, not a transactional multi-user database. Do not run concurrent receive/adjudicate operations.
6. Review discrepancies, especially contradictions and same underlying source. URL/domain counts are heuristics; separate URL or model does not prove separate underlying evidence. Exact observed-value difference can flag harmless paraphrases; semantic adjudication is required. A separate reviewer inspects original sources, fills a COPY of `adjudication.csv` header with claim ID, decision (supported, contradicted, partially supported, unresolved, needs specialist), reviewer ID distinct from evidence reviewers, rationale, reviewed_on and pipe-delimited evidence IDs. Import with:

```sh
python scripts/research_ingest.py adjudicate --workspace ../SSF_Phase8F1_Research --review ../adjudicator_return.csv
```

Adjudication is claim-level staging, not publication permission. Conflicting evidence remains visible even if one adjudication is recorded. High-consequence ambiguous claims require qualified/human review, current primary evidence, and explicit service/placement decisions. Multiple conflicting adjudications are retained, not silently resolved. There is deliberately no automated approval/export/publish command. Do not edit draft flags to bypass Phase 8D. Any eventual public integration must independently establish service existence, current contact, eligibility, scope, source dates and evidence; require human approval and a separately authorized additive registry migration.

## Data dictionary and workflow boundary

| Output | Purpose |
|---|---|
| raw/ | Byte-exact originals, stored under SHA-256 directories |
| manifest.csv | Input file and archive hashes, batch ID, source provider, name, ingestion date, parse status, row count |
| original_rows.csv | Row ID, original physical starting line (header line 1), original JSON values, reported check date and provenance |
| normalized_candidates.csv | Whitespace-normalized candidate fields, category mapping, risk, original service area qualifier and blocked status |
| record_service_links.csv | Raw-row to candidate relationship; retains all provenance even where exact groups repeat |
| services.csv, counties.csv, placements.csv | Existing Phase 8D schema-compatible drafts; no verified date, evidence or approval; not a ready staging import |
| candidate_geography.csv | All scoped candidate county relationships; original wording preserved |
| coverage.csv, county_category_coverage.csv, category_coverage.csv | Named, statewide and qualified geography/category inventory; no verified coverage |
| duplicate_review.csv | Candidate pair/basis links; exact normalized repeats identified separately; broad domain/org matches can represent distinct services |
| issues.csv, issue_summary.csv | Structural flags and conservative review reasons; missing is never invented |
| claims.csv, review_queue.csv, risk_summary.csv | Claim types, candidate value, source pointer, risk, interval, not checked status; 30-day availability/cost/time-sensitive, 90-day high-risk and contact/eligibility/scope/intake, 365-day stable descriptions as starting policy, not a freshness guarantee |
| assignments/ and assignments.csv | Portable batches with source comparison and blind-first mode, unassigned status |
| evidence.csv, evidence_index.csv | Tier 2 responses, supporting sources, access date, uncertainty and independent/candidate source origin |
| discrepancies.csv, verification_dashboard.csv | Tier 2 response coverage/conflict summary; no approval inferred |
| adjudication.csv | Tier 3 decisions with reviewer and referenced evidence; no public activation |
| audit.json, dashboard.csv, run_metadata.json | Initial snapshot, counts, processing settings, tool/catalog hashes; dynamic verification counts separate |

CSV files are untrusted text. In spreadsheets, import fields as text and disable external links/macros/formula evaluation; original strings are intentionally not mutated for formula safety. Use a text editor or CSV reader for untrusted inputs. Dates supplied by AI remain `reported_date` and are never copied to `source_checked_on`. Candidate IDs are deterministic fingerprints of normalized discovery content (excluding reported date, source and uncertainty); they are not final organization/service IDs and will change when material candidate content changes. Existing IDs are immutable; uncertain merges require a reviewed alias/canonical decision. Current duplicate detector is heuristic exact keys, not semantic/fuzzy identity resolution. Current claim model tracks a service-area claim with associated candidate GEOIDs; later verified placements require independently supported scope for each geography, not simply a blanket claim. `availability`, `application_process`, and `time_sensitive_conditions` begin blank and require discovery. Cost and income rules need current evidence. Source excerpts are not fetched by this tool. Do not mistake an empty evidence or discrepancy table for verification success.

## Tests and release gates

Run `python scripts/phase8f-test.py`, `python scripts/phase8f-audit.py --workspace ... --archive ...`, existing Phase 7/8 tests, and preserve original baselines. See `PHASE8F1_TEST_RESULTS.md` and `qa/phase8f1/` for actual outputs. Production CNAME and nested legacy site cause known inherited test failures on this supplied snapshot. Browser policy blocks local navigation; five urgent-language discrepancies remain. No production deploy, actual accessibility/browser acceptance, factual verification, or active monitoring.

## Phase 8F.2 recommended sequence

1. Keep raw originals immutable. Make workspace backup. Select a small 5–10 service pilot covering emergency, medical, shelter, legal, utility/food, and a partial-county example. Test the manual independent-first upload workflow and response ingestion with two different agents. Measure claims/minute, evidence quality, unsupported statements, cost and reviewer load. Treat agreement as triage, not evidence.
2. Adjudicate pilot with a separate reviewer. Resolve duplicate candidates and shared provider sources; build an explicit organization/service alias table and evidence-backed service/placement decisions. Reject or narrow unsupported eligibility. Develop per-placement verification and durable multi-batch history migration before nationwide scaling.
3. Verify statewide backbone selectively. Avoid checking the same statewide service separately in every county when one authoritative source establishes scope, but verify exceptions/affiliate availability separately. Prioritize direct contact, application and eligibility, then named counties with smallest research depth and missing categories. Use review queue, not number of AI responses, as throughput metric.
4. Scale batches only after successful pilot. Use multiple independent providers where they add evidence, not necessarily all 48 assignments twice. Maintain separate Tier 2/Tier 3 identities, review rejected rows and source overlaps. Recompute review queue and coverage on accepted evidence. Require human and specialist approval for high-consequence claims.
5. Plan later publication separately: approved stable services, individually justified placements, additive resource registry and shard loading, regression baseline migration, safety review, actual accessibility/browser/print/hosted acceptance, explicit release authorization.

## Future live edition (design only)

Add optional external collectors that write immutable observations to the same provenance and claim schemas: official site content hashes/changes, public organizational announcements, temporary events, disaster aid, funding and closures. Store retrieval timestamp, source identity, original observed content/hash, expiry, geographic scope, and prior-version link. Change detection creates review tasks, never automatically changes public data. Treat stale or inaccessible sources distinctly. Social posts may be secondary leads, not primary evidence for eligibility; no scraping or personal-data collection in this phase. Add rate limits, source terms review, emergency-alert expiry and manual approval before any live publication. Keep collectors outside portable core, with no accounts/APIs required for visitors or offline processing. No live monitoring implemented.
