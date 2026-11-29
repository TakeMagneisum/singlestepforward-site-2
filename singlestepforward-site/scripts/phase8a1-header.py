#!/usr/bin/env python3
"""Static Phase 8A.1 contract; not computed layout or browser accessibility."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import re,sys,zipfile,base64
ROOT=Path(__file__).resolve().parent.parent
class Scan(HTMLParser):
 def __init__(self):super().__init__();self.stack=[];self.tags=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs);self.tags.append((tag,a,tuple(self.stack)))
  if tag not in {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}:self.stack.append(tag)
 def handle_startendtag(self,tag,attrs):self.tags.append((tag,dict(attrs),tuple(self.stack)))
 def handle_endtag(self,tag):
  if tag in self.stack:self.stack=self.stack[:len(self.stack)-1-self.stack[::-1].index(tag)]
 def matching(self,attr,val=None):return [(tag,a,parents) for tag,a,parents in self.tags if attr in a and (val is None or a[attr]==val)]
 def cls(self,name):return [(t,a,p) for t,a,p in self.tags if name in a.get('class','').split()]
def exactly(items):assert len(items)==1,items;return items[0]
count=0
for path in sorted(ROOT.rglob('*.html')):
 s=path.read_text();rel=path.relative_to(ROOT).as_posix()
 if 'phase8a.css' not in s and rel!='404.html':continue
 p=Scan();p.feed(s);count+=1
 cycle=exactly(p.matching('data-ssf-theme-cycle'));assert cycle[0]=='button' and 'hidden' in cycle[1] and 'aria-label' in cycle[1]
 assert {a['data-theme-icon'] for _,a,_ in p.matching('data-theme-icon')}=={'system','dark','light'}
 assert not p.matching('data-ssf-preference','appearance')
 assert {a['data-ssf-preference'] for _,a,_ in p.matching('data-ssf-preference')}=={'text','spacing','contrast','motion','density'}
 dawn=exactly(p.cls('ssf-dawn-link'));assert dawn[0]=='a' and 'header' in dawn[2]
 uri=urlsplit(dawn[1]['href']);assert uri.fragment=='guide' and not uri.query and not uri.scheme
 target=(path.parent/unquote(uri.path)).resolve() if uri.path else path
 assert target.is_file() and re.search(r'id="guide"[^>]*tabindex="-1"',target.read_text()),(rel,target)
 assert 'header' in cycle[2]
 skip=exactly(p.cls('skip-link')+p.cls('skip'));assert skip[1]['href']=='#main'
 assert exactly(p.matching('id','main'))[1].get('tabindex')=='-1'
 if rel=='404.html':
  assert dawn[1]['data-recovery']=='find-help.html#guide'
  embed=re.search(r'src="data:image/webp;base64,([^"]+)"',s[s.index('class="ssf-dawn-link"'):])[1]
  assert base64.b64decode(embed)==(ROOT/'assets/dawn-portait.webp').read_bytes()
  assert p.matching('id','error-calm')
 else:
  exactly(p.cls('ssf-compact-header'));menu=exactly(p.cls('menu-toggle'));nav=exactly(p.matching('id','main-navigation'))
  assert menu[1]['aria-controls']==nav[1]['id'] and menu[1]['aria-expanded']=='false'
  assert 'nav' not in cycle[2] and 'nav' not in exactly(p.matching('data-calm-toggle'))[2]
  assert 'nav' in exactly(p.matching('data-ssf-display'))[2]
  for _,_,parents in p.matching('data-language-select'):assert 'nav' in parents
  art=re.search(r'class="ssf-dawn-link"[^>]*><img src="([^"]+)"',s)[1]
  assert (path.parent/art).resolve()==ROOT/'assets/dawn-portait.webp'
  assert 'calm.js' in s
 assert 'data-ssf-pref-reset' in s and 'data-ssf-pref-close' in s
print(f'{count} styled routes: unique Dawn links, accessible theme cycles, skip targets, 5 preference controls and menu/Calm separation. Root 404 standalone recovery retained.')
assert count==24
css=(ROOT/'assets/phase8a.css').read_text();assert '@media screen' in css and '.skip-link:not(:focus)' in css and 'min-height:44px' in css and 'flex-wrap:wrap' in css and 'aria-expanded=false]+nav' in css
if len(sys.argv)>1:
 with zipfile.ZipFile(sys.argv[1]) as z:
  old={n.split('/',1)[1]:z.read(n) for n in z.namelist() if not n.endswith('/')}
  assert all((ROOT/n).is_file() for n in old),'input file removed'
  frozen=[n for n in old if n.startswith(('baseline/','assets/maps/','review-sheets/','.github/','reference/')) or n in {'assets/urgent.js','assets/explore-map.js','assets/phase3-map-ui.js','assets/phase3-home.js','assets/area.js','assets/guide.js','assets/handout.js','assets/sheet-pdf.js','assets/phase6-privacy.js','assets/phase3-postal.js','assets/phase3-region-search.js','assets/coverage-index.js'}]
  assert all((ROOT/n).read_bytes()==old[n] for n in frozen),'frozen file changed'
  changed=[n for n in old if (ROOT/n).read_bytes()!=old[n]]
  print(f'Input ZIP parity: all {len(old)} original files retained; {len(frozen)} frozen baseline/map/data/CI/reference/behavior files byte-identical; {len(changed)} original files modified intentionally.')
print('Static contracts passed; actual computed layout, focus, AT and browser interactions require browser verification.')
