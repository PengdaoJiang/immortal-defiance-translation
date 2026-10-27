"""Mechanical eight-field inheritance on the formal M2 base; never install or sign."""
import copy
import csv
import io
import json
import shutil
import sys
from pathlib import Path

from prepare_use_association import sha, sha_bytes, js, jl, tsv, save, savejl, rel
from prepare_abilities_rework_v8 import files_lock

ROOT = Path(__file__).resolve().parents[3]
WORK = Path(__file__).resolve().parent
OUT = WORK / 'canglong-2146-m2-narrow-v1'
TASK = '/root/m3_final_combination_astra'
LOCAL = ROOT / 'data/nomenclature/batches/attempts/M3-canglong-20261007-chinese-local'
LOCKS = {
    'producer.md': '67528E697BDC5A40EB28AFCB740A153D782B47E698F0D272FFAF74CD25D3FE40',
    'counter-review.md': 'A151720A85D3A326AE1FAFADE69B77E8EACAED06575AD0B702A91DBA95B306F0',
    'adjudication.md': 'A6C9590D3BE665B408F4140AA7EE6EBF129F1F37718BBBDA6440779147074961',
    'chinese-delta.json': 'E65D5A7116A5B65A6500B384E37F3BEA09F64EC340816DB4685EDC65354B8AA0',
}


def ref(path):
    return {'path': rel(path), 'sha256': sha(path)}


def rewrite_one_tsv_cell(path, identity, selector, field, before, after):
    """Keep every other original row byte-identical, including its terminator."""
    raw = path.read_bytes()
    lines = raw.splitlines(keepends=True)
    rows = tsv(path)
    assert len(lines) == len(rows) + 1, 'multiline TSV requires a separate exact serializer'
    header = next(csv.reader([lines[0].decode('utf-8-sig').rstrip('\r\n')], delimiter='\t'))
    matched = [i for i, row in enumerate(rows) if row[identity] == selector]
    assert len(matched) == 1
    i = matched[0]
    assert rows[i][field] == before
    rows[i][field] = after
    ending = '\r\n' if lines[i + 1].endswith(b'\r\n') else '\n'
    buf = io.StringIO(newline='')
    csv.DictWriter(buf, fieldnames=header, delimiter='\t', lineterminator=ending).writerow(rows[i])
    replacement = buf.getvalue().encode('utf-8')
    lines[i + 1] = replacement
    path.write_bytes(b''.join(lines))
    new_lines = path.read_bytes().splitlines(keepends=True)
    old_lines = raw.splitlines(keepends=True)
    assert all(a == b for n, (a, b) in enumerate(zip(old_lines, new_lines, strict=True)) if n != i + 1)
    return {'table': path.name, 'line_1based': i + 2, 'id': selector, 'field': field,
            'before_row_sha256': sha_bytes(old_lines[i + 1]), 'after_row_sha256': sha_bytes(replacement),
            'all_other_rows_byte_identical': True}


def main():
    assert not OUT.exists(), 'Frozen candidates are never overwritten'
    sys.path.insert(0, str(ROOT / 'scripts'))
    import novel_pipeline as np
    assert sha(ROOT / 'scripts/novel_pipeline.py') == 'C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
    assert sha(np.M2_NOMENCLATURE_SNAPSHOT_PATH) == '423640F5628517F02977E7523BB51BE3B320B8809DBBBDE3FA8467C49B5C1C53'
    assert sha(np.TASK_RECEIPTS_PATH) == 'FCFAC98CAE0E3E1601A662241A6A0A5F4CEDC611551B5DB1C8328D455C96B125'
    for name, digest in LOCKS.items():
        assert sha(LOCAL / name) == digest
    delta = js(LOCAL / 'chinese-delta.json')
    manifest = js(np.NOMENCLATURE_MANIFEST_PATH)
    source_screen = ROOT / manifest['screening_evidence']['path']
    assert sha(source_screen) == manifest['screening_evidence']['sha256'] == 'F7ADD9219D9F1FABBC271EE8AF5FF5C7C93BA0596430DEEF1A1596BF76F983A6'
    screen = js(source_screen)
    original_screen = copy.deepcopy(screen)
    current_group = next(g for g in screen['dispositions'] if g['group_id'] == 'M2-SCREEN-M391-0080')
    old_group = copy.deepcopy(current_group)
    assert current_group['item_ids'] == ['NOM-002146']
    assert len(current_group['inherited_chain']['members']) == 1
    member = current_group['inherited_chain']['members'][0]
    assert member['claim_ids'] == ['ZHOR-009328']
    inputs = [ROOT / 'scripts/novel_pipeline.py', np.M2_NOMENCLATURE_SNAPSHOT_PATH,
              np.TASK_RECEIPTS_PATH, np.GATE_PATH, np.NOMENCLATURE_MANIFEST_PATH,
              np.RESEARCH_SOURCES_PATH, source_screen, ROOT / 'build/manifests/paragraphs.jsonl']
    inputs += [LOCAL / name for name in LOCKS]
    candidate = OUT / 'candidate-root'
    nom = candidate / 'nomenclature'
    nom.mkdir(parents=True)
    for name in np.NOMENCLATURE_TABLE_SCHEMAS:
        source = np.NOMENCLATURE_DIR / (name + '.tsv')
        inputs.append(source)
        shutil.copyfile(source, nom / source.name)
    for name in ('n0-inventory-coverage.tsv',):
        source = np.NOMENCLATURE_DIR / name
        inputs.append(source)
        shutil.copyfile(source, nom / name)
    (candidate / 'research').mkdir()
    shutil.copyfile(np.RESEARCH_SOURCES_PATH, candidate / 'research/sources.tsv')
    shutil.copyfile(np.TASK_RECEIPTS_PATH, candidate / 'task-receipts.tsv')
    input_locks = [ref(p) for p in dict.fromkeys(inputs)]
    cell_checks = []
    for change in delta['changes']:
        change_id, field = change['change_id'], change['field']
        if change_id == 'CN-01':
            cell_checks.append(rewrite_one_tsv_cell(nom / 'items.tsv', 'item_id', 'NOM-002146', field,
                                                   change['old_value'], change['new_value']))
        elif change_id == 'CN-02':
            cell_checks.append(rewrite_one_tsv_cell(nom / 'chinese-origins.tsv', 'claim_id', 'ZHOR-009328', field,
                                                   change['old_value'], change['new_value']))
        else:
            target = member if change_id == 'CN-08' else current_group
            assert target[field] == change['old_value'], change_id
            target[field] = copy.deepcopy(change['new_value'])
    assert len(delta['changes']) == 8 and len(cell_checks) == 2
    p_ref, c_ref, a_ref = [ref(LOCAL / name) for name in ('producer.md', 'counter-review.md', 'adjudication.md')]
    a_text = (LOCAL / 'adjudication.md').read_text(encoding='utf-8')
    a_excerpt = a_text.split('\n\n')[1]
    assert '采用P的CN-01至CN-08八字段精确差分' in a_excerpt
    c_text = (LOCAL / 'counter-review.md').read_text(encoding='utf-8')
    c_lines = c_text.splitlines(keepends=True)
    member['reviewed_scope'] = {'artifact': c_ref, 'start_line': 1, 'end_line': len(c_lines),
                                'sha256': np.sha256_text(''.join(c_lines))}
    member['adjudication_excerpt'] = a_excerpt
    current_group['inherited_chain'] = {
        'schema_version': 2,
        'producer': {'task_id': '01a1155d-545c-7f11-8de8-c3299399494b', 'artifact': p_ref},
        'counter_review': {'task_id': '01a11577-a374-72e1-a66b-80184bc0d73a', 'artifact': c_ref,
                           'locks_producer_sha256': p_ref['sha256']},
        'adjudication': {'task_id': '01a0b8cd-4168-7bb2-a7fd-afa33b150d85', 'artifact': a_ref,
                         'locks_counter_review_sha256': c_ref['sha256'], 'disposition': 'adopted-with-limits',
                         'disposition_excerpt': a_excerpt},
        'members': [member],
    }
    for evidence in (p_ref, c_ref, a_ref, ref(LOCAL / 'chinese-delta.json')):
        if evidence not in current_group['evidence']:
            current_group['evidence'].append(evidence)
    assert all(r in current_group['evidence'] for r in old_group['evidence'])
    tables = {name: tsv(nom / (name + '.tsv')) for name in np.NOMENCLATURE_TABLE_SCHEMAS}
    owners = {r['item_id']: r for r in tables['items']}
    old_tables = {name: tsv(np.NOMENCLATURE_DIR / (name + '.tsv')) for name in np.NOMENCLATURE_TABLE_SCHEMAS}
    old_owners = {r['item_id']: r for r in old_tables['items']}
    sources = {r['source_id']: r for r in tsv(candidate / 'research/sources.tsv')}
    member['projection_sha256'] = np.canonical_payload_sha256(
        np._m2_external_inherited_member_projection(current_group, member, tables=tables, source_metadata=sources))
    membership, local_errors = np._validate_m2_external_inherited_chain(
        current_group, item_owners=owners, tables=tables, source_metadata=sources,
        evidence_refs={(r['path'], r['sha256']) for r in current_group['evidence']},
        group_anchors={r['anchor']: r['sha256'] for r in current_group['local_anchors']},
        receipts=np.validate_task_receipts(candidate / 'task-receipts.tsv'))
    assert not local_errors, local_errors
    assert set(membership) == {'NOM-002146'}
    paragraphs = {r['paragraph_id']: r for r in jl(ROOT / 'build/manifests/paragraphs.jsonl')}
    assert len(current_group['local_anchors']) == len(member['local_anchors']) == 24
    assert all(paragraphs[a['anchor']]['critical_sha256'] == a['sha256'] for a in member['local_anchors'])
    # The current, real historical predecessor remains explicitly draft-only.
    # A later immutable candidate must bind the actual root-created stale predecessor.
    assert screen['prior_snapshot'] == original_screen['prior_snapshot']
    screen_path = nom / 'input-dispositions.json'
    save(screen_path, screen)
    manifest['screening_evidence'] = ref(screen_path)
    save(nom / 'manifest.json', manifest)
    unchanged_groups = []
    changed_groups = []
    for before, after in zip(original_screen['dispositions'], screen['dispositions'], strict=True):
        target = unchanged_groups if before == after else changed_groups
        target.append({'group_id': after['group_id'], 'before_sha256': np.canonical_payload_sha256(before),
                       'after_sha256': np.canonical_payload_sha256(after)})
    assert [g['group_id'] for g in changed_groups] == ['M2-SCREEN-M391-0080']
    print('Exact eight fields and actual local inherited-chain validation passed; checking item subjects.', flush=True)
    subjects = []
    for i, item_id in enumerate(sorted(owners)):
        before = np.nomenclature_item_subject_sha256(item_id, 'M2', item_owners=old_owners, tables=old_tables)
        after = np.nomenclature_item_subject_sha256(item_id, 'M2', item_owners=owners, tables=tables)
        subjects.append({'item_id': item_id, 'active': owners[item_id]['research_status'] != 'deprecated',
                         'before': before, 'after': after, 'unchanged': before == after})
        if (i + 1) % 1000 == 0:
            print(f'Current M2 item subjects checked: {i + 1}', flush=True)
    assert [r['item_id'] for r in subjects if not r['unchanged']] == ['NOM-002146']
    active = [r for r in subjects if r['active']]
    assert len(subjects) == 3375 and len(active) == 3355
    old_origins = {r['claim_id']: r for r in old_tables['chinese-origins']}
    new_origins = {r['claim_id']: r for r in tables['chinese-origins']}
    assert [k for k in old_origins if old_origins[k] != new_origins[k]] == ['ZHOR-009328']
    for historical in ('ZHOR-004018', 'ZHOR-004019'):
        assert old_origins[historical] == new_origins[historical]
    retained = []
    for path in sorted(candidate.rglob('*')):
        if not path.is_file() or path.name in {'items.tsv', 'chinese-origins.tsv', 'manifest.json', 'input-dispositions.json'}:
            continue
        source = np.TASK_RECEIPTS_PATH if path.name == 'task-receipts.tsv' else ROOT / 'data' / path.relative_to(candidate)
        assert sha(path) == sha(source)
        retained.append({'candidate': rel(path), 'formal_base': ref(source), 'byte_identical': True})
    # Preserve the complete relevant chain and exact old group as evidence, without recopying other domains.
    for name in LOCKS:
        target = OUT / 'evidence' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(LOCAL / name, target)
        assert sha(target) == LOCKS[name]
    save(OUT / 'evidence/formal-predecessor-group.json', old_group)
    save(OUT / 'current-group.json', current_group)
    savejl(OUT / 'item-M2-subject-comparison.jsonl', subjects)
    save(OUT / 'group-record-comparison.json', {'changed': changed_groups, 'unchanged': unchanged_groups})
    save(OUT / 'exact-eight-operations.json', {'original_delta': ref(LOCAL / 'chinese-delta.json'),
         'actual_current_screening_base': ref(source_screen), 'operations': delta['changes'],
         'materialized_TSV_cells': cell_checks,
         'binding_only_successor': 'Actual existing local P/C/A, C full reviewed scope, actual A excerpt, member projection; old source chain retained in evidence.'})
    snapshot = js(np.M2_NOMENCLATURE_SNAPSHOT_PATH)
    registry = tsv(np.TASK_RECEIPTS_PATH)
    project_chain = [next(r for r in registry if r['receipt_id'] == snapshot[k])
                     for k in ('producer_receipt_id', 'review_receipt_id', 'adjudication_receipt_id')]
    gate = js(np.GATE_PATH)
    transaction = {
        'mechanical_task_id': TASK, 'formal_write': False, 'standard_transaction_executed': False,
        'candidate_status': 'Exact Chinese payload prepared; NOT an installable/accepted M2 successor. Pending real stale predecessor, final prior binding, full standard QA and actual independent PROJECT chain.',
        'formal_current_snapshot': ref(np.M2_NOMENCLATURE_SNAPSHOT_PATH),
        'formal_current_snapshot_status': snapshot['status'],
        'draft_prior_snapshot_preserved_from_formal_screening': screen['prior_snapshot'],
        'draft_prior_is_NOT_current_stale_predecessor': True,
        'real_current_PROJECT_chain': project_chain,
        'current_gate': ref(np.GATE_PATH),
        'current_chinese_decision': gate['editorial_decisions']['chinese_nomenclature_research_completed'],
        'current_English_decision': gate['editorial_decisions']['english_naming_system_approved'],
        'necessary_order': [
            'Eligible PROJECT roles inherit the already adjudicated local eight-operation chain and all unchanged accepted scope; no renewed source/novel research.',
            'Root alone performs the authorized existing lifecycle reopening: preserve captured 423640 predecessor; create and archive its real stale successor, reopen the old Chinese completion decision, retain M0/M1 and no accepted English stage.',
            'A new immutable candidate binds that exact real stale archive in screening.prior_snapshot and preserves all eight payload values; refresh screening/manifest and recompute the complete current Chinese projection and PROJECT governed subject with the standard functions.',
            'Real distinct PROJECT P/C/A lock this final candidate; P binds full subject and screening, C binds the new actual P hash and carries exact required group records with unchanged judgments explicitly inherited, A binds the actual C hash and matches actual checked coverage. No old signature is attributed to new bytes.',
            'Candidate registry retains all historical identity/input/output/edge bytes, permits only authorized old-M2 status/notes lifecycle closure, appends actual new M2 receipts. Do not include new M3 receipts in this M2 transaction.',
            'Root runs existing m2-repair-assemble --candidate-root <final-candidate> --dry-run, then the same controlled non-dry transaction and its post-write verification. No new gate or custom acceptance path.',
            'Only after one accepted final M2 snapshot exists, bind every current M3 package to it once, while preserving unchanged literary content and actual historical responsibility.'
        ],
        'not_generated': ['future stale snapshot', 'new captured M2 snapshot', 'future PROJECT subject', 'unsigned imitation of an actual PROJECT P/C/A', 'new receipt rows'],
        'standard_entry': 'scripts/novel_pipeline.py:assemble_m2_repair -> _assemble_m2_external_repair (v2)',
    }
    save(OUT / 'transaction-prerequisites.json', transaction)
    qa = {'mechanical_task_id': TASK, 'formal_M2_base_only': True, 'all_scopes_M3_English_not_imported': True,
          'eight_exact_operations': 8, 'single_changed_group': changed_groups[0],
          'unchanged_groups': len(unchanged_groups), 'local_actual_chain_validation_errors': local_errors,
          'candidate_member_projection_sha256': member['projection_sha256'], 'current_24_anchors_valid': True,
          'total_items': len(subjects), 'active_items': len(active), 'unchanged_active_M2_subjects': sum(r['unchanged'] for r in active),
          'changed_M2_subject': next(r for r in subjects if not r['unchanged']),
          'historical_004018_004019_unchanged': True, 'retained_files': retained,
          'full_PROJECT_or_transaction_QA_not_run': True, 'no_guard_no_acceptance': True}
    save(OUT / 'qa.json', qa)
    for locked in input_locks:
        assert sha(ROOT / locked['path']) == locked['sha256'], 'Formal/input drift during preparation: ' + locked['path']
    save(OUT / 'input-locks.json', {'files': input_locks, 'script': ref(Path(__file__)), 'before_after_identical': True,
                                  'scope': 'Enumerated actual base files only, not a full guard read-set.'})
    files_lock(OUT)
    print(json.dumps({'output_lock_sha256': sha(OUT / 'output-locks.json'), 'screening_sha256': sha(screen_path),
                      'member_projection': member['projection_sha256'], 'changed_M2': qa['changed_M2_subject'],
                      'unchanged_active': qa['unchanged_active_M2_subjects']}, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
