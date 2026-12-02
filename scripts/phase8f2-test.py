#!/usr/bin/env python3
import tempfile,subprocess,sys,json,zipfile,hashlib,collections
from pathlib import Path
import phase8f2 as f
import research_ingest as ri
R=f.R
with tempfile.TemporaryDirectory() as t:
 t=Path(t); dev=t/'dev';prod=t/'prod';f.build(dev,'development');f.build(prod,'production')
 data=json.loads((dev/'assets/research-preview-data/FL.json').read_text());cat=json.loads((R/'expansion/geography/catalogs/FL.json').read_text())['counties'];assert set(data['counties'])==set(cat) and len(cat)==67
 assert len(data['services'])==1047 and len(data['unplaced'])==8
 assert all(c['publication_status']=='blocked' and c['verification_status']=='not checked' for c in data['services'].values())
 actual={(g,x['id'],x['type'],x['scope']) for g,ls in data['counties'].items() for x in ls};expected={(p['county_geoid'],p['service_id'],p['coverage_type'],p['original_scope']) for p in ri.read(R/'research/candidate_geography.csv') if p['coverage_type']!='statewide_claim'};assert actual==expected
 assert set(data['statewide'])=={p['service_id'] for p in ri.read(R/'research/candidate_geography.csv') if p['coverage_type']=='statewide_claim'}
 assert not (prod/'research').exists() and not (prod/'assets/research-preview-data').exists();assert 'research-preview' not in (prod/'explore-map.html').read_text();assert 'research-preview' in (dev/'explore-map.html').read_text()
 assert all((prod/name).read_bytes()==(R/name).read_bytes() for name in json.loads(f.ALLOW.read_text()))
 assert not any(p.suffix in ('.csv','.zip') for p in prod.rglob('*') if p.is_file())
 print('PASS 67 county data keys; all 1,047 candidate IDs; 8 unplaced; exact qualified relationships; statewide IDs; production bytes equal allowlist; no CSV/ZIP or preview.')
 before={p.relative_to(R/'research').as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'research').rglob('*') if p.is_file()}
 f.add(R/'research/original-research.zip','Gemini','FL')
 after={p.relative_to(R/'research').as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'research').rglob('*') if p.is_file()};assert before==after
 print('PASS identical original archive import leaves all research bytes unchanged.')
