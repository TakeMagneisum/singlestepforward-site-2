'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const code=fs.readFileSync(require('node:path').join(__dirname,'../assets/phase8a2-finder.js'),'utf8');
function fixture(hash=''){
  const panel={open:false},section={scrollIntoView(){this.scrolled=true;},focus(){this.focused=true;}},reset={addEventListener(type,fn,capture){assert.equal(type,'click');assert.equal(capture,true);this.click=fn;}},docEvents={},winEvents={};
  const document={getElementById(id){return {'dawn-disclosure':panel,guide:section,'reset-guide':reset}[id];},addEventListener(name,fn){docEvents[name]=fn;}};
  const window={location:{hash},addEventListener(name,fn){winEvents[name]=fn;}};
  vm.runInNewContext(code,{window,document});return {panel,section,reset,docEvents,winEvents,window};
}
const f=fixture();assert.equal(f.panel.open,false);f.docEvents.click({target:{closest:()=>null}});assert.equal(f.panel.open,false);f.docEvents.click({target:{closest:()=>({})}});assert.equal(f.panel.open,true);f.panel.open=false;f.window.location.hash='#guide';f.winEvents.hashchange();assert.equal(f.panel.open,true);f.panel.open=false;f.docEvents.click({target:{closest:()=>({})}});assert(f.panel.open&&f.section.scrolled&&f.section.focused);f.panel.open=false;f.reset.click();assert(f.panel.open);assert(fixture('#guide').panel.open);assert(!fixture('#all-resources').panel.open);console.log('Dawn disclosure simulation: default closed, direct hash open, same-hash link reopens and focuses, hashchange and reset reopen, unrelated click/hash unchanged.');
