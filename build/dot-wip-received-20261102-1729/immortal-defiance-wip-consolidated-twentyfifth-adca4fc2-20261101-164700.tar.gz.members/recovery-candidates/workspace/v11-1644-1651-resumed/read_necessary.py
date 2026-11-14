import json,sys
from pathlib import Path
sys.dont_write_bytecode=True
r=Path('.');sys.path.insert(0,str(r))
from scripts.editorial_delta import read_evidence_selection
f,s,*ids=sys.argv[1:];p=r/f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{f}.{s}.producer.reading.json';w=json.loads(p.read_text());o=w['original'];d=json.loads(read_evidence_selection(r,o['path'],o['sha256'],commit_oid=w['source_git_commit'])['content'])
def clean(v,k=''):
 if isinstance(v,dict): return {a:clean(b,a) for a,b in v.items() if a not in ['source_key_sha256s','additional_source_key_sha256s','shared_root_interface_source_keys']}
 if isinstance(v,list): return [clean(x) for x in v]
 return v
print('ORIGINAL',o,'COMMIT',w['source_git_commit'])
for i,x in enumerate(d['item_records']):
 if x.get('item_id','').split('-')[-1].lstrip('0') in ids:
  y=clean(x);q=y.get('exact_current_projection',{});y['exact_current_projection']={k:v for k,v in q.items() if k in ['item','selection','name_analysis']}; print('INDEX',i,json.dumps(y,ensure_ascii=False,indent=2))
