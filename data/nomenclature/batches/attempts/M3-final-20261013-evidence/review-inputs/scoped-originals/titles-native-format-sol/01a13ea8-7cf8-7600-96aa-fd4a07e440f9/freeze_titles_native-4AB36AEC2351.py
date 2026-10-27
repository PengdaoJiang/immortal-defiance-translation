"""Freeze this job's narrow format compatibility, without registry writes."""
import sys
sys.dont_write_bytecode = True
import difflib, json
from pathlib import Path
import prepare_titles_format as a

JOB,ROOT=a.JOB,a.ROOT
SOURCE=ROOT/'build/cli-construction/m3-places-reading-titles-format-sol-20261015/job-01'
OUTPUT=JOB/'titles-native-output-locks.json'
def ref(path):
    path=Path(path)
    raw=path.read_bytes()
    return {'path':path.relative_to(ROOT).as_posix(),'sha256':a.digest(raw),'bytes':len(raw)}
def verify(records):
    for f in records:
        assert ref(ROOT/f['path'])==f, f['path']

if OUTPUT.exists():
    verify(json.loads((JOB/'titles-native-input-locks.json').read_bytes())['files'])
    verify(json.loads(OUTPUT.read_bytes())['files'])
    print('Native-format frozen locks verified; zero writes.')
    raise SystemExit

# Reuse completed bounded checks rather than produce or read actual C material.
qa=json.loads((JOB/'titles-native-format-checks.json').read_bytes())
assert len(qa['checks'])==24 and qa['original_checks_reused']==8
assert qa['fixture_only'] and qa['no_real_C_draft_read_or_output']
assert not qa['native_identity_existence_proven']
paths={}
for name in ['titles-input-locks.json','titles-output-locks.json']:
    lock=json.loads((SOURCE/name).read_bytes())
    verify(lock['files'])
    for f in lock['files']:
        paths[f['path']]=ROOT/f['path']
    paths[(SOURCE/name).relative_to(ROOT).as_posix()]=SOURCE/name
paths[(JOB/'prompt.txt').relative_to(ROOT).as_posix()]=JOB/'prompt.txt'

event=json.loads((JOB/'stdout.jsonl').open('rb').readline())
assert event['type']=='thread.started'
request=json.loads((JOB/'request.json').read_bytes())
assert request['requested_model']=='gpt-6.1-sol' and request['requested_effort']=='xhigh'
p,_=a.checked_producer(ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.final-20261013.producer.json')
assert event['thread_id'] not in {p['producer_task_id'],a.NATIVE_C_TASK_ID}
inputs={
    'mechanical_task_id':event['thread_id'],'thread_started':event,
    'requested_model':request['requested_model'],'requested_effort':request['requested_effort'],
    'identity_limit':'Own host thread.started only; not owner or inherited environment. Launch settings are not an independent backend model report.',
    'native_identity_source':{
        'canonical_task_name':a.NATIVE_C_TASK_ID,
        'source':'This job host prompt reports the main task actual public collaboration.spawn_agent return.',
        'source_is_original_spawn_return':False,'existence_verified_by_this_job':False,
        'required':'Main verifies public spawn and actual native delivery; native C confirms exact final bytes.'},
    'files':[ref(paths[k]) for k in sorted(paths)]}
(JOB/'titles-native-input-locks.json').write_bytes(a.encode(inputs))
old=(SOURCE/'prepare_titles_format.py').read_text(encoding='utf8')
new=(JOB/'prepare_titles_format.py').read_text(encoding='utf8')
diff=''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),
    fromfile=(SOURCE/'prepare_titles_format.py').relative_to(ROOT).as_posix(),
    tofile=(JOB/'prepare_titles_format.py').relative_to(ROOT).as_posix()))
assert diff
(JOB/'titles-native-compatibility.diff').write_text(diff,encoding='utf8',newline='\n')
own=['prepare_titles_format.py','check_titles_native_format.py','freeze_titles_native.py',
     'titles-native-compatibility.diff','titles-native-format-checks.json',
     'titles-native-handoff.md','titles-native-input-locks.json']
own += [x.relative_to(JOB).as_posix() for x in (JOB/'UNACCEPTED-titles-fixtures').rglob('*') if x.is_file()]
outputs={'mechanical_task_id':event['thread_id'],
    'status':'frozen narrow native identity format compatibility; no literary decision, signature, receipt or acceptance',
    'files':[ref(JOB/name) for name in sorted(own)]}
OUTPUT.write_bytes(a.encode(outputs))
print(json.dumps({'input_files':len(inputs['files']),'output_files':len(outputs['files']),
    'output_lock_sha256':a.digest(OUTPUT.read_bytes()),'registry_written':False},indent=2))
