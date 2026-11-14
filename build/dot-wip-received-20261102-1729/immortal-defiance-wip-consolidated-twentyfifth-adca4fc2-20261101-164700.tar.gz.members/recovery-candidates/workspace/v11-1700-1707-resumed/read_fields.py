import json,sys
from pathlib import Path
sys.dont_write_bytecode=True
r=Path('.');sys.path.insert(0,str(r))
from scripts.editorial_delta import read_evidence_selection
f,s,*ids=sys.argv[1:];w=json.loads((r/f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{f}.{s}.producer.reading.json').read_text());o=w['original'];d=json.loads(read_evidence_selection(r,o['path'],o['sha256'],commit_oid=w['source_git_commit'])['content']);print('EXACT ORIGINAL',o,'PIN',w['source_git_commit'])
for i,x in enumerate(d['item_records']):
 if x.get('item_id','').split('-')[-1].lstrip('0') in ids:
  q=x.get('exact_current_projection',{});z={'index':i,'item':q.get('item'),'selection':q.get('selection'),'current_NAME':[v for v in q.get('name_analysis',[])if v.get('status')=='approved'],'chain':x.get('effective_inherited_literary_chain'),'priority':x.get('current_original_P_priority'),'extra_keys':list(x)}
  print(json.dumps(z,ensure_ascii=False))
