#!/usr/bin/env python3
"""Restore known original line endings in an ephemeral checkout, never rebaseline."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def digest(data):
    return hashlib.sha256(data).hexdigest()

def main():
    expected = {}
    def register(path, sha):
        p = ROOT / path
        if not p.resolve().is_relative_to(ROOT) or p.is_symlink():
            raise ValueError(f'Unsafe pinned path: {path}')
        if p in expected and expected[p] != sha:
            raise ValueError(f'Conflicting original hashes: {path}')
        expected[p] = sha
    for path, record in json.loads((ROOT/'baseline/data-integrity.json').read_text())['files'].items():
        register(path, record['sha256'])
    for path, sha in json.loads((ROOT/'baseline/phase8f2-public-sha256.json').read_text()).items():
        register(path, sha)
    for workspace in [ROOT/'research', *sorted((ROOT/'research/batches').glob('*'))]:
        manifest = workspace/'manifest.csv'
        if not manifest.is_file():
            continue
        with manifest.open(encoding='utf-8-sig', newline='') as stream:
            for row in csv.DictReader(stream):
                register(workspace.relative_to(ROOT)/row['raw_path'], row['sha256'])
    repairs = {}
    failures = []
    for p, sha in expected.items():
        if not p.is_file():
            failures.append(f'MISSING: {p.relative_to(ROOT)}')
            continue
        data = p.read_bytes()
        if digest(data) == sha:
            continue
        lf = data.replace(b'\r\n', b'\n')
        match = next((v for v in (lf, lf.replace(b'\n', b'\r\n')) if digest(v) == sha), None)
        if match is None:
            failures.append(f'CONTENT MISMATCH: {p.relative_to(ROOT)}')
        else:
            repairs[p] = match
    if failures:
        raise SystemExit('\n'.join(failures) + '\nNo repairs applied; original hashes unchanged.')
    for p, data in repairs.items():
        p.write_bytes(data)
        print(f'Restored exact original bytes: {p.relative_to(ROOT)}')
    print(f'Validated {len(expected)} pinned files; restored {len(repairs)} from line-ending conversion.')

if __name__ == '__main__':
    main()
