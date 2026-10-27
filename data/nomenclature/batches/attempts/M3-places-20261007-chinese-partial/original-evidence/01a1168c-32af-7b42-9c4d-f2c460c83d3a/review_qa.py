"""Bounded read-only input QA; writes only this job's C evidence artifacts.

This does not transform source/TSV payloads or replace novel_pipeline validation.
Run with `python -B -X utf8 review_qa.py`; freeze only after literary review.
`freeze` locks existing bytes, `verify` only reads. Frozen jobs cannot rebuild.
"""
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
PJOB = ROOT / 'build/cli-construction/m3-places-minimum-chinese-20261007-cs/job-01'
P_ID = '01a1166a-6e57-7820-8507-bdc61b6a6040'
C_ID = '01a1168c-32af-7b42-9c4d-f2c460c83d3a'
P_LOCK = '8C153EE58C15A107FBF4EA749C124B74CE120C697AC3845C050E7BF7BCBF5284'
HOST_NAMES = {'prompt.txt', 'request.json', 'request.json.tmp', 'stdout.jsonl', 'stderr.log', 'result.md'}
RANGES = {
    'SU-000485': [(74, 80)], 'SU-000490': [(1, 8), (27, 48)],
    'SU-000491': [(1, 18)], 'SU-000500': [(1, 12)],
    'SU-000931': [(17, 24)], 'SU-001024': [(1, 6)],
    'SU-001026': [(13, 22)], 'SU-001498': [(55, 62)],
    'SU-001537': [(12, 22)], 'SU-001578': [(50, 56)],
    'SU-001603': [(66, 71)], 'SU-001604': [(1, 5)],
    'SU-001607': [(17, 29)],
}


def utc():
    return datetime.now(timezone.utc).isoformat(timespec='seconds').replace('+00:00', 'Z')


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8-sig'))


def record(p):
    p = Path(p).resolve()
    b = p.read_bytes()
    return {'path': str(p), 'sha256': sha(b), 'bytes': len(b)}


def put(name, value, jsonl=False):
    target = JOB / name
    assert target.parent == JOB and name not in HOST_NAMES
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen; no rewrite allowed'
    text = (''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in value) if jsonl
            else json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    target.write_text(text, encoding='utf-8', newline='\n')


def event(p):
    with Path(p).open(encoding='utf-8-sig') as f:
        obj = json.loads(f.readline())
    assert obj['type'] == 'thread.started'
    return obj


def verify_records(records):
    for old in records:
        now = record(old['path'])
        assert now['sha256'] == old['sha256'] and now['bytes'] == old['bytes'], old['path']


mode = sys.argv[1] if len(sys.argv) > 1 else 'build'
assert mode in {'build', 'freeze', 'verify'}
if mode == 'verify':
    handoff = read(JOB / 'handoff-locks.json')
    verify_records(handoff['outputs'])
    verify_records(read(JOB / 'input-locks.json')['locked_inputs'])
    print(json.dumps({'frozen_output_count': len(handoff['outputs']), 'all_exact': True,
                      'handoff_sha256': record(JOB / 'handoff-locks.json')['sha256']}))
    raise SystemExit

assert not (JOB / 'handoff-locks.json').exists(), 'Frozen; no rewrite allowed'
if mode == 'freeze':
    inp = read(JOB / 'input-locks.json')
    verify_records(inp['locked_inputs'])
    outnames = ['counter-review.md', 'field-dispositions.json', 'reading-scope.json',
                'source-read-evidence.jsonl', 'qa.json', 'input-locks.json', 'handoff.md', 'review_qa.py']
    handoff = {
        'artifact': 'M3 places minimum Chinese independent counter-review handoff',
        'counter_reviewer_task_id': C_ID, 'role': 'counter-reviewer',
        'status': 'completed-frozen', 'recommendation': 'local-rework-recommended',
        'frozen_at_utc': utc(),
        'identity_source': {'path': str(JOB / 'stdout.jsonl'), 'event': event(JOB / 'stdout.jsonl'),
                            'host_log_not_whole_file_locked': True},
        'producer_task_id': P_ID, 'producer_handoff': record(PJOB / 'handoff-locks.json'),
        'producer_payload': record(PJOB / 'field-successors.json'),
        'producer_reasoning': record(PJOB / 'producer.md'),
        'scope': {'field_count': 8, 'supported_exact_fields': [f'successor-{n:02}' for n in (1, 2, 3, 4, 6, 7, 8)],
                  'rework_exact_fields': ['successor-05'], 'english_design': False,
                  'positive_external_conclusions_added': 0, 'CR_1518_source_interface_included': False},
        'base_versions': inp['base_versions'],
        'inputs_manifest': record(JOB / 'input-locks.json'),
        'outputs': [record(JOB / name) for name in outnames],
        'host_metadata_exception': inp['host_metadata_observations'],
        'authority': {'A_signed': False, 'accepted': False, 'M3_passed': False,
                      'formal_tables_written': False, 'receipts_written': False,
                      'future_bytes_reviewed': False},
        'freeze_rule': 'Only existing C outputs listed here are frozen. This manifest does not self-hash. '
                       'Host files remain host-managed. Seven supports are C recommendations; successor-05 '
                       'requires a new locked P/C chain and suitable A as dispatched by the main task.'
    }
    assert handoff['identity_source']['event']['thread_id'] == C_ID
    put('handoff-locks.json', handoff)
    print(json.dumps({'handoff_sha256': record(JOB / 'handoff-locks.json')['sha256'], 'frozen': True}))
    raise SystemExit

p_event = event(PJOB / 'stdout.jsonl')
c_event = event(JOB / 'stdout.jsonl')
assert p_event['thread_id'] == P_ID and c_event['thread_id'] == C_ID and P_ID != C_ID
assert record(PJOB / 'handoff-locks.json')['sha256'] == P_LOCK
lock = read(PJOB / 'handoff-locks.json')
payload = read(PJOB / 'field-successors.json')
scope_p = read(PJOB / 'reading-scope.json')
assert lock['producer_task_id'] == payload['producer_task_id'] == P_ID
assert read(JOB / 'request.json')['requested_model'] == 'gpt-6-astra'
assert read(JOB / 'request.json')['requested_effort'] == 'xhigh'

input_checks, output_checks, host_observations = [], [], []
locked = {}
for group, checks in [('inputs', input_checks), ('outputs', output_checks)]:
    for old in lock[group]:
        current = record(old['path'])
        ok = current['sha256'] == old['sha256'] and current['bytes'] == old['bytes']
        checks.append({'path': old['path'], 'expected_sha256': old['sha256'],
                       'observed_sha256': current['sha256'], 'expected_bytes': old['bytes'],
                       'observed_bytes': current['bytes'], 'exact_match': ok})
        if Path(old['path']).name in HOST_NAMES:
            obs = {**checks[-1], 'locked_as_semantic_input': False, 'identity_source': False}
            if Path(old['path']).name == 'request.json':
                request = read(old['path'])
                obs.update(current_status=request['status'], finished_at=request.get('finished_at'),
                           interpretation='Host completion metadata observed; old bytes unavailable for a full diff. '
                                          'Mismatch retained as observation, not silently repaired or identity evidence.')
            host_observations.append(obs)
            if not ok:
                assert Path(old['path']).name == 'request.json'
        else:
            assert ok, old['path']
            locked[current['path']] = current
for p in [PJOB / 'handoff-locks.json', ROOT / 'data/governance/schema.md']:
    rec = record(p)
    locked[rec['path']] = rec

base = payload['base_versions']
assert record(ROOT / 'build/zh-critical.txt')['sha256'] == base['critical_sha256']
assert record(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')['sha256'] == base['m2_snapshot_sha256']
snap = read(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
assert snap['chinese_projection_sha256'] == base['captured_chinese_projection_sha256']
assert snap['source_critical_sha256'] == base['critical_sha256']

fields = payload['field_successors']
assert len(fields) == 8
table_cache = {}
field_checks = []
reasons = [
    '保原句与战老鬼称名，撤回未获证的隔两界／封界夹层拓扑。',
    '保留本锚漆黑虚无、血光与青年；不把之中改成之间。',
    '只收束关系附注，保留整体／边界层分层及历史链状态。',
    '叙述回指支持alias-surface，同指不自动确定完整拓扑。',
    'R1：P0005明述有尸骸、有法宝；候选将这些物类也降成可能。应区别明述物类与开放列举。',
    '命名组不证明五方／轨道次序；ZHOR-005808须以P0045—P0047补证其非首锚内容。',
    '835星域与909大陆／九级国分层；只对所述星域用法维持parent。',
    '1206星域与1228七彩界不同层级；星域限定沿现行小说义，P0018是炎雷子报告。',
]
dispositions = []
p_text = (PJOB / 'producer.md').read_text(encoding='utf-8-sig')
for i, f in enumerate(fields):
    path = f['path']
    if path not in table_cache:
        with Path(path).open(encoding='utf-8-sig', newline='') as stream:
            table_cache[path] = list(csv.DictReader(stream, delimiter='\t'))
    matches = [(idx + 2, row) for idx, row in enumerate(table_cache[path])
               if all(row[k] == v for k, v in f['row_key'].items())]
    assert len(matches) == 1
    line, row = matches[0]
    assert line == f['row_line_1based']
    assert row[f['field']] == f['old']
    assert sha(f['old'].encode()) == f['old_value_sha256_utf8']
    assert record(path)['sha256'] == f['whole_file_sha256']
    assert f['field'] in {'notes', 'claim_text'}
    assert f['old'] in p_text and f['new'] in p_text
    field_checks.append({'change_key': f['change_key'], 'unique_row': True,
                         'old_value_exact': True, 'line_1based': line,
                         'producer_md_matches_payload': True})
    dispositions.append({
        'change_key': f['change_key'], 'table_path': f['table_path_repo_relative'],
        'row_key': f['row_key'], 'field': f['field'],
        'old_value_sha256_utf8': f['old_value_sha256_utf8'],
        'reviewed_new_value_sha256_utf8': sha(f['new'].encode()),
        'disposition': '返修现字' if i == 4 else '支持现字',
        'reason': reasons[i], 'review_reference': 'counter-review.md',
        'producer_evidence_ids': f['evidence_ids'],
        'review_is_for_exact_P_payload_only': True, 'future_revised_bytes_supported': False,
    })
assert len({(f['path'], tuple(f['row_key'].items()), f['field']) for f in fields}) == 8

selected = []
with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as stream:
    for line in stream:
        r = json.loads(line)
        if any(lo <= r['ordinal'] <= hi for lo, hi in RANGES.get(r['source_unit_id'], [])):
            assert sha(r['zh_critical'].encode()) == r['critical_sha256']
            selected.append({k: r[k] for k in ['paragraph_id', 'source_unit_id', 'ordinal',
                                              'source_line', 'zh_critical', 'critical_sha256', 'patch_ids']})
expected_count = sum(hi - lo + 1 for spans in RANGES.values() for lo, hi in spans)
assert len(selected) == expected_count
by_id = {r['paragraph_id']: r for r in selected}
critical = (ROOT / 'build/zh-critical.txt').read_text(encoding='utf-8-sig')
assert all(r['zh_critical'] in critical and not r['patch_ids'] for r in selected)
for p in scope_p['source_anchor_checks']:
    assert by_id[p['paragraph_id']]['critical_sha256'] == p['critical_sha256']
assert all(eid in by_id for f in fields for eid in f['evidence_ids'])
with (ROOT / 'build/manifests/source-units.jsonl').open(encoding='utf-8') as stream:
    heading = next(json.loads(line) for line in stream if json.loads(line)['source_unit_id'] == 'SU-000500')
assert heading['heading_critical'] == '第515章 东海为何'
assert '有尸骸，有法宝' in by_id['SU-000500-P0005']['zh_critical']
assert '地处天运星外东部' in by_id['SU-000500-P0011']['zh_critical']

def table(fn):
    with (ROOT / 'data/nomenclature' / fn).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))

forms = {r['form_id']: r for r in table('forms.tsv') if r['form_id'] in {'FORM-000241', 'FORM-000473', 'FORM-000474'}}
assert [forms[k]['item_id'] for k in ('FORM-000241', 'FORM-000473', 'FORM-000474')] == ['NOM-001980', 'NOM-000835', 'NOM-001206']
assert forms['FORM-000241']['relation_type'] == 'alias-surface'
assert forms['FORM-000473']['relation_type'] == forms['FORM-000474']['relation_type'] == 'abbreviation'
target_claims = {'ZHOR-005808', 'ZHOR-006049', 'ZHOR-006578', 'ZHOR-006755',
                 'ZHOR-005452', 'ZHOR-003499', 'ZHOR-003780'}
claims = [r for r in table('chinese-origins.tsv') if r['claim_id'] in target_claims]
assert len(claims) == 7 and all(r['status'] == 'supported' for r in claims)
assert all(r['accessed_at'] == ('2026-08-10' if r['claim_id'] == 'ZHOR-005452' else '2026-08-28') for r in claims)
claim_meta = [{k: r[k] for k in ['claim_id', 'item_id', 'source_id', 'locator', 'accessed_at',
                                'evidence_receipt_id', 'status']} for r in claims]

now = utc()
put('input-locks.json', {
    'counter_reviewer_task_id': C_ID, 'captured_at_utc': now, 'base_versions': base,
    'direct_P_handoff_sha256': P_LOCK, 'locked_inputs': list(locked.values()),
    'host_metadata_observations': host_observations,
    'identity_events': {'P': p_event, 'C': c_event},
    'limitations': 'Whole-file hashes bind bytes; they are not declarations of whole-file reading. '
                  'Host request mismatch is recorded, not repaired. F0CA is snapshot-bound, not globally recomputed.'
})
put('field-dispositions.json', {
    'counter_reviewer_task_id': C_ID, 'producer_task_id': P_ID, 'role': 'counter-reviewer',
    'status': 'completed', 'recommendation': 'local-rework-recommended',
    'producer_handoff_sha256': P_LOCK, 'producer_payload': record(PJOB / 'field-successors.json'),
    'fields': dispositions, 'counts': {'supported_exact': 7, 'rework_exact': 1},
    'claimed_A_or_acceptance': False,
})
put('source-read-evidence.jsonl', selected, jsonl=True)
put('reading-scope.json', {
    'counter_reviewer_task_id': C_ID, 'read_at_utc': now,
    'fully_read': ['AGENTS.md', 'data/governance/schema.md',
                  'data/editorial/m2-chinese-nomenclature-snapshot.json',
                  str(PJOB / 'producer.md'), str(PJOB / 'field-successors.json'),
                  str(PJOB / 'reading-scope.json'), str(PJOB / 'handoff-locks.json'), str(PJOB / 'qa.json'),
                  'data/nomenclature/batches/attempts/M3-places-20261007-local-issues/adjudication.md'],
    'host_current_entry': 'Read user-provided current excerpt; continuation page and history not reread.',
    'partial_reads': {
        'items.tsv': ['NOM-000544', 'NOM-000835', 'NOM-000909', 'NOM-001206', 'NOM-001228', 'NOM-001248', 'NOM-001738', 'NOM-001980'],
        'forms.tsv': list(forms),
        'chinese-origins.tsv': '5808/6049/6578; all current and superseded rows for 835/909/1206/1228 only',
        'dossiers.tsv': 'DOS-007135/007762/008004; current and historical index rows for 835/909/1206/1228 only',
        'M2 producer JSON': {'0028': 'NOM-000544', '0087': 'NOM-001738', '0099': 'NOM-001980', '0042': 'NOM-000835', '0061': 'NOM-001206'},
        'cc/job-06/counter-review.md': 'Term-targeted relevant paragraphs and scope statements returned by rg; not full review.',
        'scripts/novel_pipeline.py': 'rg projection/snapshot symbol locations only; no import, execution or modification.',
        'host logs': 'First thread.started event in own/P stdout only.',
        'host request files': 'Read invocation/model metadata and P completion-state mismatch; no identity substitution.',
        'paragraphs.jsonl': 'Selected ranges below plus first row for schema only.',
    },
    'source_ranges': RANGES, 'source_paragraph_count': len(selected),
    'producer_anchor_count_rechecked': len(scope_p['source_anchor_checks']),
    'heading_read': {k: heading[k] for k in ['source_unit_id', 'heading_critical', 'critical_sha256']},
    'source_evidence_artifact': 'source-read-evidence.jsonl',
    'source_limits': 'Generated critical text only, no source edits. Text includes reported speech and narration; '
                     'voice and uncertainty are adjudged in counter-review.md, not by hashes.',
    'inherited_without_full_reread': ['Uncontested W/AY/BS scope and existing P/C/A states for remaining 369 places/55 forms.',
                                    'Historical M2 review/adjudication chains and external research; no new endorsement.'],
    'not_done': ['No 369-item or whole-book rereview', 'No TP/N0 reopening', 'No CR1518 source-interface review',
                 'No English design or translation', 'No positive external evidence added',
                 'No global projection recomputation or formal installation'],
})
put('qa.json', {
    'counter_reviewer_task_id': C_ID, 'created_at_utc': now,
    'result': 'bounded semantic-input checks pass; one host metadata lock mismatch recorded',
    'producer_handoff_exact': True, 'producer_output_checks': output_checks,
    'producer_input_checks': input_checks,
    'input_lock_matches': sum(c['exact_match'] for c in input_checks), 'input_lock_total': len(input_checks),
    'host_metadata_observations': host_observations,
    'identity_check': {'P': p_event, 'C': c_event, 'distinct': True, 'inherited_owner_used': False},
    'base_versions': base, 'projection_check_method': 'D82B snapshot field equality only; no whole-project recomputation',
    'field_checks': field_checks,
    'source_checks': {'C_selected_paragraphs': len(selected), 'P_declared_anchors': len(scope_p['source_anchor_checks']),
                      'all_hashes_match': True, 'all_found_in_B571_critical': True, 'all_have_no_patch_ids': True},
    'form_rows_checked': forms, 'claim_metadata_checked': claim_meta,
    'literary_result_separate': 'seven exact field supports, one rework recommendation; see counter-review.md',
    'validation_limit': 'No source/table transformation, broad tests, receipt creation, acceptance or future payload validation.',
})
verify_records(list(locked.values()))
print(json.dumps({'C_paragraphs_read': len(selected), 'P_anchors_rechecked': len(scope_p['source_anchor_checks']),
                  'fields': len(fields), 'input_matches': sum(c['exact_match'] for c in input_checks),
                  'input_total': len(input_checks), 'P_outputs_exact': len(output_checks), 'written_under': str(JOB)}))
