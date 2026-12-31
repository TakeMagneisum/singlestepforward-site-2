#!/usr/bin/env python3
"""Stage only the byte-pinned, accepted public SSF release. Never copy the repository."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "deployment" / "public-files.json"
REQUIRED = {".nojekyll", "index.html", "explore-map.html", "find-help.html",
            "review.html", "assets/county-editions.js", "assets/county-directory.js", "robots.txt"}
PUBLIC_DIRS = {"assets", "find-help", "learn", "local-guides", "privacy-policy",
               "support", "support-the-project", "terms-of-service"}
PUBLIC_ROOT = {".nojekyll", "404.html", "START.html", "before-you-call.html",
               "before-you-travel.html", "county.html", "discover.html", "explore-map.html",
               "find-help.html", "index.html", "learn.html", "review.html", "robots.txt"}
TEXT_SUFFIXES = {".html", ".css", ".js", ".json", ".svg", ".txt", ".xml", ".md", ".webmanifest"}
def digest(b):
    return hashlib.sha256(b).hexdigest()

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    out = p.parse_args().out.resolve()
    if out.exists() or ROOT == out or ROOT in out.parents:
        raise SystemExit("Output must be a fresh directory outside the repository.")
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    files = m["files"]
    if m["format"] != 1 or not REQUIRED.issubset(files) or len(files) != m["count"]:
        raise SystemExit("Invalid or incomplete public file manifest.")
    staged = {}
    restored = 0
    for name, record in sorted(files.items()):
        rel = PurePosixPath(name)
        if (rel.is_absolute() or ".." in rel.parts or name != rel.as_posix()
            or not rel.parts or (len(rel.parts)==1 and name not in PUBLIC_ROOT)
            or (len(rel.parts)>1 and rel.parts[0] not in PUBLIC_DIRS)
            or any(part.startswith(".") for part in rel.parts if part != ".nojekyll")):
            raise SystemExit(f"Disallowed manifest path: {name}")
        src = ROOT.joinpath(*rel.parts)
        if not src.is_file() or not src.resolve().is_relative_to(ROOT) or any(
            x.is_symlink() for x in [src,*[parent for parent in src.parents if ROOT in parent.parents]]
        ):
            raise SystemExit(f"Missing or unsafe release file: {name}")
        data = src.read_bytes()
        sha, size = record["sha256"], record["size"]
        if digest(data) != sha or len(data) != size:
            if src.suffix.lower() in TEXT_SUFFIXES or name == ".nojekyll":
                lf = data.replace(b"\r\n",b"\n")
                possibilities = (lf,lf.replace(b"\n",b"\r\n"))
                data = next((x for x in possibilities if digest(x)==sha and len(x)==size),None)
                if data is None: raise SystemExit(f"CONTENT MISMATCH: {name}. Use the accepted release package.")
                restored += 1
            else:
                raise SystemExit(f"CONTENT MISMATCH: {name}. Use the accepted release package.")
        staged[name] = data
    out.mkdir(parents=True)
    for name, data in staged.items():
        target=out/name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
    actual={p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
    if actual != set(files):
        raise SystemExit("Staging file set mismatch.")
    for name, data in staged.items():
        if (out/name).read_bytes()!=data:raise SystemExit(f"Staged bytes differ: {name}")
    print(f"Validated and staged {len(staged)} approved files; normalized {restored} known line-ending variants. No private source files staged.")

if __name__ == "__main__":
    main()
