import sys,json
from pathlib import Path
r=Path('.');sys.path.insert(0,str(r));sys.dont_write_bytecode=True
from scripts.editorial_delta import read_evidence_selection
f,s,*ids=sys.argv[1:];q=json.loads((r/f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{f}.{s}.producer.reading.json').read_text());o=q['original'];d=json.loads(read_evidence_selection(r,o['path'],o['sha256'],commit_oid=q['source_git_commit'])['content'])
print('NAVIGATION ORIGINAL',o)
for i,x in enumerate(d['item_records']):
 if x['item_id'].split('-')[-1].lstrip('0') in ids:
  p=x['exact_current_projection']; print(i,x['item_id'],json.dumps({k:p.get(k) for k in ['item','selection']},ensure_ascii=False));print('PRIORITY',json.dumps(x.get('current_effective_priority'),ensure_ascii=False));print('USE_BINDING',json.dumps({k:v for k,v in x.get('actual_uses',{}).items() if not k.endswith('sha256s') and not k.endswith('source_keys')},ensure_ascii=False))
