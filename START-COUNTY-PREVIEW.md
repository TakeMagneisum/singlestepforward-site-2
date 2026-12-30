# Open the updated Florida map
Extract this complete private repository and open **START.html** at its root. You can also open local-preview/index.html to begin from the updated homepage. The root index.html remains the pinned original production source.

Click any Florida county on the map once, or use the county list. This opens a county resource page. Volusia has an additional link to its existing guide. The warning triangle is in the upper-right corner of each unverified resource card and links to the status key. The 335 directory placements and 221 organization-name leads from the prior review remain visibly unverified. Unsafe and unresolved candidate contact details are withheld. Cards for other areas retain the existing navigation and any existing guides. Original resource fields and production integrity hashes remain unchanged.

The included local-preview folder is a generated preview. Rebuild from the repository root into a new folder outside the repository:
    
    python scripts/build-county-preview.py --out ../ssf-county-preview

Or use py in Windows. Serve only the resulting preview folder for HTTP tests. Do not serve or upload the master repository. It contains private research files. Automatic deployment has been removed from this private archive; the original workflow is retained at reference/production-metadata/static-before-county-preview.yml. Do not restore it or push the master to a public repository.

The previous raw development build remains available for private historical analysis and is separate from the new filtered county preview. No new release authorization is implied. No live website deployment was performed.

## Verification

Automated DOM simulation exercised direct clicking and Enter for all 67 Florida county shapes, all 67 county page routes, 556 new resource cards, 3,487 prior resource placements and the existing finder/map/handout regressions. Existing guides remain accessible. The new card UI does not promise that hours, numbers, availability or eligibility are accurate. The mailbox links only draft email. No incoming-mail automation is connected. Actual layout, real-browser mobile/desktop interactions, translations, accessibility and factual verification remain pending.

The original demo link checker reports the same pre-existing active CNAME warning in both the supplied master and this master. The built local-preview omits CNAME. The 201-file protected data baseline, data validator, original map validator and ledger validator passed. HTTP requests through a non-root project path passed for all 67 county URLs and relevant assets. The auto-deployment workflow is archived, and the original CNAME remains in the pinned source for integrity.
