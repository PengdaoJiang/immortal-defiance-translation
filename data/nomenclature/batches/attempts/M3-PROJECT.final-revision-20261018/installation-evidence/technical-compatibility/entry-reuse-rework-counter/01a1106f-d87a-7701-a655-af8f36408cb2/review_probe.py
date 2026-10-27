"""Independent bounded C. Writes only this job; no full M2 guard or assembly.

Patch parser adapted from the prior locked C probe; tests below are new.
Candidate is imported in full in memory, with __file__ at the formal pipeline.
AST capture-block execution and fabricated proof fixtures are SYNTHETIC.
The one current-corpus reconstruction uses unmodified real repository code.
"""
from __future__ import annotations
import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
import threading
import types
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PJOB = ROOT / 'build/cli-construction/m3-entry-reuse-technical-rework-20261006-q/job-01'
CJOB = ROOT / 'build/cli-construction/m3-entry-reuse-technical-counter-20261006-n/job-01'
PIPELINE = ROOT / 'scripts/novel_pipeline.py'
sys.path.insert(0, str(ROOT))
RESULTS = []
AUDIT_READS = set()

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest().upper()

def local(path):
    if isinstance(path, int):
        return True
    return Path(path).resolve().is_relative_to(HERE)

def audit(event, args):
    if event == 'open':
        path, mode, flags = args
        writing = (isinstance(mode, str) and any(x in mode for x in 'wax+')) or (
            isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
        if writing and not local(path):
            raise RuntimeError('C write outside job refused: ' + str(path))
        if not writing and not isinstance(path, int):
            resolved = Path(path).resolve()
            if resolved.is_relative_to(ROOT) and not resolved.is_relative_to(HERE):
                AUDIT_READS.add(resolved)
    if event in {'os.remove', 'os.rmdir', 'os.mkdir', 'os.chmod', 'os.truncate', 'os.utime'}:
        if not local(args[0]):
            raise RuntimeError('C mutation outside job refused')
    if event == 'os.rename' and not all(local(p) for p in args[:2]):
        raise RuntimeError('C rename outside job refused')

sys.addaudithook(audit)

def strict_patch(source, patch):
    old, lines = source.splitlines(keepends=True), patch.splitlines(keepends=True)
    out, cursor, index, hunks = [], 0, 0, 0
    while index < len(lines):
        match = re.match(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@', lines[index])
        if not match:
            assert index < 2
            index += 1
            continue
        start = int(match[1]) - 1
        assert start >= cursor
        out.extend(old[cursor:start])
        cursor, index = start, index + 1
        counts = [0, 0]
        while index < len(lines) and not lines[index].startswith('@@ '):
            entry = lines[index]
            assert entry[0] in ' +-'
            if entry[0] in ' -':
                assert old[cursor] == entry[1:], (cursor, entry)
                cursor += 1
                counts[0] += 1
            if entry[0] in ' +':
                out.append(entry[1:])
                counts[1] += 1
            index += 1
        assert counts == [int(match[2] or 1), int(match[4] or 1)]
        hunks += 1
    out.extend(old[cursor:])
    return ''.join(out), hunks

def imported(name, source, path):
    mod = types.ModuleType(name)
    mod.__file__ = str(path)
    sys.modules[name] = mod
    exec(compile(source, str(path), 'exec'), mod.__dict__)
    return mod

def reject(fn, kind=ValueError, contains=None):
    try:
        fn()
    except kind as exc:
        if contains:
            assert contains in str(exc), str(exc)
        return str(exc)
    raise AssertionError('required rejection absent')

def add(name, **facts):
    RESULTS.append({'name': name, 'assertions_passed': True, **facts})

plock = json.loads((PJOB / 'handoff-locks.json').read_text(encoding='utf-8'))
locked = {ROOT / e['path']: e['sha256'] for e in plock['inputs']}
locked.update({PJOB / e['path']: e['sha256'] for e in plock['outputs']})
locked[PJOB / 'handoff-locks.json'] = 'FD65120131227D159971394108BAA3E1687549599660EC803B33ED744A53781F'
for path, expected in locked.items():
    assert sha(path) == expected, str(path)
extra = [CJOB / 'handoff-locks.json', CJOB / 'counter-review.md', CJOB / 'review_probe.py',
         CJOB / 'verification-bounded.json', HERE / 'prompt.txt']
before = {p: sha(p) for p in {*locked, *extra}}
source = PIPELINE.read_text(encoding='utf-8')
patched, hunks = strict_patch(source, (PJOB / 'm3-entry-reuse.patch').read_text(encoding='utf-8'))
spec = importlib.util.spec_from_file_location('scripts.m3_m2_validation_reuse', PJOB / 'm3_m2_validation_reuse.py')
reuse = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = reuse
spec.loader.exec_module(reuse)
base = imported('bounded_c_base', source, PIPELINE)
candidate = imported('bounded_c_candidate', patched, PIPELINE)
orig_methods = (Path.open, Path.exists, Path.is_file, Path.glob)

def restored():
    assert (Path.open, Path.exists, Path.is_file, Path.glob) == orig_methods
    assert reuse._ACTIVE_READ_SET is None

old_ast = {n.name: n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef)}
new_ast = {n.name: n for n in ast.parse(patched).body if isinstance(n, ast.FunctionDef)}
changed = sorted(n for n in old_ast if ast.dump(old_ast[n]) != ast.dump(new_ast[n]))
assert changed == ['m3_n2n4_batch_input_manifest_sha256', 'validate_m3_n2n4_batch_artifacts', 'validate_nomenclature']
assert old_ast.keys() == new_ast.keys()
for name in ('assemble_m3_naming_system', 'm3_n2n4_batch_subject_sha256', 'nomenclature_item_subject_sha256'):
    assert ast.dump(old_ast[name]) == ast.dump(new_ast[name])
old_return = next(n for n in old_ast['m3_n2n4_batch_input_manifest_sha256'].body if isinstance(n, ast.Return))
new_return = next(n for n in new_ast['m3_n2n4_batch_input_manifest_sha256'].body if isinstance(n, ast.Return))
assert ast.dump(old_return) == ast.dump(new_return)
add('01_whole_module_patch_and_protocol', hunks=hunks, changed_functions=changed,
    subject_and_assembly_AST_unchanged=True, installed_code_lock_test=False)

fixture = HERE / 'probe-fixtures'
fixture.mkdir(exist_ok=True)
normal = fixture / 'normal.txt'
normal.write_bytes(b'normal\n')
missing = fixture / 'missing.txt'
if missing.exists(): missing.unlink()
rs = reuse.M3M2GuardReadSet()
with rs:
    assert normal.read_text(encoding='utf-8') == 'normal\n'
    assert normal.read_bytes() == b'normal\n'
    assert normal.is_file() and not missing.exists()
    reject(lambda: missing.open('rb'), FileNotFoundError)
binding = rs.freeze()
restored()
assert len(binding.dependencies) == 2
add('02_normal_and_failed_open', dependency_count=2, methods_restored=True)

for exception in (RuntimeError('guard failure'), KeyboardInterrupt()):
    try:
        with reuse.M3M2GuardReadSet():
            normal.read_bytes()
            raise exception
    except type(exception):
        pass
    restored()
outer = reuse.M3M2GuardReadSet()
with outer:
    wrapped = Path.open
    reject(lambda: reuse.M3M2GuardReadSet().__enter__(), reuse.M3M2AcceptanceReuseError, 'nested')
    assert Path.open is wrapped and reuse._ACTIVE_READ_SET is outer
    normal.read_bytes()
outer.freeze()
restored()
add('03_exception_and_distinct_nested_capture', tested=['RuntimeError', 'KeyboardInterrupt', 'new nested collector'], methods_restored=True)

thread_file = fixture / 'thread.txt'
thread_file.write_bytes(b'thread\n')
errors, seen = [], []
def worker_read():
    try:
        seen.append(thread_file.read_bytes())
    except BaseException as exc:
        errors.append(repr(exc))
rs = reuse.M3M2GuardReadSet()
with rs:
    normal.read_bytes()
    thread = threading.Thread(target=worker_read)
    thread.start()
    thread.join(5)
    assert not thread.is_alive()
frozen = rs.freeze()
assert not errors and seen == [b'thread\n']
assert {p for p, _ in frozen.dependencies} == {reuse._path_key(normal)}
restored()
waiting, done = threading.Event(), threading.Event()
second_bindings = []
def worker_capture():
    waiting.set()
    try:
        child = reuse.M3M2GuardReadSet()
        with child: thread_file.read_bytes()
        second_bindings.append(child.freeze())
    except BaseException as exc:
        errors.append(repr(exc))
    finally:
        done.set()
with reuse.M3M2GuardReadSet():
    thread = threading.Thread(target=worker_capture)
    thread.start()
    assert waiting.wait(5) and not done.is_set()
assert done.wait(5)
thread.join(5)
assert not errors and len(second_bindings) == 1
restored()
add('04_threads', other_thread_reads_excluded=True, second_capture_serialized=True, methods_restored=True)

drifts = []
for case in ('edit', 'delete', 'atomic-replace', 'missing-appears', 'during-capture'):
    path = fixture / (case + '.txt')
    if path.exists(): path.unlink()
    if case != 'missing-appears': path.write_bytes(b'before')
    rs = reuse.M3M2GuardReadSet()
    with rs:
        if case == 'missing-appears': assert not path.exists()
        else: path.read_bytes()
        if case == 'during-capture': path.write_bytes(b'changed while guard executes')
    if case == 'during-capture':
        msg = reject(rs.freeze, reuse.M3M2AcceptanceReuseError, 'drifted')
    else:
        frozen = rs.freeze()
        if case == 'delete': path.unlink()
        elif case == 'atomic-replace':
            swap = fixture / 'replacement.txt'
            swap.write_bytes(b'other!')
            os.replace(swap, path)
        else: path.write_bytes(b'ordinary edit or creation')
        msg = reject(lambda: reuse.assert_m3_m2_guard_dependencies_unchanged(frozen), reuse.M3M2AcceptanceReuseError, 'drifted')
    drifts.append({'case': case, 'rejection': msg})
restored()
add('05_real_filesystem_dependency_drift', cases=drifts)

glob_results = []
for case in ('add', 'delete', 'edit', 'early-close'):
    directory = fixture / ('glob-' + case)
    directory.mkdir(exist_ok=True)
    first, second = directory / 'a.jsonl', directory / 'b.jsonl'
    first.write_bytes(b'a')
    if second.exists(): second.unlink()
    rs = reuse.M3M2GuardReadSet()
    with rs:
        if case == 'early-close':
            iterator = directory.glob('*.jsonl')
            next(iterator)
            iterator.close()
        else:
            assert [p.name for p in directory.glob('*.jsonl')] == ['a.jsonl']
    frozen = rs.freeze()
    assert len(frozen.glob_memberships) == 1
    if case == 'delete': first.unlink()
    elif case == 'edit': first.write_bytes(b'changed member')
    else: second.write_bytes(b'b')
    message = reject(lambda: reuse.assert_m3_m2_guard_dependencies_unchanged(frozen), reuse.M3M2AcceptanceReuseError, 'drifted')
    glob_results.append({'case': case, 'rejection': message})
restored()
add('06_glob_members_and_partial_iteration', cases=glob_results)

# One real bounded component invocation. NOT a full M2 acceptance guard.
rs = reuse.M3M2GuardReadSet()
with rs:
    *_, corpus, live_critical = candidate._current_corpus_for_assembly()
live_binding = rs.freeze()
restored()
actual_snapshot = candidate.load_json(candidate.M2_NOMENCLATURE_SNAPSHOT_PATH)
assert live_critical == actual_snapshot['source_critical_sha256']
live_paths = [Path(p).relative_to(ROOT).as_posix() for p, _ in live_binding.dependencies]
for required in ('project.json', '仙逆.txt', 'data/editorial/patches.json'):
    assert required in live_paths
add('07_real_current_corpus_component_once', critical_sha256=live_critical,
    dependencies=live_paths, real_M2_guard=False, source_units=len(corpus.units))

snapshot_path = fixture / 'snapshot.json'
snapshot_path.write_text(json.dumps({'schema_version': 2, 'status': 'captured',
    'source_critical_sha256': live_critical, 'chinese_projection_sha256': 'A' * 64}), encoding='utf-8')
dependency = fixture / 'synthetic-guard-input.txt'
dependency.write_bytes(b'dependency')
tables_errors = []
tables = {name: candidate._load_nomenclature_table(name, tables_errors) for name in candidate.NOMENCLATURE_TABLE_SCHEMAS}
assert not tables_errors
owners = {row['item_id']: row for row in tables['items']}
vn = new_ast['validate_nomenclature']
start = next(i for i,n in enumerate(vn.body) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'm3_validation_batches' for t in n.targets))
capture_nodes = vn.body[start:start + 4]
assert isinstance(capture_nodes[-1], ast.If)
capture_code = compile(ast.Module(body=capture_nodes, type_ignores=[]), '<exact candidate capture block>', 'exec')
guard_calls = []
def synthetic_guard(path):
    guard_calls.append(str(path))
    dependency.read_bytes()
    return {'valid': True, 'chinese_research_complete': True, 'chinese_projection_sha256': 'A' * 64}
def capture(guard=synthetic_guard, critical=live_critical):
    env = dict(candidate.__dict__)
    env.update(item_owners=owners, tables=tables, external_route=True, _chinese_only=False,
        m3_rows_by_item={'test': {'status': 'accepted'}}, errors=[],
        m3_n2n4_batches=lambda *_: [{'batch_id': 'M3-N2N4-TEST'}],
        effective_m2_snapshot_path=snapshot_path, critical_sha256=critical,
        require_m2_external_acceptance_for_m3=guard)
    exec(capture_code, env)
    return env['m3_m2_reuse']
proof, scope = capture()
assert len(guard_calls) == 1
def manifest(mod=candidate, reuse_pair=(proof, scope), critical=live_critical,
             path=snapshot_path, own=owners, tab=tables, batch='M3-N2N4-TEST'):
    kwargs = dict(item_owners=own, tables=tab, m2_snapshot_path=path)
    if reuse_pair is not None:
        kwargs.update(_m2_acceptance_reuse=reuse_pair, _current_critical_sha256=critical)
    return mod.m3_n2n4_batch_input_manifest_sha256(batch, ['NOM-000005'], **kwargs)
with mock.patch.object(candidate, 'require_m2_external_acceptance_for_m3', side_effect=AssertionError('unexpected guard')) as spy:
    hashes = [manifest(batch=f'M3-N2N4-{i:04}') for i in range(80, 84)]
    spy.assert_not_called()
with mock.patch.object(base, 'require_m2_external_acceptance_for_m3', return_value={}):
    expected_hashes = [manifest(base, None, batch=f'M3-N2N4-{i:04}') for i in range(80, 84)]
assert hashes == expected_hashes
assert not hasattr(candidate, 'capture_m3_m2_acceptance_reuse')
assert not hasattr(reuse, 'capture_m3_m2_acceptance_reuse')
add('08_synthetic_capture_block_and_four_actual_manifests', synthetic_guard_calls=1,
    manifest_guard_calls=0, old_protocol_equal=True, hashes=hashes,
    entire_validate_nomenclature_executed=False)

def fail_guard(_): raise candidate.PipelineError('synthetic guard failure')
reject(lambda: capture(fail_guard), candidate.PipelineError, 'guard failure')
reject(lambda: capture(lambda _: {'valid': False}), candidate.PipelineError, 'complete valid report')
reject(lambda: capture(critical='F' * 64), candidate.PipelineError, 'disagree')
with mock.patch.object(candidate, 'require_m2_external_acceptance_for_m3', side_effect=fail_guard) as strict:
    reject(lambda: manifest(reuse_pair=None), candidate.PipelineError, 'guard failure')
    strict.assert_called_once_with(snapshot_path)
restored()
add('09_guard_failure_default_and_current_critical', failed_guard_no_proof=True,
    default_strict_calls=1, mismatching_current_corpus_rejected=True)

controls = []
for label, call in (
    ('dictionary', lambda: manifest(reuse_pair=({'valid': True}, scope))),
    ('scope', lambda: manifest(reuse_pair=(proof, object()))),
    ('critical', lambda: manifest(critical='F' * 64)),
):
    controls.append({'case': label, 'rejection': reject(call, candidate.PipelineError)})
original_snapshot = snapshot_path.read_bytes()
for field, value in (('schema_version', 1), ('schema_version', None), ('status', 'stale')):
    doc = json.loads(original_snapshot)
    doc[field] = value
    snapshot_path.write_text(json.dumps(doc), encoding='utf-8')
    controls.append({'case': f'{field}={value}', 'rejection': reject(manifest, candidate.PipelineError, 'captured schema-v2')})
snapshot_path.write_bytes(original_snapshot)
alternate = fixture / 'alternate-snapshot.json'
alternate.write_bytes(original_snapshot)
controls.append({'case': 'alternate path', 'rejection': reject(lambda: manifest(path=alternate), candidate.PipelineError, 'snapshot path')})
dependency.write_bytes(b'ordinary change after proof')
controls.append({'case': 'actual dependency after proof', 'rejection': reject(manifest, candidate.PipelineError, 'drifted')})
add('10_integrated_manifest_fail_closed', cases=controls)

proof, scope = capture()
english_owners, english_tables = copy.deepcopy(owners), copy.deepcopy(tables)
english_owners['NOM-000005'].update(canonical_owner_id='ENT-0801', research_status='approved')
name = next(r for r in english_tables['name-analysis'] if r['item_id'] == 'NOM-000005')
name.update(pinyin_form='Synthetic English change', recommended_strategy='pinyin', status='approved')
english_tables['english-precedents'].append({**english_tables['english-precedents'][0], 'precedent_id': 'ENPR-999999'})
english_hash = manifest(reuse_pair=(proof, scope), own=english_owners, tab=english_tables)
with mock.patch.object(base, 'require_m2_external_acceptance_for_m3', return_value={}):
    assert english_hash == manifest(base, None, own=english_owners, tab=english_tables)
add('11_normal_candidate_english_and_owner_change', accepted_by_reuse_control=True,
    old_manifest_equal=True, literary_or_full_candidate_acceptance=False)

restored()
after = {p: sha(p) for p in before}
assert before == after
with (HERE / 'stdout.jsonl').open(encoding='utf-8') as handle:
    identity_line = handle.readline().rstrip('\n')
identity = json.loads(identity_line)
assert identity['type'] == 'thread.started'
# Capture only stable repository input reads. Host logs are identity observations.
extra_reads = sorted(p for p in AUDIT_READS if p.is_file() and p.suffix != '.pyc')
input_records = [{'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(p),
    'protected_before_after': p in before} for p in extra_reads]
output = {'schema_version': 1, 'task_id': identity['thread_id'],
    'identity_record': identity_line, 'python': sys.version,
    'P_inputs_verified': len(plock['inputs']), 'P_outputs_verified': len(plock['outputs']),
    'real_full_M2_guard_runs': 0, 'real_current_corpus_component_runs': 1,
    'complete_validate_nomenclature_runs': 0, 'formal_assembly_runs': 0,
    'candidate_normalized_lf_sha256': hashlib.sha256(patched.encode('utf-8')).hexdigest().upper(),
    'results': RESULTS, 'protected_before_after': [
        {'path': p.relative_to(ROOT).as_posix(), 'sha256': before[p], 'unchanged': True}
        for p in sorted(before)], 'actual_repository_read_inputs': input_records}
(HERE / 'verification-bounded.json').write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'checks': len(RESULTS), 'real_M2_guard_runs': 0,
    'real_corpus_component_runs': 1, 'protected_unchanged': len(before),
    'actual_repository_read_inputs': len(input_records), 'critical': live_critical}, ensure_ascii=False))
