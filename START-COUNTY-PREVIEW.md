# Open the revised Florida guides

Extract the complete private repository and open START.html at the root. For a homepage-first experience open local-preview/index.html. The root index.html remains the pinned original source. The companion ready-to-open preview ZIP contains the same updated site without master research and development files.

All 67 Florida counties appear gold. Gold means the resource guide can be browsed; card-level verification is separate. Click a county or use the county list to open the normal finder. All cards support existing topic browse, ordinary situation search, details, copy card/link, QR, print/PDF, sharing and print-sheet selection. Provider contact/website buttons appear only when the relevant information exists. Name-only leads retain the SSF resource deep link and QR. The current warning triangle is always visible on every card without a recorded service check. Printed and shared text retains the verification status and independent confirmation guidance. Existing guide provenance and all 201 original protected data files are unchanged. In the preview, no additional candidate phone numbers, street addresses, hours or unconfirmed provider URLs are exposed.

The prior Volusia guide remains accessible as an original guide. Other states retain original available guide coverage. On a local machine, QR and copy links point to the preview address, which may not resolve externally.

Rebuild by running python scripts/build-county-preview.py --out ../ssf-unified-preview from the repository root. Use py instead of python in Windows if necessary. Serve only the generated preview folder if using an HTTP server. Do not serve the private repository. Automatic deployment remains archived. No release authorization is implied.

## Test evidence

- Original protected baseline, 201 files, passed.
- Actual finder bootstrap from all three HTML entry points and representative routes passed.
- 67 Florida shape routes, gold classes, pointer and keyboard selections passed in simulation.
- 173 guide editions / 692 urgency combinations exercised in finder simulation, 4,043 resource placements including 556 new pending cards.
- All 4,043 shared deep links unique. All 556 new cards have portability controls; both record types exercised copy, QR, share, print and actual PDF generation.
- Both new card types selected together for the print sheet, including name-only link fallback.
- Local HTTP project-subpath smoke passed for county routes.
- Browser rendering, physical-device QR scanning, accessibility, actual mail delivery, and factual verification are pending. The baseline CNAME checker warning is unchanged; the generated preview excludes CNAME.
