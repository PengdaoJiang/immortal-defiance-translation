from __future__ import annotations

import ast
import copy
import csv
import hashlib
import importlib.util
import io
import json
import shutil
import subprocess
import sys
import types
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = Path('.')
PJOB = ROOT / 'build/cli-construction/m3-retired-entities-consumption-rework-20261007-z/job-01'
AREA = JOB / 'isolated'
PIPELINE = ROOT / 'scripts/novel_pipeline.py'
sys.path.insert(0, str(ROOT))
READS: set[Path] = set()


def audit(event, args):
    if event != 'open' or not isinstance(args[0], (str, bytes)):
        return
    path = Path(args[0]).resolve()
    mode = args[1] or ''
    flags = args[2] or 0
    writing = any(c in mode for c in 'wax+') or bool(flags & (1 | 2 | 64 | 512 | 1024))
    if writing and not path.is_relative_to(JOB):
        raise RuntimeError(f'Outside-job write rejected: {path}')
    if not writing and path.is_relative_to(ROOT) and not path.is_relative_to(JOB):
        READS.add(path)


sys.addaudithook(audit)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest().upper()


def save(name, value):
    (JOB / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def read_tsv(path):
    with Path(path).open(encoding='utf-8', newline='') as stream:
        reader = csv.DictReader(stream, delimiter='\t')
        rows = [dict(row, _line_number=str(n)) for n, row in enumerate(reader, 2)]
        return list(reader.fieldnames), rows


def clean(row):
    return {k: v for k, v in row.items() if k != '_line_number'}


def overlay(source, candidates, target):
    fields, before = read_tsv(source)
    other_fields, updates = read_tsv(candidates)
    assert fields == other_fields
    key = fields[0]
    replacements = {r[key]: clean(r) for r in updates}
    assert len(replacements) == len(updates)
    source_ids = [r[key] for r in before]
    assert set(replacements).issubset(source_ids)
    raw_lines = source.read_bytes().splitlines(keepends=True)
    # These two declared payload tables contain no multiline cells.
    assert len(raw_lines) == len(before) + 1
    result = [raw_lines[0]]
    differences = {}
    for row, line in zip(before, raw_lines[1:], strict=True):
        if row[key] not in replacements:
            result.append(line)
            continue
        after = replacements[row[key]]
        differences[row[key]] = {f: {'before': row[f], 'after': after[f]}
                                 for f in fields if row[f] != after[f]}
        ending = '\r\n' if line.endswith(b'\r\n') else '\n' if line.endswith(b'\n') else ''
        stream = io.StringIO(newline='')
        csv.writer(stream, delimiter='\t', lineterminator=ending).writerow([after[f] for f in fields])
        result.append(stream.getvalue().encode('utf-8'))
    target.write_bytes(b''.join(result))
    return differences


def mutate(path, key_value, values):
    fields, rows = read_tsv(path)
    key = fields[0]
    hits = 0
    for row in rows:
        if row[key] == key_value:
            row.update(values)
            hits += 1
    assert hits == 1
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fields, delimiter='\t', lineterminator='\n')
        writer.writeheader()
        writer.writerows(clean(row) for row in rows)


def load_code(path, name, *, root_paths):
    module = types.ModuleType(name)
    # The candidate code is unchanged; root __file__ binds all input constants
    # and definition-time default Paths exactly as standard root import does.
    module.__file__ = str(PIPELINE if root_paths else path)
    sys.modules[name] = module
    exec(compile(path.read_bytes(), str(path), 'exec'), module.__dict__)
    return module


def tables(module, directory):
    errors = []
    result = {name: module._load_termbase_table(directory, name, errors)
              for name in module.TERMBASE_TABLE_SCHEMAS}
    assert not errors, errors
    return result


def compact(report):
    return {k: report[k] for k in ('valid', 'foundation_valid', 'errors', 'warnings', 'critical_anchor_errors',
                                  'canonical_owners', 'tables') if k in report} | {
        k: report[k] for k in ('current_canonical_records', 'historical_canonical_records') if k in report}


def main():
    event = json.loads((JOB / 'stdout.jsonl').open(encoding='utf-8').readline())
    assert event['type'] == 'thread.started'
    task_id = event['thread_id']
    assert task_id == '01a11482-2edd-7f22-9df7-ab70d41e2adc'
    save('identity-evidence.json', {'source': str(JOB / 'stdout.jsonl'), 'first_event': event})
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen job may not rerun'
    assert not AREA.exists(), 'Use a new unfrozen experiment directory; do not erase evidence'
    AREA.mkdir()
    expected = {
        PJOB / 'handoff-locks.json': 'FF790364997AF0614499AF969B385AB3C509E5BE80B54084BA29AB436873C254',
        ROOT / 'data/nomenclature/discovery/m3-retired-entities-20261007.adjudication.md': 'F0BE58BF69AA278FA3E5FBAAC7C82CD9E9C21CC4084428E3DE541313C8F901C8',
        PIPELINE: 'B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A',
    }
    for path, sha in expected.items():
        assert digest(path) == sha, path
    plock = json.loads((PJOB / 'handoff-locks.json').read_text(encoding='utf-8'))
    lock_results = []
    for kind in ('inputs', 'outputs'):
        for row in plock[kind]:
            actual = digest(ROOT / row['path'])
            lock_results.append({'kind': kind, **row, 'actual_sha256': actual, 'matches': actual == row['sha256']})
    assert all(row['matches'] for row in lock_results)
    save('input-lock-verification.json', lock_results)
    print(f'P locks: {len(lock_results)} match', flush=True)

    original = load_code(PIPELINE, 'c_review_original', root_paths=True)
    candidate_path = AREA / 'scripts/novel_pipeline.py'
    candidate_path.parent.mkdir()
    shutil.copyfile(PIPELINE, candidate_path)
    directory = AREA.relative_to(ROOT).as_posix()
    commands = []
    for check in (True, False):
        command = ['git', 'apply'] + (['--check'] if check else []) + [f'--directory={directory}', str(PJOB / 'candidate.patch')]
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=True)
        commands.append({'command': command, 'returncode': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
    save('patch-application.json', commands)
    candidate = load_code(candidate_path, 'c_review_candidate', root_paths=True)
    tree_before = ast.parse(PIPELINE.read_text(encoding='utf-8'))
    tree_after = ast.parse(candidate_path.read_text(encoding='utf-8'))
    top_before = {n.name: ast.dump(n, include_attributes=False) for n in tree_before.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    top_after = {n.name: ast.dump(n, include_attributes=False) for n in tree_after.body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    changed_defs = [name for name in top_before if top_before[name] != top_after[name]]
    assert set(changed_defs) == {'validate_termbase', 'termbase_audit_markdown', 'command_doctor'}
    assert len(tree_before.body) == len(tree_after.body)
    assert [ast.dump(n) for n in tree_before.body if not isinstance(n, (ast.FunctionDef, ast.ClassDef))] == [
        ast.dump(n) for n in tree_after.body if not isinstance(n, (ast.FunctionDef, ast.ClassDef))]

    term_dir = AREA / 'termbase'
    term_dir.mkdir()
    for name in candidate.TERMBASE_TABLE_SCHEMAS:
        shutil.copyfile(ROOT / f'data/termbase/{name}.tsv', term_dir / f'{name}.tsv')
    entity_diff = overlay(ROOT / 'data/termbase/entities.tsv', PJOB / 'candidate-entities.tsv', term_dir / 'entities.tsv')
    assert set(entity_diff) == {'ENT-0237', 'ENT-0272', 'ENT-0348', 'ENT-0491', 'ENT-0501'}
    assert all(set(d) == {'status', 'description'} and d['status'] == {'before': 'approved', 'after': 'deprecated'} for d in entity_diff.values())
    for name in ('terms', 'aliases', 'relations', 'term-variants'):
        assert (term_dir / f'{name}.tsv').read_bytes() == (ROOT / f'data/termbase/{name}.tsv').read_bytes()
    enpr_dir = AREA / 'nomenclature'
    enpr_dir.mkdir()
    enpr_diff = overlay(ROOT / 'data/nomenclature/english-precedents.tsv', PJOB / 'candidate-english-precedents.tsv', enpr_dir / 'english-precedents.tsv')
    assert set(enpr_diff) == {'ENPR-000752', 'ENPR-000948', 'ENPR-001229'}
    assert all(d == {'status': {'before': 'verified', 'after': 'deprecated'}} for d in enpr_diff.values())

    config = original.load_config()
    _, diplomatic, lines, _ = original.read_and_validate_baseline(config)
    records, _ = original.apply_patches(lines, config)
    corpus = original.segment_corpus(records, lines, config)
    critical_sha = original.sha256_text('\r\n'.join(row.text for row in records) + '\r\n')
    assert critical_sha == digest(ROOT / 'build/zh-critical.txt') == 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
    def validate(module, directory):
        return module.validate_termbase(config, corpus, diplomatic, lines, records, termbase_dir=directory)
    base = validate(original, ROOT / 'data/termbase')
    old_with_rows = validate(original, term_dir)
    patched_without_rows = validate(candidate, ROOT / 'data/termbase')
    revised = validate(candidate, term_dir)
    expected_error = "data/termbase/entities.tsv:349: '夜无忧' does not occur in recorded first unit SU-000899"
    for report in (base, old_with_rows, patched_without_rows):
        assert not report['valid'] and report['errors'] == [expected_error], report['errors']
    assert revised['valid'] and revised['foundation_valid'] and not revised['errors']
    assert (revised['current_canonical_records'], revised['historical_canonical_records'], revised['canonical_owners']) == (1498, 5, 1503)
    (JOB / 'candidate-termbase-audit.md').write_text(candidate.termbase_audit_markdown(revised), encoding='utf-8')
    checks = {}
    def case(name, mutator, expected_message=None, full_valid=False):
        directory = AREA / 'cases' / name
        directory.parent.mkdir(exist_ok=True)
        shutil.copytree(term_dir, directory)
        mutator(directory)
        report = validate(candidate, directory)
        if full_valid:
            assert report['valid'] and not report['errors'], (name, report['errors'])
        else:
            assert not report['valid'] and any(expected_message in e for e in report['errors']), (name, report['errors'])
        checks[name] = compact(report)
    def entity_case(name, updates, expected_message):
        case(name, lambda d: mutate(d / 'entities.tsv', 'ENT-0348', updates), expected_message)
    entity_case('retired-invalid-id', {'entity_id': 'ENT-X'}, "invalid entity_id 'ENT-X'")
    entity_case('retired-duplicate-id', {'entity_id': 'ENT-0237'}, "duplicate entity_id 'ENT-0237'")
    entity_case('retired-invalid-status', {'status': 'retired'}, "unsupported status 'retired'")
    entity_case('retired-invalid-category', {'category': 'not-a-category'}, "unsupported category 'not-a-category'")
    entity_case('retired-unknown-first-unit', {'first_source_unit': 'SU-999999'}, "unknown first_source_unit 'SU-999999'")
    for field in ('entity_id', 'zh_canonical', 'pinyin', 'category', 'en_preferred', 'status'):
        entity_case(f'retired-required-{field}', {field: ''}, f'{field} must not be empty')
    case('retired-header-schema', lambda d: (d / 'entities.tsv').write_bytes((d / 'entities.tsv').read_bytes().replace(b'entity_id\t', b'entity_code\t', 1)), 'does not match required schema')
    case('retired-column-schema', lambda d: (d / 'entities.tsv').write_bytes((d / 'entities.tsv').read_bytes().replace(b'ENT-0348\t', b'ENT-0348\textra\t', 1)), 'expected 9 columns, found 10')
    for status in ('approved', 'provisional', 'freeze-candidate'):
        case('active-anchor-' + status, lambda d, s=status: mutate(d / 'entities.tsv', 'ENT-0001', {'status': s, 'zh_canonical': '独立反审不存在称形'}), "'独立反审不存在称形' does not occur in recorded first unit SU-000001")
    # Test a second retired entity: the bypass cannot be specific to 夜无忧.
    case('other-retired-surface', lambda d: mutate(d / 'entities.tsv', 'ENT-0237', {'zh_canonical': '独立反审历史称形'}), full_valid=True)
    case('alias-unknown-fk', lambda d: mutate(d / 'aliases.tsv', 'ALIAS-0001', {'entity_id': 'ENT-9999'}), "unknown entity_id 'ENT-9999'")
    case('alias-historical-fk', lambda d: mutate(d / 'aliases.tsv', 'ALIAS-0001', {'entity_id': 'ENT-0348'}), full_valid=True)
    for field in ('subject_entity_id', 'object_entity_id'):
        case('relation-unknown-' + field, lambda d, f=field: mutate(d / 'relations.tsv', 'REL-0001', {f: 'ENT-9999'}), f"unknown {field} 'ENT-9999'")
    # Existing relation evidence checks are deliberately retained, even for history.
    case('relation-historical-fk-retains-evidence', lambda d: mutate(d / 'relations.tsv', 'REL-0001', {'subject_entity_id': 'ENT-0348'}), 'relation names')
    assert not any('unknown subject_entity_id' in e for e in checks['relation-historical-fk-retains-evidence']['errors'])
    case('alias-anchor-retained', lambda d: mutate(d / 'aliases.tsv', 'ALIAS-0001', {'entity_id': 'ENT-0348', 'zh_alias': '独立反审无锚别称'}), "alias '独立反审无锚别称' does not occur")
    # No broad TERM exemption is introduced; this is only a synthetic test row.
    case('deprecated-term-stays-strict', lambda d: mutate(d / 'terms.tsv', 'TERM-0001', {'status': 'deprecated', 'zh': '独立反审无锚术语'}), "'独立反审无锚术语' does not occur")
    # The original standard allows unresolved empty first units, and the patch
    # neither strengthens nor weakens that policy. Five actual candidates are nonempty.
    unresolved_dir = AREA / 'cases' / 'empty-first-unit-existing-policy'
    shutil.copytree(term_dir, unresolved_dir)
    mutate(unresolved_dir / 'entities.tsv', 'ENT-0348', {'first_source_unit': ''})
    unresolved_before = validate(original, unresolved_dir)
    unresolved_after = validate(candidate, unresolved_dir)
    assert unresolved_before['valid'] and unresolved_after['valid']
    assert unresolved_before['warnings'] == unresolved_after['warnings']
    save('termbase-verification.json', {'baseline': compact(base), 'original_with_five_rows': compact(old_with_rows),
         'patch_without_retirement': compact(patched_without_rows), 'candidate': compact(revised), 'cases': checks,
         'empty_first_unit_existing_policy': {'before': compact(unresolved_before), 'after': compact(unresolved_after)}})
    print(f'Termbase: strict candidate valid; {len(checks)} targeted cases passed', flush=True)

    before_tables, after_tables = tables(original, ROOT / 'data/termbase'), tables(candidate, term_dir)
    _, item_rows = read_tsv(ROOT / 'data/nomenclature/items.tsv')
    items = {r['item_id']: r for r in item_rows}
    routes = {'NOM-000620': ('NOM-000530', 'ENT-0206'), 'NOM-000683': ('NOM-000682', 'ENT-0271'),
              'NOM-000813': ('NOM-000514', 'ENT-0199'), 'NOM-001052': ('NOM-000431', 'ENT-0166'),
              'NOM-001082': ('NOM-000969', 'ENT-0442'), 'NOM-001729': ('NOM-000878', 'ENT-0391')}
    projections = {}
    for retired, (target, owner) in routes.items():
        assert items[retired]['research_status'] == 'deprecated' and items[retired]['canonical_owner_id'] == ''
        assert items[target]['research_status'] != 'deprecated' and items[target]['canonical_owner_id'] == owner
        rproj = candidate.m3_item_promotion_projection(retired, item_owners=items, termbase_tables=after_tables)
        assert all(not value for value in rproj.values())
        before = original.m3_item_promotion_projection(target, item_owners=items, termbase_tables=before_tables)
        after = candidate.m3_item_promotion_projection(target, item_owners=items, termbase_tables=after_tables)
        assert before == after
        projections[retired] = {'target': target, 'owner': owner, 'retired_projection': rproj, 'target_projection': after, 'target_unchanged': True}
    assert not [r for r in item_rows if r['research_status'] != 'deprecated' and r['canonical_owner_id'] in entity_diff]
    assert len(before_tables['entities']) == len(after_tables['entities'])
    assert not [r for r in after_tables['entities'] if r['zh_canonical'] == '炼魂部落' or 'NOM-001729' in r['description']]
    nm_tables = {}
    for name in ('forms', 'chinese-origins', 'name-analysis', 'english-precedents', 'rendering-candidates'):
        errors = []
        nm_tables[name] = candidate._load_nomenclature_table(name, errors, nomenclature_dir=ROOT / 'data/nomenclature')
        assert not errors
    errors = []
    after_enpr = candidate._load_nomenclature_table('english-precedents', errors, nomenclature_dir=enpr_dir)
    assert not errors
    after_nm = {**nm_tables, 'english-precedents': after_enpr}
    _, source_rows = read_tsv(ROOT / 'data/research/sources.tsv')
    sources = {r['source_id']: r for r in source_rows}
    form_ids = {'FORM-000409', 'FORM-000423', 'FORM-000533', 'FORM-000535', 'FORM-000536', 'FORM-000546', 'FORM-000547'}
    target_ids = {r[0] for r in routes.values()}
    form_rows = [r for r in nm_tables['forms'] if r['item_id'] in target_ids]
    assert {r['form_id'] for r in form_rows} == form_ids
    projection_hashes = {}
    for item_id in sorted(set(routes) | target_ids):
        entry = {}
        for stage in ('M2', 'M3'):
            before = original.nomenclature_item_subject_sha256(item_id, stage, item_owners=items, tables=nm_tables,
                      research_source_metadata=sources, termbase_tables=before_tables)
            after = candidate.nomenclature_item_subject_sha256(item_id, stage, item_owners=items, tables=after_nm,
                     research_source_metadata=sources, termbase_tables=after_tables)
            entry[stage] = {'before': before, 'after': after, 'unchanged': before == after}
        assert entry['M2']['unchanged']
        projection_hashes[item_id] = entry
    assert {k for k,v in projection_hashes.items() if not v['M3']['unchanged']} == {'NOM-000620', 'NOM-000813', 'NOM-001082'}
    # M3 subject algorithm does not consume forms; separately bind complete rows.
    forms_hash = digest(ROOT / 'data/nomenclature/forms.tsv')
    assert forms_hash == '6BE89A7A945582D473DE83CB9AD2C20D8635F38B2AA625EADBC357097390283D'
    before_enpr_map = {r['precedent_id']: r for r in nm_tables['english-precedents']}
    after_enpr_map = {r['precedent_id']: r for r in after_enpr}
    for enpr_id in ('ENPR-000815', 'ENPR-001196'):
        assert before_enpr_map[enpr_id] == after_enpr_map[enpr_id] and after_enpr_map[enpr_id]['status'] == 'excluded'
    snap = original.load_json(original.M2_NOMENCLATURE_SNAPSHOT_PATH)
    assert digest(original.M2_NOMENCLATURE_SNAPSHOT_PATH) == 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA'
    assert snap['chinese_projection_sha256'] == 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
    save('payload-projection-verification.json', {'changed_code_definitions': changed_defs, 'entity_diff': entity_diff,
         'enpr_diff': enpr_diff, 'routes': projections, 'forms_full_table_sha256': forms_hash,
         'seven_forms': [clean(r) for r in form_rows], 'subject_comparisons': projection_hashes,
         'excluded_rows': [clean(after_enpr_map[i]) for i in ('ENPR-000815', 'ENPR-001196')],
         'shared_source': clean(sources['SRC-M3-LOC-PINYIN']), 'M2_snapshot_projection_inherited': snap['chinese_projection_sha256'],
         'full_M2_projection_recomputed': False})
    print('Payload: 5 entity / 3 ENPR exact differences; six targets unchanged', flush=True)

    # Reproduce P import-path configuration literally, without running its main.
    p_tree = ast.parse((PJOB / 'targeted-validation.py').read_text(encoding='utf-8'))
    configure = next(n for n in p_tree.body if isinstance(n, ast.FunctionDef) and n.name == 'configure')
    configure_env = {'ROOT': ROOT}
    exec(compile(ast.Module(body=[configure], type_ignores=[]), str(PJOB / 'targeted-validation.py'), 'exec'), configure_env)
    p_style = load_code(candidate_path, 'c_review_p_style_candidate', root_paths=False)
    configure_env['configure'](p_style)
    def permission(module):
        return module._m2_external_english_permission(module.M2_NOMENCLATURE_SNAPSHOT_PATH, module.TASK_RECEIPTS_PATH)
    permission_result = {'root_original': permission(original), 'P_style_candidate': permission(p_style), 'root_bound_candidate': permission(candidate)}
    assert permission_result == {'root_original': True, 'P_style_candidate': False, 'root_bound_candidate': True}, permission_result
    diagnostic = {}
    try:
        gate = p_style.load_json(p_style.GATE_PATH)
        p_style.validate_gate_artifact_locks(gate, p_style.validate_editorial_decisions(gate))
    except Exception as exc:
        diagnostic = {'exception_type': type(exc).__name__, 'message': str(exc)}
    assert diagnostic and 'unsupported projection' in diagnostic['message'], diagnostic
    before_path = str(p_style.TRANSLATION_VOLUME_PLAN_PATH)
    p_style.TRANSLATION_VOLUME_PLAN_PATH = original.TRANSLATION_VOLUME_PLAN_PATH
    translation_path_only = permission(p_style)
    before_milestone_path = str(p_style.MILESTONE_CONTRACT_PATH)
    p_style.MILESTONE_CONTRACT_PATH = original.MILESTONE_CONTRACT_PATH
    two_path_correction = permission(p_style)
    # This is diagnostic only. Rebinding two globals still does not rebind
    # definition-time defaults or all other paths in the imported module.
    # The correct complete root binding was separately asserted above.
    save('permission-probe.json', {'results': permission_result, 'explicit_arguments': {
         'snapshot_path': str(original.M2_NOMENCLATURE_SNAPSHOT_PATH), 'receipt_path': str(original.TASK_RECEIPTS_PATH)},
         'P_configuration_error': diagnostic, 'P_unrebound_paths': {'TRANSLATION_VOLUME_PLAN_PATH': before_path, 'MILESTONE_CONTRACT_PATH': before_milestone_path},
         'after_translation_path_only': translation_path_only, 'after_both_path_corrections': two_path_correction,
         'full_M2_validation_run': False, 'root_data_or_P_artifacts_modified': False})
    print('Permission: original=True; P-style=False; correctly bound candidate=True', flush=True)

    # Execute the unchanged, exact standard ENPR validation block. No fake
    # receipts, replacement validators, or suppressed errors are supplied.
    func = next(n for n in tree_after.body if isinstance(n, ast.FunctionDef) and n.name == 'validate_nomenclature')
    block_start = next(i for i,n in enumerate(func.body) if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.target.id == 'qualified_professional_research')
    loop_index = next(i for i,n in enumerate(func.body) if isinstance(n, ast.For) and ast.unparse(n.iter) == "tables['english-precedents']")
    block = func.body[block_start:loop_index + 1]
    assert len(block) == 4
    candidate_lines = candidate_path.read_text(encoding='utf-8').splitlines(keepends=True)
    import textwrap
    snippet = textwrap.dedent(''.join(candidate_lines[block[0].lineno - 1:block[-1].end_lineno]))
    (JOB / 'standard-enpr-branch.py.txt').write_text(snippet, encoding='utf-8')
    executable = compile(ast.Module(body=block, type_ignores=[]), str(candidate_path), 'exec')
    def branch(rows):
        errors = []
        candidate._unique_nomenclature_ids(rows, table_name='english-precedents', id_field='precedent_id', pattern=r'ENPR-[0-9]{6}', errors=errors)
        env = {**candidate.__dict__, 'tables': {'english-precedents': rows}, 'errors': errors,
               'item_owners': items, 'known_research_sources': set(sources), 'research_source_metadata': sources}
        exec(executable, env)
        return {'errors': env['errors'], 'qualified_professional_research': dict(env['qualified_professional_research']),
                'attested_professional_precedents': dict(env['attested_professional_precedents'])}
    ids = set(enpr_diff)
    before_three = [r for r in nm_tables['english-precedents'] if r['precedent_id'] in ids]
    after_three = [r for r in after_enpr if r['precedent_id'] in ids]
    bresult, aresult = branch(before_three), branch(after_three)
    assert len(bresult['errors']) == 3 and all('verified English precedent requires completed Chinese research' in e for e in bresult['errors'])
    assert not aresult['errors'] and not aresult['qualified_professional_research'] and not aresult['attested_professional_precedents']
    negatives = {}
    for label, changes, message in (
        ('invalid-id', {'precedent_id': 'ENPR-X'}, 'invalid precedent_id'),
        ('unknown-item', {'item_id': 'NOM-999999'}, 'unknown item_id'),
        ('invalid-status', {'status': 'retired'}, 'invalid status'),
        ('invalid-domain', {'domain': 'invalid'}, 'invalid domain'),
        ('invalid-evidence-type', {'evidence_type': 'invalid'}, 'invalid evidence_type'),
        ('reactivated-verified', {'status': 'verified'}, 'verified English precedent requires completed Chinese research'),
    ):
        rows = copy.deepcopy(after_three)
        rows[0].update(changes)
        check = branch(rows)
        assert any(message in e for e in check['errors']), (label, check)
        negatives[label] = check
    save('english-branch-verification.json', {'method': 'standard schema loader + unique-ID validator + unchanged standard ENPR loop, isolated three real rows',
         'source_code_path': str(candidate_path), 'source_code_sha256': digest(candidate_path),
         'line_start': block[0].lineno, 'line_end': block[-1].end_lineno,
         'standard_branch_sha256': digest(JOB / 'standard-enpr-branch.py.txt'), 'permission': permission_result['root_bound_candidate'],
         'before': bresult, 'after': aresult, 'negative_cases': negatives,
         'full_validate_nomenclature_run': False, 'full_M3_QA_run': False, 'English_literary_acceptance': False})
    print('ENPR standard branch: before 3 errors; after 0 errors and 0 qualified counts', flush=True)

    for row in lock_results:
        assert digest(ROOT / row['path']) == row['sha256'], f"Input drifted: {row['path']}"
    for path, sha in expected.items():
        assert digest(path) == sha
    save('verification-summary.json', {'counter_reviewer_task_id': task_id, 'producer_task_id': plock['producer_task_id'],
         'source_critical_sha256': critical_sha, 'P_input_output_locks_matched': len(lock_results),
         'candidate_pipeline_sha256': digest(candidate_path), 'candidate_strict_termbase_valid': True,
         'targeted_termbase_cases': len(checks), 'ENPR_branch_before_errors': 3, 'ENPR_branch_after_errors': 0,
         'root_permission': True, 'final_required_assertions_passed': True, 'root_inputs_unchanged': True,
         'execution_history_note': 'Initial run passed termbase/payload blocks, then failed a diagnostic assumption that rebinding two paths sufficed; that assumption was removed, and --resume executed the remaining unchanged standard checks. Both logs retained.',
         'full_nomenclature_or_M3_QA': False, 'formal_acceptance_created': False})
    # Include every repository input opened mechanically, including transitive
    # receipt/gate evidence. The review must not call this full literary reading.
    read_locks = [{'path': path.relative_to(ROOT).as_posix(), 'sha256': digest(path)} for path in sorted(list(READS)) if path.is_file()]
    save('runtime-read-locks.json', read_locks)
    print(f'All checks completed; {len(read_locks)} mechanical input locks', flush=True)


def resume_remaining():
    """Resume the unfinished probe after the documented harness assertion.

    Already-passed termbase/payload tests are not repeated. Execute the same
    remaining test statements as main, with their real locked inputs restored.
    """
    assert not (JOB / 'handoff-locks.json').exists()
    candidate_path = AREA / 'scripts/novel_pipeline.py'
    original = load_code(PIPELINE, 'c_review_original', root_paths=True)
    candidate = load_code(candidate_path, 'c_review_candidate', root_paths=True)
    tree_after = ast.parse(candidate_path.read_text(encoding='utf-8'))
    _, rows = read_tsv(ROOT / 'data/nomenclature/items.tsv')
    items = {r['item_id']: r for r in rows}
    _, rows = read_tsv(ROOT / 'data/research/sources.tsv')
    sources = {r['source_id']: r for r in rows}
    errors = []
    nm_tables = {'english-precedents': candidate._load_nomenclature_table('english-precedents', errors, nomenclature_dir=ROOT / 'data/nomenclature')}
    after_enpr = candidate._load_nomenclature_table('english-precedents', errors, nomenclature_dir=AREA / 'nomenclature')
    assert not errors
    payload = json.loads((JOB / 'payload-projection-verification.json').read_text(encoding='utf-8'))
    enpr_diff = payload['enpr_diff']
    checks = json.loads((JOB / 'termbase-verification.json').read_text(encoding='utf-8'))['cases']
    lock_results = json.loads((JOB / 'input-lock-verification.json').read_text(encoding='utf-8'))
    plock = json.loads((PJOB / 'handoff-locks.json').read_text(encoding='utf-8'))
    task_id = json.loads((JOB / 'identity-evidence.json').read_text(encoding='utf-8'))['first_event']['thread_id']
    critical_sha = digest(ROOT / 'build/zh-critical.txt')
    expected = {PIPELINE: 'B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A',
                PJOB / 'handoff-locks.json': 'FF790364997AF0614499AF969B385AB3C509E5BE80B54084BA29AB436873C254',
                ROOT / 'data/nomenclature/discovery/m3-retired-entities-20261007.adjudication.md': 'F0BE58BF69AA278FA3E5FBAAC7C82CD9E9C21CC4084428E3DE541313C8F901C8'}
    tree = ast.parse(Path(__file__).read_text(encoding='utf-8'))
    body = next(n.body for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
    start = next(i for i,n in enumerate(body) if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == 'p_tree')
    environment = {**globals(), **locals()}
    print('Resume permission/ENPR/final-lock blocks only; prior passing test artifacts retained', flush=True)
    exec(compile(ast.Module(body=body[start:], type_ignores=[]), __file__, 'exec'), environment)


if __name__ == '__main__':
    if '--resume' in sys.argv:
        resume_remaining()
    else:
        main()
