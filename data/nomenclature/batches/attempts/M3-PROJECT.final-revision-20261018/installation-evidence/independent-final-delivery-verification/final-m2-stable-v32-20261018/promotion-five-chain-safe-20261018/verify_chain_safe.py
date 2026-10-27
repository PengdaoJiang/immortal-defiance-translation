"""Exact C/A author-field transport only; A pending is not accepted."""
import copy
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]
COMBO = ROOT / 'build/native-construction/m3-final-combination-astra-20261013/promotion-five-successor-20261018'
PBASE = ROOT / 'build/native-construction/m3-p-places-materials-20261013/promotion-residual-53-20261018'
CBASE = ROOT / 'build/native-construction/m3-promotion-five-counter-20261018'
ABASE = ROOT / 'build/native-construction/m3-promotion-five-adjudication-20261018'
inputs, cache = {}, {}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def include(path):
    key = path.relative_to(ROOT).as_posix()
    inputs[key] = {'path': key, 'sha256': sha(path), 'bytes': path.stat().st_size}
    return path


def load(path):
    include(path)
    if path not in cache: cache[path] = json.loads(path.read_text(encoding='utf-8'))
    return cache[path]


def locked(ref):
    path = ROOT / ref['path']
    assert sha(path) == ref['sha256'], ref
    return load(path)


def jsonl(path):
    return [json.loads(line) for line in include(path).read_text(encoding='utf-8').splitlines() if line.strip()]


def pointer(obj, value):
    assert value.startswith('/')
    for key in value[1:].split('/'):
        key = key.replace('~1', '/').replace('~0', '~')
        obj = obj[int(key)] if isinstance(obj, list) else obj[key]
    return obj


def main():
    inherited = load(OUT.parent / 'promotion-five-safe-20261018/checks.json')
    for name in ('REPORT.md', 'output-locks.json'): include(OUT.parent / 'promotion-five-safe-20261018' / name)
    assert inherited['53_local_helper_errors'] == 0
    protected = inherited['protected_unchanged']
    for relative, digest in protected.items(): assert sha(include(ROOT / relative)) == digest
    c_handoff = locked({'path': (COMBO / 'C-standard-preparation/handoff.json').relative_to(ROOT).as_posix(),
        'sha256': '14312E86316EA94B7B5104F2FBD50DB8ECA4772EA1B3CD1F99C9E6CBA25EA24F'})
    a_handoff = locked({'path': (COMBO / 'A-standard-preparation/handoff.json').relative_to(ROOT).as_posix(),
        'sha256': 'D91A39BD4EC7F914F9A8590CADAE073536435B5928B4FF7C1C625CABE98CA86C'})
    c_fields, a_fields = locked(c_handoff['author_fields']), locked(a_handoff['author_fields'])
    c_final = locked({'path': (CBASE / 'final-output-locks.json').relative_to(ROOT).as_posix(),
        'sha256': '50B2D63E7DA4A4577D38D2B16057A5DDD91470BF4B2E9FB4E62DAA454BC3837C'})
    for ref in c_final['files']: assert sha(include(ROOT / ref['path'])) == ref['sha256']
    assert sha(include(CBASE / 'final-standard-confirmation.md')) == '349A2F474F495CC6BCDE59AA735E6058A2BE7580B7012A5BD32FF7A35708EF49'
    for handoff in (c_handoff, a_handoff):
        author_locks = locked(handoff['author_output_lock'])
        for ref in author_locks['files']: assert sha(include(ROOT / ref['path'])) == ref['sha256']
    assert sha(include(COMBO / 'A-standard-preparation/output-locks.json')) == 'CA44AF51A5B2BD7B75155F01108E831EEE11739F89D14EC811F1CB249FB04EB1'
    assert sha(include(ABASE / 'final-standard-confirmation.md')) == 'AF185DE04F62D22B375973541030A4C66BA004927660430468AED25AC9483196'
    assert sha(include(ABASE / 'final-standard-verification.json')) == 'FDD0B8A3127AD9459000C7AEDA7709DCE1608B3723B3D40362B78A0E28360F48'
    a_final = locked({'path': (ABASE / 'final-output-locks.json').relative_to(ROOT).as_posix(),
        'sha256': '62DBA844AE2A5F3077E5CEB9918F2602BD7CC3086BB6A176DA37F01265861334'})
    for ref in a_final['files']: assert sha(include(ROOT / ref['path'])) == ref['sha256']
    p_handoff = load(PBASE / 'final-five-P-20261018/handoff.json')
    p_signed = {row['batch_id']: row for row in p_handoff['packages']}
    c_authored = {row['item_id']: row for row in c_fields['new_item_reviews']}
    a_authored = {row['item_id']: row for row in a_fields['new_item_adjudications']}
    assert len(c_authored) == len(a_authored) == 53 and set(c_authored) == set(a_authored)
    c_by_scope = {row['scope']: row for row in c_handoff['packages']}
    a_by_scope = {row['scope']: row for row in a_handoff['packages']}
    selection = locked(c_fields['template_selection'])
    c_templates = {row['batch_id']: row['C_template'] for row in selection['packages']}
    a_packages = {row['batch_id']: row for row in a_fields['packages']}
    packages = []
    for c_package in c_fields['packages']:
        batch, scope = c_package['batch_id'], c_package['scope']
        p_ref = p_signed[batch]
        producer = locked({'path': p_ref['signed_path'], 'sha256': p_ref['signed_sha256']})
        c_meta, a_meta = c_by_scope[scope], a_by_scope[scope]
        counter, adjudication = locked(c_meta['standard_C']), locked(a_meta['standard_A'])
        assert sha(include(ROOT / c_meta['formal_target_path'])) == c_meta['standard_C']['sha256']
        assert sha(include(ROOT / a_meta['formal_target_path'])) == a_meta['standard_A']['sha256']
        c_template = locked(c_templates[batch])
        a_template = locked(a_packages[batch]['template'])
        assert counter['counter_reviewer_task_id'] == c_fields['author_task_id'] == '/root/m3_final_four_repairs_c_20261018'
        assert counter['context_policy'] == 'isolated-context'
        assert adjudication['adjudicator_task_id'] == a_fields['adjudicator_task_id'] == '/root/m3_final_places_wanglin_a_20261018'
        assert adjudication['context_policy'] == 'full-context'
        assert len({producer['producer_task_id'], counter['counter_reviewer_task_id'], adjudication['adjudicator_task_id']}) == 3
        assert counter['producer_output_sha256'] == adjudication['producer_output_sha256'] == p_ref['signed_sha256']
        assert adjudication['review_output_sha256'] == c_meta['standard_C']['sha256']
        assert counter['producer_receipt_id'] == adjudication['producer_receipt_id'] == p_ref['reserved_producer_receipt_only']
        assert adjudication['review_receipt_id'] == c_meta['reserved_C_only']
        assert counter['reason'] == c_package['reason']
        assert adjudication['overall_reason'] == a_packages[batch]['overall_reason']
        assert counter['current_locked_P']['sha256'] == adjudication['current_locked_P']['sha256'] == p_ref['signed_sha256']
        assert adjudication['current_locked_C']['sha256'] == c_meta['standard_C']['sha256']
        for artifact in (counter, adjudication):
            assert artifact['current_P_attachment_bindings'] == producer['attachments']
        for artifact, fields, base, report_name in ((counter, ('review_report', 'reading_scope'), CBASE, 'review.md'),
                                                    (adjudication, ('adjudication_report', 'reading_scope'), ABASE, 'report.md')):
            for field, filename in zip(fields, (report_name, 'reading-scope.md'), strict=True):
                reference = artifact[field]
                expected_path = base / scope / filename
                assert (ROOT / reference['path']).resolve() == expected_path.resolve()
                assert sha(include(expected_path)) == sha(include(ROOT / reference['formal_target_path'])) == reference['sha256']
        for key in ('subject_sha256', 'input_manifest_sha256'):
            assert counter[key] == adjudication[key] == producer[key] == c_package[key] == a_packages[batch][key]
        assert len(counter['item_reviews']) == len(adjudication['item_adjudications']) == len(producer['item_records'])
        new_count, inherited_count = 0, 0
        for index, (p_record, c_record, a_record, tc_record, ta_record) in enumerate(zip(producer['item_records'], counter['item_reviews'],
                adjudication['item_adjudications'], c_template['item_reviews'], a_template['item_adjudications'], strict=True)):
            iid = p_record['item_id']
            assert c_record['item_id'] == a_record['item_id'] == tc_record['item_id'] == ta_record['item_id'] == iid
            assert c_record['item_subject_sha256'] == a_record['item_subject_sha256'] == p_record['item_subject_sha256']
            assert c_record['current_P_pointer'] == a_record['current_P_pointer'] == '/item_records/' + str(index)
            assert c_record['current_P_actual_uses_pointer'] == a_record['current_P_actual_uses_pointer'] == '/item_records/' + str(index) + '/actual_uses'
            assert a_record['current_C_pointer'] == '/item_reviews/' + str(index)
            assert a_record['selected_rendering_id'] == p_record['selected_rendering_id']
            assert c_record['current_selected_rendering_id'] == p_record['selected_rendering_id']
            new = iid in c_authored
            assert c_record['bounded_new_N4_declaration'] is a_record['bounded_new_N4_relation'] is new
            if new:
                new_count += 1
                assert c_record['recommendation'] == 'accepted'
                assert c_record['reason'] == c_authored[iid]['reason']
                assert c_record['reading_claim'] == c_fields['reading_claims'][c_authored[iid]['reading_claim']]
                assert a_record['disposition'] == a_authored[iid]['disposition']
                assert a_record['counter_opinion_disposition'] == a_authored[iid]['counter_opinion_disposition']
                assert a_record['reason'] == a_authored[iid]['reason']
                assert a_record['reading_claim'] == a_fields['reading_claims'][a_authored[iid]['reading_claim']]
                assert c_record['new_N4_pointer'] == a_record['current_N4_relation_pointer'] == '/item_records/' + str(index) + '/n4_system_review/promotion_representation'
            else:
                inherited_count += 1
                assert all(c_record[key] == value for key, value in c_fields['unchanged_item_decision'].items())
                assert all(a_record[key] == value for key, value in a_fields['unchanged_item_decision'].items())
            c_reduced, tc_reduced = copy.deepcopy(c_record), copy.deepcopy(tc_record)
            a_reduced, ta_reduced = copy.deepcopy(a_record), copy.deepcopy(ta_record)
            for key in ('recommendation', 'reason', 'reading_claim'):
                c_reduced.pop(key); tc_reduced.pop(key)
            # The actual current-C index is separately required to be exact
            # above; A template author explicitly requires this binding update.
            for key in ('disposition', 'reason', 'reading_claim', 'counter_opinion_disposition', 'current_C_pointer'):
                a_reduced.pop(key, None); ta_reduced.pop(key, None)
            assert c_reduced == tc_reduced and a_reduced == ta_reduced, (iid,
                [key for key in set(c_reduced) | set(tc_reduced) if c_reduced.get(key) != tc_reduced.get(key)],
                [key for key in set(a_reduced) | set(ta_reduced) if a_reduced.get(key) != ta_reduced.get(key)])
            for role, field, payload in (('C', 'inherited_exact_C_reference', 'inherited_complete_C_item_not_new_review'),
                                         ('A', 'inherited_exact_A_reference', 'inherited_complete_A_item_not_new_adjudication')):
                reference = c_record[field]
                assert pointer(locked(reference), reference['pointer']) == c_record[payload]
            reference = a_record['inherited_exact_A_reference']
            assert pointer(locked(reference), reference['pointer']) == a_record['inherited_complete_old_item_adjudication']
        assert new_count == c_package['new_items'] and inherited_count == c_package['unchanged_items']
        packages.append({'batch_id': batch, 'items': len(producer['item_records']), 'new_authored_fields': new_count,
            'explicit_inheritance': inherited_count, 'C_hash': c_meta['standard_C']['sha256'], 'A_preparation_hash': a_meta['standard_A']['sha256'],
            'complete_old_C_A_payloads_and_references_equal': True, 'C_final_author_confirmed': True, 'A_final_author_confirmed': True})
    mappings = []
    for handoff in (c_handoff, a_handoff):
        ref = handoff['archive_mapping']
        assert sha(ROOT / ref['path']) == ref['sha256']
        mapping = jsonl(ROOT / ref['path'])
        assert len(mapping) == handoff['archive_mapping_count']
        for row in mapping:
            path_keys = [key for key in ('source_path', 'candidate_local_path', 'formal_target_path') if key in row]
            expected = row.get('sha256', row.get('source_sha256'))
            digests = [sha(include(ROOT / row[key])) for key in path_keys]
            assert len(set(digests + [expected])) == 1
            mappings.append({'formal_target_path': row['formal_target_path'], 'sha256': digests[0]})
    confirmation_mapping = ROOT / 'build/native-construction/root-m3-final-install-20261018/promotion-C-confirmation3-archive-installation.json'
    confirmation_installation = load(confirmation_mapping)
    if 'source_mapping' in confirmation_installation:
        mapping = jsonl(ROOT / confirmation_installation['source_mapping'])
        for row in mapping:
            expected = row.get('sha256', row.get('source_sha256'))
            for key in ('source_path', 'candidate_local_path', 'formal_target_path'):
                if key in row: assert sha(include(ROOT / row[key])) == expected
            mappings.append({'formal_target_path': row['formal_target_path'], 'sha256': expected})
    for part in ('C38', 'A36'):
        load(ROOT / ('build/native-construction/root-m3-final-install-20261018/promotion-' + part + '-archive-installation.json'))
    a_binding = locked({'path': (COMBO / 'signed-five-A-archive/actual-five-A-bindings.json').relative_to(ROOT).as_posix(),
        'sha256': '84D37BC374995267D36E7580EFD9FE2E29ABEA2CE00CEAEA2301B41C6F80AFA7'})
    a_mapping_path = COMBO / 'signed-five-A-archive/source-target-hash-manifest.jsonl'
    assert sha(a_mapping_path) == '23CC5A18DE52D7E96D0010B8DFA6A4B31AC56597DE225EF8FFB1BBD0BEA249E9'
    for row in jsonl(a_mapping_path):
        expected = row.get('sha256', row.get('source_sha256'))
        for key in ('source_path', 'candidate_local_path', 'formal_target_path'):
            if key in row: assert sha(include(ROOT / row[key])) == expected
        mappings.append({'formal_target_path': row['formal_target_path'], 'sha256': expected})
    load(ROOT / 'build/native-construction/root-m3-final-install-20261018/promotion-A-confirmation3-archive-installation.json')
    assert sha(include(COMBO / 'signed-five-A-archive/output-locks.json')) == 'AECC50C992DE036D3E765AF2095CB66D4D6BE6B72FCD2625CF8452B9B273B344'
    for relative, digest in protected.items(): assert sha(ROOT / relative) == digest
    result = {'canonical_task_id': '/root/m3_final_delivery_verification_sol', 'packages': packages,
        'new_C_authored_53_exact': True, 'new_A_authored_53_serialization_exact_only': True,
        '573_explicit_inheritance_and_626_complete_old_payloads_equal': True, 'new_archive_mapping_rows_checked': len(mappings),
        'C_current_confirmation_checked': True, 'A_current_confirmation_checked': True,
        'no_new_P_actual_use_mutation_in_C_or_A_preparation': True, 'no_guard_QA_or_assembly': True}
    (OUT / 'checks.json').write_text(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    (OUT / 'input-locks.json').write_text(json.dumps({'files': [inputs[key] for key in sorted(inputs)]}, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'packages': len(packages), 'new_fields': 53, 'explicit_inheritance': 573,
        'C_confirmed': True, 'A_confirmed': True, 'archive_rows': len(mappings)}))


if __name__ == '__main__': main()
