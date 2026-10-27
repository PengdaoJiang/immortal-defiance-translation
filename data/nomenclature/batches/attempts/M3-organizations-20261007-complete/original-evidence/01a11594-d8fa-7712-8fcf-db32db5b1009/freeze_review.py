"""One-shot lock of this completed C only. Does not create a formal receipt."""
import ast, csv, hashlib, json
from datetime import datetime
from pathlib import Path

J = Path(__file__).resolve().parent
P = Path('./build/cli-construction/m3-resume-natural-producers-20261007-ay/job-01')
task = '01a11594-d8fa-7712-8fcf-db32db5b1009'
target = J/'handoff-locks.json'
assert not target.exists(), 'Already frozen; do not overwrite.'
assert target.resolve().parent == J
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest().upper()

identity = json.loads((J/'stdout.jsonl').open(encoding='utf-8').readline())
assert identity == {'type':'thread.started','thread_id':task}
v = json.loads((J/'input-verification.json').read_text(encoding='utf-8'))
locked_inputs = {}
for r in v['results']:
    path = (P/r['path']).resolve()
    actual = sha(path)
    assert actual == r['expected'], str(path)
    locked_inputs[str(path)] = {'path':path.as_posix(), 'sha256':actual, 'bytes':path.stat().st_size}

qa = json.loads((J/'mechanical-qa.json').read_text(encoding='utf-8'))
assert qa['counter_task_id'] == task
assert qa['211_choices_equal_211_C_items'] and qa['forms_count'] == 15
assert qa['C_saved_unique_paragraphs'] == 203
assert qa['P_use_map_unique_anchors'] == 13678 and qa['P_candidate_token_rows'] == 31610
with (J/'item-opinions.tsv').open(encoding='utf-8',newline='') as f:
    opinions = list(csv.DictReader(f,delimiter='\t'))
assert len(opinions) == 211
assert {r['counter_task_id'] for r in opinions} == {task}
group_body = (J/'group-opinions.md').read_text(encoding='utf-8')
assert all('id="'+r['C_group_ref'].split('#')[1]+'"' in group_body for r in opinions)

artifact_names = [
    'counter-review.md','group-opinions.md','item-opinions.tsv','source-checks.md',
    'source-context.txt','input-verification.json','mechanical-qa.json',
    'read_review.py','review_index.py','freeze_review.py','handoff.md',
]
for name in artifact_names:
    assert (J/name).is_file() and (J/name).resolve().parent == J
    if name.endswith('.py'): ast.parse((J/name).read_text(encoding='utf-8'))

manifest = {
    'task_id': task,
    'role': 'independent-bilingual-counter-reviewer',
    'identity_evidence': {'source':'this job stdout.jsonl first thread.started', 'event':identity},
    'review_context':'isolated-context; locked artifacts visible, producer conversation reasoning not inherited',
    'status':'frozen-completed-counter-review-not-adjudicated',
    'frozen_at':datetime.now().astimezone().isoformat(timespec='seconds'),
    'producer_task_id':'01a1154b-0619-7b21-9068-17975ec2f440',
    'inherited_producer_task_id':'01a1146c-1b1a-7370-b96d-711e435754fe',
    'producer_directory':P.as_posix(),
    'judgment':'targeted-rework; four units affecting five item IDs; retain remaining judgments with their stated conditions',
    'rework_items':qa['targeted_rework_items'],
    'reviewed_item_count':211,
    'reviewed_form_count':15,
    'new_C_continuous_paragraph_reading':203,
    'inherited_P_unique_reading_anchors':13678,
    'inherited_reading_tasks':qa['P_reading_attribution'],
    'reviewed_inputs':list(locked_inputs.values()),
    'artifacts':[{'path':name,'sha256':sha(J/name),'bytes':(J/name).stat().st_size} for name in artifact_names],
    'limits':[
        'No adjudication or accepted status, no future subject or receipt approval.',
        'No source, fixed P, formal forms/identity, M1/M2 or root changes.',
        'All P literary naming/use judgments reviewed; no claim of new C rereading all 13678 source anchors.',
        'Counts, hash and anchor checks do not replace literary judgment.',
        'Interfaces outside the 211 items and existing unresolved boundaries remain limited.',
        'The lock manifest does not hash itself; its outer digest is emitted on creation.',
    ],
}
with target.open('x',encoding='utf-8',newline='\n') as f:
    f.write(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
# This final read-only check is part of freezing, not an edit after submission.
saved = json.loads(target.read_text(encoding='utf-8'))
assert all(sha(J/a['path']) == a['sha256'] for a in saved['artifacts'])
print(json.dumps({'status':saved['status'],'handoff_lock_sha256':sha(target),
                  'counter_review_sha256':sha(J/'counter-review.md'),
                  'input_files':len(locked_inputs),'artifacts':len(artifact_names)},ensure_ascii=False))
