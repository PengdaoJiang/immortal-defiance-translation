"""Real read-only full M1 predecessor validation; never a new issue acceptance."""
from pathlib import Path
import runpy, json
state=runpy.run_path(str(Path(__file__).with_name('replay_historical_m1.py')))
p=state['p'];corpus=state['corpus'];receipts=state['receipts'];proof=state['proof'];root=state['root']
from scripts import source_preserved_successor as bound
raw=(root/'data/alignment/zh-review.tsv').read_bytes()
rows=bound._rows(raw,p.CHINESE_REVIEW_HEADER,'actual predecessor')
scopes=p.chinese_alignment_scopes(corpus);bound._canonical_rows(rows,scopes,'actual predecessor')
by_scope={r['scope_id']:r for r in rows}; registry=state['rows']
batches=p.chinese_alignment_batches(corpus)
for index,batch in enumerate(batches,1):
    ids=bound._chain_ids(registry,batch['batch_id'])
    bound._governance_rows(by_scope,batch,receipts,ids)
    producer=receipts['by_id'][ids[0]];subject=p.chinese_alignment_batch_subject_sha256(batch['scope_ids'],by_scope)
    kwargs=dict(producer_receipt_id=ids[0],review_receipt_id=ids[1],adjudication_receipt_id=ids[2],dossier_path=producer['output_path'],subject_sha256=subject)
    errors=p.validate_receipt_chain(receipts,stage='M1',scope_id=batch['batch_id'],**kwargs)
    errors+=p.validate_m1_alignment_batch_artifacts(corpus,batch=batch,rows_by_scope=by_scope,receipts=receipts,_input_reconstructor=proof,**kwargs)
    if errors:raise RuntimeError((batch['batch_id'],errors))
    if index%30==0:print('actual predecessor batches checked:',index,flush=True)
state['view'].verify()
assert (root/'data/alignment/zh-review.tsv').read_bytes()==raw
print(json.dumps(dict(kind='REAL OLD M1 ONLY; not new three-issue acceptance',actual_batches=len(batches),actual_scopes=len(rows),validated_current_receipts=len(state['selected']),formal_writes=0,new_receipts=0),indent=2),flush=True)
