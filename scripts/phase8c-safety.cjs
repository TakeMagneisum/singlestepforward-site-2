'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const exits=[{href:'https://www.google.com/'},{href:'https://www.google.com/'}];for(const a of exits)a.addEventListener=(_,fn)=>a.click=fn;const targets=[];
vm.runInNewContext(fs.readFileSync(require('node:path').resolve(__dirname,'../assets/phase8c-safety.js'),'utf8'),{document:{querySelectorAll:()=>exits},window:{location:{replace:url=>targets.push(url)}}});
for(const a of exits){let prevented=0;a.click({button:0,preventDefault(){prevented++;}});assert.equal(prevented,1);a.click({button:0,ctrlKey:true,preventDefault(){assert.fail('modified click intercepted');}});}
assert.deepEqual(targets,['https://www.google.com/','https://www.google.com/']);console.log('Quick Exit handler: explicit ordinary activation replaces current location; modified clicks retain native behavior. No history-clearing claim; browser test pending.');
