"""Read-only actual V12 baseline/candidate probe, no entry, QA or payload writes.

Prints a compact report. All Git calls are restricted to existing read verbs;
source.read authenticates exactly the existing selected ranges once per pass.
"""
import argparse
from collections import Counter
import importlib.util
import json
import pathlib
import sys
from unittest import mock

parser = argparse.ArgumentParser()
parser.add_argument('--repository', required=True)
parser.add_argument('--expected-head', required=True)
parser.add_argument('--candidate', required=True)
parser.add_argument('--source-index', required=True)
args = parser.parse_args()
repo = pathlib.Path(args.repository).resolve()
sys.path.insert(0, str(repo / 'scripts/optimized_translation'))
import mainline_bridge as b
import scoped_source as source

LOCK = 'data/editorial/m6/v12/adjudication-1793-1808-continuation-20261111/output-locks.json'
INDEX_SHA = '9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca'
UNITS = ['SU-%06d' % number for number in range(1793, 1809)]


class ReadOnlySnapshot(b.Snapshot):
    def __init__(self):
        self.git_calls = Counter()
        self.read_paths = set()
        super().__init__(repo, args.expected_head, args.source_index, INDEX_SHA)

    def git(self, *words):
        assert words[0] in ('cat-file', 'ls-tree', 'rev-parse'), words
        self.git_calls[words[0]] += 1
        return super().git(*words)

    def read(self, path):
        assert path not in source.KNOWN_BASIS, 'full source/guard content read forbidden'
        self.read_paths.add(path)
        return super().read(path)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def protected_paths(snapshot):
    root = snapshot.doc(LOCK)
    paths = {LOCK, *[row['path'] for row in root['outputs']]}
    for component in root['candidate']['components']:
        for role in ('producer', 'counter'):
            path = component[role + '_output_lock']['path']
            paths.add(path)
            lock = snapshot.doc(path)
            paths.update(row['path'] for row in lock.get('files', lock.get('outputs')))
    paths.update('translation/en/units/' + unit + '.json' for unit in UNITS)
    return paths


snapshot = ReadOnlySnapshot()
protected = protected_paths(snapshot)
before = {path: b.sha((repo / path).read_bytes()) for path in protected}
report = {'expected_head': args.expected_head, 'final_A': LOCK,
          'source_index_sha256': INDEX_SHA, 'protected_original_and_target_files': len(protected),
          'baseline_module_sha256': b.sha((repo / 'scripts/optimized_translation/combined_adjudication.py').read_bytes()),
          'candidate_module_sha256': b.sha(pathlib.Path(args.candidate).read_bytes())}
original = load('actual_v12_baseline', repo / 'scripts/optimized_translation/combined_adjudication.py')
with mock.patch.object(original.source, 'read', wraps=source.read) as read:
    try:
        original.prepare_combined_adjudication(snapshot, LOCK, args.source_index, INDEX_SHA)
    except b.Rejected as error:
        report['baseline'] = {'rejected': str(error), 'source_range_reads': read.call_count}
    else:
        raise AssertionError('expected unchanged receiver baseline refusal')
assert report['baseline']['rejected'] == 'complete observed V04 source/base identity fields required'
assert report['baseline']['source_range_reads'] == 0

candidate = load('actual_v12_candidate', pathlib.Path(args.candidate))
snapshot = ReadOnlySnapshot()
observed_source = []
source_read = source.read
def capture_source(*arguments, **keywords):
    result = source_read(*arguments, **keywords)
    observed_source.append(result)
    return result
with mock.patch.object(candidate.source, 'read', side_effect=capture_source) as read:
    plan, payloads = candidate.prepare_combined_adjudication(snapshot, LOCK, args.source_index, INDEX_SHA)
    assert read.call_count == 1
    selected_units = read.call_args.args[3]
    assert selected_units == UNITS
paragraphs = {row['paragraph_id']: row for row in observed_source[0]['paragraphs']}
units = {row['source_unit_id']: row for row in observed_source[0]['units']}
assert len(paragraphs) == 879 and len(units) == 16
index = b.strict_json(pathlib.Path(args.source_index).read_bytes())
assert plan['source_selected_bytes'] == sum(index['files'][kind]['ranges'][unit]['bytes']
                                          for kind in index['files'] for unit in UNITS)
# Reconstruct expected whole target documents only from the actual frozen deltas.
expected = {path: snapshot.doc(path) for path in plan['scope_units']}
changed = set()
actual_changes = []
for component in snapshot.doc(LOCK)['candidate']['components']:
    delta = snapshot.doc(component['change_file']['path'])
    for change in delta['changes']:
        index_number = int(change['pointer'].split('/')[2])
        field = change['pointer'].split('/')[3]
        target = expected[change['path']]['segments'][index_number]
        assert (field in target) is change['before_present']
        assert target.get(field) == change['before']
        assert target['source_paragraph_ids'] == change['source_paragraph_ids']
        assert target['target_segment_id'] == change['target_segment_id']
        target[field] = change['after']
        changed.add(change['path'])
        actual_changes.append(change)
assert len(actual_changes) == 8
assert Counter(row['pointer'].split('/')[-1] for row in actual_changes) == {'en': 7, 'notes': 1}
assert len(plan['components']) == 2 and len(plan['changes']) == 8
for path, raw in payloads.items():
    assert b.strict_json(raw) == expected[path], path
assert {row['delta_path'] for row in plan['changes']} == {
    component['change_file']['path'] for component in plan['components']}
assert all(row['historical_base_object_read'] is False for row in plan['changes'])
assert plan['historical_target_provenance'] == []
assert all(plan[flag] is False for flag in ('new_approval', 'formal_installation',
                                          'native_pending_resolution', 'recursive_history_revalidation'))
# Independently inspect the already authenticated captured range result. No
# second source pass, whole-source hash or new source admission is performed.
for change in actual_changes:
    paragraph = paragraphs[change['source_paragraph_ids'][0]]
    unit = units[paragraph['source_unit_id']]
    assert change['source_critical_sha256'].lower() == paragraph['critical_sha256'].lower()
    assert change['source_critical_sha256'].lower() != unit['critical_sha256'].lower()
    assert change['source_line'] == paragraph['source_line']
    assert change['patch_ids'] == paragraph['patch_ids']
notes = [row for row in plan['changes'] if row['field_kind'] == 'notes']
assert len(notes) == 1 and notes[0]['operation'] == 'add' and notes[0]['before_present'] is False
assert notes[0]['before_sha256'] is None and notes[0]['native_mutation_supported'] is False
assert {path: b.sha((repo / path).read_bytes()) for path in protected} == before
snapshot.unchanged_head()
report['candidate'] = {
    'reader_passed': True, 'components': len(plan['components']), 'scope_units': len(plan['scope_units']),
    'changes': len(plan['changes']), 'en_replacements': 7, 'absent_note_additions': 1,
    'changed_target_documents': len(changed), 'in_memory_payloads': len(payloads),
    'exact_payload_semantics_match_frozen_deltas': True,
    'protected_bytes_unchanged': True, 'historical_base_objects_read': 0,
    'source_range_reads': 1, 'source_selected_bytes': plan['source_selected_bytes'],
    'selected_source_units': UNITS, 'selected_source_paragraphs': len(paragraphs),
    'flat_hashes_matching_paragraph_not_unit': len(actual_changes),
    'flat_lines_and_patch_ids_matching_selected_paragraphs': len(actual_changes),
    'git_read_call_counts': dict(snapshot.git_calls),
    'domain_read_bytes': snapshot.read_bytes, 'reader_seconds': plan['prepare_seconds'],
    'QA_calls': 0, 'entry_prepare_calls': 0, 'prepared_directories': 0, 'formal_body_writes': 0,
    'git_writes': 0, 'native_calls': 0, 'cold_or_fullbook_or_full_source_hash_calls': 0,
    'new_literary_approval': False, 'formal_installation': False,
    'note_native_mutation_supported': False}
print(json.dumps(report, ensure_ascii=False, indent=2))
