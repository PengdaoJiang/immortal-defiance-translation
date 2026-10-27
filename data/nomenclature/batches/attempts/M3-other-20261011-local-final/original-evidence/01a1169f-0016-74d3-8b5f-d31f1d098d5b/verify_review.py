"""Limited independent C verification. Default mode is read-only; --capture writes this unfrozen job only."""
import copy
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path('.')
JOB = Path(__file__).resolve().parent
CY = ROOT / 'build/cli-construction/m3-three-local-downstream-20261007-cy/job-03'
CL = ROOT / 'build/cli-construction/m3-other-local-rework-20261007-cl/job-01'
CT = ROOT / 'build/cli-construction/m3-other-allusions-chinese-counters-20261007-ct/job-01'
BP = ROOT / 'build/cli-construction/m3-final-natural-producers-20261007-bp/job-02'
CY_HANDOFF = '7F1EED245258ED2C7279F7CB1F13AFFD84A8735E5A1778057091D4B6DDAAB157'
COUNTER = '01a1169f-0016-74d3-8b5f-d31f1d098d5b'
PRODUCER = '01a1168c-32c8-79c0-ac8c-55f37af3b21d'
ROOT_TASK = '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'
ZH = 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0'
M2 = 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA'
PROJECTION = 'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C'
NESTED = [190, 198, 204, 208, 213, 246, 247, 248, 249, 250]


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def record(path):
    content = path.read_bytes()
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': digest(content), 'bytes': len(content)}


def first_event(base):
    with (base / 'stdout.jsonl').open('rb') as stream:
        line = stream.readline().rstrip(b'\r\n')
    event = json.loads(line.decode('utf-8-sig'))
    assert event['type'] == 'thread.started'
    return {'path': (base / 'stdout.jsonl').relative_to(ROOT).as_posix(),
            'selector': 'first thread.started line only', 'event': event,
            'selected_line_sha256_without_newline': digest(line)}


def differences(before, after, pointer=''):
    assert type(before) is type(after), pointer
    if isinstance(before, dict):
        assert before.keys() == after.keys(), pointer
        return [change for key in before for change in differences(before[key], after[key], pointer + '/' + key)]
    if isinstance(before, list):
        assert len(before) == len(after), pointer
        return [change for index, (left, right) in enumerate(zip(before, after))
                for change in differences(left, right, pointer + '/' + str(index))]
    return [] if before == after else [{'json_pointer': pointer, 'old': before, 'new': after}]


def run():
    checked = {}

    def check(path, expected):
        actual = record(path)
        assert actual['sha256'] == expected['sha256'], str(path)
        if 'bytes' in expected:
            assert actual['bytes'] == expected['bytes'], str(path)
        checked[actual['path']] = actual

    check(CY / 'handoff-locks.json', {'sha256': CY_HANDOFF})
    handoff = read(CY / 'handoff-locks.json')
    assert handoff['producer_task_id'] == PRODUCER
    for entry in handoff['output_files_relative_to_job']:
        check(CY / entry['path'], entry)
    inherited_inputs = read(CY / 'input-locks.json')['files']
    for entry in inherited_inputs:
        check(ROOT / entry['path'], entry)
    upstream_output_count = 0
    for base in [CL, CT]:
        for entry in read(base / 'handoff-locks.json')['output_files_relative_to_job']:
            check(base / entry['path'], entry)
            upstream_output_count += 1

    own = first_event(JOB)
    p_identity = first_event(CY)
    cl_identity, ct_identity = first_event(CL), first_event(CT)
    assert own['event']['thread_id'] == COUNTER
    assert p_identity['event']['thread_id'] == PRODUCER
    assert cl_identity['event']['thread_id'] == read(CL / 'handoff-locks.json')['producer_task_id']
    assert ct_identity['event']['thread_id'] == read(CT / 'handoff-locks.json')['counter_task_id']
    assert p_identity == read(CY / 'identity-evidence.json')
    assert len({COUNTER, PRODUCER, ROOT_TASK, cl_identity['event']['thread_id'], ct_identity['event']['thread_id']}) == 5

    old = read(CL / 'affected-use-routing.json')
    new = read(CY / 'affected-use-routing.successor.json')
    delta = read(CY / 'precise-old-new.json')
    actual_changes = differences(old, new)
    assert actual_changes == delta['exact_field_changes_including_attribution']
    expected_pointers = {'/producer_task_id', '/route_authority'} | {
        '/uses_and_explicit_exclusions/137/' + field
        for field in ['disposition', 'naming_use_in_this_scope', 'reading']}
    assert {change['json_pointer'] for change in actual_changes} == expected_pointers
    replay = copy.deepcopy(old)
    for change in actual_changes:
        parts = change['json_pointer'].strip('/').split('/')
        target = replay
        for part in parts[:-1]:
            target = target[int(part)] if isinstance(target, list) else target[part]
        assert target[parts[-1]] == change['old']
        target[parts[-1]] = change['new']
    assert replay == new
    before = old['uses_and_explicit_exclusions']
    after = new['uses_and_explicit_exclusions']
    assert len(before) == len(after) == 260
    assert [i for i, (left, right) in enumerate(zip(before, after)) if left != right] == [137]
    assert before[137] == delta['old'] and after[137] == delta['new']
    preserved = ['item_id', 'group', 'anchor', 'surfaces', 'origin']
    assert all(before[137][field] == after[137][field] for field in preserved)
    assert after[137]['anchor'] == 'SU-001847-P0040'
    assert after[137]['naming_use_in_this_scope'] is False
    assert '不输出NOM-001437专名' in after[137]['disposition']
    assert 'CT counter-review.md' in new['route_authority'] and 'not independent name emission or new reading' in new['route_authority']

    ct_rows = read(CT / 'route-review.json')['rows']
    assert len(ct_rows) == 260
    assert all(row['route_ordinal_1_based'] == i + 1 and row['producer_route'] == before[i]
               for i, row in enumerate(ct_rows))
    limits = read(CY / 'inherited-constraints.json')
    expected_limits = [{'route_ordinal_1_based': number,
                        **{key: ct_rows[number - 1][key] for key in ['c_disposition', 'c_reason', 'c_source_read_basis']}}
                       for number in [236] + NESTED]
    assert limits['rows'] == expected_limits
    assert limits['rows'][0]['c_disposition'] == 'support_context_link_only_no_name_emission'
    assert all(row['c_disposition'] == 'support_nested_navigation_no_duplicate_emission' for row in limits['rows'][1:])
    assert all(after[number - 1] == before[number - 1] for number in [236] + NESTED)
    assert '1103P52' in limits['additional_limit']
    assert handoff['inherited_payloads'] == delta['inherited_payloads']
    for entry in handoff['inherited_payloads']:
        check(ROOT / entry['path'], entry)
    operations = read(CL / 'precise-delta.json')['operations']
    previews = read(CL / 'combined-preview.json')
    assert len(operations) == 62 and len(previews) == 50

    sys.path.insert(0, str(ROOT))
    from scripts import novel_pipeline as pipeline
    _, _, _, _, corpus, critical = pipeline._current_corpus_for_assembly()
    assert critical == ZH == record(ROOT / 'build/zh-critical.txt')['sha256']
    assert record(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')['sha256'] == M2
    snapshot = read(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
    assert snapshot['source_critical_sha256'] == ZH and snapshot['chinese_projection_sha256'] == PROJECTION
    paragraphs = [{'anchor': paragraph.paragraph_id, 'text': paragraph.zh_critical,
                   'text_sha256': digest(paragraph.zh_critical.encode('utf-8'))}
                  for paragraph in corpus.paragraphs if paragraph.source_unit_id == 'SU-001847'
                  and 37 <= int(paragraph.paragraph_id.rsplit('P', 1)[1]) <= 43]
    assert [row['anchor'] for row in paragraphs] == [f'SU-001847-P{index:04d}' for index in range(37, 44)]
    assert paragraphs == read(CY / 'source-window.json')['paragraphs']
    origin = json.loads((BP / 'short-recall.jsonl').read_text(encoding='utf-8-sig').splitlines()[1546])
    assert origin['s'] == 1547 and origin['anchor'] == paragraphs[3]['anchor'] and origin['text'] == paragraphs[3]['text']

    qa = {'counter_task_id': COUNTER, 'role': 'counter-reviewer', 'stage': 'M3',
          'status': 'limited_read_only_checks_passed_not_acceptance',
          'reviewed_producer_handoff_sha256': CY_HANDOFF,
          'checked_distinct_locked_input_files': len(checked), 'producer_output_files': 10,
          'inherited_input_entries': len(inherited_inputs), 'CL_CT_output_files': upstream_output_count,
          'route_row_count': 260, 'changed_route_indices_0_based': [137], 'unchanged_route_rows': 259,
          'actual_field_changes': actual_changes, 'old_new_replay_equal': True,
          'preserved_target_fields': preserved, 'target_naming_use': False,
          'CT_review_routes_match_original_260_rows': True,
          'inherited_context_only_route_ordinal': 236, 'inherited_nested_no_duplicate_ordinals': NESTED,
          'inherited_constraint_values_match_CT': True,
          'inherited_delta_operations': 62, 'inherited_previews': 50,
          'B571_standard_pipeline_reproduced': critical, 'M2_snapshot_sha256_verified': M2,
          'chinese_projection_sha256_from_locked_snapshot': PROJECTION,
          'chinese_projection_recomputed': False, 'source_paragraphs_independently_displayed_and_read': 7,
          'producer_source_window_matches': True, 'S1547_origin_matches': True,
          'identity_selectors_checked': [own, p_identity, cl_identity, ct_identity],
          'literary_limit': 'C reasons are in counter-review.md; unchanged 259 routes / 62 deltas / 50 previews not newly reviewed; no PROJECT QA, A or accepted.'}
    source = {'counter_task_id': COUNTER, 'critical_sha256': critical,
              'method': 'Independent read-only standard novel_pipeline._current_corpus_for_assembly; no P/C package scripts executed',
              'paragraphs': paragraphs}
    manifest = {'counter_task_id': COUNTER, 'role': 'counter-reviewer', 'stage': 'M3',
                'direct_producer_handoff': record(CY / 'handoff-locks.json'),
                'files': sorted(checked.values(), key=lambda item: item['path']),
                'read_scope': 'counter-review.md specifies actual literary reading versus hash/structure-only inherited scope',
                'identity_events': [own, p_identity, cl_identity, ct_identity]}
    capture = '--capture' in sys.argv
    assert all(arg == '--capture' for arg in sys.argv[1:])
    if capture:
        assert not (JOB / 'handoff-locks.json').exists(), 'frozen job: capture forbidden'
        for name, payload in [('qa.json', qa), ('input-locks.json', manifest),
                              ('c-source-read.json', source), ('identity-evidence.json', own)]:
            (JOB / name).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    else:
        for name, payload in [('qa.json', qa), ('input-locks.json', manifest),
                              ('c-source-read.json', source), ('identity-evidence.json', own)]:
            assert read(JOB / name) == payload, name
        if (JOB / 'handoff-locks.json').exists():
            frozen = read(JOB / 'handoff-locks.json')
            for entry in frozen['output_files_relative_to_job']:
                actual = record(JOB / entry['path'])
                assert actual['sha256'] == entry['sha256'] and actual['bytes'] == entry['bytes'], entry['path']
    print(json.dumps({'status': qa['status'], 'locked_input_files': len(checked),
                      'changed_fields': [row['json_pointer'] for row in actual_changes],
                      'unchanged_routes': 259, 'delta_operations': len(operations), 'previews': len(previews),
                      'source_paragraphs': len(paragraphs), 'identity': COUNTER,
                      'captured_local_reports': capture}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    run()
