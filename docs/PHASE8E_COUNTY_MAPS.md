# Phase 8E — US county-map infrastructure (development candidate)

**Superseded status:** Phase 8E.1 completed official data integration. See `PHASE8E1_COMPLETION.md` and `PHASE8E1_TEST_RESULTS.md`. The acquisition-blocked description below records the earlier milestone, not the present state.

## Status and scope

The current Census 2025 national boundary ZIP could not be acquired in the execution environment: direct download failed DNS resolution and the secondary download tool failed. This package is a partial geographic delivery, not completed nationwide county polygons. Georgia's original 159 county shapes/names and crosswalk remain unchanged. Florida has a current 67-name/GEOID catalog and text-based routes, not a new polygon map. Other states retain their state-level views. No new providers or reviewed coverage claims have been added. No production activation is authorized.

The original 201-file immutable baseline remains byte-identical. `assets/county-index.js` is a new additive metadata registry, separate from the Phase 1 protected map assets; existing baseline collection/check logic is unchanged. The validator's cache-token expectations were extended for the new Phase 8E scripts, not weakened. Future generated state geometry goes in `assets/maps/counties/`, with separate per-file SHA-256 and identity checks in `validate-explore-map.cjs`.

## Acquire official inputs

1. Download the original **cb_2025_us_county_500k.zip** from https://www2.census.gov/geo/tiger/GENZ2025/shp/cb_2025_us_county_500k.zip (~11 MB). Source page: https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.2025.html . Keep the filename and ZIP bytes unchanged. Inspect the official metadata and source before activation.
2. Optional but useful: download the original **county_adjacency2025.txt** from https://www2.census.gov/geo/docs/reference/county_adjacency/county_adjacency2025.txt . Source page: https://www.census.gov/geographies/reference-files/time-series/geo/county-adjacency.2025.html . Do not open/save in a spreadsheet application before import. The original format and IDs matter.
3. Upload both inputs and the latest development ZIP for assisted generation, or follow the offline commands below. No map API, runtime remote geometry or credentials are needed.

## Build procedure

From the repository root, in a Python environment, install offline engineering dependencies (not browser dependencies):

```sh
python -m pip install -r scripts/requirements-county-maps.txt
python scripts/phase8e-geography-test.py
python scripts/build-us-county-maps.py build ../cb_2025_us_county_500k.zip --acquired YYYY-MM-DD --out ../ssf-pilot --states FL TX NC CA IL
```

Replace `YYYY-MM-DD` with the actual date the file was acquired. Use a fresh output folder **outside** the repo. Validate inventory, manifests, source hashes and visual renderings before proceeding. If all five succeed:

```sh
python scripts/build-us-county-maps.py build ../cb_2025_us_county_500k.zip --acquired YYYY-MM-DD --adjacency ../county_adjacency2025.txt --out ../ssf-national
python scripts/build-us-county-maps.py patch ../ssf-national --source-reviewed --out ../ssf-map-patch --states FL TX NC CA IL
```

Omit `--adjacency` if not supplied. If adjacency validation fails, build polygons without it and investigate matching geography separately. The generator refuses incomplete national sources, invalid identity/geometry, and 2025 count or Connecticut planning-region mismatches. Its patch operation refuses historical QA fixtures, unreviewed invocation, mismatched per-state hashes or inconsistent geometry/metadata. The `--source-reviewed` flag is an explicit human declaration, not automated proof of provenance. It must not be supplied until the source and output are reviewed. A blocked state is isolated in the manifest; select successful states explicitly for a patch. Copy the patch into a development candidate only, then run all tests and inspect in a real browser. After pilot acceptance, repeat patch with no `--states` to stage every successful US/DC candidate, including the pilot. Georgia is not regenerated. Territory candidates remain offline; existing Puerto Rico routes are unchanged. Reuse a matching source vintage for adjacency; the implemented parser is for 2025.

### Geometry policy

National 1:500,000 Census generalized cartographic polygons are the proposed source; use source-derived counts, not a historical national total. Project contiguous states to EPSG:5070, Alaska to EPSG:3338, Hawaii to a local equal-area projection, territories to local equal-area projections. Transform each state to a common SVG viewBox; retain polygon islands and interior rings. No independent boundary simplification; adaptive coordinate quantization from 2 to 8 decimal digits in SVG coordinates, with per-ring, polygon and multipolygon validity checks. Preserve common coordinates when shared input vertices coincide. This does not establish full cross-county topology equivalence, cadastral accuracy or current service areas. Source geometry and visual review remain essential. Generated files include local source provenance, raw input ZIP hash, original CRS, generated hashes, state-level counts/size/elapsed time, per-state catalogs and draft county CSVs. The source bytes must be supplied before real generation can be verified.

## Runtime navigation

`explore-map.html?country=US&state=FL&county=12095` is an example of the generalized route. A county name/GEOID must belong to the selected state. The homepage uses the compact catalog, not every state's geometry. Map views lazy-load only the selected state's JS geometry. On missing or incomplete geometry, use the county directory; state-only fallback remains for jurisdictions without a catalog. State/County Back/Forward, selected area, open action, focus/keyboard behavior and direct single-guide action reuse the existing Georgia interaction model. Existing guide ZIP hints are not a nationwide postal crosswalk. No new city/ZIP relationships have been invented. Crosswalk generation accepts only exact county-name and same-state declared county guides, not city or metro proximity. Georgia's reviewed Atlanta city caveat is preserved. Florida's existing Volusia County guide is linked; Orlando city and other Florida city guides remain available at the state level, not represented as complete county coverage. A selected county with no guide has prepared official-local-service search terms, 211, discovery categories and preparation links. Prepared search is user initiated; only county/state name is included, not personal situation. Other state guides are explicitly not local county coverage. No additional external automatic runtime requests.

The current 67 Florida names are manually transcribed from the Census January 1, 2025 TIGERweb table https://tigerweb.geo.census.gov/tigerwebmain/Files/acs26/tigerweb_acs26_county_2025_acs25_fl.html . The catalog's SHA-256 is a digest of the local transcription, not a hash of the web page or official boundary ZIP. Source accessed 2026-12-01. Before map activation verify the official national archive matches this catalog. The included Central Florida adjacency excerpt contains all 17 directed outgoing edges for Orange (12095), Osceola (12097), Seminole (12117) from the official 2025 file. Zero length means point contact; borders can be water. This is not the full national adjacency file.

## Research workflow

Use the Florida research kit outside the website repo. Its county template records remain `draft`, with blank reviewer and verification date; no new services or placements. The existing Phase 8D 158 Florida service candidates are copied as inherited drafts only, not newly verified. Reuse them to investigate the three-county cluster; require explicit service-area evidence before placing in a county. The statewide `counties.csv` and per-county templates are alternative scopes; select the relevant packages rather than treating them as separate verified records. Phase 8D `scripts/expansion.py stage --catalog` accepts the Florida geography catalog (see CLI help). Geometry and adjacency do not establish provider eligibility. Continue with verified evidence, staged CSV import, independent review and separate publication.

## QA and release boundaries

Run `python scripts/phase7-run.py`, `node scripts/validate-explore-map.cjs`, `node scripts/phase3-interactions.cjs`, `python scripts/phase8e-geography-test.py`, `node scripts/phase8c-share.cjs` and `python scripts/phase8d-test.py`. Run the independent urgent-language gate `node scripts/phase7-urgent-review.cjs` separately; do not bypass or change protected data to obtain a passing result. Existing urgent discrepancies and real-browser acceptance remain release blockers. The supplied baseline is a demo/noindex candidate with no CNAME, preserved as supplied; do not use the full ZIP to replace an unrelated production configuration. Changed files are relative to the repository root, no deletions required.

Historical test data: installed Basemap `UScounties` NOAA-derived shapefile, exact source vintage unverified, used only as an offline test fixture. It contains outdated county equivalents (e.g. Connecticut), so it cannot establish current coverage. The inventory in `qa/phase8e-historical-inventory.csv` documents this engineering test only. No historical geometry asset or fixture index is included in the delivery. For the optional fixture navigation test, set `SSF_HISTORICAL_FIXTURE` to an external generated fixture bundle (manifest must declare fixture=true). Results are simulated, not browser visual acceptance.
