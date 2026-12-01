#!/usr/bin/env python3
"""Stage reproducible US county map assets from one local Census national archive.
No network access, no writes to live site, no resource publication. See PHASE8E_COUNTY_MAPS.md.
"""
import argparse,csv,datetime,gzip,hashlib,io,json,math,re,sys,time,zipfile
from collections import defaultdict
from pathlib import Path
from shapely.geometry import shape,Polygon,MultiPolygon
from shapely.ops import transform
from shapely.errors import GEOSException
from pyproj import CRS,Transformer
import shapefile
from expansion import ROOT,FIELDS,write_csv,new_output

STATE_DATA='''01|AL|Alabama
02|AK|Alaska
04|AZ|Arizona
05|AR|Arkansas
06|CA|California
08|CO|Colorado
09|CT|Connecticut
10|DE|Delaware
11|DC|District of Columbia
12|FL|Florida
13|GA|Georgia
15|HI|Hawaii
16|ID|Idaho
17|IL|Illinois
18|IN|Indiana
19|IA|Iowa
20|KS|Kansas
21|KY|Kentucky
22|LA|Louisiana
23|ME|Maine
24|MD|Maryland
25|MA|Massachusetts
26|MI|Michigan
27|MN|Minnesota
28|MS|Mississippi
29|MO|Missouri
30|MT|Montana
31|NE|Nebraska
32|NV|Nevada
33|NH|New Hampshire
34|NJ|New Jersey
35|NM|New Mexico
36|NY|New York
37|NC|North Carolina
38|ND|North Dakota
39|OH|Ohio
40|OK|Oklahoma
41|OR|Oregon
42|PA|Pennsylvania
44|RI|Rhode Island
45|SC|South Carolina
46|SD|South Dakota
47|TN|Tennessee
48|TX|Texas
49|UT|Utah
50|VT|Vermont
51|VA|Virginia
53|WA|Washington
54|WV|West Virginia
55|WI|Wisconsin
56|WY|Wyoming
60|AS|American Samoa
66|GU|Guam
69|MP|Northern Mariana Islands
72|PR|Puerto Rico
78|VI|U.S. Virgin Islands'''
FIPS={f:(c,n) for f,c,n in (line.split('|') for line in STATE_DATA.splitlines())}
STATES={c:(f,n) for f,(c,n) in FIPS.items()}
US={c for f,(c,n) in FIPS.items() if int(f)<60}
PILOT=['FL','TX','NC','CA','IL']
PILOT_COUNTS={'FL':67,'TX':254,'NC':100,'CA':58,'IL':102,'GA':159,'CT':9,'DC':1}
ADJ_URL='https://www2.census.gov/geo/docs/reference/county_adjacency/county_adjacency2025.txt'
ADJ_HEADER=['County Name','County GEOID','Neighbor Name','Neighbor GEOID','Length']
INDEX='assets/county-index.js'

def canonical(obj):return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def sha(data):return hashlib.sha256(data).hexdigest()
def dump(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
def js(path,key,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text('// Generated offline; see Phase 8E source provenance.\nwindow.'+key+' = '+canonical(obj)+';\n',encoding='utf-8')
def read_js(path):return json.loads(path.read_text(encoding='utf-8').split(' = ',1)[1].strip().rstrip(';'))
def check(cond,msg):
    if not cond:raise ValueError(msg)

def load_official(path, acquired):
    """Only accepts an explicitly acquired official national cartographic county ZIP."""
    match=re.fullmatch(r'cb_(\d{4})_us_county_(500k|5m|20m)\.zip',path.name)
    check(match is not None,'Use the original Census national county ZIP filename.')
    year,level=match.groups(); stem=path.stem
    check(datetime.date.fromisoformat(acquired).isoformat()==acquired,'Acquisition date must be YYYY-MM-DD.')
    raw=path.read_bytes(); parts={}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        check(z.testzip() is None,'ZIP integrity failure')
        for ext in ('shp','dbf','shx','prj','cpg'):
            matches=[x for x in z.namelist() if Path(x).name.lower()==f'{stem}.{ext}'.lower()]
            if ext=='cpg' and not matches:continue
            check(len(matches)==1,f'Missing or duplicate {ext} component')
            parts[ext]=z.read(matches[0])
    encoding=parts.get('cpg',b'UTF-8').decode('ascii').strip() or 'UTF-8'
    if encoding=='65001':encoding='utf-8'
    if encoding.isdigit():encoding='cp'+encoding
    r=shapefile.Reader(shp=io.BytesIO(parts['shp']),shx=io.BytesIO(parts['shx']),dbf=io.BytesIO(parts['dbf']),encoding=encoding)
    fields={f[0] for f in r.fields[1:]};check({'STATEFP','COUNTYFP','GEOID','NAMELSAD'}<=fields,'Unexpected Census fields')
    rows={};all_codes=set()
    for sr in r.iterShapeRecords():
        p=sr.record.as_dict();g=str(p['GEOID']);f=str(p['STATEFP']);name=str(p['NAMELSAD']).strip()
        check(re.fullmatch(r'\d{5}',g) and g==f+str(p['COUNTYFP']) and f in FIPS and name and g not in rows,'Invalid or repeated geographic identity: '+g)
        if p.get('GEOIDFQ'):check(str(p['GEOIDFQ']).endswith(g),'GEOIDFQ mismatch: '+g)
        rows[g]=(name,shape(sr.shape.__geo_interface__));all_codes.add(FIPS[f][0])
    check(US<=all_codes,'National archive is incomplete: '+','.join(sorted(US-all_codes)))
    for c,n in PILOT_COUNTS.items():
        f=STATES[c][0];count=sum(g.startswith(f) for g in rows)
        # Explicit controls for the requested 2025 pilot, not a perpetual national count assumption.
        if year=='2025':check(count==n,f'{c}: expected {n} 2025 records; got {count}')
    if year=='2025':check(all('Planning Region' in n for g,(n,_) in rows.items() if g.startswith('09')),'Connecticut must contain planning regions, not historical counties')
    prj=parts['prj'].decode('utf-8-sig');crs=CRS.from_wkt(prj)
    provenance={'source_url':f'https://www2.census.gov/geo/tiger/GENZ{year}/shp/{path.name}','source_page':f'https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.{year}.html','source_vintage':year,'source_sha256':sha(raw),'hash_scope':'Exact supplied national ZIP bytes','source_acquired':acquired,'source_file':path.name,'source_scale':level,'source_crs':crs.to_string(),'source_crs_wkt':prj,'source_license':'U.S. Census Bureau federal geographic data; attribution retained. Check source metadata for any exceptions.','source_record_count':len(rows),'fixture':False,'geometry_policy':'Census generalized cartographic polygons; no independent simplification, no dropped rings. Common state projection, adaptive coordinate quantization with ring/polygon validity checks.'}
    return rows,crs,provenance

def project_crs(code,items,source_crs):
    if code=='AK':return CRS.from_epsg(3338)
    if code=='HI':return CRS.from_proj4('+proj=laea +lat_0=21 +lon_0=-157 +datum=WGS84 +units=m +no_defs')
    if code in US:return CRS.from_epsg(5070)
    # Territories remain separate offline jurisdictions; center a local equal-area projection.
    trans=Transformer.from_crs(source_crs,4326,always_xy=True)
    pts=[trans.transform(g.representative_point().x,g.representative_point().y) for _,g in items.values()]
    lon=math.degrees(math.atan2(sum(math.sin(math.radians(x)) for x,y in pts),sum(math.cos(math.radians(x)) for x,y in pts)))
    lat=sum(y for x,y in pts)/len(pts)
    return CRS.from_proj4(f'+proj=laea +lat_0={lat:.6f} +lon_0={lon:.6f} +datum=WGS84 +units=m +no_defs')

def make_geometry(code,items,source_crs):
    """Keep every polygon and interior ring; fail an affected state rather than discard geometry."""
    projection=project_crs(code,items,source_crs)
    tx=Transformer.from_crs(source_crs,projection,always_xy=True)
    projected={}
    for geoid,(_,geo) in sorted(items.items()):
        check(geo.geom_type in ('Polygon','MultiPolygon') and not geo.is_empty,'Missing polygon: '+geoid)
        g=transform(tx.transform,geo)
        check(not g.is_empty and g.is_valid and g.area>0 and all(math.isfinite(v) for v in g.bounds),'Invalid projected source polygon: '+geoid)
        projected[geoid]=g
    west=min(g.bounds[0] for g in projected.values());south=min(g.bounds[1] for g in projected.values());east=max(g.bounds[2] for g in projected.values());north=max(g.bounds[3] for g in projected.values())
    check(east>west and north>south,'Degenerate state extent')
    scale=600/max(east-west,north-south);w=math.ceil(24+(east-west)*scale);h=math.ceil(24+(north-south)*scale)
    def number(v):return f'{v:.8f}'.rstrip('0').rstrip('.') or '0'
    def qring(ring,precision):
        arr=[]
        for x,y,*_ in ring.coords:
            v=(round(12+(x-west)*scale,precision),round(12+(north-y)*scale,precision))
            if not arr or v!=arr[-1]:arr.append(v)
        if arr[0]!=arr[-1]:arr.append(arr[0])
        check(len(arr)>=4 and len(set(arr[:-1]))>=3,'Quantization collapsed a ring')
        return arr
    def build(precision):
        paths={};rings_total=0;vertices_total=0
        for geoid,g in projected.items():
            polygons=list(g.geoms) if g.geom_type=='MultiPolygon' else [g];rounded=[];segments=[]
            for p in polygons:
                rings=[qring(p.exterior,precision)]+[qring(r,precision) for r in p.interiors]
                poly=Polygon(rings[0],rings[1:]);check(poly.is_valid and poly.area>0 and len(poly.interiors)==len(p.interiors),'Quantization damaged a polygon: '+geoid)
                rounded.append(poly);rings_total+=len(rings);vertices_total+=sum(len(r)-1 for r in rings)
                for r in rings:segments.append('M'+'L'.join(number(x)+','+number(y) for x,y in r[:-1])+'Z')
            result=MultiPolygon(rounded) if len(rounded)>1 else rounded[0]
            check(result.is_valid,'Quantization damaged a multipolygon: '+geoid)
            paths[geoid]=''.join(segments)
        return {'viewBox':f'0 0 {w} {h}','paths':paths},rings_total,vertices_total
    last=''
    # Common quantization for the entire state preserves identical shared coordinate vertices.
    for digits in (2,3,4,5,6,7,8):
        try:
            result,rings,vertices=build(digits)
            return result,{'projection':projection.to_string(),'precision_digits':digits,'ring_count':rings,'vertex_count':vertices,'county_count':len(items)}
        except ValueError as exc:last=str(exc)
    raise ValueError('Could not preserve all polygons through SVG quantization: '+last)

def guide_crosswalk(code,names):
    """Only exact declared county names, not city/metro/proximity guesses."""
    locations=json.loads((ROOT/'review-sheets/locations.json').read_text(encoding='utf-8'))['locations']
    registry=read_js(ROOT/'assets/coverage-index.js')['guides']
    matches={};notes={};unmatched=[]
    for loc in locations:
        gid=loc['id'];g=registry.get(gid,{})
        if g.get('country')!='US' or g.get('stateCode')!=code or loc.get('type')!='county':continue
        candidates=[k for k,n in names.items() if n.casefold()==loc['name'].casefold()]
        if len(candidates)==1:matches.setdefault(candidates[0],[]).append(gid)
        elif code=='IL' and gid=='suburban-cook-county' and names.get('17031')=='Cook County':
            matches.setdefault('17031',[]).append(gid);notes['17031']='Suburban Cook County guide only; not county-wide coverage.'
        else:unmatched.append(gid)
    return {g:sorted(ids) for g,ids in sorted(matches.items())},notes,unmatched

def load_adjacency(path,all_names):
    raw=path.read_bytes();reader=csv.DictReader(io.StringIO(raw.decode('utf-8-sig')),delimiter='|')
    check(reader.fieldnames==ADJ_HEADER,'Unexpected 2025 adjacency header')
    data=defaultdict(dict);seen=set();names={};isolate=set()
    for i,row in enumerate(reader,2):
        check(None not in row and all(v is not None for v in row.values()),f'Malformed adjacency row {i}')
        g=row['County GEOID'];ng=row['Neighbor GEOID'];name=row['County Name'];nname=row['Neighbor Name'];length=row['Length']
        check(g in all_names,f'Unknown adjacency GEOID: {g}');seen.add(g)
        names[g]=name
        if not ng:
            check(not nname and not length,f'Invalid isolated adjacency row {i}');isolate.add(g);continue
        check(ng in all_names and g!=ng and re.fullmatch(r'\d+',length),f'Invalid neighbor on row {i}')
        check(ng not in data[g],f'Duplicate adjacency {g}/{ng}')
        data[g][ng]=int(length)
    check(seen==set(all_names),'Adjacency and national geometry IDs differ; check vintage and coverage before combining')
    check(all(not data[g] for g in isolate),'Isolated county also has neighbors')
    for g,neighbors in list(data.items()):
        for ng,length in neighbors.items():check(data[ng].get(g)==length,'Asymmetric relationship '+g+'/'+ng)
    return {'source_url':ADJ_URL,'source_sha256':sha(raw),'source_vintage':'2025','note':'Point contacts have zero shared edge length. Includes water boundaries. Geographic adjacency never establishes service eligibility.','neighbors':{g:dict(sorted(data[g].items())) for g in sorted(seen)}}

def research_package(out,code,catalog,adj=None):
    path=out/'research'/code;path.mkdir(parents=True,exist_ok=True)
    fields=FIELDS['counties'];rows=[]
    for g,n in catalog['counties'].items():
        r=dict.fromkeys(fields,'');r.update(schema_version='1',county_geoid=g,county_name=n,state_code=code,state_name=catalog['state_name'],geography_source=catalog['source_url'],review_status='draft');rows.append(r)
    write_csv(path/'counties.csv',fields,rows)
    for key in ('services','placements'):write_csv(path/(key+'.csv'),FIELDS[key],[])
    if adj:
        neighbors=adj['neighbors'];dump(path/'county-neighbors.json',{'source_url':adj['source_url'],'neighbors':{g:neighbors[g] for g in catalog['counties']}})

def generate(rows,crs,provenance,out,requested=None,adjacency=None,base_index=None):
    """Generate a candidate bundle. Fixtures must never become deployable patches."""
    fixture=provenance.get('fixture') is True
    index=base_index or read_js(ROOT/INDEX)
    index=json.loads(canonical(index));groups=defaultdict(dict)
    for g,v in sorted(rows.items()):groups[FIPS[g[:2]][0]][g]=v
    if adjacency:check(provenance['source_vintage']=='2025','2025 adjacency requires matching 2025 boundary vintage')
    adj=load_adjacency(adjacency,rows) if adjacency else None
    if adj:dump(out/'county-adjacency-2025.json',adj)
    requested=set(requested) if requested else set(groups)
    check(requested<=set(groups),'Requested states not in source: '+','.join(sorted(requested-set(groups))))
    order=[c for c in PILOT if c in requested]+sorted(requested-set(PILOT))
    report=[];staged={};started=time.perf_counter()
    for code in order:
        f,state_name=STATES[code];items=groups[code];names={g:n for g,(n,_) in items.items()};t0=time.perf_counter()
        row={'state_code':code,'state_name':state_name,'count':len(names),'status':'blocked','bytes':0,'gzip_bytes':0,'seconds':0,'detail':''}
        try:
            if code=='GA':
                prior=read_js(ROOT/'assets/maps/georgia-county-names.js')
                check(names==prior,'New Georgia geography differs from protected names; separate reviewed migration required')
                row['status']='preserved';row['detail']='Existing 2024 Georgia assets retained unchanged'
                # Preserve existing catalog source to avoid conflicts with the immutable Georgia lookup.
                report.append(row);continue
            if code=='FL' and not fixture:
                old=read_js(ROOT/INDEX)['states'].get('FL',{}).get('counties',{})
                check(not old or old==names,'Florida geometry and installed 2025 text catalog differ; review migration')
            geom,stats=make_geometry(code,items,crs)
            catalog={'schema_version':1,'state_fips':f,'state_code':code,'state_name':state_name,'source_url':provenance['source_url'],'source_vintage':provenance['source_vintage'],'source_sha256':provenance['source_sha256'],'source_acquired':provenance.get('source_acquired',''),'projection':stats['projection'],'expected_count':len(names),'counties':names,'geometry':True,'fixture':fixture}
            dump(out/'catalogs'/f'{code}.json',catalog)
            crosswalk,notes,unmatched=guide_crosswalk(code,names)
            geometry_path=out/'staged-maps'/f'{code}.js';js(geometry_path,'SSFCountyGeometry_'+code,geom)
            raw=geometry_path.read_bytes();row.update(status='candidate' if code in US else 'territory candidate (offline only)',bytes=len(raw),gzip_bytes=len(gzip.compress(raw,mtime=0)),detail=f"{stats['ring_count']} rings; {stats['vertex_count']} vertices; precision {stats['precision_digits']}; unmatched existing county guide IDs: {', '.join(unmatched) or 'none'}")
            research_package(out,code,catalog,adj)
            if code in US:
                meta={'counties':names,'source_url':provenance['source_url'],'source_vintage':provenance['source_vintage'],'source_page':provenance.get('source_page',provenance['source_url']),'geometry':True,'guides':crosswalk,'guide_notes':notes,'geometry_sha256':sha(raw)}
                index['states'][code]=meta;staged[code]={'catalog':f'catalogs/{code}.json','geometry':f'staged-maps/{code}.js','stats':stats}
        except (ValueError,TypeError,OverflowError,GEOSException) as exc:row['detail']=str(exc)
        row['seconds']=round(time.perf_counter()-t0,3);report.append(row)
        print(code,row['status'],row['count'],row['bytes'],row['detail'],flush=True)
    # A candidate is not an active website. Explicit separate integration command required.
    js(out/'candidate-county-index.js','SSFCountyIndex',index)
    dump(out/'manifest.json',{'schema_version':1,'fixture':fixture,'source':provenance,'requested':sorted(requested),'generated':staged,'states':report,'elapsed_seconds':round(time.perf_counter()-started,3),'release_authorized':False})
    write_csv(out/'state-inventory.csv',['state_code','state_name','count','status','bytes','gzip_bytes','seconds','detail'],report)
    return report

def make_patch(bundle,out,states=None):
    manifest=json.loads((bundle/'manifest.json').read_text(encoding='utf-8'))
    check(manifest.get('schema_version')==1 and manifest.get('fixture') is False and manifest['source'].get('fixture') is False,'QA or unknown-source bundles cannot produce a website patch')
    source=manifest['source'];check(re.fullmatch(r'https://www2\.census\.gov/geo/tiger/GENZ\d{4}/shp/cb_\d{4}_us_county_(?:500k|5m|20m)\.zip',source.get('source_url','')) and re.fullmatch(r'[0-9a-f]{64}',source.get('source_sha256','')),'Source provenance invalid')
    index=read_js(ROOT/INDEX);candidate=read_js(bundle/'candidate-county-index.js');allowed=set(manifest['generated']);states=set(states) if states else allowed
    check(states and states<=allowed,'Select only complete candidate states')
    # Validate every staged asset before writing any patch files.
    files={};all_g=set()
    for code in sorted(states):
        check(code in US and code!='GA','Unsupported jurisdiction or protected Georgia')
        rec=manifest['generated'][code];meta=candidate['states'][code];p=bundle/'staged-maps'/f'{code}.js';raw=p.read_bytes();geom=read_js(p);f=STATES[code][0]
        check(sha(raw)==meta['geometry_sha256'],'Geometry hash mismatch '+code)
        check(set(geom['paths'])==set(meta['counties']) and all(re.fullmatch(f+r'\d{3}',g) and g not in all_g and d.startswith('M') and d.endswith('Z') for g,d in geom['paths'].items()),'Geometry and identity mismatch '+code)
        check(meta['geometry'] is True and meta['source_url']==source['source_url'] and meta['source_vintage']==source['source_vintage'],'Index source mismatch '+code)
        catalog=json.loads((bundle/'catalogs'/f'{code}.json').read_text(encoding='utf-8'));check(catalog['counties']==meta['counties'] and catalog['source_sha256']==source['source_sha256'] and catalog['fixture'] is False,'Catalog mismatch '+code)
        all_g.update(meta['counties']);index['states'][code]=meta;files[f'assets/maps/counties/{code}.js']=raw
    for rel,raw in files.items():p=out/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
    js(out/INDEX,'SSFCountyIndex',index)
    dump(out/'phase8e-patch-provenance.json',{'source':source,'states':sorted(states),'release_authorized':False,'scope':'Copy into development candidate only, run regression suite and human acceptance. Not a production release.'})

def main():
    p=argparse.ArgumentParser(description=__doc__);sp=p.add_subparsers(dest='command',required=True)
    b=sp.add_parser('build');b.add_argument('archive',type=Path);b.add_argument('--acquired',required=True);b.add_argument('--out',type=Path,required=True);b.add_argument('--states',nargs='+',choices=sorted(STATES));b.add_argument('--adjacency',type=Path)
    a=sp.add_parser('patch');a.add_argument('bundle',type=Path);a.add_argument('--out',type=Path,required=True);a.add_argument('--states',nargs='+',choices=sorted(US-{'GA'}));a.add_argument('--source-reviewed',action='store_true',required=True,help='Confirm acquisition, inventory and visual review before staging an activation patch')
    args=p.parse_args()
    if args.command=='build':
        rows,crs,provenance=load_official(args.archive,args.acquired);out=new_output(args.out);report=generate(rows,crs,provenance,out,args.states,args.adjacency)
        print(f"{sum(r['status']=='candidate' for r in report)} state/DC candidates; {sum(r['status']=='blocked' for r in report)} blocked. No website writes.")
        if any(r['status']=='blocked' for r in report):return 2
    else:make_patch(args.bundle,new_output(args.out),args.states);print('Development patch staged. Copy after review; no live website writes.')
    return 0
if __name__=='__main__':
    try:sys.exit(main())
    except (ValueError,OSError,zipfile.BadZipFile) as exc:print('ERROR:',exc,file=sys.stderr);sys.exit(1)
