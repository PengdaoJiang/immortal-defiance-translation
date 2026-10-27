"""Last operation: verify then freeze actual local outputs. Never writes upstream."""
import sys
sys.dont_write_bytecode=True
import json
from datetime import datetime, timezone
from inspect_scope import ROOT, JOB, AY, BM, BX, TASK, sha
from verify import check_all

assert not (JOB/'handoff-locks.json').exists(), 'Already frozen'
report=check_all()
assert report['counts']['failed']==0,report['counts']
saved=json.loads((JOB/'verification.json').read_text(encoding='utf-8'))
assert saved==report,'Run verify.py after final draft changes before freeze'
names=['identity-evidence.json','input-locks.json','producer.md','sources.md','reading-scope.md',
       'precise-delta.json','carrier-inventory.json','use-bindings.json','coverage.json',
       'source-context.json','source-context-supplement.json','bare-name-read-paragraphs.json',
       'verification.json','handoff.md','inspect_scope.py','build_payload.py','verify.py','freeze.py']
artifacts=[{'path':n,'sha256':sha(JOB/n),'bytes':(JOB/n).stat().st_size} for n in names]
identity=json.loads((JOB/'identity-evidence.json').read_text(encoding='utf-8'))
lock={'producer_task_id':TASK,'identity_source':identity,'role':'producer','stage':'M3',
      'status':'frozen production proposal; awaiting distinct independent bilingual C and qualified A',
      'accepted':False,'frozen_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),
      'scope':['NOM-000831 same-institution root','NOM-003034 / NOM-003035 / FORM-000505 dependent combinations',
               'limited 3166/deputy and 1214 possessive interface only; other choices inherited'],
      'direct_handoffs':[{'path':(p/'handoff-locks.json').relative_to(ROOT).as_posix(),'sha256':sha(p/'handoff-locks.json')} for p in [AY,BM,BX]],
      'fixed_versions':{'critical_sha256':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
                        'paragraphs_sha256':'4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
                        'm2_snapshot_sha256':'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
                        'chinese_projection_snapshot_binding':'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'},
      'input_manifest':{'path':'input-locks.json','sha256':sha(JOB/'input-locks.json')},
      'artifacts':artifacts,'finite_qa':report['counts'],
      'actual_delivery':'producer.md, eight exact carrier overlays, 212 disposition/use records, nine full institution-office combinations; all 54 BX operations inherited unchanged',
      'formal_subject':'not allocated or certified; hashes bind this actual local proposal only',
      'unchanged':['Chinese source and baseline','all upstream files and frozen locks','formal nomenclature/forms/identity/receipts','M1/M2 accepted states','all unrelated title/person/organization choices'],
      'not_read':'CB/job-02 pending review or any unlocked draft',
      'authority_limit':'No helper spawning, coordination service, C/A signature, accepted state, M4/TP5, pilot, full translation, publication or push.',
      'freeze_rule':'No output edits after this lock. Host-maintained files and interpreter caches are not authored deliverables and are excluded.'}
(JOB/'handoff-locks.json').write_text(json.dumps(lock,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'producer_task_id':TASK,'handoff_sha256':sha(JOB/'handoff-locks.json'),'artifacts':len(artifacts),'QA':report['counts'],'status':'frozen-not-accepted'},ensure_ascii=False))
