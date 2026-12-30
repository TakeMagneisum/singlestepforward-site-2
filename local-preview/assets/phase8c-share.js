/* Public resource portability. No storage, external QR service, or visitor text. */
(function(){
  'use strict';
  const root = new URL('../', document.currentScript.src);
  const linkFor = (area, resource) => {
    const url = new URL('find-help.html', root);
    url.searchParams.set('area', area.id);
    url.hash = 'resource-' + encodeURIComponent(resource.id);
    return url.href;
  };
  const fields = (area, r) => [r.title, r.sourceCheckedOn?'Service source checked':'Not yet verified by SSF', 'Guide: '+area.label, r.scope && 'Service area: '+r.scope, r.source && 'Source type: '+r.source, r.urgent && 'Urgent support', r.summary, r.next && 'Next step: '+r.next, (r.phoneDisplay || r.phone) && 'Contact: '+(r.phoneDisplay || r.phone), r.address && 'Location: '+r.address, r.email && 'Email: '+r.email, r.sourceUrl && 'Source URL: '+r.sourceUrl, r.sourceCheckedOn && 'Service source checked: '+r.sourceCheckedOn, r.serviceAreaSource && 'Service-area source: '+r.serviceAreaSource, r.serviceAreaCheckedOn && 'Service-area source checked: '+r.serviceAreaCheckedOn, r.url && (r.pending?'Directory website: ':'Provider website: ')+r.url, area.pendingCounty?'County research status: '+area.reviewed:'Guide review date: '+(area.reviewed || 'Date not supplied'), 'Confirm current eligibility, hours and availability directly with the provider. In immediate danger, contact emergency services where you are.', 'Shared via Single Step Forward: '+linkFor(area,r)].filter(Boolean);
  const textFor = (a,r) => fields(a,r).join('\n\n');
  const el = (tag, text, cls) => {const n=document.createElement(tag);if(text)n.textContent=text;if(cls)n.className=cls;return n;};
  const paths={copy:'M8 8h12v12H8z M4 16V4h12',link:'M10 13l4-4 M8 15l-2 2a4 4 0 0 1-6-6l4-4a4 4 0 0 1 6 0 M14 9l2-2a4 4 0 0 1 6 6l-4 4a4 4 0 0 1-6 0',qr:'M3 3h6v6H3z M15 3h6v6h-6z M3 15h6v6H3z M15 15h2v2h-2z M19 15h2v6h-6v-2',print:'M6 8V3h12v5 M6 17H3V9h18v8h-3 M6 14h12v7H6z M17 11h1',share:'M12 15V3 M7 8l5-5 5 5 M5 12H3v9h18v-9h-2'};
  function icon(name){const ns='http://www.w3.org/2000/svg',s=document.createElementNS(ns,'svg'),p=document.createElementNS(ns,'path');for(const [k,v] of Object.entries({viewBox:'0 0 24 24',width:20,height:20,fill:'none',stroke:'currentColor','stroke-width':'1.7','stroke-linecap':'round','stroke-linejoin':'round','aria-hidden':'true',focusable:'false'}))s.setAttribute(k,v);p.setAttribute('d',paths[name]);s.append(p);return s;}
  function button(label, action, title, fn){const b=el('button',null,'ssf-copy-action');b.type='button';b.append(icon(action),el('span',label));b.setAttribute('aria-label',label+': '+title);b.addEventListener('click',fn);return b;}
  async function copy(text, status, fallback, label, origin){
    try{if(!navigator.clipboard?.writeText)throw Error('unavailable');await navigator.clipboard.writeText(text);status.textContent=label+' copied.';fallback.hidden=true;return true;}catch{}
    const box=el('textarea');box.value=text;box.readOnly=true;box.setAttribute('aria-label','Text to copy');box.className='ssf-copy-temp';document.body.append(box);let ok=false;
    try{box.select();ok=document.execCommand('copy')===true;}catch{}finally{box.remove();origin?.focus();}
    if(ok){status.textContent=label+' copied.';fallback.hidden=true;return true;}
    fallback.hidden=false;fallback.querySelector('textarea').value=text;status.textContent='Automatic copy unavailable. Select and copy the text below.';return false;
  }
  function qrFor(url){
    if(!window.SSFQrEncoder)throw Error('QR unavailable');const q=new window.SSFQrEncoder(0,0);q.addData(url);q.make();const n=q.getModuleCount(),ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg'),bg=document.createElementNS(ns,'rect'),p=document.createElementNS(ns,'path');svg.setAttribute('viewBox',`-4 -4 ${n+8} ${n+8}`);svg.setAttribute('shape-rendering','crispEdges');svg.setAttribute('aria-hidden','true');bg.setAttribute('x',-4);bg.setAttribute('y',-4);bg.setAttribute('width',n+8);bg.setAttribute('height',n+8);bg.setAttribute('fill','#fff');let d='';for(let y=0;y<n;y++)for(let x=0;x<n;x++)if(q.isDark(y,x))d+=`M${x} ${y}h1v1h-1z`;p.setAttribute('d',d);p.setAttribute('fill','#000');svg.append(bg,p);return svg;
  }
  function qrPanel(url){const panel=el('div',null,'ssf-resource-qr');try{panel.append(qrFor(url));}catch{panel.append(el('p','QR unavailable. Use the link below.'));}const a=el('a',url);a.href=url;panel.append(a);return panel;}
  let preview=null, previous=null, pdfURL='', generation=0;
  const pending=new Map();
  function loadPDFAsset(name,path){
    if(window[name])return Promise.resolve();
    if(pending.has(name))return pending.get(name);
    const promise=new Promise((resolve,reject)=>{const script=el('script');const finish=ok=>{clearTimeout(timer);script.onload=script.onerror=null;if(ok&&window[name])resolve();else{script.remove();reject(Error('PDF asset unavailable'));}};const timer=setTimeout(()=>finish(false),20000);script.src=new URL('assets/'+path,root).href;script.onload=()=>finish(true);script.onerror=()=>finish(false);document.head.append(script);}).finally(()=>pending.delete(name));pending.set(name,promise);return promise;
  }
  function clearPDF(){generation++;if(pdfURL)URL.revokeObjectURL(pdfURL);pdfURL='';}
  async function makePDF(area,r,b,status,result){
    clearPDF();result.replaceChildren();const current=generation;b.disabled=true;status.textContent='Preparing PDF…';
    try{await Promise.all([loadPDFAsset('PDFLib','vendor/pdf-lib.min.js'),loadPDFAsset('SSFPdfAssets','vendor/sheet-font.js')]);if(current!==generation)return;
      const url=linkFor(area,r);const data=fields(area,r);const bytes=await window.buildSheetPDF({title:'Your resource card',intro:['Single Step Forward - public resource information. Confirm directly with the provider.'],large:false,entries:[{url,fields:data.map((v,i)=>[v,i===0?14:11,i===data.length-1?url:v.startsWith('Provider website: ')?r.url:null])}],credit:null});if(current!==generation)return;
      pdfURL=URL.createObjectURL(new Blob([bytes],{type:'application/pdf'}));const open=el('a','Open PDF','ssf-copy-action'),save=el('a','Save PDF','ssf-copy-action');open.href=save.href=pdfURL;open.target='_blank';open.rel='noopener noreferrer';save.download='Resource-card.pdf';result.append(open,save);status.textContent='PDF ready. Open or save only if safe.';open.focus();
    }catch{if(current===generation)status.textContent='PDF could not be created. Try again or use Print or save as PDF.';}
    finally{if(current===generation)b.disabled=false;}
  }
  window.addEventListener('pagehide',clearPDF);
  function closePrint(){if(!preview)return;clearPDF();preview.remove();preview=null;document.body.classList.remove('ssf-single-print');previous?.focus();previous=null;}
  function printPreview(area,r,origin){
    if(preview)closePrint();previous=origin;preview=el('section',null,'ssf-card-print');preview.id='ssf-card-print';preview.setAttribute('aria-label','Individual resource print preview');const heading=el('h1','Your resource card');heading.tabIndex=-1;const tools=el('div',null,'ssf-print-tools');const back=button('Back to guide','link',r.title,closePrint);const print=button('Print or save as PDF','print',r.title,()=>window.print());const pdfStatus=el('p',null,'ssf-portability-note'),pdfResult=el('div',null,'ssf-print-tools');pdfStatus.setAttribute('role','status');const pdf=button('Get PDF directly','print',r.title,()=>makePDF(area,r,pdf,pdfStatus,pdfResult));tools.append(back,print,pdf);preview.append(heading,tools,pdfStatus,pdfResult,el('p','Printing or saving may leave a record on this device. Use only if safe.','ssf-portability-note'));const lines=fields(area,r);const article=el('article',null,'ssf-card-print-content');if(window.SSFStatus) article.append(window.SSFStatus.badge(r.sourceCheckedOn?'review':'pending',true));article.append(el('h2',lines[0]));for(const line of lines.slice(1,-1))article.append(el('p',line));article.append(qrPanel(linkFor(area,r)));preview.append(article);document.body.append(preview);document.body.classList.add('ssf-single-print');heading.focus();window.scrollTo(0,0);
  }
  function attach(card,area,r){
    card.id='resource-'+encodeURIComponent(r.id);
    const actions=el('div',null,'ssf-portability');const status=el('p',null,'ssf-portability-status');status.setAttribute('role','status');status.setAttribute('aria-live','polite');status.setAttribute('aria-atomic','true');const fallback=el('div',null,'ssf-copy-fallback');fallback.hidden=true;const text=el('textarea');text.readOnly=true;text.rows=4;text.setAttribute('aria-label','Resource information to copy manually');fallback.append(text);
    const addCopy=(parent,label,value,kind)=>{if(!value)return;const b=button(label,'copy',r.title,()=>copy(value,status,fallback,kind,b));parent.append(b);};
    const contact=card.querySelector('.resource-detail');const lines=contact?.querySelectorAll('p')||[];let i=0;
    if(r.phoneDisplay||r.phone){const line=lines[i++];if(line){addCopy(line,r.phone?'Copy number':'Copy contact',r.phone||r.phoneDisplay,r.phone?'Contact number':'Contact');if(r.phone && r.phoneDisplay && /[;·]|\b(?:ext|extension)\b/i.test(r.phoneDisplay))addCopy(line,'Copy contact details',r.phoneDisplay,'Contact details');}}
    if(r.address){const line=lines[i++];if(line)addCopy(line,'Copy address',r.address,'Address');}
    if(r.email){const line=lines[i++];if(line)addCopy(line,'Copy email',r.email,'Email address');}
    const provider=card.querySelector('.resource-actions');if(provider)addCopy(provider,'Copy website',r.url,'Website link');
    addCopy(actions,'Copy card',textFor(area,r),'Resource details');addCopy(actions,'Copy link',linkFor(area,r),'Resource link');
    const qr=el('div',null,'ssf-qr-disclosure');qr.hidden=true;qr.id=card.id+'-qr';const toggle=button('Show QR','qr',r.title,()=>{qr.hidden=!qr.hidden;toggle.setAttribute('aria-expanded',String(!qr.hidden));toggle.querySelector('span').textContent=qr.hidden?'Show QR':'Hide QR';toggle.setAttribute('aria-label',(qr.hidden?'Show QR':'Hide QR')+': '+r.title);if(!qr.hidden&&!qr.childElementCount)qr.append(el('p','Scan to open this resource. Only share when safe.'),qrPanel(linkFor(area,r)));});toggle.setAttribute('aria-expanded','false');toggle.setAttribute('aria-controls',qr.id);actions.append(toggle);
    const pr=button('Print card','print',r.title,()=>printPreview(area,r,pr));actions.append(pr);
    const share=button('Share card','share',r.title,async()=>{if(navigator.share){try{await navigator.share({title:r.title,text:fields(area,r).slice(0,-1).join('\n\n'),url:linkFor(area,r)});status.textContent='Sharing completed.';return;}catch(e){if(e?.name==='AbortError')return;}}await copy(textFor(area,r),status,fallback,'Resource details',share);});actions.append(share);
    card.append(actions,status,fallback,qr);
  }
  function targetId(hash){return hash.startsWith('#resource-')?hash.slice(1):null;}
  function openTarget(grid, resources, reset, hash=window.location.hash){const status=document.getElementById('ssf-resource-link-status');if(status)status.hidden=true;grid.querySelectorAll('.ssf-linked-resource').forEach(c=>c.classList.remove('ssf-linked-resource'));const id=targetId(hash);if(!id)return false;const r=resources.find(r=>'resource-'+encodeURIComponent(r.id)===id);if(!r){if(status){status.hidden=false;status.textContent='This resource link is no longer available in this guide. Browse the current listings or choose another guide.';}return false;}let card=document.getElementById(id);if(!card){reset();card=document.getElementById(id);}if(!card)return false;const d=card.querySelector('details');if(d)d.open=true;card.classList.add('ssf-linked-resource');card.tabIndex=-1;card.focus({preventScroll:true});card.scrollIntoView({block:'start',behavior:'auto'});return true;}
  window.SSFResourceShare={attach,openTarget,linkFor,textFor,qrFor,copy};
})();
