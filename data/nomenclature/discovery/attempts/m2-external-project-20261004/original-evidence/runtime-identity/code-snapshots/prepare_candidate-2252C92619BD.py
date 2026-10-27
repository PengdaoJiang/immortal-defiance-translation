"""Capture the declared baseline and read-only runtime witnesses inside this job."""
import hashlib
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()
def ref(path):
    return dict(path=path.relative_to(ROOT).as_posix(), sha256=digest(path))
def write(name, value):
    (JOB/name).write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

baseline = ROOT/'scripts/novel_pipeline.py'
assert digest(baseline) == 'AF88D8CD837121343A778F44CE8BDB56441D74707E378C3E7BC33DAF6C14067E'
target = JOB/'candidate/scripts/novel_pipeline.py'
assert not target.exists()
target.parent.mkdir(parents=True)
target.write_bytes(baseline.read_bytes())
(JOB/'baseline.pipeline.py').write_bytes(baseline.read_bytes())
tests = ['external_route', 'bounded_review', 'external_foundation', 'tp_anchor_compatibility',
         'inherited_chain', 'inherited_counter', 'new_id_inheritance']
write('baseline-locks.json', {f'tests/test_m2_{name}.py':digest(ROOT/f'tests/test_m2_{name}.py') for name in tests})
prior = ROOT/'build/cli-construction/resume-m2-new-id-inheritance-20261004-d/job-01'
locks = [ref(ROOT/'AGENTS.md'), ref(baseline), ref(ROOT/'data/governance/schema.md'),
         ref(ROOT/'data/governance/incidents/m2-new-id-inheritance-20261004.adjudication.md')]
for name, sha in [('counter-review.md','09B6FD63E07733382FFD12690259471041375CC7DB707D967040743A438B61E6'),
                  ('handoff.md','D4F3888723D1041BF7152AE68D68B4E9BC3F8498602E06FEB002BA17B5CEAA79')]:
    assert digest(prior/name) == sha
    locks.append(ref(prior/name))
for name in ('real-three-social-nearmoon.fixture.json','real-eighteen-seven-first.fixture.json'):
    locks.append(ref(prior/name))
    fixture=json.loads((prior/name).read_text(encoding='utf-8'))
    for role in ('producer','counter_review','adjudication'):
        old=fixture['group']['inherited_chain'][role]['artifact']
        assert digest(ROOT/old['path']) == old['sha256']
        locks.append(old)

runs = [
 ('three-social','resume-astra-20261003-a','r1-20261003-three-social-idioms.adjudication.md', '01a1012c-710c-72e2-8fe3-efebbfe8ef65'),
 ('seven','resume-m2-seven-new-idioms-adjudication-20261003-a','r1-20261003-seven-new-idioms.adjudication.md','01a1026b-4562-7352-ada4-fdc7ab67ba9c'),
 ('eleven','resume-m2-eleven-found-adjudication-20261004-a','r1-20261003-eleven-found-cultural-inputs.adjudication.md','01a10280-d839-70d2-bf1e-8dddb3b4b5b0'),
 ('tp','resume-m2-tp-screening-adjudication-20261004-a','r1-20261004-tp-external-screening.adjudication.md','01a102ca-35cb-7e82-af80-d7f31fb58ae7'),
]
witnesses=[]
for name,run,archive,task in runs:
    job=ROOT/'build/cli-construction'/run/'job-01'
    q=json.loads((job/'request.json').read_text(encoding='utf-8'))
    events=[json.loads(line) for line in (job/'stdout.jsonl').read_text(encoding='utf-8').splitlines()]
    assert q['status']=='completed' and q['exit_code']==0
    assert q['task_id']==events[0]['thread_id']==task and events[0]['type']=='thread.started'
    artifact=job/'adjudication.md'; archived=ROOT/'data/nomenclature/discovery'/archive
    assert artifact.read_bytes()==archived.read_bytes()
    assert digest(job/'result.md')==q['result_sha256'].upper()
    evidence={key:ref(job/file) for key,file in [('request','request.json'),('stdout','stdout.jsonl'),('result','result.md'),('artifact','adjudication.md')]}
    witnesses.append(dict(name=name,task_id=task,artifact=ref(archived),runtime_evidence=evidence,
                          hash_events=[e['item']['id'] for e in events if e.get('type')=='item.completed' and digest(artifact) in e.get('item',{}).get('aggregated_output','').upper()]))
    locks.extend(evidence.values()); locks.append(ref(archived))
write('runtime-witnesses.json', witnesses)
write('input-locks.json', list({x['path']:x for x in locks}.values()))
print('Captured AF88 baseline, seven unchanged test modules, four verified actual runtime/archived-output witnesses.')
