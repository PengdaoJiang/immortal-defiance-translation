"""Bounded format checks. Every generated review is an UNACCEPTED FIXTURE."""
import sys
sys.dont_write_bytecode = True
import contextlib, io, json, shutil
from pathlib import Path
from types import SimpleNamespace
import prepare_titles_format as adapter

JOB, ROOT = adapter.JOB, adapter.ROOT
if (JOB/'titles-output-locks.json').exists():
    for f in json.loads((JOB/'titles-output-locks.json').read_bytes())['files']:
        assert adapter.digest((ROOT/f['path']).read_bytes()) == f['sha256']
    print('Frozen TITLES output locks verified; zero writes.')
    raise SystemExit
FIX = JOB/'titles-fixtures'
assert not (JOB/'titles-output-locks.json').exists()
FIX.mkdir(exist_ok=True)
positive=(FIX/'positive').resolve()
if positive.exists():
    assert positive.is_relative_to(JOB) and positive.parent == FIX.resolve()
    shutil.rmtree(positive)
pp = ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.final-20261013.producer.json'
p,old = adapter.checked_producer(pp)
event = {'type':'thread.started','thread_id':'FIXTURE-NOT-A-REAL-C'}
(FIX/'fixture-event.jsonl').write_text(json.dumps(event)+'\n','utf8')
r = json.loads((adapter.SOURCE_JOB/'counter-review.predecessor.json').read_bytes())
r.update(counter_reviewer_task_id=event['thread_id'], producer_output_sha256=adapter.SIGNED_P_SHA,
         recommendation='unresolved', status='UNACCEPTED FORMAT FIXTURE; NO LITERARY DECISIONS',
         report='FORMAT FIXTURE ONLY; no review, real C identity or signature.')
for x in r['item_reviews']:
    x['recommendation']='unresolved'
    x['reason']='FORMAT FIXTURE ONLY; not a literary opinion.'
args=SimpleNamespace(out_dir='titles-fixtures/positive',signed_producer=str(pp),
    c_log=str(FIX/'fixture-event.jsonl'),format_existing_review=str(FIX/'fixture-input.json'))
def run():
    (FIX/'fixture-input.json').write_bytes(adapter.encode(r))
    with contextlib.redirect_stdout(io.StringIO()): adapter.format_review(args)
run()
got=json.loads((FIX/'positive/counter-review.candidate.json').read_bytes())
assert got['producer_output_sha256']==adapter.SIGNED_P_SHA
assert len(got['item_reviews'])==343 and got['counter_reviewer_task_id']==event['thread_id']
assert got['inherited_A_common_text_exact']==r['inherited_A_common_text_exact']
checks=['exact signed P, all 19 unchanged attachments and exact twentieth confirmation',
        '343 explicit FIXTURE unresolved values preserved; inherited fields unchanged']
def rejected(label, action):
    try: action()
    except (AssertionError, ValueError): checks.append(label); return
    raise AssertionError('unexpected acceptance: '+label)
rejected('existing/frozen output refused',lambda:adapter.format_target(args.out_dir))
rejected('output outside both allowed roots refused',lambda:adapter.format_target(str(ROOT/'build/unauthorized-titles-output')))
rejected('old unsigned P refused',lambda:adapter.checked_producer(ROOT/adapter.PRODUCER))
external=ROOT/'build/native-construction/m3-titles-final-counter-20261015/compatibility-path-check-no-write'
assert adapter.format_target(str(external))==external.resolve() and not external.exists()
checks.append('authorized C immediate new child resolves; NO external file/directory written')
args.out_dir='titles-fixtures/rejected-subject'
r['item_reviews'][0]['item_subject_sha256']='0'*64
rejected('item subject mismatch refused',run)
r['item_reviews'][0]['item_subject_sha256']=p['item_records'][0]['item_subject_sha256']
r['item_reviews'][0]['inherited_A_row_exact']={'fixture_tamper':True}
rejected('changed inherited A refused',run)
assert not (FIX/'rejected-subject').exists()
# Restore exact successful fixture input for reproducibility; rejected inputs
# never become an output or a review.
r=got
(FIX/'fixture-input.json').write_bytes(adapter.encode(r))
qa={'fixture_only':True,'checks':checks,'no_real_C_read_or_output':True}
(JOB/'titles-format-checks.json').write_bytes(adapter.encode(qa))
print(json.dumps(qa,ensure_ascii=False,indent=2))
