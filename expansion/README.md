# Phase 8D expansion workbench — start here

**This is offline staging, not authorization to publish.** No website file is changed by the expansion CLI. Keep research work outside the GitHub Pages repository. The supplied Phase 8B archive remains the immutable input; the verified prior Phase 8C patch has been restored without importing production-only files. Existing maps, guides, data baselines and release gates are unchanged.

## Repeatable sequence

1. Use `prompts/A-state-infrastructure.md` with the current repository and official Census county data. Generate a sourced county catalog and geometry **candidate**, not a coverage claim.
2. Use `prompts/B-regional-backbone.md` to research reusable national/state/metro programs. First inspect the existing reuse inventory and state draft export.
3. Use `prompts/C-county-research.md` separately for each county; supply the approved regional CSV and catalog. County packages can be produced in parallel. A service may have one definition and many independently evidenced placements.
4. Use `prompts/D-bulk-integration.md` to stage the CSVs. Resolve duplicates and errors before further integration. The CLI does not modify the public site.
5. Use `prompts/E-independent-QA.md` to independently review sources, geographic restrictions, completeness, safety and the proposed migration; map/registry/discovery activation requires separate explicit authorization and a baseline-extension plan.
6. Use `prompts/F-maintenance.md` for stale records and corrections; review shared service once, verify area relationships separately, regenerate affected candidate files.

## Windows examples (PowerShell, from repository root)

Python 3.10+ and Node.js are needed; no Python packages are required for these commands. Use new output directories outside the repository. Replace example paths with actual folder names.

```powershell
python scripts/expansion.py inventory --out "../SSF-research/inventory"
python scripts/expansion.py draft --state FL --out "../SSF-research/florida-drafts"
python scripts/expansion.py stage --package "../SSF-research/regional" --package "../SSF-research/orange" --package "../SSF-research/seminole" --catalog "../SSF-research/fl-map/county-catalog.json" --out "../SSF-research/stage-001"
python scripts/expansion.py stage --previous "../SSF-research/stage-001/database.json" --package "../SSF-research/osceola" --catalog "../SSF-research/fl-map/county-catalog.json" --out "../SSF-research/stage-002"
python scripts/expansion.py maintenance --database "../SSF-research/stage-002/database.json" --as-of 2026-12-01 --days 180 --out "../SSF-research/review-001"
python scripts/phase8d-test.py
```

The supplied Georgia county catalog is accepted directly; all other states require a generated catalog. A missing catalog cannot be replaced by a ZIP code, guessed county ID or proximity. Stage exit 2 means resolve the review queue. Even exit 0 means staged only. A staged directory contains exact inherited records and aliases, reviewed input rows, review queue, candidate areas, metadata-only candidate index and per-county JSON shards. Do not upload it to the site.

## File schemas — three CSVs, UTF-8

Use the exact header in `templates/`. All sheets may have zero or more data rows. A regional or county package may omit an unused CSV, but should have at least one recognized file. Preserve all IDs and GEOIDs as **text** (including leading zeros), do not open untrusted CSV cells as formulas, and export as UTF-8 CSV. Quoted commas, quotes, newlines and BOM are supported. Use `|` for category and keyword lists. No formulas or client details. Blank means unknown or not supplied; do not use invented placeholders as evidence.

### services.csv — one row per service/program (not merely an organization)

- `schema_version`: `1` on every row.
- `service_id`: stable `svc-...` (lowercase letters/digits/hyphens; up to 71 chars following the prefix) or an existing exact `legacy-<SHA256>` from the inventory. Use the same identifier across batches. Never generate a fresh ID for a known service. Legacy hashes identify immutable inherited payloads, not a permanent provider identity across future revisions; adoption preserves them explicitly. Original public `(guide_id,resource_id)` aliases remain separate.
- `organization_name`, `title`: distinguish organization and program. One organization can run separate services. `distinct_service_evidence` records a reviewer-confirmed reason when a name or URL matches another service but these are genuinely distinct. Without it, similar identities are quarantined; exact identity conflicts are always rejected. Legacy adoption requires the inherited name and provider URL to match.
- `categories`: pipe-delimited existing directory category IDs: animals, education, family, food, health, housing, legal, mental-health, recovery, safety, tax, transportation, veterans, volunteer, weather, work. `keywords`: optional pipe-delimited plain-language terms.
- `source_type`, `scope`, `summary`, `next_step`: required public descriptions. Include all significant qualifiers, fees, appointment and intake instructions when known. `eligibility`, `intake_url`: optional explicit qualifications and official intake URL; included in the candidate's next step. Do not guarantee aid.
- `phone`: optional sourced machine dial string (3–15 digits, optional leading +); `phone_display`: display contact including text-only qualifier or extension. Do not add a voice-call number for a text-only service. `email`, `address`: optional public service contact details, not personal information. `provider_url`: official HTTPS public destination; `source_url`: evidence link, may differ from provider URL. No credentials or private query strings.
- `source_checked_on`: actual ISO `YYYY-MM-DD` date of source check; `source_evidence`: concise factual notes supporting fields, not fabricated quotations. Historical guide dates do not automatically establish a new service check date.
- `review_status`: use `draft`, `pending`, or `approved`. Only `approved` rows with recorded `reviewer` and `reviewed_on` can stage. Reviewer/approval must represent real authorized human review; the tool checks field presence, **not** identity or truth. Research agents should return drafts, not self-approve. Dates cannot be in the future; source date cannot follow approval.

### counties.csv — geography approval, not coverage approval

`county_geoid` (five digit Census GEOID), `county_name`, `state_code`, `state_name`, `geography_source` must match the supplied sourced catalog exactly; schema and reviewer fields as above. County existence is independent of service coverage. Existing exact county names in the runtime are reported as possible existing-guide targets; do not create duplicate county guide IDs. City and metro guides can cover partial areas and require independent relationship review.

### placements.csv — one row per service × county

`service_id`, `county_geoid`: reference staged approved service and county rows. `service_area_source`, `service_area_evidence`, `scope_checked_on`: independent official evidence supporting that specific county assignment, including geographic/eligibility restrictions. A statewide official page may support many county rows, but each relationship must be explicit. `review_status`, `reviewer`, `reviewed_on` as above. Physical location is not eligibility. No automatic radius assignment, county inheritance, ZIP boundary inference or propagation across neighbors.

## Generation and updates

`stage` merges only structurally accepted records into a new, outside-repo directory. Identical replays are idempotent; changed approved records and ambiguous matches go to review. For a deliberate correction, retain the same canonical service ID; reconcile all approved source packages and rebuild a fresh staging snapshot rather than editing stored JSON or advancing review dates automatically. Keep old snapshot and reviewer rationale. The workbench does not activate public records, update emergency routing or replace original baselines. No network requests, no new backend, no scheduled crawls. Manual independent evidence review remains essential.

The original runtime still uses seven resource JS modules, and a finder loads all seven to support its current cross-guide selection model. Candidate shards are a **migration-ready output**, not a live lazy-loading change. Before adding public guides: resolve the urgent-language gate, verify real browser/AT behavior, establish additive record-parity checks while retaining original immutable baselines, extend map routing and discovery for new geographic data, test per-guide loading and cross-guide handout lookup, verify explicit emergency/fallback routing, regenerate metadata and list fallbacks, and obtain release authorization. Do not simply paste staged JSON into assets.

## Geography candidate tool

Use the Census Cartographic Boundary File for the selected vintage and appropriate scale; preserve source/license/projection/expected count. Use GDAL `ogr2ogr -f GeoJSON -where "STATEFP = '12'" -t_srs EPSG:5070 florida-projected.geojson <official county shapefile>` (contiguous US example). Supply the projected GeoJSON, not raw longitude/latitude. The offline builder accepts Polygon/MultiPolygon, closed rings, unique GEOIDs, state prefix, expected count, declared source and projection. It records the input hash, names and SVG paths. Verify source authenticity, projection and rendering independently; the tool does not prove the declaration is correct. Alaska/Hawaii/territories need appropriate projections and inset handling.

```powershell
python scripts/build-state-county-candidate.py "../SSF-research/florida-projected.geojson" --state-fips 12 --state-code FL --state-name Florida --expected-count 67 --source-url "https://www.census.gov/geographies/mapping-files/2024/geo/carto-boundary-file.html" --source-vintage 2024 --projection EPSG:5070 --out "../SSF-research/fl-map"
```

The example references the previously documented Census source and known Florida count; confirm the actual downloaded edition. No new Florida geometry was fetched or installed during Phase 8D. Keep geometry loading state-specific; do not add all county paths to homepage.

## Release checklist

- Original 201 file and original 106-guide / 3,487-placement baseline parity.
- Preserve existing public resource URLs and QR destinations exactly.
- All existing and new validation commands pass; independent safety gate reviewed and resolved in authorized pass.
- Separate source review for public claims, eligibility and area relationships; no misleading coverage.
- Real browser/AT/printing acceptance, including mobile and cross-guide selected resources.
- Explicitly approved publication and rollback. No production infrastructure change in this pass.
