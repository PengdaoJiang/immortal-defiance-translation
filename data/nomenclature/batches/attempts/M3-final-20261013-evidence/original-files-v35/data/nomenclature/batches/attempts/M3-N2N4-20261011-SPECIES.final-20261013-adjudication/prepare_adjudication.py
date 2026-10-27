"""Local serialization of this A's authored decisions; no literary decisions by code."""
from pathlib import Path
import csv, json, hashlib, sys, importlib.util
sys.dont_write_bytecode = True
ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P_PATH = ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-SPECIES.final-20261013.producer.json'
C_DIR = ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-SPECIES.final-20261013-counter'
P_HASH = 'F8D6D5831BB2A1246D1131946888472C5560C47960A7CFE09346B2614C88A97F'
C_HASH = 'B53D6421CC17A977CA222FE69DEA03B05D6AB5BCF194E2DC65BF6B4A08F6961E'
A_ID = '01a1345f-9f6c-7b93-bca6-d642d3616565'
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest().upper()
def obj(path): return json.loads(path.read_text('utf-8-sig'))
def write(name,value):
    assert not (JOB/'output-locks.json').exists(), 'Frozen output: no rewriting'
    (JOB/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n','utf-8')

def main():
    assert sha(P_PATH)==P_HASH and sha(C_DIR/'counter-review.json')==C_HASH
    p=obj(P_PATH); c=obj(C_DIR/'counter-review.json')
    event=next(json.loads(line) for line in (JOB/'stdout.jsonl').open(encoding='utf-8-sig') if json.loads(line).get('type')=='thread.started')
    assert event['thread_id']==A_ID
    config=obj(JOB/'request.json'); args=config['args']
    assert 'gpt-6-astra' in args and any('model_reasoning_effort="xhigh"' in v for v in args)
    assert len({A_ID,p['producer_task_id'],c['counter_reviewer_task_id']})==3
    reasons=list(csv.DictReader((JOB/'item-reasons.tsv').open(encoding='utf-8'),delimiter='\t'))
    byid={f"NOM-{int(r['item_number']):06}":r['adjudicator_reason'] for r in reasons}
    assert len(reasons)==len(byid)==106 and set(byid)=={r['item_id'] for r in p['item_records']}
    items=[]; md=['# SPECIES 106项独立终裁意见','',f'真实A `{A_ID}`；准确P `{P_HASH}`；准确C `{C_HASH}`。','',
        '每项处分同时涵盖下列准确当前主选、策略、主体及完整有效用法。共同N2限度和25旧form见forms-and-use-adjudication.md；全批返修关闭及F01/O01见adjudication.md。accepted不等本批或M3已通过。','']
    for i,r in enumerate(p['item_records']):
        x=r['exact_current_projection'];selected=next(a for a in x['rendering_candidates'] if a['rendering_id']==r['selected_rendering_id'])
        d='rework-required' if r['item_id']=='NOM-000190' else 'accepted'
        entry={'item_id':r['item_id'],'item_subject_sha256':r['item_subject_sha256'],'disposition':d,
               'selected_rendering_id':r['selected_rendering_id'],'canonical_owner_id':r['n4_system_review']['canonical_owner_id'],
               'english_form':selected['english_form'],'strategy':selected['strategy'],
               'adjudicator_reason':byid[r['item_id']],
               'current_projection_pointer':f'/item_records/{i}/exact_current_projection',
               'effective_use_scope':'Complete applicable AC/AY/BH/complete-A chain; explicit BQ/BR/local-final-A successors; U4 S1/S2/I1 only for NOM-000631; current confirmed P restrictions. Full conditions remain binding, including bounded unresolved sentences. See adjudication.md and forms-and-use-adjudication.md.',
               'finding_dispositions':[{'finding_id':'F01','disposition':'adopt-bounded-rework','scope':'N2 current source representation; selected essence-soul retained'}] if d=='rework-required' else []}
        items.append(entry)
        md += [f"## {r['item_id']} {x['item']['zh_form']} — {selected['english_form']}",'',
               f"处分：{d}；{r['selected_rendering_id']}；{selected['strategy']}；{entry['canonical_owner_id']}。",'',
               byid[r['item_id']],'',f"item_subject：`{r['item_subject_sha256']}`；当前投影：`{entry['current_projection_pointer']}`。",'']
    a={'schema_version':1,'dossier_type':'m3-n2-n4-naming-adjudication','stage':'M3','batch_id':p['batch_id'],
       'producer_receipt_id':'RCP-20261013-6043','review_receipt_id':'RCP-20261013-6044','review_output_sha256':C_HASH,
       'subject_sha256':p['subject_sha256'],'disposition':'rework-required','item_adjudications':items,
       'adjudicator_task_id':A_ID,'producer_task_id':p['producer_task_id'],'counter_reviewer_task_id':c['counter_reviewer_task_id'],
       'context_policy':'full-context','reserved_adjudication_receipt_id':'RCP-20261013-6045',
       'producer_output_sha256':P_HASH,'input_manifest_sha256':p['input_manifest_sha256'],
       'disposition_summary':{'accepted':105,'rework-required':1,'unresolved':0},
       'adjudication_reason':'The complete current 106-item scope is adjudicated. Adopt 105 current item judgments with all effective use limits. NOM-000190 requires only a bounded N2 successor: its negative-control label coexists with a verified unsupported HAU soul-system locator, wrong source title and positive permission, contrary to the locked effective withdrawal. Retain essence-soul, strategy and owner; do not reject neighboring sources. This closes the exact F8D6/B53D attempt without conditional approval or a signature over future bytes.',
       'reading_scope':'reading-scope.md','readable_adjudication':'adjudication.md','item_reasoning':'item-adjudications.md',
       'form_and_actual_use_reasoning':'forms-and-use-adjudication.md',
       'delivery_observations':[{'observation_id':'O01','item_interface':'NOM-000631','disposition':'Refer exact four U4 A sidecars to the existing independent delivery lane; originals were available. No new literary rework or final-delivery-pass claim.','details':'adjudication.md'}],
       'attempt_closed':True,'conditional_acceptance':False,'future_successor_signed':False,
       'formal_acceptance':False,'registry_receipt_written':False,'M3_accepted':False}
    write('adjudication.json',a)
    (JOB/'item-adjudications.md').write_text('\n'.join(md),'utf-8')
    write('identity.json',{'adjudicator_task_id':A_ID,'identity_source':{'path':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),'event':event,'whole_live_log_hashed':False},
        'producer_task_id':p['producer_task_id'],'counter_reviewer_task_id':c['counter_reviewer_task_id'],
        'context_policy':'full-context','model_configuration':{'model':'gpt-6-astra','reasoning_effort':'xhigh','source':'request.json args','actual_dispatch_args':args,'backend_attestation_claimed':False},
        'distinct_P_C_A':True,'reserved_receipt_id':'RCP-20261013-6045','formal_receipt_written':False})
    print(json.dumps({'serialized_items':len(items),'disposition':a['disposition'],'identity':A_ID}))
if __name__=='__main__':main()
