import json,pathlib,sys
R=pathlib.Path(__file__).resolve().parents[5]
j=json.loads((R/'data/editorial/m6/v09/volume-producer-final-20261114/changes.json').read_text())
for i,c in enumerate(j['changes']):
 p=c['inherited_object_provenance'];o=p['original_object'];assert all(k in c and c[k]==v for k,v in o.items()),i
for i in range(int(sys.argv[1]),int(sys.argv[2])):
 c=j['changes'][i];p=c['inherited_object_provenance'];print('OBJECT',i);print(json.dumps({k:v for k,v in c.items() if k!='inherited_object_provenance'},ensure_ascii=False,indent=2));print('PROVENANCE',json.dumps({k:v for k,v in p.items() if k!='original_object'},ensure_ascii=False));print('original_object exact subset verified; identical fields read above, not suppressed differing content')
