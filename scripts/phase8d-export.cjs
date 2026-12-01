#!/usr/bin/env node
'use strict';
// Exact existing runtime snapshot, without modifying or rechecking source claims.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'..'); const ctx=vm.createContext({window:{}});
for(const f of ['colorado-resources','massachusetts-resources','new-york-resources','illinois-resources','city-resources','expanded-editions','resources']) vm.runInContext(fs.readFileSync(path.join(root,'assets',f+'.js'),'utf8'),ctx,{filename:f+'.js'});
process.stdout.write(JSON.stringify(ctx.window.SSF_RESOURCE_AREAS));
