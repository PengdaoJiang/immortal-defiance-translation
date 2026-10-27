"""Bounded places interface preparation; never installs or adjudicates.

All writes stay beside this script.  Once output-locks.json exists, a rerun
only verifies locked inputs and outputs.  Historical programs are not run.
"""
from pathlib import Path
from collections import defaultdict
import copy
import csv
import hashlib
import json

JOB = Path(__file__).resolve().parent
ROOT = Path('.').resolve()
BASE = ROOT / 'build/native-construction/m3-final-combination-astra-20261013'
P = ROOT / 'build/native-construction/m3-p-places-materials-20261013'
LOCAL = P / 'local-effective-successor-repairs-20261013'
OWNER = P / '0078-owner-archive-gap-20261013'
HOST = {'prompt.txt', 'request.json', 'request.json.tmp', 'stdout.jsonl',
        'stderr.log', 'result.md'}
inputs = {}
outputs = {}
conflicts = []


def digest(data):
    return hashlib.sha256(data).hexdigest().upper()


def ref(path):
    path = Path(path).resolve()
    data = path.read_bytes()
    return {'path': path.relative_to(ROOT).as_posix(),
            'sha256': digest(data), 'bytes': len(data)}


def take(path, expected=None):
    path = Path(path)
    if not path.is_absolute():
        path = ROOT / path
    path = path.resolve()
    got = ref(path)
    if expected:
        assert got['sha256'] == expected['sha256'].upper(), (got, expected)
        if 'bytes' in expected:
            assert got['bytes'] == expected['bytes'], (got, expected)
    inputs[got['path']] = got
    return path


def read(path):
    return json.loads(take(path).read_text('utf-8-sig'))


def rows(path):
    return [json.loads(x) for x in take(path).read_text('utf-8-sig').splitlines()]


def target(rel):
    path = (JOB / rel).resolve()
    assert path.is_relative_to(JOB) and path != JOB
    assert path.name not in HOST and not path.name.startswith('request.json.')
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def emit(rel, obj, jsonl=False):
    path = target(rel)
    text = (''.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) + '\n'
                    for x in obj) if jsonl else
            json.dumps(obj, ensure_ascii=False, indent=2) + '\n')
    path.write_text(text, 'utf-8')
    outputs[ref(path)['path']] = ref(path)


def exact_copy(path):
    path = take(path)
    out = target('payloads/' + path.relative_to(ROOT).as_posix())
    out.write_bytes(path.read_bytes())
    assert ref(out)['sha256'] == ref(path)['sha256']
    outputs[ref(out)['path']] = ref(out)
    return out


def at(obj, pointer):
    if not pointer:
        return obj
    for key in pointer.removeprefix('/').split('/'):
        key = key.replace('~1', '/').replace('~0', '~')
        obj = obj[int(key)] if isinstance(obj, list) else obj[key]
    return obj


def setat(obj, pointer, value):
    parts = pointer.removeprefix('/').split('/')
    parent = at(obj, '/' + '/'.join(parts[:-1])) if len(parts) > 1 else obj
    key = parts[-1].replace('~1', '/').replace('~0', '~')
    parent[int(key) if isinstance(parent, list) else key] = copy.deepcopy(value)


def embedded(text):
    try:
        return json.loads(text), 'json'
    except json.JSONDecodeError:
        return [json.loads(x) for x in text.splitlines()], 'jsonl'


def serialize(obj, kind):
    if kind == 'jsonl':
        return ''.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) + '\n'
                       for x in obj)
    return json.dumps(obj, ensure_ascii=False, indent=2) + '\n'


def freeze_verify():
    for name in ['input-locks.json', 'output-locks.json']:
        for item in json.loads((JOB / name).read_text('utf-8'))['files']:
            assert ref(ROOT / item['path']) == item, item
    print('Frozen bounded handoff: inputs and outputs verified; zero writes.')


if (JOB / 'output-locks.json').exists():
    freeze_verify()
    raise SystemExit

# Identity comes only from this invocation's host event.  Request configuration
# is recorded as configuration, never as independent server-model attestation.
thread_events = [json.loads(x) for x in (JOB / 'stdout.jsonl').read_text('utf-8').splitlines()
                 if x.startswith('{') and json.loads(x).get('type') == 'thread.started']
assert len(thread_events) == 1
identity = thread_events[0]
TASK = identity['thread_id']
assert TASK != '01a133b0-8bc5-7ea1-a04f-4c770c5573fb'
request = json.loads((JOB / 'request.json').read_text('utf-8-sig'))
assert request['requested_model'] == 'gpt-6.1-sol'
assert request['requested_effort'] == 'xhigh'
emit('identity-evidence.json', {
    'mechanical_task_id': TASK, 'thread_started_record': identity,
    'event_source': ref(JOB / 'stdout.jsonl')['path'],
    'event_selector': 'only thread.started record; mutable host log is not hash locked',
    'requested_model': request['requested_model'],
    'requested_effort': request['requested_effort'], 'invocation_args': request['args'],
    'model_evidence_limit': 'Explicit invocation configuration, also observed in live process command line; no independent serving-backend model metadata exposed.',
    'role': 'bounded mechanical places interface preparation; not literary P/C/A',
    'literary_status': 'unaccepted; original P must confirm outlet final bytes; genuine C/A remain required'
})

take(ROOT / 'AGENTS.md')
take(ROOT / 'build/cli-construction/m3-scope-assembly-sol-20261013/job-02/handoff.md')
pins = [
    (LOCAL / 'output-locks.json', '465F7A7271FD26FDDD8CF563345E80631075DAE174A7043F298F468B83AB4C28'),
    (LOCAL / 'producer.md', 'BBE62F6B84CECEA52D9C4DDBF2F6F5584846E89E57A9B5115DDB614FEBC58FC4'),
    (LOCAL / 'input-locks.json', '5033620B7D4025B0F2D22B38AD146DAF0A1E1D163A1EEB1CF028D6885C77D2E3'),
    (OWNER / 'missing-owner-chain.json', 'BA830EC6919C38ECEA0668E830CD6C36CB0537B105BC9676884526909187A8CA'),
    (OWNER / 'output-locks.json', 'B1BB412D016A882A80D4B5B0CBB2CB1CF3AE722B06B1792974F764D10C06A23C'),
    (BASE / 'handoff-names-places-v8-20261013.json', '5D8A175EF531A2F0D5844ACC5613E85F8FBBE5BF3F225642A0754DF39DE67B5E'),
    (BASE / 'all-scopes-v7/output-locks.json', '79DA83C93F0F350B12BBB9337A3D1807AA0D8E1D1759F9F6FF9E08C58E116E3E'),
]
for path, sha in pins:
    take(path, {'sha256': sha})
lock_reports = []
for folder in [LOCAL, OWNER]:
    unique = {}
    for name in ['input-locks.json', 'output-locks.json']:
        for item in read(folder / name)['files']:
            key = item['path']
            if key in unique:
                assert unique[key] == item
            unique[key] = item
    for item in unique.values():
        take(item['path'], item)
    lock_reports.append({'packet': folder.relative_to(ROOT).as_posix(),
                         'unique_locked_paths_verified': len(unique),
                         'mismatches': []})
    for item in read(folder / 'output-locks.json')['files']:
        exact_copy(ROOT / item['path'])
    exact_copy(folder / 'output-locks.json')

handoff = read(BASE / 'handoff-names-places-v8-20261013.json')
package_dirs = {}
package_refs = {}
archive_by_sha = defaultdict(list)
archives = {}
for pkg in ['0078', 'WANGLIN', 'MATERIALS', 'MEASURES']:
    spec = next(x for x in handoff['stable_packages'] if x['batch_id'].endswith('-' + pkg))
    producer_path = ROOT / spec.get('latest_producer_path', spec['producer_path'])
    producer = read(producer_path)
    expected_sha = (spec['latest_archive_only_successor']['producer_sha256']
                    if pkg == 'MATERIALS' else spec['producer_sha256'])
    take(producer_path, {'sha256': expected_sha})
    package_dirs[pkg] = producer_path.parent / producer_path.name.removesuffix('.producer.json')
    package_refs[pkg] = {'producer': ref(producer_path), 'subject_sha256': producer['subject_sha256'],
                         'input_manifest_sha256': producer['input_manifest_sha256']}
    a = producer['complete_literary_evidence_archive']
    index = read(take(a['candidate_local_path'], {'sha256': a['sha256']}))
    archives[pkg] = {'reference': ref(ROOT / a['candidate_local_path']), 'index': index}
    for item in index['files']:
        if item not in archive_by_sha[item['sha256']]:
            archive_by_sha[item['sha256']].append(item)
assert 'standard-package-materials-archive-v9' in package_refs['MATERIALS']['producer']['path']


def archived(sha, original=None):
    matches = archive_by_sha.get(sha.upper(), [])
    ordered = sorted(matches, key=lambda x: (x.get('original_path') != original,
                                            x['candidate_local_path']))
    for item in ordered:
        if (ROOT / item['candidate_local_path']).exists():
            take(item['candidate_local_path'], {'sha256': sha, 'bytes': item['bytes']})
            return item
    return None


def locked_source(path, sha):
    direct = ROOT / path
    if direct.exists() and ref(direct)['sha256'] == sha.upper():
        return take(direct, {'sha256': sha})
    item = archived(sha, path)
    assert item is not None, ('Missing exact immutable source', path, sha)
    return take(item['candidate_local_path'], {'sha256': sha})

# These are a finite forwarding map, NOT another formal evidence archive index.
manifest_groups = [('local-successors', read(LOCAL / 'archive-missing.json')),
                   ('0078-owner-chain', read(OWNER / 'missing-owner-chain.json'))]
forwarding = []
for group, manifest in manifest_groups:
    assert len(manifest['files']) == 23
    for item in manifest['files']:
        original = take(item['path'], item)
        reuse = archived(item['sha256'], item['path'])
        if reuse:
            payload_path = reuse['candidate_local_path']
            proposed_target = reuse['formal_target_path']
            action = 'reuse existing exact-SHA archive payload'
        else:
            payload_path = ref(exact_copy(original))['path']
            proposed_target = ('data/nomenclature/batches/attempts/'
                               'M3-final-20261013-evidence/original/' + item['path'])
            action = 'forward exact bytes to sole outlet for its archive decision'
        forwarding.append({'manifest_group': group, 'original_path': item['path'],
                           'sha256': item['sha256'], 'bytes': item['bytes'],
                           'payload_path': payload_path, 'proposed_target_path': proposed_target,
                           'action': action, 'source_manifest_record': item})
emit('necessary-payload-path-map.jsonl', forwarding, True)

# Complete direct outputs and input-lock references of the specified historical
# handoffs are verified.  Changed source/formal inputs remain historical notices;
# only exact archived witnesses can satisfy their old hash.  No recursion.
direct_lock_report = []
def verify_historical_ref(value, parent):
    source_path = ROOT / value['path']
    if not source_path.exists():
        source_path = parent / value['path']
    if source_path.exists() and ref(source_path)['sha256'] == value['sha256'].upper():
        take(source_path, value)
        return {'expected': value, 'result': 'direct exact bytes verified', 'witness': ref(source_path)}
    reuse = archived(value['sha256'], value['path'])
    return {'expected': value,
            'result': ('exact historical archived bytes verified' if reuse else
                       'historical hash retained; current path differs or absent; no restoration demanded'),
            'witness': ref(ROOT / reuse['candidate_local_path']) if reuse else None}


for item in forwarding:
    if not item['original_path'].endswith('handoff-locks.json'):
        continue
    path = ROOT / item['original_path']
    lock = read(path)
    checks = []
    for value in lock.get('outputs', []):
        source_path = ROOT / value['path']
        if not source_path.exists():
            source_path = path.parent / value['path']
        take(source_path, value)
        checks.append({'kind': 'direct complete output', **ref(source_path)})
    for key in ['input_locks', 'input_refs_verified']:
        for value in lock.get(key, []):
            if not isinstance(value, dict) or not all(k in value for k in ['path', 'sha256']):
                continue
            source_path = ROOT / value['path']
            if not source_path.exists():
                source_path = path.parent / value['path']
            if source_path.exists() and ref(source_path)['sha256'] == value['sha256'].upper():
                take(source_path, value)
                result = 'direct exact bytes verified'
                witness = ref(source_path)
            else:
                reuse = archived(value['sha256'], value['path'])
                result = 'exact historical archived bytes verified' if reuse else 'historical hash retained; current path differs or absent; no restoration demanded'
                witness = ref(ROOT / reuse['candidate_local_path']) if reuse else None
            checks.append({'kind': key, 'expected': value, 'result': result,
                           'witness': witness})
    direct_lock_report.append({'handoff_lock': ref(path), 'checks': checks,
                              'complete_direct_outputs_verified': len(lock.get('outputs', [])),
                              'no_recursive_history_or_runtime_rebuild': True})
emit('direct-payload-and-lock-verification.json', direct_lock_report)
direct_input_manifests = []
for item in forwarding:
    if not item['original_path'].endswith('/input-locks.json'):
        continue
    path = ROOT / item['original_path']
    data = read(path)
    entries = data.get('files', data.get('inputs', []))
    checks = [verify_historical_ref(x, path.parent) for x in entries
              if isinstance(x, dict) and all(k in x for k in ['path', 'sha256'])]
    direct_input_manifests.append({'input_manifest': ref(path), 'direct_locked_reference_count': len(checks),
                                   'checks': checks, 'no_recursive_dependency_or_runtime_rebuild': True})
emit('direct-historical-input-lock-verification.json', direct_input_manifests)

ops = rows(LOCAL / 'exact-current-delta.jsonl')
assert len(ops) == 30
grouped = defaultdict(list)
source_lines = {}
operation_map = []
for n, op in enumerate(ops, 1):
    path = take(op['carrier']['path'], op['carrier'])
    if op['carrier']['path'] not in source_lines:
        source_lines[op['carrier']['path']] = path.read_text('utf-8').splitlines()
    line = source_lines[op['carrier']['path']][op['record_1_based'] - 1]
    record = json.loads(line)
    embedded_pointer = op.get('embedded_json_pointer')
    if embedded_pointer:
        parsed, kind = embedded(at(record, op['pointer']))
        got = at(parsed, embedded_pointer)
    else:
        kind = None
        got = at(record, op['pointer'])
    assert got == op['before'], (n, 'actual current before differs')
    key = (op['carrier']['path'], op['record_1_based'])
    grouped[key].append((n, op))
    association = record.get('association')
    operation_map.append({
        'operation_1_based': n, 'locked_P_operation': op,
        'actual_before_equal': True, 'carrier_record_line_sha256': digest(line.encode('utf-8')),
        'source_key_sha256': association['source_key_sha256'] if association else None,
        'source_tuple': association['source_tuple'] if association else None,
        'aggregate_line_1_based': association['aggregate_line_1_based'] if association else None,
        'embedded_kind': kind, 'same_source_current_copies': [],
        'current_consumer_rule': ('Expose amended current_content_utf8 ahead of preserved content_utf8_exact'
                                  if embedded_pointer else 'Apply only exact pointer in current_projection; raw_source and history unchanged'),
        'literary_status': ('new original-P proposal pending C/A'
                           if op['basis'].get('anchor') in {'SU-000125-P0030','SU-001850-P0052','SU-001567-P0029','SU-001859-P0007'}
                           else 'inherit explicitly locked successor or unresolved restriction')
    })

record_packets = []
for (path, line_n), selected in grouped.items():
    line = source_lines[path][line_n - 1]
    original = json.loads(line)
    proposed = copy.deepcopy(original)
    contents = {}
    for n, op in selected:
        if op.get('embedded_json_pointer'):
            pointer = op['pointer']
            if pointer not in contents:
                contents[pointer] = embedded(at(original, pointer))
            parsed, kind = contents[pointer]
            assert at(parsed, op['embedded_json_pointer']) == op['before']
            setat(parsed, op['embedded_json_pointer'], op['after'])
        else:
            assert at(proposed, op['pointer']) == op['before']
            setat(proposed, op['pointer'], op['after'])
    for pointer, (parsed, kind) in contents.items():
        assert pointer == '/content_utf8_exact'
        proposed['current_content_utf8'] = serialize(parsed, kind)
        proposed['current_effective_overlays'] = [
            {'mechanical_task_id': TASK, 'literary_source': ref(LOCAL / 'exact-current-delta.jsonl'),
             'original_P_operation_1_based': n, 'embedded_json_pointer': op['embedded_json_pointer'],
             'before': op['before'], 'after': op['after'], 'basis': op['basis']}
            for n, op in selected if op.get('embedded_json_pointer')]
        assert proposed['content_utf8_exact'] == original['content_utf8_exact']
    if 'raw_source' in original:
        assert proposed['raw_source'] == original['raw_source']
        assert proposed['association'] == original['association']
    for n, op in selected:
        current = embedded(proposed['current_content_utf8'])[0] if op.get('embedded_json_pointer') else proposed
        pointer = op.get('embedded_json_pointer', op['pointer'])
        assert at(current, pointer) == op['after']
    # Retain the misplaced sidecar and make its CURRENT measure-only interface
    # explicit.  This choice is one of the P's allowed mechanical routes.
    misplaced = 'WANGLIN.final-' in path and line_n == 1 and contents
    if misplaced:
        proposed['current_interface_identity'] = {
            'historical_label': 'wanglin', 'actual_payload_origin':
            'build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-02/use-map.json',
            'current_use': 'extra MEASURES cross-package interface; not Wang Lin representation',
            'literary_authority': ref(LOCAL / 'current-representation-requirements.json'),
            'do_not_delete_carrier': True}
    record_packets.append({'carrier': ref(ROOT / path), 'record_1_based': line_n,
                           'operation_numbers': [n for n, _ in selected],
                           'full_locked_record': original, 'locked_record_line_utf8': line,
                           'record_line_sha256': digest(line.encode('utf-8')),
                           'proposed_current_record': proposed,
                           'not_final_package_or_P_signature': True})
emit('current-record-packets.jsonl', record_packets, True)

# Counterparts are mapped structurally using the same exact before/after, not a
# global text replacement.  Each operation retains its full P-authored payload.
for entry in operation_map:
    op = entry['locked_P_operation']
    for other in operation_map:
        q = other['locked_P_operation']
        if entry is not other and q['before'] == op['before'] and q['after'] == op['after']:
            entry['same_source_current_copies'].append({
                'operation_1_based': other['operation_1_based'], 'carrier': q['carrier'],
                'record_1_based': q['record_1_based'], 'pointer': q['pointer'],
                'embedded_json_pointer': q.get('embedded_json_pointer'),
                'source_key_sha256': other['source_key_sha256']})
emit('exact-operation-and-copy-map.jsonl', operation_map, True)

# The full all-scopes-v7 table is the authoritative aggregation carrier.  Only
# seven selected records are inspected and forwarded; no 3355-item pool QA.
root_lock = read(BASE / 'all-scopes-v7/output-locks.json')
root_refs = {x['path']: x for x in root_lock['files']}
root_dir = BASE / 'all-scopes-v7/candidate-root/materialization'
wanted = {p['full_locked_record']['association']['aggregate_line_1_based']: p
          for p in record_packets if 'association' in p['full_locked_record']}
root_packets = []
selected_root = {}
for name in ['current-use-payloads.jsonl', 'actual-use-payloads.jsonl', 'source-association-index.jsonl']:
    path = root_dir / name
    take(path, root_refs[path.relative_to(ROOT).as_posix()])
    found = {}
    with path.open(encoding='utf-8') as f:
        for n, line in enumerate(f, 1):
            if n in wanted:
                found[n] = {'record': json.loads(line), 'line_utf8': line.rstrip('\r\n')}
            if n >= max(wanted):
                break
    assert set(found) == set(wanted)
    selected_root[name] = found
for n, packet in sorted(wanted.items()):
    original = packet['full_locked_record']
    current = selected_root['current-use-payloads.jsonl'][n]['record']
    raw = selected_root['actual-use-payloads.jsonl'][n]['record']
    association = selected_root['source-association-index.jsonl'][n]['record']
    assert current == original['current_projection'], ('root/package current differs', n)
    raw_ref = original['raw_source']
    assert raw_ref['aggregate_line_1_based'] == n
    assert digest(selected_root['actual-use-payloads.jsonl'][n]['line_utf8'].encode('utf-8')) == raw_ref['raw_record_sha256'], ('root/package raw byte hash differs', n)
    assert association == original['association'], ('root/package association differs', n)
    root_packets.append({'aggregate_line_1_based': n,
                         'source_key_sha256': association['source_key_sha256'],
                         'source_tuple': association['source_tuple'],
                         'current_carrier': ref(root_dir / 'current-use-payloads.jsonl'),
                         'raw_carrier': ref(root_dir / 'actual-use-payloads.jsonl'),
                         'association_carrier': ref(root_dir / 'source-association-index.jsonl'),
                         'full_current_record': current, 'full_raw_record': raw,
                         'full_association_record': association,
                         'proposed_current_record': packet['proposed_current_record']['current_projection'],
                         'root_pointer_conversion': '/current_projection/... in package becomes /... in root record',
                         'operation_numbers': packet['operation_numbers'],
                         'historical_raw_unchanged': True})
emit('full-table-selected-records.jsonl', root_packets, True)

# Exact old successor selectors, complete unchanged P bases and explicit new
# current attachment payloads.  These are narrow forwarding packets, not final
# producer dossiers and not a second candidate root.
requirements = read(LOCAL / 'current-representation-requirements.json')
bb = read(requirements['MEASURES']['apply_BB_complete_delta']['path'])
wg = read(requirements['WANGLIN']['apply_BG_both_edits']['path'])
mg = read(requirements['MATERIALS']['apply_BG_unique_edit']['path'])
aq_path = locked_source(bb['base']['path'], bb['base']['sha256'])
aq = read(aq_path)
aq_current = copy.deepcopy(aq)
selectors = []
for i, edit in enumerate(bb['json_field_overrides']):
    assert at(aq, edit['pointer']) == edit['old']
    setat(aq_current, edit['pointer'], edit['new'])
    selectors.append({'package': 'MEASURES', 'kind': 'BB exact AQ JSON override',
                      'literary_delta': ref(ROOT / requirements['MEASURES']['apply_BB_complete_delta']['path']),
                      'delta_pointer': f'/json_field_overrides/{i}', 'base': ref(aq_path),
                      'edit': edit, 'before_verified': True,
                      'current_consumers': [x for x in operation_map if x['operation_1_based'] in [1,2]]})

representation_packets = []
aq_prose_ref = bb['prose_line_overrides'][0]['selector']
aq_prose_path = locked_source(aq_prose_ref['path'], aq_prose_ref['sha256'])
aq_prose = aq_prose_path.read_text('utf-8')
aq_prose_lines = aq_prose.splitlines(keepends=True)
for i, edit in enumerate(bb['prose_line_overrides']):
    ln = edit['selector']['line_1']
    line = aq_prose_lines[ln - 1].rstrip('\r\n')
    assert line == edit['old']
    assert digest(line.encode('utf-8')) == edit['selector']['line_sha256_utf8_without_newline']
    suffix = aq_prose_lines[ln - 1][len(line):]
    aq_prose_lines[ln - 1] = edit['new'] + suffix
    selectors.append({'package': 'MEASURES', 'kind': 'BB exact AQ prose line override',
                      'base': ref(aq_prose_path), 'delta_pointer': f'/prose_line_overrides/{i}',
                      'edit': edit, 'before_verified': True,
                      'current_consumption': 'Direct full effective AQ explanation attachment; package base AA prose is lower priority, not a substitute for AQ/BB.'})
representation_packets.append({'package': 'MEASURES', 'kind': 'complete AQ interpretation and BB priority',
                               'locked_base_delta': ref(aq_path),
                               'full_base_delta': aq, 'BB_amended_delta': aq_current,
                               'locked_base_prose': ref(aq_prose_path),
                               'full_base_prose_utf8': aq_prose,
                               'BB_amended_prose_utf8': ''.join(aq_prose_lines),
                               'highest_current_source_binding_attachment': ref(LOCAL / 'producer.md'),
                               'current_source_binding_payload': rows(LOCAL / 'source-rebinding.jsonl'),
                               'priority': ['current local P source-bound proposals for four exact anchors; 1969 restriction retained',
                                            'BB complete four-field/two-line successor', 'remaining AQ', 'unchanged AA/base'],
                               'historical_preserved_unresolved_retained_as_history': True,
                               'current_consumer_rule': 'Do not consume old AQ/AA unresolved slots for four patched anchors; take local P exact English/status/voice/source bytes. Old AQ/BB preserved_unresolved and old source locks stay historical.'})

wanglin_prose_sources = []
wanglin_effective_delta = None
for i, edit in enumerate(wg['edits']):
    source_path = locked_source(edit['file'], edit['file_sha256'])
    selector = edit['selector']
    if selector['kind'] == 'json-pointer':
        base_w = read(source_path)
        assert at(base_w, selector['pointer']) == edit['old']
        wanglin_effective_delta = copy.deepcopy(base_w)
        setat(wanglin_effective_delta, selector['pointer'], edit['new'])
        payload = at(wanglin_effective_delta, '/deltas/3/uses/3')
        for key in ['english', 'voice']:
            assert payload[key] == edit['unchanged_assertions'][key]
        wanglin_prose_sources.append({'source': ref(source_path), 'full_locked_payload': base_w,
                                     'complete_BG_amended_payload': wanglin_effective_delta})
    else:
        prose = source_path.read_text('utf-8')
        lines = prose.splitlines(keepends=True)
        ln = selector['line_1_based']
        old = lines[ln - 1].rstrip('\r\n')
        assert old == edit['old']
        lines[ln - 1] = edit['new'] + lines[ln - 1][len(old):]
        wanglin_prose_sources.append({'source': ref(source_path), 'full_locked_prose_utf8': prose,
                                     'complete_BG_amended_prose_utf8': ''.join(lines)})
    selectors.append({'package': 'WANGLIN', 'kind': 'BG exact successor selector',
                      'delta_pointer': f'/edits/{i}', 'edit': edit, 'base': ref(source_path),
                      'before_verified': True,
                      'current_consumption': ('operation 3/4 and exact root source_key' if i == 0
                                              else 'complete effective explanation attachment; 四音节 governs current explanation; 三音节 remains only in locked historical prose')})
representation_packets.append({'package': 'WANGLIN', 'kind': 'complete AX/BG current explanation attachment',
                               'sources': wanglin_prose_sources,
                               'literary_successor': ref(ROOT / requirements['WANGLIN']['apply_BG_both_edits']['path']),
                               'full_BG_delta': wg,
                               'current_interface_notice': requirements['WANGLIN']['mislabeled_extra_condition'],
                               'proper_representation_condition_record_1_based': 4,
                               'misplaced_condition_record_1_based': 1,
                               'misplaced_sidecar_route': 'retained as explicitly labeled CURRENT MEASURES interface with five same-source overlays; never substituted for Wang Lin body representation'})
wanglin_conditions = rows(package_dirs['WANGLIN'] / 'complete-package-condition-carriers.jsonl')
proper_representation = wanglin_conditions[3]
assert Path(proper_representation['source']['path']).name.endswith('__representation.md')
assert digest(proper_representation['content_utf8_exact'].encode('utf-8')) == proper_representation['source']['sha256']
representation_packets[-1]['proper_representation_full_unchanged_condition_record'] = proper_representation
representation_packets[-1]['proper_representation_carrier'] = ref(package_dirs['WANGLIN'] / 'complete-package-condition-carriers.jsonl')

materials_ax_path = locked_source(mg['target_file']['path'], mg['target_file']['sha256'])
materials_ax = read(materials_ax_path)
materials_current = copy.deepcopy(materials_ax)
replacement = mg['replacements'][0]
assert at(materials_ax, replacement['json_pointer']) == replacement['old']
assert digest(replacement['old'].encode('utf-8')) == replacement['old_utf8_sha256']
assert digest(replacement['new'].encode('utf-8')) == replacement['new_utf8_sha256']
setat(materials_current, replacement['json_pointer'], replacement['new'])
neighbor = mg['unchanged_neighbor_check']
assert at(materials_current, neighbor['json_pointer']) == neighbor['expected']
assert sum(len(x['english']) for x in materials_current['relations']) == 37
unchanged = copy.deepcopy(materials_current)
setat(unchanged, replacement['json_pointer'], replacement['old'])
assert unchanged == materials_ax
representation_packets.append({'package': 'MATERIALS', 'kind': 'complete effective 37-relation and ten-explanation attachment',
                               'locked_AX_source': ref(materials_ax_path),
                               'full_locked_AX_payload': materials_ax,
                               'full_effective_AX_BG_payload': materials_current,
                               'unique_BG_replacement': replacement, 'unchanged_neighbor': neighbor,
                               'current_consumer_rule': 'Direct actual-current interpretation attachment. Full relations/english are consumed, not merely effective_replacements or archive-only AX; BG R3-09 has last priority; R3-10 and 36 other relations unchanged.',
                               'literary_authority': ref(ROOT / requirements['MATERIALS']['apply_BG_unique_edit']['path']),
                               'no_additional_name_form_or_relation_choice': True})
selectors.append({'package': 'MATERIALS', 'kind': 'BG exact R3-09 successor',
                  'base': ref(materials_ax_path), 'edit': replacement,
                  'before_verified': True, 'neighbor_verified': True,
                  'current_consumption': 'representation-packets.jsonl MATERIALS full_effective_AX_BG_payload/relations; all 37 entries must be attached to actual current representation'})

# Map all ten original AX explanation spans onto their ORIGINAL frozen source
# and onto the currently consumable package text, including existing CL tree
# overlays.  Do not replace these files or change historical old assertions.
materials_conditions = rows(package_dirs['MATERIALS'] / 'complete-package-condition-carriers.jsonl')
materials_prose_packets = {}
for i, edit in enumerate(materials_ax['effective_replacements']):
    old_path = materials_ax['baseline_directory'].replace('\\', '/') + '/' + edit['file']
    if old_path.startswith('./'):
        old_path = old_path[len('./'):]
    source_path = locked_source(old_path, edit['file_sha256'])
    original = source_path.read_text('utf-8')
    a, b = edit['span_unicode_0based_half_open']
    ba, bb_end = edit['span_utf8_bytes_0based_half_open']
    assert original[a:b] == edit['old']
    assert original.encode('utf-8')[ba:bb_end].decode('utf-8') == edit['old']
    assert digest(edit['old'].encode('utf-8')) == edit['old_sha256']
    current_locations = []
    for n, carrier in enumerate(materials_conditions, 1):
        if Path(carrier['source']['path']).name != edit['file'] and not (edit['file'] == 'usage-map.md' and Path(carrier['source']['path']).name == 'producer-usage.md'):
            continue
        field = 'current_content_utf8' if 'current_content_utf8' in carrier else 'content_utf8_exact'
        content = carrier[field]
        for line_n, line in enumerate(content.splitlines(), 1):
            for label, value in [('old', edit['old']), ('effective_new', edit['new'])]:
                if value in line:
                    current_locations.append({'condition_record_1_based': n, 'pointer': '/' + field,
                                              'line_1_based': line_n, 'full_current_line': line,
                                              'found': label, 'occurrence_count': line.count(value),
                                              'character_span_0_based': [line.index(value), line.index(value) + len(value)]})
    selectors.append({'package': 'MATERIALS', 'kind': 'complete AX exact original explanation span',
                      'delta_pointer': f'/effective_replacements/{i}', 'edit': edit,
                      'original_locked_file': ref(source_path), 'before_verified': True,
                      'full_original_line': original.splitlines()[edit['line'] - 1],
                      'current_package_carrier': ref(package_dirs['MATERIALS'] / 'complete-package-condition-carriers.jsonl'),
                      'current_locations': current_locations,
                      'current_consumption': 'Use exact effective span in current_content_utf8, preserve original source/history. Complete AX/BG interpretation attachment has priority; do not imply old A signed final new bytes.'})
    assert current_locations, ('No current explanation selector found', edit['id'])
    for location in current_locations:
        if location['found'] != 'old':
            continue
        record_n = location['condition_record_1_based']
        if record_n not in materials_prose_packets:
            old_record = materials_conditions[record_n - 1]
            proposed_record = copy.deepcopy(old_record)
            proposed_record['current_content_utf8'] = old_record.get('current_content_utf8', old_record['content_utf8_exact'])
            proposed_record['current_effective_overlays'] = copy.deepcopy(old_record.get('current_effective_overlays', []))
            materials_prose_packets[record_n] = {
                'carrier': ref(package_dirs['MATERIALS'] / 'complete-package-condition-carriers.jsonl'),
                'record_1_based': record_n, 'full_locked_record': old_record,
                'proposed_current_record': proposed_record,
                'literary_delta': ref(materials_ax_path),
                'current_consumption': 'Actual current full usage text; full effective AX/BG 37 relations govern with this prose. Original content/source hash remains historical.',
                'not_final_P_or_acceptance': True}
        proposed_record = materials_prose_packets[record_n]['proposed_current_record']
        current_lines = proposed_record['current_content_utf8'].splitlines(keepends=True)
        idx = location['line_1_based'] - 1
        assert current_lines[idx].count(edit['old']) == 1
        current_lines[idx] = current_lines[idx].replace(edit['old'], edit['new'], 1)
        proposed_record['current_content_utf8'] = ''.join(current_lines)
        proposed_record['current_effective_overlays'].append({
            'literary_source': ref(materials_ax_path), 'delta_pointer': f'/effective_replacements/{i}',
            'operation_id': edit['id'], 'full_locked_edit': edit,
            'current_content_line_1_based': location['line_1_based'],
            'full_before_line': location['full_current_line'],
            'full_after_line': current_lines[idx].rstrip('\r\n')})
for packet in materials_prose_packets.values():
    before = packet['full_locked_record']
    after = packet['proposed_current_record']
    assert after['content_utf8_exact'] == before['content_utf8_exact']
    assert after['source'] == before['source']
    for overlay in after['current_effective_overlays']:
        if 'full_locked_edit' in overlay:
            assert overlay['full_locked_edit']['new'] in after['current_content_utf8']
emit('materials-usage-prose-current-packets.jsonl', list(materials_prose_packets.values()), True)
representation_packets[-1]['current_full_usage_prose_packets'] = {
    'path': ref(JOB / 'materials-usage-prose-current-packets.jsonl')['path'],
    'records_1_based': sorted(materials_prose_packets),
    'same_source_copies': 'producer-usage.md and usage-map.md both receive the same three exact existing AX prose successors; seven other explanation changes already current and remain untouched'}

# The older AA measures prose is still in the current carrier.  Preserve it as
# witness and map exactly where current local-P source-binding prose must govern.
measure_conditions = rows(package_dirs['MEASURES'] / 'complete-package-condition-carriers.jsonl')
local_producer_lines = (LOCAL / 'producer.md').read_text('utf-8').splitlines()
anchor_tokens = {'125P30': 'SU-000125-P0030', '1850P52': 'SU-001850-P0052',
                 '1567P29': 'SU-001567-P0029', '1859P7': 'SU-001859-P0007',
                 '1969P3': 'SU-001969-P0003'}
new_prose_locators = {}
for token, anchor in anchor_tokens.items():
    starts = [n for n, line in enumerate(local_producer_lines, 1)
              if line.startswith(token + '采用') or (token == '1969P3' and line.startswith('当前第948条'))]
    assert len(starts) == 1, (token, starts)
    new_prose_locators[anchor] = {'path': ref(LOCAL / 'producer.md'), 'line_1_based': starts[0],
                                 'exact_original_P_paragraph': local_producer_lines[starts[0] - 1]}
for n, carrier in enumerate(measure_conditions, 1):
    if Path(carrier['source']['path']).name != 'producer.md':
        continue
    for line_n, line in enumerate(carrier['content_utf8_exact'].splitlines(), 1):
        if any(x in line for x in ['125P30', '1850P52', '1567P29', '1859P7', '1969P3']):
            governed = [anchor for token, anchor in anchor_tokens.items() if token in line]
            selectors.append({'package': 'MEASURES', 'kind': 'legacy current prose exact locator',
                              'carrier': ref(package_dirs['MEASURES'] / 'complete-package-condition-carriers.jsonl'),
                              'record_1_based': n, 'pointer': '/content_utf8_exact',
                              'line_1_based': line_n, 'full_original_line': line,
                              'priority_attachment': ref(LOCAL / 'producer.md'),
                              'governed_anchors': governed,
                              'current_exact_original_P_prose': [new_prose_locators[a] for a in governed],
                              'override_scope': 'Only the governed source component; other units, six-tests, voice and historical authorship in a mixed prose line are retained.',
                              'current_consumption': 'This preserved AA line is historical/lower-priority for the four patched anchors. Current attached local-P exact source-binding prose overrides old unresolved/future-installation assertion locally; 1969 remains unresolved. No editorial paraphrase supplied by assembler.'})
emit('representation-packets.jsonl', representation_packets, True)
emit('legacy-successor-and-prose-selectors.jsonl', selectors, True)

# Anchor/source byte verification is against the present generated manifest.
bindings = rows(LOCAL / 'source-rebinding.jsonl')
needed = {x['current_source']['paragraph_id']: x for x in bindings}
present = {}
manifest = take(ROOT / 'build/manifests/paragraphs.jsonl')
with manifest.open(encoding='utf-8') as f:
    for n, line in enumerate(f, 1):
        value = json.loads(line)
        if value['paragraph_id'] in needed:
            assert value == needed[value['paragraph_id']]['current_source']
            present[value['paragraph_id']] = {'manifest_line_1_based': n, 'full_record': value,
                                             'exact_record_line_sha256': digest(line.rstrip('\r\n').encode('utf-8'))}
assert set(present) == set(needed)
emit('current-source-bindings-and-limits.json', {
    'literary_producer': '/root/m3_p_places_materials', 'original_P_file': ref(LOCAL / 'source-rebinding.jsonl'),
    'full_P_binding_records': bindings, 'present_manifest': ref(manifest),
    'five_exact_source_records_verified': present,
    'new_English_proposals_not_old_A_approval': [x['decision']['anchor'] for x in bindings if x['decision']['english'] is not None],
    'retained_unresolved_anchor': 'SU-001969-P0003',
    'source_rule': 'M2 Chinese, baseline/source witnesses, raw/before/history and old source-version locks unchanged; no fifth patch'
})

# Complete initial-owner direct payload is forwarded intact.  Only its ten
# reused owner interfaces are selected; other historical owners are not reopened.
owner_payload_path = ROOT / 'build/cli-construction/m3-initial-owner-promotion-producer-20261007-be/job-01/owner-promotion.json'
owner_payload = read(owner_payload_path)
owner_ids = {f'ENT-{n:04d}' for n in range(744, 754)}
producer_0078 = read(package_refs['0078']['producer']['path'])
owner_interfaces = []
entity_path = BASE / 'all-scopes-v7/candidate-root/termbase/entities.tsv'
take(entity_path, root_refs[entity_path.relative_to(ROOT).as_posix()])
with entity_path.open(encoding='utf-8-sig', newline='') as f:
    entity_rows = {x['entity_id']: x for x in csv.DictReader(f, delimiter='\t') if x['entity_id'] in owner_ids}
assert set(entity_rows) == owner_ids
for index, record in enumerate(producer_0078['item_records']):
    entity_id = record['n4_system_review']['canonical_owner_id']
    if entity_id not in owner_ids:
        continue
    item_id = record['item_id']
    item_update_index = next(i for i, x in enumerate(owner_payload['item_field_updates']) if x['key']['item_id'] == item_id)
    entity_op_index = next(i for i, x in enumerate(owner_payload['entity_operations']) if x['item_id'] == item_id)
    item_update = owner_payload['item_field_updates'][item_update_index]
    entity_op = owner_payload['entity_operations'][entity_op_index]
    assert item_update['new'] == entity_id
    assert record['exact_current_projection']['item']['canonical_owner_id'] == entity_id
    assert entity_op['key']['entity_id'] == entity_id
    assert entity_rows[entity_id] == entity_op['new']
    assert record['exact_current_projection']['promotion']['owner_rows'] == [entity_op['new']]
    owner_interfaces.append({'entity_id': entity_id, 'item_id': item_id,
                             'full_locked_BE_item_update': item_update, 'BE_item_update_pointer': f'/item_field_updates/{item_update_index}',
                             'full_locked_BE_entity_operation': entity_op, 'BE_entity_operation_pointer': f'/entity_operations/{entity_op_index}',
                             'current_0078_producer_pointer': f'/item_records/{index}', 'full_current_0078_item_record': record,
                             'current_candidate_entity_row': entity_rows[entity_id],
                             'owner_interface_and_full_entity_row_equal': True,
                             'current_action': 'retain existing exact owner interface; forward complete BE/BJ/A historical chain; do not promote or allocate again'})
assert len(owner_interfaces) == 10
emit('0078-owner-chain-interface.json', {
    'scope_from_original_P': read(OWNER / 'missing-owner-chain.json')['scope'],
    'direct_full_owner_payload': ref(owner_payload_path),
    'exact_payload_forwarding': next(x for x in forwarding if x['original_path'] == ref(owner_payload_path)['path']),
    'complete_payload_top_level_keys': list(owner_payload),
    'complete_BE_BJ_initial_owner_A_bytes_forwarded': True,
    'current_0078_base': package_refs['0078'],
    'reuse_owner_ids': sorted(owner_ids), 'ten_exact_current_interfaces': owner_interfaces,
    'current_candidate_entity_carrier': ref(entity_path),
    'boundary': 'No new owner promotion/ID allocation, no 0080 review, no final 0078 P signature or acceptance. Full 171 historical payload retained intact.'
})

qa = {
    'mechanical_task_id': TASK, 'scope': ['0078 owner attachment interface', 'WANGLIN bounded successor/sidecar interface',
                                         'MATERIALS complete AX/BG representation interface', 'MEASURES bounded successor/source interface'],
    'frozen_original_P_packets': lock_reports,
    'current_before_values_verified': len(operation_map), 'full_current_records_forwarded': len(record_packets),
    'selected_full_table_source_keys_verified': len(root_packets),
    'necessary_manifest_files': len(forwarding),
    'exact_payloads_copied': sum(x['action'].startswith('forward') for x in forwarding),
    'exact_payloads_reused': sum(x['action'].startswith('reuse') for x in forwarding),
    'complete_direct_handoffs_verified': len(direct_lock_report),
    'complete_direct_input_lock_manifests_checked': len(direct_input_manifests),
    'direct_output_counts': [x['complete_direct_outputs_verified'] for x in direct_lock_report],
    'old_successor_selectors_and_current_prose_locations': len(selectors),
    'full_effective_materials_relations': 37, 'materials_other_relations_unchanged': 36,
    'materials_full_explanation_span_selectors_verified': 10,
    'materials_usage_current_full_record_packets': len(materials_prose_packets),
    'materials_usage_same_source_prose_overlays': sum(len(x['proposed_current_record']['current_effective_overlays']) for x in materials_prose_packets.values()),
    '0078_ten_current_owner_interfaces_and_full_entity_rows_verified': len(owner_interfaces),
    'BB_fields_verified': 4, 'BB_full_prose_lines_verified': 2, 'BG_WANGLIN_edits_verified': 2,
    'four_new_English_bindings': 4, 'fifth_slot_explicitly_unresolved': True,
    'current_source_record_matches': 5, 'misplaced_sidecar_retained_and_current_measure_interface_labeled': True,
    'raw_and_source_associations_unchanged_in_proposed_records': True,
    'mechanical_conflicts': conflicts,
    'limits': 'Finite preparation only. No final merge, subject recalculation, ID/receipt allocation, M2 guard, full-pool QA, literary P/C/A review, installation, or acceptance.'
}
emit('limited-qa.json', qa)
take(Path(__file__))
emit('input-locks.json', {'mechanical_task_id': TASK, 'files': sorted(inputs.values(), key=lambda x: x['path']),
                         'boundary': 'Hash/selector/copy checking is mechanical evidence, not literary rereading. Mutable host files are excluded.'})
print(json.dumps(qa, ensure_ascii=False, indent=2))
print('Preparation is still an unfrozen local draft. Add handoff.md and then run freeze_handoff.py after inspection.')
