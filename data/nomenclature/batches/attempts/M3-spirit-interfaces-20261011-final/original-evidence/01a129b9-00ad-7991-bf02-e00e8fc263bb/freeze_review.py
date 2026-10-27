"""One-time freezing of existing C artifacts. No upstream writes or receipts."""
from datetime import datetime, timezone
from verify_review import ROOT, JOB, P, CID, PID, sha, write_json, verify

assert not (JOB/'handoff-locks.json').exists(), 'Already frozen'
qa, actual=verify()
write_json('qa.json',qa)
names=['review.md','use-review.md','operation-dispositions.json','reading-scope.md',
       'source-windows.jsonl','input-locks.json','qa.json','agents-at-producer.md',
       'agents-change.diff','read_inputs.py','verify_review.py','build_review.py',
       'handoff.md','freeze_review.py']
outputs=[]
for name in names:
    path=JOB/name
    assert path.exists() and path.stat().st_size>0,name
    outputs.append({'path':path.relative_to(ROOT).as_posix(),'sha256':sha(path),'bytes':path.stat().st_size})
stamp=datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')
write_json('output-locks.json',{'counter_reviewer_task_id':CID,'status':'frozen-completed-counter-review-not-accepted','frozen_at_utc':stamp,'outputs':outputs})
write_json('handoff-locks.json',{
 'status':'frozen-completed-counter-review-not-accepted','stage':'M3','counter_reviewer_task_id':CID,
 'producer_task_id':PID,'context_policy':'isolated-context','frozen_at_utc':stamp,
 'scope':'Cultural U4 species702/753, abilities756–788, artifacts2972/2534/1246/1633 only; seven operations plus ten bounded inherited records',
 'identity_source':{'path':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),'event_type':'thread.started','thread_id':CID,'note':'Host-maintained live log; only actual first event used, not inherited owner. Whole log not hash-locked.'},
 'reviewed_producer_path':(P/'producer.md').relative_to(ROOT).as_posix(),
 'reviewed_producer_sha256':sha(P/'producer.md'),'reviewed_P_handoff_sha256':sha(P/'handoff-locks.json'),
 'reviewed_payload_sha256':sha(P/'precise-deltas.json'),
 'C_inputs_manifest_sha256':sha(JOB/'input-locks.json'),
 'review_sha256':sha(JOB/'review.md'),'C_dispositions_sha256':sha(JOB/'operation-dispositions.json'),
 'outputs_manifest':{'path':(JOB/'output-locks.json').relative_to(ROOT).as_posix(),'sha256':sha(JOB/'output-locks.json')},
 'outputs':outputs,
 'read_order':['review.md','use-review.md','operation-dispositions.json','reading-scope.md','input-locks.json','qa.json','handoff.md'],
 'recommendation':'Recommend the exact seven operations and ten bounded inheritances with their complete use limitations; no C-generated changes.',
 'known_input_change':'AGENTS dispatch paragraph only; exact historical bytes retained and current rule separately locked. All P literary/source inputs unchanged.',
 'next':'An eligible real A distinct from P and C reads the complete effective locked chain and records dispositions. Main task alone formally merges. This C stops frozen; no future receipt or acceptance claimed.'})
for row in outputs:
    assert sha(ROOT/row['path'])==row['sha256']
print('FROZEN C',CID)
print('review_sha256',sha(JOB/'review.md'))
print('handoff_sha256',sha(JOB/'handoff-locks.json'))
print('QA',qa['check_count'],'checks; exact 7 operations, 10 inheritance records, 642 source paragraphs.')
