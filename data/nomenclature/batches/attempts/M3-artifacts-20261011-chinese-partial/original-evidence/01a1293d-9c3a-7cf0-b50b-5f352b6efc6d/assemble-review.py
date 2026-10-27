"""Assemble this reviewer's already-written judgments and displayed source windows.

This is not literary adjudication or a novel transformation. All writes stay in
the current job. Existing handoff-locks.json makes every mutation fail closed.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
PJOB = ROOT / 'build/cli-construction/m3-artifacts-five-resume-20261011-de/job-01'
PID = '01a1292c-3160-71b0-aa54-6d487ba1ae29'
CID = '01a1293d-9c3a-7cf0-b50b-5f352b6efc6d'
PHASH = '25F796A87C1AA4B7878C3186F7E34871C4E46615A2B795CC9751BBC1E22A0331'

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def write(name, data):
    assert Path(name).name == name
    (JOB / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def lock(path, relative_to=ROOT):
    return {'path': path.relative_to(relative_to).as_posix(), 'sha256': sha(path), 'bytes': path.stat().st_size}

def event(job):
    with (job / 'stdout.jsonl').open(encoding='utf-8-sig') as f:
        e = json.loads(f.readline())
    assert e['type'] == 'thread.started'
    return e

def anchors(su, start, end):
    return [f'SU-{su:06d}-P{n:04d}' for n in range(start, end + 1)]

assert not (JOB / 'handoff-locks.json').exists(), 'Frozen handoff exists; stop.'
assert event(JOB)['thread_id'] == CID
assert event(PJOB)['thread_id'] == PID
assert sha(PJOB / 'handoff-locks.json') == PHASH
p = read(PJOB / 'proposed-local-repair.json')
ph = read(PJOB / 'handoff-locks.json')
ps = read(PJOB / 'source-read-scope.json')

if '--freeze' in sys.argv:
    subprocess.run([sys.executable, '-X', 'utf8', str(JOB / 'bounded-review-qa.py')], check=True)
    qa = read(JOB / 'qa-bounded.json')
    assert qa['passed'] is True
    names = ['review.md', 'delta-dispositions.json', 'source-read-scope.json', 'qa-bounded.md', 'qa-bounded.json', 'bounded-review-qa.py', 'assemble-review.py', 'handoff.md']
    assert all((JOB / n).stat().st_size > 0 for n in names)
    inputs = list(ph['input_locks'])
    inputs += [lock(PJOB / 'handoff-locks.json')]
    inputs += [lock(PJOB / x['path']) for x in ph['outputs']]
    inputs += [lock(ROOT / 'data/governance/schema.md')]
    for x in inputs:
        path = ROOT / x['path']
        assert sha(path) == x['sha256'] and path.stat().st_size == x['bytes'], x['path']
    handoff = {
        'schema_version': 1,
        'artifact_type': 'local-construction-independent-counter-review-handoff-locks',
        'status': 'frozen-complete-counter-review-not-adjudicated-not-accepted',
        'frozen_at_utc': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'task_id': CID,
        'role': 'counter-reviewer',
        'requested_model': 'gpt-6-astra',
        'requested_effort': 'xhigh',
        'identity_evidence': {'path': 'stdout.jsonl', 'line': 1, 'event': event(JOB), 'host_managed_read_only': True, 'whole_log_frozen': False},
        'producer_identity_evidence': {'path': (PJOB / 'stdout.jsonl').relative_to(ROOT).as_posix(), 'line': 1, 'event': event(PJOB)},
        'responsibility_chain': {'producer_task_id': PID, 'counter_reviewer_task_id': CID, 'adjudicator_task_id': None, 'counter_review_status': 'completed', 'adjudication_status': 'not-produced-by-this-task', 'formal_acceptance': 'not-claimed'},
        'reviewed_producer_handoff': lock(PJOB / 'handoff-locks.json'),
        'input_locks': inputs,
        'fixed_chinese_projection_sha256': p['fixed_chinese_projection_sha256'],
        'projection_check': 'D82B binding checked; no projection recomputation, installation or acceptance.',
        'review_scope': {'item_note_changes': 5, 'claim_successor_proposals': 2, 'other_CJ_notes_reviewed_for_adoption': 0, 'other_CJ_attachments_reviewed_for_adoption': 0, 'all_artifacts_rereviewed': False},
        'recommendations': {'notes_recommend_current_bytes': ['NOM-000170', 'NOM-000294', 'NOM-002719', 'NOM-000373'], 'notes_recommend_local_rework': ['NOM-001663'], 'successors_recommend_bounded_current_bytes': [x['proposal_key'] for x in p['claim_successor_proposals']], 'finding': 'C-F01: 608P50-52 assigns the brush pursuit to Xu Liguo with the black blade, while Wang Lin pursues the old man. Clarify the nearby 610P31-35 reference in the same local rework.', 'new_formal_ids_assigned': [], 'formal_acceptance': 'not-claimed'},
        'source_read_scope': {'path': 'source-read-scope.json', 'groups': 24, 'unique_paragraphs': 258, 'P_scope_paragraphs_independently_displayed_and_read': 237, 'additional_unique_paragraphs': 21, '369_continuous_P1_P68': True, 'full_book_read': False, 'navigation_hits_counted_as_full_read': False},
        'bounded_qa': {'path': 'qa-bounded.json', 'script': 'bounded-review-qa.py', 'passed': True, 'project_gate_run': False, 'literary_acceptance_inferred': False},
        'write_boundary': {'only_current_job_written': True, 'source_written': False, 'formal_tables_written': False, 'receipts_written': False, 'upstream_frozen_outputs_written': False, 'host_managed_files_written': False, 'spawned_helpers': 0, 'external_visits': 0, 'english_work': False},
        'outputs': [lock(JOB / n, JOB) for n in names],
        'freeze_policy': 'All listed outputs are frozen. Stop after this manifest. No future P bytes or A/accepted status is signed.',
        'self_locking': 'This manifest excludes its own digest; the caller receives its SHA-256.'
    }
    write('handoff-locks.json', handoff)
    print(json.dumps({'frozen': True, 'handoff': lock(JOB / 'handoff-locks.json', JOB), 'counter_reviewer_task_id': CID}, ensure_ascii=False, indent=2))
    raise SystemExit(0)

judgments = {
    'NOM-000170': ('recommend-current-bytes', '三枚及众人魂丝、王林加入/夺回、两枚捏碎后的多人受制均有连续文据。新稿不推每枚一人，也不推一枚包揽所有。', anchors(86, 30, 52) + anchors(87, 1, 20)),
    'NOM-000294': ('recommend-current-bytes', '999最低档与999999大成档明示；369P1–68为一条特殊魂幡法求取链，保P16竞争字面。373/404局部同指不抵消374两幡并持的总类边界。', anchors(167, 46, 46) + anchors(189, 93, 98) + anchors(369, 1, 68) + anchors(373, 47, 55) + anchors(374, 38, 39) + anchors(404, 1, 5)),
    'NOM-001663': ('recommend-local-rework', '黄玉、天魔音条件、星辰化符文后以笔点化、FORM124局部同物、青霜父亲自述/王林推断及李倩梅未告知均成立。但新notes把王林及许立国并列为追笔者；608P50–52实为许立国随黑刀追笔、王林追老者。只修动作归属，并同次明确610P31–35的章号；不重做其余正确部分。', anchors(608, 8, 16) + anchors(608, 31, 35) + anchors(608, 47, 55) + anchors(610, 1, 6) + anchors(610, 14, 36) + anchors(610, 56, 56) + anchors(611, 1, 1) + anchors(611, 11, 12) + anchors(1164, 38, 49) + anchors(1249, 27, 33)),
    'NOM-002719': ('recommend-current-bytes', '1291点名玄炳、应答及授命连续；1305蓝梦五器是自述劝诱，不是已经赠王林，两组实体不合并。履约为受命计划，不作已完成事件。', anchors(1291, 14, 25) + anchors(1305, 1, 11)),
    'NOM-000373': ('recommend-current-bytes', '木机关、凶兽/修士身体可成傀儡，不要求人形；保杜青据说、逐件意识和来源差异。52的药物作用限该声源/情境；人傀1833独立且晚揭不前移。', anchors(52, 18, 24) + anchors(729, 19, 24) + anchors(1792, 35, 42) + anchors(86, 44, 48) + anchors(99, 30, 34))
}
note_dispositions = []
for x in p['item_note_changes']:
    recommendation, reason, basis = judgments[x['item_id']]
    note_dispositions.append({'item_id': x['item_id'], 'recommendation': recommendation, 'reviewed_payload': x, 'reason': reason, 'independent_basis': basis, 'preapproves_future_bytes': False})
claim_dispositions = []
for x in p['claim_successor_proposals']:
    is_dao = x['supersedes_claim_id'] == 'ZHOR-004649'
    claim_dispositions.append({'proposal_key': x['proposal_key'], 'recommendation': 'recommend-bounded-current-bytes', 'reviewed_payload': x, 'reason': '仅修小说义中的受命人、章次和蓝梦劝诱，旧日期/receipt/意义历史保留。' if is_dao else '外源字段完全继承，只有本书适用说明解除人形战力排他；凶兽等形制由本地原文承担，不扩大辞书证据。旧2026-10-04日期与空receipt保留。', 'independent_basis': anchors(1291, 14, 25) + anchors(1305, 1, 11) if is_dao else anchors(52, 18, 24) + anchors(729, 19, 24) + anchors(1792, 35, 42), 'formal_id_assigned': False, 'preapproves_future_bytes': False})
write('delta-dispositions.json', {
    'schema_version': 1,
    'artifact_type': 'bounded-independent-counter-review-dispositions',
    'counter_reviewer_task_id': CID,
    'producer_task_id': PID,
    'reviewed_producer_handoff': lock(PJOB / 'handoff-locks.json'),
    'reviewed_payload_sha256': sha(PJOB / 'proposed-local-repair.json'),
    'status': 'counter-review-completed-not-adjudicated-not-accepted',
    'item_note_dispositions': note_dispositions,
    'claim_successor_dispositions': claim_dispositions,
    'findings': [{'finding_id': 'C-F01', 'item_id': 'NOM-001663', 'field': 'new_value', 'reviewed_quote': 'P0047–0055写他扔出同一支笔、王林及许立国追笔', 'recommendation': 'local-rework', 'reason': '608P50–51许立国随黑刀追笔，P52王林追老者。混记执行者会误写该段行动和物件回指。', 'basis': anchors(608, 47, 55) + anchors(610, 5, 6), 'same_rework_reference_clarification': '在608P12自称后，未限定章号的P31–35应显式归于610，而非608。', 'preapproves_future_bytes': False}],
    'direct_carrier_dispositions': [
        {'carrier': 'FORM-000124', 'recommendation': 'retain-current-row', 'reason': 'other局部竞争称面；不是全局别名。same-referent只为P解释用语，不是新正式枚举。'},
        {'carrier': 'ZHOR-005733', 'recommendation': 'retain-history-reject-inverted-current-application', 'reason': '原行和2026-08-28/RCP-20260828-0658保留；施受解释直接归611P1，不再用旧行背书符文造笔；随1663最终notes的后继链处理，未宣称已安装。不强造第三条claim successor。'},
        {'carrier': 'NOM-001833', 'recommendation': 'retain-separate-current-item', 'reason': '86密谈与99后揭边界保留，不并入373或向前披露。'}
    ],
    'other_CJ_eight_notes_and_seven_attachments': 'outside-current-adoption-review',
    'adjudicator_task_id': None,
    'formal_acceptance': 'not-claimed',
    'milestone_pass_claimed': False
})

manifest = {}
with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as f:
    for line in f:
        q = json.loads(line)
        manifest[q['paragraph_id']] = q
groups = []
for g in ps['groups']:
    start, end = g['first_paragraph'], g['last_paragraph']
    if g['source_unit_id'] == 'SU-000052':
        start, end = 18, 24
    if g['source_unit_id'] == 'SU-001291':
        start, end = 14, 25
    groups.append({'item_id': g['item_id'], 'source_unit_id': g['source_unit_id'], 'first_paragraph': start, 'last_paragraph': end})
groups += [
    {'item_id': 'NOM-001663', 'source_unit_id': 'SU-000608', 'first_paragraph': 31, 'last_paragraph': 35},
    {'item_id': 'NOM-000373 / NOM-001833', 'source_unit_id': 'SU-000099', 'first_paragraph': 30, 'last_paragraph': 34}
]
for g in groups:
    g['continuous_window'] = True
    g['reading_mode'] = 'displayed-full-paragraphs-and-read-by-this-C'
    g['paragraph_count'] = g['last_paragraph'] - g['first_paragraph'] + 1
    g['anchors'] = []
    for n in range(g['first_paragraph'], g['last_paragraph'] + 1):
        q = manifest[f"{g['source_unit_id']}-P{n:04d}"]
        g['anchors'].append({k: q[k] for k in ['paragraph_id', 'critical_sha256', 'zh_critical']})
unique = {a['paragraph_id'] for g in groups for a in g['anchors']}
assert len(groups) == 24 and len(unique) == 258
write('source-read-scope.json', {
    'schema_version': 1,
    'artifact_type': 'bounded-independent-counter-review-actual-read-scope',
    'counter_reviewer_task_id': CID,
    'local_source_read_date': '2026-10-11',
    'critical_text': ps['critical_text'],
    'paragraph_manifest': ps['paragraph_manifest'],
    'P_read_scope_file': lock(PJOB / 'source-read-scope.json'),
    'unique_paragraph_count': len(unique),
    'P_scope_independently_displayed_and_read': 237,
    'additional_unique_paragraphs': 21,
    'full_book_read': False,
    'full_chapters_read': ['SU-000369-P0001–SU-000369-P0068'],
    'groups': groups,
    'non_source_reading': {
        'P': '全部文学载荷、producer、scope范围/继承说明、QA及交接。scope全部anchors/hashes逐项机器核对；实际原文237段另已完整显示阅读。',
        'root_A': 'M3-artifacts-20261007-chinese-local-issues/adjudication.md全文。',
        'CJ': 'producer.md全文；payload中170/294/1663/2719的完整old/new/basis/reasons及373/1833/FORM124等不改说明；handoff结构与直接锁。未审其余8 notes/7附件实际载荷。',
        'CV': 'review.md全文及handoff结构。五问题为直接依赖，其他范围仅知悉旧C意见、不重审。',
        'formal_rows': '五条精确旧notes、1833 notes、FORM124全行、4649/5733/16758全行。',
        'governance': 'AGENTS.md和receipt contract全文；宿主摘入当前入口；未重开入口页或历史。',
        'identity_logs': '本job及受审P的首条thread.started；旧DC仅整文件核锁、未作完整P或阅读继承。'
    },
    'inheritance_limits': '旧研究/外源资格/日期/审裁沿锁定直接依赖，不重做全包。CV的673段、CJ其余载荷、旧DC已显示材料不计为本C阅读。',
    'external_visits': [],
    'english_work': False,
    'source_generation_or_patch': None
})
print(json.dumps({'assembled': ['delta-dispositions.json', 'source-read-scope.json'], 'groups': len(groups), 'unique_paragraphs': len(unique), 'notes_recommend_current': 4, 'notes_local_rework': 1, 'successors_recommend_bounded': 2}, ensure_ascii=False, indent=2))
