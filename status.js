(()=>{
'use strict';
const root=document.currentScript?.src;
const link=p=>root?new URL('../'+p,root).href:p;
const el=(tag,cls='',txt='')=>{const n=document.createElement(tag);n.className=cls;n.textContent=txt;return n};
const anchor=(url,text,cls='')=>{const a=el('a',cls,text);a.href=url;return a};
const mail=(place,id,name='')=>{
 const subject=['SSF',place,id].filter(Boolean).join(' / ');
 return 'mailto:feedback@singlestepforward.com?subject='+encodeURIComponent(subject)+'&body='+encodeURIComponent([name,place,id,'','Suggested change or new resource:','Public source URL:','Date checked or effective date:','','Please omit private information and case details.'].join('\r\n'));
};
function badge(kind='pending',plain=false){
 const labels={pending:'Not yet verified by SSF',review:'Service source checked',topic:'Search results unverified',urgent:'Urgent contact · check region'};
 const a=plain?el('span'):anchor(link('review.html#key'),'');
 a.className='ssf-badge ssf-'+kind+(kind==='topic'?' ssf-pending':'');
 const icon=el('span','ssf-icon');
 icon.setAttribute('aria-hidden','true');
 icon.textContent=kind==='review'?'i':'!';
 a.append(icon,el('span','',labels[kind]));
 if(!plain)a.title='What this status means';
 return a;
}
const topics={
 food:['Find food','Search for a nearby pantry. Confirm pickup times before traveling. A warehouse may not serve visitors.','https://www.feedingflorida.org/our-network/find-your-food-bank/'],
 wic:['WIC nutrition support','Find the county WIC office and ask about an appointment. The office determines eligibility.','https://www.floridahealth.gov/individual-family-health/womens-health/wic/'],
 elder:['Help for older adults','Find the county helpline for information and referrals to local services.','https://elderaffairs.org/about-us/elder-helpline-1-800-963-5337/'],
 child:['Childcare and preschool','Find the local coalition for School Readiness or voluntary prekindergarten. Ask about eligibility and openings.','https://www.fldoe.org/schools/early-learning/directory/'],
 legal:['Civil legal aid','Search by county and legal issue. Confirm intake requirements and whether the provider can take the case.','https://www.floridalawhelp.org/find-provider']
};

function county(g,place,state){
 const panel=document.getElementById('county-cards');
 if(!panel)return;
 if(!panel.dataset)panel.dataset={};
 panel.hidden=!g;
 if(!g){panel.replaceChildren();panel.dataset.geo='';return}
 if(panel.dataset.geo===g)return;
 panel.dataset.geo=g;panel.replaceChildren();
 const d=state==='FL'?window.SSFCountyDirectory?.[g]:null;
 const top=el('div','ssf-top');
 top.append(el('p','ssf-kicker',state+'   /   COUNTY RESOURCES'),el('h2','',place),el('p','',d?'These directories are starting points. SSF has not confirmed each local service. Check the provider’s contact details, hours and eligibility before relying on a listing.':'County research cards are not available here yet. Existing guide links and search options remain below. Local services may still be available.'));
 const nav=el('div','ssf-nav');
 nav.append(anchor(link('review.html#key'),'Card status key'),anchor(mail(place+' · '+state,g),'Suggest a resource'),anchor('#county-search','Change county'));
 top.append(nav);panel.append(top);
 if(!d){panel.append(anchor(link('discover.html#topics'),'Browse US search tools →'));return}
 const grid=el('div','ssf-grid');
 for(const [type,[title,desc,url]] of Object.entries(topics)){
 const rec=d.routes.find(x=>x[0]===type);if(!rec)continue;
 const id=state+'-'+g+'-'+type,card=el('article','ssf-entry');card.id=id;
 const bottom=el('div','ssf-bottom');
 bottom.append(anchor(url,'Open directory ↗','ssf-directory'),anchor(mail(place+' · '+state,id,rec[1]),'Send a correction'));
 card.append(badge(),el('h3','',title),el('strong','',rec[1]),el('p','',desc),bottom);
 grid.append(card);
 }
 panel.append(grid);
 if(d.names.length){
 const details=el('details','ssf-leads'),list=el('div','ssf-grid');
 details.append(el('summary','', 'Help check local organizations ('+d.names.length+')'),el('p','','These names came from automated research. Their connection to this county is unconfirmed. Please share a public program page or a correction.'));
 for(const name of d.names){
 const id=state+'-'+g+'-'+Array.from(name).reduce((h,c)=>Math.imul(h^c.codePointAt(0),16777619)>>>0,2166136261).toString(36);
 const n=el('article','ssf-entry');n.id=id;n.append(badge(),el('h3','',name),el('p','','County service area unconfirmed.'),anchor(mail(place+' · '+state,id,name),'Share a source'));list.append(n);
 }
 details.append(list);panel.append(details);
 }
 panel.append(anchor(link('review.html'),'How SSF checks information and handles feedback →'));
}
window.SSFStatus={badge,county,report:(area,r)=>anchor(mail(area.label||'Local guide',r.id,r.title),'Report a change','ssf-feedback')};
})();
