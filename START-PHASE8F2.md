# Phase 8F.2 — local testing

This master contains all original Florida research and the website source. Keep it local or private. Do not deploy or serve the master directory. Candidate data is unverified.

For the quickest Windows test, extract the separate Development_Preview ZIP into a new folder. Open PowerShell in that folder (the folder containing index.html), then run:

    py -m http.server 8000 --bind 127.0.0.1

Open http://127.0.0.1:8000/ in a browser. For direct candidate browsing use http://127.0.0.1:8000/research-preview.html. Select Florida and any county, then expand statewide or unresolved groups. Press Ctrl+C in PowerShell to stop. Do not open HTML through file:// because local JSON fetches may be blocked. If Python is invoked as python rather than py, substitute python.

To regenerate from the master repository, open PowerShell in its root and run:

    py scripts/phase8f2.py build --mode development --out ../SSF-preview-new
    py -m http.server 8000 --bind 127.0.0.1 --directory ../SSF-preview-new

The output directory must not already exist. Do not push the preview to public hosting. Production is a separate, pinned baseline; no deployment is authorized. See docs/PHASE8F2_OPERATIONS.md for imports, architecture and release restrictions. The logs in qa/phase8f2/ record the actual earlier test results; browser navigation was blocked. Existing urgent-language and inherited demo assertions are unresolved.

For the next development session, provide the complete master ZIP and new research archives only. The preview ZIP is not the source of truth.
