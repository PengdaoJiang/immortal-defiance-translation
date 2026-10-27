"""Bounded UNACCEPTED fixtures. Never emits a successful C freeze or C identity."""
import sys
sys.dont_write_bytecode = True
import argparse
import io
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import format_review as adapter

JOB = Path(__file__).resolve().parent

def run():
    base = JOB/'UNACCEPTED-fixtures'
    assert not (JOB/'output-locks.json').exists(), 'frozen delivery: use verify_handoff.py without writes'
    base.mkdir(exist_ok=True)
    results = []
    def rejects(name, call):
        try: call()
        except AssertionError as error:
            results.append({'check': name, 'passed': True, 'rejection': str(error)})
        else: raise AssertionError('expected rejection: '+name)
    ev = {'type': 'thread.started', 'thread_id': 'UNACCEPTED-FIXTURE-C'}
    badlog = io.BytesIO((json.dumps(ev)+'\n').encode('utf8'))
    with patch.object(Path, 'cwd', return_value=JOB), patch.object(Path, 'open', return_value=badlog):
        rejects('UNACCEPTED noncanonical event cannot be real CLI C', lambda: adapter.actual_identity(SimpleNamespace(c_log=JOB/'stdout.jsonl')))
    with patch.object(Path, 'cwd', return_value=JOB):
        rejects('another job stdout cannot be used from this job', lambda: adapter.actual_identity(SimpleNamespace(c_log=adapter.FIVE/'stdout.jsonl')))
    boundary, predecessor, prohibited = adapter.frozen_config('ARTIFACTS')
    own = json.loads((JOB/'stdout.jsonl').open('rb').readline())
    rejects('actual mechanical task cannot sign as C', lambda: adapter.identity_is_distinct(own, prohibited))
    producer = boundary['complete_unsigned_metadata']['mechanical_preparation']['intended_actual_producer_task_id']
    rejects('P identity cannot sign as C', lambda: adapter.identity_is_distinct({'thread_id': producer}, prohibited))
    rejects('peer directory boundary', lambda: adapter.freeze_target(JOB.parent/'UNACCEPTED-peer', JOB))
    sealed = base/'UNACCEPTED-sealed'
    child = sealed/'UNACCEPTED-candidate'
    child.mkdir(parents=True, exist_ok=True)
    (sealed/'output-locks.json').write_bytes(adapter.encode({'fixture_status': 'UNACCEPTED', 'files': []}))
    rejects('frozen parent blocks writes', lambda: adapter.freeze_target(child, JOB))
    handed = base/'UNACCEPTED-handed-off'
    handed.mkdir(exist_ok=True)
    (handed/'actual-C-confirmation.json').write_bytes(adapter.encode({'fixture_status': 'UNACCEPTED', 'no_real_C': True}))
    rejects('existing confirmation blocks second freeze', lambda: adapter.freeze_target(handed, JOB))
    note = base/'UNACCEPTED-note.md'
    sha = adapter.digest(b'UNACCEPTED fixture candidate bytes')
    for name, text in [
        ('empty confirmation', ''),
        ('mere pending SHA mention', 'UNACCEPTED-FIXTURE-C pending '+sha),
        ('wrong confirmation SHA', 'I confirm UNACCEPTED-FIXTURE-C '+('0'*64)),
        ('confirmation missing own identity', 'I confirm '+sha),
        ('negative confirmation', 'I confirm not UNACCEPTED-FIXTURE-C '+sha),
    ]:
        note.write_text(text, encoding='utf8')
        rejects(name, lambda: adapter.checked_confirmation(note, JOB, ev, sha))
    note.write_text('UNACCEPTED fixture only; cannot be used as real C evidence.\nI confirm UNACCEPTED-FIXTURE-C '+sha+'\n', encoding='utf8')
    assert adapter.checked_confirmation(note, JOB, ev, sha)[1] == note.read_bytes()
    results.append({'check': 'explicit SHA statement parser accepts only its synthetic fixture binding', 'passed': True, 'limit': 'No canonical C identity or successful freeze produced.'})
    target = base/'UNACCEPTED-hash-and-QA'
    target.mkdir(exist_ok=True)
    review = {'fixture_status': 'UNACCEPTED', 'counter_reviewer_task_id': ev['thread_id'],
              'producer_output_sha256': 'A'*64,
              **{k: predecessor[k] for k in ['batch_id', 'subject_sha256', 'input_manifest_sha256']}}
    cp = target/'counter-review.candidate.json'
    cp.write_bytes(adapter.encode(review))
    candidate_sha = adapter.digest(cp.read_bytes())
    qa = {'fixture_status': 'UNACCEPTED', 'candidate_sha256': candidate_sha, 'actual_C_event': ev,
          'producer_sha256': 'A'*64, 'errors': [], 'registry_written': False,
          'literary_recommendations_added_by_formatter': False}
    qp = target/'format-qa.json'
    qp.write_bytes(adapter.encode(qa))
    args = SimpleNamespace(scope='ARTIFACTS', c_log=JOB/'stdout.jsonl', freeze_candidate=target,
                           confirmation=note, expected_p_sha256='A'*64, expected_sha256='0'*64)
    # Bypass ONLY canonical runtime identity in these explicitly synthetic
    # rejection paths; none can reach the writer. No real C stdout is made.
    with patch.object(Path, 'cwd', return_value=JOB), patch.object(adapter, 'actual_identity', return_value=ev):
        rejects('wrong candidate exact SHA', lambda: adapter.freeze_candidate(args))
        args.expected_sha256 = candidate_sha
        qa['candidate_sha256'] = '0'*64
        qp.write_bytes(adapter.encode(qa))
        rejects('wrong formatQA hash', lambda: adapter.freeze_candidate(args))
        qa['candidate_sha256'] = candidate_sha
        qa['actual_C_event'] = {'type': 'thread.started', 'thread_id': 'UNACCEPTED-OTHER-C'}
        qp.write_bytes(adapter.encode(qa))
        rejects('formatQA identity differs from executing C', lambda: adapter.freeze_candidate(args))
        qa['actual_C_event'] = ev
        qp.write_bytes(adapter.encode(qa))
        args.expected_p_sha256 = 'B'*64
        rejects('wrong signed P binding', lambda: adapter.freeze_candidate(args))
        args.expected_p_sha256 = 'A'*64
        rejects('otherwise matching fixture still requires exact candidate confirmation', lambda: adapter.freeze_candidate(args))
    assert not (target/'actual-C-confirmation.json').exists() and not (target/'output-locks.json').exists()
    return {'fixture_status': 'UNACCEPTED', 'passed': True, 'checks': results,
            'successful_C_freezes': 0, 'real_C_identity_or_confirmation_created': False,
            'limit': 'Finite mechanical rejection/parser checks only; no literary judgment, receipt or acceptance.'}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--report', action='store_true')
    args = ap.parse_args()
    report = run()
    if args.report: (JOB/'limited-qa.json').write_bytes(adapter.encode(report))
    print(json.dumps({'passed': report['passed'], 'checks': len(report['checks']), 'successful_C_freezes': 0}))
