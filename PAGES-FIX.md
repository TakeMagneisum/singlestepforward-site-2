# SSF GitHub Pages deployment repair — December 30, 2026

The Pages settings show GitHub Actions as the source, with the old demonstration workflow last deploying 28 days ago. The accepted updated homepage worked locally. The legacy workflow checks old source hashes and then attempts a development-mode build. Overlaying the accepted release on the older master reproduces 14 content mismatches in that old check. The QA-only workflow is not a replacement for deployment.

## Install the patch

1. Keep a backup of the existing checkout. Extract this ZIP into its root, where index.html and .git are located. Allow replacement of .github/workflows/static.yml if it already exists. Make sure all three patch files appear in GitHub Desktop under Changes: .github/workflows/static.yml, deployment/build-pages.py, deployment/public-files.json. This is a patch; do not extract it into assets or into local-preview.
2. Commit and push the patch to main. A commit by itself will not deploy. This intentional manual release gate preserves the earlier no-deploy instruction.
3. Leave Settings > Pages > Source set to GitHub Actions. The existing custom domain DNS check was successful; do not delete the domain, CNAME, .git, or the whole .github directory. Do not change the source to branch/root while the repository still contains private research.
4. Open Actions. Choose **Deploy SSF approved website to Pages**, select Run workflow, select main, and select Run workflow again. This is the deliberate action that requests the public deployment of the accepted release. The older **Demo Phase 7 baseline and offline QA** workflow is separate and may fail against the old source baseline. Its result is not the deployment result. The new workflow checks its own exact release manifest before uploading an artifact.
5. When the build and deploy jobs turn green, refresh the online Florida map. Gold should mean browsable county coverage; individual cards retain their verification warnings. If jobs remain queued, the workflow has not started on a GitHub runner. If the validation step reports CONTENT MISMATCH or a missing file, restore that website file from SSF_GitHub_Root_Release_Candidate.zip rather than weakening the manifest.

## What changes

- Replaces the old Pages deployment workflow with a manually triggered workflow limited to this repository and main branch.
- Copies only the previously accepted 228 static website files, including .nojekyll, validated against pinned byte hashes and file sizes. Known line-ending variants are normalized only when an exact hash match proves the original bytes.
- Builds outside the checkout, uploads only that output, and requires a successful build before deployment.
- Leaves all old QA, research, original protected baselines, search-engine safeguards and approval status intact. The private master is not a deployment source. A public repository itself can still expose historical/private files even if they are not served by Pages; keep that repository private or clean it separately before release. This patch does not remove repository content or history.
- The manifest deliberately fails closed when website files change. Revalidate and produce a new manifest for each subsequent accepted release.

## Executed verification

A local overlay of the approved release and original private master passed staging: all 228 public files were copied byte-for-byte, the private research sentinel and unlisted asset were excluded, and no CNAME was staged. A known CRLF line-ending variant was restored successfully. Both tampered and missing input files were rejected before producing a stage directory. Actual GitHub-hosted runner, upload and deployment have not been executed by the assistant.

GitHub's documented workflow: https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages
