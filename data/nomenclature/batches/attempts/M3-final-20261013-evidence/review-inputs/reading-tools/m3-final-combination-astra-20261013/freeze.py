"""Final immutable job handoff. Invoking it twice is forbidden."""
import json,hashlib,subprocess,sys
from datetime import datetime,timezone
from pathlib import Path
JOB=Path(__file__).resolve().parent
ROOT=Path('.')
assert not (JOB/'handoff-locks.json').exists(),'Already frozen'
subprocess.run([sys.executable,'-B',str(JOB/'verify.py'),'--save'],check=True,cwd=JOB)
def entry(p):return {'path':p.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest().upper(),'bytes':p.stat().st_size}
names=['producer.md','precise-delta.json','title-inventory.json','heading-heads.json','nie-use-bindings.json','dasi-use-bindings.json','sources.md','reading-scope.md','source-read-log.json','input-locks.json','verification.json','read-events.jsonl','inspect_inputs.py','build_payload.py','verify.py','freeze.py']
assert all((JOB/n).is_file() for n in names)
identity=json.loads((JOB/'stdout.jsonl').open(encoding='utf-8-sig').readline())
report=json.loads((JOB/'verification.json').read_text(encoding='utf-8'))
assert report['counts']['failed']==0
handoff={
 'producer_task_id':identity['thread_id'],'identity_source':'own host stdout.jsonl first thread.started; no owner or inherited environment identity',
 'identity_event':identity,'role':'producer','stage':'M3','context_policy':'full-context',
 'status':'frozen local literary P; awaiting distinct independent bilingual C and qualified A; not accepted',
 'frozen_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),
 'scope':['C01 天尊、大天尊、跃天尊 actual heads, persons/Wang Lin/0080/0079 exact interfaces','C02 黄龙 86/554/1498 exact English priority; no Chinese identity change','C03 大司3034/云落3035/FORM505','C04 FORM38/84/275 complete expressions'],
 'current_binding':json.loads((JOB/'precise-delta.json').read_text(encoding='utf-8'))['source_binding'],
 'input_manifest':entry(JOB/'input-locks.json'),
 'outputs':[entry(JOB/n) for n in names],
 'direct_C':{'task_id':'01a115c3-0f74-7f70-af99-79e0ecbfbb49','handoff_sha256':'0A772BDF00AA076B5FD4E93ADAA07DD293342FF1FAC4C223C9CC575891C5D818','relation':'input review, not review of this new P'},
 'inherited_direct_P':{'task_id':'01a1154b-065c-7313-91c7-d8c2073b81ee','original_handoff_exists':False,'rule':'AY signed existing full draft inherited through direct C byte locks; no backfilled original handoff or lifecycle change'},
 'limited_qa':report['counts'],
 'formal_subject':'not allocated or certified; these are actual local artifact byte locks only',
 'authority_limit':'No formal receipts, root/source/input edits, helpers, M4/TP5, pilot, translation, publication or push. No C/A signature. Frozen outputs must not be edited.',
 'next':'Main task may dispatch this exact locked P to another real independent bilingual C, then qualified third real A. No user production or review action is required.'
}
(JOB/'handoff-locks.json').write_text(json.dumps(handoff,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'handoff':entry(JOB/'handoff-locks.json'),'producer_task_id':identity['thread_id'],'counts':report['counts']},ensure_ascii=False))
