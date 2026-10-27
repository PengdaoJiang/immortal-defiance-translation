"""One-time freeze after successful QA; all writes confined to this job."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import subprocess
import sys

JOB=Path(__file__).resolve().parent
ROOT=Path('.')
assert not (JOB/'handoff-locks.json').exists(), 'Already frozen'
subprocess.run([sys.executable,'-B',str(JOB/'verify-package.py')],check=True,cwd=JOB)
report=json.loads((JOB/'verification.json').read_text(encoding='utf-8'))
assert report['status']=='passed' and report['accepted'] is False
host={'prompt.txt','prompt.txt.tmp','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}
names={'assemble-package.py','verify-package.py','freeze-package.py','identity-evidence.json','input-locks.json','direct-evidence.jsonl','direct-evidence.md','nomenclature-successors.proposed.json','decisions.authored.json','exact-diff.json','exact-diff.md','reading-scope.json','production-subject.json','production.md','handoff.md','verification.json'}
assert {p.name for p in JOB.iterdir() if p.name not in host}==names
outputs=[]
for name in sorted(names):
    p=JOB/name;b=p.read_bytes();outputs.append({'path':p.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(b).hexdigest().upper(),'bytes':len(b)})
lock={'producer_task_id':report['producer_task_id'],'role':'producer','stage':'M3','scope_id':'NOM-002314','status':'frozen','accepted':False,'frozen_at':datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00','Z'),'outputs':outputs,'excluded_host_files':sorted(host),'limits':'只交中文局部P；需另一真实独立C及适格A审本次锁定字节。无正式claim／收据占号、无源修或正式表安装。旧输入不改，未来字节不预接受；不锁自身哈希。'}
p=JOB/'handoff-locks.json';p.write_text(json.dumps(lock,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps({'status':'frozen','outputs':len(outputs),'handoff_sha256':hashlib.sha256(p.read_bytes()).hexdigest().upper(),'accepted':False}))
