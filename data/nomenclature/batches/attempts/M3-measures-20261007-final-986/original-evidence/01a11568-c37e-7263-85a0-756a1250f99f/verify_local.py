"""Read-only bounded verification; --write saves evidence only in this job before freeze.

No formal projection, pipeline replacement, receipt, or literary decision is made.
Only 986 is realized in memory; other inputs are hashed or compared as inherited data.
"""
import copy
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
PJOB = ROOT / 'build/cli-construction/m3-two-local-closures-20261007-bb/job-01'
TASK = '01a11568-c37e-7263-85a0-756a1250f99f'
PTASK = '01a11558-950f-7223-a1a4-cd47955c0d4f'
ENGLISH = 'without [魂幡], his fighting strength would plummet'
EXPECTED = {
    'handoff-locks.json': '5C07A2C823F5D217F38C9644123AEC364C7461FC7830B5B02E5C91DE1A65267E',
    'producer.md': 'E96BE8D10C59EBE04771713DEE4232A6C7F65E9F2A449D23BD2D56E5F42E0366',
    'precise-delta.json': '1D029D2B21C27D2413F6C81F67DC9DFB4608B81CAC312886D6FA46DA3545079B',
}


def sha_bytes(value):
    return hashlib.sha256(value).hexdigest().upper()


def sha_file(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def event(path):
    with path.open(encoding='utf-8-sig') as stream:
        first = json.loads(next(stream))
    assert first['type'] == 'thread.started', path
    return first


def resolve(value):
    return PJOB / value if value in ('producer.md', 'precise-delta.json', 'mechanical-checks.json') else ROOT / value


def references(obj):
    if isinstance(obj, dict):
        if 'path' in obj and 'sha256' in obj:
            yield obj['path'], obj['sha256']
        for value in obj.values():
            yield from references(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from references(value)


def tokens(pointer):
    return [x.replace('~1', '/').replace('~0', '~') for x in pointer.split('/')[1:]]


def get(obj, pointer):
    for part in tokens(pointer):
        obj = obj[int(part)] if isinstance(obj, list) else obj[part]
    return obj


def replace(obj, change):
    parts = tokens(change['pointer'])
    parent = obj
    for part in parts[:-1]:
        parent = parent[int(part)] if isinstance(parent, list) else parent[part]
    key = int(parts[-1]) if isinstance(parent, list) else parts[-1]
    assert parent[key] == change['old'], change['pointer']
    parent[key] = change['new']


def changed(a, b, pointer=''):
    if a == b:
        return []
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        return [p for key in a for p in changed(a[key], b[key], pointer + '/' + key)]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [p for i, (x, y) in enumerate(zip(a, b)) for p in changed(x, y, pointer + '/' + str(i))]
    return [pointer]


def lines_at(path, wanted):
    result = {}
    with path.open(encoding='utf-8-sig') as stream:
        for index, line in enumerate(stream, 1):
            if index in wanted:
                result[index] = line.rstrip('\r\n')
            if index >= max(wanted):
                break
    assert set(result) == set(wanted)
    return result


def main():
    assert event(JOB / 'stdout.jsonl')['thread_id'] == TASK
    assert event(PJOB / 'stdout.jsonl')['thread_id'] == PTASK
    assert TASK not in {PTASK, '01a11549-7333-7cc1-b3fd-528494a2b4c2', '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'}
    for name, expected in EXPECTED.items():
        assert sha_file(PJOB / name) == expected, name
    handoff = read_json(PJOB / 'handoff-locks.json')
    delta = read_json(PJOB / 'precise-delta.json')
    assert handoff['producer_task_id'] == delta['producer_task_id'] == PTASK
    locks = {}
    refs = list(references(handoff))
    for path, expected in refs:
        actual_path = resolve(path)
        key = actual_path.relative_to(ROOT).as_posix()
        if key in locks:
            assert locks[key] == expected, key
        else:
            assert sha_file(actual_path) == expected, key
            locks[key] = expected
    for name, expected in EXPECTED.items():
        locks[(PJOB / name).relative_to(ROOT).as_posix()] = expected
    delta_refs = list(references(delta))
    for path, expected in delta_refs:
        key = resolve(path).relative_to(ROOT).as_posix()
        assert locks[key] == expected, 'delta reference differs from verified handoff: ' + key
    # Explicit binding equality plus actual file hashes above; F0CA is inherited,
    # not independently recomputed by a new M2 projection transaction.
    aq = read_json(ROOT / delta['base']['path'])
    assert delta['source_binding'] == handoff['source_binding'] == aq['source_binding']
    assert delta['base']['sha256'] == sha_file(ROOT / delta['base']['path'])
    assert delta['complete_base'] == handoff['inherited_complete_base']
    assert delta['application']['order'] == handoff['consumption_order']
    assert delta['direct_counter_review']['sha256'] == handoff['direct_C']['sha256']
    assert delta['direct_adjudication'] == handoff['direct_A']
    expected_pointers = [
        '/row_overrides/11/actual_english',
        '/row_overrides/11/field_changes/0/new',
        '/row_overrides/11/field_changes/1/new',
        '/row_overrides/11/reason',
    ]
    assert [c['pointer'] for c in delta['json_field_overrides']] == expected_pointers
    amended = copy.deepcopy(aq)
    for change in delta['json_field_overrides']:
        replace(amended, change)
    assert changed(aq, amended) == expected_pointers
    # The second application is deliberately rejected at the first old assertion.
    try:
        replace(copy.deepcopy(amended), delta['json_field_overrides'][0])
    except AssertionError:
        second_application_rejected = True
    else:
        raise AssertionError('second application unexpectedly passed')
    assert len(aq['row_overrides']) == 18
    assert sum(x == y for x, y in zip(aq['row_overrides'], amended['row_overrides'])) == 17
    assert aq['base_map_overrides'] == amended['base_map_overrides']
    assert aq['prose_span_overrides'] == amended['prose_span_overrides']
    assert aq['preserved_unresolved'] == amended['preserved_unresolved']
    item = amended['row_overrides'][11]
    assert item['actual_english'] == item['field_changes'][0]['new'] == ENGLISH
    invariants = delta['original_row_invariants']
    assert invariants == handoff['original_row_invariants']
    for key in ('id', 'selector', 'source', 'preserve'):
        assert item[key] == aq['row_overrides'][11][key] == invariants[key], key
    assert [{'pointer': c['pointer'], 'old': c['old']} for c in item['field_changes']] == invariants['field_old_assertions']
    selector = item['selector']
    assert sum((x['selector']['path'], x['selector']['line_1'], x['selector']['target_pointer']) == (selector['path'], selector['line_1'], selector['target_pointer']) for x in amended['row_overrides']) == 1
    raw_line = lines_at(ROOT / selector['path'], {selector['line_1']})[selector['line_1']]
    assert sha_bytes(raw_line.encode('utf-8')) == selector['row_sha256_utf8_without_newline']
    raw_row = json.loads(raw_line)
    assert raw_row[selector['anchor_field']] == selector['paragraph_id']
    assert get(raw_row, selector['target_pointer'])[selector['item_field']] == selector['item_id']
    realized = copy.deepcopy(raw_row)
    for change in item['field_changes']:
        replace(realized, change)
    assert changed(raw_row, realized) == ['/targets/0/projection', '/targets/0/note']
    assert get(realized, '/targets/0/projection') == ENGLISH
    assert get(raw_row, '/targets/0/projection') == 'his prospects would plummet'
    prose_changes = []
    prose_path = ROOT / delta['prose_line_overrides'][0]['selector']['path']
    prose_old = prose_path.read_text(encoding='utf-8-sig').splitlines()
    prose_new = list(prose_old)
    for change in delta['prose_line_overrides']:
        sel = change['selector']
        assert ROOT / sel['path'] == prose_path
        assert sha_file(prose_path) == sel['sha256']
        line = prose_old[sel['line_1'] - 1]
        assert line == change['old']
        assert sha_bytes(line.encode('utf-8')) == sel['line_sha256_utf8_without_newline']
        prose_new[sel['line_1'] - 1] = change['new']
        prose_changes.append(sel['line_1'])
    assert prose_changes == [49, 66]
    assert [i for i, (x, y) in enumerate(zip(prose_old, prose_new), 1) if x != y] == [49, 66]
    assert ENGLISH in prose_new[48] and 'would' in prose_new[65]
    aa = read_json(ROOT / delta['complete_base']['path'])
    rule = copy.deepcopy(aa['shared_rules'][3])
    for change in aq['base_map_overrides'][1]['field_changes']:
        local_change = dict(change, pointer=change['pointer'].removeprefix('/shared_rules/3'))
        replace(rule, local_change)
    assert rule['actual_english']['一落千丈'] == 'plummet'
    assert 'only the predicate is shared, not a subject or tense' in rule['constraint']
    assert 'ten explicit R6 row realizations' in rule['constraint']
    assert aq['consumption']['priority'][0].startswith("this delta's exact row/field replacements")
    assert aq['consumption']['priority'][1] == "this delta's bounded 一落千丈 shared predicate amendment"
    # Applying the declared priority to this one anchor selects its exact realization.
    selected_english = item['field_changes'][0]['new']
    assert selected_english == ENGLISH and 'would plummet' in selected_english
    slots = delta['preserved_unresolved']['slots']
    assert len(slots) == len(aq['preserved_unresolved']) == 5
    for slot, old in zip(slots, aq['preserved_unresolved']):
        assert get(amended, slot['pointer']) == old
        assert slot['paragraph_id'] == old['selector']['paragraph_id']
        for key in ('known_components', 'full_phrase_english', 'clean_sentence_use'):
            assert slot[key] == old[key]
        assert old['full_phrase_english'] is None and old['clean_sentence_use'] is False
    null_keys = ['quantity', 'comparator_or_connector', 'width_quantity', 'preceding_numeral_attachment', 'modifier']
    assert all(slot['known_components'][key] is None for slot, key in zip(slots, null_keys))
    assert slots[4]['known_components']['numeral_precision_unresolved'] is True
    context = delta['actual_context_read']
    wanted_ids = [f'SU-000986-P{i:04}' for i in range(22, 30)]
    assert context['paragraph_ids'] == wanted_ids
    context_rows = {}
    with (ROOT / context['file']['path']).open(encoding='utf-8-sig') as stream:
        for line in stream:
            record = json.loads(line)
            if record['paragraph_id'] in wanted_ids:
                assert record['paragraph_id'] not in context_rows
                context_rows[record['paragraph_id']] = record
    manifest = lines_at(ROOT / item['source']['path'], set(range(59041, 59049)))
    context_checks = []
    for line_no, paragraph_id in zip(range(59041, 59049), wanted_ids):
        record = json.loads(manifest[line_no])
        assert record == context_rows[paragraph_id]
        assert sha_bytes(record['zh_critical'].encode('utf-8')) == record['critical_sha256']
        context_checks.append({'paragraph_id': paragraph_id, 'manifest_line_1': line_no, 'critical_sha256': record['critical_sha256']})
    source = context_rows[item['source']['paragraph_id']]
    assert source['critical_sha256'] == item['source']['critical_sha256']
    assert source['zh_critical'].count(item['source']['span']) == 1
    for path, expected in locks.items():
        assert sha_file(ROOT / path) == expected, 'input changed during verification: ' + path
    report = {
        'status': 'bounded-mechanical-verification-pass; not-literary-acceptance',
        'verified_at_utc': datetime.now(timezone.utc).isoformat(),
        'counter_task_id': TASK,
        'identity_evidence': {'path': (JOB / 'stdout.jsonl').relative_to(ROOT).as_posix(), 'first_record': event(JOB / 'stdout.jsonl'), 'mutable_log_not_hash_locked': True},
        'direct_producer_task_id': PTASK,
        'direct_producer_identity_first_record': event(PJOB / 'stdout.jsonl'),
        'direct_P_handoff_references_checked_including_duplicates': len(refs),
        'direct_P_delta_references_cross_checked_against_verified_locks': len(delta_refs),
        'unique_files_rehashed_including_direct_P_handoff': len(locks),
        'input_locks': [{'path': k, 'sha256': v} for k, v in sorted(locks.items())],
        'json_changed_pointers': expected_pointers,
        'prose_changed_lines_1': prose_changes,
        'second_application_rejected_at_old_assertion': second_application_rejected,
        'original_row_invariants': invariants,
        'realized_986_in_memory_only': realized,
        'display_and_consumer_english': ENGLISH,
        'inherited_other_actual_english_items_unchanged': 18,
        'base_map_and_prose_span_overrides_unchanged': True,
        'shared_rule_in_memory': rule,
        'declared_priority': aq['consumption']['priority'],
        'exact_986_selected_before_shared_predicate': True,
        'five_unresolved_slots_unchanged': slots,
        'source_binding': delta['source_binding'],
        'chinese_projection_binding_limit': 'F0CA equality inherited; no full projection recomputation or new source-byte approval',
        'context_file': context['file'],
        'actual_new_literary_reading_paragraphs': context_checks,
        'read_scope_limit': 'Only the eight displayed paragraphs are new literary reading; hash access to inherited files is not literary rereading.',
        'all_locked_inputs_unchanged_at_end': True,
        'no_formal_pipeline_assembly_or_receipt': True,
    }
    if '--write' in sys.argv:
        assert not (JOB / 'handoff-locks.json').exists(), 'frozen job: do not rewrite'
        (JOB / 'limited-verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: report[k] for k in ('status', 'counter_task_id', 'direct_P_handoff_references_checked_including_duplicates', 'unique_files_rehashed_including_direct_P_handoff', 'json_changed_pointers', 'prose_changed_lines_1', 'inherited_other_actual_english_items_unchanged', 'all_locked_inputs_unchanged_at_end')}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
