'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const code=fs.readFileSync(require('node:path').join(__dirname,'../assets/phase8b-home.js'),'utf8');
function fixture(hash='') {
  const outer={tagName:'DETAILS',open:false,parentElement:null,scrollIntoView(){this.scrolled=true;}}, inner={tagName:'DETAILS',open:false,parentElement:outer};
  const target={tagName:'SECTION',parentElement:inner,scrollIntoView(){this.scrolled=true;}}, unrelated={tagName:'SECTION',parentElement:null};
  const events={},windowEvents={},location={hash};
  const document={getElementById(id){return {target,unrelated,outer}[id];},addEventListener(n,f){events[n]=f;}};
  const window={addEventListener(n,f){windowEvents[n]=f;}};
  vm.runInNewContext(code,{document,window,location});return {outer,inner,target,events,windowEvents,location};
}
let f=fixture();assert(!f.outer.open&&!f.inner.open);f.events.click({target:{closest:()=>({getAttribute:()=> '#target'})}});assert(f.outer.open&&f.inner.open);assert(!f.target.scrolled);f=fixture('#target');assert(f.outer.open&&f.inner.open&&f.target.scrolled);f=fixture('#unrelated');assert(!f.outer.open);f.location.hash='#target';f.windowEvents.hashchange();assert(f.outer.open&&f.inner.open);f=fixture('#%zz');assert(!f.outer.open);f=fixture('#outer');assert(f.outer.open&&!f.inner.open);console.log('Phase 8B home disclosure: default closed, direct fragment, nested fragment reveal, click, hashchange, unrelated and malformed fragments passed (simulation).');
