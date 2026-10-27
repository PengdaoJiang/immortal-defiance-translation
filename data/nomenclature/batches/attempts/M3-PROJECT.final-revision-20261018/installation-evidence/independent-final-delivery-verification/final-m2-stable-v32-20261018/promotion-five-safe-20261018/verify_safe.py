"""Bounded five-P/53 transport checks only. Never full QA, guard or assembly."""
import ast
import copy
import csv
import hashlib
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]
PBASE = ROOT / 'build/native-construction/m3-p-places-materials-20261013/promotion-residual-53-20261018'
COMBO = ROOT / 'build/native-construction/m3-final-combination-astra-20261013/promotion-five-successor-20261018'
OLD = ROOT / 'build/native-construction/m3-final-combination-astra-20261013/final-installation-candidate-20261018'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'scripts'))
import novel_pipeline as p

inputs = {}
json_cache = {}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def include(path):
    key = path.relative_to(ROOT).as_posix()
    inputs[key] = {'path': key, 'sha256': sha(path), 'bytes': path.stat().st_size}
    return path


def load(path):
    include(path)
    if path not in json_cache:
        json_cache[path] = json.loads(path.read_text(encoding='utf-8'))
    return json_cache[path]


def jsonl(path):
    return [json.loads(line) for line in include(path).read_text(encoding='utf-8').splitlines() if line.strip()]


def locked(ref):
    path = ROOT / ref['path']
    assert sha(path) == ref['sha256'], ref
    if 'bytes' in ref: assert path.stat().st_size == ref['bytes'], ref
    return load(path)


def table(path):
    with include(path).open(encoding='utf-8', newline='') as handle:
        return list(csv.DictReader(handle, delimiter='\t'))


def differences(a, b, pointer=''):
    if isinstance(a, dict) and isinstance(b, dict):
        return [result for key in sorted(set(a) | set(b)) for result in
                ([{'pointer': pointer + '/' + key, 'old': a.get(key), 'new': b.get(key)}] if key not in a or key not in b
                 else differences(a[key], b[key], pointer + '/' + key))]
    return [] if a == b else [{'pointer': pointer, 'old': a, 'new': b}]


def write(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')


def pointer(document, value):
    assert value.startswith('/')
    for key in value[1:].split('/'):
        key = key.replace('~1', '/').replace('~0', '~')
        document = document[int(key)] if isinstance(document, list) else document[key]
    return document


def main():
    code = include(ROOT / 'scripts/novel_pipeline.py')
    assert sha(code) == '564C2A2EA6C7C198521B5E6A69D4FDF2150497AE17B03B18A2C1DBB767B77094'
    inherited_summary = load(OUT.parent / 'promotion-residual-53-20261018/summary.json')
    assert inherited_summary['actual_promoted'] == inherited_summary['local_block_promoted'] == 3302
    assert inherited_summary['residual_count'] == 53
    for relative in ('promotion-residual-53-20261018/REPORT.md', 'promotion-residual-53-20261018/output-locks.json',
                     'final-installation-delta/REPORT.md', 'final-installation-delta/output-locks.json'):
        include(OUT.parent / relative)
    include(ROOT / 'AGENTS.md')
    protected = {'scripts/novel_pipeline.py': sha(code),
        'data/governance/task-receipts.tsv': 'C8EB5A5AD585C3C9D331E3851E5A832A65E5AF6C1838B31A5739202C0DF0B4A2',
        'data/nomenclature/manifest.json': 'DCA6017B221DA507038CA48D9E5BF4604111A298CC90069DA62566A946A28B23',
        'data/editorial/m2-chinese-nomenclature-snapshot.json': '4D4DC08565F74F1E07C38214E16FADFD005F968DC0DD60CC5DE67DEEF9DD5418',
        'data/editorial/gate.json': 'E6F6266D36D20F9D815EFC848D26FC08EE947A7CF63D018712A0A5F774747DE7'}
    for relative, digest in protected.items(): assert sha(include(ROOT / relative)) == digest
    handoff = locked({'path': (PBASE / 'final-five-P-20261018/handoff.json').relative_to(ROOT).as_posix(),
        'sha256': 'E63F8903A52DDE5BEDCD0C9A7FCA8163764D188F2792657D0E3DF4CBCD40AC2D'})
    output_lock = locked({'path': (PBASE / 'final-five-P-20261018/output-locks.json').relative_to(ROOT).as_posix(),
        'sha256': '21E5E7447632BC6B5844991600798BA6BEFC5FDECAB90A1D464403BB6E15A234'})
    for ref in output_lock['files']:
        assert sha(include(ROOT / ref['path'])) == ref['sha256']
    include(PBASE / 'final-five-P-20261018/confirmation.md')
    include(PBASE / 'v2/revision.md'); include(PBASE / 'v3-1430-one-character/confirmation.md')
    selection = locked(handoff['selection'])
    actual_bindings = locked({'path': (COMBO / 'signed-five-P-archive/actual-five-P-bindings.json').relative_to(ROOT).as_posix(),
        'sha256': '02E226665FC956F898BDF3703C95AB9CD034DF00DA60B058188DEF1974F78125'})
    v2 = jsonl(PBASE / 'v2/exact-n4-delta.jsonl')
    assert sha(PBASE / 'v2/exact-n4-delta.jsonl') == 'E9B0715C0C1BF8F480642C7B616B7E6D80183D31CEFBB0CD40AC2E4B0DF6510D'
    v1 = jsonl(PBASE / 'exact-n4-delta.jsonl')
    revisions = jsonl(PBASE / 'v2/exact-six-condition-delta.jsonl')
    old_by_id = {row['item_id']: row for row in v1}
    revised_by_id = {row['item_id']: row for row in revisions}
    changed = []
    for row in v2:
        iid = row['item_id']
        expected = copy.deepcopy(old_by_id[iid])
        if iid in revised_by_id:
            revision = revised_by_id[iid]
            assert expected['after']['conditions_and_limits'] == revision['before']
            expected['after']['conditions_and_limits'] = revision['after']
            changed.append(iid)
        assert row == expected, iid
    assert set(changed) == {'NOM-000469', 'NOM-000691', 'NOM-000779', 'NOM-000976', 'NOM-001183', 'NOM-001502'}
    overlay = jsonl(PBASE / 'v3-1430-one-character/exact-1430-condition-delta.jsonl')
    assert len(overlay) == 1 and overlay[0]['item_id'] == 'NOM-001430'
    assert sha(PBASE / 'v3-1430-one-character/exact-1430-condition-delta.jsonl') == 'D8E5B7471DEE05A8E229654845F37365FA0E07E50FF2C3D64857F44A02FD88D8'
    effective = {row['item_id']: copy.deepcopy(row) for row in v2}
    correction = overlay[0]
    assert effective['NOM-001430']['after']['conditions_and_limits'] == correction['before']
    assert correction['before'].replace('久帝1973P37黑发天尊', '久帝1973P37黑发跃天尊') == correction['after']
    effective['NOM-001430']['after']['conditions_and_limits'] = correction['after']
    archives = []
    map_specs = [('prepared-standard', 13, '5AF48A1F6B086D972A0408EEB9D57B4C4B5721C90B35A24735A33C7C8BF22CA6'),
        ('1430-overlay', 6, 'B84CDA43A942E218C16DAD43C51531B97846FB969C14415E42A9C8DD6FC8B717'),
        ('signed-five-P-archive', 10, 'C90E784A15ECF61A1D8E9B494637AA3AB7CC53D281C2843B08FB17049127066E')]
    for directory, count, digest in map_specs:
        path = COMBO / directory / 'source-target-hash-manifest.jsonl'
        assert sha(path) == digest
        mapping = jsonl(path); assert len(mapping) == count
        for row in mapping:
            locations = [ROOT / row[key] for key in ('source_path', 'candidate_local_path', 'formal_target_path')]
            digests = [sha(include(path)) for path in locations]
            assert len(set(digests + [row['source_sha256'], row['candidate_sha256']])) == 1
            archives.append({'formal_target_path': row['formal_target_path'], 'sha256': digests[0], 'source_path': row['source_path']})
    assert len(archives) == len({row['formal_target_path'] for row in archives}) == 29
    for part in ('raw13', 'overlay6', 'signed-P10'):
        load(ROOT / ('build/native-construction/root-m3-final-install-20261018/promotion-' + part + '-archive-installation.json'))
    # Compare the current readable view with v2 prose plus exactly the one
    # original-P-authorized character; never edit the literary source.
    prose = include(PBASE / 'v2/producer.md').read_text(encoding='utf-8')
    md = correction['producer_md_replacement']
    assert prose.count(md['before']) == 1
    expected_prose = prose.replace(md['before'], md['after'])
    current_views = [row for row in archives if row['sha256'] == '02B2B34E9C992DF8E5BC6F90900E61BA375EAD9117563A69FA549006C83201A6']
    assert len(current_views) == 1
    assert (ROOT / current_views[0]['formal_target_path']).read_text(encoding='utf-8') == expected_prose
    tables = {name: table(OLD / 'candidate-root/nomenclature' / (name + '.tsv')) for name in ('items', 'forms', 'rendering-candidates')}
    terms = {name: table(OLD / 'candidate-root/termbase' / (name + '.tsv')) for name in ('entities', 'terms', 'aliases', 'term-variants')}
    owners = {row['item_id']: row for row in tables['items']}
    rend = {row['item_id']: row for row in tables['rendering-candidates'] if row['status'] == 'approved'}
    signed_by_batch = {row['batch_id']: row for row in handoff['packages']}
    actual_by_batch = {row['batch_id']: row for row in actual_bindings['packages']}
    metadata_changes, packages, local_declarations, newly_attached = [], [], {}, []
    structured_pointer_count = 0
    allowed_metadata = {'/producer_task_id', '/actual_producer_confirmation', '/candidate_state',
        '/mechanical_preparation/actual_P_pending', '/mechanical_preparation/final_producer_confirmed',
        '/final_binding_and_inheritance/current_confirmation_and_applicable_independent_responsibility_pending',
        '/final_binding_and_inheritance/current_original_P_confirmed',
        '/final_binding_and_inheritance/applicable_independent_responsibility_pending',
        '/promotion_1430_exact_condition_successor/actual_standard_P_confirmation_pending'}
    for package in selection['packages']:
        batch, signed_ref = package['batch_id'], signed_by_batch[package['batch_id']]
        baseline = locked(package['actual_prior_P'])
        unsigned = locked(package['unsigned_P'])
        signed = locked({'path': signed_ref['signed_path'], 'sha256': signed_ref['signed_sha256']})
        assert sha(ROOT / actual_by_batch[batch]['formal_output_path']) == signed_ref['signed_sha256']
        assert actual_by_batch[batch]['actual_P_output_sha256'] == signed_ref['signed_sha256']
        diff = differences(unsigned, signed)
        assert all(row['pointer'] in allowed_metadata for row in diff), diff
        metadata_changes.append({'batch_id': batch, 'changes': diff})
        assert signed['producer_task_id'] == '/root/m3_p_places_materials'
        for key in ('subject_sha256', 'input_manifest_sha256'):
            assert signed[key] == unsigned[key] == baseline[key] == package[key]
        assert signed['item_records'] == unsigned['item_records']
        reduced = copy.deepcopy(signed['item_records'])
        changed_ids = []
        for index, record in enumerate(reduced):
            iid = record['item_id']
            if iid not in effective: continue
            delta = effective[iid]
            assert delta['batch_id'] == batch and delta['target_pointer'] == '/item_records/' + str(index) + '/n4_system_review/promotion_representation'
            assert delta['baseline_producer'] == {key: package['actual_prior_P'][key] for key in ('path', 'sha256')}
            assert baseline['item_records'][index]['n4_system_review'] == delta['precondition']['n4_system_review']
            assert 'promotion_representation' not in baseline['item_records'][index]['n4_system_review']
            declaration = record['n4_system_review'].pop('promotion_representation')
            assert declaration == delta['after']
            errors = p._validate_m3_promotion_representation(declaration, item=owners[iid], approved_renderings=[rend[iid]],
                termbase_tables=terms, producer_task_id=signed['producer_task_id'], label=iid,
                nomenclature_tables=tables, item_record=signed['item_records'][index], producer_attachments=signed.get('attachments', []))
            assert errors == [], (iid, errors)
            for reference in declaration['evidence']:
                assert sha(include(ROOT / reference['path'])) == reference['sha256']
                if 'pointer' in reference:
                    target = pointer(load(ROOT / reference['path']), reference['pointer'])
                    assert target['item_id'] == iid
                    structured_pointer_count += 1
            inheritance = declaration['current_use_inheritance']
            assert {key: inheritance[key] for key in ('path', 'sha256')} == delta['baseline_producer']
            original = load(ROOT / inheritance['path'])
            assert pointer(original, inheritance['item_record_pointer']) == baseline['item_records'][index]
            assert pointer(original, inheritance['actual_uses_pointer']) == baseline['item_records'][index]['actual_uses']
            assert pointer(original, inheritance['effective_chain_pointer']) == baseline['item_records'][index]['effective_inherited_literary_chain']
            inherited_a = inheritance['current_adjudication']
            a_record = pointer(locked({key: inherited_a[key] for key in ('path', 'sha256')}), inherited_a['pointer'])
            assert a_record['item_id'] == iid and a_record['disposition'] == 'accepted' and a_record['selected_rendering_id'] == rend[iid]['rendering_id']
            structured_pointer_count += 4
            local_declarations[iid] = declaration
            changed_ids.append(iid)
        assert reduced == baseline['item_records'], batch
        assert all(a.get('actual_uses') == b.get('actual_uses') for a, b in zip(signed['item_records'], baseline['item_records'], strict=True))
        old_attachments = baseline.get('attachments', [])
        assert all(row in signed.get('attachments', []) for row in old_attachments)
        for reference in signed.get('attachments', []):
            if reference in old_attachments: continue
            assert sha(include(ROOT / reference['formal_target_path'])) == reference['sha256']
            newly_attached.append({'batch_id': batch, 'reference': reference})
        packages.append({'batch_id': batch, 'items': len(reduced), 'new_relations': len(changed_ids),
            'unchanged_items': len(reduced) - len(changed_ids), 'all_records_equal_after_only_relation_removal': True,
            'actual_uses_equal': True, 'subject_and_input_equal': True, 'signed_P_only_metadata_diff': True})
    assert len(local_declarations) == 53 and sum(row['items'] for row in packages) == 626
    # Same real AST block as the previous diagnostic, now strictly restricted
    # to the 53 residual items. Current C/A not frozen: the supplied map below
    # is a LOCAL P-only structural fixture, never an accepted package export.
    module = ast.parse(code.read_text(encoding='utf-8'))
    fn = next(node for node in module.body if isinstance(node, ast.FunctionDef) and node.name == 'validate_nomenclature')
    index = next(index for index, node in enumerate(fn.body) if isinstance(node, ast.AnnAssign)
        and isinstance(node.target, ast.Name) and node.target.id == 'canonical_promotions')
    block = fn.body[index:index + 2]
    assert isinstance(block[1], ast.If) and ast.unparse(block[1].test) == 'required_seed_forms is None'
    environment = {'required_seed_forms': None, 'loaded_seed_tables': terms,
        'active_items': [owners[iid] for iid in local_declarations],
        'approved_rendering_forms': {iid: rend[iid]['english_form'].strip() for iid in local_declarations},
        'accepted_promotion_representations': {}}
    compiled = compile(ast.Module(body=block, type_ignores=[]), str(code), 'exec')
    exec(compiled, environment); assert sum(environment['canonical_promotions'].values()) == 0
    environment['accepted_promotion_representations'] = local_declarations
    exec(compiled, environment); assert sum(environment['canonical_promotions'].values()) == 53
    for relative, digest in protected.items(): assert sha(ROOT / relative) == digest
    write('checks.json', {'canonical_task_id': '/root/m3_final_delivery_verification_sol', 'packages': packages,
        'v2_exact_six_changed_ids': changed, '1430_only_condition_character_overlay': True,
        'current_readable_prose_only_one_character_delta': True, 'archive_mappings_checked': len(archives),
        'new_attachment_references_checked': len(newly_attached), '53_local_helper_errors': 0,
        'new_attachment_distinct_formal_targets': len({row['reference']['formal_target_path'] for row in newly_attached}),
        'structured_evidence_and_current_use_pointers_checked': structured_pointer_count,
        'local_P_only_predicate_without_relation': 0, 'local_P_only_predicate_with_structurally_valid_relation': 53,
        'inherited_old_promoted_count_not_recomputed': 3302,
        'no_current_C_A_acceptance_or_full_QA_guard_assembly_claim': True, 'protected_unchanged': protected})
    write('metadata-differences.json', metadata_changes)
    write('archive-checks.json', {'mappings': archives, 'new_attachments': newly_attached})
    write('input-locks.json', {'canonical_task_id': '/root/m3_final_delivery_verification_sol', 'files': [inputs[key] for key in sorted(inputs)]})
    for row in inputs.values():
        path = ROOT / row['path']
        assert sha(path) == row['sha256'] and path.stat().st_size == row['bytes']
    outputs = [{'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path), 'bytes': path.stat().st_size}
        for path in sorted(OUT.iterdir()) if path.is_file() and path.name not in ('input-locks.json', 'output-locks.json')]
    write('output-locks.json', {'canonical_task_id': '/root/m3_final_delivery_verification_sol',
        'safe_P_and_transport_segment_only_not_C_A_or_acceptance': True, 'files': outputs})
    print(json.dumps({'packages': len(packages), 'records': 626, 'new_relations': 53, 'archive_mappings': 29,
        'local_structural_errors': 0, 'C_A_not_yet_accepted': True, 'inputs': len(inputs), 'outputs': len(outputs),
        'report_sha256': sha(OUT / 'REPORT.md'), 'input_lock_sha256': sha(OUT / 'input-locks.json'),
        'output_lock_sha256': sha(OUT / 'output-locks.json')}))


if __name__ == '__main__': main()
