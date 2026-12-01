#!/usr/bin/env python3
"""Deterministic display controls and standalone 404 copy; check by default."""
from pathlib import Path
import re, sys, os, base64
ROOT=Path(__file__).resolve().parent.parent
START='<!-- SSF DISPLAY START -->'; END='<!-- SSF DISPLAY END -->'
OPTIONS={
'appearance':('Appearance',[('system','System'),('light','Light'),('dark','Dark')]),
'text':('Text size',[('standard','Standard'),('large','Large (125%)'),('larger','Larger (150%)')]),
'spacing':('Reading spacing',[('standard','Standard'),('relaxed','Relaxed')]),
'contrast':('Contrast',[('system','System / standard'),('high','Higher contrast')]),
'motion':('Motion',[('system','Follow system'),('reduced','Reduce motion')]),
'density':('Layout spacing',[('comfortable','Comfortable'),('compact','Compact')])}
def field(k):
 label,opts=OPTIONS[k];return f'<label'+(' class="ssf-appearance"' if k=='appearance' else '')+f'><span>{label}</span><select data-ssf-preference="{k}">'+''.join(f'<option value="{v}">{text}</option>' for v,text in opts)+'</select></label>'
def controls():
 return START+'<div class="ssf-display" data-ssf-display hidden>'+'<details><summary>Accessibility settings</summary><div class="ssf-pref-panel"><p>Adjust this website without changing your browser settings. You can still use browser zoom.</p><div class="ssf-pref-grid">'+''.join(field(k) for k in OPTIONS if k!='appearance')+'</div><p>Calm View is separate: it uses dark colors, reduces motion and hides decorative artwork. Turn it off to use your chosen appearance. System reduced motion and forced colors always take priority.</p><p>Display settings are stored on this device when possible. Reset does not change language, Calm View, selected guides or handouts.</p><p role="status" data-ssf-pref-status></p><div class="ssf-pref-actions"><button type="button" data-ssf-pref-reset>Reset display settings</button><button type="button" data-ssf-pref-close>Close settings</button></div></div></details></div>'+END
QUICK_START='<!-- SSF QUICK START -->'; QUICK_END='<!-- SSF QUICK END -->'
def cycle():
 return '<button type="button" class="ssf-theme-cycle" data-ssf-theme-cycle hidden aria-label="Appearance: System; next: Dark" title="Appearance: System; next: Dark"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><g data-theme-icon="system"><rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8m-4-4v4"/></g><path data-theme-icon="dark" d="M20.8 14.3A9 9 0 0 1 9.7 3.2 9 9 0 1 0 20.8 14.3Z"/><g data-theme-icon="light"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/></g></svg></button>'
def quick(p,prefix):
 href=os.path.relpath(ROOT/'find-help.html',p.parent).replace(os.sep,'/')+'#guide'
 if p.name=='find-help.html':href='#guide'
 return QUICK_START+f'<a class="ssf-dawn-link" href="{href}"><img src="{prefix}dawn-portait.webp" width="32" height="32" alt=""><span>Dawn Assistance</span></a><button class="calm-toggle" type="button" data-calm-toggle aria-pressed="false">Calm View</button>'+cycle()+QUICK_END
extra404='''
@media screen {
html{--surface:#f7f4ea;--surface-raised:#fffdf7;--text:#17312f;--text-muted:#506b67;--control-border:#506b67;--focus-dark:#0b2d2b;--focus-light:#fffdf7}
html:is([data-ssf-theme=dark],[data-calm=true]){--calm-bg:#071a19;--calm-surface:#102b29;--calm-text:#fbf7ed;--calm-muted:#d0dcda;--calm-border:#6e8983;--calm-accent:#f2c55c;color-scheme:dark}
html:is([data-ssf-theme=dark],[data-calm=true]) body{background:var(--calm-bg);color:var(--calm-text)}
html:is([data-ssf-theme=dark],[data-calm=true]) .actions a{color:var(--calm-text);border-color:var(--calm-border)}
html:is([data-ssf-theme=dark],[data-calm=true]) .actions a:first-child{background:var(--calm-accent);color:var(--calm-bg)}
html:is([data-ssf-theme=dark],[data-calm=true]) .notice{background:#2d3024;color:#fff3cc}
html[data-ssf-spacing=relaxed] body{line-height:1.85}
header .ssf-display{margin-block:.6rem 0;background:var(--surface);color:var(--text);padding:.65rem;border-radius:.5rem}
html[data-ssf-density=compact] main{padding-block:1rem}
}
'''
count=0
for p in sorted(ROOT.rglob('*.html')):
 s=p.read_text();rel=p.relative_to(ROOT).as_posix();old=s
 if rel=='404.html':
  if START in s:s=re.sub(re.escape(START)+r'.*?'+re.escape(END),'',s,flags=re.S)
  s=re.sub(r'<!-- SSF P4 INLINE START -->.*?<!-- SSF P4 INLINE END -->','',s,flags=re.S)
  s=re.sub(r'<!-- SSF P4 STYLE START -->.*?<!-- SSF P4 STYLE END -->','',s,flags=re.S)
  # standalone path-safe CSS/JS, no network dependency on guessed base
  css=(ROOT/'assets/phase4.css').read_text()+extra404+(ROOT/'assets/phase8a.css').read_text()+(ROOT/'assets/phase8b.css').read_text()
  js=(ROOT/'assets/phase4-preferences.js').read_text()
  s=re.sub(re.escape(QUICK_START)+r'.*?'+re.escape(QUICK_END),'',s,flags=re.S)
  dawn=base64.b64encode((ROOT/'assets/dawn-portait.webp').read_bytes()).decode('ascii')
  dawnlink=f'<a class="ssf-dawn-link" data-recovery="find-help.html#guide" href="find-help.html#guide"><img src="data:image/webp;base64,{dawn}" width="32" height="32" alt=""><span>Dawn Assistance</span></a>'
  s=s.replace('</header>',QUICK_START+dawnlink+cycle()+QUICK_END+controls()+'</header>',1)
  s=s.replace('</head>','<!-- SSF P4 STYLE START --><style>'+css+'</style><!-- SSF P4 STYLE END --></head>',1)
  s=s.replace('</body>','<!-- SSF P4 INLINE START --><script>'+js+'</script><!-- SSF P4 INLINE END --></body>',1)
 else:
  match=re.search(r'<link[^>]+href="([^"?]*styles\.css)(?:\?[^" ]*)?"[^>]*>',s)
  if not match:continue
  prefix=match[1][:-len('styles.css')]
  s=re.sub(re.escape(START)+r'.*?'+re.escape(END),'',s,flags=re.S)
  s=re.sub(r'<!-- SSF P4 ASSETS START -->.*?<!-- SSF P4 ASSETS END -->','',s,flags=re.S)
  phase82 = rel in {"index.html","explore-map.html","discover.html","find-help.html","assets/find-help.html","find-help/find-help.html"}
  s=re.sub(r'<link rel="stylesheet" href="[^"?]*phase8a2\.css\?v=phase8a2">',"",s)
  extra82=f'<link rel="stylesheet" href="{prefix}phase8a2.css?v=phase8a2">' if phase82 else ""
  phase8c = rel in {"index.html","find-help.html","assets/find-help.html","find-help/find-help.html","learn/helping-others/index.html","learn/digital-safety/index.html"}
  extra8c=f'<link rel="stylesheet" href="{prefix}phase8c.css?v=phase8c">' if phase8c else ""
  s=re.sub(r'<link rel="stylesheet" href="[^"?]*phase8c\.css\?v=phase8c">',"",s)
  s=s.replace('</head>',f'<!-- SSF P4 ASSETS START --><link rel="stylesheet" href="{prefix}phase4.css"><script src="{prefix}phase4-preferences.js"></script><link rel="stylesheet" href="{prefix}phase8a.css">{extra82}<link rel="stylesheet" href="{prefix}phase8b.css?v=phase8b">{extra8c}<!-- SSF P4 ASSETS END --></head>',1)
  s=re.sub(re.escape(QUICK_START)+r'.*?'+re.escape(QUICK_END),'',s,flags=re.S)
  if '<header' in s:
   # Legacy home/discovery retain their original section links, with the same disclosure behavior.
   if not re.search(r'<button[^>]*class="menu-toggle"',s):
    s=s.replace('<nav aria-label="Main navigation">','<button type="button" class="menu-toggle" aria-controls="main-navigation" aria-expanded="false">Menu</button><nav aria-label="Main navigation" id="main-navigation" data-ssf-nav>',1)
   s=re.sub(r'<button class="calm-toggle"[^>]*>.*?</button>','',s,flags=re.S)
   # Mark the header only, never alter body forms or map controls.
   s=s.replace('class="shell nav-wrap"','class="shell nav-wrap ssf-compact-header"',1) if 'class="shell nav-wrap"' in s else s
   menu=re.search(r'<button[^>]*class="menu-toggle"',s)
   if not menu:raise SystemExit('Missing menu: '+rel)
   s=s[:menu.start()]+quick(p,prefix)+s[menu.start():]
   nav=re.search(r'<nav[^>]*id="main-navigation"[^>]*>.*?</nav>',s,re.S)
   if not nav:raise SystemExit('Missing nav: '+rel)
   s=s[:nav.end()-6]+controls()+s[nav.end()-6:]
  else:s=s.replace('<main ',QUICK_START+cycle()+QUICK_END+controls()+'<main ',1)
 count+=1
 if '--write' in sys.argv:p.write_text(s)
 elif s!=old:raise SystemExit('Display template stale: '+rel)
print(f'Phase 4 display template: {count} primary/legacy styled pages including standalone 404')
