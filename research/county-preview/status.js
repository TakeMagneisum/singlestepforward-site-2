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
 nav.append(anchor(link('review.html#key'),'Card status key'),anchor(mail(place+' · '+state,g),'Suggest a resource'),anchor(link('explore-map.html?country=US&state='+encodeURIComponent(state)+'#county-search'),'Change county'));
 top.append(nav);panel.append(top);
 if(!d){panel.append(anchor(link('discover.html#topics'),'Browse US search tools →'));return}
 const grid=el('div','resource-grid ssf-grid');
 for(const [type,[title,desc,url]] of Object.entries(topics)){
 const rec=d.routes.find(x=>x[0]===type);if(!rec)continue;
 const id=state+'-'+g+'-'+type,card=el('article','resource-card ssf-entry featured');card.id=id;
 const bottom=el('div','resource-actions');
 bottom.append(anchor(url,'Visit directory ↗','primary'),anchor(mail(place+' · '+state,id,rec[1]),'Send a correction'));
 const titleRow=el('div','ssf-card-heading');titleRow.append(el('h3','',rec[1]),badge());
 const source=el('div','resource-source');source.append(el('span','source-badge','Directory referral'),el('span','source-scope',place));
 card.append(titleRow,source,el('p','phase5-topics',title),el('p','resource-summary','Use this directory to locate providers. County coverage and individual details still require confirmation.'),el('p','resource-next','Next step: '+desc),bottom,el('p','resource-check','Confirm contact details, hours, eligibility and availability directly.'));
 grid.append(card);
 }
 panel.append(grid);
 if(d.names.length){
 const details=el('details','ssf-leads'),list=el('div','resource-grid ssf-grid');
 details.open=true;details.append(el('summary','', 'Local organizations awaiting review ('+d.names.length+')'),el('p','','These names came from automated research. Their connection to this county is unconfirmed. Please share a public program page or a correction.'));
 for(const name of d.names){
 const id=state+'-'+g+'-'+Array.from(name).reduce((h,c)=>Math.imul(h^c.codePointAt(0),16777619)>>>0,2166136261).toString(36);
 const n=el('article','resource-card ssf-entry featured');n.id=id;const titleRow=el('div','ssf-card-heading');titleRow.append(el('h3','',name),badge());const src=el('div','resource-source');src.append(el('span','source-badge','Research lead'),el('span','source-scope',place));const actions=el('div','resource-actions');actions.append(anchor(mail(place+' · '+state,id,name),'Share a source','primary'));n.append(titleRow,src,el('p','resource-summary','County service area unconfirmed.'),el('p','resource-next','Next step: Find the organization’s official public program page and confirm its service area.'),actions);list.append(n);
 }
 details.append(list);panel.append(details);
 }
 panel.append(anchor(link('review.html'),'How SSF checks information and handles feedback →'));
}
window.SSFStatus={badge,county,report:(area,r)=>anchor(mail(area.label||'Local guide',r.id,r.title),'Report a change','ssf-feedback')};
})();
