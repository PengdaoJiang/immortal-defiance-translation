"""Independent synthetic review only; no real A, QA, entry, or install.

Loads just the repository's pinned Fixture class, not any old test suite.
Every fixture's P/C/A is synthetic in-memory data. The only disk writes are
synthetic source/index scratch and review artifacts under this directory.
"""
import argparse
import ast
import copy
import difflib
import hashlib
import importlib.util
import json
import os
import pathlib
import sys
import tempfile
from unittest import mock

BASE = 'aeee98bfde3a790a4776111de7f2686fb4bc4719d1c51b89b4fb60bd5daccba7'
CANDIDATE = '0f6a952d370346c0eccf7b54da23c40a3ed5e15185127fd9533d71b06834e073'
MANIFEST = 'bda02a719385fcec4f5875f555a309ef3fd7e70bb7f56383e692e8a678e2ea48'
HERE = pathlib.Path(__file__).resolve().parent
MISSING = object()
NOTE = 'Synthetic independent note\r\n界面 🧭\n'
RESULTS = []
AUDIT_WRITES = []
VIOLATIONS = []


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path, expected, size=None):
    raw = path.read_bytes()
    assert digest(raw) == expected, str(path) + ' SHA256 changed'
    assert size is None or len(raw) == size, str(path) + ' byte count changed'
    return raw


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def audit_path(value, dir_fd=-1):
    if isinstance(value, int):
        return value
    path = pathlib.Path(os.fsdecode(value))
    if not path.is_absolute() and isinstance(dir_fd, int) and dir_fd >= 0:
        path = pathlib.Path(os.readlink("/proc/self/fd/" + str(dir_fd))) / path
    return str(path.resolve())


def path_allowed(value):
    if isinstance(value, int):
        return True
    path = pathlib.Path(os.fsdecode(value)).resolve()
    return path == HERE or path.is_relative_to(HERE)


def audit(event, args):
    writing = []
    if event == 'open':
        path, mode, flags = args
        if (isinstance(mode, str) and any(x in mode for x in 'wax+')) or (isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND)):
            writing.append(path)
    elif event in {'os.mkdir', 'os.remove', 'os.rmdir', 'os.chmod', 'os.chown', 'os.utime', 'os.truncate'}:
        writing.append(audit_path(args[0], args[1] if event in {'os.remove', 'os.rmdir'} else args[2] if len(args) > 2 else -1))
    elif event in {'os.rename', 'os.link', 'os.symlink'}:
        writing.extend([audit_path(args[0], args[2] if len(args) > 2 else -1), audit_path(args[1], args[3] if len(args) > 3 else -1)])
    elif event in {'subprocess.Popen', 'os.system', 'os.posix_spawn', 'socket.connect', 'socket.bind'}:
        VIOLATIONS.append(event)
        raise AssertionError('unexpected external/process action: ' + event)
    for path in writing:
        AUDIT_WRITES.append({'event': event, 'path': os.fsdecode(path) if not isinstance(path, int) else path})
        if not path_allowed(path):
            VIOLATIONS.append({'event': event, 'path': str(path)})
            raise AssertionError('write outside review directory: ' + str(path))


def refresh_target(f):
    row = f.evidence(fixture.TARGET)
    f.ai['target_bases'] = [row]
    for i, component in enumerate(f.components):
        path = 'fixture/' + component['component_id'] + '/P/input-locks.json'
        inputs = f.doc(path)
        inputs['current'] = [row]
        f.put(path, inputs)
        f.selected_edges[i]['producer_inputs'] = [row]
        f.seal_component(i)
    f.seal_a()


def set_changes(f, i, changes):
    path = 'fixture/' + f.components[i]['component_id'] + '/P/changes.json'
    delta = f.doc(path)
    delta.update(changes=changes, change_count=len(changes))
    f.put(path, delta)
    f.components[i]['accepted_change_pointers'] = ['/changes/' + str(j) for j in range(len(changes))]
    f.seal_component(i)


def note_change(f, segment=0, **updates):
    raw = f.doc('fixture/old/P/changes.json')['changes'][0]
    raw.update(pointer='/segments/' + str(segment) + '/notes', field='notes',
               target_segment_id=fixture.UNIT + '-T000' + str(segment + 1),
               source_paragraph_ids=[fixture.UNIT + '-P000' + str(segment + 1)],
               op='add', before_present=False, before=None,
               after_present=True, after=NOTE,
               before_sha256=None, after_sha256=b.sha(NOTE.encode()))
    raw.update(updates)
    return raw


def single_fixture():
    f = fixture.Fixture()
    f.components[:] = f.components[:1]
    f.selected_edges[:] = f.selected_edges[:1]
    f.seal_a()
    return f


def apply_case(label, f, expected_error=None, expected_applications=None, after_check=None):
    frozen = copy.deepcopy(f.data)
    returns = []
    old_apply = b.apply_content_changes
    with mock.patch.object(b, 'apply_content_changes', wraps=old_apply) as applied:
        try:
            value = f.prepare()
            returns.append(value)
        except b.Rejected as exc:
            assert expected_error is not None, label + ': unexpected rejection: ' + str(exc)
            assert expected_error in str(exc), label + ': wrong rejection: ' + str(exc)
            result = {'label': label, 'expected': 'reject', 'result': 'PASS', 'rejection': str(exc)}
        else:
            assert expected_error is None, label + ': unexpectedly accepted'
            plan, patches = value
            assert not plan['formal_installation'] and not plan['new_approval']
            assert not plan['native_pending_resolution'] and not plan['recursive_history_revalidation']
            assert all(not row['native_mutation_supported'] for row in plan['changes'] if row['field_kind'] == 'notes')
            if after_check:
                after_check(plan, b.strict_json(patches[fixture.TARGET]))
            result = {'label': label, 'expected': 'accept', 'result': 'PASS', 'changes': len(plan['changes'])}
    assert f.data == frozen, label + ': synthetic input changed'
    assert not f.git_calls, label + ': unexpected Git operation'
    assert not any(x.startswith('MUST-NOT-READ') for x in f.read_paths)
    if expected_error is not None:
        assert not returns, label + ': rejection leaked a result'
    if expected_applications is not None:
        assert applied.call_count == expected_applications, (label, applied.call_count)
    result['pure_apply_calls'] = applied.call_count
    RESULTS.append(result)


def same_segment_pair(note_first, invalid_after=False):
    f = single_fixture()
    en = f.doc('fixture/old/P/changes.json')['changes'][0]
    en.update(before_sha256=b.sha(en['before'].encode()), after_sha256=b.sha(en['after'].encode()))
    note = note_change(f)
    if invalid_after:
        en['after_sha256'] = '0' * 64
    set_changes(f, 0, [note, en] if note_first else [en, note])
    return f


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--repository', type=pathlib.Path, required=True)
    parser.add_argument('--candidate', type=pathlib.Path, required=True)
    args = parser.parse_args()
    repository, candidate = args.repository.resolve(), args.candidate.resolve()
    scripts = repository / 'scripts/optimized_translation'
    manifest_raw = pin(candidate / 'MANIFEST.json', MANIFEST)
    manifest = json.loads(manifest_raw)
    pin(scripts / 'combined_adjudication.py', BASE)
    candidate_raw = pin(candidate / 'combined_adjudication.py', CANDIDATE)
    before = {}
    for row in manifest['input_pins']:
        path = repository / row['path']
        raw = pin(path, row['sha256'], row['bytes'])
        before[str(path)] = digest(raw)
        if 'git_blob' in row:
            assert hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest() == row['git_blob']
    for row in manifest['artifacts']:
        path = candidate / row['path']
        before[str(path)] = digest(pin(path, row['sha256'], row['bytes']))
    sums = (candidate / 'SHA256SUMS').read_text()
    before[str(candidate / 'SHA256SUMS')] = digest(sums.encode())
    for line in sums.splitlines():
        expected, name = line.split('  ', 1)
        pin(candidate / name, expected)
    before[str(candidate / 'MANIFEST.json')] = digest(manifest_raw)

    # Compare exact source of every top-level function and all text outside the
    # one allowed changed function. No only-AST comparison hides comments/text.
    base_text = (scripts / 'combined_adjudication.py').read_text()
    candidate_text = candidate_raw.decode()
    def structure(text):
        tree = ast.parse(text)
        lines = text.splitlines(keepends=True)
        functions = {node.name: ''.join(lines[node.lineno - 1:node.end_lineno]) for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        selected = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'prepare_combined_adjudication')
        outside = ''.join(lines[:selected.lineno - 1] + lines[selected.end_lineno:])
        return functions, outside
    base_functions, base_outside = structure(base_text)
    candidate_functions, candidate_outside = structure(candidate_text)
    assert set(base_functions) == set(candidate_functions)
    changed = [name for name in base_functions if base_functions[name] != candidate_functions[name]]
    assert changed == ['prepare_combined_adjudication'], changed
    assert base_outside == candidate_outside
    patch = (candidate / 'combined_adjudication.patch').read_text().splitlines()
    new_diff = list(difflib.unified_diff(base_text.splitlines(), candidate_text.splitlines(), lineterm=''))
    assert patch[2:] == new_diff[2:], 'patch does not exactly describe candidate/base'

    # Existing valid recorded suite is inspected and pinned, never executed.
    author_log = json.loads((candidate / 'synthetic-tests.log').read_text().split('\n{', 1)[1].join(['{', '']))
    assert author_log['tests_run'] == 24 and author_log['synthetic_cases'] == 74 and author_log['passed'] is True

    tempfile.tempdir = str(HERE / 'scratch')
    sys.path.insert(0, str(scripts))
    global b, reader, fixture
    import mainline_bridge as b
    reader = load('combined_adjudication', candidate / 'combined_adjudication.py')
    fixture = load('independent_fixture_class_only', scripts / 'test_combined_adjudication.py')
    sys.addaudithook(audit)

    for note_first in (True, False):
        def check_pair(plan, doc):
            assert doc['segments'][0]['en'] == 'First accepted.'
            assert doc['segments'][0]['notes'] == NOTE
            assert doc['segments'][1]['notes'] == 'retained-segment-note'
            assert doc['notes'] == 'retained-unit-note'
            assert len(plan['changes']) == 2
            note = next(row for row in plan['changes'] if row['field_kind'] == 'notes')
            assert note['before_present'] is False and note['before_sha256'] is None
            assert note['after_sha256'] == b.sha(NOTE.encode())
        apply_case('same segment en + note; note_first=' + str(note_first), same_segment_pair(note_first), expected_applications=2, after_check=check_pair)

    # Distinct real-shape components each add a note; the second segment's
    # ordinary existing note is intentionally removed in the synthetic base.
    f = fixture.Fixture()
    doc = f.doc(fixture.TARGET)
    del doc['segments'][1]['notes']
    f.put(fixture.TARGET, doc)
    refresh_target(f)
    for i in (0, 1):
        set_changes(f, i, [note_change(f, i, after=NOTE + str(i), after_sha256=b.sha((NOTE + str(i)).encode()))])
    def check_two(plan, doc):
        assert len(plan['components']) == 2
        assert [s['notes'] for s in doc['segments']] == [NOTE + '0', NOTE + '1']
        assert {r['producer_task_id'] for r in plan['changes']} == {'/root/old_p', '/root/local_p'}
    apply_case('two components with separate genuine missing note adds', f, expected_applications=2, after_check=check_two)

    # Different source fields in one segment must not share any null waiver.
    apply_case('valid note first, later en bad after hash returns no output', same_segment_pair(True, True), 'explicit after_sha256 mismatch', 2)
    f = same_segment_pair(False)
    delta = f.doc('fixture/old/P/changes.json')
    delta['changes'][1]['after_sha256'] = '0' * 64
    set_changes(f, 0, delta['changes'])
    apply_case('valid en first, later note bad hash returns no output', f, 'explicit after_sha256 mismatch', 2)

    # Both aliases are present at once. The new null exception never overrides
    # the independent strict UTF-8 spelling or an after hash contradiction.
    f = single_fixture()
    set_changes(f, 0, [note_change(f, before_utf8_sha256=None)])
    apply_case('null before canonical + null utf8 alias must reject', f, 'explicit before_utf8_sha256 mismatch', 1)
    for bad_field, good_field in (('after_sha256', 'after_utf8_sha256'), ('after_utf8_sha256', 'after_sha256')):
        f = single_fixture()
        set_changes(f, 0, [note_change(f, **{good_field: b.sha(NOTE.encode()).upper(), bad_field: '0' * 64})])
        apply_case('conflicting simultaneous after aliases: ' + bad_field, f, 'explicit ' + bad_field + ' mismatch', 1)
    f = single_fixture()
    set_changes(f, 0, [note_change(f, after_utf8_sha256=b.sha(NOTE.encode()).upper())])
    apply_case('both matching after aliases with typed null-before', f, expected_applications=1)

    # Combined candidate: a good missing add does not convert a second actual
    # present-null, empty-string or nonempty-string note into an absent value.
    for actual in (None, '', 'existing synthetic note'):
        f = single_fixture()
        doc = f.doc(fixture.TARGET)
        doc['segments'][1]['notes'] = actual
        f.put(fixture.TARGET, doc)
        refresh_target(f)
        second = note_change(f, 1, op='replace', before_present=True, before=actual, before_sha256=None)
        set_changes(f, 0, [note_change(f), second])
        apply_case('good add then present note null before hash: ' + repr(actual), f, 'explicit before_sha256 mismatch', 2)

    # Duplicate notes are rejected before the new application/hash logic.
    f = single_fixture()
    change = note_change(f)
    set_changes(f, 0, [change, copy.deepcopy(change)])
    apply_case('duplicate typed add to identical pointer', f, 'duplicate or overlapping changes', 0)

    # A real exact typed add does not waive stale/contradictory source, content
    # selectors, frozen role aliases or direct-edge identities.
    f = single_fixture()
    set_changes(f, 0, [note_change(f, sourceIDs=[fixture.UNIT + '-P0002'])])
    apply_case('typed add conflicting source aliases', f, 'contradictory source ID bindings', 0)
    f = single_fixture()
    set_changes(f, 0, [note_change(f, target=fixture.UNIT + '-T0002')])
    apply_case('typed add conflicting target aliases', f, 'contradictory explicit target binding', 0)
    f = single_fixture()
    set_changes(f, 0, [note_change(f, field='/segments/1/notes')])
    apply_case('typed add conflicting pointer/field aliases', f, 'contradictory change field selector', 0)
    f = single_fixture()
    set_changes(f, 0, [note_change(f)])
    lock_path = 'fixture/old/C/output-locks.json'
    lock = f.doc(lock_path)
    lock['counter_task_id'] = '/root/contradictory_c'
    f.components[0]['counter_output_lock'] = f.put(lock_path, lock)
    f.seal_a()
    apply_case('typed add conflicting C identity aliases', f, 'task identity disagreement', 0)
    f = single_fixture()
    set_changes(f, 0, [note_change(f)])
    f.ai['target_bases'][0]['sha256'] = '0' * 64
    f.seal_a()
    apply_case('typed add stale explicit target base', f, 'selected direct input changed', 0)

    # Exercise failure *after* local pure apply and failure at final unchanged
    # snapshot check; neither may return patches or mutate any source carrier.
    f = single_fixture()
    set_changes(f, 0, [note_change(f)])
    def advanced():
        raise b.Rejected('independent synthetic checkout advanced')
    f.unchanged_head = advanced
    apply_case('end-of-prepare advanced snapshot rejects local note payload', f, 'independent synthetic checkout advanced', 1)

    # All protected originals, including manifest and test logs, remain exact.
    for path, expected in before.items():
        pin(pathlib.Path(path), expected)
    assert not VIOLATIONS, VIOLATIONS
    assert not list((HERE / 'scratch').iterdir()), 'temporary fixture residue'
    summary = {
        'format': 'missing-note-hash-independent-review/v1',
        'reviewer_task_id': '/root/resume_translation_work/review_missing_note_hash',
        'source_sha256': BASE, 'candidate_sha256': CANDIDATE,
        'author_manifest_sha256': MANIFEST,
        'all_author_input_and_artifact_pins_verified': True,
        'protected_originals_rechecked_unchanged': True,
        'changed_top_level_functions': changed,
        'exact_other_functions_and_nonfunction_text_unchanged': True,
        'patch_matches_exact_diff': True,
        'independent_synthetic_cases': len(RESULTS),
        'accepted': sum(r['expected'] == 'accept' for r in RESULTS),
        'rejected': sum(r['expected'] == 'reject' for r in RESULTS),
        'all_passed': True,
        'external_or_out_of_scope_audit_violations': VIOLATIONS,
        'audited_filesystem_mutations': len(AUDIT_WRITES),
        'audit_scope': 'Independent synthetic execution after imports, including temporary file creation and cleanup; all writes restricted to this review directory. No subprocess or socket actions permitted.',
        'author_old_suite_executions': 0,
        'real_A_reads_or_prepares': 0, 'QA_entry_tree_install_or_native_calls': 0,
        'results': RESULTS,
    }
    (HERE / 'RESULTS.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
