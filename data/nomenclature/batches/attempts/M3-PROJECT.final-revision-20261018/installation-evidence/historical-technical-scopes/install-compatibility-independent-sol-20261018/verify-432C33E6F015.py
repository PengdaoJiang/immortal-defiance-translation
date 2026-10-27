"""Bounded independent verification of one exact M0 route hash addition.

Only this private directory receives generated artifacts. No assemble or
nomenclature/full-pool report is called. Existing standard validators execute
unchanged; wrappers below capture their actual returns, never replace them.
"""
from __future__ import annotations

import ast
import copy
import csv
import difflib
import hashlib
import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
ROOT = next(path for path in OUT.parents if (path / 'AGENTS.md').is_file() and (path / 'scripts/novel_pipeline.py').is_file())
SOURCE = ROOT / 'build/native-construction/m4-final-technical-verification-20261018/cultural-transfer-correction/ketu-632-installation-diagnostic-20261022'
MANIFEST = ROOT / 'build/native-construction/root-cultural-transfer-correction-20261018/ketu-632-m2-candidate-v1/PROJECT-input-manifest.json'
BA0 = 'BA0C2ADEC5B97B7E117DE69FF13FD537B9F92A804ED4C5DFE3153928B8BDD930'
DISPATCH = '94026F6BECFB6150A1D9569C35EB06D28E7B05BB70D47D13F924BCD940012EB1'
INPUTS = {}


def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()


def read(path):
    path = path.resolve()
    raw = path.read_bytes()
    rel = path.relative_to(ROOT).as_posix()
    INPUTS[rel] = {'path': rel, 'sha256': sha(raw), 'bytes': len(raw)}
    return raw


def load(path):
    return json.loads(read(path).decode('utf-8'))


def write(name, value):
    target = OUT / name
    assert target.resolve().is_relative_to(OUT.resolve())
    target.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + '\n', encoding='utf-8')


def assert_same(paths, before):
    after = {rel: sha((ROOT / rel).read_bytes()) for rel in paths}
    assert after == before, [key for key in before if before[key] != after[key]]
    return after


def main():
    started = time.monotonic()
    assert sha(read(SOURCE / 'output-locks.json')) == '71E14081829487BD0ABC31C0AC5D65B74FBEE3C4B9F2206689BCD3E2814B274B'
    assert sha(read(SOURCE / 'm0-exact-route.patch')) == '849FB55FFA10185BDBF37240A510F0603B44D5BD59D86517104E393509F668F2'
    author_locks = load(SOURCE / 'output-locks.json')
    for row in author_locks['files']:
        raw = read(ROOT / row['path'])
        assert sha(raw) == row['sha256'] and len(raw) == row['bytes'], row['path']
    author_inputs = load(SOURCE / 'input-locks.json')
    for row in author_inputs['files']:
        raw = read(ROOT / row['path'])
        assert sha(raw) == row['sha256'] and len(raw) == row['bytes'], row['path']

    manifest = load(MANIFEST)
    predecessors = manifest['accepted_successor']['predecessor_files']
    assert len(predecessors) == 24
    formal = []
    historical = []
    for row in predecessors:
        old = read(ROOT / row['path'])
        current = read(ROOT / row['formal_path'])
        assert sha(old) == sha(current) == row['sha256'], row['formal_path']
        formal.append(row['formal_path'])
        historical.append(row['path'])
    protected = list(dict.fromkeys(formal + historical + [row['path'] for row in author_inputs['files']]
        + ['data/governance/schema.md', 'docs/editorial/codex-governance.md']))
    protected_start = {rel: sha(read(ROOT / rel)) for rel in protected}
    m5_paths = sorted((ROOT / 'translation/en/units').glob('*.json'))
    m5_start = {path.relative_to(ROOT).as_posix(): sha(read(path)) for path in m5_paths}
    m5_ids = {path.stem for path in m5_paths}

    def m5_rows():
        with (ROOT / 'data/alignment/status.tsv').open(encoding='utf-8-sig', newline='') as stream:
            return {row['source_unit_id']: row for row in csv.DictReader(stream, delimiter='\t') if row.get('source_unit_id') in m5_ids}

    m5_status_start = m5_rows()
    assert set(m5_status_start) == m5_ids
    before_raw = read(SOURCE / 'm2_recovery_successor.before.py')
    candidate_raw = read(OUT / 'm2_recovery_successor.py')
    assert before_raw == read(ROOT / 'scripts/m2_recovery_successor.py')
    assert sha(before_raw) == 'CE88A25F2D152378BD0BAA10FB7EDF6359A70E1FEFA35EA2A8BA56B9F187C6A9'
    assert sha(candidate_raw) == '9FD1396A78CE179C7462ED61DB953AF452F804AFDB20C057550472F8B01D92AA'
    comment_anchor = b'    # These are complete byte versions, not a waiver for arbitrary route edits.\r\n'
    old_hash_line = b'            "68D65327F7B1600D34AFD80BA55469C57191C9C64DA4D8A28A92509F03A07E66",\r\n'
    assert before_raw.count(comment_anchor) == before_raw.count(old_hash_line) == 1
    expected = before_raw.replace(comment_anchor, comment_anchor
        + b'    # The 2026-10-22 authorized M5/resumption and portability successor retains\r\n'
        + b'    # its exact current bytes; do not restore either older AGENTS version.\r\n', 1)
    expected = expected.replace(old_hash_line, old_hash_line + f'            "{BA0}",\r\n'.encode(), 1)
    assert candidate_raw == expected
    normalized_patch = ''.join(difflib.unified_diff(before_raw.decode().splitlines(keepends=True),
        candidate_raw.decode().splitlines(keepends=True), fromfile='a/scripts/m2_recovery_successor.py', tofile='b/scripts/m2_recovery_successor.py'))
    # Review finding: the frozen presentation omits its last blank context
    # record while retaining the original hunk count. Do not repair it here.
    delivered_patch = read(SOURCE / 'm0-exact-route.patch').decode().replace('\r\n', '\n')
    assert normalized_patch.replace('\r\n', '\n') == delivered_patch + ' \n'
    patch_check = subprocess.run(['git', 'apply', '--check', (SOURCE / 'm0-exact-route.patch').relative_to(ROOT).as_posix()],
        cwd=ROOT, capture_output=True, text=True, check=False)
    assert patch_check.returncode != 0 and 'corrupt patch' in patch_check.stderr
    old_tree = ast.parse(before_raw.decode())
    new_tree = ast.parse(candidate_raw.decode())
    fn_name = '_legacy_live_target_matches'
    old_fn = next(node for node in old_tree.body if isinstance(node, ast.FunctionDef) and node.name == fn_name)
    new_fn = next(node for node in new_tree.body if isinstance(node, ast.FunctionDef) and node.name == fn_name)
    new_copy = copy.deepcopy(new_fn)
    removed = 0
    for node in ast.walk(new_copy):
        if isinstance(node, ast.Set):
            old_len = len(node.elts)
            node.elts = [value for value in node.elts if not (isinstance(value, ast.Constant) and value.value == BA0)]
            removed += old_len - len(node.elts)
    assert removed == 1 and ast.dump(old_fn, include_attributes=False) == ast.dump(new_copy, include_attributes=False)
    for tree in (old_tree, new_tree):
        tree.body = [node for node in tree.body if not (isinstance(node, ast.FunctionDef) and node.name == fn_name)]
    assert ast.dump(old_tree, include_attributes=False) == ast.dump(new_tree, include_attributes=False)

    sys.path.insert(0, str(ROOT))
    from scripts import novel_pipeline as p
    from scripts import m2_recovery_successor as before
    spec = importlib.util.spec_from_file_location('independent_exact_m0_candidate', OUT / 'm2_recovery_successor.py')
    candidate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(candidate)
    live = read(ROOT / 'AGENTS.md')
    assert sha(live) == BA0
    evidence = load(ROOT / 'data/governance/incidents/M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json')
    row = next(row for row in evidence['file_transitions'] if row['path'] == 'AGENTS.md')
    reviewed = read(ROOT / row['candidate_copy'])
    dispatch = before._legacy_authorized_agents_dispatch_successor(reviewed)
    assert sha(dispatch) == DISPATCH
    f7 = read(ROOT / 'build/native-construction/root-cultural-transfer-correction-20261018/before/AGENTS.md')
    cultural = f7
    for operation in load(ROOT / 'build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/rules-v2/rules-exact-deltas.json')['operations']:
        if operation['path'] == 'AGENTS.md':
            old, new = operation['before'].encode(), operation['after'].encode()
            assert cultural.count(old) == 1
            cultural = cultural.replace(old, new, 1)
    assert sha(f7) == 'F7BFAC6D768D1E8A4BB10FC0DE45C91FD0CC117682955C7961867C4B771B3D9A'
    assert sha(cultural) == '68D65327F7B1600D34AFD80BA55469C57191C9C64DA4D8A28A92509F03A07E66'
    positive = [reviewed, before._legacy_authorized_agents_operational_successor(reviewed), dispatch, f7, cultural]
    for raw in positive:
        assert before._legacy_live_target_matches('AGENTS.md', reviewed, raw)
        assert candidate._legacy_live_target_matches('AGENTS.md', reviewed, raw)
    assert not before._legacy_live_target_matches('AGENTS.md', reviewed, live)
    assert candidate._legacy_live_target_matches('AGENTS.md', reviewed, live)
    mutations = [bytes([live[0] ^ 1]) + live[1:], live + b'\n', b'\xef\xbb\xbf' + live,
        live.replace(b'Never edit', b'May edit'), live.replace('M6–M7 production'.encode(), b'M7 production'),
        live.replace(b'2026-10-22', b'2026-10-23'), live.replace(b'\r\n', b'\n') if b'\r\n' in live else live.replace(b'\n', b'\r\n'),
        live.rstrip(b'\r\n'), live + b' ', live.replace(b'not approved translations', b'approved translations')]
    for raw in mutations:
        assert raw != live
        assert not candidate._legacy_live_target_matches('AGENTS.md', reviewed, raw)
    wrong_paths = ['./AGENTS.md', 'agents.md', 'AGENTS.MD', 'data/editorial/milestones.json', 'docs/editorial/codex-governance.md', 'AGENTS.md/']
    for path in wrong_paths:
        assert not candidate._legacy_live_target_matches(path, reviewed, live)
    # Exact raw-identity behavior on other paths is intentionally inherited.
    assert candidate._legacy_live_target_matches('docs/unchanged.md', reviewed, reviewed)
    predecessor_variants = [reviewed + b'\n', b'\xef\xbb\xbf' + reviewed, reviewed.replace(b'Never edit', b'May edit')]
    for raw in predecessor_variants:
        assert raw != reviewed
        assert not candidate._legacy_live_target_matches('AGENTS.md', raw, live)
    assert sha(candidate._legacy_authorized_agents_dispatch_successor(reviewed + b'\n')) != DISPATCH

    receipts = p.validate_task_receipts()
    assert receipts['valid'], receipts['errors']
    try:
        before.m0_external_route_compatibility(p, None, receipts)
    except p.PipelineError as exc:
        before_error = str(exc)
        assert 'live target differs' in before_error and 'AGENTS.md' in before_error
    else:
        raise AssertionError('the formal matcher no longer reproduces the assigned blocker')
    gates = []
    m0_results = []
    actual_gate = p.validate_gate_artifact_locks
    actual_m0 = candidate.m0_external_route_compatibility

    def capture_gate(*args, **kwargs):
        result = actual_gate(*args, **kwargs)
        gates.append(result)
        return result

    def capture_m0(*args, **kwargs):
        result = actual_m0(*args, **kwargs)
        m0_results.append(result)
        return result

    with mock.patch.object(p, 'validate_gate_artifact_locks', side_effect=capture_gate):
        permission_before = p._m2_external_english_permission(p.M2_NOMENCLATURE_SNAPSHOT_PATH, p.TASK_RECEIPTS_PATH)
        with mock.patch.dict(sys.modules, {'scripts.m2_recovery_successor': candidate, 'm2_recovery_successor': candidate}), \
             mock.patch.object(candidate, 'm0_external_route_compatibility', side_effect=capture_m0):
            permission_after = p._m2_external_english_permission(p.M2_NOMENCLATURE_SNAPSHOT_PATH, p.TASK_RECEIPTS_PATH)
    assert permission_before is False and permission_after is True
    assert len(gates) == 2 and len(m0_results) == 1
    assert gates[0]['verified']['local_source_structure_policy_accepted'] is False
    assert gates[1]['verified']['local_source_structure_policy_accepted'] is True
    for key in ('chinese_nomenclature_research_completed', 'english_naming_system_approved', 'pilot_translation_approved', 'style_guide_frozen'):
        assert gates[0]['verified'][key] is gates[1]['verified'][key] is True
    assert m0_results[0]['valid'] is True
    for flag in ('new_literary_acceptance', 'm1_re_signed', 'receipt_input_rewritten'):
        assert m0_results[0][flag] is False
    assert_same(protected, protected_start)
    assert_same(m5_start, m5_start)
    assert m5_rows() == m5_status_start
    result = {'canonical_task_id': '/root/m3_install_compatibility_independent_sol',
        'candidate_sha256': sha(candidate_raw), 'formal_before_sha256': sha(before_raw),
        'author_output_locks_verified': len(author_locks['files']), 'author_input_locks_verified': len(author_inputs['files']),
        'raw_only_three_added_lines': True, 'only_one_AST_hash_added': True, 'strict_dispatch_sha256': DISPATCH,
        'frozen_patch_packaging_issue': {'git_apply_check_exit_code': patch_check.returncode,
            'git_apply_check_stderr': patch_check.stderr.strip(), 'missing_final_blank_context_line': True,
            'candidate_script_bytes_not_affected': True},
        'old_allowed_positive_cases': len(positive), 'current_authorized_positive': True,
        'negative_live_mutations': len(mutations), 'negative_wrong_paths': len(wrong_paths), 'negative_predecessors': len(predecessor_variants),
        'before_m0_error': before_error, 'actual_candidate_M0': m0_results[0],
        'actual_gate_before': gates[0], 'actual_gate_after': gates[1],
        'english_permission_before': permission_before, 'english_permission_after': permission_after,
        'one_actual_candidate_M0_call_from_standard_gate': True, 'validator_returns_unmodified': True,
        'formal_24_inputs_and_24_historical_witnesses_unchanged': True, 'protected_hashes_before_after_equal': protected_start,
        'm5_existing_files_before_after_equal': m5_start, 'm5_existing_status_rows_before_after_equal': m5_status_start,
        'parallel_new_M5_units_are_not_rejected': True, 'assemble_or_full_nomenclature_scan_called': False,
        'formal_installation_or_literary_acceptance_claimed': False, 'elapsed_seconds': round(time.monotonic() - started, 3)}
    write('results.json', result)
    write('input-locks.json', {'canonical_task_id': '/root/m3_install_compatibility_independent_sol',
        'files': [INPUTS[key] for key in sorted(INPUTS)],
        'M5_status_scope': 'Only existing unit rows; no whole-table lock on concurrently changing M5 status.'})
    print(json.dumps({'candidate_M0_valid': True, 'gate_local_structure': [False, True], 'english_permission': [False, True],
        'old_positive_cases': len(positive), 'negative_cases': len(mutations) + len(wrong_paths) + len(predecessor_variants),
        'protected_formal_inputs': 24, 'protected_M5_existing_units': len(m5_start), 'elapsed_seconds': result['elapsed_seconds']}))


if __name__ == '__main__':
    main()
