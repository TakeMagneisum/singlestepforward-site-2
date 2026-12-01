#!/usr/bin/env python3
"""Generate staged state county catalog and SVG path JSON from official projected GeoJSON. No website writes."""
import argparse,json,math,hashlib,re
from pathlib import Path
from expansion import new_output,write_json,url
p=argparse.ArgumentParser(description=__doc__);p.add_argument('geojson',type=Path);p.add_argument('--state-fips',required=True);p.add_argument('--state-code',required=True);p.add_argument('--state-name',required=True);p.add_argument('--expected-count',type=int,required=True);p.add_argument('--source-url',required=True);p.add_argument('--source-vintage',required=True);p.add_argument('--projection',required=True,help='Projected CRS, e.g. EPSG:5070; do not pass lon/lat');p.add_argument('--out',type=Path,required=True);a=p.parse_args()
assert re.fullmatch(r'\d{2}',a.state_fips) and re.fullmatch(r'[A-Z]{2}',a.state_code) and a.expected_count>0 and url(a.source_url) and a.projection!='EPSG:4326'
raw=a.geojson.read_bytes();data=json.loads(raw);names={};polys={}
assert data['type']=='FeatureCollection'
for feature in data['features']:
 f=feature['properties'];g=f['GEOID'];
 if f['STATEFP']!=a.state_fips:continue
 assert re.fullmatch(a.state_fips+r'\d{3}',g) and g not in names and f['NAMELSAD'].strip()
 geo=feature['geometry'];assert geo['type'] in ('Polygon','MultiPolygon');rings=[geo['coordinates']] if geo['type']=='Polygon' else geo['coordinates'];assert rings
 for poly in rings:
  assert poly
  for ring in poly:
   assert len(ring)>=4 and ring[0]==ring[-1] and all(len(pt)==2 and all(isinstance(x,(int,float)) and math.isfinite(x) for x in pt) for pt in ring)
 names[g]=f['NAMELSAD'];polys[g]=rings
assert len(names)==a.expected_count,(len(names),a.expected_count)
points=[pt for area in polys.values() for poly in area for ring in poly for pt in ring];west,south=map(min,zip(*points));east,north=map(max,zip(*points));assert east>west and north>south
scale=600/max(east-west,north-south);width=round(24+(east-west)*scale);height=round(24+(north-south)*scale)
paths={g:''.join('M'+'L'.join(f'{12+(x-west)*scale:.2f},{12+(north-y)*scale:.2f}' for x,y in ring[:-1])+'Z' for poly in area for ring in poly) for g,area in polys.items()}
out=new_output(a.out);write_json(out/'county-catalog.json',{'schema_version':1,'state_fips':a.state_fips,'state_code':a.state_code,'state_name':a.state_name,'source_url':a.source_url,'source_vintage':a.source_vintage,'source_sha256':hashlib.sha256(raw).hexdigest(),'projection':a.projection,'expected_count':a.expected_count,'counties':names});write_json(out/'geometry.json',{'viewBox':f'0 0 {width} {height}','paths':paths});print(f'{len(names)} county candidates; no guide coverage or ZIP assignments inferred. Confirm source, count, projection and visual rendering before integration.')
