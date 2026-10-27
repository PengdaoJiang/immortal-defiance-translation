from pathlib import Path
import hashlib, json
from datetime import datetime, timezone

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def main():
    assert not (JOB / 'freeze-manifest.json').exists(), 'Already frozen; create a successor job.'
    refs = json.loads((JOB / 'evidence/input-locks.json').read_text(encoding='utf-8'))
    for lock in refs['locks'][:6]: assert sha(ROOT / lock['path']) == lock['actual']
    for lock in refs['legacy_files']: assert sha(ROOT / lock['path']) == lock['sha256']
    assert sha(ROOT / 'scripts/novel_pipeline.py') == 'FAE7B1BED207134FA1D0E07C92F3A2BC2F800C10ECF68C01983A4572855FD07B'
    assert sha(JOB / 'candidate/novel_pipeline.py') == '31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294'
    interface = json.loads((JOB / 'milestone-interface.json').read_text(encoding='utf-8'))
    document = json.loads((JOB / 'evidence/milestones-before.json').read_bytes())
    for op in interface['operations_in_order']:
        parts = op['path'].strip('/').split('/')
        node = document
        for k in parts[:-1]: node = node[int(k)] if isinstance(node, list) else node[k]
        key = int(parts[-1]) if isinstance(node, list) else parts[-1]
        if op['op'] == 'test': assert node[key] == op['value']
        else: del node[key]
    assert document == json.loads((JOB / interface['candidate_path']).read_bytes())
    for ref in json.loads((JOB / 'evidence/runtime-inputs.json').read_text(encoding='utf-8')):
        assert sha(ROOT / ref['path']) == ref['sha256']
    selected = [
        'counter-review.md', 'handoff.md', 'g-only.patch', 'g-edits.json', 'milestone-interface.json',
        'candidate/novel_pipeline.py', 'candidate/milestones-G-only.json',
        'candidate/tests/test_termbase.py', 'candidate/tests/test_g_compat.py', 'tests/test_g_counter.py',
        'producer-replay/novel_pipeline.py', 'producer-replay/tests/test_termbase.py', 'producer-replay/tests/test_g_compat.py',
        'audit_inputs.py', 'audit_delta.py', 'prepare_candidate.py', 'read_only_checks.py', 'freeze_delivery.py',
        'evidence/input-locks.json', 'evidence/producer-baseline-attestation.json', 'evidence/runtime-inputs.json',
        'evidence/mainline-before.py', 'evidence/successor-before.py', 'evidence/milestones-before.json',
        'evidence/producer-tests.txt', 'evidence/counter-tests-original-final.txt',
        'evidence/counter-tests-final.txt', 'evidence/candidate-producer-regression.txt',
        'evidence/test-harness-discovery-failure.txt', 'evidence/read-only-checks.json', 'evidence/read-only-checks.log',
        'evidence/delta-audit.json', 'evidence/compile.txt',
    ]
    record = {'status': 'frozen-submitted-for-adjudication-not-accepted', 'frozen_at_utc': datetime.now(timezone.utc).isoformat(),
              'producer_task_id': '01a10475-fe6a-7631-a421-a2630f4dc19d',
              'counter_task_id': '01a10499-5c6f-7fd1-b33a-60d134002101',
              'counter_identity_source': 'stdout.jsonl thread.started (excerpt in evidence/input-locks.json)',
              'files': [{'path': path, 'sha256': sha(JOB / path)} for path in selected]}
    (JOB / 'freeze-manifest.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    checksums = [f"{entry['sha256']}  {entry['path']}" for entry in record['files']]
    checksums.append(f"{sha(JOB / 'freeze-manifest.json')}  freeze-manifest.json")
    (JOB / 'freeze.sha256').write_text('\n'.join(checksums) + '\n', encoding='utf-8')
    for row in record['files']: assert sha(JOB / row['path']) == row['sha256']
    print(json.dumps({'file_count': len(selected), 'counter_review_sha256': sha(JOB / 'counter-review.md'),
                      'handoff_sha256': sha(JOB / 'handoff.md'), 'freeze_manifest_sha256': sha(JOB / 'freeze-manifest.json'),
                      'freeze_sha256': sha(JOB / 'freeze.sha256')}, indent=2))

if __name__ == '__main__': main()
