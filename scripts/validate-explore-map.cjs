const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
class Node {
 constructor(){this.handlers={};this.children=[];this.attrs={};this.value='';}
 toggleAttribute(k,v){this.attrs[k]=v;} setAttribute(k,v){this.attrs[k]=v;} addEventListener(k,f){this.handlers[k]=f;}
 append(...n){this.children.push(...n);} replaceChildren(...n){this.children=n;}
 focus(){this.focused=true;}
}
process.chdir(require('node:path').resolve(__dirname, '..'));
const html=fs.readFileSync('explore-map.html','utf8');
const files=[...html.matchAll(/<script src="([^"?]+)/g)].map(m=>m[1]);
assert(!/\b(?:src|href)="https?:[^"]+"/.test(html.replace(/<a [^>]+>/g,'')));
// Exercise the original jurisdiction and discovery fallback when the optional
// county edition directory cannot load. Also exercise normal direct links below.
const run=(query,missing=[],overrides={})=>simulate(query,[...missing,'assets/county-directory.js'],overrides);
const simulate = async (query, missing = [], overrides = {}) => {
 const nodes = {}, get = id => nodes[id] ??= new Node();
 const country = get('map-country');
 country.options = [...html.match(/<select\b[^>]*id="map-country"[^>]*>([\s\S]*?)<\/select>/)[1].matchAll(/<option value="([^"]*)">([^<]*)<\/option>/g)]
   .map(match => ({value: match[1], textContent: match[2]}));
 country.append = option => country.options.push(option);
 const location = {search: query}, events = {};
 const document = {
   getElementById: get, createElement: () => new Node(), createElementNS: () => new Node(),
   documentElement: {lang: 'en'}, addEventListener: (type, callback) => { events[type] = callback; },
   head: {append(script) {
     assert.match(script.src, /^assets\/maps\//);
     if (missing.includes(script.src)) script.onerror();
     else { load(script.src); script.onload(); }
   }}
 };
 const window = {addEventListener: document.addEventListener, location:{assign(href){location.assigned=href;}}};
 const history = {pushState(_, __, url) { location.search = new URL(url, 'file:///explore-map.html').search; }};
 const ctx = vm.createContext({window, document, location, history, URLSearchParams});
 const load = file => vm.runInContext((overrides[file] ?? fs.readFileSync(file, 'utf8')), ctx, {filename:file});
 for (const file of files) if (!/calm|i18n|phase4-preferences/.test(file) && !missing.includes(file)) load(file);
 events.DOMContentLoaded?.();
 await Promise.resolve();
 return [window, get, location, events];
};
(async () => {
const [w,get,londonNav] = await run('?country=GB');
const areas=w.SSF_COVERAGE.guides;
assert.equal(w.SSF_RESOURCE_AREAS, undefined);
assert(Object.values(areas).every(a => !Object.hasOwn(a, "resources")));
const guideCount=Object.keys(areas).length;
assert.equal(get('map-country').value,'GB');
assert.equal(get('london-map').hidden,false);
const paths=get('borough-map').children;
const crosswalk=JSON.parse(fs.readFileSync("assets/explore-map.js","utf8").match(/const london = (\{[\s\S]*?\});/)[1]);
assert.deepEqual(Object.keys(crosswalk).sort(),Object.keys(w.SSFLondonPaths).sort());
assert.equal(new Set(Object.values(crosswalk)).size,33);
assert.equal(paths.length,33);
const opened=new Set;
for(const p of paths){
 p.handlers.pointerenter();assert.equal(get('map-hover').textContent,p.attrs['aria-label']+' — 1 published local guide');p.handlers.pointerleave();
 p.handlers.click();
 const link=get('map-open').href;
 const id=new URL(link,'https://example.test').searchParams.get('area');
 assert.equal(areas[id].country,'GB');assert.equal(areas[id].name,p.attrs['aria-label']);
 assert(!opened.has(id));opened.add(id);
 p.handlers.keydown({key:'Enter',preventDefault(){}});assert.equal(get('map-open').href,link);
 assert.equal(p.attrs['aria-pressed'],'true');p.handlers.click();assert.equal(londonNav.assigned,link);
}
for(const name of ['enfield','croydon','westminster','city-of-london'])assert(opened.has('london-'+name));
get('pick-city').handlers.click();assert.equal(get('map-open').href,'find-help.html?area=london-city-of-london');
for(const code of ['GB','US','PR','CL','NZ']){
 get('map-country').value=code;get('map-country').handlers.change();
 const ids=get('map-guides').children.map(n=>n.children[0].href.split('=')[1]).sort();
 assert.deepEqual(ids,Object.keys(areas).filter(id=>areas[id].country===code).sort());
}
get('map-reset').handlers.click();assert.equal(get('map-guides').children.length,guideCount);
for(const term of ['San Juan','Valparaíso','Valparaiso','Enfield']){
 get('map-search').value=term;get('map-search').handlers.input();assert(get('map-guides').children.length>0);
}
get('map-search').value='abcdef-no-result';get('map-search').handlers.input();assert.equal(get('map-empty').hidden,false);
const [,empty]=await run('?country=GB',['assets/maps/london-boundaries.js']);assert(empty('london-map').hidden);assert.equal(empty('map-guides').children.length,33);
const [, failedIndex] = await run('', ['assets/coverage-index.js']);
assert.match(failedIndex('map-status').textContent, /could not load/);
console.log(guideCount+' exact list routes, 33 unique SVG routes, country filters, search, pointer and keyboard handlers, and missing-geometry fallback passed.');
 
const [world, home, location, events] = await run('');
assert.equal(home('overview-title').textContent, 'World map');
assert.equal(home('overview-map').hidden, false);
assert.equal(world.SSFLondonPaths, undefined);
assert.equal(world.SSFCaribbeanOverview, undefined);
assert.equal(home('map-guides').children.length, guideCount);
const regionLink = home('overview-links').children[0].children[0];
const query = href => new URL(href, 'file:///explore-map.html').search;
const [, caribbean] = await run(query(regionLink.href));
assert.equal(caribbean('overview-title').textContent, 'Caribbean');
const prLink = caribbean('overview-links').children[0].children[0];
assert.equal(prLink.textContent, 'Puerto Rico');
const [, pr] = await run(query(prLink.href));
assert.equal(pr('map-country').value, 'PR');
assert.equal(pr('map-guides').children.length, Object.values(areas).filter(area => area.country === 'PR').length);
const [, canada] = await run('?country=CA');
assert.equal(canada('map-unpublished').hidden, false);
assert.equal(canada('map-discover').hidden, true);
home('map-country').value = 'US';
home('map-country').handlers.change();
assert.equal(location.search, '?country=US');
assert.equal(home('map-discover').hidden, false);
location.search = '';
events.popstate();
assert.equal(home('overview-map').hidden, false);
const [, noWorld] = await run('', ['assets/maps/world-overview.js']);
assert.equal(noWorld('map-guides').children.length, guideCount);
const [, noInset] = await run('?region=caribbean', ['assets/maps/caribbean-overview.js']);
assert.equal(noInset('overview-links').children[0].children[0].href, 'explore-map.html?country=PR');
console.log('World landing, lazy geometry, Caribbean → Puerto Rico, uncovered country, Back, and map failure fallbacks passed.');
const usEntries = Object.entries(areas).filter(([, area]) => area.country === 'US');
const usStates = new Set(usEntries.map(([, area]) => area.stateCode));
const [usWindow, us, usLocation, usEvents] = await run('?country=US');
assert.equal(us('us-map').hidden, false);
assert.equal(us('us-map-graphic').hidden, false);
assert.equal(us('map-guides').children.length, usEntries.length);
assert.equal(us('state-links').children.length, 51);
assert.equal(Object.keys(usWindow.SSFUsStatePaths).length, 51);
assert(!((await run(""))[0].SSFUsStatePaths));
const stateLinks = new Map(us('state-links').children.map(row => {
 const link = row.children[0];
 return [new URL(link.href, 'file:///explore-map.html').searchParams.get('state'), link.href];
}));
for (const [state, href] of stateLinks) {
 assert(usWindow.SSFUsStatePaths[state]?.startsWith('M'));
 assert(us('us-map-svg').children.some(el => el.attrs.href === href));
}
for (const state of usStates) assert(stateLinks.has(state), state);
for (const [state, href] of stateLinks) {
 const [, filtered] = await run(query(href));
 const expected = usEntries.filter(([, area]) => area.stateCode === state).map(([id]) => id).sort();
 const actual = filtered('map-guides').children.map(row =>
   new URL(row.children[0].href, 'file:///explore-map.html').searchParams.get('area')).sort();
 assert.deepEqual(actual, expected);
 assert.equal(filtered('map-unpublished').hidden, expected.length > 0);
 assert.equal(filtered('map-discover').hidden, false);
 assert.equal(filtered('map-back-us').hidden, false);
}
us('state-search').value = 'rhode island';
us('state-search').handlers.input();
assert.equal(us('state-links').children.length, 1);
assert.equal(us('state-links').children[0].children[0].href, stateLinks.get('RI'));
assert(!usStates.has('RI'));
const [, california] = await run('?country=US&state=CA');
california('map-search').value = 'San Diego';
california('map-search').handlers.input();
assert.equal(california('map-guides').children.length, 1);
assert.equal(california('map-guides').children[0].children[0].href, 'find-help.html?area=san-diego');
california('map-clear-search').handlers.click();
assert.equal(california('map-guides').children.length, 8);
usLocation.search = '?country=US&state=CA';
usEvents.popstate();
assert.equal(us('us-map').hidden, true);
usLocation.search = '?country=US';
usEvents.popstate();
assert.equal(us('us-map').hidden, false);
us('map-reset').handlers.click();
assert.equal(us('overview-map').hidden, false);
const [, noStates] = await run('?country=US', ['assets/maps/us-state-boundaries.js']);
assert.notEqual(noStates('us-map-graphic').hidden, false);
assert.equal(noStates('state-links').children.length, 51);
assert.equal(noStates('map-guides').children.length, usEntries.length);
const [, nonUs] = await run('?country=PR&state=CA');
assert.equal(nonUs('map-state-title').hidden, true);
const [, invalidState] = await run('?country=US&state=XX');
assert.equal(invalidState('map-guides').children.length, usEntries.length);
console.log(usEntries.length + ' US guides across ' + usStates.size + ' jurisdictions. All 51 state routes, map coverage, search, ZIP fallback, Back/reset, and missing geometry passed.');
for(const [state,total] of [['GA',159],['FL',67]]) {
 const [w,get,nav]=await simulate('?country=US&state='+state);
 const names=state==='GA'?w.SSFGeorgiaCountyNames:w.SSFCountyIndex.states.FL.counties;
 const shapes=get('ga-map-svg').children, links=get('county-links').children;
 assert.equal(shapes.length,total);assert.equal(links.length,total);
 for(const [code,name] of Object.entries(names)){
   const href='find-help.html?area='+state.toLowerCase()+'-'+code;
   const a=shapes.find(shape=>shape.attrs.href===href);
   assert(a,href);assert.equal(a.attrs.class,'has-guides');
   assert(links.some(row=>row.children[0].href===href&&row.children[0].textContent===name));
   nav.assigned=null;a.handlers.click({preventDefault(){}});assert.equal(nav.assigned,href);
   nav.assigned=null;a.handlers.keydown({key:'Enter',preventDefault(){}});assert.equal(nav.assigned,href);
 }
 const asset=state==='GA'?'assets/maps/georgia-county-boundaries.js':'assets/maps/counties/FL.js';
 const [,list]=await simulate('?country=US&state='+state,[asset]);
 assert.equal(list('county-links').children.length,total);
 console.log(state,total,'direct map and list routes, Enter, click, missing geometry passed');
}
const countyURL = '?country=US&state=GA';
const [gaWindow, ga, gaLocation, gaEvents] = await run(countyURL);
assert.equal(ga('ga-map').hidden, false);
assert.equal(ga('ga-map-graphic').hidden, false);
const countyNames = gaWindow.SSFGeorgiaCountyNames;
const countyShapes = gaWindow.SSFGeorgiaCountyGeometry.paths;
const countyRows = ga('county-links').children;
assert.equal(Object.keys(countyNames).length, 159);
assert.equal(countyRows.length, 159);
assert.deepEqual(Object.keys(countyShapes).sort(), Object.keys(countyNames).sort());
assert.equal(new Set(countyRows.map(row => row.children[0].href)).size, 159);
const mapped = {13051:'savannah-chatham', 13089:'atlanta', 13121:'atlanta', 13179:'liberty'};
const countyCrosswalk = JSON.parse(fs.readFileSync('assets/explore-map.js', 'utf8')
 .match(/const countyGuides = (\{[\s\S]*?\});/)[1]);
assert.deepEqual(Object.keys(countyCrosswalk).sort(), Object.keys(mapped).sort());
for (const [code, ids] of Object.entries(countyCrosswalk)) {
 assert.deepEqual(ids, [mapped[code]]);
 assert.equal(areas[ids[0]].country, 'US');
 assert.equal(areas[ids[0]].stateCode, 'GA');
}
for (const row of countyRows) {
 const link = row.children[0];
 const code = new URL(link.href, 'file:///explore-map.html').searchParams.get('county');
 assert.match(code, /^13\d{3}$/);
 assert.equal(link.textContent, countyNames[code]);
 assert(countyShapes[code].startsWith('M'));
 assert(ga('ga-map-svg').children.some(shape => shape.attrs.href === link.href));
}
for (const [code, id] of Object.entries(mapped)) {
 const [, county] = await run(countyURL + '&county=' + code);
 assert.deepEqual(county('map-guides').children.map(row => row.children[0].href), ['find-help.html?area=' + id]);
}
ga('map-search').value = 'Savannah';
ga('map-search').handlers.input();
assert.equal(ga('map-guides').children[0].children[0].href, 'find-help.html?area=savannah-chatham');
ga('county-search').value = 'Chatham';
ga('county-search').handlers.input();
assert.equal(ga('county-links').children.length, 1);
assert.match(ga('county-links').children[0].children[0].href, /county=13051$/);assert.equal(ga('county-links').children[0].children[2].href,'find-help.html?area=savannah-chatham');
const [, noCounties] = await run(countyURL + '&county=13001', ['assets/maps/georgia-county-boundaries.js']);
assert.equal(noCounties('county-links').children.length, 159);
assert.notEqual(noCounties('ga-map-graphic').hidden, false);
assert.equal(noCounties('map-unpublished').hidden, false);
assert.equal(noCounties('map-discover').hidden, false);
const [, invalidCounty] = await run(countyURL + '&county=99999');
assert.equal(invalidCounty('map-guides').children.length, 3);
gaLocation.search = '?country=US';
gaEvents.popstate();
assert.equal(ga('ga-map').hidden, true);
assert.equal(ga('us-map').hidden, false);
assert(!usWindow.SSFGeorgiaCountyGeometry);
// Phase 3: the actual map controller's event handlers must keep selection and direct routing separate.
const [, stateUI,stateNav] = await run('?country=US');
const gaShape=stateUI('us-map-svg').children.find(n=>n.attrs.href===stateLinks.get('GA'));
gaShape.handlers.pointerenter();assert.match(stateUI('state-geo-preview').textContent,/Georgia.*3 published/);
gaShape.handlers.focus();assert.match(stateUI('state-geo-preview').textContent,/Georgia/);
let prevented=false;gaShape.handlers.click({preventDefault(){prevented=true;}});assert(prevented);assert.equal(gaShape.attrs['aria-pressed'],'true');assert.equal(stateUI('state-geo-action').href,stateLinks.get('GA'));assert.equal(stateUI('state-geo-guide-list').children.length,3);gaShape.handlers.click({preventDefault(){}});assert.equal(stateNav.assigned,stateLinks.get('GA'));
stateUI('state-geo-clear').onclick();assert.equal(gaShape.attrs['aria-pressed'],'false');assert.equal(stateUI('state-geo-action').hidden,true);
const [,countyUI,countyNav]=await run(countyURL);const libertyShape=countyUI('ga-map-svg').children.find(n=>n.attrs.href?.endsWith('county=13179'));
libertyShape.handlers.focus();assert.match(countyUI('county-geo-preview').textContent,/Liberty.*1 published/);libertyShape.handlers.keydown({key:'Enter',preventDefault(){}});assert.equal(countyUI('county-geo-action').href,'find-help.html?area=liberty');assert.equal(countyUI('county-geo-guide-list').children[0].children[0].href,'find-help.html?area=liberty');assert.match(countyUI('county-postal-text').textContent,/31320/);assert.equal(countyUI('county-postal').hidden,false);libertyShape.handlers.click({preventDefault(){}});assert.equal(countyNav.assigned,'find-help.html?area=liberty');
const fultonShape=countyUI('ga-map-svg').children.find(n=>n.attrs.href?.endsWith('county=13121'));fultonShape.handlers.click({preventDefault(){}});assert.match(countyUI('county-geo-selection').textContent,/Atlanta city guide only/);assert.equal(libertyShape.attrs['aria-pressed'],'false');countyUI('county-geo-clear').onclick();assert.equal(countyUI('county-postal').hidden,true);
const [,uncoveredUI,uncoveredRoute]=await run(countyURL);const uncoveredShape=uncoveredUI('ga-map-svg').children.find(n=>n.attrs.href?.endsWith('county=13001'));uncoveredShape.handlers.click({preventDefault(){}});assert.equal(uncoveredUI('county-geo-action').href,'explore-map.html?country=US&state=GA&county=13001');uncoveredShape.handlers.click({preventDefault(){}});assert.equal(uncoveredRoute.assigned,'explore-map.html?country=US&state=GA&county=13001');
const [,missingGeometry]=await run('?country=US',['assets/maps/us-state-boundaries.js']);assert.match(missingGeometry('geometry-status').textContent,/could not load/);
console.log('Phase 3 regional interaction simulation: state/county pointer and focus, select then continue, guide links, existing ZIP suggestions, Atlanta caveat, clear/reset and geometry failure.');

console.log('159 Georgia county routes and shapes, crosswalk, Savannah search, ZIP fallback, Back and missing geometry passed.');
const [flw, fl, flLocation, flEvents] = await run('?country=US&state=FL');
assert.equal(fl('county-links').children.length,67);
if(flw.SSFCountyIndex.states.FL.geometry){assert.equal(fl('ga-map-graphic').hidden,false);assert.equal(fl('ga-map-svg').children.length,67);}else{assert.equal(fl('ga-map-graphic').hidden,true);assert.equal(flw.SSFCountyGeometry_FL,undefined);}
for (const row of fl('county-links').children) { const u=new URL(row.children[0].href,'file:///explore-map.html');assert.equal(u.searchParams.get('state'),'FL');assert.match(u.searchParams.get('county'),/^12\d{3}$/); }
fl('county-search').value='12095';fl('county-search').handlers.input();assert.equal(fl('county-links').children.length,1);
assert.match(fl('county-links').children[0].children[0].href,/county=12095$/);
const [,orange]=await run('?country=US&state=FL&county=12095');assert.equal(orange('map-guides').children.length,0);assert.equal(orange('county-discovery').hidden,false);assert.match(orange('county-discovery-place').textContent,/Orange.*Florida/);assert.match(orange('county-discovery-search').href,/google.com\/search/);
const [,volusia]=await run('?country=US&state=FL&county=12127');assert.deepEqual(volusia('map-guides').children.map(row=>row.children[0].href),['find-help.html?area=volusia']);
const [,invalidFL]=await run('?country=US&state=FL&county=13051');assert.equal(invalidFL('county-discovery').hidden,true);
flLocation.search='?country=US';flEvents.popstate();assert.equal(fl('ga-map').hidden,true);
flLocation.search='?country=US&state=FL';flEvents.popstate();assert.equal(fl('county-links').children.length,67);
console.log('Florida: 67 current county routes, GEOID search, Orange discovery, Volusia guide, cross-state rejection and Back/Forward passed.');
const metadata=flw.SSFCountyIndex.states;const crypto=require('node:crypto');
for(const [state,meta] of Object.entries(metadata)){
 if(!meta.geometry)continue;
 const asset='assets/maps/counties/'+state+'.js';
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync(asset)).digest('hex'),meta.geometry_sha256,state);
 const [w,g]=await run('?country=US&state='+state);
 assert.equal(g('ga-map-graphic').hidden,false,state);assert.equal(g('county-links').children.length,Object.keys(meta.counties).length,state);assert.equal(g('ga-map-svg').children.length,Object.keys(meta.counties).length,state);
 assert.deepEqual(Object.keys(w).filter(k=>k.startsWith('SSFCountyGeometry_')),['SSFCountyGeometry_'+state],state);
 const first=g('ga-map-svg').children[0];first.handlers.click({preventDefault(){}});assert.equal(first.attrs['aria-pressed'],'true',state);
 const firstCode=Object.keys(meta.counties)[0];const [,direct]=await run('?country=US&state='+state+'&county='+firstCode);assert.equal(direct('county-links').children.length,Object.keys(meta.counties).length,state);
 const [,fail]=await run('?country=US&state='+state,[asset]);assert.equal(fail('ga-map-graphic').hidden,true,state);assert.equal(fail('county-links').children.length,Object.keys(meta.counties).length,state);
}
const [,cook]=await run('?country=US&state=IL&county=17031');assert.equal(cook('map-partial-scope').hidden,false);assert.deepEqual(cook('map-guides').children.map(row=>row.children[0].href),['find-help.html?area=suburban-cook-county']);
console.log('Installed generated map assets verified: '+Object.values(metadata).filter(m=>m.geometry).length+' (Georgia verified separately).');
if(process.env.SSF_HISTORICAL_FIXTURE){
 const path=require('node:path');const base=process.env.SSF_HISTORICAL_FIXTURE;
 const manifest=JSON.parse(fs.readFileSync(path.join(base,'manifest.json'),'utf8'));assert.equal(manifest.fixture,true);
 const idx=fs.readFileSync(path.join(base,'candidate-county-index.js'),'utf8');let count=0;
 for(const [state,rec] of Object.entries(manifest.generated)){
  const [w,g]=await run('?country=US&state='+state,[],{'assets/county-index.js':idx,['assets/maps/counties/'+state+'.js']:fs.readFileSync(path.join(base,rec.geometry),'utf8')});
  assert.equal(g('ga-map-graphic').hidden,false,state);assert.equal(g('county-links').children.length,rec.stats.county_count,state);assert.equal(g('ga-map-svg').children.length,rec.stats.county_count,state);
  assert.deepEqual(Object.keys(w).filter(k=>k.startsWith('SSFCountyGeometry_')),['SSFCountyGeometry_'+state],state);
  const first=g('ga-map-svg').children[0];first.handlers.click({preventDefault(){}});assert.equal(first.attrs['aria-pressed'],'true');count+=rec.stats.county_count;
 }
 console.log('Historical fixture ONLY: '+Object.keys(manifest.generated).length+' state/DC lazy map simulations, '+count+' shapes, no other state geometry loaded. Not current geographic coverage.');
}
})().catch(error => { console.error(error); process.exitCode = 1; });
