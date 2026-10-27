"""Limited read-only Chinese C QA; --prepare/--freeze write only this job.

No repair assembly, source transformation, receipt issuance or literary verdict.
After freezing every mode is read-only, except --prepare/--freeze are refused.
"""
import copy
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
assert JOB == ROOT / 'build/cli-construction/m3-three-local-and-artifacts-counters-20261007-br/job-01'
P = ROOT / 'build/cli-construction/m3-four-local-closures-20261007-bq/job-02'
EXPECTED_P = '01a115aa-f8fc-7da3-b716-e9c1d780667e'
EXPECTED_C = '01a115c1-c27b-7cc0-95d8-f7c431b1d0e8'
EXPECTED_HANDOFF = 'E5378FA377AFF9DE422A7FFA7596F27B235CD682543D2BA0AB0BAF7289751FF9'
FROZEN = JOB / 'handoff-locks.json'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def textsha(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest().upper()

def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def ref(path):
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path)}

def check_ref(record):
    assert sha(ROOT / record['path']) == record['sha256'], record['path']

def table(rel):
    with (ROOT / rel).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def one(rows, field, value):
    matches = [x for x in rows if x[field] == value]
    assert len(matches) == 1, (field, value, len(matches))
    return matches[0]

def identity(job):
    with (job / 'stdout.jsonl').open('rb') as f:
        first = f.readline().rstrip(b'\r\n')
    record = json.loads(first)
    assert record['type'] == 'thread.started'
    return {'source': (job / 'stdout.jsonl').relative_to(ROOT).as_posix(),
            'record': record,
            'first_line_sha256_without_line_ending': hashlib.sha256(first).hexdigest().upper()}

def write_draft(name, value):
    assert not FROZEN.exists(), 'Already frozen'
    assert name in {'input-manifest.json', 'additional-source-evidence.json', 'limited-qa.json'}
    (JOB / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')

assert not (FROZEN.exists() and any(x in sys.argv for x in ['--prepare', '--freeze'])), 'Already frozen'
assert sha(P / 'handoff-locks.json') == EXPECTED_HANDOFF
lock = load(P / 'handoff-locks.json')
manifest = load(P / 'input-manifest.json')
payload = load(P / 'old-new-payload.json')
selected = load(P / 'selected-interpretation.proposal.json')
evidence = load(P / 'source-evidence.json')
pid, cid = identity(P), identity(JOB)
assert pid == lock['identity'] == manifest['identity']
assert pid['record']['thread_id'] == EXPECTED_P == payload['producer_task_id'] == selected['producer_task_id']
assert cid['record']['thread_id'] == EXPECTED_C
assert EXPECTED_C not in {EXPECTED_P, '01a1154b-0673-7170-8715-0d3e1aae2915',
                         '01a1157b-60bf-79d1-879b-1b2c591e74ea', '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'}
assert lock['inputs'] == manifest['inputs']
for record in lock['inputs'] + lock['outputs']:
    check_ref(record)
check_ref(payload['input_manifest'])
check_ref(selected['source_evidence'])
check_ref(payload['selected_interpretation_changes']['successor_proposal'])
assert f"proposal_payload_sha256: {sha(P/'old-new-payload.json')}" in (P/'producer.md').read_text(encoding='utf-8')

tables = {name: table(f'data/nomenclature/{name}.tsv') for name in
          ['items', 'forms', 'chinese-origins', 'name-analysis', 'dossiers']}
item = one(tables['items'], 'item_id', 'NOM-000463')
name = one(tables['name-analysis'], 'name_analysis_id', 'NAME-001033')
assert item == payload['item_changes']['old_row_assertion']
assert name == payload['name_changes']['old_row_assertion']
assert set(payload['item_changes']['fields']) == {'notes'}
assert set(payload['name_changes']['fields']) == {'structure_type', 'surname_zh', 'given_name_zh',
                                                'literal_elements', 'allusion_or_resonance', 'notes'}
for section, row in [('item_changes', item), ('name_changes', name)]:
    for field, delta in payload[section]['fields'].items():
        assert row[field] == delta['old'] and delta['old'] != delta['new']
for field, value in payload['name_changes']['preserve_fields'].items():
    assert name[field] == value
assert name['pinyin_form'] == name['recommended_strategy'] == ''
assert payload['name_changes']['fields']['surname_zh']['new'] + payload['name_changes']['fields']['given_name_zh']['new'] == item['zh_form']
assert all(one(tables['name-analysis'], 'name_analysis_id', i)['status'] == 'superseded'
           for i in ['NAME-000064', 'NAME-000335'])
assert not [x for x in tables['forms'] if x['item_id'] == 'NOM-000463']
assert one(tables['dossiers'], 'dossier_id', 'DOS-007054') == payload['unchanged_direct_attachments']['dossier']
assert one(tables['chinese-origins'], 'claim_id', 'ZHOR-007029') == payload['unchanged_direct_attachments']['origin_claim']

section = payload['selected_interpretation_changes']
old_selected = one(load(ROOT / section['path'])['item_records'], 'item_id', 'NOM-000463')
assert old_selected == section['old_record_assertion'] == selected['replaces_only_interpretation_of']['old_item_record']
assert set(section['fields']) == {'morphology', 'morphology_rationale', 'uncertainty_confidence', 'search_scope'}
assert set(selected['new_fields']) == set(section['fields'])
for field, delta in section['fields'].items():
    assert old_selected[field] == delta['old']
    assert selected['new_fields'][field] == delta['new']
for field, value in selected['inherited_unchanged_fields'].items():
    assert old_selected[field] == value
notes = payload['item_changes']['fields']['notes']['new']
assert notes.startswith('本书义：' + old_selected['novel_sense'] + '；构形：')
assert '；义界：' + old_selected['counterexamples'] + '；不确定性：' in notes
assert payload['name_changes']['fields']['allusion_or_resonance']['new'] == '构形说明：' + selected['new_fields']['morphology_rationale'] + '；局部排除：' + old_selected['counterexamples']

screen = payload['screening_attachment_changes']
old_group = one(load(ROOT / screen['path'])['dispositions'], 'group_id', 'M2-SCREEN-NEG-FIRST-N02')
assert old_group == screen['old_group_assertion']
assert len(old_group['item_ids']) == len(set(old_group['item_ids'])) == 40
assert old_group['input_ids'] == ['item:' + i for i in old_group['item_ids']]
assert old_group['item_ids'].count('NOM-000463') == 1
assert 'in_book_interpretation' not in old_group
assert set(screen['fields']) == {'in_book_interpretation', 'local_anchors', 'evidence'}
assert screen['fields']['in_book_interpretation']['old_exists'] is False
assert screen['fields']['in_book_interpretation']['old'] is None
candidate_group = copy.deepcopy(old_group)
for field, delta in screen['fields'].items():
    if field != 'in_book_interpretation':
        assert delta['old'] == old_group[field]
        assert delta['new'][:len(old_group[field])] == old_group[field]
    candidate_group[field] = delta['new']
for field, value in old_group.items():
    if field not in screen['fields']:
        assert candidate_group[field] == value
for field, value in screen['preserve'].items():
    assert candidate_group[field] == value
assert len(candidate_group['local_anchors']) - len(old_group['local_anchors']) == 8
assert len(candidate_group['evidence']) - len(old_group['evidence']) == 2
assert candidate_group['local_anchors'][len(old_group['local_anchors']):] == payload['source_anchors']
assert candidate_group['in_book_interpretation'].startswith('仅对NOM-000463的当前中文解释作局部替代：')
for record in candidate_group['evidence']:
    check_ref(record)

extra_ids = {f'SU-000352-P{n:04d}' for n in range(15, 23)}
producer_rows = {r['paragraph_id']: r for r in evidence['paragraphs']}
assert len(producer_rows) == evidence['paragraph_count'] == 101
needed = set(producer_rows) | extra_ids
paragraphs = {}
for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig'):
    row = json.loads(line)
    if row['paragraph_id'] in needed:
        paragraphs[row['paragraph_id']] = row
assert set(paragraphs) == needed and len(needed) == 109
critical = (ROOT/'build/zh-critical.txt').read_text(encoding='utf-8-sig')
for key, row in paragraphs.items():
    assert textsha(row['zh_critical']) == row['critical_sha256']
    assert row['zh_critical'] in critical
for key, row in producer_rows.items():
    assert row == {k: paragraphs[key][k] for k in row}
assert '在前锋的胸口' in paragraphs['SU-000450-P0018']['zh_critical']
for record in payload['source_anchors']:
    assert paragraphs[record['anchor']]['critical_sha256'] == record['sha256']
assert selected['direct_anchors'] == [x['anchor'] for x in payload['source_anchors']]
units = {}
for line in (ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8-sig'):
    row = json.loads(line)
    if row['source_unit_id'] in {'SU-000352', 'SU-000450', 'SU-000451'}:
        units[row['source_unit_id']] = row
for row in units.values():
    assert textsha(row['heading_critical']) == row['source_anchor_sha256']
    assert row['heading_critical'] in critical
assert units['SU-000450']['paragraph_count'] == 59
assert units['SU-000451']['ordinal'] == units['SU-000450']['ordinal'] + 1
assert evidence['heading']['sha256'] == units['SU-000352']['source_anchor_sha256']
lines = critical.splitlines()
end_text = paragraphs['SU-000450-P0059']['zh_critical']
start_text = paragraphs['SU-000451-P0001']['zh_critical']
end_index, start_index = lines.index(end_text), lines.index(start_text)
between = lines[end_index+1:start_index]
assert [s for s in between if s.strip()] == [units['SU-000451']['heading_critical']]
additional = {
    'counter_task_id': EXPECTED_C, 'source_id': 'SRC-LOCAL-CRITICAL', 'accessed_at': '2026-10-07',
    'source': ref(ROOT/'build/zh-critical.txt'),
    'paragraph_manifest': ref(ROOT/'build/manifests/paragraphs.jsonl'),
    'unit_manifest': ref(ROOT/'build/manifests/source-units.jsonl'),
    'producer_evidence_rechecked': ref(P/'source-evidence.json'),
    'additional_paragraphs': [{k: paragraphs[i][k] for k in ['paragraph_id','source_unit_id','ordinal','source_line','zh_critical','critical_sha256','patch_ids']}
                              for i in sorted(extra_ids)],
    'headings': [{'anchor': k+'#heading', 'text': row['heading_critical'], 'sha256': row['source_anchor_sha256']}
                 for k, row in sorted(units.items())],
    'cross_unit_boundary': {'from': 'SU-000450-P0059', 'to': 'SU-000451-P0001',
                            'critical_physical_lines_1based': [end_index+1, start_index+1],
                            'intervening_lines': between},
    'limits': '仅补足炎潭男子介绍与跨单元物理接续；段落清单source_line沿基线口径，不冒作critical物理行号。其余101段本C已实际新读，仍引用P锁定证据。'
}
snapshot = load(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')
assert sha(ROOT/'build/zh-critical.txt') == snapshot['source_critical_sha256'] == manifest['version']['critical_sha256']
assert sha(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json') == manifest['version']['m2_snapshot_sha256']
assert snapshot['chinese_projection_sha256'] == manifest['version']['chinese_projection_sha256']
assert snapshot['screening_sha256'] == sha(ROOT/screen['path']) == manifest['version']['screening_sha256']
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline
item_subject = pipeline.nomenclature_item_subject_sha256('NOM-000463', 'M2',
    item_owners={x['item_id']: x for x in tables['items']}, tables=tables)
assert item_subject == manifest['version']['current_m2_item_subject_sha256']
assert item_subject != old_selected['item_subject_sha256']

inputs_by_path = {x['path']: x for x in lock['inputs'] + lock['outputs'] + candidate_group['evidence']}
inputs_by_path[ref(P/'handoff-locks.json')['path']] = ref(P/'handoff-locks.json')
review_manifest = {
    'counter_task_id': EXPECTED_C, 'producer_task_id': EXPECTED_P, 'scope_id': 'NOM-000463',
    'identity': cid, 'producer_identity': pid, 'producer_handoff': ref(P/'handoff-locks.json'),
    'reviewed_semantic_payload': ref(P/'old-new-payload.json'),
    'reviewed_selected_proposal': ref(P/'selected-interpretation.proposal.json'),
    'inputs': list(inputs_by_path.values()), 'version': manifest['version'],
    'read_scope': {
        'full_new_read': ['AGENTS.md', 'data/governance/schema.md',
                          '直接P producer.md、old-new-payload.json、selected-interpretation.proposal.json及锁定源段101段'],
        'source_windows_newly_read': {'SU-000352': [[1,55]], 'SU-000405': [[30,42]],
                                    'SU-000450': [[12,24],[52,59]], 'SU-000451': [[1,12],[32,39]]},
        'heading_read': ['SU-000352#heading','SU-000450#heading','SU-000451#heading'],
        'targeted_new_read': ['旧A R1与身份锁；ay producer乾风/前锋相关段，decisions乾风行及450P18行；bh C R1与use-review相关段',
                              '现行NOM-000463 items，三个NAME中文/生命周期，selected该项，DOS-007054，ZHOR-007029，forms该项空集',
                              'N02组完整旧载荷及本项筛选中文，旧文学ledger该项；morphology-ledger检索未返回该项',
                              'nomenclature schema姓名/生命周期/repair规定；pipeline现行item subject相关实现'],
        'inherited': '其它人物、其余39成员文学意义、旧本书义/义界与外源有界处置依原锁范围继承；不声称本C全量重读或重新接受。',
        'byte_checks_only': '输入清单全文件及N02旧evidence均核字节。完整哈希不等于全文文学复审；代码依赖锁不等于代码审计。',
        'external_visits': [],
        'limits': '只中文局部C；不审英语，不重开全M2，不复审整个199包。检索偶遇其它行不纳入结论。'
    }
}
report = {
    'status': 'passed', 'counter_task_id': EXPECTED_C, 'producer_task_id': EXPECTED_P,
    'producer_handoff_sha256': EXPECTED_HANDOFF,
    'producer_locked_inputs': len(lock['inputs']), 'producer_locked_outputs': len(lock['outputs']),
    'unique_file_refs_checked': len(inputs_by_path),
    'source_paragraphs_checked': 109, 'producer_source_paragraphs': 101, 'additional_paragraphs': 8,
    'direct_name_anchors': 8, 'heading_anchors': 3,
    'n02_members_preserved': 40, 'n02_other_members_preserved': 39,
    'n02_old_evidence_preserved': len(old_group['evidence']), 'n02_added_evidence': 2,
    'n02_old_local_anchors_preserved': len(old_group['local_anchors']), 'n02_added_local_anchors': 8,
    'reviewed_changed_fields': {'items': 1, 'NAME_successor': 6, 'selected': 4, 'N02': 3},
    'current_m2_item_subject_sha256': item_subject,
    'historical_selected_item_subject_sha256': old_selected['item_subject_sha256'],
    'checks': ['首thread.started真实身份且P/C互异', '指定P handoff与38个输入/输出文件字节',
               'items/NAME/selected/N02旧值及DOS/ZHOR实际挂接', '差分字段范围及保留字段',
               '两份selected语义一致及本书义/义界保留', 'N02完整成员、旧锚/证据前缀及无关字段保留',
               '101+8完整源段逐段hash与现行critical文本对应', '450末段与451首段仅隔空行/章题',
               '当前snapshot绑定及标准pipeline现行M2 item subject'],
    'limits': '仅机械QA；文学意见在counter-review.md。F0CA只核快照记录绑定，未重跑全PROJECT投影或正式装配；未生成未来subject、收据、后继ID或英语。'
}

if '--prepare' in sys.argv:
    write_draft('additional-source-evidence.json', additional)
    write_draft('input-manifest.json', review_manifest)
    write_draft('limited-qa.json', report)
elif '--freeze' in sys.argv:
    assert load(JOB/'input-manifest.json') == review_manifest
    assert load(JOB/'additional-source-evidence.json') == additional
    assert load(JOB/'limited-qa.json') == report
    review = (JOB/'counter-review.md').read_text(encoding='utf-8')
    assert EXPECTED_C in review and EXPECTED_P in review and sha(P/'old-new-payload.json') in review
    outputs = ['counter-review.md', 'input-manifest.json', 'additional-source-evidence.json', 'limited-qa.json', 'verify_review.py']
    final_lock = {
        'counter_task_id': EXPECTED_C, 'producer_task_id': EXPECTED_P, 'scope_id': 'NOM-000463',
        'status': '独立中文C已完成并冻结；建议逐字段采用原P；未裁定、未安装、非accepted',
        'identity': cid, 'producer_handoff': ref(P/'handoff-locks.json'),
        'input_manifest': ref(JOB/'input-manifest.json'),
        'reviewed_payload': ref(P/'old-new-payload.json'),
        'reviewed_selected_proposal': ref(P/'selected-interpretation.proposal.json'),
        'outputs': [ref(JOB/n) for n in outputs],
        'formal_receipt_written': False, 'formal_subject_signed': False,
        'frozen_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'self_hash': '外置打印；不循环自锁'
    }
    with FROZEN.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(final_lock, f, ensure_ascii=False, indent=2)
        f.write('\n')
    report['handoff_sha256'] = sha(FROZEN)
elif FROZEN.exists():
    for record in load(FROZEN)['outputs']:
        check_ref(record)
    assert load(JOB/'input-manifest.json') == review_manifest
    assert load(JOB/'additional-source-evidence.json') == additional
    assert load(JOB/'limited-qa.json') == report
    report['frozen_outputs_verified'] = True
print(json.dumps(report, ensure_ascii=False, indent=2))
