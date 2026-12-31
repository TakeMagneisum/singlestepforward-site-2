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
function county(g,place,state){
 const panel=document.getElementById('county-cards');if(!panel)return;
 panel.hidden=!g;panel.replaceChildren();
 if(g&&((state==='GA'&&g.startsWith('13'))||(state==='FL'&&g.startsWith('12')))&&window.SSFCountyDirectory?.[g]){
  panel.append(el('h2','',place),anchor(link('find-help.html?area='+state.toLowerCase()+'-'+encodeURIComponent(g)),'Open county guide','button primary'));
 }
}
window.SSFStatus={badge,county,report:(area,r)=>anchor(mail(area.label||'Local guide',r.id,r.title),'Report a change','ssf-feedback')};
})();
