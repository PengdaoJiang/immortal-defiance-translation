"""Existing bounded output-lock pattern, with a fixed TITLES-only file list."""
import sys
sys.dont_write_bytecode=True
import json, subprocess
from pathlib import Path
import prepare_titles_format as a
JOB,ROOT=a.JOB,a.ROOT
subprocess.run([sys.executable,'-B',str(JOB/'check_titles_format.py')],check=True,cwd=JOB)
if (JOB/'titles-output-locks.json').exists(): raise SystemExit
def ref(p):
    p=Path(p);b=p.read_bytes()
    return {'path':p.relative_to(ROOT).as_posix(),'sha256':a.digest(b),'bytes':len(b)}
p,old=a.checked_producer(ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.final-20261013.producer.json')
paths=[ROOT/'AGENTS.md',ROOT/'scripts/novel_pipeline.py',ROOT/a.OLD_HELPER,
       ROOT/'data/governance/schema.md',ROOT/a.PRODUCER,
       ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.final-20261013.producer.json',
       ROOT/'build/cli-construction/m3-ready-four-counters-astra-20261015/job-03/review.md']
paths += [a.SOURCE_JOB/n for n in ['prepare_local_handoff.py','counter-review.predecessor.json','handoff.md','output-locks.json']]
paths += [ROOT/x['candidate_local_path'] for x in p['attachments']]
event=json.loads((JOB/'stdout.jsonl').open('rb').readline());assert event['type']=='thread.started'
request=json.loads((JOB/'request.json').read_bytes())
assert request['requested_model']=='gpt-6.1-sol' and request['requested_effort']=='xhigh'
(JOB/'titles-input-locks.json').write_bytes(a.encode({'mechanical_task_id':event['thread_id'],'thread_started':event,
    'requested_model':request['requested_model'],'requested_effort':request['requested_effort'],
    'identity_limit':'host thread.started only; not owner or inherited environment',
    'files':[ref(x) for x in sorted(set(paths))]}))
own=['make_titles_copy.py','prepare_titles_format.py','titles-compatibility.diff','check_titles_format.py',
     'titles-format-checks.json','titles-handoff.md','freeze_titles.py','titles-input-locks.json']
own += [x.relative_to(JOB).as_posix() for x in (JOB/'titles-fixtures').rglob('*') if x.is_file()]
(JOB/'titles-output-locks.json').write_bytes(a.encode({'mechanical_task_id':event['thread_id'],
    'status':'frozen bounded mechanical TITLES compatibility; no literary decision/signature/acceptance',
    'files':[ref(JOB/n) for n in sorted(own)]}))
print('TITLES frozen: '+a.digest((JOB/'titles-output-locks.json').read_bytes()))
