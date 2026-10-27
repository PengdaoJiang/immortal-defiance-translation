"""Bounded read-only verification, reused from au C 01a114d2-279f-7a91-82e8-24f67960f7e0.
Adapted by ax C 01a11549-7333-7cc1-b3fd-528494a2b4c2 for its actual reading and identity.
Writes only this job before freeze; no source or formal representation mutation.
"""
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
P = ROOT/'build/cli-construction/m3-measures-local-rework-producer-20261007-aq/job-01'
OLD_P = ROOT/'build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02'
OLD_C = ROOT/'build/cli-construction/m3-measures-complete-counter-20261007-aj/job-01'
PRIOR_C = ROOT/'build/cli-construction/m3-measures-local-counters-20261007-au/job-01'
assert not (JOB/'handoff-locks.json').exists(), 'This C job is frozen; do not rewrite.'

def sha(data):
    return hashlib.sha256(data).hexdigest().upper()

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def ptr(obj, pointer):
    for key in pointer.lstrip('/').split('/') if pointer else []:
        key = key.replace('~1', '/').replace('~0', '~')
        obj = obj[int(key)] if isinstance(obj, list) else obj[key]
    return obj

def assign(obj, pointer, value):
    parent, key = pointer.rsplit('/', 1)
    target = ptr(obj, parent)
    key = key.replace('~1', '/').replace('~0', '~')
    target[int(key) if isinstance(target, list) else key] = value

locks = {}
def lock(path, expected, purpose):
    path = path.resolve()
    actual = sha(path.read_bytes())
    assert actual == expected, str(path)
    key = path.relative_to(ROOT).as_posix()
    if key not in locks:
        locks[key] = {'path': key, 'sha256': actual, 'purposes': []}
    if purpose not in locks[key]['purposes']:
        locks[key]['purposes'].append(purpose)

lock(P/'handoff-locks.json', '63E13207456422C0D736EA3DEB42C5557E94B26D0424E1F42631ED84F0D99FA9', 'direct-P-lock')
handoff = read(P/'handoff-locks.json')
for entry in handoff['input_locks'] + handoff['additional_inputs'] + [handoff['adjudication']]:
    lock(ROOT/entry['path'], entry['sha256'], 'P-declared-input')
for entry in handoff['outputs']:
    lock(P/entry['path'], entry['sha256'], 'direct-P-output')

identities = []
for role, directory, expected in [
    ('this-C', JOB, '01a11549-7333-7cc1-b3fd-528494a2b4c2'),
    ('interrupted-C-draft-author', PRIOR_C, '01a114d2-279f-7a91-82e8-24f67960f7e0'),
    ('direct-P', P, '01a114be-8478-7912-918c-040f29b7b2bd'),
    ('old-P', OLD_P, '01a1147c-70bc-73a2-8f5c-a96def4f3ae1'),
    ('old-C', OLD_C, '01a114a3-3345-7a92-a236-7ffe3550cf01')]:
    with (directory/'stdout.jsonl').open(encoding='utf-8-sig') as stream:
        event = json.loads(stream.readline())
    assert event == {'type': 'thread.started', 'thread_id': expected}
    identities.append({'role': role, 'path': (directory/'stdout.jsonl').relative_to(ROOT).as_posix(), 'selector': 'first thread.started record', 'record': event})
assert len({x['record']['thread_id'] for x in identities} | {'01a0b8cd-4168-7bb2-a7fd-afa33b150d85'}) == 6

for name in ['counter-review.md', 'review-scope.json', 'reviewed-context.jsonl', 'input-verification.json', 'mechanical-checks.json', 'verify_review.py', 'stdout.jsonl']:
    path = PRIOR_C/name
    lock(path, sha(path.read_bytes()), 'interrupted-C-unchanged-draft-or-evidence; log-only-selected-events-read')
assert sha((PRIOR_C/'counter-review.md').read_bytes()) == '380B7B948F002047EE26D25BDB7E069723F548CFF91EB490688E5D7B9CAE3FEC'
prior_scope = read(PRIOR_C/'review-scope.json')
prior_context = {p['paragraph_id']: p for p in map(json.loads, (PRIOR_C/'reviewed-context.jsonl').read_text(encoding='utf-8-sig').splitlines())}
assert len(prior_context) == prior_scope['newly_read_by_this_C_unique_paragraphs'] == 82
assert set(prior_context) == set(prior_scope['paragraph_ids'])
original_task = ROOT/'data/cli-construction/m3-measures-local-rework-counter-20261007.txt'
lock(original_task, sha(original_task.read_bytes()), 'original-short-task-read-in-full')
delta = read(P/'precise-delta.json')
base = read(ROOT/delta['base']['path'])
source_lines = (ROOT/'build/manifests/paragraphs.jsonl').read_text(encoding='utf-8-sig').splitlines()
source_records = [json.loads(line) for line in source_lines]
paragraphs = {p['paragraph_id']: p for p in source_records}
local_context = [json.loads(s) for s in (P/'local-context.jsonl').read_text(encoding='utf-8-sig').splitlines()]
assert len(local_context) == len({x['paragraph_id'] for x in local_context}) == 49
for p in local_context:
    current = source_records[p['manifest_line_1']-1]
    assert all(current[k] == v for k, v in p.items() if k != 'manifest_line_1')
    assert p['critical_sha256'] == sha(p['zh_critical'].encode('utf-8'))

maps = {m['path']: (ROOT/m['path']).read_text(encoding='utf-8-sig').splitlines() for m in base['inherited_maps']}
checks = []
seen = set()
def check_source(s):
    assert locks[s['path']]['sha256'] == s['sha256']
    p = source_records[s['line_1']-1]
    assert p['paragraph_id'] == s['paragraph_id']
    assert p['critical_sha256'] == s['critical_sha256'] == sha(p['zh_critical'].encode('utf-8'))
    assert p['zh_critical'].count(s['span']) >= s['span_occurrence_1']

def check_selector(s):
    assert locks[s['path']]['sha256'] == s['sha256']
    line = maps[s['path']][s['line_1']-1]
    assert sha(line.encode('utf-8')) == s['row_sha256_utf8_without_newline']
    row = json.loads(line)
    assert row[s['anchor_field']] == s['paragraph_id']
    assert ptr(row, s['target_pointer'])[s['item_field']] == s['item_id']
    return row

for index, entry in enumerate(delta['row_overrides']):
    s = entry['selector']
    row = check_selector(s)
    check_source(entry['source'])
    key = (s['path'], s['line_1'], s['target_pointer'])
    assert key not in seen
    seen.add(key)
    for change in entry['field_changes']:
        assert ptr(row, change['pointer']) == change['old'], (entry['id'], change['pointer'])
    assert any(c['new'] == entry['actual_english'] for c in entry['field_changes'])
    checks.append({'pointer': f'/row_overrides/{index}', 'id': entry['id'], 'selector': s, 'field_changes_verified': entry['field_changes'], 'actual_english': entry['actual_english']})

overlaid_base = copy.deepcopy(base)
for index, entry in enumerate(delta['base_map_overrides']):
    assert locks[entry['selector']['path']]['sha256'] == entry['selector']['sha256']
    for change in entry['field_changes']:
        assert ptr(base, change['pointer']) == change['old']
        assign(overlaid_base, change['pointer'], change['new'])
    if 'source' in entry:
        check_source(entry['source'])
        selected = ptr(base, entry['selector']['pointer'])
        assert selected['anchor'] == entry['selector']['paragraph_id']
        assert selected['item_id'] == entry['selector']['item_id']
    checks.append({'pointer': f'/base_map_overrides/{index}', 'id': entry['id'], 'selector': entry['selector'], 'field_changes_verified': entry['field_changes']})
assert overlaid_base['overrides'][9] == base['overrides'][9]
assert {k:v for k,v in overlaid_base['overrides'][10].items() if k != 'not_replaced'} == {k:v for k,v in base['overrides'][10].items() if k != 'not_replaced'}
assert overlaid_base['items'] == base['items'] and overlaid_base['forms'] == base['forms']
assert {k:v for k,v in overlaid_base['shared_rules'][3]['actual_english'].items() if k != '一落千丈'} == {k:v for k,v in base['shared_rules'][3]['actual_english'].items() if k != '一落千丈'}

for entry in delta['prose_span_overrides']:
    s = entry['selector']
    assert locks[s['path']]['sha256'] == s['sha256']
    line = (ROOT/s['path']).read_text(encoding='utf-8-sig').splitlines()[s['line_1']-1]
    assert line == s['text'] and line.count(entry['old_span']) == 1

for entry in delta['preserved_unresolved']:
    assert locks[entry['base_override']['path']]['sha256'] == entry['base_override']['sha256']
    check_selector(entry['selector'])
    check_source(entry['source'])
    old = ptr(base, entry['base_override']['pointer'])
    assert old['anchors'] == [entry['selector']['paragraph_id']]
    assert old['item_id'] == entry['selector']['item_id']
    assert old['english'] == entry['existing_english_fragment']
    assert old['status'] == entry['status'] == 'local-source-component-unresolved'
    assert entry['full_phrase_english'] is None and entry['clean_sentence_use'] is False
null_fields = ['quantity', 'comparator_or_connector', 'width_quantity', 'preceding_numeral_attachment', 'modifier']
for entry, field in zip(delta['preserved_unresolved'], null_fields):
    assert entry['known_components'][field] is None

hits = {word: {(path, i) for path, lines in maps.items() for i, line in enumerate(lines, 1) if word in line} for word in ['一落千丈', '亿万']}
assert hits['一落千丈'] == {(x['selector']['path'], x['selector']['line_1']) for x in delta['row_overrides'] if x['id'].startswith('R6-')}
assert hits['亿万'] == {(x['path'], x['line_1']) for x in delta['bounded_scan']['yiwan_rows']}
assert len(delta['row_overrides']) == 18 and len(delta['preserved_unresolved']) == 5
assert read(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json')['chinese_projection_sha256'] == delta['source_binding']['chinese_projection_sha256']

# Only paragraph ranges actually displayed and read during this C task.
extra_ranges = {'SU-000380': (53, 59), 'SU-000986': (22, 29), 'SU-001953': (1, 9), 'SU-001952': (61, 63)}
local_ids = {p['paragraph_id'] for p in local_context}
extra_ids = {p['paragraph_id'] for p in source_records if p['source_unit_id'] in extra_ranges and extra_ranges[p['source_unit_id']][0] <= p['ordinal'] <= extra_ranges[p['source_unit_id']][1]}
all_ids = local_ids | extra_ids
assert len(all_ids) == 73 and len(extra_ids-local_ids) == 24
for anchor, saved in prior_context.items():
    assert saved == paragraphs[anchor]
assert all_ids <= prior_context.keys()
# 1952P52-P60 belongs to the interrupted C's reading only.
assert set(prior_context)-all_ids == {f'SU-001952-P{i:04d}' for i in range(52,61)}
old_c_context = {p['paragraph_id']: p for p in map(json.loads, (OLD_C/'reviewed-context.jsonl').read_text(encoding='utf-8-sig').splitlines())}
old_c_scope = read(OLD_C/'review-scope.json')
assert len(old_c_context) == old_c_scope['new_full_chinese_unique_paragraphs'] == 422
for anchor in local_ids & old_c_context.keys():
    assert old_c_context[anchor]['zh_critical'] == paragraphs[anchor]['zh_critical']
report = {
    'status': 'bounded-mechanical-checks-passed; no-literary-acceptance',
    'reviewer_task_id': identities[0]['record']['thread_id'],
    'direct_P_declared_inputs_verified': len(handoff['input_locks']) + len(handoff['additional_inputs']) + 1,
    'direct_P_outputs_verified': len(handoff['outputs']),
    'unique_input_files_verified': len(locks),
    'row_overrides_verified': len(delta['row_overrides']), 'additional_S2_english': 1,
    'base_map_overrides_verified': len(delta['base_map_overrides']),
    'prose_spans_verified': len(delta['prose_span_overrides']),
    'unresolved_slots_verified': null_fields,
    'bounded_literal_scan_counts': {k:len(v) for k,v in hits.items()},
    'R5_1258_override_and_1260_chariot_fields_unchanged': True,
    'R6_other_shared_idioms_unchanged': True,
    'source_binding': delta['source_binding'],
    'checks': checks,
    'scope_limit': 'Only frozen input bytes, exact old values, pointers, source anchors and bounded literal class coverage. No corpus transformation, no standard-code edits, no full M2/M3 assembly or acceptance.'
}
scope = {
    'reviewer_task_id': identities[0]['record']['thread_id'],
    'newly_read_by_this_C_unique_paragraphs': len(all_ids),
    'P_local_context_reread_count': len(local_ids),
    'additional_neighbour_paragraphs_excluding_duplicates': len(extra_ids-local_ids),
    'overlap_of_P49_with_old_C422': len(local_ids & old_c_context.keys()),
    'P49_outside_old_C422': sorted(local_ids-old_c_context.keys()),
    'paragraph_ids': sorted(all_ids),
    'additional_neighbour_ids': sorted(extra_ids-local_ids),
    'new_actual_english_reviewed': 19,
    'interrupted_C_inherited': {
        'task_id': '01a114d2-279f-7a91-82e8-24f67960f7e0',
        'status': 'unfrozen-stopped-draft; not-completed-C-or-accepted',
        'actual_read_unique_paragraphs': 82,
        'current_C_reread_of_prior': len(all_ids),
        'inherited_not_reread_ids': sorted(set(prior_context)-all_ids),
        'all_prior_context_matches_current_B571': True
    },
    'old_chain_inherited_scope': {'original_P': '01a1147c-70bc-73a2-8f5c-a96def4f3ae1', 'original_C': '01a114a3-3345-7a92-a236-7ffe3550cf01', 'original_A': '01a0b8cd-4168-7bb2-a7fd-afa33b150d85', 'target_rows':6158, 'English_literal_groups':5174, 'old_C_Chinese_paragraphs':422, 'headings':27},
    'not_claimed': ['fresh reading of full inherited maps or novel', 'new external website verification', 'five unresolved Chinese components resolved', 'formal projection or acceptance'],
    'substantive_findings': ['R6-986: conditional fighting-strength relation still needs explicit non-assertive English modality'],
    'finding_1953_disposition': 'supported after adjacent-unit evidence 1952P62 confirms public scorn already occurred; no forced future rewrite'
}
for name, obj in [('input-verification.json', {'identities': identities, 'input_locks': list(locks.values()), 'scope': 'Original 29 P/base frozen inputs reverified plus 7 stopped-C preserved inputs and original short task. Own and P logs use first identity events only; stopped au log is hash-locked for selected event evidence, not claimed fully read.'}), ('mechanical-checks.json', report), ('review-scope.json', scope)]:
    (JOB/name).write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
(JOB/'reviewed-context.jsonl').write_text(''.join(json.dumps(paragraphs[a], ensure_ascii=False)+'\n' for a in sorted(all_ids)), encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k != 'checks'}, ensure_ascii=False, indent=2))
print(json.dumps({k:v for k,v in scope.items() if k not in ['paragraph_ids','additional_neighbour_ids']}, ensure_ascii=False, indent=2))
