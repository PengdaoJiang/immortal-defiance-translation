"""One read-only installed integration, not complete M3 validation or acceptance."""
from __future__ import annotations

import ast
import copy
import hashlib
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline
from scripts import m3_m2_validation_reuse as reuse


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest().upper()


def write_result(name, value):
    (HERE / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def audit(event, args):
    if event == 'open':
        path, mode, flags = args
        import os
        writing = (isinstance(mode, str) and any(c in mode for c in 'wax+')) or (
            isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
        if writing and not isinstance(path, int) and not Path(path).resolve().is_relative_to(HERE):
            raise RuntimeError('integration refuses writes outside its output directory')


sys.addaudithook(audit)
assert Path(pipeline.__file__).resolve() == ROOT / 'scripts/novel_pipeline.py'
assert Path(reuse.__file__).resolve() == ROOT / 'scripts/m3_m2_validation_reuse.py'
assert sha(reuse.__file__) == '875531D75B1D3E16AA0644D0DE78C81804ECB303FE7127B30033BEE8412093C6'
assert sha(pipeline.__file__) == 'B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A'
source = Path(pipeline.__file__).read_text(encoding='utf-8')
assert hashlib.sha256(source.encode()).hexdigest().upper() == '08E66F0C0D44CC9007F04ED07BBF16E9C5CBD199EB0040E1E28526B0C9C580DD'
clock_start = time.monotonic()
counter_dir = ROOT / 'build/cli-construction/m3-entry-reuse-rework-counter-20261006-v/job-01'
counter = json.loads((counter_dir / 'handoff-locks.json').read_text(encoding='utf-8'))
protected = {ROOT / r['path']: sha(ROOT / r['path']) for r in counter['inputs']}
for r in counter['inputs']:
    if r['path'] != 'scripts/novel_pipeline.py':
        assert protected[ROOT / r['path']] == r['sha256'], r['path']
original_methods = (Path.open, Path.exists, Path.is_file, Path.glob)
*_, corpus, critical = pipeline._current_corpus_for_assembly()
table_errors = []
tables = {name: pipeline._load_nomenclature_table(name, table_errors)
          for name in pipeline.NOMENCLATURE_TABLE_SCHEMAS}
assert not table_errors, table_errors
owners = {row['item_id']: row for row in tables['items']}
snapshot = pipeline.load_json(pipeline.M2_NOMENCLATURE_SNAPSHOT_PATH)
assert critical == snapshot['source_critical_sha256']

# Only loop eligibility is a fixture: no accepted current M3 package exists.
# The actual guard function, actual inputs and exact installed capture nodes
# remain unchanged. No success report or proof is fabricated.
trigger_tables = dict(tables)
trigger_tables['dossiers'] = [dict(item_id='NOM-000005', stage='M3', status='draft',
                                 research_batch_id='INTEGRATION-TRIGGER-ONLY')]
function = next(n for n in ast.parse(source).body
                if isinstance(n, ast.FunctionDef) and n.name == 'validate_nomenclature')
start = next(i for i, n in enumerate(function.body)
             if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'm3_validation_batches'
                                                for t in n.targets))
nodes = function.body[start:start + 4]
assert isinstance(nodes[-1], ast.If)
capture = compile(ast.Module(body=nodes, type_ignores=[]), '<installed exact capture block>', 'exec')
env = dict(pipeline.__dict__)
env.update(item_owners=owners, tables=trigger_tables, external_route=True,
           _chinese_only=False, m3_rows_by_item={'fixture': {'status': 'accepted'}},
           errors=[], critical_sha256=critical,
           effective_m2_snapshot_path=pipeline.M2_NOMENCLATURE_SNAPSHOT_PATH)
assert env['require_m2_external_acceptance_for_m3'] is pipeline.require_m2_external_acceptance_for_m3

# Monitor only this unmodified function's starts; not a guard replacement.
guard_code = pipeline.require_m2_external_acceptance_for_m3.__code__
guard_calls = 0
monitor_id = next(i for i in range(6) if sys.monitoring.get_tool(i) is None)
sys.monitoring.use_tool_id(monitor_id, 'bounded-installed-guard-count')


def on_guard_start(code, offset):
    global guard_calls
    assert code is guard_code
    guard_calls += 1


sys.monitoring.register_callback(monitor_id, sys.monitoring.events.PY_START, on_guard_start)
sys.monitoring.set_local_events(monitor_id, guard_code, sys.monitoring.events.PY_START)
try:
    print('Running the unmodified real M2 guard once.', flush=True)
    exec(capture, env)
    assert guard_calls == 1, guard_calls
    proof_pair = env['m3_m2_reuse']
    assert proof_pair is not None
    proof, scope = proof_pair
    assert (Path.open, Path.exists, Path.is_file, Path.glob) == original_methods
    assert reuse._ACTIVE_READ_SET is None
    manifests = []
    for batch, item_ids in [('M3-N2N4-0078', ['NOM-000101', 'NOM-001836', 'NOM-001840']),
                            ('M3-N2N4-0079', ['NOM-000029', 'NOM-000355', 'NOM-001981'])]:
        actual = pipeline.m3_n2n4_batch_input_manifest_sha256(
            batch, item_ids, item_owners=owners, tables=tables,
            _m2_acceptance_reuse=proof_pair, _current_critical_sha256=critical)
        expected = pipeline.canonical_payload_sha256({
            'schema_version': 1, 'stage': 'M3', 'batch_id': batch,
            'm2_snapshot_sha256': sha(pipeline.M2_NOMENCLATURE_SNAPSHOT_PATH),
            'm2_chinese_projection_sha256': snapshot['chinese_projection_sha256'],
            'item_inputs': [{'item_id': item_id, 'm2_item_subject_sha256': pipeline.nomenclature_item_subject_sha256(
                item_id, 'M2', item_owners=owners, tables=tables)} for item_id in sorted(set(item_ids))]})
        assert actual == expected
        assert guard_calls == 1
        manifests.append({'batch_label': batch, 'actual_item_subset': item_ids, 'manifest_sha256': actual})
    assert all(sha(path) == digest for path, digest in protected.items())
    assert (Path.open, Path.exists, Path.is_file, Path.glob) == original_methods
    write_result('guard-report.json', env['guard_report'])
    write_result('actual-read-set.json', {'dependencies': proof.dependency_signatures.dependencies,
                                        'glob_memberships': proof.dependency_signatures.glob_memberships})
    result = {'status': 'passed', 'real_guard_calls': guard_calls,
              'guard_valid': env['guard_report'].get('valid'),
              'chinese_research_complete': env['guard_report'].get('chinese_research_complete'),
              'critical_sha256': critical, 'source_units': len(corpus.units),
              'chinese_projection_sha256': proof.chinese_projection_sha256,
              'code_locks': proof.code_sha256s,
              'actual_dependency_paths': len(proof.dependency_signatures.dependencies),
              'glob_observations': len(proof.dependency_signatures.glob_memberships),
              'path_methods_restored': True, 'protected_files_unchanged': len(protected),
              'subset_manifests': manifests, 'elapsed_seconds': round(time.monotonic() - clock_start, 3),
              'limits': ['loop eligibility fixture only; real guard and official inputs unchanged',
                         'not full validate_nomenclature, complete package QA or formal assembly',
                         'not literary acceptance; stat metadata-preserving boundary remains']}
    write_result('integration.json', result)
    print(json.dumps(result, ensure_ascii=False), flush=True)
except BaseException as exc:
    write_result('integration-failure.json', {'error': repr(exc), 'real_guard_calls': guard_calls,
                                            'path_methods_restored': (Path.open, Path.exists, Path.is_file, Path.glob) == original_methods})
    raise
finally:
    sys.monitoring.set_local_events(monitor_id, guard_code, 0)
    sys.monitoring.register_callback(monitor_id, sys.monitoring.events.PY_START, None)
    sys.monitoring.free_tool_id(monitor_id)
