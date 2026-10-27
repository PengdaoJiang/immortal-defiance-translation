"""Bounded final M2/P/available-chain checks; no guard, assembly or formal writes."""
import csv
import hashlib
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
sys.path.insert(0, str(ROOT / 'scripts'))
import novel_pipeline as pipeline

TASK = '/root/m3_final_delivery_verification_sol'
SOLE = ROOT / 'build/native-construction/m3-final-combination-astra-20261013'
STANDARD = SOLE / 'standard-packages-final-m2-v32'
V33 = SOLE / 'standard-package-0078-history-pointers-v33'
PREPARED_RECEIPTS = ROOT / 'build/native-construction/root-m3-final-receipts-20261013/completed-receipts-v43.tsv'
P_PREFIX = 'M3-N2N4-20261011-'
P_SUFFIX = '.final-m2-20261015.producer.json'
SNAPSHOT = ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json'
REGISTRY = ROOT / 'data/governance/task-receipts.tsv'
inputs = {}
hash_cache = {}


def sha(path):
    path = path.resolve()
    stat = path.stat()
    key = (str(path), stat.st_size, stat.st_mtime_ns)
    if key not in hash_cache:
        hash_cache[key] = hashlib.sha256(path.read_bytes()).hexdigest().upper()
    return hash_cache[key]


def include(path):
    path = path.resolve()
    relative = path.relative_to(ROOT).as_posix()
    inputs[relative] = {'path': relative, 'sha256': sha(path), 'bytes': path.stat().st_size}
    return path


def load(path):
    return json.loads(include(path).read_text(encoding='utf-8'))


def save(path, value):
    raw = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode('utf-8')
    if path.exists():
        if path.read_bytes() == raw:
            return
        assert not (OUT / 'output-locks.json').exists(), f'frozen result changed: {path}'
    path.write_bytes(raw)


def existing_lock_files(path):
    doc = load(path)
    records = doc.get('files', doc.get('outputs', []))
    for record in records:
        value = Path(record['path'])
        resolved = value if value.is_absolute() else ROOT / value
        if not resolved.exists():
            resolved = path.parent / value
        assert sha(resolved) == record['sha256'], resolved
        include(resolved)
    return len(records)


def diff(a, b, pointer=''):
    if isinstance(a, dict) and isinstance(b, dict):
        result = []
        for key in sorted(a.keys() | b.keys()):
            child = pointer + '/' + key.replace('~', '~0').replace('/', '~1')
            if key not in a or key not in b:
                result.append(child)
            else:
                result.extend(diff(a[key], b[key], child))
        return result
    if isinstance(a, list) and isinstance(b, list):
        if a == b:
            return []
        if len(a) != len(b):
            return [pointer + '/[length]']
        return [p for i, (x, y) in enumerate(zip(a, b, strict=True)) for p in diff(x, y, pointer + '/' + str(i))]
    return [] if a == b else [pointer]


def current_ps():
    result = {}
    places_root = ROOT / 'build/native-construction/m3-p-places-materials-20261013'
    for group in ('places', 'wanglin'):
        directory = places_root / 'final-M2-v32-20261015' / group
        result[group.upper()] = (directory / 'producer.json', directory / 'confirmation.md', directory / 'output-locks.json')
    for group in ('0078', 'formations', 'materials', 'measures'):
        directory = places_root / 'final-M2-resumed-20261018' / group
        result[group.upper()] = (directory / 'producer.json', directory / 'confirmation.md', directory / 'output-locks.json')
    names_root = ROOT / 'build/native-construction/m3-p-names-titles-20261013/final-M2-v32-20261015'
    for group in ('0080', 'organizations', 'persons', 'titles'):
        directory = names_root / group
        result[group.upper()] = (directory / (P_PREFIX + group.upper() + P_SUFFIX), directory / 'producer-confirmation.md', directory / 'output-locks.json')
    cli = ROOT / 'build/cli-construction/m3-final-m2-culture-species-producers-astra-20261015'
    for job, groups, confirmation in [('job-01', ('ALLUSIONS', 'CULTURE', 'OTHER', 'TECHNIQUES'), 'confirmation.md'),
                                      ('job-02', ('0079', 'ABILITIES', 'ARTIFACTS', 'SPECIES'), 'P-confirmation.md')]:
        directory = cli / job
        for group in groups:
            result[group] = (directory / 'installation-root/data/nomenclature/batches/attempts' / (P_PREFIX + group + P_SUFFIX), directory / confirmation, directory / 'output-locks.json')
    return result


def main():
    protected = [REGISTRY, SNAPSHOT, ROOT / 'data/editorial/m3-english-naming-snapshot.json', ROOT / 'scripts/novel_pipeline.py']
    before = {str(path.relative_to(ROOT)): sha(path) for path in protected}
    assert sha(REGISTRY) == 'C942B241984E5C8436AE81018B23C7DF5F92DEEB37C626EA558E606EB6616444'
    assert sha(SNAPSHOT) == '4D4DC08565F74F1E07C38214E16FADFD005F968DC0DD60CC5DE67DEEF9DD5418'
    assert sha(ROOT / 'scripts/novel_pipeline.py') == 'E77B7927467D23DC379F0DA365018B20DD37E4DA3C010CD82DCB08D393C1444B'
    old_lock = ROOT / 'build/cli-construction/m3-final-delivery-known-deltas-sol-20261015/job-01/output-locks.json'
    assert sha(old_lock) == '39140567D81633223E012E224BBB4E82F0E9C27986D687C3B3A0AEF101965290'
    existing_lock_files(old_lock)
    snapshot = load(SNAPSHOT)
    with include(REGISTRY).open(encoding='utf-8', newline='') as handle:
        formal_rows = list(csv.DictReader(handle, delimiter='\t'))
    formal_by_id = {r['receipt_id']: r for r in formal_rows}
    assert len(formal_rows) == 3402
    m2_chain = [formal_by_id[snapshot[field]] for field in ('producer_receipt_id', 'review_receipt_id', 'adjudication_receipt_id')]
    assert [r['role'] for r in m2_chain] == ['producer', 'counter-reviewer', 'adjudicator']
    assert [r['status'] for r in m2_chain] == ['completed', 'completed', 'accepted']
    assert len({r['task_id'] for r in m2_chain}) == 3
    for row in m2_chain:
        assert sha(ROOT / row['output_path']) == row['output_sha256']
        include(ROOT / row['output_path'])
    for parent, child in zip(m2_chain, m2_chain[1:]):
        assert child['review_of_receipt_id'] == parent['receipt_id'] and child['input_sha256'] == parent['output_sha256']
    with include(PREPARED_RECEIPTS).open(encoding='utf-8', newline='') as handle:
        historical_rows = list(csv.DictReader(handle, delimiter='\t'))
    assert len(historical_rows) == 125
    qa = load(STANDARD / 'qa.json')
    packages_qa = {p['batch']: p for p in qa['packages']}
    binding = load(STANDARD / 'guard-and-input-binding.json')
    assert binding['snapshot']['sha256'] == sha(SNAPSHOT)
    assert binding['observed_dependencies_unchanged'] is True
    assert binding['actual_guard_observed_path_count'] == 3756 and binding['actual_guard_glob_count'] == 0
    # The frozen guard window is inherited evidence, not rerun or reusable proof.
    for field in ('candidate_output_lock', 'prepared_output_lock', 'script'):
        record = binding[field]
        assert sha(ROOT / record['path']) == record['sha256']
        include(ROOT / record['path'])
    results = []
    missing_formal_targets = {}
    different_formal_targets = {}
    def inspect_target(target, expected, candidate):
        relative = target.relative_to(ROOT).as_posix()
        if not target.exists():
            missing_formal_targets[relative] = {'formal_target_path': relative, 'sha256': expected, 'candidate_local_path': candidate.relative_to(ROOT).as_posix()}
            return 'missing'
        observed = sha(target)
        include(target)
        if observed != expected:
            different_formal_targets[relative] = {'formal_target_path': relative, 'expected_sha256': expected, 'actual_sha256': observed, 'candidate_local_path': candidate.relative_to(ROOT).as_posix()}
            return 'different'
        return 'exact'
    checked_p_locks = set()
    current_receipts = []
    all_ids = []
    old_0078 = load(STANDARD / 'installation-root/data/nomenclature/batches/attempts' / (P_PREFIX + '0078' + P_SUFFIX))
    new_0078 = load(V33 / 'installation-root/data/nomenclature/batches/attempts' / (P_PREFIX + '0078' + P_SUFFIX))
    delta_file = include(V33 / 'exact-two-historical-pointer-delta.jsonl')
    pointer_deltas = [json.loads(line) for line in delta_file.read_text(encoding='utf-8').splitlines() if line]
    assert len(pointer_deltas) == 2 and sorted(diff(old_0078, new_0078)) == sorted(r['json_pointer'] for r in pointer_deltas)
    def at(document, pointer):
        value = document
        for token in pointer.split('/')[1:]:
            key = token.replace('~1', '/').replace('~0', '~')
            value = value[int(key)] if isinstance(value, list) else value[key]
        return value
    for delta in pointer_deltas:
        assert at(old_0078, delta['json_pointer']) == delta['before']
        assert at(new_0078, delta['json_pointer']) == delta['after']
        target = include(ROOT / delta['after'])
        assert sha(target) == delta['actual_old_byte_sha256'] == next(iter(delta['preserved_original_hash_fields'].values()))
    for group, (p_path, confirmation, p_lock) in sorted(current_ps().items()):
        p = load(p_path)
        include(confirmation)
        if p_lock not in checked_p_locks:
            existing_lock_files(p_lock)
            checked_p_locks.add(p_lock)
        source_path = (V33 if group == '0078' else STANDARD) / 'installation-root/data/nomenclature/batches/attempts' / (P_PREFIX + group + P_SUFFIX)
        unsigned = load(source_path)
        package_lock = (V33 if group == '0078' else STANDARD) / (P_PREFIX + group + '.final-m2.output-locks.json')
        include(package_lock)
        assert p['batch_id'] == unsigned['batch_id'] == P_PREFIX + group
        assert p['subject_sha256'] == unsigned['subject_sha256'] == packages_qa[group]['subject_sha256']
        assert p['input_manifest_sha256'] == unsigned['input_manifest_sha256'] == packages_qa[group]['input_manifest_sha256']
        assert p['item_records'] == unsigned['item_records'], group
        assert p['input_manifest'] == unsigned['input_manifest'], group
        old_attachments = {r['formal_target_path']: r for r in unsigned['attachments']}
        current_attachments = {r['formal_target_path']: r for r in p['attachments']}
        assert len(old_attachments) == len(unsigned['attachments']) and len(current_attachments) == len(p['attachments'])
        assert all(current_attachments.get(key) == value for key, value in old_attachments.items()), group
        added_attachments = [value for key, value in current_attachments.items() if key not in old_attachments]
        assert all(ROOT / r['candidate_local_path'] == confirmation and r['sha256'] == sha(confirmation) for r in added_attachments), group
        differences = diff(unsigned, p)
        assert not any(x.startswith(('/item_records/', '/input_manifest/', '/subject_sha256', '/input_manifest_sha256', '/historical_predecessor_delivery_metadata_not_current_signature/', '/final_binding_and_inheritance/')) for x in differences), differences
        mref = p['input_manifest']
        manifest = load(ROOT / mref['candidate_local_path'])
        assert sha(ROOT / mref['candidate_local_path']) == mref['sha256']
        assert pipeline.canonical_payload_sha256(manifest) == p['input_manifest_sha256'] == mref['canonical_payload_sha256']
        assert manifest['m2_snapshot_sha256'] == sha(SNAPSHOT)
        assert manifest['m2_chinese_projection_sha256'] == snapshot['chinese_projection_sha256']
        assert manifest['batch_id'] == p['batch_id'] and manifest['stage'] == 'M3'
        assert manifest['item_inputs'] == [{'item_id': r['item_id'], 'm2_item_subject_sha256': r['m2_item_subject_sha256']} for r in p['item_records']]
        formal_manifest = ROOT / mref['formal_target_path']
        manifest_target_state = inspect_target(formal_manifest, mref['sha256'], ROOT / mref['candidate_local_path'])
        all_ids += [r['item_id'] for r in p['item_records']]
        attachment_count = 0
        target_counts = {'missing': 0, 'different': 0, 'exact': 0}
        for record in p['attachments']:
            path = ROOT / record['candidate_local_path']
            assert sha(path) == record['sha256'], path
            include(path)
            target = ROOT / record['formal_target_path']
            target_counts[inspect_target(target, record['sha256'], path)] += 1
            attachment_count += 1
        p_rows = [r for r in historical_rows if r['role'] == 'producer' and r['scope_id'] == p['batch_id'] and r['output_sha256'] == sha(p_path)]
        assert len(p_rows) == 1, group
        p_row = p_rows[0]
        assert p_row['input_sha256'] == p['input_manifest_sha256'] and p_row['task_id'] == p['producer_task_id']
        assert p_row['context_policy'] == 'full-context' and p_row['status'] == 'completed'
        assert sha(ROOT / p_row['output_path']) == sha(p_path)
        include(ROOT / p_row['output_path'])
        current_receipts.append(p_row)
        cs = [r for r in historical_rows if r['review_of_receipt_id'] == p_row['receipt_id']]
        assert len(cs) <= 1
        state = {'P': p_row['receipt_id'], 'C': None, 'A': None}
        for c_row in cs:
            assert c_row['role'] == 'counter-reviewer' and c_row['status'] == 'completed'
            assert c_row['scope_id'] == p['batch_id'] and c_row['input_sha256'] == sha(p_path)
            assert c_row['task_id'] != p_row['task_id']
            assert sha(ROOT / c_row['output_path']) == c_row['output_sha256']
            c_doc = load(ROOT / c_row['output_path'])
            assert c_doc['subject_sha256'] == p['subject_sha256'] and c_doc['producer_receipt_id'] == p_row['receipt_id']
            assert c_doc['producer_output_sha256'] == sha(p_path)
            assert c_doc['batch_id'] == p['batch_id'] and c_doc['input_manifest_sha256'] == p['input_manifest_sha256']
            assert c_doc['counter_reviewer_task_id'] == c_row['task_id']
            assert [(r['item_id'], r['item_subject_sha256']) for r in c_doc['item_reviews']] == [(r['item_id'], r['item_subject_sha256']) for r in p['item_records']]
            current_receipts.append(c_row)
            state['C'] = c_row['receipt_id']
            a_rows = [r for r in historical_rows if r['review_of_receipt_id'] == c_row['receipt_id']]
            assert len(a_rows) <= 1
            for a_row in a_rows:
                assert a_row['role'] == 'adjudicator' and a_row['status'] == 'accepted' and a_row['context_policy'] == 'full-context'
                assert a_row['scope_id'] == p['batch_id'] and a_row['input_sha256'] == c_row['output_sha256']
                assert len({p_row['task_id'], c_row['task_id'], a_row['task_id']}) == 3
                assert sha(ROOT / a_row['output_path']) == a_row['output_sha256']
                a_doc = load(ROOT / a_row['output_path'])
                assert a_doc['subject_sha256'] == p['subject_sha256'] and a_doc['review_receipt_id'] == c_row['receipt_id']
                assert a_doc['review_output_sha256'] == c_row['output_sha256'] and a_doc['disposition'] == 'accepted'
                assert a_doc['batch_id'] == p['batch_id'] and a_doc['adjudicator_task_id'] == a_row['task_id']
                assert len(a_doc['item_adjudications']) == len(p['item_records'])
                assert [(r['item_id'], r['item_subject_sha256'], r['selected_rendering_id']) for r in a_doc['item_adjudications']] == [(r['item_id'], r['item_subject_sha256'], r['selected_rendering_id']) for r in p['item_records']]
                assert all(r['disposition'] == 'accepted' for r in a_doc['item_adjudications'])
                current_receipts.append(a_row)
                state['A'] = a_row['receipt_id']
        results.append({'batch': group, 'count': len(p['item_records']), 'actual_P': p_path.relative_to(ROOT).as_posix(),
                        'actual_P_sha256': sha(p_path), 'task_id': p['producer_task_id'], 'confirmation': confirmation.relative_to(ROOT).as_posix(),
                        'unsigned_source': source_path.relative_to(ROOT).as_posix(), 'unsigned_source_sha256': sha(source_path),
                        'actual_confirmation_only_differences': differences, 'subject_sha256': p['subject_sha256'],
                        'new_confirmation_attachment_references': added_attachments,
                        'input_manifest_sha256': p['input_manifest_sha256'], 'direct_attachment_references_exact_candidate': attachment_count,
                        'formal_manifest_state': manifest_target_state, 'formal_direct_attachment_states': target_counts,
                        'available_v43_chain': state})
    assert len(all_ids) == len(set(all_ids)) == 3355
    assert len(results) == 18
    counts = {role: sum(r['role'] == role for r in current_receipts) for role in ('producer', 'counter-reviewer', 'adjudicator')}
    assert counts == {'producer': 18, 'counter-reviewer': 16, 'adjudicator': 2}, counts
    # Only the 36 exact current rows are checked with the standard parser; the
    # other 89 historical v43 rows are not rescanned or issued as a final input.
    receipt_order = {r['receipt_id']: i for i, r in enumerate(historical_rows)}
    fixture_rows = sorted(current_receipts, key=lambda r: receipt_order[r['receipt_id']])
    fixture = OUT / 'available-v43-check-fixture.tsv'
    if fixture.exists():
        with fixture.open(encoding='utf-8', newline='') as handle:
            assert list(csv.DictReader(handle, delimiter='\t')) == fixture_rows
    else:
        with fixture.open('w', encoding='utf-8', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=list(historical_rows[0]), delimiter='\t', lineterminator='\n')
            writer.writeheader()
            writer.writerows(fixture_rows)
    standard_receipts = pipeline.validate_task_receipts(fixture)
    assert standard_receipts['valid'] and standard_receipts['errors'] == [], standard_receipts['errors']
    standard_chain_checks = []
    for result in results:
        state = result['available_v43_chain']
        if state['A']:
            p_row = next(r for r in current_receipts if r['receipt_id'] == state['P'])
            errors = pipeline.validate_receipt_chain(standard_receipts,
                producer_receipt_id=state['P'], review_receipt_id=state['C'], adjudication_receipt_id=state['A'],
                stage='M3', scope_id=P_PREFIX + result['batch'], dossier_path=p_row['output_path'], subject_sha256=result['subject_sha256'])
            assert not errors, errors
            standard_chain_checks.append({'batch': result['batch'], 'errors': errors})
    old_m3 = load(ROOT / 'data/editorial/m3-english-naming-snapshot.json')
    assert old_m3['status'] == 'stale' and old_m3['item_count'] == 1526 and old_m3['batch_count'] == 77
    old_project_chain = [formal_by_id[old_m3[field]] for field in ('producer_receipt_id', 'review_receipt_id', 'adjudication_receipt_id')]
    assert all(row['status'] == 'stale' for row in old_project_chain)
    assert not any(row['stage'] == 'M3' and row['scope_id'] == 'PROJECT' and row['role'] == 'adjudicator' and row['status'] == 'accepted' for row in formal_rows)
    # The remaining rows in v43 are historical evidence, not a final assembly input.
    after = {str(path.relative_to(ROOT)): sha(path) for path in protected}
    assert before == after
    for path in protected:
        include(path)
    include(ROOT / 'AGENTS.md')
    include(ROOT / 'docs/workflow/milestones.md')
    include(ROOT / 'build/native-construction/root-m3-final-receipts-20261013/archive-installation-20261018.json')
    include(V33 / 'handoff.json')
    include(V33 / 'exact-two-historical-pointer-delta.jsonl')
    save(OUT / 'stable-checks.json', {'canonical_task_id': TASK, 'date': '2026-10-18', 'packages': results,
         'M2_snapshot_sha256': sha(SNAPSHOT), 'M2_projection_sha256': snapshot['chinese_projection_sha256'],
         'M2_accepted_chain_byte_and_edge_check': [r['receipt_id'] for r in m2_chain],
         '0078_v33_exact_pointer_delta_count': len(pointer_deltas),
         'old_M3_snapshot_sha256': sha(ROOT / 'data/editorial/m3-english-naming-snapshot.json'),
         'old_M3_PROJECT_receipts_remain_stale': [r['receipt_id'] for r in old_project_chain],
         'installed_code_sha256': sha(ROOT / 'scripts/novel_pipeline.py'), 'registry_sha256': sha(REGISTRY),
         'available_v43_current_chain_rows': counts, 'v43_total_rows': len(historical_rows),
         'standard_receipt_validation': {'receipt_count': standard_receipts['receipt_count'], 'accepted_chains': standard_receipts['accepted_chains'], 'errors': standard_receipts['errors'],
              'accepted_available_chain_checks': standard_chain_checks, 'fixture_is_not_an_assembly_candidate': True},
         'missing_formal_targets': [missing_formal_targets[key] for key in sorted(missing_formal_targets)],
         'different_formal_targets': [different_formal_targets[key] for key in sorted(different_formal_targets)],
         'remaining_of_54_not_in_this_locked_input': 54 - len(current_receipts),
         'no_public_guard_or_whole_pool_revalidation': True, 'protected_before_after_equal': before,
         'literary_review_not_repeated': True, 'final_M3_acceptance_or_installation_not_claimed': True})
    save(OUT / 'input-locks.json', {'canonical_task_id': TASK, 'files': [inputs[key] for key in sorted(inputs)],
         'scope': 'Stable exact current-P binding and direct attachment/available v43 chain checks; historical two-domain/known-deltas conclusions inherited, not new literary/full-pool validation.'})
    mapping = b''.join((json.dumps(missing_formal_targets[key], ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n').encode('utf-8') for key in sorted(missing_formal_targets))
    mapping_path = OUT / 'missing-formal-targets.jsonl'
    if mapping_path.exists() and mapping_path.read_bytes() != mapping:
        assert not (OUT / 'output-locks.json').exists(), 'frozen mapping changed'
    mapping_path.write_bytes(mapping)
    print(json.dumps({'packages': len(results), 'bound_existing_item_subject_pairs': len(all_ids), 'v43_current_rows': counts,
         'direct_attachment_references': sum(r['direct_attachment_references_exact_candidate'] for r in results),
         'missing_formal_targets': len(missing_formal_targets), 'different_formal_targets': len(different_formal_targets),
         'input_files': len(inputs), 'formal_unchanged': True}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
