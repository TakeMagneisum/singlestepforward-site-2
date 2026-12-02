#!/usr/bin/env python3
"""Offline fixture QA; never writes to public tree or treats fixtures as evidence."""
import csv,io,json,tempfile,zipfile,subprocess,sys,hashlib
from pathlib import Path
import research_ingest as r
import expansion as ex
ROOT=Path(__file__).resolve().parents[1]
def run(*args):
 x=subprocess.run([sys.executable,str(ROOT/'scripts/research_ingest.py'),*map(str,args)],capture_output=True,text=True);assert x.returncode==0,x.stdout+x.stderr;return x.stdout

def fixture(path,rows,headers=r.H):
 buf=io.StringIO(newline='');w=csv.writer(buf);w.writerow(headers);w.writerows(rows);b=buf.getvalue().encode('utf-8-sig');
 with zipfile.ZipFile(path,'w') as z:z.writestr('fixture.csv',b)
 return b
with tempfile.TemporaryDirectory() as d:
 t=Path(d);z=t/'input.zip';a=['Housing, shelter and rental assistance','Synthetic Provider','Synthetic A','A fixture only','https://example.invalid','https://example.invalid/apply','555-555-0100','Some office','Orange','Income below synthetic threshold','Free','https://example.invalid/source','2026-12-02',''];b=a.copy();b[2]='Synthetic B';b[8]='Orange (West Orange focus)';b[6]='multiple phone numbers';b[4]='bad URL';b[11]='';b[12]='bad date';c=a.copy();c[2]='Synthetic C';c[8]='Orange (verify Seminole/Osceola)';c[9]='';raw=fixture(z,[a,a,b,c,['too','short']]);out=t/'out';run('ingest','--archive',z,'--archive',z,'--out',out,'--provider','fixture','--size',2,'--date','2026-12-02');
 audit=json.loads((out/'audit.json').read_text());assert audit['imported_rows']==5 and audit['candidate_services']==3 and audit['exact_repeat_rows']==1;assert audit['publication_ready']==0 and not audit['release_authorized'];print('PASS repeated archive ingestion, exact candidate grouping, row identity, publication blocked')
 m=r.read(out/'manifest.csv');assert len(m)==1 and m[0]['sha256']==hashlib.sha256(raw).hexdigest() and (out/m[0]['raw_path']).read_bytes()==raw;assert len(r.read(out/'original_rows.csv'))==5;assert r.read(out/'original_rows.csv')[0]['row_number']=='2';print('PASS raw bytes, SHA-256, provenance, original row values')
 issues=r.read(out/'issues.csv');assert {'malformed columns or NUL','invalid_or_multiple_url','ambiguous_phone','invalid_or_future_date','missing_or_unknown','unverified_eligibility_claim'}<={x['issue'] for x in issues};print('PASS malformed row, missing data, invalid URL, ambiguous phone, invalid date and unsupported eligibility')
 g=r.read(out/'candidate_geography.csv');assert {x['county_geoid'] for x in g}=={'12095'};assert any(x['coverage_type']=='partial_county_claim' for x in g);assert len(r.read(out/'placements.csv'))==1;print('PASS county GEOID, partial scope blocked from draft placements, no inferred neighboring coverage')
 assert r.read(out/'duplicate_review.csv');assert all(x['review_status']=='draft' and not x['source_checked_on'] for x in r.read(out/'services.csv'));print('PASS probable duplicates remain separate; source dates and approvals not fabricated')
 second=t/'second';run('ingest','--archive',z,'--out',second,'--provider','fixture','--size',2,'--date','2026-12-02');assert (out/'normalized_candidates.csv').read_bytes()==(second/'normalized_candidates.csv').read_bytes();assert (out/'assignments.csv').read_bytes()==(second/'assignments.csv').read_bytes();print('PASS stable candidate and assignment identifiers across runs')
 assignments=r.read(out/'assignments.csv');assert len(assignments)==2 and max(int(x['services']) for x in assignments)==2;aid=assignments[0]['assignment_id'];folder=out/'assignments'/aid;claims=r.read(folder/'blind_claims.csv');assert 'candidate_value' not in claims[0] and 'candidate_source' not in claims[0];cid=claims[0]['claim_id'];print('PASS bounded portable assignments and blind claim list')
 p=t/'response.csv';base=dict.fromkeys(r.RESPONSE,'')|dict(assignment_id=aid,claim_id=cid,reviewer_id='synthetic-a',status='supported',observed_value='fixture A',source_url='https://example.invalid/source',source_title='fixture only',evidence='synthetic test evidence',accessed_on='2026-12-02',source_discovery='independent');contr=base|dict(reviewer_id='synthetic-b',status='contradicted',observed_value='fixture B');bad=base|dict(claim_id='fake');missing=base|dict(evidence='');r.write(p,[base,contr,bad,missing],r.RESPONSE);run('receive','--workspace',out,'--response',p);run('receive','--workspace',out,'--response',p);assert len(r.read(out/'evidence.csv'))==2 and len(r.read(out/'response_rejections.csv'))==2;dis=r.read(out/'discrepancies.csv')[0];assert dis['conflict']=='yes' and dis['distinct_source_urls']=='1' and dis['publication']=='blocked';print('PASS response import, repeat safety, source reuse, invalid evidence rejection, conflict detection')
 idx=r.read(out/'evidence_index.csv');ev=idx[0]['evidence_id'];decision=dict(claim_id=cid,decision='supported',reviewer_id='synthetic-adjudicator',rationale='fixture only; conflict remains publication blocked',reviewed_on='2026-12-02',evidence_ids=ev);q=t/'review.csv';r.write(q,[decision,decision|dict(reviewer_id='synthetic-a')],r.ADJ);run('adjudicate','--workspace',out,'--review',q);assert len(r.read(out/'adjudication.csv'))==1 and len(r.read(out/'adjudication_rejections.csv'))==1;print('PASS adjudication tracks separate reviewer and existing evidence; no promotion')
 badzip=t/'bad.zip';fixture(badzip,[['bad']],['bad']);badout=t/'badout';run('ingest','--archive',badzip,'--out',badout,'--date','2026-12-02');assert r.read(badout/'manifest.csv')[0]['status']=='parse_error';assert not r.read(badout/'normalized_candidates.csv');print('PASS malformed schema preserved and quarantined')
 try:ex.safe_output(ROOT/'test');raise AssertionError('unsafe output allowed')
 except ValueError:pass
 print('PASS staging outside website enforced')
print('All Phase 8F fixture checks passed. No real source access or verification claimed.')
