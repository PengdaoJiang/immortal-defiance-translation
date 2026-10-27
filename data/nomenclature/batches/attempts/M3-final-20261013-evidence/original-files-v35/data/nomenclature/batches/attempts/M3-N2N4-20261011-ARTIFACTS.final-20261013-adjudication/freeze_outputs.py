"""One-time freeze of this A's own job artifacts. Never writes host files."""
import datetime, hashlib, json, pathlib
job=pathlib.Path(__file__).resolve().parent
lock=job/'output-locks.json'
if lock.exists():raise SystemExit('Already frozen; no rewrite permitted.')
qa=json.loads((job/'qa.json').read_text(encoding='utf-8'))
a=json.loads((job/'adjudication.json').read_text(encoding='utf-8'))
assert qa['status']=='pass' and not qa['errors'] and qa['adjudication_schema_checked']
assert a['disposition']=='rework-required' and len(a['item_adjudications'])==316
names=['adjudication.json','adjudication.md','item-opinions.tsv','findings.json','reading-boundary.md','identity.json','input-locks.json','qa.json','source-window-evidence.json','review_reader.py','sem_items.py','payload_read.py','dedup_payload.py','attachment_reader.py','source_window.py','build_final.py','verify_artifacts.py','freeze_outputs.py','lossless-review.jsonl','text-dictionary.json','flat-review.txt','a-notes.tsv','notes-052-136.txt','notes-137-236.txt','notes-237-315.txt','access-log.jsonl']
rows=[]
for name in names:
    b=(job/name).read_bytes();rows.append({'path':name,'sha256':hashlib.sha256(b).hexdigest().upper(),'bytes':len(b)})
x={'task_id':a['adjudicator_task_id'],'status':'frozen-final-independent-adjudication-rework-required','frozen_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'batch_id':a['batch_id'],'producer_output_sha256':a['producer_output_sha256'],'review_output_sha256':a['review_output_sha256'],'subject_sha256':a['subject_sha256'],'disposition':'rework-required','disposition_counts':a['disposition_counts'],'path_base':'this job directory','primary_standard_artifact':'adjudication.json','files':rows,'author_confirmation':'I, the actual task identified by this job thread.started, make and freeze the final literary dispositions in adjudication.md/json and the complete item opinions. The exact E17D/9D1B attempt is closed for three specific reworks.','limits':'No registry receipt, formal package/M3 acceptance, installation or future-byte signature. Frozen process drafts and reader scripts support traceability and are not alternate adjudications. Host-maintained files are excluded. The lock cannot hash itself.'}
with lock.open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'frozen_files':len(rows),'adjudication_sha256':rows[0]['sha256'],'output_lock_sha256':hashlib.sha256(lock.read_bytes()).hexdigest().upper(),'disposition':'rework-required','counts':a['disposition_counts']},ensure_ascii=False))
