# Unified county guide preview

The existing finder page, guide.js, sharing, handout and urgent routing now handle the minimized Florida data as 67 additional guide routes fl-GEOID. No raw candidate contacts, inferred URLs or private data have been added to the preview. Name-only leads have no provider links; their QR and share links point to their own SSF cards. Directory referrals use the five retained directory URLs, accurately labelled as directories. All 556 placements remain pending. The previous Volusia guide is preserved as a separate original edition; its access remains available from the county guide and original directory list.

Gold means a browsable guide. All 67 Florida county shapes share the existing has-guides gold class and open find-help.html?area=fl-GEOID. Other states preserve their existing coverage. A gold county is not evidence of verification. Actual record provenance and production hashes stay unchanged. Existing individual source-check fields govern source-checked indications; the prior guide review date alone never removes a warning.

Run from the private master root, with an output path outside the repository:

    python scripts/build-county-preview.py --out ../ssf-unified-preview
    python research/county-preview/extra.py . ../ssf-unified-preview
    python research/county-preview/share-test.py . ../ssf-unified-preview
    python research/county-preview/handout-test.py . ../ssf-unified-preview
    python research/county-preview/http-smoke.py ../ssf-unified-preview

From the generated preview directory, run node /path/to/master/research/county-preview/route-test.cjs.

unified-tests.txt, share-tests.txt, handout-tests.txt, http-tests.txt and route-tests.txt record current executed checks. test-results.txt and check-prior-version.cjs.reference preserve prior phase evidence only. No full browser or assistive technology acceptance or factual re-verification occurred. Preview links and QR encode the current preview host, and local file URLs will not be reachable on another device. Do not publish this private archive. Automatic deployment remains archived.
