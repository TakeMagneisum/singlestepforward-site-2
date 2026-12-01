#!/usr/bin/env python3
"""Offline integrated national geography integrity and project-path asset availability."""
import csv,json,hashlib,functools,threading,tempfile,urllib.request
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
R=Path(__file__).resolve().parent.parent; G=R/'expansion/geography'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def js(p):return json.loads(p.read_text(encoding='utf-8').split(' = ',1)[1].strip().rstrip(';'))
idx=js(R/'assets/county-index.js')['states'];manifest=read(G/'national-manifest.json');assert manifest['fixture'] is False and not manifest['release_authorized'];assert set(idx)==set(manifest['generated']);assert len(idx)==50
names=js(R/'assets/maps/georgia-county-names.js');all_ids=set(names);assert len(all_ids)==159
for state,m in idx.items():
 p=R/'assets/maps/counties'/f'{state}.js';g=js(p);c=read(G/'catalogs'/f'{state}.json');assert set(g['paths'])==set(m['counties'])==set(c['counties']);assert not (all_ids & set(m['counties']));all_ids.update(m['counties']);assert hashlib.sha256(p.read_bytes()).hexdigest()==m['geometry_sha256'];assert c['source_sha256']==manifest['source']['source_sha256'];assert all(x.startswith(c['state_fips']) for x in m['counties']);assert all(v.startswith('M') and v.endswith('Z') for v in g['paths'].values())
assert len(all_ids)==3144;assert idx['IL']['guides']['17031']==['suburban-cook-county'] and 'not county-wide coverage' in idx['IL']['guide_notes']['17031'];assert len(idx['CT']['counties'])==9;assert len(idx['AK']['counties'])==30
adj=read(G/'county-adjacency-2025.json')['neighbors'];assert all_ids<=set(adj);assert len(adj)==3235;assert all(adj[n].get(g)==v for g,ns in adj.items() for n,v in ns.items());assert sum(map(len,adj.values()))==18958
print('PASS 50 state/DC assets, 159 protected Georgia areas, 3,144 US/DC unique GEOIDs, all source/hash/path identities; qualified Cook coverage; 3,235 adjacency nodes, 18,958 reciprocal directed relationships.')
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
with tempfile.TemporaryDirectory() as t:
 Path(t,'ssf-demo').symlink_to(R,target_is_directory=True)
 with ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=t)) as s:
  threading.Thread(target=s.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{s.server_port}/ssf-demo/'
  try:
   for state,m in idx.items():
    with urllib.request.urlopen(base+f'assets/maps/counties/{state}.js',timeout=10) as res:assert hashlib.sha256(res.read()).hexdigest()==m['geometry_sha256']
   for route in ('index.html','explore-map.html?country=US&state=FL&county=12095','explore-map.html?country=US&state=IL&county=17031'):
    with urllib.request.urlopen(base+route,timeout=10) as res:assert res.status==200
  finally:s.shutdown()
print('PASS all 50 new geometry assets served byte-identically under non-root project path; three entry requests HTTP 200. HTTP is not browser execution.')
