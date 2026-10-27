"""Hash and freeze this C delivery; creates no governed receipt or subject."""
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
PJOB = ROOT / 'build/cli-construction/m3-retired-entities-consumption-rework-20261007-z/job-01'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def main():
    output = JOB / 'handoff-locks.json'
    assert not output.exists(), 'Frozen C artifacts may not be overwritten'
    with (JOB / 'stdout.jsonl').open(encoding='utf-8') as stream:
        event = json.loads(stream.readline())
    assert event == {'type': 'thread.started', 'thread_id': '01a11482-2edd-7f22-9df7-ab70d41e2adc'}
    with (PJOB / 'stdout.jsonl').open(encoding='utf-8') as stream:
        producer_event = json.loads(stream.readline())
    assert producer_event == {'type': 'thread.started', 'thread_id': '01a11475-9607-7723-ad6c-1cd667499603'}
    assert sha(PJOB / 'handoff-locks.json') == 'FF790364997AF0614499AF969B385AB3C509E5BE80B54084BA29AB436873C254'
    p_lock = json.loads((PJOB / 'handoff-locks.json').read_text(encoding='utf-8'))
    assert (len(p_lock['inputs']), len(p_lock['outputs'])) == (60, 6)
    expected = {r['path']: r['sha256'] for r in p_lock['inputs'] + p_lock['outputs']}
    runtime = json.loads((JOB / 'runtime-read-locks.json').read_text(encoding='utf-8'))
    assert len(runtime) == 2956
    for row in runtime:
        if row['path'] in expected:
            assert expected[row['path']] == row['sha256']
        expected[row['path']] = row['sha256']
    for relative in (
        'AGENTS.md',
        'data/cli-construction/m3-retired-entities-consumption-rework-20261007.txt',
        'data/governance/schema.md',
        (PJOB / 'handoff-locks.json').relative_to(ROOT).as_posix(),
        (PJOB / 'stdout.jsonl').relative_to(ROOT).as_posix(),
        (JOB / 'prompt.txt').relative_to(ROOT).as_posix(),
    ):
        actual = sha(ROOT / relative)
        if relative in expected:
            assert expected[relative] == actual
        expected[relative] = actual
    inputs = []
    for relative, digest in sorted(expected.items()):
        assert sha(ROOT / relative) == digest, f'Input drift: {relative}'
        inputs.append({'path': relative, 'sha256': digest})
    summary = json.loads((JOB / 'verification-summary.json').read_text(encoding='utf-8'))
    assert summary['final_required_assertions_passed'] and summary['candidate_strict_termbase_valid']
    assert not summary['full_nomenclature_or_M3_QA'] and not summary['formal_acceptance_created']
    for filename in ('verify-review.py', 'freeze-review.py'):
        ast.parse((JOB / filename).read_text(encoding='utf-8'))
    review = (JOB / 'counter-review.md').read_text(encoding='utf-8')
    assert '未交审草稿' not in review and '本份限定审查已无未读待办' in review
    assert event['thread_id'] in review and producer_event['thread_id'] in review
    assert 'subject_sha256:' not in review
    excluded = {'prompt.txt', 'request.json', 'request.json.tmp', 'prompt.txt.tmp',
                'stdout.jsonl', 'stderr.log', 'result.md', 'handoff-locks.json'}
    outputs = []
    for path in sorted(JOB.rglob('*')):
        if not path.is_file() or path.name in excluded:
            continue
        outputs.append({'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path)})
    manifest = {
        'counter_reviewer_task_id': event['thread_id'],
        'counter_reviewer_task_id_source': {
            'path': (JOB / 'stdout.jsonl').relative_to(ROOT).as_posix(),
            'event_index': 0, 'event': 'thread.started', 'field': 'thread_id',
            'immutable_excerpt': (JOB / 'identity-evidence.json').relative_to(ROOT).as_posix(),
        },
        'reviewed_producer_task_id': producer_event['thread_id'],
        'reviewed_producer_handoff': {'path': (PJOB / 'handoff-locks.json').relative_to(ROOT).as_posix(),
                                    'sha256': sha(PJOB / 'handoff-locks.json')},
        'delivery_state': 'completed-frozen-counter-review',
        'opinion': 'supports-the-exact-bounded-reworked-payload; no P code/table rework requested',
        'scope_note': 'Five inherited entity rows, three ENPR lifecycle rows, and the exact candidate patch. Runtime dependency hash checks do not mean literary rereading. No formal receipt, governed subject, acceptance, installation or full-M3 QA.',
        'inputs': inputs,
        'outputs': outputs,
    }
    output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    # Last operation on delivery content: no changes after the manifest exists.
    print(json.dumps({'task_id': event['thread_id'], 'inputs': len(inputs), 'outputs': len(outputs),
                      'counter_review_sha256': sha(JOB / 'counter-review.md'),
                      'handoff_sha256': sha(output), 'state': 'frozen'}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
