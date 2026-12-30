# Single Step Forward · county browsing preview
December 30, 2026 · Private development copy

Unzip the companion preview and open START.html in a browser. Keep the folder intact. Orange County opens first. Try Change county, the county list, a county with an existing guide such as Volusia, and an area outside Florida. The key lives in review.html. Try the email draft, then discard it. Links to outside directories leave SSF.

The map keeps the existing national catalog. Florida is the first state with new county research cards. Other counties retain any existing guides, discovery tools and an invitation to contribute. Map coverage counts and guide labels refer to the original guide collection. Neither represents audited service availability.

Every Florida county gets five statewide directory entry points with a county-specific organization label where available. These are 335 placements of five URLs. The optional lists add 221 organization name placements from the private Florida review. No new candidate phone, street address, local website, hours or intake instructions were imported. Directory sources may display their own information. The private candidate dataset contains unresolved routing problems. Warnings alone cannot make those contacts suitable for referral.

The included preparation script documents the selection process, using the earlier private review exports in a sibling working directory named deliver. Run from the parent of kit only in a disposable copy to regenerate kit/FL.json. It selects explicit named county relationships in the remaining review queue with at least one substantial source extract, applies program and organization exclusions, and deduplicates names within county. These filters are heuristic. Inspect names and associations individually before any public use. The original research exports are excluded.

A guide date describes a collection. Only the service field sourceCheckedOn triggers the service-source label. None of the existing 3,487 guide placements supplied that field in the renderer test. A source date is not proof of correctness. Before accepting future feeds validate date, provenance, scope and authorization upstream. The status component cannot authorize publication. It does not change the original evidence records. Existing published guide contact details are preserved, without a new factual review.

Email links open a draft with place and reference when an email client is configured. No message has been sent. Inbox delivery, automated review, moderation, scheduling and publication are outside this build. Treat incoming links and sender claims as untrusted. Confirm changes independently before updating the record. Withhold disputed contacts pending resolution.

## Rebuild locally

Use the original December 30 repository with Python 3.11+ and Node. From its parent, with repo and kit side by side and fresh output paths, run

```sh
(cd repo && python scripts/phase8f2.py build --mode production --out ../base)
python kit/build.py base preview
(cd preview && node ../kit/check.cjs)
python kit/extra.py repo preview
```

The first command creates a local baseline. The overlay checks baseline hashes, excludes CNAME, copies only pinned assets and adds the preview. changed/ contains the generated differences for inspection. Keep these outside the live repo. Do not push to main or upload either archive to a public host. The original production manifest and validation gates remain untouched. Changes require separate integration, new integrity review and release approval.

## QA

See test-results.txt. The original map, finder, handout and share simulations passed in staging. extra.py adds status and feedback assertions to the finder and a county-panel check to the map test in memory. check.cjs runs the shipped scripts in HTML order, checks every Florida card, distinct IDs, email references, warning text, key links, Georgia fallback and clearing. No live service verification was performed as part of this UI change.

Before release test mobile and desktop rendering, browser history, keyboard focus, dark and high contrast modes, assistive technology, print/PDF layout, Spanish localization and actual mailbox delivery. The new copy is English. Chromium was unavailable for visual QA. No deployment was performed.
