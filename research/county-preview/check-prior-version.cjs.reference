const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=f=>fs.readFileSync(f,'utf8');
class Element {
 constructor(tag){this.tag=tag;this.children=[];this.dataset={};}
 setAttribute(k,v){this[k]=v}
 append(...nodes){this.children.push(...nodes)}
 replaceChildren(...nodes){this.children=nodes}
}
const panel=new Element('section'),window={},nodes={},document={createElement:t=>new Element(t),currentScript:{},getElementById:id=>id==='county-cards'?panel:(nodes[id]??=new Element('div'))};
const location={search:''};const ctx=vm.createContext({URL,URLSearchParams,window,document,location});
for(const m of read('explore-map.html').matchAll(/<script src="(assets\/(?:status|county-directory)\.js)"/g)){
 document.currentScript.src='https://example.invalid/ssf/'+m[1];
 vm.runInContext(read(m[1]),ctx);
}
const walk=n=>[n,...n.children.flatMap(walk)];
vm.runInContext(read('assets/county-index.js'),ctx);let total=0,names=0,ids=new Set();
assert.equal(Object.keys(window.SSFCountyDirectory).length,67);
for(const [g,d] of Object.entries(window.SSFCountyDirectory)){
 location.search='?state=FL&county='+g;vm.runInContext(read('assets/county-page.js'),ctx);assert.equal(nodes['county-heading'].textContent,window.SSFCountyIndex.states.FL.counties[g]+', Florida');
 const cards=walk(panel).filter(n=>n.tag==='article');
 assert.equal(cards.length,5+d.names.length);
 for(const c of cards){
  assert(c.className.includes('resource-card'));const b=c.children[0].children[1];assert.equal(b.children[0].textContent,'!');assert.equal(b.children[1].textContent,'Not yet verified by SSF');
  assert.equal(b.href,'https://example.invalid/ssf/review.html#key');
  assert(c.id.startsWith('FL-'+g+'-'));assert(!ids.has(c.id));ids.add(c.id);
  const links=walk(c).filter(n=>n.tag==='a').map(n=>n.href);
  assert(links.some(v=>v.startsWith('mailto:feedback@singlestepforward.com?')&&decodeURIComponent(v).includes(c.id)));
  assert(links.every(v=>/^(mailto:|https:\/\/)/.test(v)));
  if(links.length===2)names++;else assert.equal(links.length,3);
  total++;
 }
}
assert.equal(total,556);assert.equal(names,221);
window.SSFStatus.county('13179','Liberty','GA');assert(!walk(panel).some(n=>n.tag==='article'));
window.SSFStatus.county('','','');assert(panel.hidden&&!panel.children.length);
console.log({total,names,directories:total-names});
