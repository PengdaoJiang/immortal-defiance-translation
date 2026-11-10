"""Read the exact actual A into an in-memory plan/bytes, never formal prepare/QA."""
import argparse
from collections import Counter
import hashlib
import json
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
assert not output.exists() and not output.is_symlink()
assert not output.is_relative_to(repo)
prefix = sys._xoptions.get('pycache_prefix')
assert sys.flags.dont_write_bytecode and '-B' in sys.orig_argv and prefix
assert not pathlib.Path(prefix).exists() and not pathlib.Path(prefix).is_symlink()
sys.path[:0] = [str(modules), str(repo / 'scripts/optimized_translation')]
import mainline_bridge as b
import combined_adjudication as c
assert pathlib.Path(c.__file__).resolve() == modules / 'combined_adjudication.py'
assert pathlib.Path(b.__file__).resolve() == repo / 'scripts/optimized_translation/mainline_bridge.py'

HEAD = 'ebeb1e88a76b5088b9d53142773bc9957bde04f2'
INDEX_SHA = '9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca'
ROOT = 'data/editorial/m6/v08/adjudication-907-922-continuation-20261110/output-locks.json'
P = 'data/editorial/m6/v08/read-907-922-continuation-20261110/'
C = 'data/editorial/m6/v08/counter-907-922-continuation-20261110/output-locks.json'
PINS = {
    ROOT: (10466, 'd30bf04ce1dbc8175ea2b9f03b701fa9933b4933eb1f330c8ded22b4d8a8179e'),
    P + 'output-locks.json': (7875, '7ff29d3cd7bea3bf9aa4882153e35518b8f01e0d0988628bc3e144f0ccd687fa'),
    C: (8414, 'fbe21cf7e9668becb9e37f6c34fe13c0739b41138e364d1a76581f8b2918c6ea'),
    P + 'title-change.json': (2063, '47215ddf8993b7037cc2495633f18d0bceadfa3bf589a07f7400b9ffed0f8647'),
    'scripts/optimized_translation/combined_adjudication.py': (37567, '3a30fa26714900b85e49bbfecc82c1d65d00d10b3704e9a81e56b1b2acabd9c0'),
}
assert index.stat().st_size == 539241 and b.sha(index.read_bytes()) == INDEX_SHA
before = {}
for path, (size, digest) in PINS.items():
    raw = (repo / path).read_bytes()
    assert (len(raw), b.sha(raw)) == (size, digest), path
    before[path] = raw
for unit in range(907, 923):
    path = 'translation/en/units/SU-%06d.json' % unit
    before[path] = (repo / path).read_bytes()


class ReadOnlySnapshot(b.Snapshot):
    git_commands = Counter()

    def git(self, *arguments):
        assert arguments[0] in {'cat-file', 'ls-tree', 'rev-parse'}, arguments
        self.git_commands[arguments[0]] += 1
        return super().git(*arguments)


snapshot = ReadOnlySnapshot(repo, HEAD, index, INDEX_SHA)
snapshot.unchanged_head()
selected = {}
source_read = c.source.read


def capture_source(*arguments):
    result = source_read(*arguments)
    selected.update(result)
    return result


with mock.patch.object(c.source, 'read', side_effect=capture_source) as reader, \
     mock.patch.object(c.source, 'qa', side_effect=AssertionError('pipeline QA forbidden')) as qa:
    plan, payloads = c.prepare_combined_adjudication(snapshot, ROOT, index, INDEX_SHA)
    assert reader.call_count == 1 and qa.call_count == 0

assert len(plan['changes']) == 15
assert Counter(row['field_kind'] for row in plan['changes']) == Counter(en=13, notes=1, chapter_title_en=1)
assert len(plan['scope_units']) == 16 and len(selected['units']) == 16 and len(selected['paragraphs']) == 908
assert plan['formal_installation'] is False and plan['new_approval'] is False
title_change = snapshot.doc(P + 'title-change.json')['changes'][0]
heading = next(row for row in selected['units'] if row['source_unit_id'] == 'SU-000912')
assert title_change['patch_ids'] == heading['patch_ids'] == []
body = snapshot.doc(P + 'changes.json')['changes']
note = next(row for row in body if row['pointer'] == '/segments/53/notes')
assert note['path'] == 'translation/en/units/SU-000914.json'
assert b.strict_json(payloads[note['path']])['segments'][53]['notes'] == note['after']
assert b.strict_json(payloads[title_change['path']])['chapter_title_en'] == title_change['after']
for path, raw in before.items():
    assert (repo / path).read_bytes() == raw, path
snapshot.unchanged_head()
assert 'scripts.novel_pipeline' not in sys.modules
assert 'entry' not in sys.modules and 'git_install' not in sys.modules
result = {
    'scope': 'Exact actual A reader constructed an in-memory plan and payload bytes only.',
    'head': HEAD,
    'adjudication': snapshot.evidence(ROOT),
    'roles': plan['role_ids'],
    'candidate_modules_sha256': b.sha((modules / 'combined_adjudication.py').read_bytes()),
    'source_index_bytes': 539241, 'source_index_sha256': INDEX_SHA,
    'operations': len(plan['changes']),
    'field_counts': dict(Counter(row['field_kind'] for row in plan['changes'])),
    'scope_units': len(plan['scope_units']), 'paragraphs': len(selected['paragraphs']),
    'source_selected_bytes': selected['read_bytes'],
    'snapshot_read_bytes': snapshot.read_bytes,
    'heading_source': {name: heading[name] for name in ('source_unit_id', 'source_line_start', 'heading_critical', 'source_anchor_sha256', 'critical_sha256', 'patch_ids')},
    'heading_metadata_binding': 'Authenticated SourceUnit.patch_ids; never paragraph or unit-summary union.',
    'title_delta': snapshot.evidence(P + 'title-change.json'),
    'complete_P54_note_after_preserved': True,
    'title_after_preserved': True,
    'target_output_identities': plan['target_outputs'],
    'original_role_pins_and_16_formal_target_files_unchanged': True,
    'git_read_command_counts': dict(snapshot.git_commands),
    'source_read_calls': 1, 'pipeline_qa_calls': 0,
    'formal_prepare_called': False, 'formal_prepare_pass_claimed': False,
    'tree_construction_called': False, 'git_object_write_called': False,
    'formal_installation': False, 'new_literary_approval': False,
    'payloads_persisted': False, 'plan_persisted': False,
}
with output.open('x') as handle:
    json.dump(result, handle, ensure_ascii=False, indent=2); handle.write('\n')
print(json.dumps({key: result[key] for key in ('operations', 'field_counts', 'scope_units', 'paragraphs', 'source_selected_bytes', 'pipeline_qa_calls', 'formal_prepare_called', 'formal_installation')}, ensure_ascii=False))
