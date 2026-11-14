"""One actual inherited group against exact P/C/A, no generated literary judgments."""
import copy,csv,json,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H/'s5-candidate'));from scripts import novel_pipeline as p, editorial_delta as e
root=H/'new-m1-fixture';old=p.ROOT
for name,value in list(vars(p).items()):
 if isinstance(value,Path):
  try:rel=value.relative_to(old)
  except ValueError:continue
  setattr(p,name,p.Path(root/rel))
p.ROOT=p.Path(root);crit='B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0';manifest=json.loads((root/'data/nomenclature/manifest.json').read_bytes());_,doc,_=p._m2_load_signed_current_screening(manifest['screening_evidence'],crit);views=p._m2_exact_screening_evidence_view(doc);group=next(g for g in doc['dispositions'] if g['group_id']=='M2-SCREEN-F388-0001');tables={name:p._read_exact_tsv_rows(root/'data/nomenclature'/f'{name}.tsv',schema,label=name) for name,schema in p.NOMENCLATURE_TABLE_SCHEMAS.items()};owners={r['item_id']:r for r in tables['items']};src=p._read_exact_tsv_rows(root/'data/research/sources.tsv',p.RESEARCH_SOURCE_HEADER,label='sources');sources={r['source_id']:r for r in src};input_view=p._m2_exact_external_input_view();inputs=p.m2_external_input_census(owners,_input_view=input_view);refs={(ref['path'],ref['sha256']) for ref in group['evidence']};anchors={x['anchor']:x['sha256'] for x in group['local_anchors']};additions={v['item_id'] for v in inputs.values() if v.get('variants') and all(x['source']=='actual-addition' for x in v['variants'])};op=p.Path.open
with p._m2_exact_current_receipt_originals():
 receipts=p.validate_task_receipts();assert receipts['valid'];absent=set();members,errors=p._validate_m2_external_inherited_chain(group,item_owners=owners,tables=tables,source_metadata=sources,evidence_refs=refs,group_anchors=anchors,input_anchors={k:v['anchor'] for k,v in inputs.items() if v.get('tp')},receipts=receipts,actual_addition_ids=additions,_evidence_view=views,_evidence_absent=absent)
 print('actual group',group['group_id'],'members',len(members),'errors',len(errors),'missing P error',any('inherited producer output is invalid' in x for x in errors),flush=True)
 for error in errors[:8]:print('ERROR',error,flush=True)
 assert not any('inherited producer output is invalid' in x for x in errors)
 p._m2_verify_source_watched([p._M2SourcePinnedWatch(v) for v in views]);assert all(not x.exists() for x in absent)
 ref=group['inherited_chain']['producer']['artifact']
 try:p._m2_screening_locked_bytes(dict(ref,sha256='0'*64),views,set())
 except p.PipelineError:print('wrong producer SHA rejected',flush=True)
 else:raise AssertionError('wrong producer SHA accepted')
 class Fake: pass
 try:p._m2_screening_locked_bytes(ref,(Fake(),Fake(),Fake()),set())
 except p.PipelineError:print('forged view rejected',flush=True)
 else:raise AssertionError('forged view accepted')
 try:p._m2_screening_locked_bytes(ref,None,set())
 except p.PipelineError:print('missing view keeps original physical failure',flush=True)
 else:raise AssertionError('missing view accepted')
 bad=copy.deepcopy(group);bad['inherited_chain']['counter_review']['locks_producer_sha256']='0'*64
 _,bad_errors=p._validate_m2_external_inherited_chain(bad,item_owners=owners,tables=tables,source_metadata=sources,evidence_refs=refs,group_anchors=anchors,input_anchors={k:v['anchor'] for k,v in inputs.items() if v.get('tp')},receipts=receipts,actual_addition_ids=additions,_evidence_view=views,_evidence_absent=set())
 assert any('counter-review does not lock the inherited producer output' in x for x in bad_errors),bad_errors
 print('tampered C-to-P lock rejected',flush=True)
 assert p.Path.open is op
print('single group mechanical validation only; no M2 acceptance',flush=True)
