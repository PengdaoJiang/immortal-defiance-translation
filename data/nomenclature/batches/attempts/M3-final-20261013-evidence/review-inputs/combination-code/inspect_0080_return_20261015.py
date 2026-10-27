"""Read-only precise carrier inventory for the explicitly assigned five items."""
import json
from pathlib import Path
from prepare_use_association import js,jl
WORK=Path(__file__).resolve().parent;ROOT=WORK.parents[2]
IDS={'NOM-000951','NOM-001847','NOM-002266','NOM-003061','NOM-003272'}
KEYS={'USE-D640237D59EA00DE5BEFC566','USE-C94B688C2BFB01DFE35C2BA3','USE-7649B97B211611ED59511230','USE-8864A3D9A69724A919011045','USE-567A1AF95DAC1A311E1D43B0','USE-5B40C25EA30126D6BD2FD022','USE-4CD3EA6F15372D54C63F02D9','USE-6D032626FA8F3E200716AE54','USE-099288773415F699D106D83D'}
def walk(v,path=''):
 if isinstance(v,dict):
  if v.get('candidate_id') in KEYS:yield path,v
  for k,x in v.items():yield from walk(x,path+'/'+k)
 elif isinstance(v,list):
  for n,x in enumerate(v):yield from walk(x,path+'/'+str(n))

mat=WORK/'all-scopes-v17/candidate-root/materialization';index=jl(mat/'source-association-index.jsonl');hits=[]
for name in ('current-use-payloads.jsonl','additional-current-use-projections.jsonl'):
 for n,r in enumerate(jl(mat/name),1):
  for path,row in walk(r):hits.append({'file':name,'line':n,'pointer':path,'candidate_id':row['candidate_id'],'source_key_sha256':index[n-1]['source_key_sha256'] if name.startswith('current-use') else r['source_key_sha256'],'row':row})
print(json.dumps({'nine_candidate_hits':hits},ensure_ascii=False))
for h in jl(mat/'exact-scope-P-handoffs.jsonl'):
 if h['item_id'] in IDS:
  original=h['effective_sources']['complete_selection_source_record'];original=json.loads(original) if isinstance(original,str) else original
  print(json.dumps({'item_id':h['item_id'],'conditions':h.get('conditions'),'actual_use_destinations':h.get('actual_use_destinations'),'current_original_P_operations':h.get('current_original_P_operations'),'N_keys':list(original),'N_selected_fields':{k:original.get(k) for k in ('six_tests','local_relationship_scope','disclosure_boundary','current_registered_forms','whole_book_use_binding')}},ensure_ascii=False))
