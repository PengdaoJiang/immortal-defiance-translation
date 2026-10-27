"""Create the local C handoff once, after all reviewed outputs exist.

No upstream writes, receipt generation or future-subject binding.
"""
import datetime
import hashlib
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
FILES = ['review.md', 'delta-review.json', 'n2-review.md', 'handoff.md',
         'input-locks.json', 'reading-scope.json', 'additional-source-rereads.jsonl',
         'navigation-contact.json', 'qa-report.json', 'review_evidence.py', 'freeze_handoff.py']


def lock(path):
    p = ROOT / path
    b = p.read_bytes()
    return {'path': path, 'sha256': hashlib.sha256(b).hexdigest().upper(), 'bytes': len(b)}


def local_lock(name):
    return lock((JOB / name).relative_to(ROOT).as_posix())


def main():
    target = JOB / 'handoff-locks.json'
    assert not target.exists(), 'Already frozen: stop; never replace handoff bytes.'
    inputs = json.loads((JOB / 'input-locks.json').read_text(encoding='utf-8'))
    qa = json.loads((JOB / 'qa-report.json').read_text(encoding='utf-8'))
    delta = json.loads((JOB / 'delta-review.json').read_text(encoding='utf-8'))
    reading = json.loads((JOB / 'reading-scope.json').read_text(encoding='utf-8'))
    event = json.loads((JOB / 'stdout.jsonl').open(encoding='utf-8-sig').readline())
    assert event == {'type': 'thread.started', 'thread_id': '01a115fc-be4a-7ef2-93bf-b3e1610ebc4f'}
    for doc in [inputs, qa, delta, reading]:
        assert doc['task_id'] == event['thread_id']
    assert qa['status'] == 'passed-finite-mechanical-checks-not-literary-acceptance'
    assert delta['required_revisions'] == []
    assert len(delta['operations']) == 3
    assert all(x['recommendation'] == 'retain-as-submitted' for x in delta['operations'])
    for rec in inputs['inputs']:
        assert lock(rec['path']) == rec, rec['path']
    outputs = [local_lock(x) for x in FILES]
    assert all(x['bytes'] > 0 for x in outputs)
    review = (JOB / 'review.md').read_text(encoding='utf-8')
    assert event['thread_id'] in review
    assert not any(line.startswith('subject_sha256:') for line in review.splitlines())
    result = {
        'status': 'frozen-local-counter-review-not-accepted',
        'task_id': event['thread_id'], 'role': 'counter-reviewer', 'stage': 'M3',
        'context_policy': 'isolated-context',
        'identity_evidence': {'source': 'This job stdout.jsonl first thread.started; host maintained, no whole-file lock.',
                              'observed_event': event},
        'frozen_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'producer_task_id': inputs['producer_task_id'],
        'producer_handoff_lock': inputs['reviewed_producer_handoff'],
        'producer_readable_reasoning': inputs['reviewed_readable_producer'],
        'producer_exact_delta': inputs['reviewed_exact_delta'],
        'input_manifest': local_lock('input-locks.json'),
        'readable_counter_review': local_lock('review.md'),
        'per_operation_review': local_lock('delta-review.json'),
        'scope': ['NOM-001107', 'NOM-002309'],
        'operations_reviewed': ['R1-backlink', 'R1-final-row', 'R2-final-row'],
        'recommendation': 'retain-the-three-submitted-operations-for-independent-adjudication',
        'required_revisions': [],
        'source_reading': {'c_continuous_windows': 15, 'c_unique_paragraphs': 213,
                           'reread_from_producer_locked_evidence': 186, 'c_additional_paragraphs': 27,
                           'producer_reading_ownership_preserved': True,
                           'full_316_object_review_performed': False},
        'chinese_projection_sha256': inputs['chinese_projection_sha256'],
        'outputs': outputs,
        'consumption': 'Read review.md with locked BX revision.md and local-delta.json. Three old/new operations only. W first ten batches plus effective AY remain the inherited package; W superseded batch 11 stays superseded.',
        'unresolved_outside_scope': ['U1 元神 root selection and cross-package synchronization',
                                     'complete artifact package adjudication and formal installation', 'M3 acceptance'],
        'limits': ['C recommendation only; a distinct eligible real A must explicitly adjudicate.',
                   'Byte checks do not certify literary acceptance or rereading every dependency.',
                   'No upstream manuscripts, source, formal tables or receipts written.',
                   'No uninstalled Chinese correction treated as installed.',
                   'No future subject or formal receipt bytes signed.', 'Freeze is the final local mutation.'],
        'formal_subject_or_receipt': False, 'm3_accepted': False,
    }
    with target.open('x', encoding='utf-8', newline='\n') as f:
        f.write(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    # Only read the bytes just committed, report them, and stop.
    print(json.dumps({'status': result['status'], 'task_id': event['thread_id'],
                      'handoff': local_lock('handoff-locks.json'), 'outputs_locked': len(outputs),
                      'review': local_lock('review.md')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
