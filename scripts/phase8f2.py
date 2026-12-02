#!/usr/bin/env python3
"""Consolidated research preview and explicit static build. No deployment."""
import argparse,collections,csv,hashlib,json,re,shutil,subprocess,sys,tempfile,zipfile
from pathlib import Path
import research_ingest as ri
import expansion as ex
R=ex.ROOT; W=R/'research'; ALLOW=R/'baseline/phase8f2-public-files.json'
def rows(p):return ri.read(p)
def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
def workspaces():return [W]+sorted(p for p in (W/'batches').glob('*') if p.is_dir() and (p/'audit.json').is_file())
def inventory():
 services={}; state_ids=collections.defaultdict(set); scopes=collections.defaultdict(set); states={}; raw=set(); claims=set(); evidence=set(); assignments=set(); dup=set(); issues=set(); manifests=set(); conflicts=[]; quarantined=set(); decisions=set()
 for w in workspaces():
  state=json.loads((w/'run_metadata.json').read_text())['state']; cat=ri.catalog_for(state);states[state]=cat
  for c in rows(w/'normalized_candidates.csv'):
   sid=c['service_id']; prior=services.get(sid)
   if not c['organization'].strip() or not c['program'].strip() or not ri.known(c['organization']) or not ri.known(c['program']):quarantined.add(sid);continue
   if prior and any(prior[k]!=c[k] for k in ri.CLAIMS if k not in ('reported_date','uncertainty','candidate_source')):conflicts.append(sid)
   services.setdefault(sid,c);state_ids[state].add(sid)
  for p in rows(w/'candidate_geography.csv'):
   if p['county_geoid'] in cat['counties']:scopes[(state,p['county_geoid'])].add((p['service_id'],p['coverage_type'],p['original_scope']))
  for f,key,target in [('original_rows.csv','record_id',raw),('claims.csv','claim_id',claims),('assignments.csv','assignment_id',assignments),('manifest.csv','batch_id',manifests)]:target.update(x[key] for x in rows(w/f))
  for f,target in [('evidence.csv',evidence),('adjudication.csv',decisions),('duplicate_review.csv',dup),('issues.csv',issues)]:target.update(tuple(sorted(x.items())) for x in rows(w/f))
 # Cross-batch identity review: same normalized organization + program, differing content ID; never merge.
 identities=collections.defaultdict(set)
 for sid,c in services.items():identities[(ri.key(c['organization']),ri.key(c['program']))].add(sid)
 aliases=[{'organization_key':k[0],'program_key':k[1],'candidate_ids':'|'.join(sorted(v)),'status':'review required; changed claims may need fresh verification'} for k,v in sorted(identities.items()) if len(v)>1]
 return services,scopes,states,state_ids,dict(files=len(manifests),raw_rows=len(raw),candidate_services=len(services),quarantined=len(quarantined),claims=len(claims),evidence_rows=len(evidence),adjudication_rows=len(decisions),assignments=len(assignments),duplicate_links=len(dup),issue_rows=len(issues),identity_review_groups=len(aliases),production_new_candidates=0),aliases

def generate(out,report=False):
 services,scopes,states,state_ids,stats,aliases=inventory(); base=out/'assets/research-preview-data'; base.mkdir(parents=True,exist_ok=True); index={}; coverage=[]; visible=set()
 for state,cat in sorted(states.items()):
  index[state]={'name':cat['state_name'],'counties':cat['counties']}; ids=set(); statewide=set(); local={}
  for g,name in sorted(cat['counties'].items()):
   items=sorted((sid,t,s) for sid,t,s in scopes[(state,g)] if sid in services); ids.update(x[0] for x in items);statewide.update(sid for sid,t,s in items if t=='statewide_claim'); local[g]=[{'id':sid,'type':t,'scope':s} for sid,t,s in items if t!='statewide_claim'];coverage.append({'state':state,'county_geoid':g,'county':name,'local_candidate_ids':len({x['id'] for x in local[g]}),'statewide_candidate_ids':len({sid for sid,t,s in items if t=='statewide_claim'}),'verified_new':0})
  visible.update(ids); write(base/f'{state}.json',{'services':{sid:services[sid] for sid in sorted(state_ids[state])},'unplaced':sorted(state_ids[state]-ids),'statewide':sorted(statewide),'counties':local})
 write(base/'index.json',index);stats.update(development_visible_candidates=len(services),county_linked_candidates=len(visible),unplaced_candidates=len(set(services)-visible),existing_reviewed_guides=106,existing_reviewed_placements=3487,county_rows=len(coverage))
 if report:
  ri.write(W/'phase8f2-dashboard.csv',[{'metric':k,'value':v} for k,v in stats.items()]);ri.write(W/'phase8f2-coverage.csv',coverage);ri.write(W/'phase8f2-identity-review.csv',aliases,['organization_key','program_key','candidate_ids','status'])
 return stats

def build(out,mode):
 out=out.resolve()
 if out.exists() or out==R or R in out.parents:raise ValueError('Build requires a new output directory outside master repository')
 subprocess.run([sys.executable,str(R/'scripts/phase1-data-baseline.py')],cwd=R,check=True)
 files=json.loads(ALLOW.read_text()); hashes=json.loads((R/'baseline/phase8f2-public-sha256.json').read_text())
 if mode=='production':
  if set(files)!=set(hashes):raise ValueError('Production allowlist/hash mismatch')
  for name in files:
   if hashlib.sha256((R/name).read_bytes()).hexdigest()!=hashes[name]:raise ValueError('Unreviewed production file change: '+name)
 out.mkdir(parents=True)
 for name in files:
  src=R/name
  if not src.is_file() or src.is_symlink() or not src.resolve().is_relative_to(R):raise ValueError(name)
  dest=out/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest)
 if mode=='development':
  (out/'CNAME').unlink(missing_ok=True) # Never point a preview at the production custom domain.
  for name in ('research-preview.html','assets/research-preview.js'):
   shutil.copyfile(R/'research/preview'/(Path(name).name+('.template' if name.endswith('.html') else '')),out/name)
  generate(out,True)
  p=out/'research-preview.html'; html=p.read_text(); header=re.search(r'<header class="site-header">.*?</header>',(R/'index.html').read_text(),re.S).group(0).replace(' aria-current="page"',''); html=html.replace('<!-- SHARED HEADER -->',header);p.write_text(html)
  p=out/'explore-map.html';s=p.read_text();needle='<div id="county-discovery" hidden>';assert needle in s;s=s.replace(needle,needle+'<section id="county-research" hidden><h3>Research collected — verification pending</h3><p>Unverified discovery data; not for urgent assistance or travel. Confirm all information directly.</p><p id="county-research-count" role="status"></p><div id="county-research-cards" class="resource-grid"></div><p><a id="research-preview-link" class="button" href="research-preview.html">Browse all unverified research candidates</a></p></section>',1);s=s.replace('</head>','<style>#ga-map-svg a.research-collected:not(.has-guides) path{fill:#6FB3A0} .research-legend-swatch{display:inline-block;width:1em;height:1em;background:#6FB3A0;border:1px solid currentColor;vertical-align:middle}</style><script src="assets/research-preview.js" defer></script></head>',1);s=s.replace('Gold = published guides. Select a county, then select again or open its guide.</span>','Gold = published guides. Select a county, then select again or open its guide.</span> <span id="research-legend" hidden><span class="research-legend-swatch" aria-hidden="true"></span> Teal = research collected, verification pending.</span>',1);p.write_text(s)
  p=out/'index.html';s=p.read_text();s=s.replace('</main>','<p><a href="research-preview.html">Development research preview — unverified</a></p></main>',1);p.write_text(s)
 else:
  assert set(p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file())==set(files)
  assert not (out/'research').exists() and not (out/'research-preview.html').exists()
 print(f'{mode} artifact: {sum(p.is_file() for p in out.rglob("*"))} files, {sum(p.stat().st_size for p in out.rglob("*") if p.is_file())} bytes')

def add(archive,provider,state):
 sha=hashlib.sha256(archive.read_bytes()).hexdigest(); batch=ri.ident('import',state,provider,sha); dest=W/'batches'/batch
 if dest.exists():print('Already imported:',batch);return
 # Existing initial archive is also idempotent.
 if state=='FL' and any(m['archive_sha256']==sha and m['provider']==provider for m in rows(W/'manifest.csv')):print('Already imported initial archive');return
 dest.parent.mkdir(exist_ok=True)
 with tempfile.TemporaryDirectory() as tmp:
  stage=Path(tmp)/'batch';subprocess.run([sys.executable,str(R/'scripts/research_ingest.py'),'ingest','--archive',str(archive.resolve()),'--provider',provider,'--state',state,'--out',str(stage)],check=True)
  shutil.copyfile(archive,stage/'original-research.zip');shutil.copytree(stage,dest)
 print('Imported immutable batch:',dest.relative_to(W))

def main():
 p=argparse.ArgumentParser();sub=p.add_subparsers(dest='cmd',required=True);b=sub.add_parser('build');b.add_argument('--mode',choices=['production','development'],default='production');b.add_argument('--out',type=Path,required=True);a=sub.add_parser('import');a.add_argument('--archive',type=Path,required=True);a.add_argument('--provider',required=True);a.add_argument('--state',required=True);sub.add_parser('report');args=p.parse_args()
 if args.cmd=='build':build(args.out,args.mode)
 elif args.cmd=='import':add(args.archive,args.provider,args.state)
 else:
  with tempfile.TemporaryDirectory() as t:print(json.dumps(generate(Path(t),True),indent=2))
if __name__=='__main__':main()
