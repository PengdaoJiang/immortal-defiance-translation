"""Negative-only malformed dependencies; never mint a positive acceptance."""
import copy
import importlib
import json
from pathlib import Path
from unittest import mock
from candidate_loader import ROOT, HERE, load_candidate
P=load_candidate()
COMBO=ROOT/'build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-successor-combination-20261023'
READY=COMBO/'m3-install-ready'

def main():
    results=[]
    def reject(label,call):
        try:call()
        except (P.PipelineError,P.M3M2AcceptanceReuseError,ValueError) as exc:results.append(dict(case=label,error=str(exc),rejected=True))
        else:raise AssertionError('negative passed: '+label)
    # Full actual registry structure and only the actual current M2 outputs
    # are needed here; this negative suite never runs a source/guard precheck.
    snapshot=P.load_json(P.M2_NOMENCLATURE_SNAPSHOT_PATH)
    ids=[snapshot[k] for k in ('producer_receipt_id','review_receipt_id','adjudication_receipt_id')]
    receipts=P._pipeline_governance.validate_selected_task_receipts(ids,READY/'successor-registry.tsv',workspace_root=ROOT)
    assert receipts['valid']
    reuse=importlib.import_module(P.M3M2GuardReadSet.__module__)
    binding=P.m3_m2_snapshot_binding(P.M2_NOMENCLATURE_SNAPSHOT_PATH)
    scope=object()
    code=P.m3_m2_reuse_code_sha256s((Path(P.__file__),Path(P._pipeline_governance.__file__),Path(P._m2_recall_projection.__file__),Path(P.__file__).with_name('m2_recovery_successor.py')))
    # Every object below is deliberately invalid. No positive proof is made,
    # no real guard return is replaced and no future P/C/A is synthesized.
    parameters=dict(snapshot_path=binding[0],snapshot_sha256=binding[1],chinese_projection_sha256=binding[2],
        source_critical_sha256=binding[3],current_critical_sha256=binding[3],
        dependency_signatures=reuse.M3M2GuardReadSetBinding((),()),code_sha256s=code,scope=scope,_seal=P._M3_M2_REUSE_PROOF_SEAL)
    bads=[('not-a-proof',(None,scope)),('wrong-call-scope',(P.M3M2AcceptanceReuseProof(**parameters),object()))]
    for label,field,value in [('wrong-snapshot','snapshot_sha256','0'*64),('wrong-source','current_critical_sha256','0'*64),('wrong-code','code_sha256s',()),('wrong-seal','_seal',object())]:
        altered={**parameters,field:value};bads.append((label,(P.M3M2AcceptanceReuseProof(**altered),scope)))
    wrong_dep=reuse.M3M2GuardReadSetBinding(((reuse._path_key(P.M2_NOMENCLATURE_SNAPSHOT_PATH),(0,)),),())
    bads.append(('drifted-readset',(P.M3M2AcceptanceReuseProof(**{**parameters,'dependency_signatures':wrong_dep}),scope)))
    with mock.patch.object(P,'_m2_source_old_read_bindings',side_effect=AssertionError('malformed proof must fail, never fallback')):
        for label,bad in bads:
            reject('existing-proof:'+label,lambda bad=bad:P._m2_accepted_successor_evidence(snapshot,receipts,_m2_acceptance_reuse=bad))
    # Isolate the exact final canonical comparison from the already-proven
    # same-state source evidence, with deliberately false unaccepted values.
    direct=P.load_json(READY/'candidate-bindings.json')['bindings']
    view,paths=P._m3_candidate_file_bindings(direct)
    errors=[]
    tables={name:P._load_nomenclature_table(name,errors,current_view=view) for name in P.NOMENCLATURE_TABLE_SCHEMAS};assert not errors
    sources={row['source_id']:row for row in P._read_exact_tsv_rows(paths['data/research/sources.tsv'],P.RESEARCH_SOURCE_HEADER,label='candidate sources')}
    # Selected actual M3 outputs only; no malformed producer is ever accepted.
    p_id='RCP-20261015-7101';p_row=receipts['by_id'][p_id]
    c_id=next(key for key,row in receipts['by_id'].items() if row['review_of_receipt_id']==p_id)
    a_id=next(key for key,row in receipts['by_id'].items() if row['review_of_receipt_id']==c_id)
    producer=P.load_json(ROOT/p_row['output_path']);manifest=P._m3_locked_input_manifest(producer,p_row,p_row['scope_id'])
    evidence=P._m2_signed_successor_inputs(receipts['by_id'][snapshot['producer_receipt_id']],snapshot,COMBO/'physical-m2/candidate-root')
    def operation():
        return P._m3_inherited_m2_input_sha256(producer=producer,producer_receipt=p_row,review_receipt=receipts['by_id'][c_id],adjudication_receipt=receipts['by_id'][a_id],batch_id=p_row['scope_id'],item_inputs=manifest['item_inputs'],receipts=receipts,snapshot_path=P.M2_NOMENCLATURE_SNAPSHOT_PATH,tables=tables,research_source_metadata=sources)
    for label,field,value in [('wrong-old-M2','m2_snapshot_sha256','0'*64),('wrong-old-Chinese-projection','m2_chinese_projection_sha256','0'*64),('wrong-batch','batch_id','M3-N2N4-20261011-0080')]:
        bad=copy.deepcopy(manifest);bad[field]=value
        with mock.patch.object(P,'_m3_locked_input_manifest',return_value=bad),mock.patch.object(P,'_m2_accepted_successor_evidence',return_value=evidence):
            reject(label,operation)
    for output in ('TECHNIQUES','ARTIFACTS'):
        path=ROOT/f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{output}.m5-eight-source-20261023.producer.json'
        doc=P.load_json(path);row=next(row for row in receipts['by_id'].values() if row['output_path']==path.relative_to(ROOT).as_posix())
        bad=copy.deepcopy(doc);bad['current_producer_confirmation']['statement']['sha256']='0'*64
        reject('wrong-statement-lock:'+output,lambda bad=bad,row=row:P._m3_locked_inherited_item_context(bad,row,receipts,READY/'successor-registry.tsv'))
    view.verify()
    (HERE/'boundary-results.json').write_text(json.dumps(dict(scope='negative-only false unaccepted parameters; not acceptance evidence',negatives=results,negative_count=len(results),all_rejected=True,source_prechecks=0,guards=0),ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(dict(negative_count=len(results),all_rejected=True,source_prechecks=0,guards=0)))

if __name__=='__main__':main()
