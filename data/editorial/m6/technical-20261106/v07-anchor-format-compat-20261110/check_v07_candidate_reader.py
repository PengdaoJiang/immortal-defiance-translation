"""Directed, read-only reader-logic regression on the exact real V07 final A.

This invokes only the pure candidate reader in memory, not an entry/prepare
command. No plan, patch bytes, tree, index, refs or formal target are published.
This is a technical test, not literary acceptance or formal QA/installation.
"""
import argparse
import copy
import importlib.util
import pathlib
import subprocess
import sys

p = argparse.ArgumentParser()
p.add_argument('--repo', required=True)
p.add_argument('--index', required=True)
p.add_argument('--output', required=True)
a = p.parse_args()
repo = pathlib.Path(a.repo).resolve()
here = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(here / 'scripts/optimized_translation'), str(repo / 'scripts/optimized_translation')]
import mainline_bridge as b
import combined_adjudication as c

b.need(pathlib.Path(c.__file__).resolve() == here / 'scripts/optimized_translation/combined_adjudication.py', 'candidate module selection')
INDEX_SHA = '9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca'
A_PATH = 'data/editorial/m6/v07/adjudication-660-675-continuation-20261110/output-locks.json'
head = subprocess.check_output(['git', '-C', str(repo), 'rev-parse', 'HEAD'], env=b.safe_git_env()).decode().strip()


class ReadOnlySnapshot(b.Snapshot):
    def git(self, *args):
        b.need(args and args[0] in {'cat-file', 'ls-tree', 'rev-parse'}, 'non-read-only Git forbidden in this test')
        return super().git(*args)


baseline_path = repo / 'scripts/optimized_translation/combined_adjudication.py'
spec = importlib.util.spec_from_file_location('v07_baseline_combined_reader', baseline_path)
baseline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(baseline)
baseline_snapshot = ReadOnlySnapshot(repo, head, a.index, INDEX_SHA)
try:
    baseline.prepare_combined_adjudication(baseline_snapshot, A_PATH, a.index, INDEX_SHA)
except b.Rejected as error:
    baseline_rejection = str(error)
else:
    raise AssertionError('unchanged baseline unexpectedly accepted real V07')
b.need(baseline_rejection == 'complete observed V04 source/base identity fields required', 'expected original reader incompatibility')
snapshot = ReadOnlySnapshot(repo, head, a.index, INDEX_SHA)
plan, patches = c.prepare_combined_adjudication(snapshot, A_PATH, a.index, INDEX_SHA)
b.need(len(plan['components']) == 2 and len(plan['changes']) == 44 and len(plan['scope_units']) == 16, 'whole actual V07 exact candidate coverage')
expected_docs = {path: copy.deepcopy(snapshot.doc(path)) for path in plan['scope_units']}
changes_checked = []
for row in plan['changes']:
    delta = snapshot.doc(row['delta_path'])
    original = delta['changes'][int(row['delta_pointer'].rsplit('/', 1)[1])]
    pointer = b.FIELD.fullmatch(original['pointer'])
    b.need(pointer and pointer[2] == 'en', 'only authorized en pointer')
    index = int(pointer[1])
    b.need(expected_docs[row['path']]['segments'][index]['en'] == original['before'], 'actual exact original before')
    expected_docs[row['path']]['segments'][index]['en'] = original['after']
    b.need(row['source_critical_sha256'].lower() == original['source_anchors'][0]['critical_sha256'].lower(), 'normalized hash retains paragraph meaning')
    b.need(row['base_git_revision_provenance'] == original['base_commit'], 'provenance retained without original rewrite')
    changes_checked.append({'delta_path': row['delta_path'], 'delta_pointer': row['delta_pointer'], 'path': row['path'], 'pointer': row['pointer'], 'source_paragraph_sha256': row['source_critical_sha256'], 'actual_P_after_sha256': b.sha(original['after'].encode())})
for path, expected in expected_docs.items():
    actual = b.strict_json(patches[path]) if path in patches else snapshot.doc(path)
    b.need(actual == expected, 'exact original afters; all non-en fields unchanged')
for flag in ('formal_installation', 'new_approval', 'native_pending_resolution', 'recursive_history_revalidation'):
    b.need(plan[flag] is False, 'no authority or state change')
snapshot.unchanged_head()
result = {
    'format': 'v07-candidate-reader-logic-regression/v1',
    'snapshot_commit': head,
    'candidate_sha256': b.sha(pathlib.Path(c.__file__).read_bytes()),
    'baseline_reader_sha256': b.sha(baseline_path.read_bytes()),
    'baseline_rejection': baseline_rejection,
    'index_sha256': INDEX_SHA,
    'exact_A': snapshot.evidence(A_PATH),
    'exact_component_delta_evidence': [row['change_file'] for row in plan['components']],
    'component_change_counts': [len(row['accepted_change_pointers']) for row in plan['components']],
    'scope_unit_count': len(plan['scope_units']),
    'changed_en_count': len(plan['changes']),
    'unchanged_en_count': sum(len(doc['segments']) for doc in expected_docs.values()) - len(plan['changes']),
    'source_selected_bytes': plan['source_selected_bytes'],
    'in_memory_changed_target_count': len(patches),
    'all_original_afters_exact': True,
    'all_non_en_fields_unchanged': True,
    'normalized_source_hashes_are_paragraph_hashes': True,
    'formal_prepare_command_run': False,
    'formal_plan_or_patch_files_published': False,
    'formal_QA_run': False,
    'formal_install_run': False,
    'repository_or_original_mutated': False,
    'new_literary_acceptance': False,
    'changes': changes_checked,
}
pathlib.Path(a.output).write_bytes(b.canonical(result) + b'\n')
print(b.canonical({key: value for key, value in result.items() if key not in ('changes', 'exact_component_delta_evidence', 'exact_A')}).decode())
