#!/usr/bin/env python3
"""Offline discovery/evidence workbench. No network or public export."""
import argparse,csv,datetime as dt,hashlib,io,json,re,zipfile,collections,shutil,sys
from pathlib import Path
from urllib.parse import urlsplit
import expansion as ex
H=['Category','Organization Name','Program or Service Name','Brief Description','Official Website URL','Direct Program or Application URL','Public Contact Phone Number','Physical Address','Counties Explicitly Served','Published Eligibility Requirements','Cost','Source URL Supporting Information','Date Checked','Uncertainties or Missing Information']
CLAIMS=dict(zip(['category','organization','program','description','website','application_url','phone','physical_location','service_area','eligibility','cost','candidate_source','reported_date','uncertainty'],H))
VERIFY=[k for k in CLAIMS if k not in ('category','candidate_source','reported_date','uncertainty')]+['availability','application_process','time_sensitive_conditions']
RESPONSE=['assignment_id','claim_id','reviewer_id','status','observed_value','source_url','source_title','evidence','accessed_on','uncertainty','source_discovery']
ADJ=['claim_id','decision','reviewer_id','rationale','reviewed_on','evidence_ids']
DISC=['claim_id','reviewers','distinct_source_urls','distinct_source_domains','statuses','conflict','adjudication','publication']
STATUSES={'supported','contradicted','partially supported','inaccessible','not found','not checked'}
TODAY=dt.date.today().isoformat()
def hashbytes(b):return hashlib.sha256(b).hexdigest()
def ident(prefix,*v):return prefix+'-'+ex.digest(v)[:24]
def key(s):return ex.text_key(s)
def clean(s):return ' '.join(s.split())
def known(s):return bool(s and key(s) not in {'n/a','na','unknown','none','not available','not listed','not provided','not published','not applicable','-','unconfirmed'})
def write(p,rows,fields=None):
 rows=list(rows);ex.write_csv(p,fields or list(rows[0]),rows)
def read(p):
 with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,strict=True))
def host(s):
 try:return (urlsplit(s).hostname or '').removeprefix('www.')
 except ValueError:return ''
def phone(s):return re.sub(r'\D','',s)
def category(s):
 k=key(s); matches=[]
 for pat,c in [('food|grocer|nutrition','food'),('housing|shelter|rental|home repair|weatherization|utilit','housing'),('medical|dental|vision|prescription|disability|caregiver|senior','health'),('childcare|family|diaper','family'),('veteran','veterans'),('transport|vehicle','transportation'),('legal|document replacement','legal'),('employment|training','work'),('education','education'),('pet','animals'),('emergency','safety')]:
  if re.search(pat,k):matches.append(c)
 return '|'.join(sorted(set(matches)))
def geo(s,names,state_name="Florida"):
 s=clean(s); k=key(s); result=[]
 if re.fullmatch(r'statewide \(all '+str(len(names))+' '+re.escape(key(state_name))+r' counties\)',k):return [(g,'statewide_claim') for g in names.values()],''
 # Only literal county lists and fully enumerated plus lists are treated as named claims. Never use adjacency.
 base=re.split(r'[\(;]',s,maxsplit=1)[0].strip(); parts=re.split(r',|\band\b',base,flags=re.I)
 qualifiers=s[len(base):].strip(); typ='named_county_claim' if not qualifiers else 'qualified_unconfirmed'
 if re.search(r'zip code|\b\d{5}\b',k):typ='zip_specific_claim'
 elif re.search(r'municipal|city of|city limits',k):typ='municipality_specific_claim'
 elif re.search(r'focus|unincorporated|\b(north|south|east|west)\b',key(qualifiers)) and 'plus' not in key(qualifiers):typ='partial_county_claim'
 for p in parts:
  g=names.get(key(p.strip()).removesuffix(' county'))
  if g:result.append((g,typ))
 # Additional names are retained as qualified, not asserted full eligibility.
 m=re.fullmatch(r'\(plus (.+)\)',qualifiers,re.I)
 if m:
  for p in re.split(r',|\band\b',m[1],flags=re.I):
   g=names.get(key(p.strip()).removesuffix(' county'))
   if g:result.append((g,'regional_named_claim'))
 return list(dict.fromkeys(result)),qualifiers or ('' if len(result)==len(parts) else s)
def catalog_path(state):
 return ex.ROOT/'assets/maps/georgia-county-names.js' if state=='GA' else ex.ROOT/'expansion/geography/catalogs'/f'{state}.json'
def catalog_for(state):
 p=catalog_path(state)
 if state=='GA':
  names=json.loads(p.read_text(encoding='utf-8').split(' = ',1)[1].strip().rstrip(';'))
  if len(names)!=159 or any(not g.startswith('13') for g in names):raise ValueError('Georgia catalog mismatch')
  return dict(counties=names,state_name='Georgia',state_code='GA',source_vintage='2024',source_url='https://www.census.gov/geographies/mapping-files/2024/geo/carto-boundary-file.html')
 return ex.read_json(p)
def ingest(a):
 if not re.fullmatch(r'[A-Z]{2}',a.state):raise ValueError('state must be a two-letter catalog code')
 out=ex.new_output(a.out); (out/'raw').mkdir(); (out/'assignments').mkdir(); manifest=[]; raw=[]; issues=[]; candidates={}; placements=[]; claims=[]; links=[]
 catalog=catalog_for(a.state); names={key(n).removesuffix(' county'):g for g,n in catalog['counties'].items()}
 inputs=[(a.provider,p) for p in a.archive]
 for spec in a.source:
  provider,sep,path=spec.partition('=')
  if not sep or not provider.strip() or not path:raise ValueError('--source requires PROVIDER=ARCHIVE')
  inputs.append((provider.strip(),Path(path)))
 if not inputs:raise ValueError('supply --archive or --source')
 for provider,archive in sorted(inputs,key=lambda x:(x[0],str(x[1]))):
  archive_sha=hashbytes(archive.read_bytes())
  with zipfile.ZipFile(archive) as z:
   for info in sorted(z.infolist(),key=lambda i:i.filename):
    if info.is_dir() or not info.filename.lower().endswith('.csv'):continue
    b=z.read(info); sha=hashbytes(b); filename=Path(info.filename).name; dest=out/'raw'/sha;dest.mkdir(exist_ok=True);(dest/filename).write_bytes(b)
    batch=ident('batch',provider,info.filename,sha); entry=dict(batch_id=batch,archive=archive.name,archive_sha256=archive_sha,filename=info.filename,sha256=sha,provider=provider,ingested_on=a.date,raw_path=f'raw/{sha}/{filename}',rows=0,status='parsed');manifest.append(entry)
    try:
     rd=csv.DictReader(io.StringIO(b.decode('utf-8-sig'),newline=''),strict=True)
     if rd.fieldnames!=H:raise ValueError('unexpected schema')
     while True:
      start=rd.line_num+1
      try:r=next(rd)
      except StopIteration:break
      entry['rows']+=1; rid=ident('row',batch,start)
      if any(x['record_id']==rid for x in raw):continue
      raw.append(dict(record_id=rid,batch_id=batch,filename=info.filename,row_number=start,file_sha256=sha,provider=provider,ingested_on=a.date,original_json=json.dumps(r,ensure_ascii=False),reported_source_check_date=r.get('Date Checked','')))
      if None in r or any(v is None or '\x00' in v for v in r.values()):issues.append(dict(record_id=rid,field='row',issue='malformed columns or NUL'));continue
      v={k:clean(r[h]) for k,h in CLAIMS.items()}; sid=ident('svc-research',*[key(v[k]) for k in CLAIMS if k not in ('reported_date','uncertainty','candidate_source')]); links.append(dict(record_id=rid,service_id=sid))
      flags=[]
      def flag(k,msg):issues.append(dict(record_id=rid,field=k,issue=msg));flags.append(msg)
      for k in ['organization','program','description','website','phone','physical_location','service_area','eligibility','cost','candidate_source','application_url']:
       if not known(v[k]):flag(k,'missing_or_unknown')
      for k in ['website','application_url','candidate_source']:
       if known(v[k]) and not ex.url(v[k]):flag(k,'invalid_or_multiple_url')
      if known(v['phone']) and not re.fullmatch(r'(?:\+?1[ .-]?)?(?:\(\d{3}\)|\d{3})[ .-]?\d{3}[ .-]?\d{4}(?:\s*(?:ext\.?|x)\s*\d+)?|\d{3}',v['phone'],re.I):flag('phone','ambiguous_phone')
      try:
       if dt.date.fromisoformat(v['reported_date']).isoformat()!=v['reported_date'] or v['reported_date']>a.date:raise ValueError()
      except ValueError:flag('reported_date','invalid_or_future_date')
      if known(v['eligibility']):flag('eligibility','unverified_eligibility_claim')
      if re.search(r'[/&;]|\band\b',v['program']):flag('program','possible_combined_services')
      geos,q=geo(v['service_area'],names,catalog['state_name'])
      if q or not geos:flag('service_area','qualified_or_unresolved_geography')
      cats=category(v['category']);
      if not cats:flag('category','unmapped_category')
      risk='high' if re.search(r'emergency|crisis|shelter|domestic violence|medical|legal|financial|rent|suicide',key(v['category']+' '+v['program'])) else 'standard'
      if sid not in candidates:
       candidates[sid]=dict(service_id=sid,**v,normalized_categories=cats,risk=risk,verification_status='not checked',publication_status='blocked',geography_qualifier=q)
       for g,t in geos:placements.append(dict(service_id=sid,county_geoid=g,coverage_type=t,original_scope=v['service_area'],review_status='draft',source_url=v['candidate_source']))
       for k in VERIFY:
        days=30 if k in ('availability','time_sensitive_conditions','cost') else 90 if risk=='high' or k in ('phone','eligibility','service_area','application_process','application_url','physical_location') else 365
        claims.append(dict(claim_id=ident('claim',sid,k),service_id=sid,claim_type=k,candidate_value=v.get(k,''),candidate_source=v['candidate_source'],risk=risk,review_interval_days=days,status='not checked'))
    except (UnicodeError,csv.Error,ValueError) as e:entry['status']='parse_error';issues.append(dict(record_id=batch,field='file',issue=str(e)))
 # Deduplicate repeated archive entries deterministically; source row identities remain distinct across batches.
 manifest=list({x['batch_id']:x for x in manifest}.values()); cs=sorted(candidates.values(),key=lambda x:x['service_id']); dup=[]; db=ex.legacy(); idx=collections.defaultdict(list)
 for sid,x in db['services'].items():
  r=x['resource'];idx[('title',key(r['title']))].append((sid,'published_title'));u=r.get('url','');p=phone(r.get('phone',''))
  if ex.url(u):
   idx[('url',ex.url_key(u))].append((sid,'published_url'));idx[('domain',host(u))].append((sid,'published_domain'))
  if known(r.get('address','')):idx[('address',key(r['address']))].append((sid,'published_address'))
  if len(p)>=10:idx[('phone',p)].append((sid,'published_phone'))
 for c in cs:
  sid=c['service_id']; pairs=[('title',key(c['program'])),('org',key(c['organization']))];
  for k in ('website','application_url'):
   if ex.url(c[k]):pairs.append(('url',ex.url_key(c[k])))
  p=phone(c['phone']);
  if len(p)>=10:pairs.append(('phone',p))
  h=host(c['website']);
  if h:pairs.append(('domain',h))
  if known(c['physical_location']):pairs.append(('address',key(c['physical_location'])))
  for t,val in set(pairs):
   if not val:continue
   for other,kind in idx[(t,val)]:
    if other!=sid:dup.append(dict(service_id=sid,other_id=other,match_basis=kind,decision='review_required'))
   idx[(t,val)].append((sid,'incoming_'+t))
 counts=collections.Counter(l['service_id'] for l in links)
 for sid,n in counts.items():
  if n>1:dup.append(dict(service_id=sid,other_id=sid,match_basis=f'exact_normalized_candidate_{n}_rows',decision='review_required'))
 dup=list({tuple(x.values()):x for x in dup}.values());dup.sort(key=lambda x:tuple(x.values()))
 coverage=[]
 for g,n in sorted(catalog['counties'].items()):
  p=[x for x in placements if x['county_geoid']==g];coverage.append(dict(county_geoid=g,county_name=n,named_candidates=len({x['service_id'] for x in p if x['coverage_type'] in ('named_county_claim','regional_named_claim')}),qualified_candidates=len({x['service_id'] for x in p if x['coverage_type'] not in ('named_county_claim','regional_named_claim','statewide_claim')}),statewide_candidates=sum(x['coverage_type']=='statewide_claim' for x in p),verified_placements=0))
 fl_ids={sid for sid,x in db['services'].items() if any(db['guides'][al['guide_id']].get('stateCode')==a.state and db['guides'][al['guide_id']].get('country','US')=='US' for al in x['aliases'])}
 for d in dup:d['existing_state_draft_match']='yes' if d['other_id'] in fl_ids else 'no'
 write(out/'manifest.csv',manifest,['batch_id','archive','archive_sha256','filename','sha256','provider','ingested_on','raw_path','rows','status']);write(out/'original_rows.csv',raw,['record_id','batch_id','filename','row_number','file_sha256','provider','ingested_on','original_json','reported_source_check_date']);write(out/'normalized_candidates.csv',cs,['service_id']+list(CLAIMS)+['normalized_categories','risk','verification_status','publication_status','geography_qualifier']);write(out/'record_service_links.csv',links,['record_id','service_id']);write(out/'issues.csv',issues,['record_id','field','issue']);write(out/'duplicate_review.csv',dup,['service_id','other_id','match_basis','decision','existing_state_draft_match']);write(out/'coverage.csv',coverage);write(out/'candidate_geography.csv',placements,['service_id','county_geoid','coverage_type','original_scope','review_status','source_url']);write(out/'claims.csv',claims,['claim_id','service_id','claim_type','candidate_value','candidate_source','risk','review_interval_days','status'])
 # Compatible draft sheets intentionally omit verification dates, evidence and approvals.
 services=[]
 for c in cs:
  r=dict.fromkeys(ex.FIELDS['services'],'');r.update(schema_version='1',service_id=c['service_id'],organization_name=c['organization'],title=c['program'],categories=c['normalized_categories'],source_type='unverified external discovery',scope=c['service_area'],summary=c['description'],eligibility=c['eligibility'],intake_url=c['application_url'],phone=c['phone'],phone_display=c['phone'],address=c['physical_location'],provider_url=c['website'],source_url=c['candidate_source'],review_status='draft');services.append(r)
 write(out/'services.csv',services,ex.FIELDS['services']);write(out/'placements.csv',[dict(schema_version='1',service_id=p['service_id'],county_geoid=p['county_geoid'],service_area_source=p['source_url'],service_area_evidence='',scope_checked_on='',review_status='draft',reviewer='',reviewed_on='') for p in placements if p['coverage_type'] in ('named_county_claim','regional_named_claim','statewide_claim')],ex.FIELDS['placements']);write(out/'counties.csv',[dict(schema_version='1',county_geoid=g,county_name=n,state_code=a.state,state_name=catalog['state_name'],geography_source=catalog['source_url'],review_status='draft',reviewer='',reviewed_on='') for g,n in catalog['counties'].items()],ex.FIELDS['counties'])
 # Preserve independent review scope: first pass identities only, separate cross-check mode.
 by=collections.defaultdict(list)
 for c in claims:by[c['service_id']].append(c)
 ordered=sorted(cs,key=lambda c:(c['risk']!='high',c['service_id'])); assignments=[]
 for risk in ('high','standard'):
  group=[c for c in ordered if c['risk']==risk]; size=min(a.size,20) if risk=='high' else a.size
  for i in range(0,len(group),size):
   chunk=group[i:i+size]; aid=ident('assignment',a.state,risk,*[c['service_id'] for c in chunk]); folder=out/'assignments'/aid;folder.mkdir(); ids={c['service_id'] for c in chunk}; subset=[x for c in chunk for x in by[c['service_id']]]
   write(folder/'identities.csv',[dict(state_code=a.state,state_name=catalog['state_name'],**{k:c[k] for k in ('service_id','organization','program')}) for c in chunk]);write(folder/'geography.csv',[p for p in placements if p['service_id'] in ids],['service_id','county_geoid','coverage_type','original_scope','review_status','source_url']);write(folder/'claims.csv',subset);write(folder/'blind_claims.csv',[{k:x[k] for k in ('claim_id','service_id','claim_type','risk','review_interval_days')} for x in subset]);write(folder/'response.csv',[dict.fromkeys(RESPONSE,'')|{'assignment_id':aid,'claim_id':x['claim_id']} for x in subset],RESPONSE);shutil.copy(ex.ROOT/'expansion/prompts/phase8f-verify.md',folder/'README.md');assignments.append(dict(assignment_id=aid,risk=risk,services=len(chunk),claims=len(subset),status='unassigned'))
 write(out/'assignments.csv',assignments,['assignment_id','risk','services','claims','status']);write(out/'evidence.csv',[],RESPONSE);write(out/'adjudication.csv',[],ADJ);write(out/'discrepancies.csv',[],DISC);write(out/'verification_dashboard.csv',[dict(metric='evidence_rows',value=0),dict(metric='claims_with_responses',value=0),dict(metric='conflicts',value=0),dict(metric='publication_ready',value=0)]);write(out/'category_coverage.csv',[dict(category=k,candidates=n) for k,n in sorted(collections.Counter(c['category'] for c in cs).items())],['category','candidates']);
 summary=dict(imported_rows=len(raw),files=len(manifest),candidate_services=len(cs),exact_repeat_rows=len(links)-len(cs),duplicate_review_links=len(dup),published_matched_candidates=len({x['service_id'] for x in dup if x['other_id'].startswith('legacy-')}),state_draft_groups=len(fl_ids),state_draft_matched_candidates=len({x['service_id'] for x in dup if x['other_id'] in fl_ids}),named_counties=sum(x['named_candidates']>0 for x in coverage),counties=len(coverage),candidate_placements=len(placements),claims=len(claims),assignments=len(assignments),issues=len(issues),verified_claims=0,publication_ready=0,legacy_guides=len(db['guides']),legacy_placements=len(db['aliases']),legacy_groups=len(db['services']),release_authorized=False)
 priority={'phone','physical_location','service_area','eligibility','availability','time_sensitive_conditions','application_url','application_process','cost'}
 queue=sorted(claims,key=lambda c:(c['risk']!='high',c['claim_type'] not in priority,c['review_interval_days'],c['service_id'],c['claim_type']))
 write(out/'review_queue.csv',[dict(queue_position=i+1,priority='critical_review' if c['risk']=='high' and c['claim_type'] in priority else 'priority_review' if c['risk']=='high' or c['claim_type'] in priority else 'routine_review',**c) for i,c in enumerate(queue)],['queue_position','priority','claim_id','service_id','claim_type','candidate_value','candidate_source','risk','review_interval_days','status'])
 write(out/'issue_summary.csv',[dict(issue=k,count=v) for k,v in sorted(collections.Counter(x['issue'] for x in issues).items())],['issue','count'])
 write(out/'risk_summary.csv',[dict(risk=k,count=v) for k,v in sorted(collections.Counter(x['risk'] for x in cs).items())],['risk','count'])
 county_categories=collections.defaultdict(set)
 for p in placements:
  for cat in candidates[p['service_id']]['normalized_categories'].split('|'):
   if cat:county_categories[(p['county_geoid'],cat,p['coverage_type'])].add(p['service_id'])
 write(out/'county_category_coverage.csv',[dict(county_geoid=g,category=c,coverage_type=t,candidates=len(ids),verified=0) for (g,c,t),ids in sorted(county_categories.items())],['county_geoid','category','coverage_type','candidates','verified'])
 ex.write_json(out/'run_metadata.json',dict(tool_sha256=hashbytes(Path(__file__).read_bytes()),catalog_sha256=hashbytes(catalog_path(a.state).read_bytes()),ingested_on=a.date,providers=sorted({provider for provider,_ in inputs}),state=a.state,assignment_size=a.size,python=sys.version.split()[0],network_access=False,source_dates_independent=False))
 ex.write_json(out/'audit.json',summary);write(out/'dashboard.csv',[dict(metric=k,value=v) for k,v in summary.items()]); print(json.dumps(summary,indent=2))
def workspace_path(p):
 p=p.resolve(); root=ex.ROOT/"research"
 if p==root or (p.parent==root/"batches" and (p/"audit.json").is_file()):return p
 return ex.safe_output(p)
def receive(a):
 w=workspace_path(a.workspace); allowed={x['assignment_id']:{y['claim_id'] for y in read(w/'assignments'/x['assignment_id']/'blind_claims.csv')} for x in read(w/'assignments.csv')}; existing=read(w/'evidence.csv'); seen={tuple(x[k] for k in RESPONSE) for x in existing}; rejected=[]
 for p in a.response:
  for r in read(p):
   try:
    if set(r)!=set(RESPONSE) or any(v is None for v in r.values()):raise ValueError('schema')
    aid=r['assignment_id'];assert aid in allowed,'assignment';assert r['claim_id'] in allowed[aid],'claim membership';assert r['reviewer_id'].strip() and r['status'] in STATUSES,'reviewer/status'
    if r['status']!='not checked':assert ex.iso(r['accessed_on']),'actual access/attempt date';assert r['source_discovery'] in ('independent','candidate','unknown'),'source discovery'
    if r['status'] in ('supported','contradicted','partially supported'):assert ex.url(r['source_url']) and all(r[k].strip() for k in ('source_title','evidence','observed_value')),'evidence required'
    k=tuple(r[k] for k in RESPONSE)
    if k not in seen:existing.append(r);seen.add(k)
   except (AssertionError,ValueError,KeyError) as e:rejected.append(dict(file=p.name,claim_id=r.get('claim_id',''),reason=str(e)))
 write(w/'evidence.csv',existing,RESPONSE);write(w/'response_rejections.csv',rejected,['file','claim_id','reason']); groups=collections.defaultdict(list)
 for r in existing:groups[r['claim_id']].append(r)
 report=[]
 for cid,rs in sorted(groups.items()):
  statuses={r['status'] for r in rs}; vals={key(r['observed_value']) for r in rs if r['status'] in ('supported','contradicted','partially supported')}; urls={ex.url_key(r['source_url']) for r in rs if ex.url(r['source_url'])}; report.append(dict(claim_id=cid,reviewers=len({r['reviewer_id'] for r in rs}),distinct_source_urls=len(urls),distinct_source_domains=len({host(r['source_url']) for r in rs if ex.url(r['source_url'])}),statuses='|'.join(sorted(statuses)),conflict='yes' if len(vals)>1 or 'contradicted' in statuses else 'no',adjudication='required',publication='blocked'))
 write(w/'discrepancies.csv',report,DISC);write(w/'evidence_index.csv',[dict(evidence_id=ident('evidence',*[r[k] for k in RESPONSE]),**r) for r in existing],['evidence_id']+RESPONSE);write(w/'verification_dashboard.csv',[dict(metric='evidence_rows',value=len(existing)),dict(metric='claims_with_responses',value=len(groups)),dict(metric='claims_without_responses',value=len(read(w/'claims.csv'))-len(groups)),dict(metric='supported_response_claims',value=sum(any(r['status']=='supported' for r in rs) for rs in groups.values())),dict(metric='conflicts',value=sum(r['conflict']=='yes' for r in report)),dict(metric='rejected_rows',value=len(rejected)),dict(metric='publication_ready',value=0)]);print(f'{len(existing)} evidence rows; {len(rejected)} rejected; all publication blocked')
def adjudicate(a):
 w=workspace_path(a.workspace); evidence={ident('evidence',*[r[k] for k in RESPONSE]):r for r in read(w/'evidence.csv')}; claims={r['claim_id']:r for r in read(w/'claims.csv')}; rows=read(w/'adjudication.csv'); rejects=[]; seen={tuple(r[k] for k in ADJ) for r in rows}
 for file in a.review:
  for r in read(file):
   try:
    assert set(r)==set(ADJ) and all(v is not None for v in r.values()),'schema'; assert r['claim_id'] in claims,'claim'; assert r['decision'] in ('supported','contradicted','partially supported','unresolved','needs specialist'),'decision'; assert r['reviewer_id'].strip() and r['rationale'].strip() and ex.iso(r['reviewed_on']),'review metadata'
    ids=r['evidence_ids'].split('|') if r['evidence_ids'] else []; es=[evidence[i] for i in ids]; assert all(e['claim_id']==r['claim_id'] and e['reviewer_id']!=r['reviewer_id'] for e in es),'claim/reviewer independence'; assert r['decision'] in ('unresolved','needs specialist') or any(e['status']==r['decision'] for e in es),'supporting evidence required'
    k=tuple(r[x] for x in ADJ)
    if k not in seen:rows.append(r);seen.add(k)
   except (AssertionError,KeyError,ValueError) as e:rejects.append(dict(file=file.name,claim_id=r.get('claim_id',''),reason=str(e)))
 write(w/'adjudication.csv',rows,ADJ);write(w/'adjudication_rejections.csv',rejects,['file','claim_id','reason']);print(f'{len(rows)} adjudication decisions recorded; {len(rejects)} rejected; no publication authorization')
def main():
 p=argparse.ArgumentParser(description=__doc__);sp=p.add_subparsers(dest='cmd',required=True);q=sp.add_parser('ingest');q.add_argument('--archive',type=Path,action='append',default=[]);q.add_argument('--source',action='append',default=[],help='PROVIDER=ARCHIVE (repeatable)');q.add_argument('--out',type=Path,required=True);q.add_argument('--provider',default='unknown');q.add_argument('--state',default='FL');q.add_argument('--date',default=TODAY);q.add_argument('--size',type=int,default=25);q=sp.add_parser('receive');q.add_argument('--workspace',type=Path,required=True);q.add_argument('--response',type=Path,action='append',required=True);q=sp.add_parser('adjudicate');q.add_argument('--workspace',type=Path,required=True);q.add_argument('--review',type=Path,action='append',required=True);a=p.parse_args();
 if a.cmd=='ingest':
  if not 1<=a.size<=30 or not ex.iso(a.date):p.error('size 1–30; valid nonfuture date required')
  ingest(a)
 elif a.cmd=='receive':receive(a)
 else:adjudicate(a)
if __name__=='__main__':
 if not __debug__:raise SystemExit('Run without Python -O; evidence validation requires assertions enabled.')
 main()
