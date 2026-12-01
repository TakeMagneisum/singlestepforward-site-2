'use strict';
// Source-level and DOM simulation, not actual browser/AT verification.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
process.chdir(path.resolve(__dirname,'..'));
const read=f=>fs.readFileSync(f,'utf8');
const walk=n=>[n,...n.children.flatMap(walk)];
class El {
 constructor(tag){this.tag=tag;this.children=[];this.attrs={};this.handlers={};this.hidden=false;this.classes=new Set();this.classList={add:k=>this.classes.add(k),remove:k=>this.classes.delete(k)};}
 set textContent(t){this.text=String(t);this.children=[];}get textContent(){return this.text||this.children.map(n=>n.textContent).join(' ');}
 setAttribute(k,v){this.attrs[k]=String(v);}getAttribute(k){return this.attrs[k]??null;}
 append(...ns){ns.forEach(n=>{n.parentElement=this;this.children.push(n);});}replaceChildren(...ns){this.children=[];this.text='';this.append(...ns);}
 get childElementCount(){return this.children.length;}
 addEventListener(k,fn){this.handlers[k]=fn;}focus(){this.focused=true;}scrollIntoView(){this.scrolled=true;}select(){this.selected=true;}remove(){if(this.parentElement)this.parentElement.children=this.parentElement.children.filter(n=>n!==this);}
 querySelectorAll(s){return walk(this).slice(1).filter(n=>s.startsWith('.')?(n.className||'').split(' ').includes(s.slice(1))||n.classes.has(s.slice(1)):n.tag===s);}
 querySelector(s){return this.querySelectorAll(s)[0]||null;}
}
const body=new El('body'),head=new El('head'),grid=new El('div'),status=new El('p');status.id='ssf-resource-link-status';body.append(grid,status);
const clipboard=[],shares=[],pdfFiles=[],events={};let legacy=false,printed=0,revoked=0;
const doc={currentScript:{src:'https://demo.invalid/project/assets/phase8c-share.js?v=phase8c'},createElement:t=>new El(t),createElementNS:(_,t)=>new El(t),body,head,getElementById:id=>walk(body).find(n=>n.id===id)||null,execCommand:()=>legacy};
const nav={clipboard:{writeText:async t=>clipboard.push(t)},share:async o=>shares.push(o)};
const win={location:new URL('https://demo.invalid/project/assets/find-help.html?area=liberty&need=food#resource-example'),addEventListener:(e,fn)=>events[e]=fn,scrollTo(){},print(){printed++;}};
const ctx=vm.createContext({document:doc,window:win,navigator:nav,URL,URLSearchParams,Blob,setTimeout,clearTimeout});
for(const f of ['colorado-resources','massachusetts-resources','new-york-resources','illinois-resources','city-resources','expanded-editions','resources','vendor/qr','phase8c-share'])vm.runInContext(read('assets/'+f+'.js'),ctx,{filename:f});
const S=win.SSFResourceShare,areas=Object.values(win.SSF_RESOURCE_AREAS),urls=new Set();let count=0;
for(const a of areas)for(const r of a.resources){const url=S.linkFor(a,r),u=new URL(url);assert.equal(u.pathname,'/project/find-help.html');assert.equal(u.searchParams.get('area'),a.id);assert.equal(u.hash,'#resource-'+r.id);assert.equal([...u.searchParams].length,1);assert(!urls.has(url));urls.add(url);const txt=S.textFor(a,r);for(const field of [r.title,r.summary,r.next,r.scope,r.source,r.phoneDisplay||r.phone,r.address,r.url,a.reviewed])if(field)assert(txt.includes(field));assert(txt.includes(url));count++;}
assert.equal(count,3487);
const area=areas.find(a=>a.id==='liberty'),r=area.resources.find(r=>r.phone&&r.address)||area.resources.find(r=>r.phone);
function render(resource){const c=new El('article'),contact=new El('div'),actions=new El('div'),details=new El('details');contact.className='resource-detail';actions.className='resource-actions';if(resource.phone||resource.phoneDisplay)contact.append(new El('p'));if(resource.address)contact.append(new El('p'));if(resource.email)contact.append(new El('p'));c.append(contact,actions,details);S.attach(c,area,resource);grid.append(c);return c;}
const card=render(r),find=(label)=>walk(card).find(n=>n.tag==='button'&&n.attrs['aria-label']?.startsWith(label+':'));
const press=async label=>{const b=find(label);assert(b,label);await b.handlers.click();return b;};
(async()=>{
 await press('Copy number');assert.equal(clipboard.at(-1),r.phone);
 await press('Copy website');assert.equal(clipboard.at(-1),r.url);
 await press('Copy card');assert.equal(clipboard.at(-1),S.textFor(area,r));
 await press('Copy link');assert.equal(clipboard.at(-1),S.linkFor(area,r));
 await press('Share card');assert.equal(shares.at(-1).url,S.linkFor(area,r));assert(!shares.at(-1).url.includes('need='));
 nav.share=async()=>{const e=Error();e.name='AbortError';throw e;};let before=clipboard.length;await press('Share card');assert.equal(clipboard.length,before);
 nav.share=async()=>{throw Error('denied');};await press('Share card');assert.equal(clipboard.at(-1),S.textFor(area,r));
 nav.clipboard={writeText:async()=>{throw Error('denied');}};legacy=true;await press('Copy link');assert.match(card.querySelector('.ssf-portability-status').textContent,/copied/);assert(!body.children.some(n=>n.tag==='textarea'));
 legacy=false;await press('Copy link');assert.equal(card.querySelector('.ssf-copy-fallback').hidden,false);assert.equal(card.querySelector('.ssf-copy-fallback').querySelector('textarea').value,S.linkFor(area,r));
 const qr=await press('Show QR');assert.equal(qr.attrs['aria-expanded'],'true');const qrPanel=card.querySelector('.ssf-qr-disclosure');assert.equal(qrPanel.querySelector('a').href,S.linkFor(area,r));assert(qrPanel.querySelector('svg'));await qr.handlers.click();assert(qrPanel.hidden);
 assert(S.openTarget(grid,area.resources,()=>assert.fail('unnecessary reset'),'#resource-'+r.id));assert(card.querySelector('details').open&&card.focused&&card.scrolled);
 assert(!S.openTarget(grid,area.resources,()=>assert.fail('unknown ID reset'),'#resource-obsolete'));assert(!status.hidden);
 const second=area.resources.find(x=>x!==r);assert(S.openTarget(grid,area.resources,()=>render(second),'#resource-'+second.id));assert(status.hidden);
 const origin=await press('Print card');const preview=doc.getElementById('ssf-card-print');assert(preview&&body.classes.has('ssf-single-print'));for(const v of [r.summary,r.next,r.url,area.reviewed])assert(preview.textContent.includes(v));assert(preview.querySelector('a').href===S.linkFor(area,r));const print=walk(preview).find(n=>n.tag==='button'&&n.attrs['aria-label'].startsWith('Print or save as PDF:'));print.handlers.click();assert.equal(printed,1);
 // Execute actual single-card PDF builder using already loaded assets in VM and capture bytes.
 win.PDFLib=require(path.resolve('assets/vendor/pdf-lib.min.js'));vm.runInContext(read('assets/vendor/sheet-font.js'),ctx);const builder=new Function('window',read('assets/sheet-pdf.js').split('\n(function () {')[0]+'\nreturn buildSheetPDF;')(win);win.buildSheetPDF=async data=>{const bytes=await builder(data);pdfFiles.push({data,bytes});return bytes;};
 const pdf=walk(preview).find(n=>n.tag==='button'&&n.attrs['aria-label'].startsWith('Get PDF directly:'));await pdf.handlers.click();assert.equal(pdfFiles.length,1);assert.equal(pdfFiles[0].data.entries[0].url,S.linkFor(area,r));assert(preview.textContent.includes('PDF ready'));
 const back=walk(preview).find(n=>n.tag==='button'&&n.attrs['aria-label'].startsWith('Back to guide:'));back.handlers.click();assert(!body.classes.has('ssf-single-print')&&origin.focused&&!doc.getElementById('ssf-card-print'));
 const out=process.argv[2];if(out){fs.mkdirSync(out,{recursive:true});fs.writeFileSync(path.join(out,'individual.pdf'),pdfFiles[0].bytes);fs.writeFileSync(path.join(out,'expected.json'),JSON.stringify(pdfFiles[0].data));for(const [i,[a,res]] of [[area,r],[areas.find(a=>a.id==='london-enfield'),areas.find(a=>a.id==='london-enfield').resources[0]],areas.flatMap(a=>a.resources.map(r=>[a,r])).sort((a,b)=>S.linkFor(b[0],b[1]).length-S.linkFor(a[0],a[1]).length)[0]].entries()){const u=S.linkFor(a,res),svg=S.qrFor(u);const serialize=n=>`<${n.tag} ${Object.entries(n.attrs).map(([k,v])=>`${k}="${v}"`).join(' ')}>${n.children.map(serialize).join('')}</${n.tag}>`;fs.writeFileSync(path.join(out,`qr-${i}.svg`),serialize(svg).replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" '));fs.writeFileSync(path.join(out,`qr-${i}.txt`),u);}}
 const future={...r,id:'svc-qa-future-fields',email:'test@example.invalid',sourceUrl:'https://example.invalid/source',sourceCheckedOn:'2026-11-28',serviceAreaSource:'https://example.invalid/scope',serviceAreaCheckedOn:'2026-11-29'};nav.clipboard={writeText:async t=>clipboard.push(t)};const futureCard=render(future);const emailButton=walk(futureCard).find(n=>n.tag==='button'&&n.attrs['aria-label']?.startsWith('Copy email:'));assert(emailButton);await emailButton.handlers.click();assert.equal(clipboard.at(-1),future.email);for(const value of [future.email,future.sourceUrl,future.sourceCheckedOn,future.serviceAreaSource,future.serviceAreaCheckedOn])assert(S.textFor(area,future).includes(value));console.log('Future field test: email copy and source/service-area evidence dates retained in shared text (synthetic fixture).');
 console.log(`${count} distinct resource deep links and full public field parity; copy fields/card/link, share/cancel/fallback, QR toggle/link, deep-link focus/reset/unknown, native print preview and direct PDF executed, close/focus restored (simulated DOM).`);
})().catch(e=>{console.error(e);process.exitCode=1;});
