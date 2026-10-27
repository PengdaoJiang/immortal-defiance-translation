"""Read-only checks for the five reviewed changes; emits evidence, never assembles tables."""
from pathlib import Path
import hashlib
import json

root = Path('.')
job = Path(__file__).resolve().parent
p = root / 'build/cli-construction/m3-0080-local-followup-producer-20261007-h/job-01'
load = lambda f: json.loads(f.read_text(encoding='utf-8-sig'))
rows = lambda f: [json.loads(x) for x in f.read_text(encoding='utf-8-sig').splitlines()]
digest = lambda f: hashlib.sha256(f.read_bytes()).hexdigest().upper()
verified = {}

def check_hash(f, expected):
    actual = digest(f)
    assert actual == expected, str(f)
    verified[f.relative_to(root).as_posix()] = actual

check_hash(p / 'handoff-locks.json', 'D68C595BFB8A06AA298F8DD01906DFD0725A885C0A4456A885942F89D17C1AEE')
lock = load(p / 'handoff-locks.json')
for entry in lock['outputs']:
    check_hash(p / entry['path'], entry['sha256'])
inputs = load(p / 'input-locks.json')['inputs']
assert lock['input_artifacts'] == inputs
for entry in inputs:
    check_hash(root / entry['path'], entry['sha256'])

with (job / 'stdout.jsonl').open(encoding='utf-8-sig') as f:
    identity = json.loads(f.readline())
assert identity == {'type': 'thread.started', 'thread_id': '01a11415-75be-72b0-b870-9898cc720330'}
d = load(p / 'precise-delta.json')
assert d['producer_task_id'] == '01a1140d-01d5-7872-b896-d4a11a3e9f7e'
base = root / d['base_directory']
use_rows = rows(base / 'use-delta.jsonl')
uses = {x['delta_id']: x for x in use_rows}
assert len(use_rows) == len(uses) == 487
changes = {x['selector']['delta_id']: x for x in d['use_delta_replacements']}
assert len(changes) == len(d['use_delta_replacements']) == 8
allowed = {'D0337': {'english'}, 'D0424': {'english', 'span_0_based', 'surface', 'role', 'note'},
           'D0503': {'note'}, 'D0504': {'note'}, 'D0505': {'note'}, 'D0532': {'note'},
           'D0041': {'role'}, 'D0012': {'role'}}
assert set(changes) == set(allowed)
for key, change in changes.items():
    assert uses[key] == change['before']
    assert set(change['before']) == set(change['after'])
    assert {k for k in change['before'] if change['before'][k] != change['after'][k]} == allowed[key]
selected = lambda key: changes[key]['after'] if key in changes else uses[key]
for key, expected in d['explicit_unchanged'].items():
    assert uses[key] == selected(key) == expected

batch_ranges = [[(389,54,56), (390,45,50), (1078,14,17)],
                [(1160,2,6), (1248,1,16), (1915,52,57), (266,36,42)]]
batches = [[f'SU-{u:06d}-P{n:04d}' for u,a,b in group for n in range(a,b+1)] for group in batch_ranges]
reviewed = set(sum(batches, []))
incidental = {'SU-000001-P0001'}
source = root / 'build/cli-construction/root-m3-read-source-20261007-a/build/manifests/paragraphs.jsonl'
paragraphs = {}
for line in source.open(encoding='utf-8-sig'):
    row = json.loads(line)
    if row['paragraph_id'] in reviewed | incidental:
        paragraphs[row['paragraph_id']] = row
assert len(reviewed) == 47 and len(paragraphs) == 48
for row in paragraphs.values():
    assert hashlib.sha256(row['zh_critical'].encode('utf-8')).hexdigest().upper() == row['critical_sha256']
for key in set(changes) | set(d['explicit_unchanged']):
    x = selected(key)
    para = paragraphs[x['anchor']]
    a,b = x['span_0_based']
    assert para['zh_critical'][a:b] == x['surface'] and para['critical_sha256'] == x['paragraph_sha256']
    for other in uses:
        y = selected(other)
        if other != key and y['anchor'] == x['anchor']:
            c,e = y['span_0_based']
            assert b <= c or e <= a, (key, other)

items_rows = rows(base / 'item-decisions.jsonl')
items = {x['item_id']: x for x in items_rows}
assert len(items_rows) == len(items) == 280
assert len(d['item_override_replacements']) == 3 and len(d['item_field_replacements']) == 2
overrides = {}
for c in d['item_override_replacements']:
    assert c['field'] == 'local_use_overrides'
    key = c['member_selector']['delta_id']
    matches = [v for v in items[c['item_id']][c['field']] if v['delta_id'] == key]
    assert matches == [c['before']]
    overrides[(c['item_id'],key)] = c['after']
linked = 0
for item_id,item in items.items():
    for v in item.get('local_use_overrides', []):
        if v.get('delta_id') in changes:
            final = overrides.get((item_id,v['delta_id']), v)
            assert all(selected(v['delta_id'])[k] == value for k,value in final.items())
            linked += 1
assert linked == 9
assert {tuple(c['field_path']) for c in d['item_field_replacements']} == {('local_relationship_scope',), ('six_tests','ecological_niche')}
for c in d['item_field_replacements']:
    assert c['item_id'] == 'NOM-002159'
    value = items[c['item_id']]
    for k in c['field_path']:
        value = value[k]
    assert value == c['before']
assert d['item_field_replacements'][1]['after'].endswith(d['item_field_replacements'][0]['after'])
assert len(d['text_replacements']) == 2
for c in d['text_replacements']:
    assert (base / c['file']).read_text(encoding='utf-8-sig').count(c['before']) == c['expected_occurrences'] == 1

coverage = rows(base / 'coverage-map.jsonl')
assert len(coverage) == 553
assert {x['selected_delta_id'] for x in coverage} == set(uses)
nested = [0,0]
for row in coverage:
    for i,x in enumerate((uses[row['selected_delta_id']], selected(row['selected_delta_id']))):
        a,b = row['span_0_based']; c,e = x['span_0_based']
        assert row['anchor'] == x['anchor'] and c <= a < b <= e
        nested[i] += [a,b] != [c,e]
assert nested == [66,67]
for row in d['coverage']['assert_original_records']:
    assert coverage.count(row) == 1
assert len(d['punctuation']) == 2
for bound in d['punctuation']:
    x = selected(bound['delta_id']); a,b = bound['boundary_span_0_based']
    assert x['span_0_based'] == bound['lexical_span_0_based'] and x['span_0_based'][1] == a
    assert paragraphs[x['anchor']]['zh_critical'][a:b] == bound['boundary_surface']
    assert x['english'].endswith(bound['english_terminal'])
x = selected('D0424')
assert paragraphs[x['anchor']]['zh_critical'][20:21] == '，'
assert paragraphs[x['anchor']]['zh_critical'][33:34] == '”'
assert selected('D0423')['span_0_based'] == [12,17] and x['span_0_based'] == [21,32]

print(json.dumps({
    'counter_task_id': identity['thread_id'], 'input_hashes': verified,
    'checks': {'direct_inputs': len(inputs), 'producer_output_files': len(lock['outputs']),
               'use_changes': 8, 'english_changes': 2, 'explanation_only_use_changes': 6,
               'override_changes': 3, 'affected_override_links': linked, 'item_note_sync': 2,
               'prose_sync': 2, 'boundary_punctuation': 2, 'overlap_conflicts': 0,
               'base_choices_untouched': 280, 'selected_uses_retained': 487,
               'coverage_records_retained': 553, 'nested_before_after': nested},
    'actual_reading': {'related_complete_paragraphs': 47, 'incidental_complete_paragraphs': 1,
                       'total_distinct_complete_paragraphs': 48, 'independent_headings': 0,
                       'batches': [[{'anchor':a,'sha256':paragraphs[a]['critical_sha256']} for a in b] for b in batches],
                       'incidental': [{'anchor':a,'sha256':paragraphs[a]['critical_sha256']} for a in sorted(incidental)],
                       'remaining_required_paragraphs': []},
    'limit': 'Read-only local consistency checks; literary judgments are in counter-review.md. No full-table assembly or formal package QA. Reading counts are the reviewer’s recorded scope, not inferred by code.'
}, ensure_ascii=False, indent=2))
