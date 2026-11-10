"""Prepare an OUTLET-only candidate and reuse byte-identical technical evidence.

Standard-library mechanical checks only. Never imports project code, executes
old suites, reads real A, or runs prepare/QA/install/native/Git writes.
"""
import ast
import copy
import datetime
import difflib
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
HOME = HERE.parent
REPO = HOME / 'latest-main'
DOMAIN = REPO / 'data/editorial/m6/technical-20261106'
AUTHOR = HOME / 'missing-note-hash-compat-20261110'
REVIEW = HOME / 'missing-note-hash-independent-review-resumed-20261110'
BASE = HOME / 'resumed-outlet-reception-20261110'
TASK = '/root/advance_translation_m6/prepare_scoped_m6_reception'
OUTLET_OLD = '/root/resume_translation_work'
OUTLET_NEW = '/root/advance_translation_m6'
SOURCE_SHA = 'aeee98bfde3a790a4776111de7f2686fb4bc4719d1c51b89b4fb60bd5daccba7'
CANDIDATE_SHA = '0f6a952d370346c0eccf7b54da23c40a3ed5e15185127fd9533d71b06834e073'
RECEIVER_SHA = 'd12ebbd6c5412b3abec79a57e6457d5e74cf77d69cc797ad2dca74b65feb3ddc'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path, digest, size=None):
    raw = path.read_bytes()
    assert sha(raw) == digest, str(path) + ': hash mismatch'
    assert size is None or len(raw) == size, str(path) + ': byte mismatch'
    return raw


def row(path, root):
    raw = path.read_bytes()
    return {'path': path.relative_to(root).as_posix(), 'bytes': len(raw), 'sha256': sha(raw)}


def dump(name, value):
    raw = (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()
    with (HERE / name).open('xb') as stream:
        stream.write(raw)


def git(*args):
    env = dict(os.environ, GIT_OPTIONAL_LOCKS='0')
    return subprocess.check_output(['git', '-C', str(REPO), *args], env=env, stderr=subprocess.PIPE)


def ast_without_assignment(raw, name):
    tree = ast.parse(raw)
    selected = [n for n in tree.body if isinstance(n, ast.Assign) and len(n.targets) == 1
                and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name]
    assert len(selected) == 1
    tree.body.remove(selected[0])
    return ast.dump(tree, include_attributes=False), ast.literal_eval(selected[0].value)


def functions_and_outside(raw, name):
    text = raw.decode()
    lines = text.splitlines(keepends=True)
    tree = ast.parse(text)
    functions = {n.name: ''.join(lines[n.lineno-1:n.end_lineno]) for n in tree.body
                 if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    selected = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
    return functions, ''.join(lines[:selected.lineno-1] + lines[selected.end_lineno:])


def main():
    prefix = sys._xoptions.get('pycache_prefix')
    assert sys.dont_write_bytecode and sys.flags.dont_write_bytecode == 1 and '-B' in sys.orig_argv
    assert type(prefix) is str and pathlib.Path(prefix).is_absolute() and not pathlib.Path(prefix).exists()
    assert not pathlib.Path(prefix).is_symlink() and not any(p.is_symlink() for p in pathlib.Path(prefix).parents)
    assert pathlib.Path(prefix) == pathlib.Path(prefix).resolve()
    assert not pathlib.Path(prefix).is_relative_to(REPO)
    head = git('rev-parse', 'HEAD').decode().strip()

    manifest_raw = pin(AUTHOR / 'MANIFEST.json', 'bda02a719385fcec4f5875f555a309ef3fd7e70bb7f56383e692e8a678e2ea48')
    manifest = json.loads(manifest_raw)
    checked_inputs = []
    for item in manifest['input_pins']:
        raw = pin(REPO / item['path'], item['sha256'], item['bytes'])
        tracked = git('show', head + ':' + item['path'])
        assert tracked == raw, item['path'] + ': tracked/worktree mismatch'
        if 'git_blob' in item:
            assert hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest() == item['git_blob']
        checked_inputs.append({**item, 'tracked_current_bytes_equal': True})
    for item in manifest['artifacts']:
        pin(AUTHOR / item['path'], item['sha256'], item['bytes'])
    sums_verified = {}
    for folder in (AUTHOR, REVIEW):
        rows = []
        for line in (folder / 'SHA256SUMS').read_text().splitlines():
            digest, name = line.split('  ', 1)
            pin(folder / name, digest)
            rows.append(name)
        sums_verified[folder.name] = rows

    reviewed = json.loads((REVIEW / 'RESULTS.json').read_bytes())
    assert reviewed['reviewer_task_id'] == '/root/resume_translation_work/review_missing_note_hash'
    assert reviewed['reviewer_task_id'] != manifest['task_id']
    assert reviewed['source_sha256'] == SOURCE_SHA and reviewed['candidate_sha256'] == CANDIDATE_SHA
    assert reviewed['author_manifest_sha256'] == sha(manifest_raw)
    assert reviewed['all_passed'] and reviewed['independent_synthetic_cases'] == 19
    assert reviewed['accepted'] == 4 and reviewed['rejected'] == 15
    assert len(reviewed['results']) == 19 and all(x['result'] == 'PASS' for x in reviewed['results'])
    assert (REVIEW / 'RESULTS.json').read_bytes() == (REVIEW / 'independent-tests.log').read_bytes()
    assert reviewed['external_or_out_of_scope_audit_violations'] == []
    author_result = json.loads((AUTHOR / 'synthetic-tests.log').read_text().split('\n{', 1)[1].join(['{', '']))
    assert author_result['tests_run'] == 24 and author_result['synthetic_cases'] == 74 and author_result['passed']

    source = pin(REPO / manifest['source_relative_path'], SOURCE_SHA, 47989)
    candidate = pin(AUTHOR / 'combined_adjudication.py', CANDIDATE_SHA, 48544)
    old_functions, old_outside = functions_and_outside(source, 'prepare_combined_adjudication')
    new_functions, new_outside = functions_and_outside(candidate, 'prepare_combined_adjudication')
    assert set(old_functions) == set(new_functions)
    changed = [name for name in old_functions if old_functions[name] != new_functions[name]]
    assert changed == ['prepare_combined_adjudication'] and old_outside == new_outside
    patch = ''.join(difflib.unified_diff(source.decode().splitlines(keepends=True), candidate.decode().splitlines(keepends=True),
        fromfile='a/' + manifest['source_relative_path'], tofile='b/' + manifest['source_relative_path'])).encode()
    assert patch == (AUTHOR / 'combined_adjudication.patch').read_bytes()
    with (HERE / 'missing-note-hash-compat.patch').open('xb') as stream:
        stream.write(patch)

    receiver = pin(BASE / 'receive_rolling_slices.py', RECEIVER_SHA, 37648)
    archived = pin(DOMAIN / 'resumed-outlet-reception-20261110/receive_rolling_slices.py', RECEIVER_SHA, 37648)
    assert archived == receiver
    old_literal = ("OUTLET = '" + OUTLET_OLD + "'").encode()
    new_literal = ("OUTLET = '" + OUTLET_NEW + "'").encode()
    assert receiver.count(old_literal) == 1 and receiver.count(OUTLET_OLD.encode()) == 1
    assert new_literal not in receiver
    rebound = receiver.replace(old_literal, new_literal)
    assert rebound.count(new_literal) == 1 and rebound.count(OUTLET_OLD.encode()) == 0
    assert rebound.replace(new_literal, old_literal) == receiver
    base_ast, old_outlet = ast_without_assignment(receiver, 'OUTLET')
    new_ast, new_outlet = ast_without_assignment(rebound, 'OUTLET')
    assert base_ast == new_ast and old_outlet == OUTLET_OLD and new_outlet == OUTLET_NEW
    _, old_slices = ast_without_assignment(receiver, 'SLICES')
    _, new_slices = ast_without_assignment(rebound, 'SLICES')
    assert old_slices == new_slices and len(new_slices) == 24
    assert new_slices['v09-1131-1146'] == {'volume': 'v09', 'first': 1131, 'last': 1146, 'previous': 1130}
    # Reconstruct only the two named registration edges, never a chain replay.
    registration = pin(DOMAIN / 'rolling-slices-305-923-registration-20261110/receive_rolling_slices.py',
        '705e3eaa18282ea0219df09da68bb303abd160b747cf237e2b22fc5c7cae8a4c')
    v06_row = b"    'v06-554-569': {'volume': 'v06', 'first': 554, 'last': 569, 'previous': 553},\n"
    assert receiver.count(v06_row) == 1
    restore_registration = receiver.replace(old_literal, b"OUTLET = '/root/continue_m6_reading'").replace(v06_row, b'')
    assert restore_registration == registration
    r2 = pin(DOMAIN / 'next-scope-reception-compat-20261110/implementation/r2/receive_title_aware_rolling_slices_20261110.py',
        '287bee8c9a801f9a9e2aefe5d9b90f0c7d49ef136d62a9e1b852f7a26a641cd0')
    restored_r2 = registration
    for literal in (b"    'v04-305-320': {'volume': 'v04', 'first': 305, 'last': 320, 'previous': 304},\n",
                    b"    'v08-923-938': {'volume': 'v08', 'first': 923, 'last': 938, 'previous': 922},\n"):
        assert restored_r2.count(literal) == 1
        restored_r2 = restored_r2.replace(literal, b'')
    assert restored_r2 == r2
    r2_functions, _ = functions_and_outside(r2, 'census')
    receiver_functions, _ = functions_and_outside(rebound, 'census')
    assert receiver_functions == r2_functions
    for name in ('check_scope_input', 'census', 'validate_qa', 'preflight', 'install', 'require_fresh_external_pycache'):
        assert receiver_functions[name] == r2_functions[name]
    with (HERE / 'receive_rolling_slices.py').open('xb') as stream:
        stream.write(rebound)
    with (HERE / 'receiver-outlet-only.patch').open('xb') as stream:
        stream.write(''.join(difflib.unified_diff(receiver.decode().splitlines(keepends=True), rebound.decode().splitlines(keepends=True),
            fromfile='a/resumed-outlet-reception-20261110/receive_rolling_slices.py',
            tofile='b/advance-outlet-reception-20261110/receive_rolling_slices.py')).encode())

    continuation_raw = (REPO / 'docs/workflow/continuation-20260919.md').read_bytes()
    summary = re.search(r'^本轮本地累计(\d+)单元、(\d+)源段[^\n]*?实际(\d+)处en改动、(\d+)处完整notes新增。', continuation_raw.decode(), re.M)
    assert summary and tuple(map(int, summary.groups())) == (615, 36720, 841, 2)
    assert '/root/advance_translation_m6' in continuation_raw.decode().splitlines()[4]
    prefix_still_absent = not pathlib.Path(prefix).exists()
    assert prefix_still_absent
    dump('REBINDING.json', {
        'format': 'm6-outlet-only-rebinding/v1', 'preparer_task_id': TASK, 'formal_outlet': OUTLET_NEW,
        'old_outlet_preserved_in_frozen_originals': OUTLET_OLD, 'observed_head': head,
        'base_path': 'resumed-outlet-reception-20261110/receive_rolling_slices.py',
        'retained_base_path': 'data/editorial/m6/technical-20261106/resumed-outlet-reception-20261110/receive_rolling_slices.py',
        'base_sha256': RECEIVER_SHA, 'candidate_sha256': sha(rebound), 'candidate_bytes': len(rebound),
        'literal_replacements': 1, 'literal_rollback_restores_exact_base_bytes': True,
        'non_OUTLET_AST_identical': True, 'SLICES_values_identical': True, 'scope_count': len(new_slices),
        'all_function_source_texts_identical_to_existing_reviewed_r2': True,
        'registration_edges_rollback_restores_exact_pinned_predecessors': True,
        'new_scope_registrations': [], 'real_A_reads_prepares_QA_installs': 0,
        'created_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()})
    dump('COMPATIBILITY_CHECKS.json', {
        'format': 'm6-missing-note-evidence-reuse/v1', 'checker_task_id': TASK, 'observed_head': head,
        'source_sha256': SOURCE_SHA, 'candidate_sha256': CANDIDATE_SHA,
        'candidate_status': 'not applied; exact source still baseline',
        'author_task_id': manifest['task_id'], 'independent_reviewer_task_id': reviewed['reviewer_task_id'],
        'source_input_pins_current_and_tracked': checked_inputs,
        'author_manifest': row(AUTHOR / 'MANIFEST.json', HOME),
        'independent_review_report': row(REVIEW / 'REPORT.md', HOME),
        'independent_review_results': row(REVIEW / 'RESULTS.json', HOME),
        'independent_review_script': row(REVIEW / 'verify_independent_boundaries.py', HOME),
        'SHA256SUMS_rows_verified': sums_verified,
        'only_changed_function': changed, 'exact_other_functions_and_nonfunction_text_unchanged': True,
        'exact_diff_matches_old_patch': True,
        'author_tests_reused_not_reexecuted': {'tests': 24, 'cases': 74, 'passed': True},
        'independent_cases_reused_not_reexecuted': {'cases': 19, 'accepts': 4, 'rejects': 15, 'passed': True},
        'review_identity_limit': 'Retained report/script/log/byte pins and distinct canonical task identities checked; this check is not a new execution attestation for the prior run.',
        'receiver_two_note_guard_reused': {'slice': 'v09-1131-1146', 'notes_additions': 2,
            'accepted_note_additions': [{'path': 'translation/en/units/SU-001141.json', 'pointer': '/segments/18/notes'}, {'path': 'translation/en/units/SU-001141.json', 'pointer': '/segments/38/notes'}],
            'title_changes_allowed': False},
        'real_A_reads': 0, 'real_A_prepares': 0, 'real_QA_runs': 0,
        'new_or_old_synthetic_suite_runs': 0, 'project_imports': 0, 'source_admission_or_fullbook_runs': 0,
        'formal_source_or_prose_or_ledger_status_index_ref_native_remote_writes': False,
        'continuation_totals_observed_unchanged': {'units': 615, 'paragraphs': 36720, 'en_changes': 841, 'notes_additions': 2},
        'launch_pycache_prefix': prefix, 'launch_pycache_prefix_remains_absent': prefix_still_absent,
        'created_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()})
    print(json.dumps({'observed_head': head, 'receiver_sha256': sha(rebound), 'receiver_bytes': len(rebound),
        'missing_note_candidate_installed': False, 'all_scoped_checks_passed': True, 'real_A_QA': 0,
        'project_imports': 0, 'old_suites_rerun': 0}, ensure_ascii=False))


if __name__ == '__main__':
    main()
