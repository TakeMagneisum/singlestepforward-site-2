"""Build a local-only preview from an untouched, pinned SSF production review artifact."""
import json,sys,shutil,re,hashlib
from pathlib import Path
K=Path(__file__).resolve().parent
base,out=map(lambda x:Path(x).resolve(),sys.argv[1:])
pins=json.loads((K/'pins.json').read_text())
assert not out.exists() and base not in out.parents and not out.is_relative_to(K)
for n,h in pins.items():
 p=base/n
 if not p.resolve().is_relative_to(base) or p.is_symlink() or hashlib.sha256(p.read_bytes()).hexdigest()!=h:raise ValueError(n)
for n in pins:
 if n=='CNAME':continue
 (out/n).parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(base/n,out/n)
for n in ['status.js','status.css']:shutil.copyfile(K/n,out/'assets'/n)
def edit(n,old,new):
 p=out/n;s=p.read_text()
 if old not in s:raise ValueError((n,old))
 p.write_text(s.replace(old,new))
def tag(n,root,js=True,county=False):
 assets=root+'assets/'
 html='<link rel="stylesheet" href="'+assets+'status.css">'
 if js:html+='<script src="'+assets+'status.js" defer></script>'
 if county:html+='<script src="'+assets+'county-directory.js" defer></script>'
 edit(n,'</head>',html+'</head>')
 # Ensure status components load before the existing deferred renderers.
 if js:
  p=out/n;s=p.read_text().replace(html,'');s=s.replace('</title>','</title>'+html,1);p.write_text(s)
s=(out/'before-you-call.html').read_text()
s=re.sub('<main .*?</main>',(K/'review.html').read_text(),s,flags=re.S)
s=re.sub('<title>.*?</title>','<title>Card status and corrections | Single Step Forward</title>',s)
s=re.sub('<meta name="description"[^>]*>','<meta name="description" content="Check a resource status and suggest updates.">',s)
s=re.sub('<script [^>]*phase5-prep.js[^>]*></script>','',s)
(out/'review.html').write_text(s);tag('review.html','',False)
for n in ['index.html','explore-map.html','find-help.html','discover.html','assets/discover.html','assets/find-help.html','find-help/find-help.html']:
 root='../' if '/'in n else ''
 p=out/n;s=p.read_text()
 if '<footer' in s:s=s.replace('<footer',f'<p class="shell ssf-hint"><a href="{root}review.html">Card status key and corrections</a> · Confirm details with each provider.</p><footer',1)
 if 'find-help' in n:
  s=re.sub(r'(<article class="notice-card [^>]*>)',r'\1<a href="'+root+'review.html#key" class="ssf-badge ssf-pending"><span class="ssf-icon" aria-hidden="true">!</span>Not yet verified by SSF</a>',s)
  s=s.replace('<div class="resource-grid" id="resource-grid">','<p class="ssf-hint">Details can change. Check each listing independently. <a href="'+root+'review.html#key">Card status key</a></p><div class="resource-grid" id="resource-grid">')
  s=re.sub('(<a class="urgent-card"[^>]*>.*?)(</div>\\s*</a>)',r'\1<small class="ssf-badge ssf-urgent ssf-pending"><span class="ssf-icon" aria-hidden="true">!</span>Unverified · check region</small>\2',s,flags=re.S)
 p.write_text(s)
 if n!='index.html':tag(n,root,True,n=='explore-map.html')
directory=json.loads((K/'FL.json').read_text())
assert len(directory)==67 and all(len(v['routes'])==5 and set(v)=={'routes','names'} for v in directory.values())
(out/'assets/county-directory.js').write_text('window.SSFCountyDirectory='+json.dumps(directory,ensure_ascii=True,separators=(',',':'))+';')
edit('assets/guide.js','card.append(heading, sourceRow, topics);',"""card.append(window.SSFStatus?.badge(resource.sourceCheckedOn?'review':'pending') || makeElement('strong','','⚠ Check this listing'),heading, sourceRow, topics);""")
edit('assets/guide.js','card.append(summary, next, contact, actions, checked, details);',"""card.append(summary, next, contact, actions, checked, details);
    if(window.SSFStatus)card.append(window.SSFStatus.report(area,resource));""")
edit('assets/handout.js','const details = element("div");',"""const details = element("div");
    if(window.SSFStatus)details.append(window.SSFStatus.badge(resource.sourceCheckedOn?'review':'pending',true));""")
edit('assets/discovery.js','card.append(number, icon, eyebrow, heading, summary);',"""card.append(number, icon, eyebrow);
      if(window.SSFStatus)card.append(window.SSFStatus.badge('topic'));
      card.append(heading,summary);""")
edit('explore-map.html','<div id="ga-map-graphic"','''<p class="ssf-hint">Choose any county to browse or suggest resources. <span id="ssf-state-note"></span> <a href="review.html#key">Card status key</a></p><div id="ga-map-graphic"''')
edit('explore-map.html','<details class="ssf-map-list" open><summary>Find a county','''<section class="ssf-panel" id="county-cards" hidden tabindex="-1" aria-label="County resources"></section><details class="ssf-map-list" open><summary>Find a county''')
edit('explore-map.html','Gold = published guides. Select a county, then select again or open its guide.','Gold = published guides. Select a county, then open county resources.')
m='assets/explore-map.js'
edit(m,'count.textContent = guideCount(ids.length);',"""count.textContent = guideCount(ids.length)+(window.SSFCountyDirectory?.[code]?' · 5 unverified directories':'');""")
edit(m,'if (code === selectedCounty) link.setAttribute("aria-current", "location");\n      const title',"""if (window.SSFCountyDirectory?.[code] && !count) link.setAttribute('class','ssf-has');
      if (code === selectedCounty) link.setAttribute("aria-current", "location");
      const title""")
edit(m,"href:ids.length===1?route(ids[0]):countyURL(code),actionLabel:ids.length===1?tr('Open local guide','Abrir guía local'):undefined","href:ids.length===1?route(ids[0]):countyURL(code),actionLabel:ids.length===1?tr('Open local guide','Abrir guía local'):tr('Browse county resources','Ver recursos del condado')")
edit(m,"onChoose:()=>showPostal(code)","onChoose:()=>{showPostal(code);window.SSFStatus?.county(code,name,selectedState)}")
edit(m,"clearSelection();postal.hidden=true;","clearSelection();postal.hidden=true;window.SSFStatus?.county(selectedCounty,counties[selectedCounty],selectedState);")
edit(m,'byId("county-discovery").hidden = !selectedCounty;',"""byId("county-discovery").hidden = !selectedCounty;
    const note=byId('ssf-state-note');
    if(note)note.textContent=selectedState==='FL'?(window.SSFCountyDirectory?'Teal = unverified directory cards. Counties in gold also have published guides.':'Directory data could not load. Reload to retry.'):'';
    window.SSFStatus?.county(selectedCounty,counties[selectedCounty],selectedState);""")
edit(m,'    readURL();\n    render();\n  }, { once: true });',"""    readURL();
    render();
    if(selectedCounty && (!location.hash||location.hash==='#county-cards')) window.addEventListener('load',()=>{const p=byId('county-cards');p.focus();p.scrollIntoView();},{once:true});
  }, { once: true });""")
print('Local preview',out)

(out/'START.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><title>SSF county preview</title><meta http-equiv="refresh" content="0; url=explore-map.html?country=US&amp;state=FL&amp;county=12095#county-cards"><a href="explore-map.html?country=US&amp;state=FL&amp;county=12095#county-cards">Open Orange County, Florida</a></html>''')
edit('assets/phase8c-share.js',"[r.title, 'Guide: '","[r.title, r.sourceCheckedOn?'Service source checked':'Not yet verified by SSF', 'Guide: '")
edit('assets/phase8c-share.js',"article.append(el('h2',lines[0]));","if(window.SSFStatus) article.append(window.SSFStatus.badge(r.sourceCheckedOn?'review':'pending',true));article.append(el('h2',lines[0]));")
edit('assets/handout.js','"Guide source check: " + area.reviewed','(resource.sourceCheckedOn?"Service source checked. ":"Not yet verified by SSF. ")+"Guide source check: " + area.reviewed')
