"""Seal the completed independent bounded check without formal changes."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]
TASK = '/root/m3_final_delivery_verification_sol'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def entry(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path), 'bytes': path.stat().st_size}


def main():
    input_lock = json.loads((OUT / 'input-locks.json').read_text(encoding='utf-8'))
    for record in input_lock['files']:
        assert sha(ROOT / record['path']) == record['sha256'], record['path']
    checks = json.loads((OUT / 'checks.json').read_text(encoding='utf-8'))
    assert checks['standard_incoming_140_receipts']['errors'] == []
    assert len(checks['final54_chains']) == 18 and all(not r['errors'] for r in checks['final54_chains'])
    assert checks['unchanged_previously_checked_rows'] == 36 and len(checks['new_rows']) == 18
    assert checks['explicit_archive_mappings_source_candidate_formal_equal'] == 93
    assert checks['earlier_net8A2C_explicit_archive_mappings_equal'] == 77
    assert checks['declared_exact_deltas_equal_actual'] == 6710
    for relative, expected in checks['protected_before_after_equal'].items():
        assert sha(ROOT / relative) == expected, relative
    result = {'canonical_task_id': TASK, 'date': '2026-10-18',
        'scope': 'Final bounded 18-row delta, existing 18 chains, explicit archive maps and governance-only candidate changes. Not actual installation, public guard, PROJECT or M3 acceptance.',
        'files': [entry(path) for path in sorted(OUT.iterdir()) if path.is_file() and path.name != 'output-locks.json']}
    raw = (json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode('utf-8')
    lock = OUT / 'output-locks.json'
    if lock.exists():
        assert lock.read_bytes() == raw
    else:
        lock.write_bytes(raw)
    print('REPORT', sha(OUT / 'REPORT.md'), flush=True)
    print('OUTPUT', sha(lock), flush=True)
    print('INPUT_FILES', len(input_lock['files']), 'OUTPUT_FILES', len(result['files']), flush=True)


if __name__ == '__main__':
    main()
