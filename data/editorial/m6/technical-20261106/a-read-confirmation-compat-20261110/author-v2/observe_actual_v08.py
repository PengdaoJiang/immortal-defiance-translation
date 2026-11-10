"""One actual pure in-memory reader call. No entry, QA, tree, install or native."""
import argparse
from collections import Counter
import copy
import pathlib
import sys
from unittest import mock

parser = argparse.ArgumentParser()
parser.add_argument('--repository', required=True)
parser.add_argument('--candidate-modules', required=True)
parser.add_argument('--source-index', required=True)
parser.add_argument('--output', required=True)
args = parser.parse_args()
repo = pathlib.Path(args.repository).resolve()
modules = pathlib.Path(args.candidate_modules).resolve()
index = pathlib.Path(args.source_index).resolve()
output = pathlib.Path(args.output).resolve()
assert not output.exists() and not output.is_symlink() and not output.is_relative_to(repo)
prefix = sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix
assert not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
sys.path[:0] = [str(modules), str(repo / 'scripts/optimized_translation')]
import mainline_bridge as b
import combined_adjudication as c
assert pathlib.Path(c.__file__).resolve() == modules / 'combined_adjudication.py'
assert pathlib.Path(b.__file__).resolve() == repo / 'scripts/optimized_translation/mainline_bridge.py'
HEAD = '8e920c4c18c3fbf4d2af878d189175b551b71d22'
INDEX_SHA = '9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca'
A = 'data/editorial/m6/v08/adjudication-939-954-continuation-20261110/'
P = 'data/editorial/m6/v08/read-939-954-continuation-20261110/'
C = 'data/editorial/m6/v08/counter-939-954-continuation-20261110/'
assert index.stat().st_size == 539241 and b.sha(index.read_bytes()) == INDEX_SHA

def identity(path):
    raw = path.read_bytes()
    return {'bytes': len(raw), 'sha256': b.sha(raw)}

before = {}
for directory in (A, P, C):
    for path in (repo / directory).iterdir():
        if path.is_file(): before[str(path.relative_to(repo))] = identity(path)
assert before[A + 'output-locks.json'] == {'bytes': 9613, 'sha256': '86e2a91107e87f6c1366e551147caa26a806410a0ec2a955f4a002af2344ebfe'}
assert before[C + 'output-locks.json'] == {'bytes': 3048, 'sha256': 'b4735e643d9f9ab15a2fceb476eba05b2b4ca265136eca460d6373b254944b24'}
for unit in range(939, 955):
    path = 'translation/en/units/SU-%06d.json' % unit
    before[path] = identity(repo / path)
for path in ('AGENTS.md', 'scripts/optimized_translation/combined_adjudication.py',
             'scripts/optimized_translation/mainline_bridge.py', 'scripts/optimized_translation/scoped_source.py', '.git/index'):
    before[path] = identity(repo / path)
index_before = identity(index)

class ReadOnlySnapshot(b.Snapshot):
    def __init__(self, *args, **kwargs):
        self.git_counts = Counter(); self.paths = []
        super().__init__(*args, **kwargs)

    def git(self, *arguments):
        assert arguments[0] in {'cat-file', 'ls-tree', 'rev-parse'}, arguments
        if arguments[0] == 'ls-tree': assert arguments[2] == HEAD, 'old-tree reader forbidden'
        self.git_counts[arguments[0]] += 1
        return super().git(*arguments)

    def read(self, path):
        assert path not in self.admitted, 'whole admitted source payload read forbidden'
        self.paths.append(path)
        return super().read(path)

snapshot = ReadOnlySnapshot(repo, HEAD, index, INDEX_SHA)
snapshot.unchanged_head()
selected = {}; source_read = c.source.read

def capture_source(*arguments):
    value = source_read(*arguments); selected.update(value)
    return value

with mock.patch.object(c.source, 'read', side_effect=capture_source) as reader, mock.patch.object(c.source, 'qa', side_effect=AssertionError('QA forbidden')) as qa:
    plan, payloads = c.prepare_combined_adjudication(snapshot, A + 'output-locks.json', index, INDEX_SHA)
    assert reader.call_count == 1 and qa.call_count == 0
assert len(plan['components']) == 1 and len(plan['changes']) == 6 and len(payloads) == 6
assert Counter(row['field_kind'] for row in plan['changes']) == Counter(en=6)
assert len(plan['scope_units']) == len(selected['units']) == 16 and len(selected['paragraphs']) == 925
assert plan['role_ids'] == ['/root/advance_translation_m6/adjudicate_v08_939_954',
                            '/root/advance_translation_m6/produce_v08_939_954',
                            '/root/advance_translation_m6/review_v08_939_954']
assert not any(plan[field] for field in ('formal_installation', 'new_approval', 'native_pending_resolution', 'recursive_history_revalidation'))
ai = snapshot.doc(A + 'input-locks.json')
selected_rows = [row for field in ('target_bases', 'source_inputs', 'interfaces') for row in ai[field]]
selected_rows += [row for component in ai['direct_P_C_inputs'] for field in ('producer_inputs', 'counter_inputs') for row in component[field]]
for role in (P, C):
    root = snapshot.doc(role + 'output-locks.json')
    selected_rows += [snapshot.evidence(role + 'output-locks.json'), *root.get('files', root.get('outputs'))]
allowed = {row['path'] for row in selected_rows} | {A + name for name in ('output-locks.json', 'adjudication.md', 'selection.json', 'input-locks.json')}
assert set(snapshot.paths) <= allowed
assert {row['path'] for row in selected_rows} <= {row['path'] for row in plan['direct_inputs']}
expected = {path: copy.deepcopy(snapshot.doc(path)) for path in plan['scope_units']}
for change in snapshot.doc(P + 'changes.json')['changes']:
    parts = change['pointer'].split('/'); assert parts[1] == 'segments' and parts[3] == 'en'
    expected[change['path']]['segments'][int(parts[2])]['en'] = change['after']
for path in plan['scope_units']:
    assert b.strict_json(payloads.get(path, snapshot.read(path))) == expected[path], path
for path, row in before.items(): assert identity(repo / path) == row, path
assert identity(index) == index_before
snapshot.unchanged_head()
assert not any(name in sys.modules for name in ('entry', 'git_install', 'novel_pipeline', 'scripts.novel_pipeline'))
result = {
    'head': HEAD, 'actual_A': snapshot.evidence(A + 'output-locks.json'),
    'candidate_module': identity(modules / 'combined_adjudication.py'),
    'source_index': index_before, 'components': len(plan['components']), 'roles': plan['role_ids'],
    'units': len(plan['scope_units']), 'paragraphs': len(selected['paragraphs']),
    'operations': len(plan['changes']), 'field_counts': dict(Counter(row['field_kind'] for row in plan['changes'])),
    'payload_file_count': len(payloads), 'payload_identities': plan['target_outputs'],
    'source_selected_bytes': selected['read_bytes'], 'source_read_calls': reader.call_count,
    'explicit_A_partition_counts': {field: len(ai[field]) for field in ('target_bases', 'source_inputs', 'interfaces')},
    'direct_producer_input_rows': sum(len(row['producer_inputs']) for row in ai['direct_P_C_inputs']),
    'direct_counter_input_rows': sum(len(row['counter_inputs']) for row in ai['direct_P_C_inputs']),
    'all_explicit_A_inputs_in_plan': True, 'unselected_or_recursive_historical_reads': False,
    'exact_P_after_values_and_every_other_target_field_preserved': True,
    'all_P_C_A_files_16_targets_formal_code_and_index_unchanged': True,
    'read_bytes': snapshot.read_bytes, 'git_read_command_counts': dict(snapshot.git_counts),
    'distinct_snapshot_read_paths': len(set(snapshot.paths)), 'read_paths': sorted(set(snapshot.paths)),
    'pure_reader_calls': 1, 'pipeline_QA_calls': qa.call_count, 'formal_entry_called': False,
    'prepared_tree_or_git_objects_written': False, 'formal_prepare_or_install_pass_claimed': False,
    'native_or_cold_called': False, 'plan_bytes': len(b.canonical(plan)), 'plan_sha256': b.sha(b.canonical(plan)),
    'all_returned_payload_bytes': sum(map(len, payloads.values())), 'prepare_seconds': plan['prepare_seconds'],
    'domain_or_literary_approval_conferred': False,
}
output.write_bytes(b.canonical(result))
print(b.json.dumps(result, ensure_ascii=False, indent=2))
