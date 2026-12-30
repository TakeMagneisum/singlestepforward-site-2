const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
for(const page of ['find-help.html','assets/find-help.html','find-help/find-help.html']){
 const html=fs.readFileSync(page,'utf8');
 const scripts=[...html.matchAll(/<script src="([^"?]+)[^"]*" defer>/g)].map(m=>path.join(path.dirname(page),m[1]));
 const areaAt=scripts.indexOf('assets/area.js');assert(areaAt>0,page);assert.equal(scripts[areaAt-1],'assets/county-editions.js');
 assert(html.includes('value="fl-12097"'));assert(!html.includes('\x01'));
 for(const id of ['fl-12001','fl-12097','fl-12127','fl-12133','volusia','fl-99999']){
  const window={location:new URL('https://demo.invalid/ssf/'+page+'?area='+id),localStorage:{getItem:()=>null,setItem(){}},history:{replaceState(){}}};
  const document={body:{classList:{contains:x=>x==='finder-page'},dataset:{}},readyState:'loading',addEventListener(){},querySelector:()=>null,querySelectorAll:()=>[],getElementById:()=>null};
  const ctx=vm.createContext({window,document,URL,URLSearchParams});
  for(const script of scripts.slice(0,areaAt+1))if(/\/(?:[a-z-]*resources|resources|expanded-editions|county-editions|area)\.js$/.test(script))vm.runInContext(fs.readFileSync(script,'utf8'),ctx,{filename:script});
  if(id==='fl-99999')assert(!window.SSF_CURRENT_AREA);else assert.equal(window.SSF_CURRENT_AREA.id,id,page);
  if(id.startsWith('fl-')&&id!=='fl-99999')assert(window.SSF_RESOURCES.length>=5&&window.SSF_RESOURCES.every(r=>r.pending&&!r.phone&&!r.address));
 }
}
console.log('Actual HTML script order and area bootstrap passed for all three finder entry points and representative routes.');
