import sys,json
from pathlib import Path
repo=Path('.');sys.path.insert(0,str(repo));from scripts.editorial_delta import read_evidence_selection
family,suffix,*ids=sys.argv[1:];f=repo/f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{family}.{suffix}.producer.reading.json';w=json.loads(f.read_text());o=w['original'];d=json.loads(read_evidence_selection(repo,o['path'],o['sha256'],commit_oid=w['source_git_commit'])['content']);print('WRAPPER',f.relative_to(repo),'ORIGINAL',o,'COMMIT',w['source_git_commit'])
for i,x in enumerate(d['item_records']):
 if x.get('item_id','').split('-')[-1].lstrip('0') in ids:
  y={k:v for k,v in x.items() if k!='exact_current_projection'};p=x.get('exact_current_projection',{});y['exact_current_projection']={k:v for k,v in p.items() if k in ['item','selection','name_analysis']};print('INDEX',i,json.dumps(y,ensure_ascii=False,indent=2))
