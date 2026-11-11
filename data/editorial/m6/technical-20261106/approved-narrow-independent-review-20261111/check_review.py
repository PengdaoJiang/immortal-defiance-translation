#!/usr/bin/env python3
"""Bounded independent checks: no Git, project import, source read, QA or install."""
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
repo, receiver = map(Path, sys.argv[1:3])
base = repo / 'data/editorial/m6/technical-20261106/approved-narrow-successor-20261111'
raw = receiver.read_bytes()
old = b"WRITER = '/root/resume_m6_and_backup'"
new = b"WRITER = '/root/continue_m6_project_work'"
assert raw.count(new) == 1 and old not in raw
normalized = raw.replace(new, old)
identity = json.loads((base / 'implementation-identity.json').read_text())
sha = lambda b: hashlib.sha256(b).hexdigest()
assert len(normalized) == identity['after']['bytes']
assert sha(normalized) == identity['after']['sha256']
for name, row in identity['artifacts'].items():
    b = (base / name).read_bytes()
    assert len(b) == row['bytes'] and sha(b) == row['sha256'], name
print('PASS: exact current-writer substitution reverses to the delivered candidate; original artifacts unchanged.')

text = raw.decode()
functions = {n.name: n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef)}
baseline = json.loads((base / 'default-function-baseline.json').read_text())
for name, row in baseline['functions'].items():
    node = functions[name]
    assert sha(ast.get_source_segment(text, node).encode()) == row['source_sha256'], name
    assert sha(ast.dump(node, include_attributes=False).encode()) == row['ast_sha256'], name
assert len(baseline['functions']) == 36
assert sha(normalized.split(b'# This explicit branch')[0]) == baseline['unchanged_prefix_sha256']
assert sha(raw.split(b'# This explicit branch')[0]) != baseline['unchanged_prefix_sha256']
print('PASS: 36 original functions remain source/AST-identical; original prefix matches only after disclosed writer normalization.')

spec = importlib.util.spec_from_file_location('independent_review_receiver', receiver)
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
# Extract only the existing pure synthetic schema factory, not its test harness,
# project imports, scaled fixture, source reader, QA or prepare/apply methods.
tree = ast.parse((base / 'test_approved_narrow.py').read_text())
factory = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'external_contract')
namespace = {'r': r}
exec(compile(ast.Module(body=[factory], type_ignores=[]), '<synthetic-schema-factory>', 'exec'), namespace)
contract = namespace['external_contract']()
contract['formal_writer_task_id'] = '/root/continue_m6_project_work'
r.configure_narrow(contract)
assert len(r.UNIT_IDS) == 231 and r.COUNTS['paragraphs'] == 13152
assert r.ALLOW == {'translation/en/units/SU-000874.json', r.CONTROL, r.REGISTRY}
def rejects(value):
    try:
        r.configure_narrow(value)
    except (RuntimeError, ValueError, KeyError):
        return
    raise AssertionError('invalid contract was accepted')
prior = copy.deepcopy(contract)
prior['formal_writer_task_id'] = '/root/resume_m6_and_backup'
rejects(prior)
print('PASS: current actual writer accepted; retired writer rejected; fixed public 231/13152 scope and three payloads retained.')

wrong = copy.deepcopy(contract)
wrong['amendment']['changes'][1]['source_ids'] = ['SU-000874-P0024']
rejects(wrong)
wrong = copy.deepcopy(contract)
wrong['amendment']['changes'][1]['pointer'] = '/segments/49/notes'
rejects(wrong)
print('PASS: duplicate source paragraph and non-English change rejected at public contract boundary.')

calls = lambda name, attr: [n for n in ast.walk(functions[name]) if isinstance(n, ast.Call)
    and isinstance(n.func, ast.Attribute) and n.func.attr == attr]
qa = calls('prepare_narrow', 'validate_translation_units')
assert len(qa) == 1 and not calls('apply_narrow', 'validate_translation_units')
assert not calls('apply_narrow', 'prepare_combined_adjudication')
keywords = {k.arg: ast.unparse(k.value) for k in qa[0].keywords}
assert keywords['formal_entry_authorized'] == 'True'
assert keywords['validation_only'] == 'True'
assert keywords['translation_dir'] == 'targets'
assert len(calls('prepare_narrow', 'prepare_combined_adjudication')) == 1
assert not any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and
    n.func.attr in {'build', 'build_corpus', 'validate_project', 'validate_all'}
    for name in ('prepare_narrow', 'apply_narrow') for n in ast.walk(functions[name]))
print('PASS: reviewed branch has one prepare target-QA call; apply has zero target-QA or combined rebuild calls; no cold-build call.')

print(json.dumps({'receiver_bytes': len(raw), 'receiver_sha256': sha(raw),
    'original_candidate_sha256': sha(normalized), 'current_writer': r.WRITER,
    'real_prepare_calls': 0, 'real_qa_calls': 0, 'real_apply_calls': 0,
    'source_or_target_content_reads': 0, 'git_calls': 0,
    'prior_23_test_suite_rerun': False}, ensure_ascii=False, indent=2))
