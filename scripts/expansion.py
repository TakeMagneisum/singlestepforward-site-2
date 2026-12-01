#!/usr/bin/env python3
"""Offline expansion workbench. Never activates, edits or publishes website data."""
import argparse,csv,datetime,hashlib,json,re,subprocess,sys,tempfile,unicodedata
from collections import defaultdict,Counter
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
CATS=set('animals education family food health housing legal mental-health recovery safety tax transportation veterans volunteer weather work'.split())
FIELDS={
 'services':['schema_version','service_id','organization_name','title','categories','keywords','source_type','scope','summary','next_step','eligibility','intake_url','phone','phone_display','email','address','provider_url','source_url','source_checked_on','source_evidence','distinct_service_evidence','review_status','reviewer','reviewed_on'],
 'placements':['schema_version','service_id','county_geoid','service_area_source','service_area_evidence','scope_checked_on','review_status','reviewer','reviewed_on'],
 'counties':['schema_version','county_geoid','county_name','state_code','state_name','geography_source','review_status','reviewer','reviewed_on']}
ID=re.compile(r'svc-[a-z0-9][a-z0-9-]{0,70}\Z'); LEGACY=re.compile(r'legacy-[0-9a-f]{64}\Z')
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def write_json(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
def read_json(p):return json.loads(p.read_text(encoding='utf-8'))
def write_csv(p,fields,rows):
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def safe_output(p):
 p=p.resolve();
 if p==ROOT or ROOT in p.parents:raise ValueError('Output must be outside the website repository (staging is not publication).')
 return p
def new_output(p):
 p=safe_output(p)
 if p.exists():raise ValueError(f'Output already exists: {p}; use a new directory.')
 p.mkdir(parents=True);return p
def legacy():
 raw=json.loads(subprocess.check_output(['node',str(ROOT/'scripts/phase8d-export.cjs')]))
 services={};aliases={};guides={};orders={}
 for gid,a in raw.items():
  guides[gid]={k:v for k,v in a.items() if k!='resources'};orders[gid]=[r['id'] for r in a['resources']]
  for r in a['resources']:
   payload={k:v for k,v in r.items() if k!='id'}; sid='legacy-'+digest(payload)
   services.setdefault(sid,{'resource':payload,'provenance':'inherited snapshot; no new verification','aliases':[]})
   alias={'guide_id':gid,'resource_id':r['id'],'guide_source_checked':a.get('reviewed','')}
   services[sid]['aliases'].append(alias);aliases[gid+'/'+r['id']]=sid
 return {'schema_version':1,'services':services,'aliases':aliases,'guides':guides,'guide_order':list(raw),'resource_order':orders,'new_services':{},'counties':{},'placements':{}}
def text_key(s):return ' '.join(unicodedata.normalize('NFKC',s).casefold().split())
def url_key(s):
 u=urlsplit(s);return (u.netloc.lower(),u.path.rstrip('/'),u.query)
def url(s):
 try:
  u=urlsplit(s);return bool(u.scheme in ('https','http') and u.hostname and not u.username and not u.password and not any(c.isspace() or ord(c)<32 for c in s) and '\\' not in s)
 except ValueError:return False
def iso(s):
 try:return datetime.date.fromisoformat(s).isoformat()==s and datetime.date.fromisoformat(s)<=datetime.date.today()
 except ValueError:return False
def required(r,keys):return all(r.get(k,'').strip() for k in keys)
def approved(r):return r['review_status']=='approved' and required(r,['reviewer']) and iso(r['reviewed_on'])
def rows(pkg,kind,issues):
 p=pkg/(kind+'.csv')
 if not p.exists():return []
 try:
  with p.open(encoding='utf-8-sig',newline='') as f:
   rd=csv.DictReader(f,strict=True)
   if rd.fieldnames!=FIELDS[kind]:raise ValueError('header must exactly match schema v1 template')
   out=[]
   for r in rd:
    loc=f'{pkg.name}/{p.name}:{rd.line_num}'
    if None in r or any(v is None for v in r.values()):issues.append({'row':loc,'reason':'wrong number of columns'});continue
    if any('\x00' in v for v in r.values()):issues.append({'row':loc,'reason':'NUL byte'});continue
    r={k:v.strip() for k,v in r.items()}
    if not any(r.values()):continue
    out.append((loc,r))
   return out
 except (ValueError,UnicodeError,csv.Error) as e:issues.append({'row':str(p),'reason':str(e)});return []
def state_catalog(files):
 # Existing Georgia names are already protected. Additional states use generated, sourced catalog files.
 names=json.loads((ROOT/'assets/maps/georgia-county-names.js').read_text().split(' = ',1)[1].strip().rstrip(';'))
 out={g:{'name':n,'state_code':'GA','state_name':'Georgia','source':'https://www.census.gov/geographies/mapping-files/2024/geo/carto-boundary-file.html'} for g,n in names.items()}
 for p in files:
  d=read_json(p)
  if d.get('schema_version')!=1 or not url(d.get('source_url','')) or not re.fullmatch(r'[0-9a-f]{64}',d.get('source_sha256','')) or not re.fullmatch(r'\d{2}',d.get('state_fips','')) or not re.fullmatch(r'[A-Z]{2}',d.get('state_code','')) or len(d['counties'])!=d.get('expected_count'):raise ValueError('Invalid supplied geography catalog')
  for g,n in d['counties'].items():
   value={'name':n,'state_code':d['state_code'],'state_name':d['state_name'],'source':d['source_url']}
   if not re.fullmatch(r'\d{5}',g) or not g.startswith(d['state_fips']) or (g in out and out[g]!=value):raise ValueError('Geography catalog conflict '+g)
   out[g]=value
 return out
def merge(db,packages,geography):
 issues=[];accepted=Counter();pending=defaultdict(list);blocked=defaultdict(set)
 def issue(loc,reason):issues.append({'row':loc,'reason':reason})
 for pkg in packages:
  if not pkg.is_dir() or not any((pkg/(k+'.csv')).is_file() for k in FIELDS):issue(str(pkg),'missing research package or recognized CSV');continue
  for kind in FIELDS:pending[kind].extend(rows(pkg,kind,issues))
 # Conflict groups must never depend on file ordering. Reject all differing rows for same identity.
 def unique(kind,key):
  groups=defaultdict(list)
  for loc,r in pending[kind]:groups[key(r)].append((loc,r))
  for k,grp in sorted(groups.items(),key=lambda p:str(p[0])):
   if len({canon(r) for _,r in grp})!=1:
    blocked[kind].add(k)
    for loc,_ in grp:issue(loc,'conflicting rows for '+str(k))
   else:
    accepted['identical_batch_rows_reused']+=len(grp)-1;yield grp[0]
 def add(target,key,r,loc,kind):
  if key in target:
   if target[key]!=r:issue(loc,'existing record differs; explicit reviewed update required');return False
   accepted[kind+'_reused']+=1;return True
  target[key]=r;accepted[kind+'_new']+=1;return True
 for loc,r in unique('counties',lambda r:r['county_geoid']):
  g=r['county_geoid'];geo=geography.get(g)
  if r['schema_version']!='1' or not approved(r) or not geo or (r['county_name'],r['state_code'],r['state_name'],r['geography_source'])!=(geo['name'],geo['state_code'],geo['state_name'],geo['source']):issue(loc,'county must match sourced catalog exactly and have recorded approval');blocked['counties'].add(g);continue
  if not add(db['counties'],g,r,loc,'county'):blocked['counties'].add(g)
 # Strong duplicate candidates are review-only; no fuzzy automatic merge.
 existing_by=defaultdict(set)
 def index(sid,r):
  if r.get('title'):existing_by[('title',text_key(r['title']))].add(sid)
  if r.get('url'):existing_by[('url',url_key(r['url']))].add(sid)
 for sid,v in db['services'].items():index(sid,v['resource'])
 for sid,v in db['new_services'].items():index(sid,{'title':v['title'],'url':v['provider_url']})
 # Reject both sides of ambiguous new identities instead of accepting whichever comes first.
 incoming=list(unique('services',lambda r:r['service_id']))
 for _,r in incoming:
  if (ID.fullmatch(r['service_id']) or r['service_id'] in db['services']) and url(r['provider_url']):index(r['service_id'],{'title':r['title'],'url':r['provider_url']})
 for loc,r in incoming:
  sid=r['service_id'];cats=r['categories'].split('|')
  if r['schema_version']!='1' or not (ID.fullmatch(sid) or sid in db['services']) or not approved(r) or not required(r,['organization_name','title','source_type','scope','summary','next_step','source_evidence']) or not set(cats)<=CATS or len(cats)!=len(set(cats)) or not url(r['provider_url']) or not r['provider_url'].startswith('https://') or not url(r['source_url']) or (r['intake_url'] and not url(r['intake_url'])) or not iso(r['source_checked_on']) or r['source_checked_on']>r['reviewed_on'] or (r['phone'] and not re.fullmatch(r'\+?[0-9]{3,15}',r['phone'])) or (r['email'] and not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',r['email'])):issue(loc,'invalid service fields, evidence, dates, categories or approval');blocked['services'].add(sid);continue
  other=(existing_by[('title',text_key(r['title']))]|existing_by[('url',url_key(r['provider_url']))])-{sid}
  if sid in db['services']:
   old=db['services'][sid]['resource']
   if text_key(old['title'])!=text_key(r['title']) or url_key(old['url'])!=url_key(r['provider_url']):issue(loc,'legacy adoption must match exact inherited title and provider URL');blocked['services'].add(sid);continue
  elif other and sid not in db['new_services'] and not r['distinct_service_evidence']:issue(loc,'possible duplicate: '+', '.join(sorted(other)));blocked['services'].add(sid);continue
  if not add(db['new_services'],sid,r,loc,'service'):blocked['services'].add(sid)
 for loc,r in unique('placements',lambda r:(r['county_geoid'],r['service_id'])):
  g,sid=r['county_geoid'],r['service_id']
  if r['schema_version']!='1' or not approved(r) or g in blocked['counties'] or sid in blocked['services'] or g not in db['counties'] or sid not in db['new_services'] or not url(r['service_area_source']) or not required(r,['service_area_evidence']) or not iso(r['scope_checked_on']) or r['scope_checked_on']>r['reviewed_on']:issue(loc,'placement requires approved service, approved county and separate dated service-area evidence; legacy records require an explicitly approved service adoption row');continue
  add(db['placements'],g+'/'+sid,r,loc,'placement')
 return {'counts':dict(accepted),'review_queue':issues,'affected_counties':sorted({p['county_geoid'] for p in db['placements'].values()}),'staged_service_count':len(db['new_services']),'staged_placement_count':len(db['placements']),'status':'REVIEW REQUIRED' if issues else 'STAGED ONLY; not release authorized'}
def candidates(db):
 out={}; by_county=defaultdict(list)
 for p in db['placements'].values():by_county[p['county_geoid']].append(p)
 for g,c in sorted(db['counties'].items()):
  placements=by_county[g]
  if not placements:continue
  gid='us-county-'+g;resources=[]
  for p in sorted(placements,key=lambda p:p['service_id']):
   s=db['new_services'][p['service_id']];r={'id':s['service_id'],'title':s['title'],'categories':s['categories'].split('|'),'keywords':[x.strip() for x in s['keywords'].split('|') if x.strip()],'source':s['source_type'],'scope':s['scope'],'summary':s['summary'],'next':s['next_step']+(' Eligibility: '+s['eligibility'] if s['eligibility'] else '')+(' Intake: '+s['intake_url'] if s['intake_url'] else ''),'phone':s['phone'],'phoneDisplay':s['phone_display'],'url':s['provider_url'],'priority':10,'sourceUrl':s['source_url'],'sourceCheckedOn':s['source_checked_on'],'serviceAreaSource':p['service_area_source'],'serviceAreaCheckedOn':p['scope_checked_on']}
   for k in ['email','address']:
    if s[k]:r[k]=s[k]
   resources.append(r)
  out[gid]={'id':gid,'name':c['county_name'],'label':c['county_name']+', '+c['state_name'],'shortLabel':c['county_name']+', '+c['state_code'],'country':'US','state':c['state_name'],'stateCode':c['state_code'],'countyGeoid':g,'resources':resources,'publicationStatus':'candidate-only','existingCountyGuideCandidates':sorted(gid for gid,a in db.get('guides',{}).items() if a.get('stateCode')==c['state_code'] and text_key(a['name'])==text_key(c['county_name'])),'releaseBlockers':['Verify overlap with existing guides; confirm coverage, routing and emergency guidance; authorize additive baseline migration.']}
 return out
def main():
 p=argparse.ArgumentParser(description=__doc__);sp=p.add_subparsers(dest='cmd',required=True)
 q=sp.add_parser('inventory');q.add_argument('--out',type=Path,required=True)
 q=sp.add_parser('draft');q.add_argument('--state',required=True);q.add_argument('--out',type=Path,required=True)
 q=sp.add_parser('stage');q.add_argument('--package',type=Path,action='append',required=True);q.add_argument('--catalog',type=Path,action='append',default=[]);q.add_argument('--previous',type=Path);q.add_argument('--out',type=Path,required=True)
 q=sp.add_parser('maintenance');q.add_argument('--database',type=Path,required=True);q.add_argument('--as-of',type=datetime.date.fromisoformat,required=True);q.add_argument('--days',type=int,default=180);q.add_argument('--out',type=Path,required=True)
 a=p.parse_args();out=new_output(a.out)
 if a.cmd=='inventory':
  db=legacy();write_json(out/'database.json',db)
  fields=['service_id','title','scope','url','existing_placements','existing_guide_ids','provenance'];write_csv(out/'reuse-inventory.csv',fields,({'service_id':sid,'title':v['resource']['title'],'scope':v['resource'].get('scope',''),'url':v['resource'].get('url',''),'existing_placements':len(v['aliases']),'existing_guide_ids':'|'.join(sorted({x['guide_id'] for x in v['aliases']})),'provenance':v['provenance']} for sid,v in sorted(db['services'].items())))
  print(f"{len(db['guides'])} guides; {len(db['aliases'])} original placements; {len(db['services'])} exact-content groups (not verified unique providers).")
 elif a.cmd=='draft':
  db=legacy();matches=[]
  for sid,v in sorted(db['services'].items()):
   if not any(db['guides'][alias['guide_id']].get('country','US')=='US' and db['guides'][alias['guide_id']].get('stateCode')==a.state for alias in v['aliases']):continue
   r=v['resource']; row=dict.fromkeys(FIELDS['services'],'');row.update(schema_version='1',service_id=sid,title=r['title'],categories='|'.join(r['categories']),keywords='|'.join(r.get('keywords',[])),source_type=r['source'],scope=r['scope'],summary=r['summary'],next_step=r['next'],phone=r.get('phone',''),phone_display=r.get('phoneDisplay',''),address=r.get('address',''),provider_url=r['url'],review_status='draft');matches.append(row)
  write_csv(out/'services.csv',FIELDS['services'],matches)
  for kind in ['counties','placements']:write_csv(out/(kind+'.csv'),FIELDS[kind],[])
  print(f'{len(matches)} inherited draft service candidates from {a.state}; no approval, dates or new geography assigned.')
 elif a.cmd=='stage':
  db=legacy();
  if a.previous:
   prev=read_json(a.previous)
   for key in ['schema_version','services','aliases','guides','guide_order','resource_order']:
    if db[key]!=prev[key]:raise ValueError('Previous staging snapshot differs from current immutable runtime: '+key)
   # Revalidate the stored staging rows; do not trust a mutable JSON snapshot.
   with tempfile.TemporaryDirectory() as td:
    tmp=Path(td)
    for kind,key in [('services','new_services'),('counties','counties'),('placements','placements')]:write_csv(tmp/(kind+'.csv'),FIELDS[kind],prev[key].values())
    replay=merge(db,[tmp],state_catalog(a.catalog))
    if replay['review_queue']:raise ValueError('Previous staged rows no longer validate: '+canon(replay))
  report=merge(db,a.package,state_catalog(a.catalog));write_json(out/'database.json',db);write_json(out/'report.json',report);areas=candidates(db);write_json(out/'candidate-areas.json',areas)
  # Offline sharded candidates support future per-area loading, without changing current runtime.
  shards=out/'candidate-shards';shards.mkdir();meta={}
  for gid,area in areas.items():
   write_json(shards/(gid+'.json'),area);meta[gid]={k:v for k,v in area.items() if k!='resources'};meta[gid]['resourceCount']=len(area['resources'])
  write_json(out/'candidate-index.json',meta);write_csv(out/'review-queue.csv',['row','reason'],report['review_queue']);print(canon(report));return 2 if report['review_queue'] else 0
 else:
  db=read_json(a.database);queue=[];scope_queue=[]
  if a.days<1:raise ValueError('Review threshold must be positive')
  for sid,s in db['new_services'].items():
   age=(a.as_of-datetime.date.fromisoformat(s['source_checked_on'])).days
   if age>=a.days:queue.append({'service_id':sid,'age_days':age,'source_url':s['source_url'],'affected_counties':sorted(p['county_geoid'] for p in db['placements'].values() if p['service_id']==sid)})
  for key,p in db['placements'].items():
   age=(a.as_of-datetime.date.fromisoformat(p['scope_checked_on'])).days
   if age>=a.days:scope_queue.append({'placement':key,'age_days':age,'source_url':p['service_area_source']})
  write_json(out/'review-queue.json',{'as_of':str(a.as_of),'threshold_days':a.days,'services':queue,'service_areas':scope_queue,'legacy':'Inherited guide dates are not individual verification dates. Review separately.'});print(f'{len(queue)} staged services and {len(scope_queue)} service-area relationships due for review; no source dates modified.')
 return 0
if __name__=='__main__':
 try:sys.exit(main())
 except (ValueError,OSError,KeyError,TypeError) as e:print('ERROR:',e,file=sys.stderr);sys.exit(2)
