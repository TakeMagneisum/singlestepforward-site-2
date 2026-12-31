(() => {
  "use strict";
  const london = {
    "E09000001": "london-city-of-london",
    "E09000002": "london-barking-and-dagenham",
    "E09000003": "london-barnet",
    "E09000004": "london-bexley",
    "E09000005": "london-brent",
    "E09000006": "london-bromley",
    "E09000007": "london-camden",
    "E09000008": "london-croydon",
    "E09000009": "london-ealing",
    "E09000010": "london-enfield",
    "E09000011": "london-greenwich",
    "E09000012": "london-hackney",
    "E09000013": "london-hammersmith-and-fulham",
    "E09000014": "london-haringey",
    "E09000015": "london-harrow",
    "E09000016": "london-havering",
    "E09000017": "london-hillingdon",
    "E09000018": "london-hounslow",
    "E09000019": "london-islington",
    "E09000020": "london-kensington-and-chelsea",
    "E09000021": "london-kingston-upon-thames",
    "E09000022": "london-lambeth",
    "E09000023": "london-lewisham",
    "E09000024": "london-merton",
    "E09000025": "london-newham",
    "E09000026": "london-redbridge",
    "E09000027": "london-richmond-upon-thames",
    "E09000028": "london-southwark",
    "E09000029": "london-sutton",
    "E09000030": "london-tower-hamlets",
    "E09000031": "london-waltham-forest",
    "E09000032": "london-wandsworth",
    "E09000033": "london-westminster"
  };
  // Census postal codes used by the guide registry. Keep these available without geometry.
  const states = {
    AL: "Alabama", AK: "Alaska", AZ: "Arizona", AR: "Arkansas",
    CA: "California", CO: "Colorado", CT: "Connecticut", DE: "Delaware",
    DC: "District of Columbia", FL: "Florida", GA: "Georgia", HI: "Hawaii",
    ID: "Idaho", IL: "Illinois", IN: "Indiana", IA: "Iowa",
    KS: "Kansas", KY: "Kentucky", LA: "Louisiana", ME: "Maine",
    MD: "Maryland", MA: "Massachusetts", MI: "Michigan", MN: "Minnesota",
    MS: "Mississippi", MO: "Missouri", MT: "Montana", NE: "Nebraska",
    NV: "Nevada", NH: "New Hampshire", NJ: "New Jersey", NM: "New Mexico",
    NY: "New York", NC: "North Carolina", ND: "North Dakota", OH: "Ohio",
    OK: "Oklahoma", OR: "Oregon", PA: "Pennsylvania", RI: "Rhode Island",
    SC: "South Carolina", SD: "South Dakota", TN: "Tennessee", TX: "Texas",
    UT: "Utah", VT: "Vermont", VA: "Virginia", WA: "Washington",
    WV: "West Virginia", WI: "Wisconsin", WY: "Wyoming"
  };
  const tr=(en,es)=>window.SSFMapUI?.tr?window.SSFMapUI.tr(en,es):en;
  const registry = window.SSF_COVERAGE?.guides;
  if (!registry || !Object.keys(registry).length) {
    const status = document.getElementById("map-status");
    if (status) status.textContent = tr("Interactive coverage could not load. All local guides remain listed below; this is not a filtered result.","No se pudo cargar la cobertura interactiva. Todas las guías locales aparecen a continuación; la lista no está filtrada.");
    return; // Preserve server-rendered guide links; never mislabel a failed load as uncovered.
  }
  document.getElementById("primary-map-filters").hidden = false;
  document.getElementById("map-search-jump").href="#primary-map-filters";
  const entries = Object.entries(registry).sort((a, b) => a[1].label.localeCompare(b[1].label));
  const byId = id => document.getElementById(id);
  const country = byId("map-country");
  const search = byId("map-search");
  const list = byId("map-guides");
  const panel = byId("london-map");
  const svg = byId("borough-map");
  const hover = byId("map-hover");
  const open = byId("map-open");
  const route = id => "find-help.html?area=" + encodeURIComponent(id);
  const normalize = value => value.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();
  const world = window.SSFWorldOverview;
  const supported = new Set(entries.map(([, area]) => area.country));
  const counts = new Map();
  for (const [, area] of entries) counts.set(area.country, (counts.get(area.country) || 0) + 1);
  const stateCounts = new Map();
  for (const [, area] of entries) {
    if (area.country === "US") stateCounts.set(area.stateCode, (stateCounts.get(area.stateCode) || 0) + 1);
  }
  const statesPanel = byId("us-map");
  const stateSearch = byId("state-search");
  let selectedState = "";
  let selectedCounty = "";
  const countySearch = byId("county-search");
  const countyIndex = window.SSFCountyIndex?.states || {};
  let counties = {}, countyEntries = [];
  const countyMetadata = state => Object.hasOwn(countyIndex,state) ? countyIndex[state] : null;
  function setCountyState() {
    counties = selectedState === "GA" ? (window.SSFGeorgiaCountyNames || {}) : (countyMetadata(selectedState)?.counties || {});
    countyEntries = Object.entries(counties).sort((a,b)=>a[1].localeCompare(b[1]));
  }
  // City of Atlanta coverage applies only within city limits in Fulton and DeKalb.
  const countyGuides = {
    "13051": ["savannah-chatham"],
    "13089": ["atlanta"],
    "13121": ["atlanta"],
    "13179": ["liberty"]
  };
  const guidesForCounty = code => (selectedState === "GA" ? countyGuides[code] || [] : countyMetadata(selectedState)?.guides?.[code] || []).filter(id =>
    registry[id]?.country === "US" && registry[id]?.stateCode === selectedState
  );

  const countyScopeNote = code => guidesForCounty(code).includes('atlanta') ? 'Atlanta city guide only; not county-wide coverage' : countyMetadata(selectedState)?.guide_notes?.[code] || '';
  const names = new Map(Array.from(country.options).filter(option => option.value)
    .map(option => [option.value, option.textContent]));
  const overview = byId("overview-map");
  const overviewSvg = byId("overview-svg");
  const overviewLinks = byId("overview-links");
  const loadRequests = new Map();
  const svgNamespace = "http://www.w3.org/2000/svg";
  let region = false;
  let renderedView;
  let viewVersion = 0;

  // Script tags also work when the site ZIP is opened through file://.
  function loadMap(key, path) {
    if (window[key]) return Promise.resolve(window[key]);
    if (!loadRequests.has(key)) {
      loadRequests.set(key, new Promise(resolve => {
        const script = document.createElement("script");
        script.src = path;
        script.onload = () => resolve(window[key]);
        script.onerror = () => {loadRequests.delete(key);resolve(undefined);};
        document.head.append(script);
      }));
    }
    return loadRequests.get(key);
  }

  function registerPlaces(places) {
    const additions = Object.entries(places).sort((a, b) => a[1].name.localeCompare(b[1].name));
    for (const [code, place] of additions) {
      if (names.has(code)) continue;
      names.set(code, place.name);
      const option = document.createElement("option");
      option.value = code;
      option.textContent = place.name;
      country.append(option);
    }
  }
  function registerCountryNames(labels) {
    registerPlaces(Object.fromEntries(Object.entries(labels).map(([code, name]) => [code, { name }])));
  }
  registerPlaces(world?.places || {});
  registerCountryNames(world?.islandNames || {});
  const regionNames = new Intl.DisplayNames(["en"], { type: "region", fallback: "code" });
  for (const code of supported) {
    if (!names.has(code)) registerCountryNames({ [code]: /^[A-Z]{2}$/.test(code) ? regionNames.of(code) : code });
  }

  function readURL() {
    const params = new URLSearchParams(location.search);
    const code = params.get("country") || "";
    if (/^[A-Z0-9-]{2,8}$/.test(code) && !names.has(code)) {
      registerCountryNames({ [code]: /^[A-Z]{2}$/.test(code) ? regionNames.of(code) : code });
    }
    country.value = names.has(code) ? code : "";
    const previousState = selectedState;
    const state = (params.get("state") || "").toUpperCase();
    selectedState = country.value === "US" && Object.hasOwn(states, state) ? state : "";
    const county = params.get("county") || "";
    if (previousState !== selectedState || county) countySearch.value = "";
    setCountyState();
    selectedCounty = Object.hasOwn(counties, county) ? county : "";
    region = !country.value && params.get("region") === "caribbean";
  }

  function writeURL() {
    const url = country.value ? "?country=" + encodeURIComponent(country.value) : "explore-map.html";
    history.pushState(null, "", url);
  }

  function countryURL(code) {
    return "explore-map.html?country=" + encodeURIComponent(code);
  }

  function stateURL(code) {
    return countryURL("US") + "&state=" + code;
  }

  function renderStateLinks() {
    const value = normalize(stateSearch.value);
    const matches = Object.entries(states).filter(([code, name]) =>
      normalize(name).includes(value) || normalize(code) === value
    );
    byId("state-links").replaceChildren(...matches.map(([code, name]) => {
      const item = document.createElement("li");
      const link = document.createElement("a");
      link.href = stateURL(code);
      link.textContent = name;
      const count = document.createElement("span");
      count.textContent = guideCount(stateCounts.get(code) || 0);
      item.append(link, count);
      if(countyScopeNote(code)){const note=document.createElement("small");note.textContent=countyScopeNote(code);item.append(note);}
      return item;
    }));
    byId("state-search-empty").hidden = matches.length > 0;
  }

  function drawStateMap(paths) {
    const map = byId("us-map-svg");
    const element = tag => document.createElementNS(svgNamespace, tag);
    map.replaceChildren();
    const control = window.SSFMapUI?.controller('state-geo', map, [0,0,900,658]);
    for (const [code, name] of Object.entries(states)) {
      if (!paths[code]) continue;
      const link = element("a");
      link.setAttribute("href", stateURL(code));
      link.setAttribute("tabindex", "-1");
      if (stateCounts.has(code)) link.setAttribute("class", "has-guides");
      const title = element("title");
      title.textContent = name + " · " + guideCount(stateCounts.get(code) || 0);
      const shape = element("path");
      shape.setAttribute("d", paths[code]);
      shape.setAttribute("fill-rule", "evenodd");
      link.append(title, shape);
      control?.register(link,{label:name,count:stateCounts.get(code)||0,parent:'United States',href:stateURL(code),guides:entries.filter(([,g])=>g.country==='US'&&g.stateCode===code).map(([id,g])=>[id,g.label])});
      map.append(link);
    }
    for (const [label, x] of [["Alaska", 132], ["Hawaii", 349]]) {
      const text = element("text");
      text.setAttribute("x", x);
      text.setAttribute("y", 645);
      text.setAttribute("text-anchor", "middle");
      text.textContent = label;
      map.append(text);
    }
    byId("us-map-graphic").hidden = false;
  }

  function countyPage(code){return 'find-help.html?area='+(code.startsWith('13')?'ga-':'fl-')+encodeURIComponent(code);}
  function countyURL(code) {
    return stateURL(selectedState) + "&county=" + code;
  }

  function renderCountyLinks() {
    const value = normalize(countySearch.value);
    const matches = countyEntries.filter(([code, name]) => normalize(name).includes(value) || code.includes(value));
    byId("county-links").replaceChildren(...matches.map(([code, name]) => {
      const item = document.createElement("li");
      const link = document.createElement("a");
      link.href = window.SSFCountyDirectory?.[code]?countyPage(code):countyURL(code);
      link.textContent = name;
      if (code === selectedCounty) link.setAttribute("aria-current", "location");
      const count = document.createElement("span");
      const ids=guidesForCounty(code);
      count.textContent = window.SSFCountyDirectory?.[code]?'Browse local guide':guideCount(ids.length);
      item.append(link, count);
      if(ids.length===1){const direct=document.createElement("a");direct.href=route(ids[0]);direct.textContent=tr("Open local guide","Abrir guía local");item.append(direct);}
      return item;
    }));
    byId("county-search-empty").hidden = matches.length > 0;
  }

  function drawCountyMap({ viewBox, paths }) {
    const map = byId("ga-map-svg");
    const element = tag => document.createElementNS(svgNamespace, tag);
    map.setAttribute("viewBox", viewBox);
    map.replaceChildren();
    const control = window.SSFMapUI?.controller('county-geo', map, String(viewBox).split(/\s+/).map(Number));
    const postal = byId('county-postal'); postal.hidden=true;
    function showPostal(code) {
      const groups=guidesForCounty(code).map(id=>[registry[id].label,window.SSF_GUIDE_ZIP_SUGGESTIONS?.[id]||[]]).filter(([,zips])=>zips.length);
      byId('county-postal-text').textContent=groups.length?groups.map(([label,zips])=>label+': '+zips.join(', ')).join(' · '):tr("No guide-level ZIP suggestions recorded for this selection.","No hay sugerencias de códigos postales registradas para esta guía.");
      postal.hidden=false;
    }
    for (const [code, name] of countyEntries) {
      if (!paths[code]) continue;
      const link = element("a");
      link.setAttribute("href", window.SSFCountyDirectory?.[code]?countyPage(code):countyURL(code));
      link.setAttribute("tabindex", "-1");
      const count = guidesForCounty(code).length;
      if (count) link.setAttribute("class", "has-guides");
      if (window.SSFCountyDirectory?.[code]) link.setAttribute('class','has-guides');
      if (code === selectedCounty) link.setAttribute("aria-current", "location");
      const title = element("title");
      title.textContent = name + " · " + (window.SSFCountyDirectory?.[code]?"Browse local guide":guideCount(count));
      const shape = element("path");
      shape.setAttribute("d", paths[code]);
      shape.setAttribute("fill-rule", "evenodd");
      link.append(title, shape);
      const ids=guidesForCounty(code);
      const entry=control?.register(link,{label:name,count:window.SSFCountyDirectory?.[code]?Math.max(1,count):count,parent:states[selectedState]+', United States',href:window.SSFCountyDirectory?.[code]?countyPage(code):ids.length===1?route(ids[0]):countyURL(code),direct:!!window.SSFCountyDirectory?.[code],actionLabel:window.SSFCountyDirectory?.[code]?tr('Browse county resources','Ver recursos del condado'):ids.length===1?tr('Open local guide','Abrir guía local'):undefined,guides:ids.map(id=>[id,registry[id].label]),note:countyScopeNote(code)||'County ZIP list not available',onChoose:()=>{showPostal(code);window.SSFStatus?.county(code,name,selectedState)}});
      if(code===selectedCounty && entry){control.choose(entry);showPostal(code);}
      map.append(link);
    }
    if(control){const clear=byId('county-geo-clear'), clearSelection=clear.onclick;clear.onclick=()=>{clearSelection();postal.hidden=true;window.SSFStatus?.county(selectedCounty,counties[selectedCounty],selectedState);};}
    byId("ga-map-graphic").hidden = false;
  }

  function overviewLink(label, href, count) {
    const item = document.createElement("li");
    const link = document.createElement("a");
    link.href = href;
    link.textContent = label;
    item.append(link);
    if (count) {
      const badge = document.createElement("span");
      badge.textContent = guideCount(count);
      item.append(badge);
    }
    overviewLinks.append(item);
  }

  function drawOverview(data, isCaribbean) {
    if (!data && !isCaribbean) return;
    overviewSvg.toggleAttribute("hidden", !data);
    data ||= { places: {} };
    overviewSvg.setAttribute("viewBox", isCaribbean ? "0 0 720 500" : "0 0 900 365");
    overviewSvg.replaceChildren();
    const control=Object.keys(data.places).length?window.SSFMapUI?.controller('world-geo',overviewSvg,isCaribbean?[0,0,720,500]:[0,0,900,365]):null;
    if(!control)byId('world-geo-controls').hidden=true;
    overviewLinks.replaceChildren();
    byId("overview-title").textContent = isCaribbean ? "Caribbean" : "World map";
    const drawPath = (parent, value) => {
      const shape = document.createElementNS(svgNamespace, "path");
      shape.setAttribute("d", value);
      parent.append(shape);
    };
    if (data.background) drawPath(overviewSvg, data.background);
    for (const [code, place] of Object.entries(data.places)) {
      const link = document.createElementNS(svgNamespace, "a");
      link.setAttribute("href", !isCaribbean && code === "PR" ? "explore-map.html?region=caribbean" : countryURL(code));
      link.setAttribute("tabindex", "-1");
      link.setAttribute("class", counts.has(code) ? "has-guides" : "no-guides");
      const title = document.createElementNS(svgNamespace, "title");
      title.textContent = (names.get(code) || place.name)+" · "+guideCount(counts.get(code)||0);
      link.append(title);
      drawPath(link, place.path);
      control?.register(link,{label:names.get(code)||place.name,count:counts.get(code)||0,parent:isCaribbean?'Caribbean':'World',guides:entries.filter(([,g])=>g.country===code).map(([id,g])=>[id,g.label]),href:!isCaribbean&&code==='PR'?'explore-map.html?region=caribbean':countryURL(code)});
      overviewSvg.append(link);
    }
    if (isCaribbean) {
      overviewLink("Puerto Rico", countryURL("PR"), counts.get("PR"));
      for (const [code, place] of Object.entries(data.places).sort((a, b) => a[1].name.localeCompare(b[1].name))) {
        if (code !== "PR") overviewLink(names.get(code) || place.name, countryURL(code), counts.get(code));
      }
    } else {
      overviewLink("Explore the Caribbean", "explore-map.html?region=caribbean");
      for (const code of supported) {
        if (code !== "PR") overviewLink(names.get(code) || code, countryURL(code), counts.get(code));
      }
    }
    overview.hidden = false;
  }

  function renderView() {
    const view = selectedCounty ? "US:" + selectedState + ":" + selectedCounty : selectedState ? "US:" + selectedState : country.value || (region ? "caribbean" : "world");
    if (view === renderedView) return;
    byId('map-breadcrumb').textContent=['World',region?'Caribbean':names.get(country.value),states[selectedState],counties[selectedCounty]].filter(Boolean).join(' / ');
    const geoStatus=byId('geometry-status'); geoStatus.hidden=true;
    function geometryState(text){geoStatus.textContent=text;geoStatus.hidden=!text;}

    renderedView = view;
    const version = ++viewVersion;
    statesPanel.hidden = view !== "US";
    byId("map-back-us").hidden = !selectedState;
    if (view === "US") {
      renderStateLinks();
      geometryState(tr("Loading state boundaries…","Cargando límites estatales…"));
      loadMap("SSFUsStatePaths", "assets/maps/us-state-boundaries.js").then(paths => {
        if (version === viewVersion) { if(paths){drawStateMap(paths);geometryState("");}else geometryState(tr("State map could not load. Use the state list.","No se pudo cargar el mapa estatal. Usa la lista de estados.")); }
      });
    }
    const meta = countyMetadata(selectedState);
    const hasCountyCatalog = selectedState === "GA" || !!meta;
    byId("ga-map").hidden = !hasCountyCatalog;
    byId("map-back-ga").hidden = !selectedCounty;
    if (selectedCounty) {
      byId("map-back-state-link").href = stateURL(selectedState);
      byId("map-back-state-link").textContent = tr("All areas in ","Todas las áreas de ")+states[selectedState];
    }
    byId("county-unavailable").hidden = !selectedState || hasCountyCatalog;
    byId("county-discovery").hidden = !selectedCounty;
    const note=byId('ssf-state-note');
    if(note)note.textContent=selectedState==='GA'?(window.SSFCountyDirectory?.['13001']?tr('All 159 Georgia counties have guides. Gold means browsable. Check the status on each card.','Los 159 condados de Georgia tienen guías. El dorado indica una guía disponible. Consulte el estado de cada tarjeta.'):'County guide data unavailable.') : selectedState==='FL'?(window.SSFCountyDirectory?'All 67 Florida counties have browsable guides. Verification is shown on each card.':'Directory data could not load. Reload to retry.'):'';
    window.SSFStatus?.county(selectedCounty,counties[selectedCounty],selectedState);
    if (selectedCounty) {
      const place = counties[selectedCounty]+", "+states[selectedState]+", United States";
      byId("county-discovery-place").textContent = place;
      byId("county-discovery-search").href = "https://www.google.com/search?q="+encodeURIComponent(place+" official government human services assistance");
      const elsewhere=entries.filter(([id,g])=>g.country==='US'&&g.stateCode===selectedState&&!guidesForCounty(selectedCounty).includes(id));
      byId("county-other-guides").hidden=!elsewhere.length;
      byId("county-other-guide-list").replaceChildren(...elsewhere.map(([id,g])=>{const li=document.createElement('li'),a=document.createElement('a');a.href=route(id);a.textContent=g.label;li.append(a);return li;}));
    }
    if (hasCountyCatalog) {
      byId("ga-map-title").textContent = states[selectedState]+tr(" — counties and equivalents"," — condados y equivalentes");
      byId("ga-map-svg").setAttribute("aria-label",states[selectedState]+tr(" county map"," mapa de condados"));
      byId("county-map-credit").href = selectedState === "GA" ? "https://www.census.gov/geographies/mapping-files/2024/geo/carto-boundary-file.html" : meta.source_page || meta.source_url;
      byId("county-map-credit").textContent = tr("County boundaries from the U.S. Census Bureau, ","Límites de la Oficina del Censo de EE. UU., ")+(selectedState === "GA" ? "2024" : meta.source_vintage);
      byId("ga-map-graphic").hidden = true;
      byId("ga-map-svg").replaceChildren();
      renderCountyLinks();
      byId("county-catalog-source").hidden = selectedState === "GA" || meta.geometry === true;
      if (selectedState !== "GA" && meta.geometry !== true) {
        byId("county-catalog-source-link").href=meta.source_url;
        byId("county-catalog-source-link").textContent=tr("Census county names and identifiers: ","Nombres e identificadores del Censo: ")+meta.source_vintage;
        geometryState(tr("County boundaries are not installed yet. Select a county from the list.","Los límites todavía no están instalados. Elige un condado de la lista."));
      } else {
        geometryState(tr("Loading county boundaries…","Cargando límites de condados…"));
        const key = selectedState === "GA" ? "SSFGeorgiaCountyGeometry" : "SSFCountyGeometry_"+selectedState;
        const path = selectedState === "GA" ? "assets/maps/georgia-county-boundaries.js" : "assets/maps/counties/"+selectedState+".js";
        loadMap(key, path).then(geometry => {
          if (version !== viewVersion) return;
          if (geometry && Object.keys(geometry.paths||{}).length===countyEntries.length && countyEntries.every(([code])=>typeof geometry.paths[code]==="string")) {drawCountyMap(geometry);geometryState("");}
          else geometryState(tr("County map could not load. Use the county list.","No se pudo cargar el mapa de condados. Usa la lista de condados."));
        });
      }
    }
    panel.hidden = true;
    londonSelected=null;
    for(const shape of shapes.values())shape.setAttribute("aria-pressed","false");
    open.hidden=true;byId("london-clear").hidden=true;byId("map-selection").textContent=tr("Select an area on the map.","Selecciona un área en el mapa.");
    overview.hidden = true;
    byId("map-back").hidden = view === "world";
    if (view === "world") {if(world)drawOverview(world,false);else geometryState(tr("World map could not load. Use the country picker or guide list.","No se pudo cargar el mapamundi. Usa el selector de países o la lista de guías."));}
    if (view === "caribbean") {
      geometryState(tr("Loading Caribbean boundaries…","Cargando límites del Caribe…"));
      loadMap("SSFCaribbeanOverview", "assets/maps/caribbean-overview.js").then(data => {
        if (version !== viewVersion) return;
        if (data) registerPlaces(data.places);
        drawOverview(data, true);geometryState(data?"":tr("Caribbean map could not load. Use the place links.","No se pudo cargar el mapa del Caribe. Usa los enlaces de lugares."));
      });
    }
    if (view === "GB") {
      geometryState(tr("Loading London boundaries…","Cargando límites de Londres…"));
      loadMap("SSFLondonPaths", "assets/maps/london-boundaries.js").then(paths => {
        if (version !== viewVersion) return;
        if(!paths){geometryState(tr("London map could not load. Use the borough guide list.","No se pudo cargar el mapa de Londres. Usa la lista de guías de distritos."));return;}
        if (!shapes.size) drawLondon(paths);
        panel.hidden = shapes.size !== 33;geometryState(panel.hidden?tr("London map is incomplete. Use the borough guide list.","El mapa de Londres está incompleto. Usa la lista de guías de distritos."):"");
      });
    }
  }

  function guideCount(count) {
    const spanish = window.SSFMapUI?.spanish?.() || document.documentElement.lang === "es";
    if (spanish) return count + (count === 1 ? " guía local" : " guías locales");
    return count + (count === 1 ? " local guide" : " local guides");
  }
  const shapes = new Map();
  let londonSelected = null;

  function select(id) {
    londonSelected=id;
    for (const [guide, shape] of shapes) shape.setAttribute("aria-pressed", String(guide === id));
    byId("map-selection").textContent = registry[id].label + tr(" — 1 published local guide. Greater London, United Kingdom. Confirm each provider’s service area."," — 1 guía local publicada. Greater London, United Kingdom. Confirma el área de servicio con cada organización.");
    byId("london-clear").hidden=false;
    byId("map-open-name").textContent = registry[id].name;
    open.href = route(id);
    open.hidden = false;
  }

  function drawLondon(paths) {
    for (const [code, id] of Object.entries(london)) {
      if (registry[id]?.country !== "GB" || !paths[code]) continue;
      const shape = document.createElementNS("http://www.w3.org/2000/svg", "path");
      shape.setAttribute("d", paths[code]);
      shape.setAttribute("role", "button");
      shape.setAttribute("tabindex", "0");
      shape.setAttribute("aria-label", registry[id].name);
      shape.setAttribute("aria-pressed", "false");
      shape.addEventListener("click", () => {if(londonSelected===id){window.location.assign(route(id));return;}select(id);});
      shape.addEventListener("keydown", event => {
        if (event.key === "Enter" || event.key === " ") { event.preventDefault(); select(id); open.focus(); }
      });
      shape.addEventListener("pointerenter", () => { hover.textContent = registry[id].name + tr(" — 1 published local guide"," — 1 guía local publicada"); });
      shape.addEventListener("pointerleave", () => { hover.textContent = ""; });
      shape.addEventListener("focus", () => { hover.textContent = registry[id].name + tr(" — 1 published local guide"," — 1 guía local publicada"); });
      shape.addEventListener("blur", () => { hover.textContent = ""; });
      shapes.set(id, shape);
      svg.append(shape);
    }
  }
  let londonScale=1;
  byId('london-zoom').addEventListener('click',()=>{londonScale=Math.min(2.5,londonScale*1.5); const w=820/londonScale,h=625/londonScale;svg.setAttribute('viewBox',`${438-w/2} ${312.5-h/2} ${w} ${h}`);});
  byId('london-reset').addEventListener('click',()=>{londonScale=1;svg.setAttribute('viewBox','28 0 820 625');});
  byId('london-clear').addEventListener('click',()=>{londonSelected=null;for(const shape of shapes.values())shape.setAttribute('aria-pressed','false');open.hidden=true;byId('london-clear').hidden=true;byId('map-selection').textContent=tr("Select an area on the map.","Selecciona un área en el mapa.");byId('pick-city').focus();});
  byId("pick-city").addEventListener("click", () => select(london.E09000001));

  function render() {
    renderView();
    const selectedCountyGuides = selectedCounty ? guidesForCounty(selectedCounty) : null;
    const published = selectedCountyGuides ? selectedCountyGuides.length > 0 : selectedState ? stateCounts.has(selectedState) : !country.value || counts.has(country.value);
    const stateTitle = byId("map-state-title");
    stateTitle.textContent = selectedState ? " · " + (counties[selectedCounty] || states[selectedState]) : "";
    stateTitle.hidden = !selectedState;
    byId("map-clear-search").hidden = !search.value;
    byId("map-atlanta-scope").hidden = !selectedCountyGuides?.includes("atlanta");
    byId("map-partial-scope").hidden = !selectedCountyGuides?.includes("suburban-cook-county");
    byId("map-unpublished").hidden = published;
    byId("map-coverage").hidden = !country.value || !published;
    byId("map-discover").hidden = country.value !== "US";
    const terms = normalize(search.value).split(/\s+/);
    const matches = entries.filter(([id, area]) =>
      (!selectedCountyGuides || selectedCountyGuides.includes(id)) &&
      (!country.value || area.country === country.value) &&
      (!selectedState || area.stateCode === selectedState) &&
      terms.every(term => normalize(area.label + " " + area.name).includes(term))
    );
    list.replaceChildren(...matches.map(([id, area]) => {
      const item = document.createElement("li");
      const link = document.createElement("a");
      link.href = route(id);
      link.textContent = area.label;
      item.append(link);
      return item;
    }));
    byId("map-status").textContent = published ? guideCount(matches.length) : "";
    byId("map-empty").hidden = !published || matches.length !== 0;
  }
  country.addEventListener("change", () => {
    region = false;
    selectedState = "";
    selectedCounty = "";
    setCountyState();
    writeURL();
    render();
  });
  window.addEventListener("popstate", () => {
    readURL();
    render();
  });
  stateSearch.addEventListener("input", renderStateLinks);
  countySearch.addEventListener("input", renderCountyLinks);
  search.addEventListener("input", render);
  byId("map-clear-search").addEventListener("click", () => {
    search.value = "";
    render();
    search.focus();
  });
  byId("map-reset").addEventListener("click", () => {
    if (country.value || region) {
      country.value = "";
      selectedState = "";
      selectedCounty = "";
      setCountyState();
      region = false;
      writeURL();
    }
    search.value = "";
    stateSearch.value = "";
    countySearch.value = "";
    render();
    search.focus();
  });
  document.addEventListener("DOMContentLoaded", () => {
    readURL();
    render();
    if(selectedCounty && (!location.hash||location.hash==='#county-cards')) window.addEventListener('load',()=>{const p=byId('county-cards');p.focus();p.scrollIntoView();},{once:true});
  }, { once: true });
})();
