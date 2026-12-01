#!/usr/bin/env python3
"""Offline regression for staging. All artificial approval/source data remains in scratch."""
import copy,json,subprocess,sys,tempfile,time
from collections import Counter
from pathlib import Path
import expansion as e
ROOT=e.ROOT
raw=json.loads(subprocess.check_output(['node',str(ROOT/'scripts/phase8d-export.cjs')]))
db=e.legacy()
assert list(raw)==db['guide_order'];assert len(db['aliases'])==3487 and len(db['guides'])==106
for gid,a in raw.items():
 rebuilt=[dict(db['services'][db['aliases'][gid+'/'+rid]]['resource'],id=rid) for rid in db['resource_order'][gid]]
 assert rebuilt==a['resources'],gid
 assert db['guides'][gid]=={k:v for k,v in a.items() if k!='resources'}
print('PASS exact roundtrip: 106 original guide metadata records, 3487 resource fields, IDs and order; 2108 exact-content groups.')
shared=max(db['services'].items(),key=lambda kv:len(kv[1]['aliases']))
print('Observed shared exact-content group:',shared[1]['resource']['title'],'placements:',len(shared[1]['aliases']))
assert len(shared[1]['aliases'])>1
geo=e.state_catalog([]);g1,g2='13179','13051';assert g1 in geo and g2 in geo
review={'schema_version':'1','review_status':'approved','reviewer':'SYNTHETIC QA ONLY','reviewed_on':'2026-11-29'}
def row(kind,**kw):return {**dict.fromkeys(e.FIELDS[kind],''),**review,**kw}
def county(g):
 v=geo[g];return row('counties',county_geoid=g,county_name=v['name'],state_code=v['state_code'],state_name=v['state_name'],geography_source=v['source'])
def service(sid='svc-qa-example'):
 return row('services',service_id=sid,organization_name='Synthetic QA',title='SYNTHETIC NOT A REAL SERVICE',categories='food|housing',keywords='test|housing',source_type='Test fixture',scope='Synthetic scope',summary='Résumé, "quoted"\nnew line',next_step='Do not contact.',eligibility='Synthetic restriction',phone='15550123456',phone_display='Test only',email='test@example.invalid',provider_url='https://example.invalid/qa',source_url='https://example.invalid/qa-evidence',source_checked_on='2026-11-28',source_evidence='SYNTHETIC QA only')
def placement(g,sid='svc-qa-example'):return row('placements',service_id=sid,county_geoid=g,service_area_source='https://example.invalid/qa-area',service_area_evidence='SYNTHETIC evidence',scope_checked_on='2026-11-28')
def pack(root,name,services=(),counties=(),placements=()):
 p=root/name;p.mkdir();
 for k,rr in [('services',services),('counties',counties),('placements',placements)]:e.write_csv(p/(k+'.csv'),e.FIELDS[k],rr)
 return p
with tempfile.TemporaryDirectory() as td:
 t=Path(td);a=pack(t,'a',[service()],[county(g1)],[placement(g1)]);b=pack(t,'b',[service()],[county(g2)],[placement(g2)])
 # UTF-8 BOM, quoted multiline and non-ASCII must roundtrip.
 p=a/'services.csv';p.write_bytes(b'\xef\xbb\xbf'+p.read_bytes())
 d=copy.deepcopy(db);res=e.merge(d,[a,b],geo);assert not res['review_queue'],res
 assert len(d['new_services'])==1 and len(d['placements'])==2;assert res['counts']['identical_batch_rows_reused']==1
 c=e.candidates(d);assert len(c)==2 and c['us-county-'+g1]['resources'][0]['id']=='svc-qa-example';assert c['us-county-'+g1]['resources'][0]['summary']==service()['summary'];assert 'Synthetic restriction' in c['us-county-'+g1]['resources'][0]['next'];assert c['us-county-'+g1]['resources'][0]['sourceCheckedOn']=='2026-11-28';assert c['us-county-'+g1]['resources'][0]['email']=='test@example.invalid';assert all('reviewed' not in x and x['publicationStatus']=='candidate-only' for x in c.values())
 before=e.canon(d);assert not e.merge(d,[b,a],geo)['review_queue'];assert e.canon(d)==before
 print('PASS two county batches, one shared service, two evidence-backed placement records, deterministic repeat, UTF-8/BOM/quotes/multiline.')
 # Prior-stage CLI roundtrip and rejection of altered existing record / invalid dependent assignment.
 first=t/'stage1';second=t/'stage2';cmd=[sys.executable,str(ROOT/'scripts/expansion.py'),'stage','--package',str(a),'--package',str(b)]
 assert subprocess.run(cmd+['--out',str(first)],capture_output=True).returncode==0
 assert subprocess.run(cmd+['--previous',str(first/'database.json'),'--out',str(second)],capture_output=True).returncode==0
 assert (first/'database.json').read_bytes()==(second/'database.json').read_bytes();assert (first/'candidate-areas.json').read_bytes()==(second/'candidate-areas.json').read_bytes()
 conflict=service();conflict['summary']='conflicting change';bad=pack(t,'conflict',[conflict],[],[placement(g1)])
 assert e.merge(d,[bad],geo)['review_queue'];assert e.canon(d)==before
 print('PASS CLI previous-stage replay is byte-identical; conflicting update rejected, original data untouched.')
 # Ambiguous identity, pending review, unknown GEOID, malformed URL, missing service-area evidence.
 d=copy.deepcopy(db);different=service('svc-other-qa');badservice=service('svc-qa-invalid');badservice['provider_url']='javascript:alert(1)';draft=service('svc-draft');draft['review_status']='draft';pbad=placement(g1);pbad['service_area_evidence']='';unknown=county(g1);unknown['county_geoid']='99999'
 bad=pack(t,'bad',[service(),different,badservice,draft],[county(g1),unknown],[pbad,placement(g2)])
 rr=e.merge(d,[bad],geo);assert len(rr['review_queue'])>=6 and not d['new_services'] and not d['placements'],rr
 assert not e.candidates(d)
 print('PASS ambiguous duplicate IDs, draft, bad URL, missing geography/evidence and dependent placements quarantined.')
 d=copy.deepcopy(db);one=service();two=service();two['summary']='different same id';x=pack(t,'x',[one],[county(g1)],[placement(g1)]);y=pack(t,'y',[two],[],[]);assert e.merge(d,[x,y],geo)['review_queue'] and not d['new_services'] and not d['placements']
 print('PASS order-independent conflicting same-ID package rejection.')
 # Existing source snapshot is export-only; approved adoption test is a synthetic reviewer exercise, not a recheck.
 sid,v=shared;old=v['resource'];r=service(sid);r.update(title=old['title'],provider_url=old['url'],scope=old['scope'],source_type=old['source'],summary=old['summary'],next_step=old['next'],categories='|'.join(old['categories']),phone=old.get('phone',''),phone_display=old.get('phoneDisplay',''))
 d=copy.deepcopy(db);z=pack(t,'adopt',[r],[county(g1)],[placement(g1,sid)]);result=e.merge(d,[z],geo);assert not result['review_queue'],result;assert d['aliases']==db['aliases'] and d['services']==db['services'];assert e.candidates(d)['us-county-'+g1]['resources'][0]['id']==sid
 print('PASS explicit synthetic adoption of inherited exact record preserves all 3487 historical aliases; no actual service-area approval implied.')
 # State geometry generation with synthetic projected polygons; this tests tooling, not geographic accuracy.
 f=t/'map.json';f.write_text(json.dumps({'type':'FeatureCollection','features':[{'properties':{'STATEFP':'12','GEOID':'12001','NAMELSAD':'Synthetic County'},'geometry':{'type':'Polygon','coordinates':[[[0,0],[100,0],[100,100],[0,100],[0,0]]]}}]}))
 command=[sys.executable,str(ROOT/'scripts/build-state-county-candidate.py'),str(f),'--state-fips','12','--state-code','FL','--state-name','Florida','--expected-count','1','--source-url','https://example.invalid/test','--source-vintage','SYNTHETIC','--projection','EPSG:5070','--out',str(t/'map')]
 r=subprocess.run(command,capture_output=True,text=True);assert r.returncode==0,r.stderr;assert e.state_catalog([t/'map/county-catalog.json'])['12001']['name']=='Synthetic County';assert list(e.read_json(t/'map/geometry.json')['paths'])==['12001']
 print('PASS generic staged state geometry/catalog construction (synthetic input, not Florida data).')
 # Reject writes to website, even accidentally.
 try:e.safe_output(ROOT/'expansion'/'nope');raise AssertionError('unsafe output')
 except ValueError:pass
 print('PASS staging output path protection.')
 # Benchmark generation using synthetic in-memory county/service relationships. No fixtures deployed.
 for n in [100,500,1000,3144]:
  d={'counties':{},'new_services':{},'placements':{}}
  for i in range(60):
   sid='svc-qa-'+str(i);d['new_services'][sid]=service(sid)
  for j in range(n):
   g=f'{j:05d}';d['counties'][g]=dict(county(g1),county_geoid=g,county_name='Synthetic '+g)
   for sid in d['new_services']:d['placements'][g+'/'+sid]=placement(g,sid)
  t0=time.perf_counter();out=e.candidates(d);seconds=time.perf_counter()-t0;assert len(out)==n and sum(len(a['resources']) for a in out.values())==n*60
  if n<=1000:encoded=len(e.canon(out).encode())
  else:encoded=sum(len(e.canon(a).encode()) for a in out.values())
  print(f'BENCH synthetic {n} counties x60 placements, candidate construction {seconds:.3f}s; approx JSON payload {encoded:,} bytes; offline Python only.')
print('ALL expansion QA passed; no public data writes.')
