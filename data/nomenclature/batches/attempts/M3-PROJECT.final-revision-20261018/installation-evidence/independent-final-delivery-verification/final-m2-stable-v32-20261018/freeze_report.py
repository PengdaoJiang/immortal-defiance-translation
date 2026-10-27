"""Freeze this completed stable segment; missing-target observations stay historical."""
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
    raw = (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode('utf-8')
    if path.exists() and (OUT / 'output-locks.json').exists():
        assert path.read_bytes() == raw, path
    else:
        path.write_bytes(raw)


def main():
    assert sha(OUT / 'missing-formal-targets.jsonl') == '46F3A69FB3D4563E0DDEECDA3DD8890440B9EB257CA821C7FBDD9891661C2F06'
    original_inputs = json.loads((OUT / 'input-locks.json').read_text(encoding='utf-8'))
    files = {record['path']: record for record in original_inputs['files']}
    for record in files.values():
        assert sha(ROOT / record['path']) == record['sha256'], record['path']
    checks = json.loads((OUT / 'stable-checks.json').read_text(encoding='utf-8'))
    assert len(checks['packages']) == 18 and len(checks['missing_formal_targets']) == 116 and not checks['different_formal_targets']
    assert checks['available_v43_current_chain_rows'] == {'producer': 18, 'counter-reviewer': 16, 'adjudicator': 2}
    assert checks['standard_receipt_validation']['errors'] == []
    archive_states = []
    for package in checks['packages']:
        p = json.loads((ROOT / package['actual_P']).read_text(encoding='utf-8'))
        ref = p['complete_literary_evidence_archive']
        candidate = ROOT / ref['candidate_local_path']
        formal = ROOT / ref['formal_target_path']
        assert sha(candidate) == sha(formal) == ref['sha256']
        for path in (candidate, formal):
            files[entry(path)['path']] = entry(path)
        archive_states.append({'batch': package['batch'], 'candidate_and_formal_index_sha256': ref['sha256']})
    policy = ROOT / 'docs/editorial/termbase-policy.md'
    assert sha(policy) == 'F2E9A3EC063E05115CC3E61C4B4213A27778AE1E868575AFFE47FD73080E7CC9'
    for path in (policy, ROOT / 'build/native-construction/root-m3-technical-install-20261015/installation-result.json',
                 ROOT / 'docs/editorial/codex-governance.md', ROOT / 'data/governance/schema.md'):
        files[entry(path)['path']] = entry(path)
    original_inputs['files'] = [files[key] for key in sorted(files)]
    original_inputs['archive_boundary'] = 'Complete index bytes checked; 1238 archive payload copy result inherited from root; payload tree not rescanned.'
    save(OUT / 'input-locks.json', original_inputs)
    save(OUT / 'archive-index-and-policy-check.json', {'canonical_task_id': TASK, 'archive_indexes': archive_states,
        'installed_policy_sha256': sha(policy), 'no_public_guard_or_snapshot_operation': True})
    output_files = [entry(path) for path in sorted(OUT.iterdir()) if path.is_file() and path.name != 'output-locks.json']
    save(OUT / 'output-locks.json', {'canonical_task_id': TASK, 'date': '2026-10-18',
        'scope': 'Stable 18 current P/final M2 bindings and 36 available current receipt rows only. Missing targets are historical observations. Not final 54-row verification, assembly, snapshot capture or M3 acceptance.',
        'files': output_files})
    for name in ('REPORT.md', 'missing-formal-targets.jsonl', 'output-locks.json'):
        print(name, sha(OUT / name), flush=True)


if __name__ == '__main__':
    main()
