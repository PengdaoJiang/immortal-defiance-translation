"""Freeze this private compatibility candidate; no project mutation or guard."""
import ast
import difflib
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]
FINAL = ROOT / 'build/native-construction/m3-final-combination-astra-20261013/final-installation-candidate-20261018'
EXPECTED_BASE = 'E77B7927467D23DC379F0DA365018B20DD37E4DA3C010CD82DCB08D393C1444B'
EXPECTED_CANDIDATE = '564C2A2EA6C7C198521B5E6A69D4FDF2150497AE17B03B18A2C1DBB767B77094'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def entry(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path), 'bytes': path.stat().st_size}


def write(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')


def main():
    baseline = OUT / 'baseline/scripts/novel_pipeline.py'
    candidate = OUT / 'candidate/scripts/novel_pipeline.py'
    assert sha(baseline) == sha(ROOT / 'scripts/novel_pipeline.py') == EXPECTED_BASE
    assert sha(candidate) == EXPECTED_CANDIDATE
    a, b = ast.parse(baseline.read_text(encoding='utf-8')), ast.parse(candidate.read_text(encoding='utf-8'))
    old_functions = {node.name: node for node in a.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
    new_functions = {node.name: node for node in b.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
    added = sorted(set(new_functions) - set(old_functions))
    assert added == ['_m3_inherited_item_carrier_author', '_m3_locked_inherited_item_context', '_validate_m3_pinyin_source_applications']
    changed = sorted(name for name, node in old_functions.items() if ast.dump(node) != ast.dump(new_functions[name]))
    assert changed == ['validate_m3_n2n4_batch_artifacts']
    # Exact module AST equivalence after removing the three helpers and
    # restoring the one existing integration function. No guard/hash bypass.
    b.body = [old_functions[node.name] if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in changed else node
              for node in b.body if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) or node.name not in added]
    assert ast.dump(a) == ast.dump(b)
    for name in ('pipeline_governance.py', 'm2_recall_projection.py', 'm2_recovery_successor.py', 'm3_m2_validation_reuse.py'):
        assert sha(OUT / 'candidate/scripts' / name) == sha(OUT / 'baseline/scripts' / name) == sha(ROOT / 'scripts' / name)
    patch = ''.join(difflib.unified_diff(baseline.read_text(encoding='utf-8').splitlines(True),
        candidate.read_text(encoding='utf-8').splitlines(True), fromfile='a/scripts/novel_pipeline.py', tofile='b/scripts/novel_pipeline.py'))
    (OUT / 'installation-compatibility.patch').write_text(patch, encoding='utf-8', newline='\n')
    tests, actual, census = (load(OUT / name) for name in ('unit-tests.json', 'actual-interface-results.json', 'interface-census.json'))
    assert tests['tests_run'] == 41 and tests['failures'] == tests['errors'] == tests['skipped'] == 0
    assert tests['candidate_module_sha256'] == actual['candidate_pipeline_sha256'] == EXPECTED_CANDIDATE
    assert actual['promotion_count'] == 47 and actual['pinyin_count'] == 273 and actual['interface_errors'] == 0
    assert census['summary']['promotion_errors'] == 48 and census['summary']['promotion_count'] == 47
    assert census['summary']['pinyin_structured_without_string_count'] == 273
    for relative, digest in actual['protected_before_after_equal'].items():
        assert sha(ROOT / relative) == digest
    assert sha(ROOT / 'data/editorial/gate.json') == 'E6F6266D36D20F9D815EFC848D26FC08EE947A7CF63D018712A0A5F774747DE7'
    inputs = {row['path']: row for row in load(OUT / 'actual-interface-input-locks.json')['files']}

    def include(path):
        row = entry(path)
        if row['path'] in inputs:
            assert row == inputs[row['path']], row
        inputs[row['path']] = row

    for relative in ('AGENTS.md', 'docs/editorial/termbase-policy.md', 'data/governance/schema.md',
                     'build/native-construction/root-m3-final-install-20261018/first-attempt-failure.json',
                     'data/editorial/gate.json'):
        include(ROOT / relative)
    for name in ('novel_pipeline.py', 'pipeline_governance.py', 'm2_recall_projection.py', 'm2_recovery_successor.py', 'm3_m2_validation_reuse.py'):
        include(ROOT / 'scripts' / name)
    for name in ('test_promotion_representation.py', 'test_literary_carrier_compatibility.py'):
        original = ROOT / 'build/cli-construction/m3-literary-carrier-compatibility-technical-20261013/job-01/candidate/tests' / name
        assert sha(original) == sha(OUT / 'candidate/tests' / name)
        include(original)
    for relative in ('REPORT.md', 'output-locks.json', 'final-installation-delta/REPORT.md', 'final-installation-delta/output-locks.json'):
        include(OUT.parent / relative)
    for name in ('output-locks.json', 'handoff.json'):
        path = FINAL / name
        if path.exists():
            include(path)
    bindings = load(FINAL / 'current18-P-C-A-bindings.json')['packages']
    for package in bindings:
        producer = load(ROOT / package['producer']['output_path'])
        prior = producer['final_binding_and_inheritance']['actual_prior_P']
        assert sha(ROOT / prior['path']) == prior['sha256']
        include(ROOT / prior['path'])
        for record in producer['item_records']:
            declaration = (record.get('n4_system_review') or {}).get('promotion_representation')
            if declaration is None:
                continue
            for reference in declaration['evidence']:
                assert sha(ROOT / reference['path']) == reference['sha256']
                include(ROOT / reference['path'])
            if isinstance(record.get('actual_uses'), dict) and record['actual_uses'].get('conditional_carrier') is not None:
                refs = [ref for ref in producer.get('attachments', []) if isinstance(ref, dict)
                        and isinstance(ref.get('formal_target_path'), str)
                        and Path(ref['formal_target_path']).name == 'conditional-forms-and-local-limits.jsonl']
                assert len(refs) == 1
                assert sha(ROOT / refs[0]['formal_target_path']) == refs[0]['sha256']
                include(ROOT / refs[0]['formal_target_path'])
    for row in inputs.values():
        assert entry(ROOT / row['path']) == row
    write('code-scope-check.json', {'baseline_sha256': EXPECTED_BASE, 'candidate_sha256': EXPECTED_CANDIDATE,
        'new_helpers': added, 'changed_existing_functions': changed, 'other_module_AST_unchanged': True,
        'support_modules_byte_unchanged': True, 'M2_guard_and_subject_functions_unchanged': True,
        'no_formal_writes': True, 'no_real_project_guard': True})
    write('input-locks.json', {'canonical_task_id': '/root/m3_final_delivery_verification_sol', 'files': [inputs[key] for key in sorted(inputs)]})
    excluded = {'input-locks.json', 'output-locks.json'}
    files = [entry(path) for path in sorted(OUT.rglob('*')) if path.is_file() and path.name not in excluded
             and '__pycache__' not in path.parts]
    write('output-locks.json', {'canonical_task_id': '/root/m3_final_delivery_verification_sol',
        'candidate_only_not_installed': True, 'files': files})
    print(json.dumps({'inputs': len(inputs), 'outputs': len(files), 'candidate_sha256': EXPECTED_CANDIDATE,
        'patch_sha256': sha(OUT / 'installation-compatibility.patch'), 'output_lock_sha256': sha(OUT / 'output-locks.json')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
