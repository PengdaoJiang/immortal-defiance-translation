"""Freeze existing A artifacts only after finite checks; never rewrites a freeze."""
import datetime
import hashlib
import json
from pathlib import Path
from verify_adjudication import verify

ROOT=Path('.')
JOB=Path(__file__).resolve().parent
AID='01a129c6-47ae-7911-b856-a26e03219d9c'
FILES=['adjudication.md','use-adjudication.md','adoption-index.json','input-locks.json','reading-scope.md','read-anchors.json','qa.json','prepare_adjudication.py','verify_adjudication.py','freeze_adjudication.py','handoff.md']

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def info(p): return {'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size}
def put(name,data):
    path=JOB/name
    with path.open('x',encoding='utf-8',newline='\n') as f:
        f.write(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
    assert not (JOB/'handoff-locks.json').exists(), 'Already frozen'
    assert not (JOB/'output-locks.json').exists(), 'Output manifest already exists'
    report=verify()
    old_report=json.loads((JOB/'qa.json').read_text(encoding='utf-8'))
    assert report==old_report, 'QA changed before freeze'
    assert all((JOB/name).is_file() and (JOB/name).stat().st_size for name in FILES)
    assert not set(FILES)&{'prompt.txt','request.json','stdout.jsonl','stderr.log','result.md'}
    frozen=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    outputs=[info(JOB/name) for name in FILES]
    put('output-locks.json',{'adjudicator_task_id':AID,'stage':'M3','frozen_at_utc':frozen,'outputs':outputs,'excludes':'Host files/live logs and the two lock envelopes; handoff binds output manifest, handoff digest returned externally.'})
    put('handoff-locks.json',{
        'status':'frozen-completed-independent-adjudication','literary_disposition':'accepted-bounded-exact-current-bytes',
        'stage':'M3','scope':'Cultural U4 species702/753, abilities756–788, artifacts2972/2534/1246/1633 only: S1/S2/F1/H1/H2/R1/R2 plus I1–I10 bounded inheritances',
        'adjudicator_task_id':AID,'producer_task_id':'01a129a3-ce10-7cb3-948a-9fa53f9308f3','counter_reviewer_task_id':'01a129b9-00ad-7991-bf02-e00e8fc263bb',
        'context_policy':'full-context','frozen_at_utc':frozen,
        'identity_source':{'path':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),'event_type':'thread.started','thread_id':AID,'whole_live_log_hashed':False},
        'immediate_C_review_sha256':'8E20876B413221B538E2E1C6FA5762AAC4372F11AF9914F0DFF95E57B4E3637D',
        'C_handoff_sha256':'53FA12C89AE8A7B7AE91900FB90924A45DBD52882945E3E2D633F017FBA8654F',
        'C_dispositions_sha256':'395F86EA1508B63CAF140FE2BE4CC5968F38E77726AD8135424A008B7D091E7F',
        'P_producer_sha256':'56E921281C930EF600960450FCD71FA2E2C5597FBF5D27823054E8DFC70A1443',
        'P_payload_sha256':'2575BC22A9DADA5E0867787AE029AA49F00964F754F25EF7F174D052285375B0',
        'P_handoff_sha256':'3CDCD27A3B8BEDC83252539A268270FF0BB9C96679EB3CBA198BEE997D12573B',
        'cultural_A_sha256':'0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3',
        'input_manifest':info(JOB/'input-locks.json'),'output_manifest':info(JOB/'output-locks.json'),
        'adjudication':info(JOB/'adjudication.md'),'adoption_index':info(JOB/'adoption-index.json'),
        'outputs':outputs,'read_order':['adjudication.md','use-adjudication.md','adoption-index.json','reading-scope.md','input-locks.json','qa.json','handoff.md'],
        'new_operations':[],'rework_required_within_scope':[],
        'formal_receipts_allocated':False,'formal_installation_performed':False,'PROJECT_or_M3_accepted':False,
        'limits':'Only exact reviewed bytes. H2 retains historical P submission state. Outside-scope AF1478/1628 locations are referrals, not adjudicated changes. No DP/DQ signature, source patches, new external source, future subject or branch of old C chain.',
        'next':'Main task verifies scope/version/interfaces and archives under this real A; compose spans in the single final candidate outlet, preserve old chains, run applicable official QA. No repeat whole-package literary adjudication requested. This A stops frozen at M3.'})
    print(json.dumps({'frozen':True,'adjudicator_task_id':AID,'adjudication_sha256':sha(JOB/'adjudication.md'),'adoption_index_sha256':sha(JOB/'adoption-index.json'),'handoff_sha256':sha(JOB/'handoff-locks.json'),'outputs':len(outputs)},ensure_ascii=False))
