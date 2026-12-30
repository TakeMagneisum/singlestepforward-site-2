from pathlib import Path
import sys,subprocess
source=Path(sys.argv[1]).resolve()
stage=Path(sys.argv[2]).resolve()
for script in ('phase5-finder','validate-explore-map','phase6-handout'):
 s=(source/'scripts'/(script+'.cjs')).read_text()
 if script=='phase5-finder':
  s=s.replace("'expanded-editions','resources'","'expanded-editions','resources','county-editions'")
  s=s.replace("['urgent','phase5-vocabulary','guide']","['status','urgent','phase5-vocabulary','guide']").replace('let cases=0;', 'let stats={};let cases=0;').replace('const t=boot(area);',"""const t=boot(area);for(const card of t.cards()){
   const b=card.children[0].children[1];assert(b.className.startsWith('ssf-badge '));stats[b.className]=(stats[b.className]||0)+1;
   assert(card.children.some(n=>n.className==='ssf-feedback'&&n.href.includes('mailto:feedback@')));
  }""")
  s+='\nconsole.log(stats);'
 if script=='validate-explore-map':
  s=s.replace("const [w,g]=await run('?country=US&state='+state);","const [w,g,nav]=await run('?country=US&state='+state);")
  s=s.replace("assert.equal(first.attrs['aria-pressed'],'true',state);","if(state==='FL')assert.match(nav.assigned,/find-help.html\\?area=fl-12/);else assert.equal(first.attrs['aria-pressed'],'true',state);")
  s=s.replace("assert.equal(u.searchParams.get('state'),'FL');assert.match(u.searchParams.get('county'),/^12\\d{3}$/);","assert.match(u.searchParams.get('area'),/^fl-12\\d{3}$/);")
  s=s.replace("/county=12095$/","/area=fl-12095$/")
  s=s.replace("fl('county-search').value='12095';","for(const shape of fl('ga-map-svg').children){shape.handlers.click({preventDefault(){}});assert.equal(shape.attrs.class,'has-guides');assert.equal(flLocation.assigned,shape.attrs.href);shape.handlers.keydown({key:'Enter',preventDefault(){}});assert.equal(flLocation.assigned,shape.attrs.href);assert.match(shape.attrs.href,/find-help.html\\?area=fl-12/);}\nfl('county-search').value='12095';")

  s=s.replace("assert.equal(orange('map-guides')","assert.match(orange('county-cards').children[1].href,/find-help.html\\?area=fl-12095/);assert.equal(orange('map-guides')")
 s=s.replace("require('node:path').resolve(__dirname, '..')","process.cwd()").replace("require('node:path').resolve(__dirname,'..')","process.cwd()")
 subprocess.run(['node','-'],input=s,text=True,cwd=stage,check=True)
