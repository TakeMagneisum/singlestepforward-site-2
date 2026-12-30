import csv,json,glob,re,hashlib,collections
def read(n):return list(csv.DictReader(open(glob.glob('deliver/'+n+'*')[0],encoding='utf-8-sig')))
data={}
types={'WIC':'wic','Elder Helpline':'elder','Food bank locator':'food','Early learning':'child','Civil legal aid directory':'legal'}
for r in read('02'):
 g=r['geoid'];a=data.setdefault(g,{'routes':[],'names':[]})
 a['routes'].append([types[r['route']],r['provider']])
q={x['ref']:x for x in read('04')}
for x in read('08'):
 r=q[x['ref']];org=r['organization']
 if x['relation']!='named_county_claim' or r['priority']!='3 remaining' or r['substantial_extracts']=='0' or re.search('dental|early learning coalition|second harvest|all faiths food|health|clinic|shelter|legal|victim|crisis|mental|substance|medic|violence|recovery|veteran|disab|abuse|suicid|bankruptcy|treatment|financial|tax |addiction|pregnan|hospital|evict|child protect|rehab|homeless|HIV|domestic|emergency|detox',org+' '+r['program'],re.I) or re.search(r'[0-9]{4}|@|https|\.org|\.com',org,re.I):continue
 data[x['geoid']]['names'].append(org)
for a in data.values():a['names']=sorted(set(a['names']))
print(len(data),sum(len(a['names']) for a in data.values()))
print(' | '.join(sorted(set(n for a in data.values()for n in a['names'])))[:1950])
json.dump(data,open('kit/FL.json','w'),ensure_ascii=False,separators=(',',':'))
