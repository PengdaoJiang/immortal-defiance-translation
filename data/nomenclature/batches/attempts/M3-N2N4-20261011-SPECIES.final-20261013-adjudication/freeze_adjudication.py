"""Freeze only this job's authored outputs after applicable QA. No host files touched."""
from prepare_adjudication import *
from datetime import datetime,timezone

def main():
    target=JOB/'output-locks.json'
    assert not target.exists(), 'Already frozen; do not rewrite'
    q=obj(JOB/'format-qa.json');assert q['status']=='passed-applicable-format-checks' and q['errors']==[]
    inputs=obj(JOB/'input-locks.json')
    assert all(sha(ROOT/r['path'])==r['sha256'] for r in inputs['inputs'])
    a=obj(JOB/'adjudication.json');assert a['disposition']=='rework-required' and len(a['item_adjudications'])==106
    names=['adjudication.json','adjudication.md','item-adjudications.md','forms-and-use-adjudication.md','reading-scope.md','identity.json','input-locks.json','format-qa.json','view-fidelity-qa.json','handoff.md','source-windows.jsonl','item-reasons.tsv','read-access.json','read_evidence.py','prepare_adjudication.py','verify_adjudication.py','freeze_adjudication.py']
    rows=[{'path':n,'sha256':sha(JOB/n),'bytes':(JOB/n).stat().st_size} for n in names]
    out={'adjudicator_task_id':A_ID,'status':'frozen-completed-independent-adjudication-rework-required','context_policy':'full-context',
         'stage':'M3','batch_id':a['batch_id'],'frozen_at_utc':datetime.now(timezone.utc).isoformat(),
         'producer_receipt_id':a['producer_receipt_id'],'review_receipt_id':a['review_receipt_id'],'reserved_adjudication_receipt_id':'RCP-20261013-6045',
         'producer_output_sha256':P_HASH,'review_output_sha256':C_HASH,'subject_sha256':a['subject_sha256'],
         'adjudication_output_sha256':sha(JOB/'adjudication.json'),'disposition':'rework-required','disposition_summary':a['disposition_summary'],
         'formal_acceptance':False,'registry_receipt_written':False,'future_successor_signed':False,'M3_accepted':False,
         'files':rows,'self_hash_excluded':True,'host_files_not_outputs':['prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'],
         'immutable_after_freeze':True}
    target.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n','utf-8')
    assert all(sha(JOB/r['path'])==r['sha256'] for r in rows)
    print(json.dumps({'adjudication_sha256':out['adjudication_output_sha256'],'output_lock_sha256':sha(target),'frozen_files':len(rows),'disposition':out['disposition']},ensure_ascii=False))
if __name__=='__main__':main()
