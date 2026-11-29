#!/usr/bin/env python3
"""Phase 8B source contracts; no computed browser layout claims."""
from pathlib import Path
from html.parser import HTMLParser
import re, sys, zipfile
ROOT=Path(__file__).resolve().parent.parent
class Scan(HTMLParser):
 def __init__(self,path):
  super().__init__();self.stack=[];self.nodes=[];self.feed(path.read_text())
 def handle_starttag(self,t,attrs):
  a=dict(attrs);self.nodes.append((t,a,tuple(self.stack)))
  if t not in {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}:self.stack.append((t,a))
 def handle_endtag(self,t):
  for i in range(len(self.stack)-1,-1,-1):
   if self.stack[i][0]==t:self.stack=self.stack[:i];break
 def id(self,id):
  n=[n for n in self.nodes if n[1].get('id')==id];assert len(n)==1,(id,len(n));return n[0]
 def cls(self,c):return [n for n in self.nodes if c in n[1].get('class','').split()]
h=Scan(ROOT/'index.html');assert sum(t=='h1' for t,a,p in h.nodes)==1
assert sum(t=='form' and 'data-zip-form' in a for t,a,p in h.nodes)==1
assert len(h.cls('need-card'))==8
assert all('topic=' in a.get('href','') and not any(t=='details' for t,_ in p) for _,a,p in h.cls('need-card'))
for id,ancestor in [('home-world-svg','home-map'),('area-select-home','home-location')]:
 assert any(t=='details' and a.get('id')==ancestor for t,a in h.id(id)[2]);assert 'open' not in h.id(ancestor)[1]
assert h.nodes.index(h.id('hero-title'))<h.nodes.index(h.id('home-world-svg'))<h.nodes.index(h.id('needs-title'))
assert all(not any(t=='details' for t,_ in p) for _,_,p in h.cls('urgent-bar'))
assert len(h.cls('ssf-home-more'))==2 and all('open' not in a for _,a,_ in h.cls('ssf-home-more'))
assert all(len([n for n in h.nodes if n[1].get('id')==v])==1 for v in [a['id'] for _,a,_ in h.nodes if 'id' in a])
assert any(t=='script' and a.get('src')=='assets/phase8b-home.js?v=phase8b' for t,a,p in h.nodes)
css=(ROOT/'assets/phase8b.css').read_text()
for token in ['repeat(4,minmax(0,1fr))','repeat(2,minmax(0,1fr))','max-width:335px','data-ssf-text=large','forced-colors:active','--ssf-b-gap','--ssf-b-pad']:
 assert token in css,token
for file in ['index.html','discover.html','find-help.html','explore-map.html']:
 assert 'phase8b.css?v=phase8b' in (ROOT/file).read_text()
print('Home: one H1 and ZIP form; eight visible topic links; map and guide picker independent, closed by default; emergency banner remains visible; optional content disclosures and unique IDs. CSS source contains desktop/mobile/large-text/forced-colors rules (not rendered).')
if len(sys.argv)>1:
 with zipfile.ZipFile(sys.argv[1]) as z:
  old={n.split('/',1)[1]:z.read(n) for n in z.namelist() if not n.endswith('/')}
  assert all((ROOT/n).is_file() for n in old)
  frozen=[n for n in old if n.startswith(('baseline/','assets/maps/','review-sheets/','.github/','reference/')) or n in {'assets/urgent.js','assets/explore-map.js','assets/phase3-map-ui.js','assets/phase3-home.js','assets/area.js','assets/guide.js','assets/discovery.js','assets/handout.js','assets/sheet-pdf.js','assets/phase6-privacy.js','assets/phase3-postal.js','assets/phase3-region-search.js','assets/coverage-index.js'}]
  assert all((ROOT/n).read_bytes()==old[n] for n in frozen)
  changed=[n for n in old if (ROOT/n).read_bytes()!=old[n]]
  print(f'{len(old)} original files retained; {len(frozen)} frozen files byte-identical; {len(changed)} original files intentionally modified:');print('\n'.join(changed))
