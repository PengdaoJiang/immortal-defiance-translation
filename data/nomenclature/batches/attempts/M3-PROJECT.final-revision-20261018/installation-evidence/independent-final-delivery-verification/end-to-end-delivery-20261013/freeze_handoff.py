"""Seal the bounded interface supplement and existing safe handoff, no formal writes."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
TASK = '/root/m3_final_delivery_verification_sol'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def entry(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path), 'bytes': path.stat().st_size}


def save(path, obj):
    raw = (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + '\n').encode('utf-8')
    if path.exists():
        assert path.read_bytes() == raw, path
    else:
        path.write_bytes(raw)


def main():
    supplement = OUT / 'receipt-context-interface-v1'
    for record in json.loads((supplement / 'input-locks.json').read_text(encoding='utf-8'))['files']:
        assert sha(ROOT / record['path']) == record['sha256'], record['path']
    checks = json.loads((supplement / 'checks.json').read_text(encoding='utf-8'))
    assert checks['controlled_fixture_errors'] == checks['rework_chain_errors'] == []
    assert checks['a_input_entries_verified'] == 112 and checks['a_output_entries_verified'] == 19
    assert checks['protected_files_unchanged'] and checks['accepted_chain_count_unchanged']
    save(supplement / 'output-locks.json', {
        'canonical_task_id': TASK, 'scope': 'bounded first-issuance context semantics, not literary adjudication/acceptance',
        'files': [entry(path) for path in sorted(supplement.iterdir()) if path.is_file() and path.name != 'output-locks.json']})
    prior = {
        'preflight-cause-v1': 'D4CA56555E5EA3D1ECBE7DF9A8E7BDB0A6C0D0912733047160B16D55BAEBF61E',
        'abilities-v1': 'B08666770FFF0A86F0AD4673110C64FE9B272D7A56937BBBC079F4516A9D6B17',
        'inheritance-priority-v1': '40AC97B76AAD234E238EF66FB2392FBE4BF33F0083DC948C3EE8CC3C3AA53416',
        'm2-view-technical-v1': 'E1F06FF2584C4AECC0A529F0C0A0ABEABC927BCF670CA944C37E9ACAFE3F1CA6',
        'technical-combined-v1': '65C9D0A7E6B1614ADABB5F6D2AA5E398882BDCD3CC62A1B8EC707A2B4D03DE0C'}
    files = [entry(OUT / 'handoff-scope-convergence-20261013.md'), entry(OUT / 'freeze_technical.py'), entry(Path(__file__).resolve()), entry(supplement / 'output-locks.json')]
    for directory, expected in prior.items():
        lock = OUT / directory / 'output-locks.json'
        assert sha(lock) == expected, lock
        for record in json.loads(lock.read_text(encoding='utf-8'))['files']:
            assert sha(ROOT / record['path']) == record['sha256'], record['path']
        files += [entry(lock), entry(OUT / directory / 'REPORT.md')]
    save(OUT / 'handoff-scope-convergence-20261013.output-locks.json', {
        'canonical_task_id': TASK, 'scope': 'safe role narrowing and immutable results only; remaining delivery scope unverified here',
        'files': files})
    for path in (supplement / 'REPORT.md', supplement / 'output-locks.json', OUT / 'handoff-scope-convergence-20261013.md', OUT / 'handoff-scope-convergence-20261013.output-locks.json'):
        print(path.relative_to(OUT).as_posix(), sha(path), flush=True)


if __name__ == '__main__':
    main()
