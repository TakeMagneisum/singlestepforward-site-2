from pathlib import Path
import sys,subprocess
root=Path(sys.argv[1]).resolve();preview=Path(sys.argv[2]).resolve()
s=(root/'scripts/phase6-handout.cjs').read_text().replace("require('node:path').resolve(__dirname,'..')","process.cwd()")
s=s.replace("'expanded-editions','resources'","'expanded-editions','resources','county-editions'")
s=s.replace("load('assets/handout.js');","document.currentScript={src:'https://demo.invalid/project/assets/handout.js'};load('assets/status.js');load('assets/handout.js');")
s+="""
sessionStorage.getItem=k=>saved[k]??null;sessionStorage.setItem=(k,v)=>saved[k]=v;sessionStorage.removeItem=k=>delete saved[k];
const area=window.SSF_RESOURCE_AREAS['fl-12001'];
const picks=[area.resources.find(r=>r.url),area.resources.find(r=>!r.url)];
for(const r of picks)cards.append(window.SSFHandout.choice(area,r));
const freshBoxes=document.querySelectorAll('input[data-sheet-key]').slice(-2),freshShortcuts=document.querySelectorAll('[data-sheet-review-shortcut]').slice(-2);
for(const b of freshBoxes){b.checked=true;b.handlers.change();}
freshShortcuts[0].handlers.click();assert.equal(get('sheet-items').children.length,2);
for(const [i,entry] of get('sheet-items').children.entries()){
 const text=walk(entry).map(x=>x.textContent||'').join(' ');
 assert(text.includes('Not yet verified by SSF'));
 const href=entry.children[1].href;
 if(i===0)assert.equal(href,picks[0].url);else assert.equal(href,'https://demo.invalid/project/find-help.html?area='+area.id+'#resource-'+picks[1].id);
}
console.log('New referral and name-only lead selected together; handout preserves warning and QR/link fallback.');
"""
subprocess.run(['node','-'],cwd=preview,input=s,text=True,check=True)
