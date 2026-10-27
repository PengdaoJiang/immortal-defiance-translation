"""Independent bounded technical C probes; no real full M2 guard is executed.

The frozen patch is strictly applied in memory to the locked root source. The
entire resulting module is compiled/imported, not just copied function bodies.
__file__ stays at the root source so existing repository constants resolve
normally; therefore this is NOT an installed-candidate code-lock validation.
Synthetic guards and read-only in-memory file overlays are explicitly reported.
All results are printed; this script writes no files.
"""
from __future__ import annotations

import ast
import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import sys
import types
from unittest import mock

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PJOB = ROOT / 'build/cli-construction/m3-entry-reuse-technical-producer-20261006-k/job-01'
PIPELINE = ROOT / 'scripts/novel_pipeline.py'
sys.path.insert(0, str(ROOT))
RESULTS = []


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def strict_patch(source, patch):
    old = source.splitlines(keepends=True)
    lines = patch.splitlines(keepends=True)
    out, cursor, index, hunks = [], 0, 0, 0
    while index < len(lines):
        line = lines[index]
        match = re.match(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@', line)
        if not match:
            assert index < 2, (index, line)
            index += 1
            continue
        start = int(match[1]) - 1
        assert start >= cursor
        out.extend(old[cursor:start])
        cursor, index = start, index + 1
        old_count = new_count = 0
        while index < len(lines) and not lines[index].startswith('@@ '):
            entry = lines[index]
            assert entry[0] in ' +-'
            if entry[0] in ' -':
                assert old[cursor] == entry[1:], (cursor + 1, old[cursor], entry)
                cursor += 1
                old_count += 1
            if entry[0] in ' +':
                out.append(entry[1:])
                new_count += 1
            index += 1
        assert old_count == int(match[2] or 1)
        assert new_count == int(match[4] or 1)
        hunks += 1
    out.extend(old[cursor:])
    return ''.join(out), hunks


def imported(name, source, path):
    mod = types.ModuleType(name)
    mod.__file__ = str(path)
    sys.modules[name] = mod
    exec(compile(source, str(path), 'exec'), mod.__dict__)
    return mod


def deny_writes(event, args):
    if event == 'open':
        _, mode, flags = args
        if (isinstance(mode, str) and any(c in mode for c in 'wax+')) or (
            isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND)
        ):
            raise RuntimeError('C probe forbids filesystem writes')
    if event in {'os.remove', 'os.rename', 'os.rmdir', 'os.mkdir', 'os.chmod', 'os.truncate'}:
        raise RuntimeError('C probe forbids filesystem mutations')


sys.addaudithook(deny_writes)
plock = json.loads((PJOB / 'handoff-locks.json').read_text(encoding='utf-8'))
locked = [(ROOT / e['path'], e['sha256']) for e in plock['inputs']]
locked += [(PJOB / e['path'], e['sha256']) for e in plock['outputs']]
locked += [(PJOB / 'handoff-locks.json', '5C632CBE59F34E56F7C39B76AF62036BDBF74CDD131FCC6FEA19AD268AF0CF19')]
for path, expected in locked:
    assert sha(path) == expected, str(path)

extra = [ROOT / 'project.json', ROOT / '仙逆.txt', ROOT / 'data/editorial/patches.json',
         ROOT / 'scripts/pipeline_governance.py', ROOT / 'scripts/m2_recall_projection.py',
         ROOT / 'scripts/m2_recovery_successor.py', ROOT / 'data/nomenclature/manifest.json',
         ROOT / 'data/research/sources.tsv']
extra += sorted((ROOT / 'data/nomenclature').glob('*.tsv'))
extra += sorted((ROOT / 'data/termbase').glob('*.tsv'))
protected = sorted({p.resolve() for p, _ in locked} | {p.resolve() for p in extra})
before = {p: sha(p) for p in protected}

source = PIPELINE.read_text(encoding='utf-8')
patched, hunk_count = strict_patch(source, (PJOB / 'm3-entry-reuse.patch').read_text(encoding='utf-8'))
spec = importlib.util.spec_from_file_location('scripts.m3_m2_validation_reuse', PJOB / 'm3_m2_validation_reuse.py')
reuse = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = reuse
spec.loader.exec_module(reuse)
base = imported('review_base_pipeline', source, PIPELINE)
candidate = imported('review_candidate_pipeline', patched, PIPELINE)

table_errors = []
tables = {n: candidate._load_nomenclature_table(n, table_errors) for n in candidate.NOMENCLATURE_TABLE_SCHEMAS}
assert not table_errors, table_errors
owners = {row['item_id']: row for row in tables['items']}
snapshot_path = candidate.M2_NOMENCLATURE_SNAPSHOT_PATH
snapshot = candidate.load_json(snapshot_path)
critical = snapshot['source_critical_sha256']
report_double = {'valid': True, 'chinese_research_complete': True,
                 'chinese_projection_sha256': snapshot['chinese_projection_sha256']}
item_ids = ['NOM-000005']


def add(name, **observations):
    RESULTS.append({'name': name, 'assertions_passed': True, **observations})


def manifest(mod=candidate, proof=None, scope=None, own=None, tab=None, batch='M3-N2N4-0080'):
    kwargs = dict(item_owners=owners if own is None else own,
                  tables=tables if tab is None else tab, m2_snapshot_path=snapshot_path)
    if proof is not None:
        kwargs['_m2_acceptance_reuse'] = (proof, scope)
    return mod.m3_n2n4_batch_input_manifest_sha256(batch, item_ids, **kwargs)


def capture(guard, scope, own=None, tab=None):
    return candidate.capture_m3_m2_acceptance_reuse(
        guard, snapshot_path=snapshot_path, pipeline_path=PIPELINE,
        critical_sha256=critical, scope=scope,
        input_projection=candidate.m3_n2n4_m2_input_projection(
            owners if own is None else own, tables if tab is None else tab))


def must_raise(fn, error, contains):
    try:
        fn()
    except error as exc:
        assert contains in str(exc), str(exc)
        return str(exc)
    raise AssertionError('expected rejection did not occur')


base_ast = {n.name: n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef)}
new_ast = {n.name: n for n in ast.parse(patched).body if isinstance(n, ast.FunctionDef)}
changed = sorted(n for n in base_ast if ast.dump(base_ast[n]) != ast.dump(new_ast[n]))
assert changed == ['m3_n2n4_batch_input_manifest_sha256', 'validate_m3_n2n4_batch_artifacts', 'validate_nomenclature']
assert sorted(set(new_ast) - set(base_ast)) == ['m3_n2n4_m2_input_projection']
add('01_full_candidate_import_and_diff_boundary', hunk_count=hunk_count,
    changed_functions=changed, whole_module_imported=True, tables_loaded=len(tables), items_loaded=len(owners),
    subject_functions_unchanged=True, formal_assembly_ast_unchanged=True,
    guard_report_keys_match=True)

strict_guard = mock.Mock(return_value=report_double)
with mock.patch.object(candidate, 'require_m2_external_acceptance_for_m3', strict_guard):
    digest = manifest()
strict_guard.assert_called_once_with(snapshot_path)
with mock.patch.object(base, 'require_m2_external_acceptance_for_m3', return_value=report_double):
    assert digest == manifest(base)
failure = candidate.PipelineError('synthetic current guard rejection')
with mock.patch.object(candidate, 'require_m2_external_acceptance_for_m3', side_effect=failure):
    must_raise(manifest, candidate.PipelineError, 'synthetic current guard rejection')
add('02_default_manifest_strict_and_hash_compatibility', manifest_sha256=digest, guard_calls=1,
    guard='synthetic replacement at real guard symbol', failure_propagated=True)

scope = object()
guard = mock.Mock(return_value=report_double)
proof = capture(guard, scope)
with mock.patch.object(candidate, 'require_m2_external_acceptance_for_m3', side_effect=AssertionError('unexpected guard call')):
    for number in range(4):
        current = manifest(proof=proof, scope=scope, batch=f'M3-N2N4-{80 + number:04}')
        with mock.patch.object(base, 'require_m2_external_acceptance_for_m3', return_value=report_double):
            assert current == manifest(base, batch=f'M3-N2N4-{80 + number:04}')
guard.assert_called_once()
add('03_four_integrated_manifests_reuse_once', synthetic_capture_guard_calls=guard.call_count,
    integrated_manifest_guard_calls=0, manifest_protocol_equal_to_base=True)

fake_error = must_raise(lambda: manifest(proof={'valid': True}, scope=scope), candidate.PipelineError, 'internally minted')
with mock.patch.object(candidate, 'require_m2_external_acceptance_for_m3', side_effect=AssertionError('real guard must not run')) as real_guard:
    fabricated = capture(lambda path: report_double, scope)
    fabricated_hash = manifest(proof=fabricated, scope=scope)
    assert fabricated_hash == digest
    real_guard.assert_not_called()
add('04_factory_accepts_self_asserted_report', blocking_finding='F1', direct_dictionary_rejected=fake_error,
    public_factory_lambda_accepted=True, actual_guard_calls=0, manifest_sha256=fabricated_hash)

real_open = Path.open


def overlay_open(overrides):
    def opened(path, mode='r', *args, **kwargs):
        key = path.resolve()
        if key not in overrides:
            return real_open(path, mode, *args, **kwargs)
        assert 'r' in mode and not any(c in mode for c in 'wa+'), mode
        raw = overrides[key]
        return io.BytesIO(raw) if 'b' in mode else io.StringIO(raw.decode(kwargs.get('encoding') or 'utf-8'))
    return opened


dependency_paths = [ROOT / 'data/editorial/gate.json', ROOT / 'data/governance/task-receipts.tsv',
                    ROOT / 'data/research/sources.tsv', ROOT / 'data/editorial/patches.json',
                    ROOT / 'data/nomenclature/items.tsv', ROOT / 'data/nomenclature/manifest.json',
                    ROOT / 'data/nomenclature/dossiers.tsv']
drifts = []
for path in dependency_paths:
    initial = path.read_bytes()
    calls = []
    def dependency_guard(arg, dependency=path, expected=initial):
        calls.append(str(arg))
        if dependency.read_bytes() != expected:
            raise candidate.PipelineError('synthetic dependency guard detects drift')
        return report_double
    local_scope = object()
    local_proof = capture(dependency_guard, local_scope)
    with mock.patch.object(Path, 'open', overlay_open({path.resolve(): initial + b'\nC-DRIFT\n'})):
        with mock.patch.object(candidate, 'require_m2_external_acceptance_for_m3', dependency_guard):
            accepted = manifest(proof=local_proof, scope=local_scope)
            assert accepted == digest
            assert len(calls) == 1
            must_raise(manifest, candidate.PipelineError, 'detects drift')
            assert len(calls) == 2
    drifts.append(path.relative_to(ROOT).as_posix())
add('05_omitted_dependency_and_loaded_table_drift', blocking_finding='F2',
    simulated_changed_paths=drifts, reused_manifests_accepted=len(drifts), strict_manifests_rejected=len(drifts),
    mode='real input bytes with in-memory read overlays; dependency-check guard double, NOT real full M2 guard')

captured_projection = candidate.m3_n2n4_m2_input_projection(owners, tables)
changed_dossiers = copy.deepcopy(tables)
m2_row = next(row for row in changed_dossiers['dossiers'] if row['stage'] == 'M2' and row['status'] != 'superseded')
m2_row['dossier_path'] += '.changed'
assert candidate.m3_n2n4_m2_input_projection(owners, changed_dossiers) == captured_projection
seen_critical = []
original_require = candidate.require_or_reuse_m3_m2_acceptance
def trace_require(*args, **kwargs):
    seen_critical.append(kwargs['critical_sha256'])
    return original_require(*args, **kwargs)
with mock.patch.object(candidate, 'require_or_reuse_m3_m2_acceptance', trace_require):
    assert manifest(proof=proof, scope=scope) == digest
assert seen_critical == [snapshot['source_critical_sha256']]
add('06_projection_omits_M2_dossiers_and_manifest_uses_snapshot_critical', blocking_finding='F2',
    M2_dossier_changed_without_witness_change=m2_row['dossier_id'], forwarded_critical=seen_critical[0],
    current_corpus_rebuilt=False, live_dependency_provider_available=False)

downgraded = dict(snapshot, schema_version=1)
raw_downgrade = json.dumps(downgraded, ensure_ascii=False).encode('utf-8')
with mock.patch.object(Path, 'open', overlay_open({snapshot_path.resolve(): raw_downgrade})):
    with mock.patch.object(candidate, 'require_m2_external_acceptance_for_m3', side_effect=AssertionError('guard must not run')) as guard_spy:
        downgrade_hash = manifest(proof=proof, scope=scope)
        assert re.fullmatch('[0-9A-F]{64}', downgrade_hash)
        guard_spy.assert_not_called()
    must_raise(lambda: original_require(lambda p: report_double, proof=proof, scope=scope,
               snapshot_path=snapshot_path, pipeline_path=PIPELINE, critical_sha256=critical,
               input_projection=captured_projection), reuse.M3M2AcceptanceReuseError, 'schema v2')
add('07_schema_downgrade_skips_existing_proof_check', blocking_finding='F3', integrated_manifest_accepted=True,
    helper_called_directly_rejects=True, changed_manifest_sha256=downgrade_hash,
    proof_was_minted_against_schema_2=True)

changed_owners = copy.deepcopy(owners)
changed_owners['NOM-000005']['zh_form'] += 'C'
must_raise(lambda: manifest(proof=proof, scope=scope, own=changed_owners), candidate.PipelineError, 'input projection')
must_raise(lambda: manifest(proof=proof, scope=object()), candidate.PipelineError, 'another validation call')
raw_changed = json.dumps(dict(snapshot, notes=snapshot['notes'] + 'C'), ensure_ascii=False).encode('utf-8')
with mock.patch.object(Path, 'open', overlay_open({snapshot_path.resolve(): raw_changed})):
    must_raise(lambda: manifest(proof=proof, scope=scope), candidate.PipelineError, 'snapshot')
must_raise(lambda: capture(lambda p: {'valid': False, 'chinese_research_complete': False}, object()),
           reuse.M3M2AcceptanceReuseError, 'did not pass')
add('08_existing_fail_closed_controls', live_passed_rows_changed_rejected=True,
    other_scope_rejected=True, schema_2_snapshot_content_drift_rejected=True, failed_guard_rejected=True)

english_owners, english_tables = copy.deepcopy(owners), copy.deepcopy(tables)
english_owners['NOM-000005']['canonical_owner_id'] = 'ENT-0801'
english_owners['NOM-000005']['research_status'] = 'approved'
english_name = next(row for row in english_tables['name-analysis'] if row['item_id'] == 'NOM-000005')
english_name.update(pinyin_form='C synthetic candidate', recommended_strategy='pinyin', status='approved')
english_scope = object()
english_proof = capture(lambda p: report_double, english_scope, english_owners, english_tables)
with mock.patch.object(candidate, 'require_m2_external_acceptance_for_m3', side_effect=AssertionError('unexpected guard call')):
    english_hash = manifest(proof=english_proof, scope=english_scope, own=english_owners, tab=english_tables)
with mock.patch.object(base, 'require_m2_external_acceptance_for_m3', return_value=report_double):
    assert english_hash == manifest(base, own=english_owners, tab=english_tables)
add('09_prepared_english_candidate_not_rejected_by_reuse', scope='prepared before capture, one synchronous scope',
    no_full_candidate_acceptance=True, input_manifest_equal_to_base=True)

after = {p: sha(p) for p in protected}
assert before == after
identity = json.loads((HERE / 'stdout.jsonl').open(encoding='utf-8').readline())
assert identity['type'] == 'thread.started'
print(json.dumps({'schema_version': 1, 'task_id': identity['thread_id'],
    'recommendation': 'rework-required', 'real_full_M2_guard_executions': 0,
    'formal_assembly_executions': 0, 'file_writes': 0,
    'candidate_source_normalized_lf_sha256': hashlib.sha256(patched.encode('utf-8')).hexdigest().upper(),
    'P_declared_inputs_and_outputs_verified': len(locked) - 1,
    'results': RESULTS, 'protected_before_after': [
        {'path': p.relative_to(ROOT).as_posix(), 'before_sha256': before[p], 'after_sha256': after[p], 'unchanged': True}
        for p in protected]}, ensure_ascii=False, indent=2))
