"""Apply only119 adjudicated governance pointers and3 real M2 PROJECT receipts.

No full nomenclature/subject rescan, transaction, snapshot, formal write or M3
binding. The frozen literary payload and its real signatures remain unchanged.
"""
import copy
import csv
import io
import json
import shutil
import sys
from pathlib import Path
from prepare_use_association import sha, sha_bytes, js, jl, tsv, save, savejl, rel, verify
from prepare_abilities_rework_v8 import files_lock

ROOT = Path(__file__).resolve().parents[3]
W = Path(__file__).resolve().parent
PRE = W / 'canglong-2146-m2-final-binding-v2'
OUT = W / 'canglong-2146-m2-install-ready-v3'
TASK = '/root/m3_final_combination_astra'
PREPARED = ROOT / 'build/native-construction/root-m3-final-receipts-20261013/completed-receipts-v38.tsv'
IDS = ['RCP-20261015-7004', 'RCP-20261015-7005', 'RCP-20261015-7006']
HASHES = ['15DA598EF6BAD6B3043761E7ECD0DB3A64AE9AAD9F23A522F25FC858E12D367B',
          'DB2497FB41010C816A27E995903AD4F5E789D86014331914405B32897B4652A6',
          '2597E754C0A3F4E11D6D0A932054CA56193390D5A32A45F39CB50E510EC7D61E']
SUBJECT = '052621B0DDB91F8A07424DD29C538AA868494348A83EF33D6EDEA3184FB4D6D4'
PROJECTION = '4A03BAC55B9A15BEF702AAFE49FC6C35BE1CE98300937D24DC2FFAB03E81BC48'
SCREENING = '2627A97D64541BDCAA59F17388C73E2A29B94923A40E88F25859237C9098888E'
CODE = 'C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
NAME_PROJECTION_FIELDS = ('name_analysis_id', 'item_id', 'structure_type', 'surname_zh',
    'given_name_zh', 'literal_elements', 'allusion_or_resonance', 'relationship_scope', 'disclosure_constraint')


def ref(p): return {'path': rel(p), 'sha256': sha(p)}


def main():
    assert not OUT.exists(), 'Do not overwrite any frozen candidate'
    sys.path.insert(0, str(ROOT / 'scripts'))
    import novel_pipeline as np
    assert sha(ROOT / 'scripts/novel_pipeline.py') == CODE
    assert sha(PREPARED) == '2785BA33E6C5C1B3B020724A9B74045CC0DDC0CAFF19112108E05E61A94DDD56'
    prior_lock = verify(PRE / 'output-locks.json', 'A6FEACA7B0729D3A16CC34436E61A6C55C5CEBCC2846A7C7A2668050820FC1C1')
    formal_expected = {
        'scripts/novel_pipeline.py': CODE,
        'data/editorial/m2-chinese-nomenclature-snapshot.json': '373BD9E926A6E3ECD6FCA6CF5921EB7A53D2660978B4EE558CFEEDE1B9F32D5E',
        'data/editorial/gate.json': '2662E4CE35E952ED64C31CEEB29603CC6A9A573031A36733EC2D3B1CF0767D5A',
        'data/governance/task-receipts.tsv': 'FCFAC98CAE0E3E1601A662241A6A0A5F4CEDC611551B5DB1C8328D455C96B125'}
    before = {p: sha(ROOT / p) for p in formal_expected}
    assert before == formal_expected
    for name in ('chinese-origins.tsv', 'name-analysis.tsv'):
        p = ROOT / 'data/nomenclature' / name; before[rel(p)] = sha(p)
    prepared_rows = tsv(PREPARED)
    assert len(prepared_rows) == 89
    incoming = [next(r for r in prepared_rows if r['receipt_id'] == rid) for rid in IDS]
    assert len({r['task_id'] for r in incoming}) == 3
    assert [r['role'] for r in incoming] == ['producer', 'counter-reviewer', 'adjudicator']
    assert [r['status'] for r in incoming] == ['completed', 'completed', 'accepted']
    assert all(r['stage'] == 'M2' and r['scope_id'] == 'PROJECT' for r in incoming)
    assert incoming[2]['context_policy'] == 'full-context'
    artifacts = []
    for row, digest in zip(incoming, HASHES, strict=True):
        path = ROOT / row['output_path']
        assert row['output_sha256'] == sha(path) == digest
        art = js(path)
        assert art['task_id'] == row['task_id'] and art['schema_version'] == 2
        assert art['stage'] == 'M2' and art['scope_id'] == 'PROJECT'
        assert art['subject_sha256'] == SUBJECT and art['screening_sha256'] == SCREENING
        assert art['chinese_projection_sha256'] == PROJECTION
        artifacts.append(art); before[rel(path)] = digest
    producer, counter, adjudication = artifacts
    assert counter['producer_output_sha256'] == HASHES[0]
    assert adjudication['review_output_sha256'] == HASHES[1]
    assert adjudication['status'] == 'accepted' and adjudication['context_policy'] == 'full-context'
    assert producer['input_manifest']['sha256'] == sha(PRE / 'PROJECT-input-manifest.json') == incoming[0]['input_sha256']
    assert incoming[1]['review_of_receipt_id'] == IDS[0] and incoming[1]['input_sha256'] == HASHES[0]
    assert incoming[2]['review_of_receipt_id'] == IDS[1] and incoming[2]['input_sha256'] == HASHES[1]

    candidate = OUT / 'candidate-root'; shutil.copytree(PRE / 'candidate-root', candidate)
    nominal = candidate / 'nomenclature'
    pending = jl(PRE / 'PROJECT-119-complete-current-responsibility-records.jsonl')
    assert len(pending) == 119
    crows = counter['governance_119']['rows']; arows = adjudication['governance_119_adjudication']['rows']
    assert len(crows) == len(arows) == 119
    cby = {(r['table'], r['id']): (n, r) for n, r in enumerate(crows)}
    aby = {(r['table'], r['id']): (n, r) for n, r in enumerate(arows)}
    assert len(cby) == len(aby) == 119
    raw_tables = {}; table_rows = {}; headers = {}; row_indices = {}
    for table, key in (('chinese-origins.tsv', 'claim_id'), ('name-analysis.tsv', 'name_analysis_id')):
        path = nominal / table; raw_tables[table] = path.read_bytes().splitlines(keepends=True)
        table_rows[table] = tsv(path)
        assert len(raw_tables[table]) == len(table_rows[table]) + 1
        headers[table] = next(csv.reader([raw_tables[table][0].decode('utf-8-sig').rstrip('\r\n')], delimiter='\t'))
        row_indices[table] = {r[key]: n for n, r in enumerate(table_rows[table])}
    changed_lines = {t: set() for t in raw_tables}; applied = []
    for original in pending:
        table, identity = original['table'], original['id']; n = row_indices[table][identity]
        row = table_rows[table][n]
        assert n + 2 == original['line_1based'] and row == original['current_exact_row']
        ci, cr = cby[(table, identity)]; ai, ar = aby[(table, identity)]
        op = original['future_governance_only_operation']; field = op['field']
        new = op['reserved_after']
        assert ar['A_disposition'] == 'accepted-bounded-current-responsibility'
        assert ar['current_exact_row'] == row
        assert ar['authorized_governance_only_operation']['field'] == field
        assert ar['authorized_governance_only_operation']['before'] == row[field] == op['before']
        assert ar['authorized_governance_only_operation']['after'] == cr['reserved_target_after_actual_chain'] == new
        assert cr['current_record_sha256'] == ar['current_record_sha256'] == original['current_row_sha256'] == np.canonical_payload_sha256(row)
        expected = copy.deepcopy(row); expected[field] = new
        assert np.canonical_payload_sha256(expected) == original['expected_after_row_sha256_after_real_receipt_assignment'] == cr['expected_after_row_sha256'] == ar['expected_after_row_sha256']
        # Exact current v2 projection rules: claim governance ID explicitly popped;
        # NAME projection uses the below Chinese fields and unchanged status only.
        if table == 'chinese-origins.tsv':
            assert field == 'evidence_receipt_id' and new == IDS[0]
            pre_lit = {k: v for k, v in row.items() if k != field}
            post_lit = {k: v for k, v in expected.items() if k != field}
        else:
            assert field == 'review_receipt_id' and new == IDS[1]
            pre_lit = {k: row[k] for k in NAME_PROJECTION_FIELDS}; pre_lit['status'] = row['status']
            post_lit = {k: expected[k] for k in NAME_PROJECTION_FIELDS}; post_lit['status'] = expected['status']
        assert pre_lit == post_lit
        assert {k for k in row if row[k] != expected[k]} == {field}
        oldline = raw_tables[table][n + 1]
        ending = '\r\n' if oldline.endswith(b'\r\n') else '\n'
        buf = io.StringIO(newline='')
        csv.DictWriter(buf, fieldnames=headers[table], delimiter='\t', lineterminator=ending).writerow(expected)
        new_line = buf.getvalue().encode('utf-8')
        raw_tables[table][n + 1] = new_line; table_rows[table][n] = expected; changed_lines[table].add(n + 1)
        applied.append({'table': table, 'id': identity, 'item_id': row['item_id'], 'line_1based': n + 2,
            'field': field, 'before': row[field], 'after': new, 'current_full_row_before': row,
            'current_full_row_after': expected, 'canonical_before_sha256': np.canonical_payload_sha256(row),
            'canonical_after_sha256': np.canonical_payload_sha256(expected),
            'before_row_bytes_sha256': sha_bytes(oldline), 'after_row_bytes_sha256': sha_bytes(new_line),
            'current_v2_literary_projection_unchanged': True,
            'actual_C': {'path': incoming[1]['output_path'], 'sha256': HASHES[1], 'pointer': f'/governance_119/rows/{ci}'},
            'actual_A': {'path': incoming[2]['output_path'], 'sha256': HASHES[2], 'pointer': f'/governance_119_adjudication/rows/{ai}'},
            'full_old_chain_and_limits': original['prior_actual_A_pointer'], 'candidate_only_applied': True})
    assert {t: len(v) for t, v in changed_lines.items()} == {'chinese-origins.tsv': 13, 'name-analysis.tsv': 106}
    for table, lines in raw_tables.items():
        path = nominal / table; path.write_bytes(b''.join(lines))
        assert tsv(path) == table_rows[table]
        old_lines = (PRE / 'candidate-root/nomenclature' / table).read_bytes().splitlines(keepends=True)
        assert all(a == b for n, (a, b) in enumerate(zip(old_lines, lines, strict=True)) if n not in changed_lines[table])
    savejl(OUT / 'applied-governance-119.jsonl', applied)

    # Preserve every original registry byte; append only the three actual raw rows.
    registry = candidate / 'task-receipts.tsv'; original_registry = registry.read_bytes()
    old_rows = tsv(registry); assert len(old_rows) == 3399
    assert not set(IDS) & {r['receipt_id'] for r in old_rows}
    prep_lines = PREPARED.read_bytes().splitlines(keepends=True)
    assert len(prep_lines) == len(prepared_rows) + 1
    assert prep_lines[0].decode('utf-8-sig').rstrip('\r\n') == original_registry.splitlines()[0].decode('utf-8-sig')
    incoming_lines = [prep_lines[1 + next(n for n, row in enumerate(prepared_rows) if row['receipt_id'] == rid)] for rid in IDS]
    assert original_registry.endswith(b'\n') and all(line.endswith(b'\n') for line in incoming_lines)
    registry.write_bytes(original_registry + b''.join(incoming_lines))
    (OUT / 'incoming-M2-PROJECT-receipts.tsv').write_bytes(prep_lines[0] + b''.join(incoming_lines))
    assert tsv(OUT / 'incoming-M2-PROJECT-receipts.tsv') == incoming
    final_registry = tsv(registry)
    assert len(final_registry) == 3402 and final_registry[:3399] == old_rows and final_registry[3399:] == incoming
    receipts = np.validate_task_receipts(registry)
    assert receipts['valid'], receipts['errors']
    chain = np.resolve_accepted_receipt_scope(receipts, stage='M2', scope_id='PROJECT', subject_sha256=SUBJECT)
    assert chain['valid'] and chain['adjudication_receipt_id'] == IDS[2], chain
    chain_errors = np.validate_receipt_chain(receipts, producer_receipt_id=IDS[0], review_receipt_id=IDS[1],
        adjudication_receipt_id=IDS[2], stage='M2', scope_id='PROJECT', dossier_path=incoming[0]['output_path'], subject_sha256=SUBJECT)
    assert not chain_errors, chain_errors

    # Only these governance fields/rows changed; reuse the already-calculated
    # complete Chinese projection and assert its existing standard subject again.
    changed_files = []
    for path in (PRE / 'candidate-root').rglob('*'):
        if not path.is_file(): continue
        relative = path.relative_to(PRE / 'candidate-root')
        if sha(path) != sha(candidate / relative): changed_files.append(relative.as_posix())
    assert set(changed_files) == {'nomenclature/chinese-origins.tsv', 'nomenclature/name-analysis.tsv', 'task-receipts.tsv'}
    assert sha(nominal / 'input-dispositions.json') == SCREENING
    report = js(PRE / 'standard-Chinese-validation-full-report.json')
    assert report['chinese_projection_sha256'] == PROJECTION
    assert len(report['warnings']) == 38
    assert np.m2_nomenclature_snapshot_subject_sha256(report, producer['source_critical_sha256']) == SUBJECT
    assert np.canonical_payload_sha256(js(PRE / 'PROJECT-subject-payload.json')) == SUBJECT
    # Not a fresh stage report: do not overwrite the prior120errors or fabricate
    # a valid/completed result from this governance-only proof.
    for path, digest in before.items(): assert sha(ROOT / path) == digest, 'Input drift: ' + path
    assert sha(PREPARED) == '2785BA33E6C5C1B3B020724A9B74045CC0DDC0CAFF19112108E05E61A94DDD56'
    qa = {'mechanical_task_id': TASK, 'candidate_root_absolute': str(candidate),
        'original_frozen_candidate': ref(PRE / 'output-locks.json'), 'only_changed_candidate_files': sorted(changed_files),
        'applied_governance_counts': {t: len(v) for t, v in changed_lines.items()}, 'other_table_cells_and_rows_unchanged': True,
        'registry_original3399_bytes_exact': True, 'registry_total_rows': len(final_registry),
        'incoming_receipts_only': IDS, 'incoming_stages_only': ['M2'], 'registry_standard_valid': receipts['valid'],
        'registry_standard_errors': receipts['errors'], 'real_PROJECT_chain': chain, 'exact_chain_errors': chain_errors,
        'subject_sha256_unchanged': SUBJECT, 'chinese_projection_sha256_unchanged': PROJECTION,
        'screening_sha256_unchanged': SCREENING,
        'invariance_basis': 'Exactly119 changed fields are excluded by current novel_pipeline Chinese v2 projection: origins evidence_receipt_id popped; NAME Chinese whitelist omits review_receipt_id. Every other input byte stayed equal. Existing complete projection/report and standard governed snapshot subject reused, not a new full validation.',
        'projection_rule_code': {'path': 'scripts/novel_pipeline.py', 'sha256': CODE, 'NAME_projection_fields': list(NAME_PROJECTION_FIELDS), 'origins_excluded_governance_field': 'evidence_receipt_id'},
        'old_standard_report_preserved': ref(PRE / 'standard-Chinese-validation-full-report.json'),
        'old_38_risk_warnings_preserved': True, 'required1549_and_checked1566_scope_not_changed': True,
        'full_nomenclature_validation_rerun': False, '3355_item_subject_loop': False, 'M3_guard': False,
        'transaction_dry_run': False, 'formal_install': False, 'M3_rebinding': False,
        'formal_inputs_before_after_same': before, 'remaining': 'Root alone runs current standard dry-run, atomic install and post-write checks. This candidate is not an installed/accepted snapshot.'}
    save(OUT / 'qa.json', qa)
    save(OUT / 'install-input-manifest.json', {'mechanical_task_id': TASK, 'candidate_root': rel(candidate),
        'original_signed_PROJECT_input_manifest': ref(PRE / 'PROJECT-input-manifest.json'),
        'subject_sha256': SUBJECT, 'chinese_projection_sha256': PROJECTION, 'screening_sha256': SCREENING,
        'actual_receipts': incoming, 'applied_governance': ref(OUT / 'applied-governance-119.jsonl'),
        'candidate_files': [ref(p) for p in sorted(candidate.rglob('*')) if p.is_file()],
        'scope': 'Exact119 governance fields and3actual M2 receipts only, authorized by actualP/C/A. Assembly manifest, not a replacement literary signature or governed subject.'})
    save(OUT / 'input-locks.json', {'original_candidate': prior_lock, 'prepared_receipt_source': ref(PREPARED),
        'actual_P_C_A': [ref(ROOT / r['output_path']) for r in incoming], 'before_after_read_inputs': before,
        'script': ref(Path(__file__)), 'no_full_guard_readset_claim': True})
    save(OUT / 'handoff.json', {'mechanical_task_id': TASK, 'candidate_root': rel(candidate),
        'candidate_root_absolute': str(candidate), 'actual_change': '13origin5010→7004;106NAME5011→7005;append actual7004/7005/7006 only.3399candidate registry bytes and all other candidate files retained.',
        'subject_sha256': SUBJECT, 'chinese_projection_sha256': PROJECTION, 'screening_sha256': SCREENING,
        'qa': ref(OUT / 'qa.json'), 'install_input_manifest': ref(OUT / 'install-input-manifest.json'),
        'incoming_M2_only': ref(OUT / 'incoming-M2-PROJECT-receipts.tsv'),
        'root_next': 'Current-v2 standard dry-run/atomic install/post-write check; no extra integrity A gate. Actual finalM2acceptance precedes one18M3manifest rebinding.',
        'safe_stop': 'No process/guard/transaction, no formal write or M3 changes; old signatures and locks untouched.'})
    files_lock(OUT)
    print(json.dumps({'candidate_root': str(candidate), 'output_lock': ref(OUT / 'output-locks.json'),
        'handoff': ref(OUT / 'handoff.json'), 'install_input_manifest': ref(OUT / 'install-input-manifest.json'),
        'registry': ref(registry), 'registry_rows': len(final_registry), 'registry_valid': receipts['valid'],
        'real_PROJECT_chain': chain, 'subject': SUBJECT, 'projection': PROJECTION, 'screening': SCREENING}, ensure_ascii=False), flush=True)


if __name__ == '__main__': main()
