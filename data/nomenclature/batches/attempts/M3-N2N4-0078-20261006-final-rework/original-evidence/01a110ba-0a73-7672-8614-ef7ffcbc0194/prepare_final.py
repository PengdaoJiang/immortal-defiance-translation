"""Reproduce this job's bounded P artifacts; no repository installation or literary inference."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
B = 'build/cli-construction/'
X = B + 'm3-0078-second-bounded-rework-20261006-x/job-01/'
C = B + 'm3-0078-second-rework-counter-20261006-af/job-01/'
O = B + 'm3-literary-rework-and-persons-20261006-o/job-01/'
E = B + 'm3-0078-complete-producer-20261006-e/job-01/'
A = 'data/nomenclature/batches/attempts/M3-N2N4-0078-20261006-second-rework/adjudication.md'
XC = X + 'M3-N2N4-0078-second-rework-choices.json'
XD = X + 'M3-N2N4-0078-second-rework-use-delta.jsonl'
OVERLAY = O + 'M3-N2N4-0078-use-adaptation.jsonl'
TASK = '01a110ba-0a73-7672-8614-ef7ffcbc0194'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))


def dump(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def lines(path):
    return [json.loads(s) for s in (ROOT / path).read_text(encoding='utf-8-sig').splitlines()]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--freeze', action='store_true')
    args = parser.parse_args()
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen job must not be rewritten.'
    with (JOB / 'stdout.jsonl').open(encoding='utf-8-sig') as stream:
        event = json.loads(stream.readline())
    assert event == {'type': 'thread.started', 'thread_id': TASK}
    expected = {
        X + 'handoff-locks.json': 'B1D7E82B0DDB9CA0FBF23996EEC82CB4E4817881B334BF8A6F4D573A6E541CFC',
        C + 'handoff-locks.json': 'C0CCCF3DF5F475F6B8B95C6790930D34307401035D81C81C2C2776DC96483202',
        A: '2567A7267BB0A1B852493D80CDE1368A1177A8A9228A026F5DF34A1D0B48ADAC',
    }
    ancestor_checks = []
    for directory in (X, C):
        handoff = read(directory + 'handoff-locks.json')
        for record in handoff['inputs'] + handoff['outputs']:
            assert sha(ROOT / record['path']) == record['sha256'], record['path']
            expected[record['path']] = record['sha256']
        ancestor_checks.append({'handoff': directory + 'handoff-locks.json',
                                'inputs_verified': len(handoff['inputs']),
                                'outputs_verified': len(handoff['outputs'])})
    old_handoff = read(O + 'handoff-locks.json')
    for record in old_handoff['inputs'] + old_handoff['outputs']:
        if record['path'].startswith(E):
            expected[record['path']] = record['sha256']
    input_paths = [
        'AGENTS.md', A, X + 'handoff-locks.json',
        X + 'M3-N2N4-0078-second-rework-producer.md', XC, XD,
        C + 'handoff-locks.json', C + 'counter-review.md', C + 'review-evidence.json',
        C + 'reading-scope.json', C + 'source-scope.json',
        O + 'handoff-locks.json', O + 'M3-N2N4-0078-literary-choices.json', OVERLAY,
        E + 'M3-N2N4-0078-row-proposals.json',
        *[E + f'M3-N2N4-0078-usage-adaptation-part-{n:02d}.jsonl' for n in range(1, 5)],
        E + 'M3-N2N4-0078-chapter-title-adaptation.jsonl',
        'build/manifests/paragraphs.jsonl', 'build/zh-critical.txt',
    ]
    inputs = []
    for path in input_paths:
        actual = sha(ROOT / path)
        assert actual == expected[path], path
        inputs.append({'path': path, 'sha256': actual})
    for directory, identity in [(X, '01a1107f-7614-70b2-95b9-6831ceec1e61'),
                                (C, '01a110a3-c958-7332-9f76-d4c883b8adae')]:
        with (ROOT / directory / 'stdout.jsonl').open(encoding='utf-8-sig') as stream:
            first = json.loads(stream.readline())
        assert first['type'] == 'thread.started' and first['thread_id'] == identity

    paragraphs = {r['paragraph_id']: r for r in lines('build/manifests/paragraphs.jsonl')}
    evidence = read(C + 'review-evidence.json')
    embedded_ids = set()
    for row in evidence['R3_all_41_exact_title_assessments']:
        p = paragraphs[row['paragraph_id']]
        assert row['zh_critical'] == p['zh_critical']
        assert row['source_critical_sha256'] == p['critical_sha256']
        embedded_ids.add(row['paragraph_id'])
    extra_ids = {'SU-001476-P0018', 'SU-001476-P0031'}
    for su, lo, hi in [(1476, 56, 62), (1477, 1, 17), (1757, 45, 51)]:
        extra_ids.update(f'SU-{su:06d}-P{p:04d}' for p in range(lo, hi + 1))
    read_ids = embedded_ids | extra_ids
    assert (len(embedded_ids), len(extra_ids), len(embedded_ids & extra_ids), len(read_ids)) == (38, 33, 7, 64)
    for row in read(C + 'reading-scope.json')['all_actual_read_paragraphs']:
        assert paragraphs[row['paragraph_id']]['critical_sha256'] == row['critical_sha256']

    original = lines(XD)
    delta = copy.deepcopy(original)
    # Explicit human-readable P judgments are fixed here; code never selects English from null.
    delta[2]['scope'] = 'Tang Yanfeng is the actor abandoning the feud; he and Shengong Hu are its two parties. No narrator verdict on blame.'
    delta[24]['scope'] = 'Preserve 那; the head phrase is narration after Wang Lin’s closing quotation, not his quoted speech.'
    for line_no in range(37, 44):
        row = delta[line_no - 1]
        row['record_type'] = 'R3-new-title-use'
        row['decision'] = 'add exact new title binding to NOM-001646; no old mapping is claimed; consume once'
        row['consumption_span'] = copy.deepcopy(row['source_span'])
        if line_no >= 41:
            row['consumption_span']['start'] -= 1
            row['consumption_span']['surface'] = '那向家老祖'
    delta[39]['scope'] = 'Current coffin scene at Donglin; same event chain, not a flashback. Retain surrounding spatial and temporal wording.'
    row = delta[45]
    row['record_type'] = 'R3-new-title-use'
    row['item_id'] = 'NOM-001646'
    row['english_phrase'] = 'the Xiang Family Ancestor of Donglin'
    row['consumption_span'] = {'start': 46, 'end': 52, 'surface': '东临向家老祖'}
    row['scope'] = ('Narration of Wang Lin remembering the aura sensed when he killed this title-holder long ago in 罗天星域. '
                    'Wang Lin remains the remembering subject, killer and experiencer. Consume the full 东临向家老祖 once; '
                    'retain the outer 想起了 / 他当年在罗天星域 / 杀…时，曾感受到这股气息. '
                    'Do not replace the title with Donglin Tai, make it the woman’s speech, or identify the later space as the original star; P0050 remains a question.')
    row['decision'] = 'add this explicit retrospective title binding to NOM-001646 using the bounded 1476/1477/1757 evidence'
    delta[46]['scope'] = 'Unaffiliated status without itinerancy; retain one referent, title, personal name, and P0032/P0034/P0037 disclosure order.'
    changes = []
    for n, (old, new) in enumerate(zip(original, delta), 1):
        if old != new:
            changes.append({'base_line': n, 'changed_fields': [k for k in new if old.get(k) != new[k]], 'replacement': new})
    assert [r['base_line'] for r in changes] == [3, 25, 37, 38, 39, 40, 41, 42, 43, 46, 47]
    assert [i for i, (a, b) in enumerate(zip(original, delta), 1) if a.get('english_phrase') != b.get('english_phrase')] == [46]
    for row in delta:
        if 'paragraph_id' not in row:
            continue
        p = paragraphs[row['paragraph_id']]
        assert row['source_critical_sha256'] == p['critical_sha256']
        for field in ('source_span', 'consumption_span'):
            if field in row:
                span = row[field]
                assert p['zh_critical'][span['start']:span['end']] == span['surface'], (row['paragraph_id'], field)
    titles = [r for r in delta if r.get('finding_id') == 'R3']
    assert len(titles) == 41
    assert sum(r['record_type'] == 'R3-new-title-use' for r in titles) == 35
    assert sum(r['record_type'] == 'R3-retained-current-title-interface' for r in titles) == 2
    assert sum(r['record_type'] == 'R3-unresolved-cross-package-hit' for r in titles) == 4
    assert delta[32:36] == original[32:36]
    overlay = lines(OVERLAY)
    for di, oi in [(43, 368), (44, 369)]:
        assert delta[di]['paragraph_id'] == overlay[oi]['paragraph_id']
        assert delta[di]['english_phrase'] == overlay[oi]['producer_english_phrase']

    base_choice = read(XC)
    choice = copy.deepcopy(base_choice)
    choice['producer_task_id'] = TASK
    choice['status'] = 'final bounded P proposal; frozen on handoff only; pending new independent C and root A; not accepted or assembled'
    choice['inherited_producer_task_id'] = base_choice['producer_task_id']
    choice['base_choices'] = {'path': XC, 'sha256': expected[XC]}
    scope = choice['scope']
    scope.pop('added_positive_body_anchors')
    scope['inherited_o_reported_added_positive_body_anchors'] = 14
    scope['donglin_title_interface_anchors_added'] = 35
    scope['count_limit'] = '35 newly bound title spans + 2 old title spans + 4 bounded unresolved = 41; not paragraphs or acceptance. Personal name P0018 separate. Original o count14 retains its historical measure; no combined net-use total asserted.'
    count = scope['second_bounded_rework_delta']
    count['R3_new_title_uses'] = 35
    count.pop('R3_inherited_same_event_routes')
    count['R3_seven_previously_unbound_routes_now_added'] = 7
    count['R3_one_retrospective_route_completed'] = 1
    count['R3_unresolved_cross_package'] = 4
    count['current_after_final_bounded_rework'] = True
    item = next(i for i in choice['items'] if i['item_id'] == 'NOM-001646')
    item['status'] = 'final bounded P proposal; pending new independent C/A; not accepted'
    detail = item['second_bounded_rework']
    detail['finding_ids'] = ['C-R3-1', 'C-R3-2']
    detail['disposition'] = 'Retain 27 title additions; explicitly add seven previously unbound uses and one retrospective use; keep two real old title mappings and four unresolved hits.'
    detail['english_choices'].append('the Xiang Family Ancestor of Donglin — only SU-001757-P0049; consume 东临向家老祖 once')
    detail['scope'] = 'Title as written before and after self-identification; Donglin Tai at P0018 separately. 35 new + 2 old + 4 unresolved title spans. Preserve Wang Lin’s narrated memory at1757-P0049; no claim that the later space is the original star.'
    detail['final_binding_producer_task_id'] = TASK
    choice['second_pass_limits']['inherited'] = 'All 18 Pinyin directions and six-test sets; all other 17 item objects unchanged from x. R1/R2/R4/R5 retain A-supported meaning with original P/C attribution and actual reading limits; no formal M3 acceptance.'
    assert len(choice['items']) == 18
    assert [a['item_id'] for a, b in zip(choice['items'], base_choice['items']) if a != b] == ['NOM-001646']
    assert all(a['six_literary_tests'] == b['six_literary_tests'] for a, b in zip(choice['items'], base_choice['items']))

    out = JOB / 'build'
    out.mkdir(exist_ok=True)
    dump(out / 'choices.json', choice)
    (out / 'use-delta.jsonl').write_text(''.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) + '\n' for r in delta), encoding='utf-8', newline='\n')
    dump(out / 'final-diff.json', {'producer_task_id': TASK, 'base_path': XD, 'base_sha256': expected[XD],
        'operation': 'replace these one-based lines; keep all other base lines in order; equivalent to complete build/use-delta.jsonl, never append both',
        'replacements': changes})
    dump(out / 'reading-scope.json', {'producer_task_id': TASK, 'date': '2026-10-06',
        'full_current_documents': input_paths[:11],
        'C_embedded_full_paragraphs_read': sorted(embedded_ids),
        'additional_direct_manifest_paragraphs_read': sorted(extra_ids),
        'intersection_count': 7, 'unique_body_paragraph_count': 64,
        'paragraphs': [{'paragraph_id': p, 'critical_sha256': paragraphs[p]['critical_sha256']} for p in sorted(read_ids)],
        'prior_overlay_read_scope': 'Selected English rows and scope only, as recorded in the job log; not the whole393 or additional full body paragraphs.',
        'inherited_limits': ['No reread of1990 old body contexts or115 exclusions.',
                            'No whole-Donglin or biography search; four early title hits stay unresolved.',
                            'C188 read contexts remain C attribution; only inventory hashes mechanically verified here.',
                            'No new external visit; af/source-scope.json retains original URLs/dates/access attribution and limits.',
                            'No Chinese changes, formal subject, receipt, assembly or acceptance.']})
    verification = {'producer_task_id': TASK, 'mechanical_only': True, 'direct_inputs_verified': len(inputs),
        'ancestor_lock_checks': ancestor_checks, 'real_identity_first_events_verified': 3,
        'choices': 18, 'other_item_objects_unchanged': 17, 'six_test_sets_unchanged': 18,
        'delta_records': len(delta), 'changed_lines': [r['base_line'] for r in changes],
        'English_phrase_changed_lines': [46], 'anchored_records_verified': sum('paragraph_id' in r for r in delta),
        'extra_consumption_spans_verified': sum('consumption_span' in r for r in delta),
        'title_spans': 41, 'newly_bound_title_spans': 35, 'old_title_spans': 2, 'unresolved_title_spans': 4,
        'newly_read_unique_body_paragraphs': 64, 'current_critical_sha256': expected['build/zh-critical.txt'],
        'full_delta_sha256': sha(out / 'use-delta.jsonl'),
        'literary_limit': 'These checks verify preservation, linkage, counts and anchors; they do not supply independent C, A or standard formal package QA.'}
    dump(out / 'verification.json', verification)
    if args.freeze:
        output_paths = [JOB / 'producer.md', JOB / 'prepare_final.py',
                        *[out / n for n in ('choices.json', 'use-delta.jsonl', 'final-diff.json', 'reading-scope.json', 'verification.json')]]
        handoff = {'schema_version': 1, 'dossier_type': 'm3-0078-final-bounded-producer-handoff',
            'batch_id': 'M3-N2N4-0078', 'stage': 'M3', 'producer_task_id': TASK,
            'path_base': str(ROOT).replace('\\', '/'),
            'status': 'frozen P artifacts; pending real independent bilingual C and root A; not accepted or assembled',
            'identity_evidence': {'path': (JOB / 'stdout.jsonl').relative_to(ROOT).as_posix(), 'thread_id': TASK,
                                  'sha256': None, 'note': 'first thread.started only; host log/request are not frozen inputs'},
            'formal_subject': None, 'formal_receipt': None, 'formal_acceptance': False,
            'inputs': inputs,
            'outputs': [{'path': p.relative_to(ROOT).as_posix(), 'sha256': sha(p)} for p in output_paths],
            'coverage': verification,
            'limits': ['Only A two repairs and named explanatory corrections.', 'No new English except one title phrase at1757-P0049.',
                       'Four bounded unresolved hits retained.', 'Source/Chinese/cross-package limits preserved in producer and choices.',
                       'No inherited reading or conclusion reassigned to this task.', 'Freeze then stop; no formal installation.']}
        dump(JOB / 'handoff-locks.json', handoff)
        print('FROZEN', sha(JOB / 'handoff-locks.json'))
    print(json.dumps(verification, ensure_ascii=False))


if __name__ == '__main__':
    main()
