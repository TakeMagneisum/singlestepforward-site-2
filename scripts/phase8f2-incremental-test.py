#!/usr/bin/env python3
"""Synthetic second-state/changed-claim test; no fixtures enter master."""
import tempfile,zipfile,io,csv,shutil,hashlib,subprocess,sys
from pathlib import Path
import phase8f2 as f
import research_ingest as ri
with tempfile.TemporaryDirectory() as d:
 t=Path(d); original=f.W;f.W=t/'research';shutil.copytree(original,f.W)
 def fixture(name,scope,cost):
  b=io.StringIO(newline='');w=csv.writer(b);w.writerow(ri.H);w.writerow(['food','Synthetic provider','Synthetic service','Fixture only','https://example.invalid','unknown','unknown','unknown',scope,'unknown',cost,'https://example.invalid/source','2026-12-02','fixture only']);p=t/name
  with zipfile.ZipFile(p,'w') as z:z.writestr('fixture.csv',b.getvalue())
  return p
 a=fixture('first.zip','Liberty','unknown');f.add(a,'fixture','GA');ga=next((f.W/'batches').iterdir());assert ri.read(ga/'candidate_geography.csv')[0]['county_geoid']=='13179'; assert len(ri.read(ga/'counties.csv'))==159
 aid=ri.read(ga/'assignments.csv')[0]['assignment_id'];claim=next(x for x in ri.read(ga/'claims.csv') if x['claim_type']=='cost');response=t/'response.csv';ri.write(response,[dict.fromkeys(ri.RESPONSE,'')|dict(assignment_id=aid,claim_id=claim['claim_id'],reviewer_id='fixture',status='not checked')],ri.RESPONSE)
 subprocess.run([sys.executable,str(f.R/'scripts/research_ingest.py'),'receive','--workspace',str(ga),'--response',str(response)],check=True);before=(ga/'evidence.csv').read_bytes();assert len(ri.read(ga/'evidence.csv'))==1
 f.add(a,'fixture','GA');assert len(list((f.W/'batches').iterdir()))==1
 b=fixture('changed.zip','Liberty','synthetic changed value');f.add(b,'fixture','GA');assert (ga/'evidence.csv').read_bytes()==before
 second=next(p for p in (f.W/'batches').iterdir() if p!=ga);newclaim=next(x for x in ri.read(second/'claims.csv') if x['claim_type']=='cost');assert newclaim['claim_id']!=claim['claim_id'] and newclaim['status']=='not checked'
 c=fixture('sc.zip','Charleston (city limits)','unknown');f.add(c,'fixture-other','SC');out=t/'preview';stats=f.generate(out);assert stats['candidate_services']==1050 and stats['evidence_rows']==1 and stats['identity_review_groups']>=2
 import json
 g=json.loads((out/'assets/research-preview-data/GA.json').read_text());s=json.loads((out/'assets/research-preview-data/SC.json').read_text());assert len(g['counties'])==159 and len(s['counties'])==46;assert s['counties']['45019'][0]['type']=='municipality_specific_claim';assert len(s['counties']['45017'])==0
 print('PASS synthetic GA and SC imports, qualified scope, repeated batch skip, changed-claim new ID, existing evidence byte preservation, cross-batch identity flag, state partitioning. No fixtures written to master.')
