"""Read-only independent technical probes; outputs confined to this job."""
import ast
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import sys
import unittest
from unittest import mock

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tests'))
from scripts import novel_pipeline as p

def sha(raw):
    return hashlib.sha256(raw).hexdigest().upper()

old_path = ROOT / 'build/cli-construction/resume-m2-bounded-review-technical-20261004-a/job-02/candidate/scripts/novel_pipeline.py'
projection_script = ROOT / 'scripts/research/translation-preparation/project_tp_no_extra.py'
projection_path = ROOT / 'build/cli-construction/root-m2-tp-no-extra-projection-20261004-b/projection.json'
producer_path = ROOT / 'data/governance/incidents/m2-tp-anchor-compatibility-20261004.producer.md'
spec = importlib.util.spec_from_file_location('reviewed_tp_projection', projection_script)
projection = importlib.util.module_from_spec(spec)
spec.loader.exec_module(projection)
paths = [producer_path, old_path, ROOT / 'scripts/novel_pipeline.py',
         ROOT / 'tests/test_m2_tp_anchor_compatibility.py', projection_script, projection_path]
paths.extend(ROOT / row[0] for row in projection.LOCKS.values())
paths.extend(ROOT / name for name in ['AGENTS.md', 'data/editorial/patches.json',
    'data/governance/task-receipts.tsv', 'data/nomenclature/items.tsv',
    'data/nomenclature/chinese-origins.tsv', 'data/research/sources.tsv',
    'data/nomenclature/manifest.json', 'data/editorial/milestones.json'])
paths.extend([p.GATE_PATH, p.M2_NOMENCLATURE_SNAPSHOT_PATH])
config = p.load_config()
paths.append(ROOT / config['source_path'])
before = {f.relative_to(ROOT).as_posix(): sha(f.read_bytes()) for f in paths}
result = {'read_locks': before}

entries = p.load_json(p._m2_locked_reference(p.M2_EXTERNAL_INPUT_LOCKS[2]))['entries']
untouched = copy.deepcopy(entries)
paragraphs = {row['paragraph_id']: row for row in map(json.loads, (ROOT / projection.LOCKS['paragraphs'][0]).read_text(encoding='utf-8').splitlines())}
assert len(paragraphs) == 120697
selected = []
for entry in entries:
    if 'first_anchor' in entry:
        package = 'first_anchor'
        expected = entry['first_anchor']
    elif 'explicit_su_anchors' in entry:
        package = 'explicit_su_anchors'
        expected = entry['explicit_su_anchors'][0]
    else:
        package = 'body'
        expected = re.findall(r'SU-[0-9]{6}-P[0-9]{4}', entry['body'])[0]
    actual = p.m2_external_tp_anchor(entry)
    assert actual == expected and actual in paragraphs
    selected.append({'id': entry['id'], 'packaging': package, 'anchor': actual,
                     'record_sha256': p.canonical_payload_sha256(entry),
                     'current_paragraph_sha256': sha(paragraphs[actual]['zh_critical'].encode('utf-8'))})
assert entries == untouched
counts = {key: sum(row['packaging'] == key for row in selected) for key in ['first_anchor', 'explicit_su_anchors', 'body']}
assert counts == {'first_anchor': 382, 'explicit_su_anchors': 33, 'body': 12}
old_ast = ast.parse(old_path.read_text(encoding='utf-8'))
old_fn = next(node for node in old_ast.body if isinstance(node, ast.FunctionDef) and node.name == 'm2_external_input_census')
namespace = vars(p).copy()
exec(compile(ast.Module(body=[old_fn], type_ignores=[]), str(old_path), 'exec'), namespace)
old_census = namespace['m2_external_input_census']({})
new_census = p.m2_external_input_census({})
assert set(old_census) == set(new_census)
changed = [key for key in old_census if old_census[key] != new_census[key]]
assert changed == [f'TP-{n:03}' for n in range(383, 428)]
for key in changed:
    assert old_census[key]['anchor'] is None
    assert {k: v for k, v in old_census[key].items() if k != 'anchor'} == {k: v for k, v in new_census[key].items() if k != 'anchor'}
result['pool'] = {'counts': counts, 'current_paragraphs': len(paragraphs), 'census_inputs': len(new_census),
                  'only_changed_census_inputs': changed, 'input_records_unchanged': entries == untouched,
                  'explicit_nulls_in_real_pool': [e['id'] for e in entries if any(k in e and e[k] is None for k in ('first_anchor', 'explicit_su_anchors'))],
                  'selected_anchors': selected}

cases = {
    'null_first_with_body': {'first_anchor': None, 'body': 'SU-000001-P0001'},
    'null_first_with_list': {'first_anchor': None, 'explicit_su_anchors': ['SU-000002-P0001']},
    'null_list_with_body': {'explicit_su_anchors': None, 'body': 'SU-000001-P0001'},
    'empty_first_with_body': {'first_anchor': '', 'body': 'SU-000001-P0001'},
    'empty_list_with_body': {'explicit_su_anchors': [], 'body': 'SU-000001-P0001'},
    'no_anchor': {'body': 'no anchor'},
    'absent_fields_body': {'body': 'SU-000001-P0001'},
}
result['edge_cases'] = {}
for label, entry in cases.items():
    try:
        result['edge_cases'][label] = {'returned': p.m2_external_tp_anchor(entry)}
    except p.PipelineError as exc:
        result['edge_cases'][label] = {'rejected': str(exc)}

generated = projection.project()
saved = json.loads(projection_path.read_text(encoding='utf-8'))
serialized = (json.dumps(generated, ensure_ascii=False, indent=2) + '\n').replace('\n', '\r\n').encode('utf-8')
assert saved == generated and serialized == projection_path.read_bytes()
early_text = (ROOT / projection.LOCKS['early_review'][0]).read_text(encoding='utf-8')
late_text = (ROOT / projection.LOCKS['late_review'][0]).read_text(encoding='utf-8')
early_rows = re.findall(r'^\| (N\d{2}) \| (.*?) \| (.*?) \|$', early_text, re.M)
late_rows = re.findall(r'^\| (TP-\d{3}) \| 保留 \| (.*?) \|$', late_text, re.M)
assert len(early_rows) == 7 and len(late_rows) == 131
early_ids = []
for group, (label, members, reason) in zip(saved['dispositions'][:7], early_rows, strict=True):
    ids = re.findall(r'TP-\d{3}', members)
    assert group['input_ids'] == ids and group['rationale'] == reason
    early_ids.extend(ids)
late_ids = [key for key, _ in late_rows]
late_group = saved['dispositions'][7]
assert late_group['input_ids'] == late_ids
assert late_group['rationale'] == '；'.join(key + '：' + reason for key, reason in late_rows)
ids = [key for group in saved['dispositions'] for key in group['input_ids']]
assert len(early_ids) == 93 and len(ids) == len(set(ids)) == 224
assert all(re.fullmatch(r'TP-[0-9]{3}', key) for key in ids)
remaining = saved['remaining_screened_tp_ids']
assert len(remaining) == 203 and set(remaining).isdisjoint(ids)
assert set(remaining) | set(ids) == {e['id'] for e in entries}
by_id = {row['id']: row for row in selected}
for group, prior_check in zip(saved['dispositions'], saved['actual_prior_checks'], strict=True):
    expected_anchors = {by_id[key]['anchor']: by_id[key]['current_paragraph_sha256'] for key in group['input_ids']}
    assert {row['anchor']: row['sha256'] for row in group['local_anchors']} == expected_anchors
    assert prior_check == {'group_id': group['group_id'], 'checked_input_ids': group['input_ids']}
    refs = {ref['path']: ref['sha256'] for ref in group['evidence']}
    for kind in ('adjudication', 'migration', 'tp_json', 'tp_readable'):
        path, lock = projection.LOCKS[kind]
        assert refs[path] == lock
interfaces = {'TP-264': 'G05', 'TP-309': 'G16', 'TP-311': 'G05', 'TP-316': 'G05',
              'TP-352': 'R13', 'TP-365': 'G21', 'TP-367': 'G23', 'TP-404': 'G26', 'TP-406': 'G26'}
for key, interface in interfaces.items():
    assert interface in dict(late_rows)[key]
assert '当前战星野' in dict(late_rows)['TP-228']
assert 'TP-327' in remaining
result['projection'] = {'identical_reproduction_sha256': sha(serialized), 'counts': saved['counts'],
                        'ids_unique_and_standard': True, 'same_members_and_exact_reasons_as_C': True,
                        'local_current_hashes_exact': True, 'C_A_migration_refs_retained': True,
                        'explicit_late_shared_interfaces': interfaces,
                        'TP_327_is_outside_this_fragment': True}

# Limit fixture output paths at process scope without changing any test file.
area = JOB / 'test-fixtures'
area.mkdir(exist_ok=True)
default_area = ROOT / 'build/test-m2-external-route'
real_mkdir = Path.mkdir
def confined_mkdir(path, *args, **kwargs):
    if path.resolve() == default_area.resolve():
        return real_mkdir(area, *args, **kwargs)
    return real_mkdir(path, *args, **kwargs)
with mock.patch.object(Path, 'mkdir', confined_mkdir):
    import test_m2_external_route as fixtures
fixtures.TEST_AREA = area
names = ['test_m2_tp_anchor_compatibility', 'test_m2_external_route', 'test_m2_external_foundation', 'test_m2_bounded_review']
suite = unittest.TestLoader().loadTestsFromNames(names)
with (JOB / 'tests-56.log').open('w', encoding='utf-8') as stream:
    test_result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
result['tests'] = {'modules': names, 'run': test_result.testsRun, 'failures': len(test_result.failures),
                   'errors': len(test_result.errors), 'skipped': len(test_result.skipped), 'successful': test_result.wasSuccessful(),
                   'fixture_root': str(area)}
after = {f.relative_to(ROOT).as_posix(): sha(f.read_bytes()) for f in paths}
assert before == after
result['checked_inputs_unchanged_after_probes'] = True
(JOB / 'probe-results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({k: v for k, v in result.items() if k not in {'read_locks', 'pool'}}, ensure_ascii=False))
print(json.dumps({k: v for k, v in result['pool'].items() if k != 'selected_anchors'}, ensure_ascii=False))
raise SystemExit(0 if test_result.wasSuccessful() else 1)
