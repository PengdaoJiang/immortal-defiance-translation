"""Read-only D2 audit and apply_patch payload builder; never writes input/output files."""
import collections
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
SNAPSHOT = ROOT / 'build/cli-construction/legacy-assets-20261004-inputs'
P_JOB = ROOT / 'build/cli-construction/legacy-assets-DE-screen-20261004-a/job-01'
TABLE_REL = 'build/staging/m2-repair-20260828-candidate/nomenclature/chinese-origins.tsv'
CURRENT_TARGET = 'build/staging/m2-external-20261004-current-candidate/nomenclature/chinese-origins.tsv'
LOCKS = {
    str(P_JOB / 'proposal.md'): '5AFADA9A5627F6A10384A0A0804513177F13D12ADC01AAFC9009DE8BDD360F16',
    str(P_JOB / 'edits.json'): 'CF167F95E48FB7402FF39FDF4F715B5DFBEABE73CA41AC6C37BCC9C14ECE0F2E',
    str(SNAPSHOT / TABLE_REL): 'A90018740A2E475041C18C6D2AC60E1844398900F3E587443DF4CF5829EA9000',
    str(SNAPSHOT / 'data/nomenclature/chinese-origins.tsv'): '1C91EB38DD0B87D1913ADAC2D7B5EE3579BF0D680CCC1EF7390D361C188676A2',
    str(ROOT / 'build/cli-construction/legacy-assets-D1-counter-20261004-a/job-01/counter-review.md'): 'F63467B008115C0523A65E488F7960F3EFFAA855291A7F83C4D63FCACA04F5CF',
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest().upper()


for path, expected in LOCKS.items():
    assert sha(path) == expected, path
proposal = json.loads((P_JOB / 'edits.json').read_text(encoding='utf-8'))


def table(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream, delimiter='\t')
        rows = list(reader)
        assert len(reader.fieldnames) == 12
    result = {row['claim_id']: row for row in rows}
    assert len(result) == len(rows)
    return result


rows = table(SNAPSHOT / TABLE_REL)
formal = table(SNAPSHOT / 'data/nomenclature/chinese-origins.tsv')
assert list(rows) == [f'ZHOR-{n:06d}' for n in range(1, 7199)]
assert list(formal) == [f'ZHOR-{n:06d}' for n in range(1, 3763)]
assert len(proposal['edits']) == 637
cells = set()
for edit in proposal['edits']:
    assert edit['field'] in {'notes', 'claim_text'}
    assert edit['old'] != edit['new']
    assert len(edit['claim_ids']) == len(set(edit['claim_ids']))
    actual_matches = {key for key, row in rows.items() if row[edit['field']] == edit['old']}
    assert set(edit['claim_ids']) == actual_matches
    for key in edit['claim_ids']:
        assert (key, edit['field']) not in cells
        cells.add((key, edit['field']))
edited_ids = {key for key, field in cells}
retained_ids = proposal['coverage']['retained_claim_ids']
assert len(edited_ids) == 5516
assert len(retained_ids) == len(set(retained_ids)) == 1682
assert set(retained_ids) == set(rows) - edited_ids
assert sum(field == 'claim_text' for key, field in cells) == 94
assert sum(field == 'notes' for key, field in cells) == 5516
for key, old in formal.items():
    fields_changed = {field for field in old if old[field] != rows[key][field]}
    assert fields_changed in (set(), {'status', 'notes'})


def partition(key):
    if key not in formal:
        return 'candidate_only_' + rows[key]['status']
    return 'formal_' + formal[key]['status'] + '_to_' + rows[key]['status']


RULES = {
    'claim_pointer_not_discharged': 'reject：claim_text尾句明确把词界与异义排除留在producer；行内摘要和单个critical锚不能证明其全部展开。保原文，不派归档重查。正式已有claim另受不可改正文约束。',
    'formal_supported_unchanged': 'reject：正式与候选同为supported，现行历史迁移校验禁止仅改notes；不造替代claim、不改status。',
    'formal_superseded_unchanged': 'reject：正式已有superseded历史行，冻结历史及同status notes均不得回写。',
    'formal_lifecycle_transition': 'reject此清理：旧候选的supported到superseded属于原修复链；虽可有真实status+notes关闭，不授权删掉其说明、资格与版本关系，或让关闭notes变空。本C不重判、重签或恢复该历史链。',
    'candidate_inactive_history': 'reject：未入正式但已在旧候选中superseded的20行仍是历史；不借新写产物清退失活证据，不复活。',
    'new_unlocked_payload_only': 'modify执行目标：精简仅可用于主任务正在形成的新写未锁当前origins载荷中本附件逐项列出的未入正式supported行；不回写受审快照、20260828候选、历史审裁稿或正式表。目标尚未存在，当前实施数0。',
    'retain_producer_pointer': 'modify文字：完整保留“上游裁定另见 producer record”；只删同组final-chain successor治理流水。item_id相同不等于同义、同源角色或同一裁定；缺具体路径不是取消限制的理由。',
    'local_scope_encoded': '这些命中行的claim_type/source_id/lineage全部为novel-sense/SRC-LOCAL-CRITICAL/uncertain；新载荷可不再重复通用首创免责声明，不据此推出无外源、首创或当前accepted。',
    'preserve_substantive_limits': '保留P new内完整来源角色、词界、声源、条件歧义、废止反向锚、明确predecessor ID及特殊更正。不改变其他11字段；原行claim_id、来源、receipt及原锁表仍供准确版本追溯，不以item_id替代。',
}


def reviewed_entry(index, edit):
    buckets = collections.defaultdict(list)
    for key in edit['claim_ids']:
        buckets[partition(key)].append(key)
    eligible = [key for key in edit['claim_ids']
                if edit['field'] == 'notes' and key not in formal and rows[key]['status'] == 'supported']
    retain = [key for key in edit['claim_ids'] if key not in eligible]
    reasons = []
    if edit['field'] == 'claim_text':
        reasons.append('claim_pointer_not_discharged')
    else:
        for bucket, code in [
            ('formal_supported_to_supported', 'formal_supported_unchanged'),
            ('formal_superseded_to_superseded', 'formal_superseded_unchanged'),
            ('formal_supported_to_superseded', 'formal_lifecycle_transition'),
            ('candidate_only_superseded', 'candidate_inactive_history'),
        ]:
            if buckets.get(bucket):
                reasons.append(code)
    new = edit['old']
    if eligible:
        reasons.extend(['new_unlocked_payload_only', 'preserve_substantive_limits'])
        new = edit['new']
        if 'remove_unkeyed_producer_record_lookup' in edit['reason_codes']:
            new, number = re.subn(
                r'；2026-08-28 M2-N1-\d{4} final-chain successor：中文来源、locator 与文学结论不变，仅治理链更新。',
                '', edit['old'])
            assert number == 1
            assert '上游裁定另见 producer record。' in new
            reasons.append('retain_producer_pointer')
        if 'remove_redundant_local_scope_disclaimer' in edit['reason_codes']:
            reasons.append('local_scope_encoded')
            for key in eligible:
                assert (rows[key]['claim_type'], rows[key]['source_id'], rows[key]['lineage']) == (
                    'novel-sense', 'SRC-LOCAL-CRITICAL', 'uncertain')
        assert new != edit['old']
        for word in ['旧模板和反向锚结论作废。', '干净 successor 逐字投影 producer 锁定判断。']:
            if word in edit['old']:
                assert word in new
        assert re.findall(r'ZHOR-\d{6}', new) == re.findall(r'ZHOR-\d{6}', edit['old'])
    return {
        'group_id': f'D2-G{index:03d}',
        'producer_json_pointer': f'/edits/{index-1}',
        'disposition': 'modify' if eligible else 'reject',
        'field': edit['field'],
        'claim_ids': edit['claim_ids'],
        'old': edit['old'],
        'producer_proposed_new': edit['new'],
        'new': new,
        'new_applies_only_to_claim_ids': eligible,
        'retain_old_claim_ids': retain,
        'status_partitions': dict(buckets),
        'target_path': CURRENT_TARGET if eligible else None,
        'target_kind': 'new_unlocked_current_payload_not_yet_present' if eligible else 'no_edit',
        'apply_now': False,
        'reason_codes': reasons,
    }


entries = [reviewed_entry(i, e) for i, e in enumerate(proposal['edits'], 1)]
decisions = collections.Counter(e['disposition'] for e in entries)
eligible_ids = {key for e in entries for key in e['new_applies_only_to_claim_ids']}
assert decisions == {'reject': 498, 'modify': 139}
assert len(eligible_ids) == 1792
assert sum(len(e['new_applies_only_to_claim_ids']) for e in entries
           if 'retain_producer_pointer' in e['reason_codes']) == 322
assert all(e['field'] == 'notes' for e in entries if e['new_applies_only_to_claim_ids'])
transition_note_checks = collections.Counter()
for edit in proposal['edits']:
    if edit['field'] != 'notes':
        continue
    for key in edit['claim_ids']:
        if partition(key) != 'formal_supported_to_superseded':
            continue
        state = ('empty' if not edit['new'].strip() else
                 'equal_formal_notes' if edit['new'] == formal[key]['notes'] else
                 'nonempty_different_formal_notes')
        transition_note_checks[state] += 1
assert transition_note_checks == {'empty': 238, 'equal_formal_notes': 120,
                                  'nonempty_different_formal_notes': 1513}


def counts(keys):
    return dict(sorted(collections.Counter(partition(key) for key in keys).items()))


header = {
    'artifact': 'legacy-assets-D2-independent-counter-review-edits',
    'status': 'counter_review_for_main_adjudication_not_accepted_not_applied',
    'producer_task_id': '01a10436-7658-7b72-9f8c-c26ddd11941b',
    'counter_task_id': None,
    'counter_identity_binding': 'Host binds this invocation from its real thread.started; no owner/inherited UUID substitution.',
    'review_date': '2026-10-04',
    'input_snapshot_root': str(SNAPSHOT),
    'input_relative_path': TABLE_REL,
    'locked_inputs': LOCKS,
    'dependency_observations': {
        'scripts/novel_pipeline.py': {
            'sha256': 'E2B331DC97B0E7DE24F71423D4031BFF76408B2E2EE81A61AB1A672215A07912',
            'checked_code': ['15425-15455 history transition', '15773-15869 source registry',
                             '9104-9116 v2 report', '8928-8934 full-row projection'],
            'recheck_sha256': '8A68D1C1BB4BFCB54CCF26177B80B47204363550564B6B3BF4053045AA5C6951',
            'recheck_observation': 'Concurrent main work changed the live file hash; reread history 15968-15999, registry 16316-16412, and v2 report 9647-9659. Relevant behavior is unchanged. This live dependency is not a locked D2 input.',
        },
        'data/nomenclature/chinese-origins.tsv': {
            'sha256': '1C91EB38DD0B87D1913ADAC2D7B5EE3579BF0D680CCC1EF7390D361C188676A2',
            'observation': 'Current formal origins matches the frozen formal dependency; read hash only outside snapshot.',
        },
        CURRENT_TARGET: {
            'exists_at_review': False,
            'directory_members_at_review': ['forms.tsv', 'items.tsv'],
            'observation': 'No origin notes display exists in v2 report; no actual current origin cell target yet.',
        },
    },
    'coverage': {
        'input_rows': 7198, 'input_columns': 12, 'producer_groups': 637,
        'claim_text_groups': 43, 'notes_groups': 594,
        'claim_text_cell_proposals': 94, 'notes_cell_proposals': 5516,
        'distinct_proposed_rows': 5516, 'producer_retained_rows': 1682,
        'all_row_status_partitions': counts(rows),
        'proposed_row_status_partitions': counts(edited_ids),
        'retained_row_status_partitions': counts(retained_ids),
        'group_dispositions': {'accept': 0, 'modify': 139, 'reject': 498},
        'conditional_new_payload_notes_rows': 1792,
        'producer_pointer_restored_in_conditional_notes_rows': 322,
        'claim_text_cells_rejected': 94,
        'notes_cells_with_no_cleanup_permission': 3724,
        'formal_transition_proposed_notes_checks': dict(sorted(transition_note_checks.items())),
        'actually_modified_production_rows': 0,
        'actually_removed_characters': 0,
        'review_limit': 'All grouped old/new expressions and exact memberships read; repeated expressions share judgments. No TP materials read or cultural facts researched; unedited 1682 claims were not independently reread or re-researched.',
    },
    'interpretation': {
        'new': 'For modify, exact proposed text only for new_applies_only_to_claim_ids in the named new unlocked target. For reject, new equals frozen old. It never authorizes editing any locked file.',
        'retain_old_claim_ids': 'Keep frozen candidate fields unchanged under this cleanup; do not roll back a historical lifecycle transition to the formal pre-transition version.',
        'target_absence': 'No further task, reconstruction, view, claim replacement, receipt signing or pipeline change is required to realize this cleanup. If no genuine current consumption arises, this cleanup simply remains unapplied.',
        'version_precedence': 'Later accepted literary/identity changes take precedence. Do not apply a stale old/new match over them; no full legacy restoration is authorized.',
        'exact_target_guard': 'Only consider the named genuinely new unlocked payload when its claim_id and all 12 pre-edit fields exactly match the frozen row and no later adopted chain overrides it. A mismatch means do not apply this cleanup, not restore old content or open a repair task.',
        'acceptance': 'Inherited supported is a historical status only; this C is neither cultural-source acceptance nor M2 PROJECT acceptance nor English authorization.',
        'artifact_contract': 'This is a review attachment, not a new pipeline input/schema/ledger. Main task alone adjudicates and formally writes through the existing controlled route.',
    },
    'reason_dictionary': RULES,
    'producer_retained_claim_ids': retained_ids,
    'production_file_edits': [],
}


mode = sys.argv[1]
if mode == 'stats':
    print(json.dumps(header['coverage'], ensure_ascii=False, indent=2))
elif mode == 'header':
    assert not (JOB / 'corrected-edits.json').exists()
    lines = json.dumps(header, ensure_ascii=False, indent=2).splitlines()
    lines[-2] += ','
    lines[-1:] = ['  "groups": [', '  "__D2_NEXT_GROUP__"', '  ]', '}']
    print('*** Begin Patch\n*** Add File: ' + (JOB / 'corrected-edits.json').as_posix())
    print('\n'.join('+' + line for line in lines))
    print('*** End Patch')
elif mode == 'chunk':
    start, end = map(int, sys.argv[2:4])
    assert 0 <= start < end <= len(entries)
    print('*** Begin Patch\n*** Update File: ' + (JOB / 'corrected-edits.json').as_posix())
    print('@@\n-  "__D2_NEXT_GROUP__"')
    for i in range(start, end):
        suffix = ',' if i < len(entries) - 1 else ''
        print('+  ' + json.dumps(entries[i], ensure_ascii=False, separators=(',', ':')) + suffix)
    if end < len(entries):
        print('+  "__D2_NEXT_GROUP__"')
    print('*** End Patch')
elif mode == 'verify':
    actual = json.loads((JOB / 'corrected-edits.json').read_text(encoding='utf-8'))
    assert actual == dict(header, groups=entries)
    assert sha(ROOT / 'data/nomenclature/chinese-origins.tsv') == header['dependency_observations']['data/nomenclature/chinese-origins.tsv']['sha256']
    print(json.dumps({'validated_groups': len(entries), 'validated_cells': len(cells),
                      'validated_input_rows': len(rows), 'exact_old_and_selector_matches': True,
                      'locked_inputs_unchanged': True,
                      'corrected_edits_sha256': sha(JOB / 'corrected-edits.json'),
                      'live_pipeline_sha256_now': sha(ROOT / 'scripts/novel_pipeline.py'),
                      'current_target_exists_now': (ROOT / CURRENT_TARGET).exists()}, ensure_ascii=False, indent=2))
else:
    raise ValueError(mode)
