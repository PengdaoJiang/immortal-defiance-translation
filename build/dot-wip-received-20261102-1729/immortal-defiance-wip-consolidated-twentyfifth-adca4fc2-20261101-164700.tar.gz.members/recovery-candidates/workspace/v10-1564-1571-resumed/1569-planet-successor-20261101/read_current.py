import sys,json,pathlib,hashlib
sys.dont_write_bytecode=True
r=pathlib.Path('.');sys.path.insert(0,str(r));from scripts.editorial_delta import read_evidence_selection
out=r.parent/'v10-1564-1571-resumed/1569-planet-successor-20261101';b='data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.m5-three-existing-20261022'
v=b+'.producer.reading.json';w=json.loads((r/v).read_text());s=w['original'];d=read_evidence_selection(r,s['path'],s['sha256'],judgment_view=v,pointer='/item_records/15');(out/'current-PLACES15-full.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');x=d['content'];print('P source',d['source']);print('recordkeys',x.keys());pr=x['exact_current_projection'];print('projectionkeys',pr.keys());print(json.dumps(pr,ensure_ascii=False,indent=2))
for role,name in [('counter','counter-review'),('adjudication','adjudication')]:
 p=r/f'{b}-{role}/{name}.json';z=json.loads(p.read_bytes());print('ROLE',role,len(p.read_bytes()),hashlib.sha256(p.read_bytes()).hexdigest(),'keys',z.keys());(out/f'current-{role}-keys.json').write_text(json.dumps(list(z.keys())))
 for k,y in z.items():
  if isinstance(y,list):print(k,len(y),json.dumps(y[:1],ensure_ascii=False)[:1400])
