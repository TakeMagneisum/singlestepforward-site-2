from pathlib import Path
import sys, subprocess
root=Path(sys.argv[1]).resolve(); preview=Path(sys.argv[2]).resolve()
s=(root/'scripts/phase8c-share.cjs').read_text().replace("path.resolve(__dirname,'..')","process.cwd()").replace("'expanded-editions','resources','vendor/qr'","'expanded-editions','resources','county-editions','vendor/qr'").replace('assert.equal(count,3487)','assert.equal(count,4043)')
# Preserve full original regression and add new-card checks to the existing harness.
s=s.replace(" console.log(`${count} distinct", """ for(const a of areas.filter(a=>a.pendingCounty))for(const res of a.resources){
 const c=new El('article'),contact=new El('div'),actions=new El('div'),details=new El('details');contact.className='resource-detail';actions.className='resource-actions';c.append(contact,actions,details);S.attach(c,a,res);
 const button=label=>walk(c).find(n=>n.tag==='button'&&n.attrs['aria-label']?.startsWith(label+':'));
 assert(S.textFor(a,res).includes('Not yet verified by SSF'));
 for(const label of ['Copy card','Copy link','Show QR','Print card','Share card'])assert(button(label),label);
 assert.equal(!!button('Copy website'),!!res.url);
 assert(!button('Copy number'));
 }
 const a=areas.find(a=>a.pendingCounty);
 for(const res of [a.resources.find(r=>r.url),a.resources.find(r=>!r.url)]){
  const c=new El('article');for(const cls of ['resource-detail','resource-actions']){const n=new El('div');n.className=cls;c.append(n);}S.attach(c,a,res);grid.append(c);
  const b=label=>walk(c).find(n=>n.tag==='button'&&n.attrs['aria-label']?.startsWith(label+':'));
  nav.clipboard={writeText:async t=>clipboard.push(t)};nav.share=async o=>shares.push(o);
  await b('Copy card').handlers.click();assert(clipboard.at(-1).includes('Not yet verified by SSF'));
  await b('Copy link').handlers.click();assert.equal(clipboard.at(-1),S.linkFor(a,res));
  await b('Share card').handlers.click();assert(shares.at(-1).text.includes('Not yet verified by SSF'));
  await b('Show QR').handlers.click();assert.equal(c.querySelector('.ssf-qr-disclosure').querySelector('a').href,S.linkFor(a,res));assert(c.querySelector('.ssf-qr-disclosure').querySelector('svg'));
  await b('Print card').handlers.click();const pv=doc.getElementById('ssf-card-print');assert(pv.textContent.includes('Not yet verified by SSF'));const pdf=walk(pv).find(n=>n.tag==='button'&&n.attrs['aria-label'].startsWith('Get PDF directly:'));await pdf.handlers.click();assert(pdfFiles.at(-1).data.entries[0].fields.some(f=>f[0]==='Not yet verified by SSF'));
  walk(pv).find(n=>n.tag==='button'&&n.attrs['aria-label'].startsWith('Back to guide:')).handlers.click();
 }
 console.log('All 556 new cards have portability controls; both referral and name-only examples exercised copy, share, QR, print and actual PDF generation.');
 console.log(`${count} distinct""")
subprocess.run(['node','-'],input=s,text=True,cwd=preview,check=True)
