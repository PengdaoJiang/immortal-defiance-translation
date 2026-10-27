"""Final promotion-only receipt/governance delta; no full QA/guard/assembly."""
import ast
import csv
import hashlib
import json
import sys
from pathlib import Path

import verify_chain_safe as v

OUT, ROOT, COMBO = v.OUT, v.ROOT, v.COMBO
FINAL = COMBO / 'final-installation-candidate'
OLD = ROOT / 'build/native-construction/m3-final-combination-astra-20261013/final-installation-candidate-20261018'
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'scripts'))
import novel_pipeline as p


def rows(path):
    with v.include(path).open(encoding='utf-8', newline='') as handle:
        reader = csv.DictReader(handle, delimiter='\t')
        return list(reader.fieldnames), list(reader)


def write(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n', encoding='utf-8')


def main():
    # Reuse the completed chain check by exact dependency bytes, not by
    # replaying its semantic comparisons or the previously frozen P safe check.
    prior_inputs = json.loads((OUT / 'chain-input-locks.json').read_text(encoding='utf-8'))['files']
    for row in prior_inputs:
        assert v.sha(ROOT / row['path']) == row['sha256']
        v.inputs[row['path']] = row
    chain_check = v.load(OUT / 'checks.json')
    assert chain_check['C_current_confirmation_checked'] and chain_check['A_current_confirmation_checked']
    assert chain_check['573_explicit_inheritance_and_626_complete_old_payloads_equal']
    handoff = v.locked({'path': (FINAL / 'handoff.json').relative_to(ROOT).as_posix(),
        'sha256': '565EEED1E52EC3FFFC8E154BD13ECDD9744D7459BDA49D4FD9F7B85B89C354B0'})
    output_lock = v.locked({'path': (FINAL / 'output-locks.json').relative_to(ROOT).as_posix(),
        'sha256': 'A595085235BB73A6643966A8095F2A7A378E83885DDE46FBFCEA90C6032DF0A7'})
    assert len(output_lock['files']) == 25
    for ref in output_lock['files']: assert v.sha(v.include(ROOT / ref['path'])) == ref['sha256']
    header, current = rows(ROOT / handoff['final54_receipts']['path'])
    _, historical = rows(ROOT / handoff['historical15_append_candidate']['path'])
    _, actual_five = rows(ROOT / handoff['actual_current_five15']['path'])
    _, old_current = rows(OLD / 'candidate-root/receipts.tsv')
    _, formal_rows = rows(ROOT / 'data/governance/task-receipts.tsv')
    assert len(current) == 54 and len(historical) == len(actual_five) == 15 and len(formal_rows) == 3488
    old_by_id = {row['receipt_id']: row for row in old_current}
    now_by_id = {row['receipt_id']: row for row in current}
    formal_by_id = {row['receipt_id']: row for row in formal_rows}
    new_ids = set(now_by_id) - set(old_by_id)
    retired_ids = set(old_by_id) - set(now_by_id)
    assert len(new_ids) == len(retired_ids) == 15 and len(set(now_by_id) & set(old_by_id)) == 39
    assert all(now_by_id[rid] == old_by_id[rid] for rid in set(now_by_id) & set(old_by_id))
    assert {row['receipt_id']: row for row in actual_five} == {rid: now_by_id[rid] for rid in new_ids}
    assert {row['receipt_id'] for row in historical} == retired_ids
    assert not ({row['receipt_id'] for row in current + historical} & {'RCP-20261015-7004', 'RCP-20261015-7005', 'RCP-20261015-7006'})
    assert not (set(now_by_id) | retired_ids) & set(formal_by_id)
    history_deltas = []
    for row in historical:
        old = old_by_id[row['receipt_id']]
        assert {key for key in header if old[key] != row[key]} == {'status', 'notes'}
        assert row['status'] == 'superseded'
        history_deltas.append({'receipt_id': row['receipt_id'], 'before': {key: old[key] for key in ('status', 'notes')},
            'after': {key: row[key] for key in ('status', 'notes')}})
    assert {row['receipt_id']: row for row in history_deltas} == {row['receipt_id']: row for row in v.jsonl(FINAL / 'historical-status-notes-only-deltas.jsonl')}
    interfaces = v.locked(handoff['current18_interfaces'])['packages']
    old_interfaces = v.load(OLD / 'current18-P-C-A-bindings.json')['packages']
    old_packages = {row['batch_id']: row for row in old_interfaces}
    five_scopes = {row['scope_id'] for row in actual_five}
    for package in interfaces:
        old = old_packages[package['batch_id']]
        assert package['subject_sha256'] == old['subject_sha256'] and package['input_manifest_sha256'] == old['input_manifest_sha256']
        if package['batch_id'] not in five_scopes: assert package == old
        for key in ('producer', 'counter_reviewer', 'adjudicator'):
            receipt = package[key]
            assert now_by_id[receipt['receipt_id']] == receipt
            if receipt['receipt_id'] in new_ids:
                assert v.sha(v.include(ROOT / receipt['output_path'])) == receipt['output_sha256']
                role = receipt['role']
                assert receipt['created_at'] == {'producer': '2026-10-18T01:30:45Z', 'counter-reviewer': '2026-10-18T01:49:15Z',
                    'adjudicator': '2026-10-18T02:07:44Z'}[role]
    fixture = OUT / 'incoming-current54-history15-check-fixture.tsv'
    with fixture.open('w', encoding='utf-8', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=header, delimiter='\t', lineterminator='\n')
        writer.writeheader(); writer.writerows(historical + current)
    receipts = p.validate_task_receipts(fixture)
    assert receipts['valid'] and receipts['errors'] == [] and receipts['accepted_chains'] == 18
    p._validate_m3_accepted_scope_uniqueness({'by_id': {**formal_by_id, **receipts['by_id']}})
    for package in interfaces:
        assert p.validate_receipt_chain(receipts, producer_receipt_id=package['producer']['receipt_id'],
            review_receipt_id=package['counter_reviewer']['receipt_id'], adjudication_receipt_id=package['adjudicator']['receipt_id'],
            stage='M3', scope_id=package['batch_id'], dossier_path=package['producer']['output_path'], subject_sha256=package['subject_sha256']) == []
    cand = FINAL / 'candidate-root'
    old_cand = OLD / 'candidate-root'
    files = {path.relative_to(old_cand).as_posix() for path in old_cand.rglob('*') if path.is_file() and path.name != 'receipts.tsv'}
    assert len(files) == 15
    assert {path.relative_to(cand).as_posix() for path in cand.rglob('*') if path.is_file()} == files | {'receipts.tsv'}
    mutable = {'nomenclature/dossiers.tsv', 'nomenclature/rendering-candidates.tsv', 'nomenclature/manifest.json'}
    for relative in files - mutable:
        assert v.sha(v.include(cand / relative)) == v.sha(v.include(old_cand / relative))
    tables = {name: rows(cand / 'nomenclature' / (name + '.tsv'))[1] for name in p.NOMENCLATURE_TABLE_SCHEMAS}
    terms = {name: rows(cand / 'termbase' / (name + '.tsv'))[1] for name in p.TERMBASE_TABLE_SCHEMAS}
    owners = {row['item_id']: row for row in tables['items']}
    sources = {row['source_id']: row for row in rows(cand / 'research/sources.tsv')[1]}
    packages_by_id = {row['batch_id']: row for row in interfaces}
    item_batch = {iid: package['batch_id'] for package in p.m3_n2n4_batches(owners, tables['dossiers']) for iid in package['item_ids']}
    deltas, dossier_count, cells, rendering_count = [], 0, 0, 0
    _, old_dossiers = rows(old_cand / 'nomenclature/dossiers.tsv')
    for old, new in zip(old_dossiers, tables['dossiers'], strict=True):
        assert old['dossier_id'] == new['dossier_id']
        changed = {key for key in old if old[key] != new[key]}
        if changed:
            assert old['stage'] == 'M3' and new['item_id'] in item_batch and item_batch[new['item_id']] in five_scopes
            assert changed == {'dossier_path', 'producer_receipt_id', 'review_receipt_id', 'adjudication_receipt_id', 'notes'}
            package = packages_by_id[item_batch[new['item_id']]]
            assert new['dossier_path'] == package['producer']['output_path']
            for key, role in (('producer_receipt_id', 'producer'), ('review_receipt_id', 'counter_reviewer'), ('adjudication_receipt_id', 'adjudicator')):
                assert new[key] == package[role]['receipt_id']
            assert new['status'] == old['status'] == 'accepted'
            assert new['notes'] == 'Current exact promotion-only P/C/A governance is bound; complete prior naming, actual uses, conditions and responsibility retained. Historical governance note: ' + old['notes']
            deltas.append({'table': 'dossiers', 'id': old['dossier_id'], 'item_id': old['item_id'],
                'before': {key: old[key] for key in old if key in changed}, 'after': {key: new[key] for key in old if key in changed}})
            dossier_count += 1; cells += len(changed)
    _, old_renderings = rows(old_cand / 'nomenclature/rendering-candidates.tsv')
    for old, new in zip(old_renderings, tables['rendering-candidates'], strict=True):
        assert old['rendering_id'] == new['rendering_id']
        changed = {key for key in old if old[key] != new[key]}
        if changed:
            assert changed == {'review_receipt_id'} and new['status'] == old['status'] == 'approved'
            package = packages_by_id[item_batch[new['item_id']]]
            assert package['batch_id'] in five_scopes and new['review_receipt_id'] == package['counter_reviewer']['receipt_id']
            deltas.append({'table': 'rendering-candidates', 'id': old['rendering_id'], 'item_id': old['item_id'],
                'before': {'review_receipt_id': old['review_receipt_id']}, 'after': {'review_receipt_id': new['review_receipt_id']}})
            rendering_count += 1
    assert dossier_count == rendering_count == 626 and cells == 3130
    assert deltas == v.jsonl(ROOT / handoff['governance_net_delta']['path'])
    manifest_delta = v.locked(handoff['manifest_notes_delta'])
    old_manifest, manifest = v.load(old_cand / 'nomenclature/manifest.json'), v.load(cand / 'nomenclature/manifest.json')
    assert manifest_delta['before'] == old_manifest and manifest_delta['after'] == manifest
    assert {key for key in manifest if manifest[key] != old_manifest[key]} == {'notes'}
    assert manifest['notes'] == '本表承载完整命名结构与英语组合；结构及命名组合的正式接受以真实 PROJECT 链与对应 M3 快照为准。完成布尔字段表示结构覆盖，不单独构成 M3 接受。'
    # This is the expected exact standard map reconstructed from the actual
    # accepted incoming receipt chain and previously verified frozen P/C/A.
    # It is not reported as output of an unexecuted full nomenclature QA.
    accepted_map = {}
    for package in interfaces:
        if package['batch_id'] not in five_scopes: continue
        pr, cr, ar = (package[key] for key in ('producer', 'counter_reviewer', 'adjudicator'))
        producer, counter, adjudication = (v.load(ROOT / row['output_path']) for row in (pr, cr, ar))
        cs = {row['item_id']: row for row in counter['item_reviews']}
        acts = {row['item_id']: row for row in adjudication['item_adjudications']}
        for record in producer['item_records']:
            declaration = record['n4_system_review'].get('promotion_representation')
            if declaration is None: continue
            iid = record['item_id']
            assert cs[iid]['recommendation'] == acts[iid]['disposition'] == 'accepted'
            assert acts[iid]['counter_opinion_disposition'] == 'adopt'
            subject = p.nomenclature_item_subject_sha256(iid, 'M3', item_owners=owners, tables=tables,
                research_source_metadata=sources, termbase_tables=terms)
            assert subject == record['item_subject_sha256'] == cs[iid]['item_subject_sha256'] == acts[iid]['item_subject_sha256']
            accepted_map[iid] = {'batch_id': package['batch_id'], 'producer_receipt_id': pr['receipt_id'],
                'review_receipt_id': cr['receipt_id'], 'adjudication_receipt_id': ar['receipt_id'],
                'producer_output_sha256': pr['output_sha256'], 'dossier_path': pr['output_path'],
                'item_subject_sha256': subject, 'promotion_representation': declaration}
    assert len(accepted_map) == 53
    module = ast.parse((ROOT / 'scripts/novel_pipeline.py').read_text(encoding='utf-8'))
    fn = next(node for node in module.body if isinstance(node, ast.FunctionDef) and node.name == 'validate_nomenclature')
    index = next(index for index, node in enumerate(fn.body) if isinstance(node, ast.AnnAssign)
        and isinstance(node.target, ast.Name) and node.target.id == 'canonical_promotions')
    block = fn.body[index:index + 2]
    environment = {'required_seed_forms': None, 'loaded_seed_tables': terms, 'active_items': [owners[iid] for iid in accepted_map],
        'approved_rendering_forms': {row['item_id']: row['english_form'].strip() for row in tables['rendering-candidates'] if row['status'] == 'approved'},
        'accepted_promotion_representations': accepted_map}
    exec(compile(ast.Module(body=block, type_ignores=[]), 'actual standard 53-item promotion block only', 'exec'), environment)
    assert all(environment['canonical_promotions'].values()) and len(environment['canonical_promotions']) == 53
    write('accepted-map-53.json', {'scope': 'Expected exact map from actual current P/C/A and standard receipt validation; local interface check, not a full-QA report',
        'formal_receipts_not_yet_installed': True, 'accepted_promotion_representations': accepted_map})
    write('final-checks.json', {'canonical_task_id': '/root/m3_final_delivery_verification_sol',
        'old13_rows_exact': 39, 'new_actual_five_rows': 15, 'history15_only_status_notes': True,
        'incoming69_standard_receipt_errors': [], 'accepted_chains': 18, 'already_formal_history86_and_M2_not_repeated': True,
        'new_receipt_times_equal_actual_P_C_A_witnesses': True, 'DOS_rows': dossier_count, 'DOS_cells': cells,
        'approved_REND_C_receipt_only': rendering_count, 'other12_files_byte_equal': True,
        'manifest_only_exact_requested_notes': True, 'accepted_chain_expected_map53_and_actual_predicate': True,
        'only53_current_M3_subjects_recomputed': True, 'old3302_not_recomputed': True,
        'no_publicguard_full_QA_assemble_or_formal_write': True})
    for row in v.inputs.values(): assert v.sha(ROOT / row['path']) == row['sha256']
    write('input-locks.json', {'canonical_task_id': '/root/m3_final_delivery_verification_sol', 'files': [v.inputs[key] for key in sorted(v.inputs)]})
    print(json.dumps({'receipts': 54, 'historical_only': 15, 'incoming69_valid': True, 'chains': 18,
        'DOS_rows': 626, 'DOS_cells': 3130, 'REND_C_only': 626, 'map53_predicate': True, 'no_full_QA_or_assembly': True}))


if __name__ == '__main__': main()
