import json,sys
from pathlib import Path
sys.path.insert(0,'scripts');from judgment_references import read_judgment_view
spec=[('TECHNIQUES','m5-eight-source-20261023',[110,437]),('SPECIES','cultural-20261022',[99]),('ARTIFACTS','m5-eight-source-20261023',[293]),('ABILITIES','cultural-20261022',[48,49]),('PERSONS','cultural-20261022',[60,67]),('ORGANIZATIONS','cultural-20261022',[59])]
for f,stem,ns in spec:
 v=Path(f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{f}.{stem}.producer.reading.json');o=json.loads(v.read_text())['original'];d=read_judgment_view(Path.cwd(),str(v),o['path'],o['sha256'],o['bytes']);a=json.loads(Path(f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{f}.{stem}-adjudication/adjudication.json').read_text())
 for i in ns:
  r=d['item_records'][i];p=r['exact_current_projection'];print('\n###',f,i,'P',o)
  q={k:v for k,v in r.items() if k!='exact_current_projection'};q['current']={k:v for k,v in p.items() if k not in ('english_precedents','linked_sources','rendering_candidates')};q['selected_candidates']=[c for c in p['rendering_candidates'] if c['rendering_id']==r['selected_rendering_id']];print(json.dumps(q,ensure_ascii=False,indent=2));print('A',json.dumps(a['item_adjudications'][i],ensure_ascii=False))
