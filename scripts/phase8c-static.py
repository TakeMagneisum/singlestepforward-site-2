"""Static presentation, educational content and privacy contracts (not browser verification)."""
from pathlib import Path
from html.parser import HTMLParser
import re
ROOT=Path(__file__).resolve().parent.parent
class Scan(HTMLParser):
 def __init__(self):super().__init__();self.tags=[]
 def handle_starttag(self,t,a):self.tags.append((t,dict(a)))
 def handle_startendtag(self,t,a):self.handle_starttag(t,a)
def read(p):return (ROOT/p).read_text()
css=read('assets/phase8c.css');js=read('assets/phase8c-share.js')
assert 'html .ssf-home-tools,html .ssf-home-tools:has(> [open]) {grid-template-columns:minmax(0,1fr)' in css
assert 'min-height:44px' in css and 'focus-visible' in css and 'forced-colors:active' in css
assert 'body.ssf-single-print > :not(#ssf-card-print)' in css
assert not re.search(r'\b(?:localStorage|sessionStorage|fetch|XMLHttpRequest|sendBeacon)\b',js)
assert 'new URL(\'find-help.html\', root)' in js and 'searchParams.set(\'area\', area.id)' in js
assert 'window.SSFResourceShare.attach(card, area, resource)' in read('assets/guide.js')
for name in ['index.html','find-help.html','assets/find-help.html','find-help/find-help.html']:
 assert 'phase8c.css?v=phase8c' in read(name)
 if name!='index.html':assert 'phase8c-share.js?v=phase8c' in read(name)
for slug in ['helping-others','digital-safety']:
 path=f'learn/{slug}/index.html';s=read(path);p=Scan();p.feed(s)
 assert any(t=='meta' and a.get('name')=='referrer' and a.get('content')=='no-referrer' for t,a in p.tags)
 assert any(t=='meta' and a.get('name')=='robots' and 'noindex' in a.get('content','') for t,a in p.tags)
 assert any(t=='a' and 'data-ssf-quick-exit' in a and a.get('href')=='https://www.google.com/' and 'target' not in a for t,a in p.tags)
 assert 'contact emergency services' in s.lower() and 'independent' in s.lower()
 for t,a in p.tags:
  if t in ['script','img'] and a.get('src'):assert not a['src'].startswith(('https:','http:','//'))
 if slug=='helping-others':
  topics=[a['id'] for t,a in p.tags if t=='section' and a.get('class')=='ssf-help-topic' and 'id' in a];assert len(topics)==10 and len(set(topics))==10
  assert all(s.count(k)==10 for k in ['<dt>What you might notice</dt>','<dt>What it could mean</dt>','<dt>What you can safely do</dt>','<dt>What to avoid</dt>'])
 assert f'href="{slug}/"' in read('learn/index.html')
assert 'href="learn/helping-others/"' in read('index.html')
print('Phase 8C static: stacked disclosure CSS, 44px controls, forced colors, isolated print, local-only portability, new pages, 10 structured lessons, Quick Exit link and safety notices; no new external runtime assets.')
