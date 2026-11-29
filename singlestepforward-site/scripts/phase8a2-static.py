#!/usr/bin/env python3
"""Check exact inherited files and new markup order, not browser layout."""
from pathlib import Path
from html.parser import HTMLParser
import sys,zipfile,re
ROOT=Path(__file__).resolve().parent.parent
class Scan(HTMLParser):
 def __init__(self):super().__init__();self.stack=[];self.nodes=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs);self.nodes.append((tag,a,tuple(self.stack)))
  if tag not in {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}:self.stack.append((tag,a))
 def handle_endtag(self,tag):
  for i in range(len(self.stack)-1,-1,-1):
   if self.stack[i][0]==tag:self.stack=self.stack[:i];break
 def find(self,key,value=None):return [(tag,a,p) for tag,a,p in self.nodes if key in a and (value is None or a[key]==value)]
 def one(self,key,value=None):
  nodes=self.find(key,value);assert len(nodes)==1,(key,value,len(nodes));return nodes[0]
 def id(self,v):return self.one('id',v)
 def parse(self,f):self.feed((ROOT/f).read_text());return self
m=Scan().parse('explore-map.html')
for ident in ['overview-map','us-map','london-map','ga-map']:
 assert m.nodes.index(m.id(ident))<m.nodes.index(m.id('primary-map-filters'))<m.nodes.index(m.id('map-list-title'))
assert m.id('map-list-title')[1]['tabindex']=='-1';assert m.id('primary-map-filters')[1]['tabindex']=='-1'
assert len(re.findall(r'find-help.html\?area=',(ROOT/'explore-map.html').read_text().split('<!-- SSF STATIC GUIDES START -->')[1].split('<!-- SSF STATIC GUIDES END -->')[0]))==106
for ident in ['county-links','state-links','overview-links']:
 assert any(t=='details' for t,a in m.id(ident)[2])
assert m.id('map-search-jump')[1]['href']=='#map-list-title'
h=Scan().parse('index.html');assert h.nodes.index(h.id('home-world-svg'))<h.nodes.index(h.id('area-select-home'))
for path in ['find-help.html','assets/find-help.html','find-help/find-help.html']:
 f=Scan().parse(path);d=f.id('dawn-disclosure');assert d[0]=='details' and 'open' not in d[1]
 assert any(a.get('id')=='dawn-disclosure' for t,a in f.id('help-query')[2]);assert 'name' not in f.id('help-query')[1]
 assert all(t!='details' for t,a in f.one('data-emergency-card')[2]);assert all(t!='details' for t,a in f.one('data-crisis-card')[2]);assert f.nodes.index(f.id('dawn-disclosure'))<f.nodes.index(f.id('resource-grid'))
 assert 'tabindex' in f.id('guide')[1]
 assert any(t=='details' for t,a in f.id('area-select-help')[2])
 assert f.id('guide-answer')[1]['aria-live']=='polite'
print('Map DOM order, 106 static guide links, list disclosures, home map priority, finder Dawn disclosure/urgent links outside it, private field and aliases passed.')
if len(sys.argv)>1:
 with zipfile.ZipFile(sys.argv[1]) as z:
  old={n.split('/',1)[1]:z.read(n) for n in z.namelist() if not n.endswith('/')}
  assert all((ROOT/n).is_file() for n in old)
  frozen=[n for n in old if n.startswith(('baseline/','assets/maps/','review-sheets/','.github/','reference/')) or n in {'assets/urgent.js','assets/area.js','assets/guide.js','assets/handout.js','assets/sheet-pdf.js','assets/phase6-privacy.js','assets/phase3-postal.js','assets/phase3-region-search.js','assets/coverage-index.js','assets/phase3-home.js'}]
  assert all((ROOT/n).read_bytes()==old[n] for n in frozen)
  changed=[n for n in old if (ROOT/n).read_bytes()!=old[n]]
  print(f'{len(old)} inherited files retained; {len(frozen)} frozen files identical; {len(changed)} inherited files modified.');print('\n'.join(changed))
