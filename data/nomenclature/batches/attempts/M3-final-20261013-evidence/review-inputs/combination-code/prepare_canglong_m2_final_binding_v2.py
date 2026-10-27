"""Bind the exact Chinese-only return to the real stale v2 predecessor.

No future receipts, producer signature, accepted snapshot, formal writes or M3
guard. Preserve119 current row pointers until the actual new P/C assume them.
"""
import copy
import json
import shutil
import sys
from pathlib import Path
from prepare_use_association import sha, js, jl, tsv, save, savejl, rel, verify
from prepare_abilities_rework_v8 import files_lock
from prepare_canglong_m2_narrow_v1 import rewrite_one_tsv_cell

ROOT = Path(__file__).resolve().parents[3]
W = Path(__file__).resolve().parent
BASE = W / 'canglong-2146-m2-narrow-v1'
INTERFACE = W / 'canglong-2146-project-rebind-interface-v1'
OUT = W / 'canglong-2146-m2-final-binding-v2'
TASK = '/root/m3_final_combination_astra'
STALE = '373BD9E926A6E3ECD6FCA6CF5921EB7A53D2660978B4EE558CFEEDE1B9F32D5E'
GATE = '2662E4CE35E952ED64C31CEEB29603CC6A9A573031A36733EC2D3B1CF0767D5A'
REGISTRY = 'FCFAC98CAE0E3E1601A662241A6A0A5F4CEDC611551B5DB1C8328D455C96B125'
CODE = 'C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
FM = ROOT / 'build/cli-construction/m2-d9a4-completion-state-adjudicator-20261011-fm/job-01/build/governance-119-adjudication.json'
FL = ROOT / 'build/cli-construction/m2-d9a4-completion-state-counter-20261011-fl/job-01/build/governance-119-current-review.json'
CURRENT_C = ROOT / 'data/editorial/m3-canglong-2146-integrity-20261015.counter-review.md'


def ref(p): return {'path': rel(p), 'sha256': sha(p)}


def main():
    assert not OUT.exists()
    sys.path.insert(0, str(ROOT / 'scripts'))
    import novel_pipeline as np
    assert sha(ROOT / 'scripts/novel_pipeline.py') == CODE
    assert sha(np.M2_NOMENCLATURE_SNAPSHOT_PATH) == STALE
    assert sha(np.GATE_PATH) == GATE
    assert sha(np.TASK_RECEIPTS_PATH) == REGISTRY
    stale_history = ROOT / f'data/editorial/history/m2-chinese-nomenclature-snapshot-{STALE}.json'
    assert sha(stale_history) == STALE
    captured_history = ROOT / 'data/editorial/history/m2-chinese-nomenclature-snapshot-423640F5628517F02977E7523BB51BE3B320B8809DBBBDE3FA8467C49B5C1C53.json'
    assert sha(captured_history) == '423640F5628517F02977E7523BB51BE3B320B8809DBBBDE3FA8467C49B5C1C53'
    assert js(np.M2_NOMENCLATURE_SNAPSHOT_PATH)['status'] == 'stale'
    gate = js(np.GATE_PATH)
    assert gate['editorial_decisions']['chinese_nomenclature_research_completed'] is False
    assert gate['editorial_decisions']['english_naming_system_approved'] is False
    locks = [verify(BASE / 'output-locks.json', '80BC5B11A6269AD7306BF3EF310BD8CB1C8F05A2AEBF81AA84252A04425E7399'),
             verify(INTERFACE / 'output-locks.json', '90CA2C1D15898D019366D14849C5CA1C99EC805B36050CFADCE63DCF31AD0043'),
             verify(W / 'canglong-2146-screening-check-v2/output-locks.json', 'B4AC7E74EEEA0DDCAF3910ECAE535D58F7FD8672F752B6B0E3B8983E2F474920')]
    assert sha(FM) == 'FBC5C0F2307A8F6D91A918CD2D5F57EFEB73D8DE1A71B752019317499D63FA6A'
    assert sha(FL) == '01B30D32F650C61D42C8E153683362044BDF8D04E53A88A4176D4E72B1B623F5'
    prior_inputs = js(INTERFACE / 'PROJECT-required-real-inputs.json')
    for entry in prior_inputs['actual_current_M2_chain']:
        assert sha(ROOT / entry['artifact']['path']) == entry['artifact']['sha256']
    for entry in prior_inputs['direct_readable_current_chain']:
        assert sha(ROOT / entry['path']) == entry['sha256']
    formal_inputs = [ROOT / 'scripts/novel_pipeline.py', np.M2_NOMENCLATURE_SNAPSHOT_PATH,
                     np.GATE_PATH, np.TASK_RECEIPTS_PATH, np.NOMENCLATURE_MANIFEST_PATH,
                     np.RESEARCH_SOURCES_PATH, stale_history, captured_history,
                     ROOT / 'data/editorial/history/gate-before-canglong-2146-20261015.json', CURRENT_C, FM, FL]
    formal_inputs += [np.NOMENCLATURE_DIR / (name + '.tsv') for name in np.NOMENCLATURE_TABLE_SCHEMAS]
    formal_inputs += [np.N0_INVENTORY_COVERAGE_PATH, ROOT / 'build/manifests/paragraphs.jsonl']
    before = {rel(p): sha(p) for p in formal_inputs}
    candidate = OUT / 'candidate-root'; shutil.copytree(BASE / 'candidate-root', candidate)
    nom = candidate / 'nomenclature'
    old_screen = js(nom / 'input-dispositions.json'); screen = copy.deepcopy(old_screen)
    screen['prior_snapshot'] = ref(stale_history)
    assert screen['dispositions'] == old_screen['dispositions']
    save(nom / 'input-dispositions.json', screen)
    manifest = js(nom / 'manifest.json'); manifest['screening_evidence'] = ref(nom / 'input-dispositions.json')
    save(nom / 'manifest.json', manifest)
    current_registry = tsv(np.TASK_RECEIPTS_PATH)
    assert len(current_registry) == 3399 and (candidate / 'task-receipts.tsv').read_bytes() == np.TASK_RECEIPTS_PATH.read_bytes()
    registry_changes = []
    for rid in ('RCP-20261011-5010', 'RCP-20261011-5011', 'RCP-20261011-5012'):
        row = next(r for r in current_registry if r['receipt_id'] == rid)
        assert row['stage'] == 'M2' and row['scope_id'] == 'PROJECT'
        note = row['notes'] + ' | Candidate-only lifecycle closure for the actual 2026-10-15 stale M2 predecessor ' + STALE + '; original accepted literary substance, identities, output hashes and review edges remain historical. New actual M2 PROJECT P/C/A pending; not a new receipt or acceptance.'
        for field, after in (('status', 'stale'), ('notes', note)):
            check = rewrite_one_tsv_cell(candidate / 'task-receipts.tsv', 'receipt_id', rid, field, row[field], after)
            registry_changes.append({'receipt_id': rid, 'field': field, 'before': row[field], 'after': after, 'row_byte_check': check})
    proposed_registry = tsv(candidate / 'task-receipts.tsv')
    assert len(proposed_registry) == 3399
    for a, b in zip(current_registry, proposed_registry, strict=True):
        assert a['receipt_id'] == b['receipt_id']
        if a != b:
            assert a['receipt_id'] in {'RCP-20261011-5010', 'RCP-20261011-5011', 'RCP-20261011-5012'}
            assert {k for k in a if a[k] != b[k]} == {'status', 'notes'}
    receipts = np.validate_task_receipts(candidate / 'task-receipts.tsv')
    assert receipts['valid'], receipts['errors']
    # Reuse exact prior group map: the real prior is a top-level binding, not a new group judgment.
    inherited_map = jl(INTERFACE / 'PROJECT-old-C-A-exact-inheritance-map.jsonl')
    groups = {r['group_id']: r for r in screen['dispositions']}
    assert len(inherited_map) == 1566
    for row in inherited_map:
        assert row['current_exact_record_sha256'] == np.canonical_payload_sha256(groups[row['group_id']])
    assert [r['group_id'] for r in inherited_map if not r['record_unchanged']] == ['M2-SCREEN-M391-0080']
    shutil.copyfile(INTERFACE / 'PROJECT-old-C-A-exact-inheritance-map.jsonl', OUT / 'PROJECT-old-C-A-exact-inheritance-map.jsonl')
    shutil.copyfile(BASE / 'exact-eight-operations.json', OUT / 'exact-eight-operations.json')
    shutil.copyfile(BASE / 'current-group.json', OUT / 'current-group.json')
    # 119 complete current rows, prior actual P/C/A reasons and precise NOT-applied instructions.
    old_gov = js(FM); c_gov = js(FL); assert len(old_gov['rows']) == len(c_gov['rows']) == 119
    cby = {r['id']: (i, r) for i, r in enumerate(c_gov['rows'])}
    pending = []; counts = {'chinese-origins.tsv': 0, 'name-analysis.tsv': 0}
    selected = {}
    for table, field, old_receipt in [('chinese-origins.tsv', 'evidence_receipt_id', 'RCP-20261011-5010'),
                                      ('name-analysis.tsv', 'review_receipt_id', 'RCP-20261011-5011')]:
        rows = tsv(nom / table); identity = 'claim_id' if table.startswith('chinese-') else 'name_analysis_id'
        selected[table] = {r[identity]: (i + 2, r) for i, r in enumerate(rows) if r[field] == old_receipt}
    assert len(selected['chinese-origins.tsv']) == 13 and len(selected['name-analysis.tsv']) == 106
    assert set(selected['chinese-origins.tsv']) == {f'ZHOR-{i:06d}' for i in [*range(19252, 19264), 19266]}
    for n, old in enumerate(old_gov['rows']):
        table, identity, field = old['table'], old['id'], old['field']
        line, row = selected[table][identity]
        expected = copy.deepcopy(old['current_exact_row'])
        expected[field] = old['authorized_pointer_change']['after']
        assert expected == row
        ci, c_row = cby[identity]
        assert c_row['id'] == identity
        future = 'RCP-20261015-7004' if table == 'chinese-origins.tsv' else 'RCP-20261015-7005'
        after_row = copy.deepcopy(row); after_row[field] = future
        pending.append({'table': table, 'id': identity, 'item_id': row['item_id'], 'line_1based': line,
                        'current_candidate_table': ref(nom / table), 'current_exact_row': row,
                        'current_row_sha256': np.canonical_payload_sha256(row),
                        'future_governance_only_operation': {'field': field, 'before': row[field], 'reserved_after': future,
                            'applied': False, 'actual_receipt_or_signature_exists_claimed': False,
                            'condition': 'Only after actual new P7004/C7005 assumes the unchanged exact values and limits, actual independent chain is available, and root performs ordinary governed assembly/QA.'},
                        'expected_after_row_sha256_after_real_receipt_assignment': np.canonical_payload_sha256(after_row),
                        'prior_actual_A_record': old, 'prior_actual_A_pointer': {**ref(FM), 'pointer': f'/rows/{n}'},
                        'prior_actual_C_record': c_row, 'prior_actual_C_pointer': {**ref(FL), 'pointer': f'/rows/{ci}'},
                        'new_literary_judgment': False, 'original_sources_dates_status_notes_limits_unchanged': True})
        counts[table] += 1
    assert counts == {'chinese-origins.tsv': 13, 'name-analysis.tsv': 106}
    savejl(OUT / 'PROJECT-119-complete-current-responsibility-records.jsonl', pending)
    save(OUT / 'PROJECT-registry-lifecycle-only.json', {'candidate_only': True, 'new_rows': 0, 'changes': registry_changes,
         'all_other_rows_and_historical_identity_evidence_edges_unchanged': True, 'no_M3_receipts_added': True})
    # Do not rerun3355 pairwise item comparisons or reconstruct source-reading tools.
    # The existing validator computes the complete projection once from this exact candidate.
    print('Prepared real stale binding and119 unchanged responsibility records; running one existing Chinese-only validation for complete projection/PROJECT subject.', flush=True)
    _, _, _, _, corpus, critical = np._current_corpus_for_assembly()
    report = np.validate_nomenclature(corpus, critical, nomenclature_dir=nom,
        research_sources_path=candidate / 'research/sources.tsv', receipt_path=candidate / 'task-receipts.tsv',
        coverage_path=nom / 'n0-inventory-coverage.tsv', _chinese_only=True)
    save(OUT / 'standard-Chinese-validation-full-report.json', report)
    document = np.m2_nomenclature_snapshot_document(report, critical)
    payload = np.governed_subject_payload(document)
    subject = np.m2_nomenclature_snapshot_subject_sha256(report, critical)
    assert subject == np.canonical_payload_sha256(payload)
    save(OUT / 'PROJECT-subject-payload.json', payload)
    screening = report['external_screening']
    assert screening['screening_sha256'] == sha(nom / 'input-dispositions.json')
    assert screening['prior_snapshot'] == ref(stale_history)
    assert screening['groups'] == screen['dispositions']
    expected_errors = []; unexpected = []
    for error in report['errors']:
        known = (('task receipt status must be one of completed' in error) and
                 (error.startswith('data/nomenclature/chinese-origins.tsv:') or
                  error.startswith('data/nomenclature/name-analysis.tsv:')))
        known = known or error.startswith('M2 current PROJECT row linkage:')
        (expected_errors if known else unexpected).append(error)
    for file in (BASE / 'candidate-root').rglob('*'):
        if not file.is_file(): continue
        relative = file.relative_to(BASE / 'candidate-root')
        if relative.as_posix() not in {'nomenclature/manifest.json', 'nomenclature/input-dispositions.json', 'task-receipts.tsv'}:
            assert sha(file) == sha(candidate / relative)
    for path, digest in before.items(): assert sha(ROOT / path) == digest, 'Input drift: ' + path
    candidate_files = [ref(p) for p in sorted(candidate.rglob('*')) if p.is_file()]
    dependencies = [ref(ROOT / r['path']) for r in prior_inputs['direct_readable_current_chain']]
    dependencies += [r['artifact'] for r in prior_inputs['actual_current_M2_chain']]
    dependencies += [ref(BASE / 'evidence' / n) for n in ('producer.md', 'counter-review.md', 'adjudication.md', 'chinese-delta.json')]
    input_manifest = {'schema_version': 2, 'stage': 'M2', 'scope_id': 'PROJECT',
        'prepared_by_mechanical_task': TASK, 'actual_producer_not_signed_here': True,
        'source_critical_sha256': critical, 'current_real_stale_prior': ref(stale_history),
        'screening_sha256': screening['screening_sha256'], 'chinese_projection_sha256': report['chinese_projection_sha256'],
        'subject_sha256': subject, 'candidate_files': candidate_files, 'actual_existing_P_C_A_dependencies': dependencies,
        'unchanged_group_inheritance_map': ref(OUT / 'PROJECT-old-C-A-exact-inheritance-map.jsonl'),
        'complete119_pending_responsibility_records': ref(OUT / 'PROJECT-119-complete-current-responsibility-records.jsonl'),
        'governance_state': 'Candidate content ready for actual PROJECT P.119 current table pointers intentionally remain5010/5011;7004/7005 reserved target instructions are not applied and no future receipts exist. Exact standard acceptance awaits actual new P/C/A and root-only pointer/registry assembly.'}
    save(OUT / 'PROJECT-input-manifest.json', input_manifest)
    qa = {'mechanical_task_id': TASK, 'candidate_root': rel(candidate), 'existing_pipeline_validation_called_once': True,
          'public_M3_guard_called': False, 'transaction_dry_run_or_install_called': False,
          'standard_report': ref(OUT / 'standard-Chinese-validation-full-report.json'),
          'valid': report['valid'], 'chinese_research_complete': report['chinese_research_complete'],
          'screening_valid': screening['valid'], 'screening_complete': screening['complete'],
          'input_count': screening['input_total'], 'group_count': len(screening['groups']),
          'screening_sha256': screening['screening_sha256'], 'chinese_projection_sha256': report['chinese_projection_sha256'],
          'PROJECT_subject_sha256': subject, 'PROJECT_input_manifest': ref(OUT / 'PROJECT-input-manifest.json'),
          'full_error_count': len(report['errors']), 'known_pending_governance_errors': expected_errors,
          'unexpected_diagnostics': unexpected, 'future_receipts_or_signatures_created': False,
          'old_PROJECT_lifecycle_rows_only': 3, 'candidate_registry_total_rows': len(proposed_registry),
          'pending119_current_fields_preserved': counts, 'old_PROJECT_reviewed_groups': len(inherited_map),
          'unchanged_old_PROJECT_reviewed_groups': sum(r['record_unchanged'] for r in inherited_map),
          'changed_group': 'M2-SCREEN-M391-0080', 'literary_payload_same_as_locked_narrow_v1': True,
          'active3354_item_unchanged_and2155_group_unchanged_proof_reused_from': ref(BASE / 'output-locks.json'),
          'M2_receipt_only_v2_route': True, 'no_PROJECT_M3_INTEGRITY_prerequisite': True,
          'C06_handling': 'Original exactCN payload already says斗龙/木北. No eight-value change. FORM actual subsequent A should retain accurate-byte precedence over quoted A prose typo; no extra adjudication chain here.',
          'formal_inputs_before_after_same': before,
          'not_ready_for_formal_transaction': 'Real new M2 P/C/A and119 current responsibility pointer assignment are pending. Current expected validation errors are retained, not hidden or repaired by invented receipts.'}
    save(OUT / 'qa.json', qa)
    save(OUT / 'input-locks.json', {'prior_locks': locks, 'enumerated_actual_inputs_before_after_same': before,
                                  'actual_existing_chain_dependencies': dependencies, 'script': ref(Path(__file__)),
                                  'not_a_full_M3_guard_readset': True})
    files_lock(OUT)
    print(json.dumps({'output_lock': ref(OUT / 'output-locks.json'), 'subject_sha256': subject,
                      'projection_sha256': report['chinese_projection_sha256'], 'screening_sha256': screening['screening_sha256'],
                      'input_manifest': ref(OUT / 'PROJECT-input-manifest.json'), 'errors': len(report['errors']),
                      'unexpected': unexpected, 'screening_valid': screening['valid'], 'screening_complete': screening['complete']}, ensure_ascii=False), flush=True)


if __name__ == '__main__': main()
