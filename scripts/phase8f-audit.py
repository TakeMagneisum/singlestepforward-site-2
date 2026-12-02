#!/usr/bin/env python3
"""Recheck the actual offline workspace and optional original archive(s)."""
import argparse,hashlib,zipfile,json,collections
from pathlib import Path
import research_ingest as r
import expansion as ex
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--workspace',type=Path,required=True);p.add_argument('--archive',type=Path,action='append',default=[]);a=p.parse_args();w=r.workspace_path(a.workspace)
manifest=r.read(w/'manifest.csv');raw=r.read(w/'original_rows.csv');services=r.read(w/'normalized_candidates.csv');claims=r.read(w/'claims.csv');links=r.read(w/'record_service_links.csv');placements=r.read(w/'candidate_geography.csv');summary=json.loads((w/'audit.json').read_text())
for m in manifest:
 path=(w/m['raw_path']).resolve();assert w in path.parents and hashlib.sha256(path.read_bytes()).hexdigest()==m['sha256'],m['filename']
for archive in a.archive:
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None
  sha=hashlib.sha256(archive.read_bytes()).hexdigest()
  for i in z.infolist():
   if i.is_dir() or not i.filename.lower().endswith('.csv'):continue
   assert any(m['archive_sha256']==sha and m['filename']==i.filename and (w/m['raw_path']).read_bytes()==z.read(i) for m in manifest),i.filename
ids={x['record_id'] for x in raw};sids={x['service_id'] for x in services};cids={x['claim_id'] for x in claims};assert len(ids)==len(raw)==summary['imported_rows'];assert len(sids)==len(services)==summary['candidate_services'];assert len(cids)==len(claims)==summary['claims'];assert all(x['record_id'] in ids and x['service_id'] in sids for x in links);assert all(x['service_id'] in sids for x in placements+claims)
assigned=[]
for m in r.read(w/'assignments.csv'):
 folder=w/'assignments'/m['assignment_id']; subset=r.read(folder/'blind_claims.csv'); assert int(m['claims'])==len(subset);assigned.extend(x['claim_id'] for x in subset);assert {x['claim_id'] for x in r.read(folder/'response.csv')}=={x['claim_id'] for x in subset}
assert len(assigned)==len(set(assigned))==len(cids) and set(assigned)==cids
assert all(x['publication_status']=='blocked' and x['verification_status']=='not checked' for x in services);assert not summary['release_authorized'] and summary['publication_ready']==0
assert all(x['review_status']=='draft' and not x['source_checked_on'] for x in r.read(w/'services.csv'));assert all(x['review_status']=='draft' and not x['scope_checked_on'] for x in r.read(w/'placements.csv'))
print(f'PASS {len(manifest)} raw files, {len(raw)} unique raw rows, {len(services)} candidate IDs, {len(claims)} claims assigned exactly once; all draft publication safeguards. Evidence rows: {len(r.read(w/"evidence.csv"))}; adjudication decisions: {len(r.read(w/"adjudication.csv"))}. No source truth inferred.')
