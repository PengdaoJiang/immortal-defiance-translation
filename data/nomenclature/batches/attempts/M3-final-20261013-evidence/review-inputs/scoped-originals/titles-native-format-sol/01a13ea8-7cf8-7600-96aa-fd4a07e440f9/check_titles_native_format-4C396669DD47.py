"""Narrow mechanical regression checks; all test material is UNACCEPTED.

The native success path captures output in memory. It never creates a native
C directory, a native CLI event, or a native review artifact on disk.
"""
import sys
sys.dont_write_bytecode = True
import ast, contextlib, io, json, shutil, subprocess
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import prepare_titles_format as adapter

JOB, ROOT = adapter.JOB, adapter.ROOT
SOURCE = ROOT/'build/cli-construction/m3-places-reading-titles-format-sol-20261015/job-01'
LOCK = JOB/'titles-native-output-locks.json'
if LOCK.exists():
    for name in ['titles-native-input-locks.json', 'titles-native-output-locks.json']:
        for f in json.loads((JOB/name).read_bytes())['files']:
            raw=(ROOT/f['path']).read_bytes()
            assert adapter.digest(raw)==f['sha256'] and len(raw)==f['bytes'], f['path']
    print('Frozen native-format input/output locks verified; zero writes.')
    raise SystemExit

FIX = (JOB/'UNACCEPTED-titles-fixtures').resolve()
assert FIX.parent==JOB.resolve() and FIX!=JOB.resolve()
if FIX.exists():
    shutil.rmtree(FIX)  # Only this job's unfrozen test material, resolved above.
FIX.mkdir()
(FIX/'README.txt').write_text(
    'UNACCEPTED MECHANICAL FIXTURES ONLY. No literary review, identity proof, '
    'signature, acceptance, or receipt. Native success output is memory-only.\n',
    encoding='utf8')
pp = ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.final-20261013.producer.json'
p,old = adapter.checked_producer(pp)
event={'type':'thread.started','thread_id':'FIXTURE-NOT-A-REAL-C'}
event_path=FIX/'UNACCEPTED-cli-event.jsonl'
event_path.write_text(json.dumps(event)+'\n',encoding='utf8')
input_path=FIX/'UNACCEPTED-input.json'
r=json.loads((adapter.SOURCE_JOB/'counter-review.predecessor.json').read_bytes())
r.update(counter_reviewer_task_id=event['thread_id'], producer_output_sha256=adapter.SIGNED_P_SHA,
         recommendation='unresolved', status='UNACCEPTED FORMAT FIXTURE; NO LITERARY DECISIONS',
         report='FORMAT FIXTURE ONLY; no review, real C identity or signature.')
for x in r['item_reviews']:
    x['recommendation']='unresolved'
    x['reason']='FORMAT FIXTURE ONLY; not a literary opinion.'
args=SimpleNamespace(out_dir=str(FIX/'positive'),signed_producer=str(pp),
    c_log=str(event_path),native_c_task_id=None,format_existing_review=str(input_path))

def run():
    input_path.write_bytes(adapter.encode(r))
    with contextlib.redirect_stdout(io.StringIO()):
        adapter.format_review(args)

checks=[]
def passed(label):
    checks.append(label)
def rejected(label, action):
    try:
        action()
    except (AssertionError, ValueError):
        passed(label)
        return
    raise AssertionError('unexpected acceptance: '+label)

# The original eight checks, with the same fixture content and real inputs.
run()
got=json.loads((FIX/'positive/counter-review.candidate.json').read_bytes())
assert got['producer_output_sha256']==adapter.SIGNED_P_SHA
passed('exact signed P, all 19 unchanged attachments and exact twentieth confirmation')
assert len(got['item_reviews'])==343 and got['counter_reviewer_task_id']==event['thread_id']
assert got['inherited_A_common_text_exact']==r['inherited_A_common_text_exact']
passed('343 explicit FIXTURE unresolved values preserved; inherited fields unchanged')
rejected('existing/frozen output refused',lambda:adapter.format_target(args.out_dir))
rejected('output outside both allowed roots refused',lambda:adapter.format_target(str(ROOT/'build/unauthorized-titles-output')))
rejected('old unsigned P refused',lambda:adapter.checked_producer(ROOT/adapter.PRODUCER))
external=adapter.C_OUTPUT_ROOT/'UNACCEPTED-FIXTURE-NEVER-WRITTEN'
assert adapter.format_target(str(external))==external.resolve() and not external.exists()
passed('authorized C immediate new child resolves; NO external file/directory written')
args.out_dir=str(FIX/'rejected-subject')
r['item_reviews'][0]['item_subject_sha256']='0'*64
rejected('item subject mismatch refused',run)
r['item_reviews'][0]['item_subject_sha256']=p['item_records'][0]['item_subject_sha256']
r['item_reviews'][0]['inherited_A_row_exact']={'fixture_tamper':True}
rejected('changed inherited A refused',run)
assert not Path(args.out_dir).exists()
r=json.loads(adapter.encode(got))

# Preserve actual CLI behavior and literary/history validation exactly.
for name in ['counter-review.candidate.json','format-qa.json']:
    assert (FIX/'positive'/name).read_bytes()==(SOURCE/'titles-fixtures/positive'/name).read_bytes()
passed('legacy CLI candidate and format QA byte-identical to frozen original fixture')
before=(SOURCE/'prepare_titles_format.py').read_text(encoding='utf8')
after=(JOB/'prepare_titles_format.py').read_text(encoding='utf8')
old_funcs={x.name:ast.dump(x,include_attributes=False) for x in ast.parse(before).body if isinstance(x,ast.FunctionDef)}
new_funcs={x.name:ast.dump(x,include_attributes=False) for x in ast.parse(after).body if isinstance(x,ast.FunctionDef)}
assert set(old_funcs)==set(new_funcs)
for name in old_funcs.keys()-{'format_review','main'}:
    assert old_funcs[name]==new_funcs[name],name
start="    assert r['producer_output_sha256']"
end="    target.mkdir(parents=True, exist_ok=False)"
assert before[before.index(start):before.index(end)]==after[after.index(start):after.index(end)]
passed('all other functions and complete literary/schema/subject/history checks unchanged')

args.out_dir=str(FIX/'rejected-identity')
args.native_c_task_id=adapter.NATIVE_C_TASK_ID
rejected('CLI/native simultaneous modes refused by function',run)
args.c_log=None
args.native_c_task_id=None
rejected('missing identity mode refused by function',run)
base=[sys.executable,'-B',str(JOB/'prepare_titles_format.py'),
      '--format-existing-review',str(input_path),'--signed-producer',str(pp),
      '--out-dir',str(FIX/'rejected-parser')]
for extra in [[],['--c-log',str(event_path),'--native-c-task-id',adapter.NATIVE_C_TASK_ID]]:
    result=subprocess.run(base+extra,capture_output=True,text=True,cwd=JOB)
    assert result.returncode==2 and (
        'required' in result.stderr or 'not allowed with argument' in result.stderr),result.stderr
passed('argparse requires exactly one CLI/native mode')

args.out_dir=str(external)
for bad in ['FIXTURE-NOT-A-REAL-NATIVE-C',p['producer_task_id']]:
    args.native_c_task_id=bad
    rejected('wrong native identity refused: '+bad,run)
args.native_c_task_id=adapter.NATIVE_C_TASK_ID
rejected('native C JSON identity mismatch refused',run)
r['counter_reviewer_task_id']=adapter.NATIVE_C_TASK_ID
args.out_dir=str(FIX/'rejected-native-local')
rejected('native mode refuses job-local output',run)
for bad_target in [adapter.C_OUTPUT_ROOT,adapter.C_OUTPUT_ROOT/'child'/'grandchild']:
    args.out_dir=str(bad_target)
    rejected('native mode refuses root or non-direct child: '+bad_target.name,run)

# No native JSON or log is saved. Real canonical name is used only as an
# allowlist string in memory; it does not claim native authorship or delivery.
args.out_dir=str(external)
input_path.write_bytes(adapter.encode(r))
captured={}
mkdir_calls=[]
def capture_mkdir(path,*pos,**kw):
    assert path.resolve()==external.resolve() and kw.get('exist_ok') is False
    mkdir_calls.append(str(path))
def capture_write(path,content):
    assert path.parent.resolve()==external.resolve()
    assert path.name in {'counter-review.candidate.json','format-qa.json'}
    assert path.name not in captured
    captured[path.name]=content
    return len(content)
with patch.object(Path,'mkdir',capture_mkdir),patch.object(Path,'write_bytes',capture_write):
    with contextlib.redirect_stdout(io.StringIO()):
        adapter.format_review(args)
assert len(mkdir_calls)==1 and len(captured)==2 and not external.exists()
native_r=json.loads(captured['counter-review.candidate.json'])
native_qa=json.loads(captured['format-qa.json'])
assert native_r['counter_reviewer_task_id']==adapter.NATIVE_C_TASK_ID
expected=json.loads(adapter.encode(got));expected['counter_reviewer_task_id']=adapter.NATIVE_C_TASK_ID
assert native_r==expected
assert native_qa['actual_C_event'] is None
assert native_qa['actual_C_identity_source']['canonical_task_name']==adapter.NATIVE_C_TASK_ID
assert native_qa['actual_C_identity_source']['existence_verified_by_formatter'] is False
assert native_qa['actual_C_identity_source']['cli_thread_started_verified'] is False
assert native_qa['registry_written'] is False
assert native_qa['literary_recommendations_added_by_formatter'] is False
passed('allowlisted native success captured only in memory; no fabricated event or existence/CLI proof')

# Same-P and same-mechanical-task CLI identities remain rejected.
r=json.loads(adapter.encode(got))
args.out_dir=str(FIX/'rejected-collision')
args.native_c_task_id=None
for task_id in [p['producer_task_id'],json.loads((JOB/'stdout.jsonl').open('rb').readline())['thread_id']]:
    collision_path=FIX/'UNACCEPTED-rejected-collision-event.jsonl'
    collision_path.write_text(json.dumps({'type':'thread.started','thread_id':task_id})+'\n',encoding='utf8')
    args.c_log=str(collision_path)
    r['counter_reviewer_task_id']=task_id
    rejected('CLI producer/mechanical identity collision refused: '+task_id,run)
args.c_log=str(event_path)
r=json.loads(adapter.encode(got))
args.out_dir=str(FIX/'rejected-recommendation')
r['item_reviews'][0]['recommendation']=None
rejected('missing explicit item recommendation refused; no automatic adoption',run)
r=json.loads(adapter.encode(got))
r['inherited_A_common_text_exact']='UNACCEPTED FIXTURE TAMPER'
rejected('changed common inherited history refused',run)

# Leave only the original fictional CLI fixture as a saved input; not a native
# identity claim. All failed candidates must remain absent.
r=got
input_path.write_bytes(adapter.encode(r))
assert sorted(x.name for x in FIX.iterdir() if x.is_dir())==['positive']
assert not external.exists()
qa={'fixture_only':True,'status':'UNACCEPTED mechanical compatibility checks',
    'checks':checks,'original_checks_reused':8,
    'no_real_C_draft_read_or_output':True,'native_success_output':'memory only; no native review artifact or log saved',
    'native_identity_existence_proven':False,
    'literary_fields_decided_or_accepted_by_test':False}
(JOB/'titles-native-format-checks.json').write_bytes(adapter.encode(qa))
print(json.dumps(qa,ensure_ascii=False,indent=2))
