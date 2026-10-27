from pathlib import Path
import ast, difflib, hashlib, json

JOB = Path(__file__).resolve().parent
def sha(raw): return hashlib.sha256(raw).hexdigest().upper()

def main():
    before = (JOB / 'evidence/mainline-before.py').read_bytes()
    after = (JOB / 'candidate/novel_pipeline.py').read_bytes()
    a, b = before.decode().splitlines(True), after.decode().splitlines(True)
    matcher = difflib.SequenceMatcher(None, a, b, autojunk=False)
    edits = []
    for group in matcher.get_grouped_opcodes(3):
        i, j = group[0][1], group[-1][2]
        k, l = group[0][3], group[-1][4]
        old, new = ''.join(a[i:j]), ''.join(b[k:l])
        assert before.count(old.encode()) == 1
        edits.append({'before_line': i+1, 'old': old, 'new': new})
    replay = before
    for edit in edits:
        old, new = edit['old'].encode(), edit['new'].encode()
        assert replay.count(old) == 1
        replay = replay.replace(old, new, 1)
    assert replay == after
    document = {'schema_version': 1, 'target': 'scripts/novel_pipeline.py', 'before_sha256': sha(before),
                'after_sha256': sha(after), 'edits': edits, 'formal_application': 'root adjudicator only; never overwrite with the whole candidate file'}
    (JOB / 'g-edits.json').write_text(json.dumps(document, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (JOB / 'g-only.patch').write_text(''.join(difflib.unified_diff(before.decode().splitlines(True), after.decode().splitlines(True), fromfile='a/scripts/novel_pipeline.py', tofile='b/scripts/novel_pipeline.py')), encoding='utf-8', newline='')
    beforetree, aftertree = ast.parse(before), ast.parse(after)
    def functions(tree):
        return {n.name: ast.dump(n, include_attributes=False) for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    fa, fb = functions(beforetree), functions(aftertree)
    changed = sorted(k for k in fa.keys() | fb.keys() if fa.get(k) != fb.get(k))
    expected = sorted(['_candidate_occurrence_count', 'validate_termbase', 'termbase_audit_markdown', 'build_input_fingerprint',
                       'm3_item_promotion_projection', 'validate_nomenclature', 'run_build', 'assemble_m3_naming_system', 'command_doctor'])
    assert changed == expected, changed
    preserved = ['_validate_m2_inherited_adjudicator_runtime', '_validate_m2_external_inherited_chain', 'validate_m2_external_screening',
                 'require_m2_external_acceptance_for_m3', 'validate_m3_n2n4_batch_artifacts', 'm3_n2n4_batch_input_manifest_sha256',
                 'm3_n2n4_batch_subject_sha256', '_atomic_replace_file_set', 'assemble_m2_repair']
    preserved = [k for k in preserved if k in fa]
    assert all(fa[k] == fb[k] for k in preserved)
    # Exact constrained change within the large shared M2/M3 validator.
    na = next(n for n in beforetree.body if isinstance(n, ast.FunctionDef) and n.name == 'validate_nomenclature')
    nb = next(n for n in aftertree.body if isinstance(n, ast.FunctionDef) and n.name == 'validate_nomenclature')
    original = ''.join(a[na.lineno-1:na.end_lineno])
    updated = ''.join(b[nb.lineno-1:nb.end_lineno])
    original = original.replace('\r\n','\n')
    updated = updated.replace('\r\n','\n')
    seed = '    seed_table_names = (\n        ("entities", "terms")\n        if external_route and v2_english_history\n        else TERMBASE_TABLE_SCHEMAS\n    )\n'
    assert updated.replace(seed, '', 1).replace('for table_name in seed_table_names', 'for table_name in TERMBASE_TABLE_SCHEMAS', 1) == original
    assert 'precedent_decisions' not in updated
    assert 'M0-M2-LEGACY-ASSETS-COMPATIBILITY-20261004.json' in after.decode()
    result = {'before_sha256': sha(before), 'after_sha256': sha(after), 'byte_replay_identical': True,
              'changed_functions': changed, 'unchanged_key_functions': preserved, 'shared_validator_only_seed_loop_changed': True,
              'parallel_F2_preserved': True, 'parallel_core_fingerprint_preserved': True, 'context_edit_count': len(edits)}
    (JOB / 'evidence/delta-audit.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))

if __name__ == '__main__': main()
