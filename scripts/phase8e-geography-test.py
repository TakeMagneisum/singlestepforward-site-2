#!/usr/bin/env python3
"""Focused offline tests: Florida identity, adjacency validation, geometry validity and staging safeguards."""
import csv,hashlib,importlib.util,json,tempfile
from pathlib import Path
from pyproj import CRS
from shapely.geometry import Polygon,MultiPolygon
import expansion as e
spec=importlib.util.spec_from_file_location('mapbuilder',Path(__file__).with_name('build-us-county-maps.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
root=e.ROOT;geo=root/'expansion/geography';catalog=json.loads((geo/'florida-county-catalog.json').read_text());names=catalog['counties'];assert len(names)==67
assert hashlib.sha256((geo/'florida-county-names-2025.csv').read_bytes()).hexdigest()==catalog['source_sha256']
assert m.read_js(root/m.INDEX)['states']['FL']['counties']==names
assert len(e.state_catalog([geo/'florida-county-catalog.json']))==226
assert m.guide_crosswalk('FL',names)[0]=={'12127':['volusia']}
adj=json.loads((geo/'central-florida-adjacency-excerpt.json').read_text())['neighbors'];assert set(adj)=={'12095','12097','12117'} and sum(map(len,adj.values()))==17
assert all(g in names and all(n in names and n!=g and type(v)==int and v>=0 for n,v in ns.items()) for g,ns in adj.items());assert all(adj[n][g]==v for g,ns in adj.items() for n,v in ns.items() if n in adj)
print('PASS Florida catalog hash, 67 county names, Georgia+Florida Phase 8D catalog, exact Volusia crosswalk, 17 scoped adjacency relationships.')
# Synthetic shapes only; never saved in public map assets.
p=Polygon([(-81,28),(-80.9,28),(-80.9,28.1),(-81,28.1),(-81,28)],[[(-80.98,28.02),(-80.95,28.02),(-80.95,28.05),(-80.98,28.05),(-80.98,28.02)]])
q=Polygon([(-80.8,28),(-80.7,28),(-80.7,28.1),(-80.8,28.1),(-80.8,28)])
r=Polygon([(-80.65,28),(-80.64,28),(-80.64,28.01),(-80.65,28.01),(-80.65,28)])
items={'12001':('QA only',p),'12003':('QA only',MultiPolygon([q,r]))}
result,stats=m.make_geometry('FL',items,CRS.from_epsg(4326));assert stats['ring_count']==4;assert result['paths']['12001'].count('M')==2 and result['paths']['12003'].count('M')==2
assert (result,stats)==m.make_geometry('FL',dict(reversed(list(items.items()))),CRS.from_epsg(4326))
try:m.make_geometry('FL',{'12001':('invalid',Polygon([(0,0),(1,1),(0,1),(1,0),(0,0)]))},CRS.from_epsg(4326));raise AssertionError('Invalid polygon accepted')
except ValueError:pass
print('PASS deterministic polygon-with-hole and multipolygon generation; invalid geometry rejected.')
with tempfile.TemporaryDirectory() as tmp:
 t=Path(tmp);a=t/'adjacency.txt';a.write_text('County Name|County GEOID|Neighbor Name|Neighbor GEOID|Length\nQA1|12001|QA2|12003|0\nQA2|12003|QA1|12001|0\nQA3|12005|||\n')
 assert m.load_adjacency(a,{'12001':0,'12003':0,'12005':0})['neighbors']=={'12001':{'12003':0},'12003':{'12001':0},'12005':{}}
 a.write_text(a.read_text().replace('QA2|12003|QA1|12001|0','QA2|12003|QA1|12001|5'))
 try:m.load_adjacency(a,{'12001':0,'12003':0,'12005':0});raise AssertionError('Asymmetric edge accepted')
 except ValueError:pass
 fixture=t/'fixture';fixture.mkdir();m.dump(fixture/'manifest.json',{'schema_version':1,'fixture':True})
 try:m.make_patch(fixture,t/'patch');raise AssertionError('Fixture activated')
 except ValueError:pass
 m.research_package(t,'FL',catalog);rows=list(csv.DictReader((t/'research/FL/counties.csv').open()));assert len(rows)==67 and all(x['review_status']=='draft' and not x['reviewer'] and not x['reviewed_on'] for x in rows)
 assert not list(csv.DictReader((t/'research/FL/services.csv').open())) and not list(csv.DictReader((t/'research/FL/placements.csv').open()))
print('PASS adjacency zero-length/isolation checks, asymmetric rejection, fixture patch rejection, 67 draft research rows with zero fabricated services/placements.')
