"""Exact TITLES three-owner fields and one 0078 use, pending final M2 binding."""
import copy
import json
import shutil
from pathlib import Path
from prepare_use_association import sha, sha_bytes, js, jl, tsv, save, savejl, rel, verify, pointer
from compose_scoped_candidate import load_table, write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model

ROOT = Path(__file__).resolve().parents[3]
W = Path(__file__).resolve().parent
TASK = '/root/m3_final_combination_astra'
PRE = W / 'all-scopes-v27'
OUT = W / 'all-scopes-v28'
PREP = W / 'prepared-titles-0078-v30'
AR = W / 'evidence-archive-v34'
TARGET = 'data/nomenclature/batches/attempts/M3-final-20261013-evidence'
TP = ROOT / 'build/native-construction/m3-p-names-titles-20261013/local-titles-A-three-fields-20261015'
UP = ROOT / 'build/native-construction/m3-p-places-materials-20261013/0078-sect-leader-interface-20261015'
TL = '25B365F761045A879C620B9069B1C339ACAE160029324346717B061FF530EA78'
UL = '0315AAA471426F523E211E0E2EE370715273CEF0A87E4C890135B3ED8EFFD8D7'
AP = ROOT / 'build/cli-construction/m3-titles-a-hau-two-c-astra-20261015/job-01/adjudication.json'
AH = '111E61DE5B7B51692C80C896FACCC6D1B3B0EDFCFD02CF7F5F68D2CDC464E443'
OLD = {'titles': ROOT / 'data/nomenclature/batches/attempts/M3-N2N4-20261011-TITLES.final-20261013.producer.json',
       '0078': ROOT / 'build/native-construction/m3-p-places-materials-20261013/final-standard-0078-v14-20261013/producer.json'}
OLDHASH = {'titles': 'EA11D49C3AF4732309F9CA08A7BF593F8EEBC8542FA8E52E09C437D4B5752C0C',
           '0078': '3E80CF0CD822CB2F03873AFEEC0874E56CD251B36F50C4FF7678DE62BDE9BEA5'}


def ref(p): return {'path': rel(p), 'sha256': sha(p)}


def replace(obj, ptr, before, after):
    parent, key = pointer(obj, ptr)
    assert parent[key] == before, (ptr, parent[key], before)
    parent[key] = copy.deepcopy(after)


def condition_successor(old, successor, useops):
    """Keep exact history intact; create the one precise current-content overlay."""
    result = copy.deepcopy(old)
    assert 'current_content_utf8' not in result
    lines = old['content_utf8_exact'].splitlines(keepends=True)
    n = successor['condition_precedence']['inner_line_1_based'] - 1
    oldline = lines[n]; payload = json.loads(oldline)
    for d in useops:
        ptr = d['json_pointer'].removeprefix('/current_projection/payload')
        replace(payload, ptr, d['before'], d['after'])
    assert payload == successor['current_record_after']['current_projection']['payload']
    ending = '\r\n' if oldline.endswith('\r\n') else '\n' if oldline.endswith('\n') else ''
    lines[n] = json.dumps(payload, ensure_ascii=False, separators=(',', ':')) + ending
    result['current_content_utf8'] = ''.join(lines)
    result['current_effective_original_P_successor'] = copy.deepcopy(successor)
    result['current_content_sha256'] = sha_bytes(result['current_content_utf8'].encode('utf-8'))
    result['current_content_rule'] = successor['condition_precedence']['current_rule']
    assert result['content_utf8_exact'] == old['content_utf8_exact']
    newlines = result['current_content_utf8'].splitlines(keepends=True)
    assert all(a == b for j, (a, b) in enumerate(zip(old['content_utf8_exact'].splitlines(keepends=True), newlines, strict=True)) if j != n)
    return result


def main():
    assert not OUT.exists() and not PREP.exists() and not AR.exists()
    locks = [verify(PRE / 'output-locks.json', '64A6D8509027AF0AE3BCE2417E73DFA5A2B80C05D5CF0B87D642DB64D5019040')]
    for directory, digest in ((TP, TL), (UP, UL)):
        locks.append(verify(directory / 'output-locks.json', digest))
        locks.append(verify(directory / 'input-locks.json', sha(directory / 'input-locks.json')))
    assert sha(AP) == AH
    actualA = js(AP)
    assert actualA['disposition'] == 'rework-required'
    for name, path in OLD.items(): assert sha(path) == OLDHASH[name]
    deltas = jl(TP / 'exact-field-deltas.jsonl'); useops = jl(UP / 'exact-current-delta.jsonl')
    successor, = jl(UP / 'current-use-successor.jsonl')
    assert len(deltas) == 3 and len(useops) == 2
    docold = js(OLD['titles'])
    for d in deltas:
        assert sha(ROOT / d['base_producer_path']) == d['base_producer_sha256']
        parent, key = pointer(docold, d['P_pointer']); assert parent[key] == d['before']
        for mirror in d['confirmed_current_mirrors']:
            assert sha(ROOT / mirror['path']) == mirror['sha256']
            old = jl(ROOT / mirror['path'])[mirror['line_1_based'] - 1]
            parent, key = pointer(old, mirror['pointer']); assert parent[key] == mirror['before']
    base = successor['baseline']; assert sha(ROOT / base['path']) == base['sha256']
    olduse = jl(ROOT / base['path'])[base['line_1_based'] - 1]
    newuse = copy.deepcopy(olduse)
    for d in useops: replace(newuse, d['json_pointer'], d['before'], d['after'])
    assert newuse == successor['current_record_after']
    cp = successor['condition_precedence']; assert sha(ROOT / cp['carrier_path']) == cp['carrier_sha256']
    oldcond = jl(ROOT / cp['carrier_path'])[cp['outer_line_1_based'] - 1]
    newcond = condition_successor(oldcond, successor, useops)

    dest = OUT / 'candidate-root'; shutil.copytree(PRE / 'candidate-root', dest)
    shutil.copytree(PRE / 'installation-root', OUT / 'installation-root')
    for p in PRE.iterdir():
        if p.is_file() and (p.suffix == '.tsv' or p.name == 'successor-id-allocation.jsonl'):
            shutil.copyfile(p, OUT / p.name)
    mat = dest / 'materialization'; mat0 = PRE / 'candidate-root/materialization'
    cols, entities = load_table(dest / 'termbase/entities.tsv'); eby = {r['entity_id']: r for r in entities}
    handoffs = jl(mat / 'exact-scope-P-handoffs.jsonl'); hby = {r['item_id']: r for r in handoffs}
    for d in deltas:
        row = eby[d['row_key']['entity_id']]
        assert row[d['field']] == d['before']; row[d['field']] = d['after']
        for mirror in d['confirmed_current_mirrors']:
            replace(hby[d['item_id']], mirror['pointer'], mirror['before'], mirror['after'])
    assert 'current_owner_row' not in hby['NOM-000927']
    hby['NOM-000927']['current_owner_row'] = copy.deepcopy(eby['ENT-0417'])
    for item in ('NOM-000927', 'NOM-003161'):
        hby[item]['current_original_P_three_field_return'] = {
            'producer_task_id': '/root/m3_p_names_titles', 'original_P': ref(TP / 'producer-rework.md'),
            'exact_operations': [d for d in deltas if d['item_id'] == item],
            'historical_owner_row_before_not_current': True}
    write_tsv(dest / 'termbase/entities.tsv', cols, entities)
    curr = jl(mat / 'current-use-payloads.jsonl'); ix = jl(mat / 'source-association-index.jsonl')
    key = useops[0]['source_key']; n, association = next((i, r) for i, r in enumerate(ix) if r['source_key_sha256'] == key)
    assert association == newuse['association'] and curr[n] == olduse['current_projection']
    raw = (mat / 'raw-use/actual-use-payloads.jsonl').read_bytes().splitlines()
    assert sha_bytes(raw[n]) == association['raw_record_sha256']
    curr[n] = copy.deepcopy(newuse['current_projection'])
    hby['NOM-000356']['current_sect_leader_use_successor'] = copy.deepcopy(successor)
    carriers = jl(mat / 'places-package-condition-carriers.jsonl')
    matches = [i for i, r in enumerate(carriers) if r['package'] == '0078' and r.get('source') == oldcond['source']]
    assert len(matches) == 1 and carriers[matches[0]] == oldcond
    carriers[matches[0]] = copy.deepcopy(newcond)
    priority = js(mat / 'current-P-priority-requirements.json')
    priority.setdefault('NOM-000356', {})['current_sect_leader_use_successor'] = copy.deepcopy(successor)
    # Actual A is the current disposition of C, not an invented correction to C history.
    inheritedA = {'actual_A': ref(AP), 'actual_A_task_id': actualA['adjudicator_task_id'],
                  'actual_A_full_report': ref(AP.parent / 'adjudication.md'),
                  'C_conclusion_dispositions': copy.deepcopy(actualA['C_conclusion_dispositions']),
                  'I1_disposition': copy.deepcopy(actualA['I1_disposition']),
                  'forms_disposition': copy.deepcopy(actualA['forms_disposition']),
                  'inheritance_rule': copy.deepcopy(actualA['inheritance_rule']),
                  'disposition_counts': copy.deepcopy(actualA['disposition_counts']),
                  'new_current_return_not_signed_by_old_A': True}
    for item in ('NOM-001360', 'NOM-003127', 'NOM-002765', 'NOM-002005'):
        disposition = next(r for r in actualA['item_adjudications'] if r['item_id'] == item)
        assert disposition['disposition'] == 'accepted'
        hby[item]['current_actual_A_disposition'] = {'actual_A': ref(AP), 'item_disposition': copy.deepcopy(disposition),
                                                   'C_conclusion_dispositions': inheritedA['C_conclusion_dispositions']}
        priority.setdefault(item, {})['current_actual_A_disposition'] = copy.deepcopy(hby[item]['current_actual_A_disposition'])
    savejl(mat / 'current-use-payloads.jsonl', curr)
    savejl(mat / 'exact-scope-P-handoffs.jsonl', handoffs)
    savejl(mat / 'places-package-condition-carriers.jsonl', carriers)
    save(mat / 'current-P-priority-requirements.json', priority)
    save(mat / 'titles-current-actual-A-dispositions.json', inheritedA)
    for directory, prefix in ((TP, 'titles-three-fields-original-P-'), (UP, '0078-sect-leader-original-P-')):
        for p in directory.iterdir():
            if p.is_file(): shutil.copyfile(p, mat / (prefix + p.name))
    np, tables, owners, tb, src = model(dest); _, pt, po, ptb, ps = model(PRE / 'candidate-root')
    changed = []
    for j, item in enumerate(sorted(owners), 1):
        assert np.nomenclature_item_subject_sha256(item, 'M2', item_owners=po, tables=pt) == np.nomenclature_item_subject_sha256(item, 'M2', item_owners=owners, tables=tables)
        before = np.nomenclature_item_subject_sha256(item, 'M3', item_owners=po, tables=pt, research_source_metadata=ps, termbase_tables=ptb)
        after = np.nomenclature_item_subject_sha256(item, 'M3', item_owners=owners, tables=tables, research_source_metadata=src, termbase_tables=tb)
        if before != after: changed.append({'item_id': item, 'before': before, 'after': after})
        if j % 1000 == 0: print(f'Pure item projections checked: {j}', flush=True)
    assert {r['item_id'] for r in changed} == {'NOM-000927', 'NOM-003161'}
    allowed = {'termbase/entities.tsv', 'materialization/current-use-payloads.jsonl',
               'materialization/exact-scope-P-handoffs.jsonl', 'materialization/places-package-condition-carriers.jsonl',
               'materialization/current-P-priority-requirements.json'}
    for p in (PRE / 'candidate-root').rglob('*'):
        if p.is_file() and p.relative_to(PRE / 'candidate-root').as_posix() not in allowed:
            assert sha(p) == sha(dest / p.relative_to(PRE / 'candidate-root'))

    previous = W / 'evidence-archive-v33/installation-root' / TARGET / 'archive-index-v32.json'
    verify(W / 'evidence-archive-v33/output-locks.json', '3E79C9264CAB0ED13B49C8400E6DEB14CFBF4EF8761CDEA90445A66461B249CA')
    idx = js(previous); known = {(r['original_path'], r['sha256']) for r in idx['files']}; added = []
    def archive(p, digest, role):
        assert sha(p) == digest
        if (rel(p), digest) in known: return
        dst = AR / 'installation-root' / TARGET / 'original-files-v33' / rel(p)
        dst.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(p, dst)
        r = {'original_path': rel(p), 'sha256': digest, 'bytes': p.stat().st_size,
             'candidate_local_path': rel(dst), 'formal_target_path': dst.relative_to(AR / 'installation-root').as_posix(),
             'role': role, 'installed': False}
        idx['files'].append(r); known.add((rel(p), digest)); added.append(r)
    for lock in locks[1:]:
        archive(ROOT / lock['path'], lock['sha256'], 'Exact TITLES/0078 same-original-P local return lock')
        for r in lock['files']:
            if r['path'].startswith(rel(W) + '/') or r['path'] == 'build/manifests/paragraphs.jsonl': continue
            archive(ROOT / r['path'], r['sha256'], 'Explicit bounded original-P input: complete actual A/C/P and their signed dispositions/reading evidence or existing effective literary source')
    a_lock = verify(AP.parent / 'output-locks.json', 'BCC5A3D9E28C2E4477E912E7410C1670B513794D25564CBCB610972A30A821B5')
    for r in a_lock['files']:
        archive(ROOT / r['path'], r['sha256'], 'Actual TITLES complete final A output, including rejection of C01 errors; immutable historical responsibility')
    for oldpath in OLD.values():
        doc = js(oldpath)
        for r in doc.get('actual_producer_confirmation', {}).get('confirmation_and_interpretation_artifacts', []):
            archive(ROOT / r['path'], r['sha256'], 'Actual signed predecessor direct confirmation/interpretation, retained not re-signed')
    for r in idx['files']: assert sha(ROOT / r['candidate_local_path']) == r['sha256']
    idx['predecessor_index'] = ref(previous)
    idx['current_addition_scope'] = 'Exact TITLES R1/R2 and0078 I1 with complete actual TITLES A/C dispositions and bounded original-P direct inputs; unchanged adopted choices/uses inherited.'
    archivepath = AR / 'installation-root' / TARGET / 'archive-index-v33.json'
    save(archivepath, idx); save(AR / 'qa.json', {'added_files': added, 'script': ref(Path(__file__))}); files_lock(AR)

    reports = []
    for scope, oldpath in OLD.items():
        original = js(oldpath); records = copy.deepcopy(original['item_records']); folder = PREP / scope
        folder.mkdir(parents=True)
        attachments = copy.deepcopy(original['attachments'])
        for a in attachments: assert sha(ROOT / a['candidate_local_path']) == a['sha256']
        ua = next(a for a in reversed(attachments) if a['formal_target_path'].endswith('/actual-use-current.jsonl'))
        uses = jl(ROOT / ua['candidate_local_path'])
        if scope == '0078':
            assert uses[330] == olduse; uses[330] = copy.deepcopy(newuse)
        savejl(folder / 'actual-use-current.jsonl', uses)
        ca = next(a for a in reversed(attachments) if a['formal_target_path'].endswith('/complete-package-condition-carriers.jsonl'))
        conds = jl(ROOT / ca['candidate_local_path'])
        if scope == '0078':
            assert conds[1] == oldcond; conds[1] = copy.deepcopy(newcond)
        conds.append({'package': scope, 'current_actual_TITLES_A_dispositions': copy.deepcopy(inheritedA),
                      'scope': 'TITLES dispositions apply to its actual exact old bytes; I1 informs only the named0078 interface, not future acceptance.'})
        savejl(folder / 'complete-package-condition-carriers.jsonl', conds)
        savejl(folder / 'exact-P-scope-handoffs.jsonl', [r for r in handoffs if r['package'] == scope])
        save(folder / 'current-actual-TITLES-A-dispositions.json', inheritedA)
        if scope == '0078': savejl(folder / 'current-use-successor.jsonl', [successor])
        else: savejl(folder / 'exact-original-P-field-deltas.jsonl', deltas)
        for record in records:
            item = record['item_id']
            if scope == 'titles' and item in ('NOM-000927', 'NOM-003161'):
                record['exact_current_projection']['promotion'] = np.m3_item_promotion_projection(item, item_owners=owners, termbase_tables=tb)
                record['item_subject_sha256'] = np.nomenclature_item_subject_sha256(item, 'M3', item_owners=owners, tables=tables, research_source_metadata=src, termbase_tables=tb)
                record['current_original_P_three_field_return'] = copy.deepcopy(hby[item]['current_original_P_three_field_return'])
            else:
                assert record['item_subject_sha256'] == np.nomenclature_item_subject_sha256(item, 'M3', item_owners=owners, tables=tables, research_source_metadata=src, termbase_tables=tb), item
            assert record['m2_item_subject_sha256'] == np.nomenclature_item_subject_sha256(item, 'M2', item_owners=owners, tables=tables)
            if item in ('NOM-001360', 'NOM-003127', 'NOM-002765', 'NOM-002005'):
                record['current_actual_A_disposition'] = copy.deepcopy(hby[item]['current_actual_A_disposition'])
            au = record['actual_uses']
            au['current_use_asset'] = rel(folder / 'actual-use-current.jsonl')
            au['complete_package_condition_asset'] = rel(folder / 'complete-package-condition-carriers.jsonl')
            au['exact_scope_handoff_asset'] = rel(folder / 'exact-P-scope-handoffs.jsonl')
            if item == 'NOM-000356':
                assert key in au['source_key_sha256s']
                au['current_original_P_interface_successor'] = copy.deepcopy(successor)
                au['current_original_P_interface_asset'] = ref(folder / 'current-use-successor.jsonl')
                au['same_existing_use_no_extra_occurrence'] = True
        savejl(folder / 'prepared-item-records.jsonl', records)
        save(folder / 'inherited-complete-attachment-bindings.json', {'actual_old_P': ref(oldpath), 'attachments': attachments,
             'old_signatures_not_attributed_to_new_bytes': True})
        save(folder / 'preparation-boundary.json', {'mechanical_task_id': TASK,
             'candidate_state': 'Prepared governed fields and current consumption; no standard producer document or new manifest.',
             'final_M2_snapshot_binding_pending': True, 'public_guard_run': False,
             'actual_old_P': ref(oldpath), 'actual_A': ref(AP), 'archive_index': ref(archivepath),
             'same_original_P_must_confirm_accurate_final_binding': True})
        reports.append({'scope': scope, 'item_count': len(records), 'prepared_item_records': ref(folder / 'prepared-item-records.jsonl'),
                        'current_use_records': len(uses), 'changed_current_records': 1 if scope == '0078' else 0,
                        'M3_subject_math_only_not_signed': np.m3_n2n4_batch_subject_sha256(sorted(r['item_id'] for r in records), item_owners=owners, tables=tables, research_source_metadata=src, termbase_tables=tb)})
    qa = {'mechanical_task_id': TASK, 'TITLES_current_entity_fields': 3, 'TITLES_existing_current_handoff_mirrors': 1,
          'TITLES_927_new_current_owner_mirror_without_historical_edit': True,
          'TITLES_actual_A_full_retained': ref(AP), 'A_C01_rejections_current_bound_not_rewritten_history': True,
          '0078_current_fields': 2, '0078_existing_source_key': key, '0078_new_occurrences': 0,
          '0078_current_content_exact_same_after': True, '0078_content_utf8_exact_unchanged': True,
          'all_M2_subjects_unchanged_relative_v27': True, 'changed_M3_items': changed,
          'all_raw_and_source_association_index_unchanged': True, 'other43722_current_records_unchanged': True,
          'FORM_MEAS_prior_v29_payload_preserved': True, 'final_M2_binding_pending': True,
          'no_public_guard_standard_manifest_signature_or_acceptance': True, 'packages': reports,
          'archive_index': ref(archivepath), 'archive_output_lock': ref(AR / 'output-locks.json')}
    save(OUT / 'qa.json', qa); save(OUT / 'input-locks.json', {'locks': locks, 'script': ref(Path(__file__))}); files_lock(OUT)
    save(PREP / 'qa.json', {**qa, 'all_scope_candidate': ref(OUT / 'output-locks.json')})
    save(PREP / 'input-locks.json', {'all_scope_candidate': ref(OUT / 'output-locks.json'), 'script': ref(Path(__file__))}); files_lock(PREP)
    print(json.dumps({'candidate': ref(OUT / 'output-locks.json'), 'prepared': ref(PREP / 'output-locks.json'),
                      'archive': ref(AR / 'output-locks.json'), 'changed_M3_items': changed, 'packages': reports}, ensure_ascii=False), flush=True)


if __name__ == '__main__': main()
