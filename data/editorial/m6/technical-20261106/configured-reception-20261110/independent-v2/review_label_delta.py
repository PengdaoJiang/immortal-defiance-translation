"""One independent incremental combination; no imports from the project or prior suite."""
import ast
import builtins
import copy
import hashlib
import io
import json
import pathlib
import re
import time
import types
from unittest import mock

START = time.perf_counter()
HERE = pathlib.Path(__file__).resolve().parent
HOME = HERE.parent.parent
INPUTS = []


def read(relative, size, digest):
    raw = (HOME / relative).read_bytes()
    assert len(raw) == size and hashlib.sha256(raw).hexdigest() == digest
    INPUTS.append({'path': relative, 'bytes': size, 'sha256': digest})
    return raw


old = read('configured-reception-20261110/receive_rolling_slices.py', 44151,
           '22a64296c37a1c743b4b77b69f37afbdee21adfb647d356e4a8f1d91ea1d8ab4')
new = read('configured-reception-v2-20261110/receive_rolling_slices.py', 44262,
           'd257ef7069c238aaa2955a146fd85f1083b69185aadcce80c6ee868d6fea6536')
patch = read('configured-reception-v2-20261110/LABEL.patch', 1057,
             '07f36da935cff3a03e5fa783850014f84ada9e14691a41dbdf0a598cd012111a')
lines = patch.splitlines(keepends=True)
assert len(lines) == 5 and lines[2] == b'@@ -285 +285 @@\n'
left, right = old.splitlines(keepends=True), new.splitlines(keepends=True)
assert len(left) == len(right) == 486
assert lines[3] == b'-' + left[284] and lines[4] == b'+' + right[284]
assert left[:284] + [right[284]] + left[285:] == right
trees = [ast.parse(source) for source in (old, new)]
assignments = [[node for node in ast.walk(tree) if isinstance(node, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'preserved' for t in node.targets)] for tree in trees]
assert all(len(nodes) == 1 for nodes in assignments)
candidate = copy.deepcopy(trees[1])
node = next(node for node in ast.walk(candidate) if isinstance(node, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == 'preserved' for t in node.targets))
node.value = copy.deepcopy(assignments[0][0].value)
assert ast.dump(candidate) == ast.dump(trees[0])


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(value):
    return hashlib.sha256(value).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()


def load(tree):
    names = {'strict_count', 'slice_config', 'scope_for', 'check_operation_scope', 'census'}
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    ns = {'re': re, 'copy': copy, 'SLICES': {}, 'b': types.SimpleNamespace(need=need, sha=sha, canonical=canonical)}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), '<one-combination-only>', 'exec'), ns)
    return ns


namespaces = [load(tree) for tree in trees]
p, q = ('translation/en/units/SU-000602.json', 'translation/en/units/SU-000603.json')
name = 'v06-602-603'
selection = {'path': q, 'pointer': '/segments/0/notes'}
config = {'volume': 'v06', 'first': 602, 'last': 603, 'previous': 601,
          'title_replacements': [{'path': p, 'pointer': '/chapter_title_en'}],
          'note_replacements': [selection]}
for ns in namespaces:
    ns['SLICES'][name] = copy.deepcopy(config)
before = {
    p: {'source_unit_id': 'SU-000602', 'status': 'draft', 'chapter_title_en': 'Old title',
        'notes': 'Unit note retained', 'presentation': {'italic': False},
        'segments': [{'en': 'Old en', 'tid': 'T1', 'source': 'S1'},
                     {'en': 'Retained en 2', 'tid': 'T2', 'source': 'S2', 'notes': 'Retained full note'}]},
    q: {'source_unit_id': 'SU-000603', 'status': 'draft', 'chapter_title_en': 'Retained title',
        'notes': None, 'presentation': {'italic': False},
        'segments': [{'en': 'Retained en 3', 'tid': 'T3', 'source': 'S3', 'notes': 'Old entire note'},
                     {'en': 'Retained en 4', 'tid': 'T4', 'source': 'S4'}]}}
after = copy.deepcopy(before)
after[p]['chapter_title_en'] = 'Selected title'
after[p]['segments'][0]['en'] = 'Selected en'
after[q]['segments'][0]['notes'] = 'Selected entire note'


def operation(path, pointer, kind, old_value, new_value):
    return {'path': path, 'pointer': pointer, 'field_kind': kind, 'operation': 'replace',
            'before_present': True, 'after_present': True,
            'before_sha256': sha(old_value.encode()), 'after_sha256': sha(new_value.encode())}


operations = [operation(p, '/chapter_title_en', 'chapter_title_en', 'Old title', 'Selected title'),
              operation(p, '/segments/0/en', 'en', 'Old en', 'Selected en'),
              operation(q, '/segments/0/notes', 'notes', 'Old entire note', 'Selected entire note')]
contract = {'slice': name, 'scope_units': [p, q], 'notes_additions': 0, 'title_changes': 1,
            'note_replacements': 1, 'accepted_note_replacements': [selection],
            'scope_paragraphs': 4, 'en_changes': 1, 'changed_unit_files': 2,
            'preserved_missing_segment_notes': 2, 'preserved_present_segment_notes': 1}


def no_io(*args, **kwargs):
    raise AssertionError('runtime file I/O not allowed')


with mock.patch.object(builtins, 'open', no_io), mock.patch.object(io, 'open', no_io):
    old_proof, proof = [ns['census'](before, after, operations, contract) for ns in namespaces]
    old_label = 'unit_titles_unselected_full_notes_source_bindings_presentation_draft_status_preserved'
    corrected_label = 'unselected_unit_titles_and_notes_source_bindings_presentation_draft_status_preserved'
    assert old_proof.pop(old_label) is True
    assert proof.pop(corrected_label) is True and old_label not in proof
    assert old_proof == proof
    assert {key: proof[key] for key in ('en_changes', 'title_changes', 'notes_additions', 'note_replacements',
            'preserved_missing_segment_notes', 'preserved_present_segment_notes',
            'original_present_segment_notes', 'unchanged_en_paragraphs')} == {
        'en_changes': 1, 'title_changes': 1, 'notes_additions': 0, 'note_replacements': 1,
        'preserved_missing_segment_notes': 2, 'preserved_present_segment_notes': 1,
        'original_present_segment_notes': 2, 'unchanged_en_paragraphs': 3}
    for ns in namespaces:
        del ns['SLICES'][name]

result = {'status': 'PASS_INCREMENTAL_ONE_LABEL_COMBINATION', 'input_files': INPUTS,
          'explicit_input_bytes': sum(row['bytes'] for row in INPUTS),
          'elapsed_seconds': round(time.perf_counter() - START, 6),
          'source_change': 'only preserved assignment at line 285; all other AST and source lines exact',
          'patch_exact_reconstruction': True, 'synthetic_combinations': 1,
          'scope': {'units': 2, 'paragraphs': 4}, 'proof_without_label': proof,
          'corrected_label': corrected_label, 'other_proof_values_identical_to_v1': True,
          'full_unit_inverse_restoration_passed': True,
          'old_32_and_author_8_or_any_author_suite_rerun': False,
          'real_reader_prepare_QA_install_native_cold_Git_calls': 0,
          'project_imports_and_literary_reads': 0, 'runtime_file_IO_during_synthetic_execution': 0}
output = HERE / 'RESULTS.json'
output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'status': result['status'], 'explicit_input_bytes': result['explicit_input_bytes'],
                  'elapsed_seconds': result['elapsed_seconds'], 'proof': proof, 'result_bytes': output.stat().st_size}))
