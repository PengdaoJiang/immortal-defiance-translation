import json,sys,pathlib,hashlib
p=pathlib.Path('data/editorial/m6/v09/volume-producer-final-20261114');x=json.loads((p/'changes.json').read_text())
if sys.argv[1]=='header':print(json.dumps({k:v for k,v in x.items() if k!='changes'},ensure_ascii=False));raise SystemExit
for i,r in enumerate(x['changes'][int(sys.argv[1]):int(sys.argv[2])],int(sys.argv[1])):
 z=r['inherited_object_provenance'];o=z['original_object'];orig=json.loads(pathlib.Path(z['changes']['path']).read_text())['changes'][int(z['pointer'].split('/')[-1])];assert orig==o
 assert all(r.get(k)==v for k,v in o.items())
 q=dict(r);q['inherited_object_provenance']={k:v for k,v in z.items() if k!='original_object'}
 print('OBJECT',i,json.dumps(q,ensure_ascii=False,separators=(',',':')))
