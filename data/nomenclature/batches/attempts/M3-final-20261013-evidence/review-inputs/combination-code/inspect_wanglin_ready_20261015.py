"""Read-only scoped current handoff checks before standard materialization."""
import json
from pathlib import Path
from prepare_use_association import js,jl,sha
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];W=Path(__file__).resolve().parent
oldp=W/'standard-packages-names-places-v8/installation-root/data/nomenclature/batches/attempts/M3-N2N4-20261011-WANGLIN.final-20261013.producer.json';old=js(oldp);mat=W/'all-scopes-v18/candidate-root/materialization'
np,tables,owners,tb,sources=model(W/'all-scopes-v18/candidate-root');ids={r['item_id'] for r in old['item_records']};changes=[]
for r in old['item_records']:
 i=r['item_id'];p=r['exact_current_projection'];cur=np.m3_item_promotion_projection(i,item_owners=owners,termbase_tables=tb)
 differences={}
 if cur!=p['promotion']:differences['promotion']={'before':p['promotion'],'after':cur}
 for table,key in [('name-analysis','name_analysis'),('rendering-candidates','rendering_candidates'),('english-precedents','english_precedents')]:
  assert p[key]==[x for x in tables[table] if x['item_id']==i],(i,table)
 assert p['item']==owners[i] and all(sources[x['source_id']]==x for x in p['linked_sources'])
 h=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
 if h!=r['item_subject_sha256']:changes.append({'item_id':i,'before_subject':r['item_subject_sha256'],'after_subject':h,'differences':differences})
assets={Path(x['formal_target_path']).name:ROOT/x['candidate_local_path'] for x in old['attachments']};uses=jl(assets['actual-use-current.jsonl']);rows=jl(mat/'current-use-payloads.jsonl');index=jl(mat/'source-association-index.jsonl');bykey={x['source_key_sha256']:rows[n] for n,x in enumerate(index)};changed=[]
for r in uses:
 k=r['association']['source_key_sha256']
 if k in bykey and r['current_projection']!=bykey[k]:changed.append({'source_key_sha256':k,'before':r['current_projection'],'after':bykey[k]})
hs=[r for r in jl(mat/'exact-scope-P-handoffs.jsonl') if r['package']=='wanglin'];extras=[r for r in jl(mat/'additional-current-use-projections.jsonl') if 'wanglin' in r['packages']];carriers=[r for r in jl(mat/'places-package-condition-carriers.jsonl') if r['package']=='wanglin'];ops=[r for r in jl(mat/'places-local-exact-operation-and-copy-map.jsonl') if r['locked_P_operation']['package']=='WANGLIN'];rep=[r for r in jl(mat/'places-local-representation-packets.jsonl') if r['package']=='WANGLIN'];legacy=[r for r in jl(mat/'places-local-legacy-successor-and-prose-selectors.jsonl') if r['package']=='WANGLIN']
print(json.dumps({'old_P_sha256':sha(oldp),'member_ids':sorted(ids),'subject_changes':changes,'current_old_count':len(uses),'changed_current':changed,'extras_count':len(extras),'extra_keys':[r['source_key_sha256'] for r in extras],'old_extra_keys':[r['source_key_sha256'] for r in jl(assets['additional-current-use-projections.jsonl'])],'handoff_count':len(hs),'carrier_count':len(carriers),'carriers':[{'source':r['source'],'record_type':r.get('record_type'),'keys':list(r)} for r in carriers],'operation_count':len(ops),'representation_count':len(rep),'legacy_count':len(legacy)},ensure_ascii=False,indent=2))
