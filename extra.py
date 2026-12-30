from pathlib import Path
import sys,subprocess
source=Path(sys.argv[1]).resolve()
stage=Path(sys.argv[2]).resolve()
for script in ('phase5-finder','validate-explore-map','phase6-handout'):
 s=(source/'scripts'/(script+'.cjs')).read_text()
 if script=='phase5-finder':
  s=s.replace("['urgent','phase5-vocabulary','guide']","['status','urgent','phase5-vocabulary','guide']").replace('let cases=0;', 'let stats={};let cases=0;').replace('const t=boot(area);',"""const t=boot(area);for(const card of t.cards()){
   const b=card.children[0];assert(b.className.startsWith('ssf-badge '));stats[b.className]=(stats[b.className]||0)+1;
   assert(card.children.some(n=>n.className==='ssf-feedback'&&n.href.includes('mailto:feedback@')));
  }""")
  s+='\nconsole.log(stats);'
 if script=='validate-explore-map':
  s=s.replace("assert.equal(orange('map-guides')","assert(orange('county-cards').children[1].children.length===5);assert.equal(orange('map-guides')")
 s=s.replace("require('node:path').resolve(__dirname, '..')","process.cwd()").replace("require('node:path').resolve(__dirname,'..')","process.cwd()")
 subprocess.run(['node','-'],input=s,text=True,cwd=stage,check=True)
