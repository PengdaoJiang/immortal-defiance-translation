"""Serialize the C's explicit judgments and provenance; freeze only after review."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-0078-final-bounded-rework-producer-20261006-ai/job-01'
PREV = ROOT / 'build/cli-construction/m3-0078-second-rework-counter-20261006-af/job-01'
C_ID = '01a110c4-d496-7b83-838c-7b7c40733173'
P_ID = '01a110ba-0a73-7672-8614-ef7ffcbc0194'
PREV_ID = '01a110a3-c958-7332-9f76-d4c883b8adae'

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def rel(path):
    return path.relative_to(ROOT).as_posix()

def link(path):
    return {'path': rel(path), 'sha256': sha(path)}

def write(name, data):
    path = JOB / name
    assert path.parent == JOB
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def prepare():
    material = read(JOB / 'review-materials.json')
    paragraphs = {r['paragraph_id']: r for r in material['paragraphs']}
    choices = read(P / 'build/choices.json')
    delta = [json.loads(s) for s in (P / 'build/use-delta.jsonl').read_text(encoding='utf-8').splitlines()]
    manual = {
        3: '支持说明更正。唐言枫放弃与申公虎的私人恩怨；谁理亏未由此判定。原英语不变，沿前C/A支持。',
        25: '支持说明更正。1476-P0031引语在阻者皆杀后闭合，随后是王林动作和头颅爆开的叙述；that及head短语保留，裸名span仍只定位，完整消费依R5。',
        37: '支持新增绑定。向云东引路、王林被骗和生机被夺的回顾中，称号指向行骗者；the在短语内，外侧被动关系保留。',
        38: '支持新增绑定。向家原本的有恃无恐与这位老祖长期闭关同段相连；消费48—52，the只用一次。',
        39: '支持新增绑定。王林引语中直接呼告，用无冠词称号，保省略号和当年之事。',
        40: '支持新增绑定。这是当下棺中场景。那修饰棺材，称号之外的棺内、此刻和来人不可吞去，也不把此处统称回叙。',
        41: '支持新增绑定。返访链内回忆首次来访，保过去首次的时间关系。消费32—37含紧邻称号的那；不吞前面那向云东。',
        42: '支持新增绑定。叙述王林如今回忆当年而判断承诺虚假，保认识时点。消费40—45含那，不再加the或that。',
        43: '支持新增绑定。为何被骗并被夺生机仍为王林自问，不抢先解答原因。消费5—10含那，原称号不扩成本名。',
        46: '支持新增回顾归项及英语。1476自报、杀人、冰封女子及古神气息与1477的揭示构成具体桥接；1757-P0049明确以王林记忆回指。the Xiang Family Ancestor of Donglin消费46—52完整东临向家老祖，48—52仅定位。保王林为记忆者、杀人者和感受气息者，保外侧当年、罗天、杀时和曾感到。P0050疑问及P0051摇头不转成空间等于原星的断言。',
        47: '支持说明更正。Unaffiliated对应不隶属，保一人同位而不添游历；这是木南心中评量。现有英语及32/34/37披露顺序沿前C/A支持。',
    }
    cases = []
    for line, reason in manual.items():
        row = delta[line-1]
        cases.append({'delta_line': line, 'paragraph_id': row['paragraph_id'], 'disposition': 'support-bounded-repair', 'reason_zh': reason, 'P_actual_english': row['english_phrase'], 'locator_span': row['source_span'], 'explicit_consumption_span': row.get('consumption_span'), 'consumption_limit': 'Missing numeric consumption_span here does not make a bare-name locator the full literary phrase; retain established R5 scope.', 'critical_sha256': row['source_critical_sha256'], 'full_paragraph_evidence': {'path': 'review-materials.json', 'paragraph_id': row['paragraph_id']}})
    evidence = {
        'counter_reviewer_task_id': C_ID, 'producer_task_id': P_ID, 'review_date': '2026-10-06', 'batch_id': 'M3-N2N4-0078',
        'recommendation': 'support both bounded repairs; no additional substantive rework; root A and controlled representation remain',
        'formal_subject': None, 'formal_receipt': None, 'formal_acceptance': False,
        'judgment_origin': 'The Chinese reasons in this artifact were authored by this C after reading the locked P and the recorded complete Chinese passages; code only serializes them.',
        'changed_line_reviews': cases,
        'back_reference_evidence': [{'paragraph_id': pid, 'zh_critical': paragraphs[pid]['zh_critical'], 'critical_sha256': paragraphs[pid]['critical_sha256']} for pid in ['SU-001476-P0018', 'SU-001476-P0031', 'SU-001476-P0060', 'SU-001477-P0012', 'SU-001477-P0017', 'SU-001757-P0049', 'SU-001757-P0050', 'SU-001757-P0051']],
        'retained_unresolved': [{'delta_line': i, 'paragraph_id': delta[i-1]['paragraph_id'], 'disposition': 'inherit root A bounded unresolved; no identity-history re-investigation or new English'} for i in range(33,37)],
        'title_count_interpretation': {'newly_bound': 35, 'breakdown': [27,7,1], 'old_title_bindings': 2, 'unresolved': 4, 'total_locked_title_spans': 41, 'personal_name': '1476-P0018 is one separate existing personal-name use, not a 42nd title.', 'limit': 'These are title spans, not unique paragraphs, total net uses or formal acceptance.'},
        'item_recommendations': [{'item_id': r['item_id'], 'english': r['producer_english_choice'], 'disposition': 'support current bounded title repairs; base spelling and six tests inherited' if r['item_id'] == 'NOM-001646' else 'unchanged object; inherit previous C/A actual scope and limits, not newly reviewed in all uses', 'inherited_counter_task_id': PREV_ID} for r in choices['items']],
        'layering': 'e original + o393 + current full62, OR e original + o393 + x62 with the current11 replacements. Never append both. Old title confirmations44/45 consume o369/370 once; explanatory scene records do not add uses.',
        'R5': 'Preserve accepted phrase scope and outer time, condition, negation, comparison and list members; locator-only name spans are not full consumption instructions. Delta47 overrides wandering at o372; delta61 is non-output guidance.',
        'remaining_limits': ['D758 Chinese binding; local Chinese dependencies not installed by this job.', 'No new external conclusion; inherited source access limits and Bender two destinations preserved.', 'Four early title hits remain bounded unresolved per root A.', 'Cross-package names remain candidates; no stable FORM for 上官老魔.', 'No formal subject, receipt, assembly or acceptance.']
    }
    write('review-evidence.json', evidence)
    documents = [ROOT / 'AGENTS.md', ROOT / 'data/nomenclature/batches/attempts/M3-N2N4-0078-20261006-second-rework/adjudication.md', P / 'handoff-locks.json', P / 'producer.md', P / 'build/choices.json', P / 'build/use-delta.jsonl', P / 'build/final-diff.json', P / 'build/reading-scope.json', P / 'build/verification.json', PREV / 'counter-review.md', PREV / 'reading-scope.json', PREV / 'source-scope.json']
    reading = {
        'counter_reviewer_task_id': C_ID, 'review_date': '2026-10-06', 'full_current_documents_read': [link(p) for p in documents],
        'targeted_previous_evidence': {'input': link(PREV / 'review-evidence.json'), 'sections': ['findings: both substantive disputes and the voice note', 'R3_count_interpretation', 'R5_confirmed', 'minor_explanatory_slips_not_new_literary_rework', 'R3_all_41_exact_title_assessments: first entry, SU-001475-P0019'], 'limit': 'Did not reread all 41 title assessments as prose; their key/text/hash preservation was checked mechanically.'},
        'P_records_read': {'choices': 18, 'complete_delta': 62, 'final_diff_replacements': 11},
        'actual_newly_reviewed_body_paragraph_count': len(paragraphs),
        'actual_newly_reviewed_body_paragraphs': [{'paragraph_id': r['paragraph_id'], 'critical_sha256': r['critical_sha256']} for r in material['paragraphs']],
        'reading_breakdown': {'seven_new_bindings': 7, 'P_C_located_1476_1477_1757_back_reference': 33, 'two_old_title_links': 2, 'three_explanatory_correction_contexts': 3, 'one_inherited_R5_example': 1, 'groups_are_disjoint': True, 'P0031_voice_note_already_in_33': True},
        'old_overlay_records_read': {'path': 'build/cli-construction/m3-literary-rework-and-persons-20261006-o/job-01/M3-N2N4-0078-use-adaptation.jsonl', 'one_based_lines': [368,369,370]},
        'incidental_schema_display': {'paragraph_id': 'SU-000001-P0001', 'use': 'Displayed once to inspect paragraph manifest fields; not used as literary evidence or counted in the 46.'},
        'inherited': {'previous_counter_task_id': PREV_ID, 'previous_counter_paragraphs': 188, 'previous_counter_title_spans': 41, 'current_producer_task_id': P_ID, 'current_producer_paragraphs': 64, 'original_1990_body_uses': 'inherited; exact mechanical disputed-anchor search only', 'old_115_exclusions': 'inherit actual bounded review, not exhaustively rechecked', 'eight_headings': 'inherit prior C actual scope; not newly read in this C', 'other_17_item_objects': 'equal to x; full naming-use conclusions inherited', '192_conditional_genitives_and_eleven_rewrites': 'inherit established R5 meaning and boundaries; no new full review'},
        'nonclaims': ['No full novel or full Donglin/person history review.', 'No zero-omission certification.', 'Hash/anchor/coverage checks do not decide literary quality.', 'No new external visits, Chinese changes, subject, receipts or formal acceptance.']
    }
    assert len(paragraphs) == 46 and len(cases) == 11
    write('reading-scope.json', reading)
    old_source = read(PREV / 'source-scope.json')
    sources = {'counter_reviewer_task_id': C_ID, 'review_date': '2026-10-06', 'new_external_accesses': 0, 'new_external_conclusions': 0, 'inherited_input': link(PREV / 'source-scope.json'), 'access_attribution': 'All inherited visits retain their original researcher/counter-reviewer attribution. This C read the locked source-scope only and did not reopen any URL or PDF.', 'source_record_count': len(old_source['inherited_records']), 'unchanged_previous_source_scope': old_source, 'current_review': 'Bender printed p.50 / zero-based PDF49 remains prescribed at both ENPR-001724 and source notes in choices, and at delta62. This verifies instructions in an unassembled P, not installation or renewed PDF access. Eight Extremes is constituent evidence only. No novel English edition, derived glossary or platform catalog used.'}
    write('source-scope.json', sources)
    print('Prepared explicit C judgments, 46-paragraph reading scope and unchanged inherited source boundaries. Not yet frozen.')

def freeze():
    report = read(JOB / 'verification.json')
    inputs = []
    for record in report['direct_lock_checks']:
        path = ROOT / record['path']
        assert sha(path) == record['expected_sha256'], record['path']
        inputs.append({'path': record['path'], 'sha256': record['expected_sha256'], 'dependency_kind': record['group']})
    assert len(inputs) == 30
    with (JOB / 'stdout.jsonl').open(encoding='utf-8-sig') as f:
        event = json.loads(next(f))
    assert event == {'type': 'thread.started', 'thread_id': C_ID}
    names = ['counter-review.md', 'review-evidence.json', 'reading-scope.json', 'source-scope.json', 'verification.json', 'review-materials.json', 'prepare_review.py', 'package_review.py']
    handoff = {'schema_version': 1, 'dossier_type': 'm3-0078-final-bounded-counter-handoff', 'batch_id': 'M3-N2N4-0078', 'stage': 'M3', 'counter_reviewer_task_id': C_ID, 'producer_task_id': P_ID, 'review_date': '2026-10-06', 'path_base': ROOT.as_posix(), 'status': 'frozen independent C; support bounded repairs; pending root A and controlled representation; not accepted or assembled', 'identity_evidence': {'path': rel(JOB / 'stdout.jsonl'), 'first_event': event, 'sha256': None, 'note': 'Mutable host log; identity taken from first event only.'}, 'recommendation': read(JOB / 'review-evidence.json')['recommendation'], 'formal_subject': None, 'formal_receipt': None, 'formal_acceptance': False, 'inputs': inputs, 'outputs': [link(JOB / name) for name in names], 'mechanical_summary': report['summary'], 'literary_scope': {'newly_reviewed_body_paragraphs': 46, 'new_English_phrases_reviewed': 1, 'seven_existing_English_phrases_rebound': 7, 'remaining_early_unresolved_title_hits': 4, 'inherited_188_paragraphs_not_reassigned': PREV_ID, 'no_new_substantive_rework': 'Both root-A disputes repaired; documented outer phrase and disclosure limits retained.'}, 'limits': ['This is not formal package or PROJECT acceptance.', 'Root separately adjudicates the frozen P/C and controls representation and normal QA.', 'Chinese prerequisites and cross-package interfaces retain their existing limits.', 'No further work after freezing; M3 only.']}
    write('handoff-locks.json', handoff)
    print(json.dumps({'handoff_sha256': sha(JOB / 'handoff-locks.json'), 'counter_review_sha256': sha(JOB / 'counter-review.md'), 'inputs': len(inputs), 'outputs': len(names), 'status': handoff['status']}, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen artifacts must not be rewritten'
    if sys.argv[1:] == ['--freeze']:
        freeze()
    elif not sys.argv[1:]:
        prepare()
    else:
        raise SystemExit('usage: package_review.py [--freeze]')
