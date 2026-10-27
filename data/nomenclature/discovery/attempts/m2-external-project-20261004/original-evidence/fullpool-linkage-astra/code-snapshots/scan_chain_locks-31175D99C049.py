"""Exact-byte dependency lookup, independent of adjudication filename spelling."""
import hashlib
import json
from pathlib import Path
import subprocess
from inspect_dependencies import ROOT

job = Path(__file__).parent
audit = json.loads((job/'dependency-audit.json').read_text(encoding='utf-8'))
batches = audit['batches']
cmd = ['rg','-l','-F','--glob','*.json','--glob','*.md','--glob','!request.json','--glob','!prompt.txt','--glob','!dependency-audit.json','--glob','!validation.json']
for b in batches: cmd += ['-e',b['counter_sha256']]
r = subprocess.run(cmd+['data','docs','build'],cwd=ROOT,capture_output=True,encoding='utf-8')
assert r.returncode in (0,1)
matches=[]
for relative in r.stdout.splitlines():
    path=ROOT/relative
    if path.is_relative_to(job):continue
    text=path.read_text(encoding='utf-8-sig')
    try: doc=json.loads(text)
    except ValueError: doc={}
    if not isinstance(doc,dict):doc={}
    matches.append(dict(path=path.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest().upper(),
                        batches=[b['batch_id'] for b in batches if b['counter_sha256'] in text],
                        header={k:doc[k] for k in ('schema_version','stage','dossier_type','batch_id','scope_id','review_output_sha256','subject_sha256','disposition') if k in doc},
                        matching_A_subjects=[b['batch_id'] for b in batches if doc.get('review_output_sha256')==b['counter_sha256'] and doc.get('subject_sha256')==b['subject_sha256']]))
print(json.dumps(dict(method='Exact 58 current C SHA tokens in all json/md under data/docs/build, irrespective of filename; excludes request/prompt and validation caches; no research text emitted.',matches=matches),ensure_ascii=False,separators=(',',':')))
