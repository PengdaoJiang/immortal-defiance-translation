"""Bounded read-only input/overlay checks; output only to this unfrozen job."""
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
BG = ROOT / 'build/cli-construction/m3-bounded-closeout-20261007-bg/job-01'
AX = ROOT / 'build/cli-construction/m3-resume-review-rework-20261007-ax/job-05'
EXPECTED_SELF = '01a11586-e814-7060-9e98-2a826ad510c0'


def sha(data):
    return hashlib.sha256(data).hexdigest().upper()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def write_json(name, obj):
    assert not (JOB / 'handoff-locks.json').exists(), 'frozen job'
    (JOB / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


assert JOB == ROOT / 'build/cli-construction/m3-final-clause-counters-20261007-bi/job-01'
assert not (JOB / 'handoff-locks.json').exists(), 'frozen job'
identity_raw = (JOB / 'stdout.jsonl').read_bytes().splitlines()[0]
identity = json.loads(identity_raw)
assert identity == {'type': 'thread.started', 'thread_id': EXPECTED_SELF}
handoff_sha = '8F17F4EC2C27A6AC9076B62499C97BB92A8D4E3C7A42753EDD9702F306F6642F'
assert sha((BG / 'handoff-locks.json').read_bytes()) == handoff_sha
p = read_json(BG / 'handoff-locks.json')
assert p['task_id'] == '01a11577-a35a-7221-9dc5-cccbc6a1bcd0'
p_identity_raw = (BG / 'stdout.jsonl').read_bytes().splitlines()[0]
assert json.loads(p_identity_raw) == p['identity_basis']['event']
assert sha(p_identity_raw) == p['identity_basis']['sha256_without_line_ending']
assert p['task_id'] != EXPECTED_SELF
records = {}


def verify_record(path, expected, expected_bytes=None):
    data = path.read_bytes()
    actual = sha(data)
    assert actual == expected, (str(path), actual, expected)
    if expected_bytes is not None:
        assert len(data) == expected_bytes
    rel = path.relative_to(ROOT).as_posix()
    record = {'path': rel, 'sha256': actual, 'bytes': len(data)}
    assert rel not in records or records[rel] == record
    records[rel] = record


verify_record(BG / 'handoff-locks.json', handoff_sha)
for r in p['inputs']:
    verify_record(ROOT / r['path'], r['sha256'], r['bytes'])
for r in p['outputs']:
    verify_record(BG / r['path'], r['sha256'], r['bytes'])
assert read_json(BG / 'input-locks.json')['inputs'] == p['inputs']
assert sha((BG / 'producer.md').read_bytes()) == 'BA5ABA83270CB23CA08D848546D679AA618DECF636B9E50C4A51FE2A1963AE82'
assert sha((BG / 'precise-delta.json').read_bytes()) == 'BA4611CE28FE17855597E2E9EA48EA3D7B2B0334CD85A6EA37F4B99930A6FE50'
delta = read_json(BG / 'precise-delta.json')
assert len(delta['edits']) == 2
assert delta['precedence_high_to_low'] == p['effective_whole']['precedence_high_to_low']
e1, e2 = delta['edits']
assert e1['file'] == (AX / 'precise-delta.json').relative_to(ROOT).as_posix()
assert e2['file'] == (AX / 'producer.md').relative_to(ROOT).as_posix()
for edit in delta['edits']:
    verify_record(ROOT / edit['file'], edit['file_sha256'])
base = read_json(AX / 'precise-delta.json')
composed = copy.deepcopy(base)
assert e1['selector']['pointer'] == '/deltas/3/uses/3/referent'
target = base['deltas'][3]['uses'][3]
assert target['referent'] == e1['old'] == '王林是其受恩对象'
assert e1['new'] == '王林是施恩者；老者是受恩并向王林拜谢的人，正以“恩公”呼告他。'
matches = [u for d in base['deltas'] for u in d['uses']
           if all(u[k] == e1['selector'][k] for k in ('anchor', 'surface', 'occurrence'))]
assert len(matches) == e1['selector']['expected_match_count'] == 1
composed['deltas'][3]['uses'][3]['referent'] = e1['new']


def changes(a, b, pointer=''):
    if isinstance(a, dict) and isinstance(b, dict):
        assert a.keys() == b.keys()
        return [x for k in a for x in changes(a[k], b[k], pointer + '/' + k)]
    if isinstance(a, list) and isinstance(b, list):
        assert len(a) == len(b)
        return [x for i, (v, w) in enumerate(zip(a, b)) for x in changes(v, w, pointer + '/' + str(i))]
    return [] if a == b else [pointer]


assert changes(base, composed) == [e1['selector']['pointer']]
uses = [u for d in base['deltas'] for u in d['uses']]
assert len(uses) == 51
for before, after in zip(uses, [u for d in composed['deltas'] for u in d['uses']]):
    for field in ('english', 'voice', 'source_lock'):
        assert before[field] == after[field]
assert target['english'] == e1['unchanged_assertions']['english'] == 'Benefactor!'
assert target['voice'] == e1['unchanged_assertions']['voice'] == '当年获救的老者颤声呼告'
assert target['source_lock']['span_0_based'] == e1['unchanged_assertions']['source_span_0_based_end_exclusive'] == [3, 6]
md = (AX / 'producer.md').read_bytes()
old, new = e2['old'].encode('utf-8'), e2['new'].encode('utf-8')
assert e2['selector']['line_1_based'] == 43
assert md.splitlines()[42] == old
assert md.count(old) == e2['selector']['expected_match_count'] == 1
assert e2['new'] == e2['old'].replace('三音节', '四音节')
md_composed = md.replace(old, new)
assert [i+1 for i, (a, b) in enumerate(zip(md.splitlines(), md_composed.splitlines())) if a != b] == [43]
assert sha(md_composed) == read_json(BG / 'verification.json')['composed_markdown_sha256_in_memory']
assert p['source_binding'] == base['source_binding'] == read_json(BG / 'input-locks.json')['source_binding']
snapshot = read_json(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
assert snapshot['chinese_projection_sha256'] == p['source_binding']['chinese_projection_sha256']
ids = [f'SU-001479-P{i:04}' for i in range(3, 10)]
local_raw = (AX / 'local-source-lock.jsonl').read_bytes().splitlines(keepends=True)
selected = [line for line in local_raw if json.loads(line)['paragraph_id'] in ids]
rows = {json.loads(line)['paragraph_id']: json.loads(line) for line in selected}
assert list(rows) == ids
manifest_rows = {}
with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig') as handle:
    for line in handle:
        if 'SU-001479-' in line:
            row = json.loads(line)
            if row['paragraph_id'] in ids:
                manifest_rows[row['paragraph_id']] = row
assert rows == manifest_rows
critical_matches = {pid: [] for pid in ids}
text_to_id = {row['zh_critical']: pid for pid, row in rows.items()}
assert len(text_to_id) == 7
with (ROOT / 'build/zh-critical.txt').open(encoding='utf-8-sig') as handle:
    for n, line in enumerate(handle, 1):
        text = line.rstrip('\r\n')
        if text in text_to_id:
            critical_matches[text_to_id[text]].append(n)
assert all(len(v) == 1 for v in critical_matches.values())
physical_lines = [critical_matches[pid][0] for pid in ids]
assert physical_lines == list(range(physical_lines[0], physical_lines[0] + 7))
source = rows[target['anchor']]['zh_critical']
assert sha(source.encode('utf-8')) == target['source_lock']['text_sha256'] == e1['unchanged_assertions']['source_text_sha256']
assert source[3:6] == '恩公！' and source.count('恩公！') == 1
assert source[17:19] == '王林'
assert sha(local_raw[target['source_lock']['line']-1].rstrip(b'\r\n')) == target['source_lock']['line_sha256']
map_path = ROOT / base['files']['map9']
verify_record(map_path, '84384C3A4197762192404CE8DC587026D2CEA2A05C2932CE742665E785B57F90')
map_line = map_path.read_bytes().splitlines()[775]
assert sha(map_line) == 'BBF69CF05E22156015395033929C23DD29DEF53D08B332F9B8D515EF9594807F'
map_row = json.loads(map_line)
assert map_row['span_0_based'] == [17, 19] and map_row['surface'] == '王林'
write_json('input-locks.json', {
    'task_id': EXPECTED_SELF, 'role': 'counter-reviewer', 'stage': 'M3',
    'identity_basis': {'path': (JOB / 'stdout.jsonl').relative_to(ROOT).as_posix(), 'line_1_based': 1,
                       'event': identity, 'sha256_without_line_ending': sha(identity_raw)},
    'input_base': ROOT.as_posix(), 'inputs': list(records.values()),
    'source_binding': p['source_binding'],
    'scope_limit': 'Hashes are byte verification, not full literary rereading of each file; source and reading limits are in counter-review.md.'})
(JOB / 'source-context.jsonl').write_bytes(b''.join(selected))
write_json('verification.json', {
    'task_id': EXPECTED_SELF, 'result': 'passed', 'unique_input_files_checked': len(records),
    'direct_producer_inputs_checked': len(p['inputs']), 'direct_producer_outputs_checked': len(p['outputs']),
    'producer_handoff_matches_dispatch': True, 'edit_count': 2, 'selector_match_counts': [1, 1],
    'json_changed_pointers': changes(base, composed), 'markdown_changed_lines': [43],
    'markdown_change': '三音节→四音节 only', 'all_51_english_voice_source_locks_unchanged': True,
    'seven_complete_paragraphs_equal_manifest_and_critical_lines': ids,
    'critical_text_physical_lines': physical_lines,
    'source_line_metadata': [rows[pid]['source_line'] for pid in ids],
    'verifier_correction': 'Initial run mistakenly treated manifest source_line as generated critical-text physical line; stopped before output. Final check matches each whole paragraph uniquely and verifies contiguous order; no input changed.',
    'target_span': [3, 6], 'distinct_narrative_name_span': [17, 19],
    'composed_markdown_sha256_in_memory': sha(md_composed),
    'source_context_sha256': sha(b''.join(selected)),
    'scope_limit': 'Finite hashes, selectors, seven paragraphs and overlay checks. No literary re-review of 51 uses, full projection computation, table installation or formal M3 QA.'})
print(json.dumps({'result': 'passed', 'inputs': len(records), 'edits': 2, 'source_paragraphs': 7}, ensure_ascii=False))
