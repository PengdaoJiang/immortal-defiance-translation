"""One exact original-P forbidden-field successor; no M2/guard/signature writes."""
import copy
import json
import shutil
from pathlib import Path
from prepare_use_association import sha, js, jl, save, savejl, rel, verify, pointer
from compose_scoped_candidate import load_table, write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model

ROOT = Path(__file__).resolve().parents[3]
W = Path(__file__).resolve().parent
TASK = '/root/m3_final_combination_astra'
PRE = W / 'all-scopes-v28'
OUT = W / 'all-scopes-v29'
PREP = W / 'prepared-materials-558-v31'
AR = W / 'evidence-archive-v35'
TARGET = 'data/nomenclature/batches/attempts/M3-final-20261013-evidence'
P = ROOT / 'build/native-construction/m3-p-places-materials-20261013/materials-558-forbidden-return-20261015'
OLD = ROOT / 'data/nomenclature/batches/attempts/M3-N2N4-20261011-MATERIALS.final-20261013.producer.json'
AP = ROOT / 'data/nomenclature/batches/attempts/M3-N2N4-20261011-MATERIALS.final-20261013-adjudication/adjudication.json'
ITEM = 'NOM-000558'


def ref(p): return {'path': rel(p), 'sha256': sha(p)}


def main():
    assert not OUT.exists() and not PREP.exists() and not AR.exists()
    locks = [verify(PRE / 'output-locks.json', 'C2A4C5E96084810E405C4C3ACEC52F7F0E488323AE17A0B1B9DD9ABE11EE0171'),
             verify(P / 'output-locks.json', '06169E1C732D108C9B17064963958D4FF6AD602740B1C4323A275CD419F00577'),
             verify(P / 'input-locks.json', '3AC1F6B851993ABFB7AE406773C8C86B76B6D37E80CD266FF6F12D106850E536')]
    assert sha(OLD) == '4BA93E48FC5D6DEB64740CF945E601756D3ED6A4B6F8B2CFCC8C3A11099E98C0'
    assert sha(AP) == '9C8FF2EA73763CDA88583BAF08E00F89BEF246AF13897F57F61E4365EA092D7C'
    old, actual_a = js(OLD), js(AP)
    assert actual_a['disposition'] == 'rework-required' and actual_a['disposition_counts'] == {'accepted': 145, 'rework-required': 1}
    deltas = jl(P / 'exact-current-delta.jsonl'); successor, = jl(P / 'current-owner-successor.jsonl')
    assert len(deltas) == 2
    before, after = deltas[0]['before'], deltas[0]['after']
    for d in deltas:
        assert d['item_id'] == ITEM and d['before'] == before and d['after'] == after
        path = ROOT / d['asset']; assert sha(path) == d['asset_sha256']
        obj = jl(path)[d['line_1_based'] - 1] if 'line_1_based' in d else js(path)
        parent, key = pointer(obj, d['json_pointer']); assert parent[key] == before
    original_record = next(r for r in old['item_records'] if r['item_id'] == ITEM)
    old_owner = original_record['exact_current_projection']['promotion']['owner_rows'][0]
    expected = copy.deepcopy(old_owner); expected['en_forbidden'] = after
    assert expected == successor['current_owner_row_after']

    dest = OUT / 'candidate-root'
    shutil.copytree(PRE / 'candidate-root', dest)
    shutil.copytree(PRE / 'installation-root', OUT / 'installation-root')
    for p in PRE.iterdir():
        if p.is_file() and (p.suffix == '.tsv' or p.name == 'successor-id-allocation.jsonl'):
            shutil.copyfile(p, OUT / p.name)
    cols, terms = load_table(dest / 'termbase/terms.tsv')
    row = next(r for r in terms if r['term_id'] == 'TERM-0343')
    assert row == old_owner
    row['en_forbidden'] = after
    write_tsv(dest / 'termbase/terms.tsv', cols, terms)
    mat = dest / 'materialization'
    handoffs = jl(mat / 'exact-scope-P-handoffs.jsonl'); hby = {r['item_id']: r for r in handoffs}
    h = hby[ITEM]
    assert h['current_owner_row'] == old_owner
    historical = copy.deepcopy(h['standard_owner']['fields'])
    assert historical == successor['current_carrier_precedence']['historical_owner_fields_preserved']
    h['current_owner_row'] = copy.deepcopy(expected)
    h['current_original_P_forbidden_return'] = copy.deepcopy(successor)
    assert h['standard_owner']['fields'] == historical
    savejl(mat / 'exact-scope-P-handoffs.jsonl', handoffs)
    priority = js(mat / 'current-P-priority-requirements.json')
    priority.setdefault(ITEM, {})['current_original_P_forbidden_return'] = copy.deepcopy(successor)
    save(mat / 'current-P-priority-requirements.json', priority)
    for p in P.iterdir():
        if p.is_file(): shutil.copyfile(p, mat / ('materials-558-original-P-' + p.name))
    allowed = {'termbase/terms.tsv', 'materialization/exact-scope-P-handoffs.jsonl',
               'materialization/current-P-priority-requirements.json'}
    for p in (PRE / 'candidate-root').rglob('*'):
        if p.is_file() and p.relative_to(PRE / 'candidate-root').as_posix() not in allowed:
            assert sha(p) == sha(dest / p.relative_to(PRE / 'candidate-root'))
    _, oldterms = load_table(PRE / 'candidate-root/termbase/terms.tsv')
    changed_cells = [(a['term_id'], k, a[k], b[k]) for a, b in zip(oldterms, terms, strict=True) for k in a if a[k] != b[k]]
    assert changed_cells == [('TERM-0343', 'en_forbidden', before, after)]
    np, tables, owners, tb, sources = model(dest)
    consumers = sorted(i for i, r in owners.items() if r['canonical_owner_id'] == 'TERM-0343')
    assert consumers == [ITEM]
    # M2 does not consume termbase English. Its complete candidate inputs stayed byte-identical.
    # No3355 pairwise scan or M3 guard is needed to establish this one-cell dependency boundary.
    subject = np.nomenclature_item_subject_sha256(ITEM, 'M3', item_owners=owners, tables=tables,
        research_source_metadata=sources, termbase_tables=tb)
    assert subject != original_record['item_subject_sha256']
    assert np.m3_item_promotion_projection(ITEM, item_owners=owners, termbase_tables=tb)['owner_rows'] == [expected]
    for r in successor['preserved']['rendering_candidates']:
        current = next(v for v in tables['rendering-candidates'] if v['rendering_id'] == r['rendering_id'])
        assert current['english_form'] == r['english_form'] and current['status'] == r['status']

    previous = W / 'evidence-archive-v34/installation-root' / TARGET / 'archive-index-v33.json'
    verify(W / 'evidence-archive-v34/output-locks.json', '89ED7BF85D51007F98C390D1A8A8FBF83877A140B7C7C480D746539AA6F624BA')
    idx = js(previous); known = {(r['original_path'], r['sha256']) for r in idx['files']}; added = []
    def archive(p, digest, role):
        assert sha(p) == digest
        if (rel(p), digest) in known: return
        dst = AR / 'installation-root' / TARGET / 'original-files-v34' / rel(p)
        dst.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(p, dst)
        entry = {'original_path': rel(p), 'sha256': digest, 'bytes': p.stat().st_size,
                 'candidate_local_path': rel(dst), 'formal_target_path': dst.relative_to(AR / 'installation-root').as_posix(),
                 'role': role, 'installed': False}
        idx['files'].append(entry); known.add((rel(p), digest)); added.append(entry)
    for lock in locks[1:]:
        archive(ROOT / lock['path'], lock['sha256'], 'Same-original-P one-field return exact lock')
        for r in lock['files']:
            if r['path'].startswith(rel(W) + '/'): continue
            archive(ROOT / r['path'], r['sha256'], 'Exactly locked MATERIALS558 original-P return and actual prior P/C/A; no altered authorship')
    a_lock = verify(AP.parent / 'output-locks.json', '200D147CD171E1D921AC0945E6F17E3F5642B426F5CC3A979DD638C808CD421E')
    for r in a_lock['files']:
        archive(ROOT / r['path'], r['sha256'], 'Complete actual MATERIALS A,145adoptions/F01rework and original precise responsibility/reading boundaries')
    for r in old['actual_producer_confirmation'].get('confirmation_and_interpretation_artifacts', []):
        archive(ROOT / r['path'], r['sha256'], 'Actual signed predecessor direct confirmation/interpretation retained')
    idx['predecessor_index'] = ref(previous)
    idx['current_addition_scope'] = 'MATERIALS558 one current forbidden field; complete actual145accepted/one-rework A and direct original-P return. Existing necessary literary evidence reused, not reopened or broadly recopied.'
    archivepath = AR / 'installation-root' / TARGET / 'archive-index-v34.json'
    save(archivepath, idx); save(AR / 'qa.json', {'added_files': added, 'inherited_index': ref(previous), 'script': ref(Path(__file__))}); files_lock(AR)

    PREP.mkdir(parents=True)
    attachments = copy.deepcopy(old['attachments'])
    for a in attachments: assert sha(ROOT / a['candidate_local_path']) == a['sha256']
    ha = next(a for a in attachments if a['formal_target_path'].endswith('/exact-P-scope-handoffs.jsonl'))
    package_handoffs = jl(ROOT / ha['candidate_local_path'])
    hi = next(i for i, r in enumerate(package_handoffs) if r['item_id'] == ITEM)
    assert package_handoffs[hi]['current_owner_row'] == old_owner
    package_handoffs[hi] = copy.deepcopy(h)
    savejl(PREP / 'exact-P-scope-handoffs.jsonl', package_handoffs)
    ca = next(a for a in attachments if a['formal_target_path'].endswith('/complete-package-condition-carriers.jsonl'))
    conditions = jl(ROOT / ca['candidate_local_path'])
    inherited_condition_count = len(conditions)
    conditions.append({'package': 'materials', 'item_id': ITEM, 'current_original_P_forbidden_return': successor,
        'actual_A': ref(AP), 'boundary': 'This exact current owner field overrides only historical forbidden values; all inherited full uses/voices/form limits remain.'})
    savejl(PREP / 'complete-package-condition-carriers.jsonl', conditions)
    shutil.copyfile(P / 'current-owner-successor.jsonl', PREP / 'current-owner-successor.jsonl')
    shutil.copyfile(P / 'exact-current-delta.jsonl', PREP / 'exact-original-P-delta.jsonl')
    records = copy.deepcopy(old['item_records']); bindings = []
    aby = {r['item_id']: (n, r) for n, r in enumerate(actual_a['item_adjudications'])}
    for record in records:
        item = record['item_id']; n, disposition = aby[item]
        assert disposition['item_subject_sha256'] == record['item_subject_sha256']
        assert record['m2_item_subject_sha256'] == np.nomenclature_item_subject_sha256(item, 'M2', item_owners=owners, tables=tables)
        current_hash = np.nomenclature_item_subject_sha256(item, 'M3', item_owners=owners, tables=tables,
            research_source_metadata=sources, termbase_tables=tb)
        if item == ITEM:
            assert disposition['disposition'] == 'rework-required'
            record['exact_current_projection']['promotion'] = np.m3_item_promotion_projection(item, item_owners=owners, termbase_tables=tb)
            record['item_subject_sha256'] = current_hash
            record['current_original_P_forbidden_return'] = copy.deepcopy(successor)
            record['actual_uses']['current_owner_successor_asset'] = rel(PREP / 'current-owner-successor.jsonl')
        else:
            assert disposition['disposition'] == 'accepted' and current_hash == record['item_subject_sha256'], item
        record['actual_uses']['exact_scope_handoff_asset'] = rel(PREP / 'exact-P-scope-handoffs.jsonl')
        record['actual_uses']['complete_package_condition_asset'] = rel(PREP / 'complete-package-condition-carriers.jsonl')
        bindings.append({'item_id': item, 'actual_A': ref(AP), 'actual_A_pointer': f'/item_adjudications/{n}',
            'exact_prior_disposition': disposition['disposition'], 'prior_item_subject': disposition['item_subject_sha256'],
            'current_item_subject': current_hash, 'unchanged_literary_content_inherited': item != ITEM,
            'original_complete_A_reason_and_conditions_inherited': True, 'old_signature_not_attributed_to_new_bytes': True})
    savejl(PREP / 'prepared-item-records.jsonl', records)
    savejl(PREP / 'actual-A-item-inheritance-bindings.jsonl', bindings)
    save(PREP / 'inherited-complete-attachment-bindings.json', {'actual_old_P': ref(OLD), 'attachments': attachments,
        'current_replacements': [ref(PREP / 'exact-P-scope-handoffs.jsonl'), ref(PREP / 'complete-package-condition-carriers.jsonl')],
        'all_other_assets_current_unchanged_including_complete_uses': True,
        'old_input_manifest_historical_only_final_M2_rebinding_pending': True, 'old_signatures_not_attributed_to_new_bytes': True})
    save(PREP / 'preparation-boundary.json', {'mechanical_task_id': TASK, 'actual_old_P': ref(OLD), 'actual_A': ref(AP),
        'original_P_return': ref(P / 'producer.md'), 'archive_index': ref(archivepath),
        'candidate_state': 'Prepared actual current field and complete inherited146records, not a new standard producer document.',
        'final_M2_snapshot_binding_pending': True, 'public_guard_run': False, 'receipt_allocated_or_signed': False,
        'same_original_P_exact_final_confirmation_and_applicable_independent_C_A_pending': True})
    qa = {'mechanical_task_id': TASK, 'one_changed_cell': changed_cells, 'exact_owner_consumers': consumers,
          'current_promotion_and_handoff_same_after': True, 'old_standard_owner_snapshot_unchanged': True,
          'all_raw_current_uses_37relations_9forms_HAU_and_other_fields_byte_unchanged': True,
          'all_nomenclature_M2_inputs_byte_unchanged_relative_v28': True,
          'M2_final_binding_v2_candidate_not_modified': True,
          'historical_rejected_REND001329_preserved': True, 'new_occurrences': 0,
          '145_original_A_accepted_item_subjects_unchanged': True, 'actual_A': ref(AP),
          'changed_M3_item': {'item_id': ITEM, 'before': original_record['item_subject_sha256'], 'after': subject},
          'item_count': len(records), 'inherited_condition_count': inherited_condition_count,
          'M3_subject_math_only_not_signed': np.m3_n2n4_batch_subject_sha256(sorted(r['item_id'] for r in records), item_owners=owners, tables=tables, research_source_metadata=sources, termbase_tables=tb),
          'prepared_item_records': ref(PREP / 'prepared-item-records.jsonl'), 'archive_index': ref(archivepath),
          'archive_output_lock': ref(AR / 'output-locks.json'), 'no_guard_standard_manifest_signature_or_acceptance': True}
    save(OUT / 'qa.json', qa); save(OUT / 'input-locks.json', {'locks': locks, 'script': ref(Path(__file__))}); files_lock(OUT)
    save(PREP / 'qa.json', {**qa, 'all_scope_candidate': ref(OUT / 'output-locks.json')})
    save(PREP / 'input-locks.json', {'all_scope_candidate': ref(OUT / 'output-locks.json'), 'original_P_locks': locks[1:], 'script': ref(Path(__file__))}); files_lock(PREP)
    print(json.dumps({'candidate': ref(OUT / 'output-locks.json'), 'prepared': ref(PREP / 'output-locks.json'),
                      'archive': ref(AR / 'output-locks.json'), 'changed_item': qa['changed_M3_item'],
                      'MATERIALS_subject_math_only': qa['M3_subject_math_only_not_signed'], 'prepared_records': qa['prepared_item_records']}, ensure_ascii=False), flush=True)


if __name__ == '__main__': main()
