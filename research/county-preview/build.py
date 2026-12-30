"""Build a local-only preview from an untouched, pinned SSF production review artifact."""
import json,sys,shutil,re,hashlib,runpy,html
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
s=re.sub('<main .*?</main>',(K/'review.html.template').read_text(),s,flags=re.S)
s=re.sub('<title>.*?</title>','<title>Card status and corrections | Single Step Forward</title>',s)
s=re.sub('<meta name="description"[^>]*>','<meta name="description" content="Check a resource status and suggest updates.">',s)
s=re.sub('<script [^>]*phase5-prep.js[^>]*></script>','',s)
(out/'review.html').write_text(s);tag('review.html','',False)
for n in ['index.html','explore-map.html','find-help.html','discover.html','assets/discover.html','assets/find-help.html','find-help/find-help.html']:
 root='../' if '/'in n else ''
 p=out/n;s=p.read_text()
 if '<footer' in s:s=s.replace('<footer',f'<p class="shell ssf-hint"><a href="{root}review.html">Card status key and corrections</a> · Confirm details with each provider.</p><footer',1)
 if 'find-help' in n:
  s=s.replace('Friendly direction from a source-checked local directory.','Friendly direction from a local resource directory.')
  s=s.replace('Source checked <span data-area-review-date>not loaded</span>','Review status <span data-area-review-date>not loaded</span>')
  s=re.sub(r'<p><strong>Pilot review status:</strong>.*?</p>','<p><strong>Card status:</strong> Verify all details independently with the provider, including phone numbers, hours, service area and eligibility. The warning triangle identifies listings awaiting recorded service-level verification. <a href="'+root+'review.html#key">Card status key</a>.</p>',s)
  s=s.replace('sources checked <span data-area-review-date>not loaded</span>','review status: <span data-area-review-date>not loaded</span>')
  s=s.replace('Source-checked local resources','Local resources').replace('Loading source-checked resources','Loading local resources').replace('source-checked directory below','local directory below')
  s=re.sub(r'(<article class="notice-card [^>]*>)',r'\1<a href="'+root+'review.html#key" class="ssf-badge ssf-pending"><span class="ssf-icon" aria-hidden="true">!</span>Not yet verified by SSF</a>',s)
  s=s.replace('<div class="resource-grid" id="resource-grid">','<p class="ssf-hint">Details can change. Check each listing independently. <a href="'+root+'review.html#key">Card status key</a></p><div class="resource-grid" id="resource-grid">')
  s=re.sub('(<a class="urgent-card"[^>]*>.*?)(</div>\\s*</a>)',r'\1<small class="ssf-badge ssf-urgent ssf-pending"><span class="ssf-icon" aria-hidden="true">!</span>Unverified · check region</small>\2',s,flags=re.S)
 p.write_text(s)
 if n!='index.html':tag(n,root,True,n=='explore-map.html')
directory=json.loads((K/'FL.json').read_text())
assert len(directory)==67 and all(len(v['routes'])==5 and set(v)=={'routes','names'} for v in directory.values())
(out/'assets/county-directory.js').write_text('window.SSFCountyDirectory='+json.dumps(directory,ensure_ascii=True,separators=(',',':'))+';')
areas=runpy.run_path(str(K/'make-editions.py'))['create_editions'](directory,(out/'assets/county-index.js').read_text())
(out/'assets/county-editions.js').write_text('Object.assign(window.SSF_RESOURCE_AREAS,'+json.dumps(areas,ensure_ascii=True,separators=(',',':'))+');')
for n in ('find-help.html','find-help/find-help.html','assets/find-help.html'):
 root='../' if '/' in n else ''
 p=out/n;s=p.read_text()
 s=re.sub(r'(<script src="[^"]*assets/area.js[^"]*" defer></script>)',lambda m:'<script src="'+root+'assets/county-editions.js" defer></script>'+m.group(1),s, count=1)
 # alternate templates use relative resources path; fail if not inserted.
 if 'county-editions.js' not in s:
  s=re.sub(r'(<script src="[^"]*area.js[^"]*" defer></script>)',lambda m:'<script src="'+root+'assets/county-editions.js" defer></script>'+m.group(1),s,count=1)
 assert 'county-editions.js' in s and 'area.js?' in s and '\x01' not in s,n
 options=''.join('<option value="'+a['id']+'">'+html.escape(a['label'])+'</option>' for a in areas.values())
 s=re.sub(r'(<select\b[^>]*data-area-select[^>]*>.*?)(</select>)',lambda m:m[1]+options+m[2],s,flags=re.S)
 p.write_text(s)

edit('assets/guide.js','card.append(heading, sourceRow, topics);',"""const titleRow=makeElement('div','ssf-card-heading');titleRow.append(heading,window.SSFStatus?.badge(resource.sourceCheckedOn?'review':'pending') || makeElement('strong','','⚠ Check this listing'));card.append(titleRow, sourceRow, topics);""")
edit('assets/guide.js','card.append(summary, next, contact, actions, checked, details);',"""card.append(summary, next, contact, actions, checked, details);
    if(window.SSFStatus)card.append(window.SSFStatus.report(area,resource));""")
edit('assets/handout.js','const details = element("div");',"""const details = element("div");
    if(window.SSFStatus)details.append(window.SSFStatus.badge(resource.sourceCheckedOn?'review':'pending',true));""")
edit('assets/discovery.js','card.append(number, icon, eyebrow, heading, summary);',"""card.append(number, icon, eyebrow);
      if(window.SSFStatus)card.append(window.SSFStatus.badge('topic'));
      card.append(heading,summary);""")
edit('explore-map.html','<div id="ga-map-graphic"','''<p class="ssf-hint">Choose any county to browse or suggest resources. <span id="ssf-state-note"></span> <a href="review.html#key">Card status key</a></p><div id="ga-map-graphic"''')
edit('explore-map.html','<details class="ssf-map-list" open><summary>Find a county','''<section class="ssf-panel" id="county-cards" hidden tabindex="-1" aria-label="County resources"></section><details class="ssf-map-list" open><summary>Find a county''')
edit('explore-map.html','Gold = published guides. Select a place, then select again or continue.','Gold = browsable local guides. Select a place to continue.')
edit('explore-map.html','Gold = published guides. Select a county, then select again or open its guide.','Gold = browsable local guides. Check each resource independently.')
m='assets/explore-map.js'
edit(m,'  function countyURL(code) {',"""  function countyPage(code){return 'find-help.html?area=fl-'+encodeURIComponent(code);}
  function countyURL(code) {""")
edit(m,'link.href = countyURL(code);','link.href = window.SSFCountyDirectory?.[code]?countyPage(code):countyURL(code);')
edit(m,'link.setAttribute("href", countyURL(code));','link.setAttribute("href", window.SSFCountyDirectory?.[code]?countyPage(code):countyURL(code));')
edit('assets/phase3-map-ui.js','if(current===entry){','if(entry.direct||current===entry){')
edit('assets/phase3-map-ui.js','event.preventDefault();choose(entry);action.focus();','event.preventDefault();if(entry.direct){window.location.assign(entry.href);return;}choose(entry);action.focus();')
edit(m,'count.textContent = guideCount(ids.length);',"""count.textContent = window.SSFCountyDirectory?.[code]?'Browse local guide':guideCount(ids.length);""")
edit(m,'if (code === selectedCounty) link.setAttribute("aria-current", "location");\n      const title',"""if (window.SSFCountyDirectory?.[code]) link.setAttribute('class','has-guides');
      if (code === selectedCounty) link.setAttribute("aria-current", "location");
      const title""")
edit(m,"href:ids.length===1?route(ids[0]):countyURL(code),actionLabel:ids.length===1?tr('Open local guide','Abrir guía local'):undefined","href:window.SSFCountyDirectory?.[code]?countyPage(code):ids.length===1?route(ids[0]):countyURL(code),direct:!!window.SSFCountyDirectory?.[code],actionLabel:window.SSFCountyDirectory?.[code]?tr('Browse county resources','Ver recursos del condado'):ids.length===1?tr('Open local guide','Abrir guía local'):undefined")
edit(m,"onChoose:()=>showPostal(code)","onChoose:()=>{showPostal(code);window.SSFStatus?.county(code,name,selectedState)}")
edit(m,"clearSelection();postal.hidden=true;","clearSelection();postal.hidden=true;window.SSFStatus?.county(selectedCounty,counties[selectedCounty],selectedState);")
edit(m,'byId("county-discovery").hidden = !selectedCounty;',"""byId("county-discovery").hidden = !selectedCounty;
    const note=byId('ssf-state-note');
    if(note)note.textContent=selectedState==='FL'?(window.SSFCountyDirectory?'All 67 Florida counties have browsable guides. Verification is shown on each card.':'Directory data could not load. Reload to retry.'):'';
    window.SSFStatus?.county(selectedCounty,counties[selectedCounty],selectedState);""")
edit(m,'    readURL();\n    render();\n  }, { once: true });',"""    readURL();
    render();
    if(selectedCounty && (!location.hash||location.hash==='#county-cards')) window.addEventListener('load',()=>{const p=byId('county-cards');p.focus();p.scrollIntoView();},{once:true});
  }, { once: true });""")
print('Local preview',out)

(out/'START.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="robots" content="noindex,nofollow"><title>SSF county preview</title><meta http-equiv="refresh" content="0; url=explore-map.html?country=US&amp;state=FL"><a href="explore-map.html?country=US&amp;state=FL">Open the Florida county map</a></html>''')
edit('assets/phase8c-share.js',"[r.title, 'Guide: '","[r.title, r.sourceCheckedOn?'Service source checked':'Not yet verified by SSF', 'Guide: '")
edit('assets/phase8c-share.js',"article.append(el('h2',lines[0]));","if(window.SSFStatus) article.append(window.SSFStatus.badge(r.sourceCheckedOn?'review':'pending',true));article.append(el('h2',lines[0]));")
edit('assets/handout.js','"Guide source check: " + area.reviewed','(resource.sourceCheckedOn?"Service source checked. ":"Not yet verified by SSF. ")+"Guide source check: " + area.reviewed')

s=(out/'review.html').read_text()
s=re.sub('<main .*?</main>',(K/'county.html.template').read_text(),s,flags=re.S)
s=s.replace('<title>Card status and corrections | Single Step Forward</title>','<title>County resources | Single Step Forward</title>')
(out/'county.html').write_text(s)
tag('county.html','',True,True)
edit('county.html','</head>','<script src="assets/county-index.js" defer></script><script src="assets/county-page.js" defer></script></head>')
shutil.copyfile(K/'county-page.js',out/'assets/county-page.js')
edit('assets/guide.js',' source-checked resources',' local resources')

for n in ('find-help.html','find-help/find-help.html','assets/find-help.html'):
 p=out/n;s=p.read_text();s=re.sub(r'<a href="(?:\.\./)?review-sheets/savannah-chatham-review\.csv">[^<]*</a>', '<a href="'+('../' if '/' in n else '')+'review.html">Card status and corrections</a>',s);p.write_text(s)

edit('assets/guide.js','actions.append(makeLink(resource.source.toLowerCase()', 'if(resource.url) actions.append(makeLink(resource.source.toLowerCase()')
edit('assets/guide.js','card.append(makeElement("p", "phase6-print-url", "Website: " + resource.url));','if(resource.url)card.append(makeElement("p", "phase6-print-url", "Website: " + resource.url));')
edit('assets/guide.js','"Guide source checked " + (area.reviewed || "date not supplied")','(area.pendingCounty?"Not yet verified by SSF":"Guide review date: "+(area.reviewed||"date not supplied"))')
edit('assets/area.js','"Find trusted local and official help in "','"Find local resource starting points in "')
edit('assets/area.js','"Source-checked local starting points for "','"Local starting points requiring independent confirmation for "')
edit('assets/phase8c-share.js',"'Guide source checked: '+(area.reviewed || 'Date not supplied')","area.pendingCounty?'County research status: '+area.reviewed:'Guide review date: '+(area.reviewed || 'Date not supplied')")
edit('assets/phase8c-share.js',"r.url && 'Provider website: '+r.url","r.url && (r.pending?'Directory website: ':'Provider website: ')+r.url")
edit('assets/handout.js','const link = element("a", resource.url);','const target=resource.url||(window.SSFResourceShare?window.SSFResourceShare.linkFor(area,resource):new URL("../find-help.html?area="+encodeURIComponent(area.id)+"#resource-"+encodeURIComponent(resource.id),assetRoot).href);\n    const link = element("a",resource.url||"Open this SSF research lead");')
edit('assets/handout.js','link.href = resource.url;','link.href = target;')
edit('assets/handout.js','qrLink(resource.url, "Open " + resource.title)','qrLink(target, "Open " + resource.title)')
edit('assets/handout.js','"Guide source check: " + area.reviewed','"Guide review: " + area.reviewed')
# A normal guide entry point for the old Volusia edition remains available inside the unified county view.
edit('assets/area.js','const scopeNote = document.querySelector("[data-area-scope-note]");','if(area.pendingCounty&&area.id===\'fl-12127\'){\n        const a=document.createElement(\'a\');a.href=\'find-help.html?area=volusia\';a.textContent=\'Open the existing Volusia guide\';document.querySelector(\'[data-area-scope-note]\')?.parentNode?.append(a);\n      }\n      const scopeNote = document.querySelector("[data-area-scope-note]");')

edit('assets/guide.js','if(resource.url) actions.append(makeLink(resource.source.toLowerCase().includes("official") ? "Official website ↗" : "Visit website ↗"','if(resource.url) actions.append(makeLink(resource.pending?"Visit directory ↗":resource.source.toLowerCase().includes("official") ? "Official website ↗" : "Visit website ↗"')

edit('assets/explore-map.js','title.textContent = name + " · " + guideCount(count);','title.textContent = name + " · " + (window.SSFCountyDirectory?.[code]?"Browse local guide":guideCount(count));')
edit('assets/area.js','element.hidden = !usJurisdiction','element.hidden = !usJurisdiction || !!area.pendingCounty')

edit('assets/explore-map.js','label:name,count,parent:states[selectedState]','label:name,count:window.SSFCountyDirectory?.[code]?Math.max(1,count):count,parent:states[selectedState]')
