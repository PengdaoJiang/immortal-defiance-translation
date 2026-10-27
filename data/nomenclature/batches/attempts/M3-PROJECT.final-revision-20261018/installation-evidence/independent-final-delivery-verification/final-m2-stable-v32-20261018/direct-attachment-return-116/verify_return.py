"""Verify only the 116 precisely declared returned targets, no full recheck."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
STABLE = OUT.parent
ROOT = OUT.parents[4]
TASK = '/root/m3_final_delivery_verification_sol'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def entry(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path), 'bytes': path.stat().st_size}


def save(path, data):
    raw = (json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode('utf-8')
    if path.exists():
        assert path.read_bytes() == raw, path
    else:
        path.write_bytes(raw)


def main():
    mapping = STABLE / 'missing-formal-targets.jsonl'
    lock = STABLE / 'output-locks.json'
    delta = ROOT / 'build/native-construction/root-m3-final-receipts-20261013/archive-installation-delta-20261018.json'
    assert sha(mapping) == '46F3A69FB3D4563E0DDEECDA3DD8890440B9EB257CA821C7FBDD9891661C2F06'
    assert sha(lock) == '791FBB89D260DA6795BFAD22467C1FF7EFEFDC5E7AFE697A9B5BCFEDDBB5EB2D'
    assert sha(delta) == '037A856A750AC14CADB55E5297F4F870EA104195CA6DE3BC3598EA7FE85E3857'
    inputs = [entry(mapping), entry(lock), entry(delta)]
    rows = [json.loads(line) for line in mapping.read_text(encoding='utf-8').splitlines() if line]
    assert len(rows) == len({row['formal_target_path'] for row in rows}) == 116
    for row in rows:
        target = ROOT / row['formal_target_path']
        target.resolve().relative_to(ROOT / 'data/nomenclature/batches/attempts')
        assert target.is_file() and sha(target) == row['sha256'], target
        inputs.append(entry(target))
    save(OUT / 'checks.json', {'canonical_task_id': TASK, 'mapping_sha256': sha(mapping), 'root_delta_sha256': sha(delta),
        'actual_formal_targets_checked': 116, 'missing': 0, 'hash_differences': 0,
        'scope': 'Only the 116 returned formal target bytes from the immutable missing-target mapping. No other P/C/A, pool, historical payload, table or guard check repeated.',
        'old_stable_report_unchanged': True, 'formal_writes_by_this_helper': False,
        'final_54_row_candidate_or_M3_acceptance_not_claimed': True})
    save(OUT / 'input-locks.json', {'canonical_task_id': TASK, 'files': inputs})
    save(OUT / 'output-locks.json', {'canonical_task_id': TASK, 'date': '2026-10-18', 'scope': 'Exact 116-target return only; not final installation or literary acceptance',
        'files': [entry(path) for path in sorted(OUT.iterdir()) if path.is_file() and path.name != 'output-locks.json']})
    print('116 formal targets exact; 0 missing; 0 hash differences', flush=True)
    print('REPORT', sha(OUT / 'REPORT.md'), 'OUTPUT', sha(OUT / 'output-locks.json'), flush=True)


if __name__ == '__main__':
    main()
