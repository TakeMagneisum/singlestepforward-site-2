# County preview source and tests

See ../../../START-COUNTY-PREVIEW.md from this directory. The builder applies the overlay to a hash-pinned baseline outside the repository. FL.json is the minimized prior review dataset (five directory referrals per county and 221 organization-name leads). It is not a verification ledger. prepare-florida.py documents selection from the earlier private review exports and is not required to build the site. The raw data and evidence stay private.

The preview intentionally does not import unconfirmed phone numbers, addresses, hours or provider URLs. Directory links are shared entry points. All placements must be individually verified before a stronger status can be used. The new guide card layout has the status in the heading's right edge and uses the existing resource-card styles. The sourceCheckedOn field is used only for service-level source-check indications and must be independently validated before any future publication.

check.cjs tests the actual county renderer and routes; extra.py extends original regression simulations without altering their original files. test-results.txt records the actual runs. Baseline source checks and the pre-existing CNAME warning are documented in qa/county-preview. No Chromium rendering or actual mailbox delivery was verified. No deployment is authorized.
