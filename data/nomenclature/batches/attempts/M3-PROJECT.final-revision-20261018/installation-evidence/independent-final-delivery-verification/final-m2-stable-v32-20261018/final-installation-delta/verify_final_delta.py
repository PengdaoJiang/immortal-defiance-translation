"""Independent bounded final delta; no assembly, public guard or literary ruling."""
import csv
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parent
STABLE = OUT.parent
ROOT = OUT.parents[4]
sys.path.insert(0, str(ROOT / 'scripts'))
import novel_pipeline as pipeline

TASK = '/root/m3_final_delivery_verification_sol'
SOLE = ROOT / 'build/native-construction/m3-final-combination-astra-20261013'
FINAL = SOLE / 'final-installation-candidate-20261018'
CAND = FINAL / 'candidate-root'
BASE = SOLE / 'all-scopes-v30/candidate-root'
PREFIX = 'M3-N2N4-20261011-'
REGISTRY = ROOT / 'data/governance/task-receipts.tsv'
inputs = {}
cache = {}


def sha(path):
    path = path.resolve()
    stat = path.stat()
    key = (str(path), stat.st_size, stat.st_mtime_ns)
    if key not in cache:
        cache[key] = hashlib.sha256(path.read_bytes()).hexdigest().upper()
    return cache[key]


def include(path):
    path = path.resolve()
    key = path.relative_to(ROOT).as_posix()
    inputs[key] = {'path': key, 'sha256': sha(path), 'bytes': path.stat().st_size}
    return path


def load(path):
    return json.loads(include(path).read_text(encoding='utf-8'))


def rows(path):
    with include(path).open(encoding='utf-8', newline='') as handle:
        reader = csv.DictReader(handle, delimiter='\t')
        return list(reader.fieldnames), list(reader)


def jsonl(path):
    return [json.loads(line) for line in include(path).read_text(encoding='utf-8').splitlines() if line]


def save(path, data):
    raw = (json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode('utf-8')
    if path.exists():
        if path.read_bytes() == raw:
            return
        assert not (OUT / 'output-locks.json').exists(), path
    path.write_bytes(raw)


def main():
    protected = [REGISTRY, ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json',
                 ROOT / 'data/editorial/m3-english-naming-snapshot.json', ROOT / 'scripts/novel_pipeline.py',
                 ROOT / 'docs/editorial/termbase-policy.md']
    before = {str(path.relative_to(ROOT)): sha(path) for path in protected}
    assert sha(REGISTRY) == 'C942B241984E5C8436AE81018B23C7DF5F92DEEB37C626EA558E606EB6616444'
    assert sha(protected[1]) == '4D4DC08565F74F1E07C38214E16FADFD005F968DC0DD60CC5DE67DEEF9DD5418'
    assert sha(protected[3]) == 'E77B7927467D23DC379F0DA365018B20DD37E4DA3C010CD82DCB08D393C1444B'
    assert sha(STABLE / 'output-locks.json') == '791FBB89D260DA6795BFAD22467C1FF7EFEFDC5E7AFE697A9B5BCFEDDBB5EB2D'
    assert sha(STABLE / 'direct-attachment-return-116/output-locks.json') == '8C23AE48FE2C7C9D2BD7298BA62083F4E67EEE2E266A9C0706B28CE9FF09A656'
    include(STABLE / 'output-locks.json')
    include(STABLE / 'direct-attachment-return-116/output-locks.json')
    stable = load(STABLE / 'stable-checks.json')
    stable_packages = {PREFIX + p['batch']: p for p in stable['packages']}
    assert sha(FINAL / 'output-locks.json') == '039B9E4BC218D76B13904000F364096C5EF4D8456574C5B4B890A31F7EF1B199'
    locked = load(FINAL / 'output-locks.json')['files']
    assert len(locked) == 120
    for record in locked:
        path = ROOT / record['path']
        assert sha(path) == record['sha256'] and path.stat().st_size == record['bytes'], path
        include(path)
    handoff = load(FINAL / 'handoff.json')
    assert sha(FINAL / 'handoff.json') == '90CF7FA0F1D9CFD483D3E6C775D65E769AEA88975318A6464D0B94B83CEB5F11'
    assert sha(CAND / 'receipts.tsv') == '5E73EBE17B128A0209DE46EAD12712D01E992AE49872BAA489E2F19E2726812E'
    assert sha(FINAL / 'historical-receipts-86.tsv') == '5A10B1471D94BC13B723A1AD7C2D863B385F5DEF0A4153EEA501DB5CBCF693B3'
    include(ROOT / handoff['script']['path'])
    assert sha(ROOT / handoff['script']['path']) == handoff['script']['sha256']
    headers, final_rows = rows(CAND / 'receipts.tsv')
    _, prior_rows = rows(STABLE / 'available-v43-check-fixture.tsv')
    _, v43_rows = rows(ROOT / 'build/native-construction/root-m3-final-receipts-20261013/completed-receipts-v43.tsv')
    _, formal_rows = rows(REGISTRY)
    _, historical = rows(FINAL / 'historical-receipts-86.tsv')
    final_by = {r['receipt_id']: r for r in final_rows}
    formal_by = {r['receipt_id']: r for r in formal_rows}
    assert len(final_rows) == len(final_by) == 54 and len(prior_rows) == 36 and len(formal_rows) == 3402
    assert all(final_by[r['receipt_id']] == r for r in prior_rows)
    old_ids = {r['receipt_id'] for r in prior_rows}
    net = [r for r in final_rows if r['receipt_id'] not in old_ids]
    assert len(net) == 18 and sum(r['role'] == 'counter-reviewer' for r in net) == 2 and sum(r['role'] == 'adjudicator' for r in net) == 16
    assert {r['scope_id'] for r in net if r['role'] == 'counter-reviewer'} == {PREFIX + 'FORMATIONS', PREFIX + 'MEASURES'}
    interfaces = load(FINAL / 'current18-P-C-A-bindings.json')['packages']
    assert len(interfaces) == 18 and {p['batch_id'] for p in interfaces} == set(stable_packages)
    current = {p['batch_id']: p for p in interfaces}
    for package in interfaces:
        old = stable_packages[package['batch_id']]
        assert package['subject_sha256'] == old['subject_sha256'] and package['input_manifest_sha256'] == old['input_manifest_sha256']
        assert package['item_count'] == old['count']
        for role in ('producer', 'counter_reviewer', 'adjudicator'):
            assert package[role] == final_by[package[role]['receipt_id']]
        assert package['producer']['output_sha256'] == old['actual_P_sha256']
    # Only explicit mapped files, not recursive archive traversal.
    assert sha(FINAL / 'source-target-hash-manifest-final8A.jsonl') == '973FEC7C95715926269CE6C8F393EE431BBCFBD9B28FB781FE40EB9B308AF052'
    mappings = jsonl(FINAL / 'source-target-hash-manifest-final8A.jsonl')
    assert len(mappings) == len({r['formal_target_path'] for r in mappings}) == 93
    for record in mappings:
        for field in ('source_path', 'candidate_local_path', 'formal_target_path'):
            path = ROOT / record[field]
            assert sha(path) == record['source_sha256'] and path.stat().st_size == record['source_bytes'], path
            include(path)
        assert record['candidate_sha256'] == record['source_sha256']
    # The other eight A and two C arrived in the explicit v41 increment, not in
    # the old 36-row segment. Check those direct mapped outputs as well; never
    # traverse its archive or reread unchanged literary material.
    earlier = SOLE / 'current8A2C-receipt-archive-v41-20261018'
    earlier_handoff = load(earlier / 'handoff.json')
    earlier_manifest = ROOT / earlier_handoff['source_target_manifest']['path']
    assert sha(earlier_manifest) == earlier_handoff['source_target_manifest']['sha256'] == '663161524096109AE342AE0F1DEBDC045DC07D1954C1F302EDEF07484455FF9B'
    earlier_maps = jsonl(earlier_manifest)
    assert len(earlier_maps) == 77
    for record in earlier_maps:
        for field in ('source_path', 'candidate_local_path', 'formal_target_path'):
            path = ROOT / record[field]
            assert sha(path) == record['source_sha256'] and path.stat().st_size == record['source_bytes'], path
            include(path)
    _, early_rows = rows(earlier / 'completed-receipts-supplement-8A2C.tsv')
    _, late_rows = rows(FINAL / 'completed-receipts-supplement-final8A.tsv')
    assert len(early_rows) == 10 and len(late_rows) == 8
    assert {r['receipt_id']: r for r in early_rows + late_rows} == {r['receipt_id']: r for r in net}
    # History is derived from the previously locked v43, not the author's counts.
    old_history = {r['receipt_id']: r for r in v43_rows if r['receipt_id'] not in final_by and r['stage'] == 'M3'}
    history_by = {r['receipt_id']: r for r in historical}
    assert len(history_by) == 86 and history_by.keys() == old_history.keys()
    assert not (set(history_by) | set(final_by)) & set(formal_by)
    m2_duplicates = [r for r in v43_rows if r['stage'] == 'M2']
    assert {r['receipt_id'] for r in m2_duplicates} == {'RCP-20261015-7004', 'RCP-20261015-7005', 'RCP-20261015-7006'}
    assert all(formal_by[r['receipt_id']] == r for r in m2_duplicates)
    close_ids = set()
    old_acceptances = []
    for old_a in old_history.values():
        if old_a['role'] == 'adjudicator' and old_a['status'] == 'accepted':
            old_c = old_history[old_a['review_of_receipt_id']]
            old_p = old_history[old_c['review_of_receipt_id']]
            assert current[old_a['scope_id']]['adjudicator']['status'] == 'accepted'
            close_ids |= {old_p['receipt_id'], old_c['receipt_id'], old_a['receipt_id']}
            old_acceptances.append(old_a['receipt_id'])
    assert len(close_ids) == 39 and len(old_acceptances) == 13
    actual_history_changes = []
    suffix = ' | Final-M2 current exact P/C/A successor closes this old acceptance lifecycle. Original literary decisions, uses, limits, identities, outputs and edges remain intact as inherited history; no new reading or retroactive acceptance is asserted.'
    for rid, old in old_history.items():
        new = history_by[rid]
        differences = {key for key in headers if old[key] != new[key]}
        if rid in close_ids:
            assert differences == {'status', 'notes'} and new['status'] == 'superseded' and new['notes'] == old['notes'] + suffix
            actual_history_changes.append({'receipt_id': rid, 'before': {k: old[k] for k in ('status', 'notes')}, 'after': {k: new[k] for k in ('status', 'notes')}})
        else:
            assert not differences, rid
    stated_history = jsonl(FINAL / 'historical-lifecycle-status-notes-only.jsonl')
    assert {r['receipt_id']: r for r in actual_history_changes} == {r['receipt_id']: r for r in stated_history}
    assert all(history_by[rid] == old for rid, old in old_history.items() if old['status'] == 'rework-required')
    # Standard receipt validation of only the 140 incoming rows. No official
    # 3402-output rescan, no accepted M2 guard or canonical-subject recomputation.
    fixture = OUT / 'incoming-140-check-fixture.tsv'
    combined_rows = historical + final_rows
    if fixture.exists():
        assert rows(fixture)[1] == combined_rows
    else:
        with fixture.open('w', encoding='utf-8', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=headers, delimiter='\t', lineterminator='\n')
            writer.writeheader()
            writer.writerows(combined_rows)
    receipt_result = pipeline.validate_task_receipts(fixture)
    assert receipt_result['valid'] and receipt_result['errors'] == [] and receipt_result['accepted_chains'] == 18
    for row in combined_rows:
        include(ROOT / row['output_path'])
    pipeline._validate_m3_accepted_scope_uniqueness({'by_id': {**formal_by, **receipt_result['by_id']}})
    chain_results = []
    for package in interfaces:
        pr, cr, ar = [package[key] for key in ('producer', 'counter_reviewer', 'adjudicator')]
        errors = pipeline.validate_receipt_chain(receipt_result, producer_receipt_id=pr['receipt_id'], review_receipt_id=cr['receipt_id'],
            adjudication_receipt_id=ar['receipt_id'], stage='M3', scope_id=package['batch_id'], dossier_path=pr['output_path'], subject_sha256=package['subject_sha256'])
        assert errors == [], errors
        chain_results.append({'batch_id': package['batch_id'], 'P': pr['receipt_id'], 'C': cr['receipt_id'], 'A': ar['receipt_id'], 'errors': errors})
    # Exact candidate table delta, with only the original allowed files touched.
    base_locks = {r['path']: r for r in load(SOLE / 'all-scopes-v30/output-locks.json')['files']}
    relative_files = {f'nomenclature/{name}.tsv' for name in pipeline.NOMENCLATURE_TABLE_SCHEMAS}
    relative_files |= {f'termbase/{name}.tsv' for name in pipeline.TERMBASE_TABLE_SCHEMAS}
    relative_files |= {'nomenclature/manifest.json', 'nomenclature/n0-inventory-coverage.tsv', 'research/sources.tsv'}
    actual_files = {p.relative_to(CAND).as_posix() for p in CAND.rglob('*') if p.is_file()}
    assert actual_files == relative_files | {'receipts.tsv'}
    changed_files = {'nomenclature/dossiers.tsv', 'nomenclature/rendering-candidates.tsv', 'nomenclature/manifest.json'}
    for relative in sorted(relative_files):
        base_path, candidate_path = BASE / relative, CAND / relative
        assert sha(base_path) == base_locks[base_path.relative_to(ROOT).as_posix()]['sha256'], base_path
        include(base_path)
        include(candidate_path)
        if relative not in changed_files:
            assert sha(base_path) == sha(candidate_path), relative
    dossier_header, old_dossiers = rows(BASE / 'nomenclature/dossiers.tsv')
    current_header, new_dossiers = rows(CAND / 'nomenclature/dossiers.tsv')
    assert dossier_header == current_header and len(old_dossiers) == len(new_dossiers)
    _, items = rows(CAND / 'nomenclature/items.tsv')
    packages = pipeline.m3_n2n4_batches({r['item_id']: r for r in items}, new_dossiers)
    assert {p['batch_id'] for p in packages} == set(current)
    members = {p['batch_id']: set(p['item_ids']) for p in packages}
    item_package = {iid: batch for batch, ids in members.items() for iid in ids}
    assert len(item_package) == 3355
    computed_deltas = []
    active_dossier_ids = []
    allowed_dossier_fields = {'dossier_path', 'producer_receipt_id', 'review_receipt_id', 'adjudication_receipt_id', 'status', 'notes'}
    for old, new in zip(old_dossiers, new_dossiers, strict=True):
        assert old['dossier_id'] == new['dossier_id']
        changes = {k for k in dossier_header if old[k] != new[k]}
        if old['stage'] == 'M3' and old['status'] != 'superseded':
            assert changes == allowed_dossier_fields
            package = current[item_package[old['item_id']]]
            assert new['research_batch_id'] == package['batch_id']
            assert new['dossier_path'] == package['producer']['output_path']
            assert new['producer_receipt_id'] == package['producer']['receipt_id'] and new['review_receipt_id'] == package['counter_reviewer']['receipt_id'] and new['adjudication_receipt_id'] == package['adjudicator']['receipt_id']
            assert new['status'] == 'accepted'
            assert new['notes'] == 'Current exact final-M2 P/C/A governance is bound. Historical mechanical allocation note: ' + old['notes']
            active_dossier_ids.append(new['item_id'])
            computed_deltas.append({'table': 'dossiers', 'id': old['dossier_id'], 'item_id': old['item_id'], 'before': {k: old[k] for k in dossier_header if k in changes}, 'after': {k: new[k] for k in dossier_header if k in changes}})
        else:
            assert not changes, old['dossier_id']
    assert len(active_dossier_ids) == len(set(active_dossier_ids)) == 3355
    rendering_header, old_rend = rows(BASE / 'nomenclature/rendering-candidates.tsv')
    rendering_header2, new_rend = rows(CAND / 'nomenclature/rendering-candidates.tsv')
    assert rendering_header == rendering_header2 and len(old_rend) == len(new_rend)
    approved = {}
    for old, new in zip(old_rend, new_rend, strict=True):
        assert old['rendering_id'] == new['rendering_id']
        changes = {k for k in rendering_header if old[k] != new[k]}
        if old['status'] == 'approved':
            assert changes == {'review_receipt_id'}
            package = current[item_package[old['item_id']]]
            assert new['review_receipt_id'] == package['counter_reviewer']['receipt_id']
            assert new['item_id'] not in approved
            approved[new['item_id']] = new['rendering_id']
            computed_deltas.append({'table': 'rendering-candidates', 'id': old['rendering_id'], 'item_id': old['item_id'], 'before': {'review_receipt_id': old['review_receipt_id']}, 'after': {'review_receipt_id': new['review_receipt_id']}})
        else:
            assert not changes, old['rendering_id']
    assert len(approved) == 3355 and pipeline.governed_subject_payload(old_rend, exclude_status=False) == pipeline.governed_subject_payload(new_rend, exclude_status=False)
    assert computed_deltas == jsonl(FINAL / 'exact-governance-table-deltas.jsonl')
    old_manifest, new_manifest = load(BASE / 'nomenclature/manifest.json'), load(CAND / 'nomenclature/manifest.json')
    assert old_manifest.keys() == new_manifest.keys()
    assert {k for k in old_manifest if old_manifest[k] != new_manifest[k]} == {'english_naming_complete', 'notes'}
    assert old_manifest['english_naming_complete'] is False and new_manifest['english_naming_complete'] is True
    assert old_manifest['screening_evidence'] == new_manifest['screening_evidence']
    manifest_delta = load(FINAL / 'manifest-governance-delta.json')
    assert manifest_delta['before'] == old_manifest and manifest_delta['after'] == new_manifest
    # Read only metadata from the new 18 outputs and their immediate C: not a
    # fresh literary reading of 18 P/3355 records. The old 36 remain inherited.
    doc_cache = {}
    def artifact(row):
        if row['receipt_id'] not in doc_cache:
            doc_cache[row['receipt_id']] = load(ROOT / row['output_path'])
        return doc_cache[row['receipt_id']]
    net_summaries = []
    for row in net:
        package = current[row['scope_id']]
        document = artifact(row)
        assert document['batch_id'] == row['scope_id'] and document['subject_sha256'] == package['subject_sha256']
        assert document['input_manifest_sha256'] == package['input_manifest_sha256']
        pr, cr, ar = [package[key] for key in ('producer', 'counter_reviewer', 'adjudicator')]
        assert document['producer_receipt_id'] == pr['receipt_id'] and document['producer_output_sha256'] == pr['output_sha256']
        if row['role'] == 'counter-reviewer':
            assert document['counter_reviewer_task_id'] == row['task_id']
            pdoc = artifact(pr)  # Only the 78+18 upstream records for two new C.
            expected = {r['item_id']: r['item_subject_sha256'] for r in pdoc['item_records']}
            actual = {r['item_id']: r['item_subject_sha256'] for r in document['item_reviews']}
            assert expected == actual and len(actual) == len(document['item_reviews'])
        else:
            assert document['adjudicator_task_id'] == row['task_id'] and document['context_policy'] == 'full-context'
            assert document['disposition'] == 'accepted' and document['review_receipt_id'] == cr['receipt_id'] and document['review_output_sha256'] == cr['output_sha256']
            cdoc = artifact(cr)
            expected = {r['item_id']: r['item_subject_sha256'] for r in cdoc['item_reviews']}
            actual = {r['item_id']: r['item_subject_sha256'] for r in document['item_adjudications']}
            assert actual == expected and len(actual) == len(document['item_adjudications'])
            assert set(actual) == members[row['scope_id']]
            assert all(r['disposition'] == 'accepted' and r['selected_rendering_id'] == approved[r['item_id']] and r['reason'].strip() for r in document['item_adjudications'])
        net_summaries.append({'receipt_id': row['receipt_id'], 'role': row['role'], 'scope_id': row['scope_id'], 'task_id': row['task_id'], 'output_sha256': row['output_sha256']})
    reservations = load(FINAL / 'PROJECT-receipt-reservations.json')
    assert reservations['reservation_only'] is True and reservations['no_future_task_id_subject_artifact_or_receipt'] is True
    reserved = set(reservations['reserved_ids'].values())
    assert not reserved & (set(formal_by) | set(final_by) | set(history_by))
    assert all(r['scope_id'] != 'PROJECT' for r in final_rows)
    assert before == {str(path.relative_to(ROOT)): sha(path) for path in protected}
    for path in protected + [ROOT / 'AGENTS.md', ROOT / 'scripts/pipeline_governance.py']:
        include(path)
    save(OUT / 'checks.json', {'canonical_task_id': TASK, 'date': '2026-10-18',
        'final_output_entries_verified': len(locked), 'unchanged_previously_checked_rows': 36, 'new_rows': net_summaries,
        'explicit_archive_mappings_source_candidate_formal_equal': len(mappings),
        'earlier_net8A2C_explicit_archive_mappings_equal': len(earlier_maps),
        'two_actual_supplements_equal_exact_new18_rows': True,
        'final54_chains': chain_results, 'historical_rows': 86, 'historical_closed_rows': 39, 'historical_unchanged_rows': 47,
        'old_accepted_chains_superseded': old_acceptances, 'prior_rework_dispositions_unchanged': True,
        'M2_duplicates_exact_formal_and_excluded': [r['receipt_id'] for r in m2_duplicates],
        'standard_incoming_140_receipts': {'receipt_count': receipt_result['receipt_count'], 'accepted_chains': receipt_result['accepted_chains'], 'errors': receipt_result['errors'], 'fixture_is_not_an_assembly_input': True},
        'candidate_input_files': len(relative_files), 'byte_identical_installation_files': len(relative_files) - 3,
        'dossier_governance_rows': 3355, 'rendering_review_receipt_only_rows': 3355, 'declared_exact_deltas_equal_actual': len(computed_deltas),
        'rendering_governed_projection_unchanged_including_status': True, 'manifest_changed_only_english_complete_and_notes': True,
        'no_public_guard_subject_recompute_assembly_or_literary_acceptance': True, 'protected_before_after_equal': before})
    save(OUT / 'input-locks.json', {'canonical_task_id': TASK, 'files': [inputs[key] for key in sorted(inputs)],
        'reading_scope': 'Handoff, limited QA, exact assembly script and limited governance fields read. New C/A metadata inspected; no fresh literary ruling or unchanged 18-P/3355/full archive reading. Standard receipt validator byte/subject extraction is mechanical.'})
    print(json.dumps({'final54': 54, 'old_rows_unchanged': 36, 'new_C': 2, 'new_A': 16, 'archive_mappings_exact': 93,
        'history_only_status_notes_closed': 39, 'history_unchanged': 47, 'governance_deltas': len(computed_deltas),
        'standard_receipt_errors': receipt_result['errors'], 'unchanged_other_files': len(relative_files) - 3, 'formal_unchanged': True}), flush=True)


if __name__ == '__main__':
    main()
