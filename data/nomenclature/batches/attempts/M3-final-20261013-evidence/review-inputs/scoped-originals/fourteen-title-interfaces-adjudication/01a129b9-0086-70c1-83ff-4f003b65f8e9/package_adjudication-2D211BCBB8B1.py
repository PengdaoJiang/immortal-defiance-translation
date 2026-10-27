"""Build local indexes/locks for the written A judgment; never edit project inputs.

This is an adjudication evidence packager, not a corpus/rendering pipeline.
The dispositions below are the A's explicit choices in adjudication.md.
"""
import csv
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(r'.')
JOB = Path(__file__).resolve().parent
P = ROOT / 'build/cli-construction/m3-title-technique-local-producers-20261011-dp/job-01'
C = ROOT / 'build/cli-construction/m3-three-new-local-counters-20261011-dt/job-02'
A_ID = '01a129b9-0086-70c1-83ff-4f003b65f8e9'
P_ID = '01a1298d-4d73-7a13-bc22-912f033e4a22'
C_ID = '01a129a2-1bef-7770-bc10-9dd7a14da93a'
TITLE = ROOT / 'data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final'
ORG = ROOT / 'data/nomenclature/batches/attempts/M3-organizations-20261007-complete'

def sha(data):
    return hashlib.sha256(data).hexdigest().upper()

def objhash(obj):
    return sha(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8'))

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def record(path):
    data = path.read_bytes()
    return {'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(data), 'bytes': len(data)}

def write(name, value):
    path = JOB / name
    assert path.parent == JOB and name not in {'prompt.txt', 'request.json', 'stdout.jsonl', 'stderr.log', 'result.md'}
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')

def identity(path):
    with path.open(encoding='utf-8-sig') as stream:
        for line in stream:
            obj = json.loads(line)
            if obj.get('type') == 'thread.started':
                return obj['thread_id']
    raise AssertionError(path)

assert JOB == ROOT / 'build/cli-construction/m3-five-ready-adjudications-spirit-counter-20261011-dz/job-02'
assert not (JOB / 'handoff-locks.json').exists(), 'Frozen output must not be rewritten'
checks = []

def check(name, condition):
    checks.append({'check': name, 'pass': bool(condition)})
    assert condition, name

check('real runtime identities pairwise distinct', len({A_ID, P_ID, C_ID}) == 3)
for directory, expected in [(JOB, A_ID), (P, P_ID), (C, C_ID)]:
    check('first thread.started ' + directory.relative_to(ROOT).as_posix(), identity(directory / 'stdout.jsonl') == expected)

expected = {
    (P / 'handoff-locks.json'): 'D3FD61A4A9D9C2DDEC98F7BC68217165A599BB4D766ABDC05F593EBBD2C7187D',
    (C / 'handoff-locks.json'): '41637C841EAB4A48E0A1E9EABFA82E2936C364C23BC031B7C2AB0F157990CA6C',
    (ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json'): 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
}
for directory in (P, C):
    for entry in read(directory / 'handoff-locks.json')['outputs'] + read(directory / 'input-locks.json')['locks']:
        path = ROOT / entry['path']
        if path in expected:
            check('repeated expected lock ' + entry['path'], expected[path] == entry['sha256'])
        expected[path] = entry['sha256']

locks = []
for path, digest in expected.items():
    rec = record(path)
    rec['upstream_expected_sha256'] = digest
    if path == ROOT / 'AGENTS.md':
        check('current authorized policy hash', rec['sha256'] == 'BEEA3016B68396553EC7D3CEB39D5FDA505FA161B55B8870304EDF337D9D2D80')
        rec['disposition'] = 'current user-authorized policy supersedes old scheduling text; literary/source bytes unchanged'
    else:
        check('input hash ' + rec['path'], rec['sha256'] == digest)
        rec['disposition'] = 'exact match'
    locks.append(rec)

old_agents = None
for line in (P / 'stdout.jsonl').open(encoding='utf-8-sig'):
    event = json.loads(line).get('item', {})
    text = event.get('aggregated_output', '')
    if event.get('id') == 'item_1' and text.startswith('# Workspace rules'):
        old_agents = text[:-2].encode('utf-8')
        break
check('old AGENTS exactly recovered from actual tool output', old_agents is not None and sha(old_agents) == 'B4B7989FB8779EFD3008A0B6DFD43093FEB78C8E7F6A5B01F3CF648EC6D4DB8E')

extra = [
    ROOT / 'build/cli-construction/m3-places-resume-titles-counter-20261007-bs/job-02/sources-review.md',
    ORG / 'source-review.md', ROOT / 'data/nomenclature/items.tsv',
]
source_expected = {
    extra[0]: 'BB7DFCA8163074555D4011E005CFED124C77D2FD0C9C3DA91898EF59FC396DA5',
    extra[1]: '1F7B493B16C5472CD096938BFC6BF3DF010C6E3C52BB90668399704D94765815',
}
for path in extra:
    if path not in expected:
        rec = record(path)
        rec['disposition'] = 'additional bounded reference actually read/search-inspected; no new upstream acceptance'
        if path in source_expected:
            check('inherited external review exact lock ' + rec['path'], rec['sha256'] == source_expected[path])
            rec['upstream_expected_sha256'] = source_expected[path]
            rec['prior_lock_locator'] = 'title A input-locks.json' if path == extra[0] else 'organization C handoff-locks.json:source-checks.md; archive retains identical bytes'
        locks.append(rec)

payload = read(P / 'precise-payload.json')
decisions = read(P / 'local-use-decisions.json')['decisions']
bindings = read(P / 'local-use-bindings.json')['bindings']
routes = [json.loads(line) for line in (P / 'actual-use-routes.jsonl').read_text('utf-8-sig').splitlines()]
ops_c = read(C / 'delta-review.json')['operations']
decisions_c = read(C / 'local-use-review.json')['decisions']
routes_c = list(csv.DictReader((C / 'route-dispositions.tsv').open(encoding='utf-8-sig'), delimiter='\t'))
check('finite payload counts', (len(payload['scope']), len(payload['operations']), len(decisions), len(bindings), len(routes)) == (14, 25, 39, 110, 287))
check('C opinion counts', (len(ops_c), len(decisions_c), len(routes_c)) == (25, 39, 287))
for entry in read(P / 'subject-manifest.json')['files']:
    check('P subject member ' + entry['path'], sha((P / entry['path']).read_bytes()) == entry['sha256'])

op_index = []
for n, (op, cr) in enumerate(zip(payload['operations'], ops_c), 1):
    check(f'OP{n:02d} C record', objhash(op) == cr['reviewed_record_sha256_canonical_json'] and op['old'] == cr['old'] and op['new'] == cr['new'])
    source = ROOT / op['input_path']
    lines = source.read_text('utf-8-sig').splitlines()
    line = lines[op['line'] - 1]
    if 'field' in op:
        row = dict(zip(lines[0].split('\t'), line.split('\t')))
        check(f'OP{n:02d} old field', row[op['field']] == op['old'])
    elif 'permitted_replacements' in op:
        check(f'OP{n:02d} original row', line == op['old'])
        new = line
        for replacement in op['permitted_replacements']:
            check(f'OP{n:02d} original occurrence count {replacement["old"]}', line.count(replacement['old']) == replacement['old_occurrences_in_line'])
            new = new.replace(replacement['old'], replacement['new'])
        check(f'OP{n:02d} ordered replacement result', new == op['new'])
    else:
        check(f'OP{n:02d} exact fragment', op['old'] in line and line == op['full_old_context'])
    if 'old_line_sha256_utf8' in op:
        check(f'OP{n:02d} old line digest', sha(line.encode('utf-8')) == op['old_line_sha256_utf8'])
    op_index.append({'operation_one_based': n, 'json_pointer': f'/operations/{n-1}', 'record_sha256_canonical_json': objhash(op), 'item_id': op['item_id'], 'form_id': op.get('form_id'), 'A_disposition': 'adopt_exact_permitted_delta', 'reason_ref': 'adjudication.md:IF01–07及精确消费', 'C_record_sha256_canonical_json': objhash(cr)})

local_index = []
for n, (decision, cr) in enumerate(zip(decisions, decisions_c), 1):
    check(f'D{n:02d} C record', objhash(decision) == cr['reviewed_record_sha256_canonical_json'])
    if n == 6:
        disposition = 'adopt_exclusion_from_NOM_000332'
    elif n == 12:
        disposition = 'retain_context_only_no_new_technique_name'
    elif n in (14, 18, 19, 29, 31):
        disposition = 'inherit_unchanged_expression_and_original_responsibility'
    elif n in (3, 4, 5):
        disposition = 'inherit_organization_expression_adopt_local_binding'
    else:
        disposition = 'adopt_local_consumption_with_prior_semantic_limits'
    local_index.append({'decision_one_based': n, 'json_pointer': f'/decisions/{n-1}', 'record_sha256_canonical_json': objhash(decision), 'item_id': decision['item_id'], 'A_disposition': disposition, 'C_record_sha256_canonical_json': objhash(cr), 'binding_rows_one_based': cr['binding_rows_one_based']})

read_keys = {x['anchor'] for x in read(C / 'source-reading-register.json')['records']}
read_keys.update(f'SU-002037-P{i:04d}' for i in range(43, 54))
paragraphs = {}
source_records = []
for n, line in enumerate((ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig'), 1):
    obj = json.loads(line)
    if obj['paragraph_id'] in read_keys:
        paragraphs[obj['paragraph_id']] = obj
        check('source actual critical bytes ' + obj['paragraph_id'], sha(obj['zh_critical'].encode('utf-8')) == obj['critical_sha256'])
        source_records.append({'anchor': obj['paragraph_id'], 'manifest_line': n, 'paragraph_sha256': obj['critical_sha256'], 'mode': 'full paragraph displayed and read by this A'})
check('A full source read count', len(paragraphs) == 431)
headings = {}
for line in (ROOT / 'build/manifests/source-units.jsonl').open(encoding='utf-8-sig'):
    obj = json.loads(line)
    if obj['source_unit_id'] in {'SU-000368', 'SU-000684', 'SU-001116'}:
        headings[obj['source_unit_id']] = obj

binding_index = []
for n, binding in enumerate(bindings, 1):
    key = binding['anchor']
    text = paragraphs[key]['zh_critical'] if '-P' in key else headings[key]['heading_critical']
    check(f'B{n:03d} actual source text', sha(text.encode('utf-8')) == binding['source_text_sha256'])
    for start, end in binding['spans_zero_based']:
        check(f'B{n:03d} exact span {start}:{end}', text[start:end] == binding['source_surface'])
    decision_n = binding['decision_zero_based'] + 1
    check(f'B{n:03d} fragment belongs to P decision', binding['new_fragment'] == decisions[decision_n-1]['new'])
    binding_index.append({'binding_one_based': n, 'json_pointer': f'/bindings/{n-1}', 'record_sha256_canonical_json': objhash(binding), 'decision_one_based': decision_n, 'A_disposition': 'consume_under_corresponding_D_disposition'})

route_index = []
for n, (route, cr) in enumerate(zip(routes, routes_c), 1):
    check(f'R{n:03d} C record hash', objhash(route) == cr['P_route_record_sha256_canonical_json'])
    par = paragraphs[route['anchor']]
    start, end = route['span_zero_based']
    check(f'R{n:03d} source hash and span', par['critical_sha256'] == route['paragraph_sha256'] and par['zh_critical'][start:end] == route['source_surface'])
    if n in (217, 218, 220):
        disp = 'exclude_other_institution'
    elif n in (*range(37, 43), 73):
        disp = 'inherit_canonical_head_unchanged'
    else:
        disp = 'adopt_local_combination_keep_locked_actual_use_limits'
    route_index.append({'route_one_based': n, 'record_sha256_canonical_json': objhash(route), 'item_id': route['item_id'], 'form_id': route['form_id'], 'anchor': route['anchor'], 'span_zero_based': route['span_zero_based'], 'A_disposition': disp, 'C_row': n + 1, 'C_record_sha256_canonical_json': objhash(cr)})

form_routes = [x for x in routes if x['form_id'] == 'FORM-000006']
check('FORM6 exact 141 paragraphs / 153 occurrences', (len({x['anchor'] for x in form_routes}), len(form_routes)) == (141, 153))
check('raw route unique paragraphs 267', len({x['anchor'] for x in routes}) == 267)
check('route dispositions 277 adopt / 7 inherit / 3 exclude', Counter(x['A_disposition'] for x in route_index) == {'adopt_local_combination_keep_locked_actual_use_limits': 277, 'inherit_canonical_head_unchanged': 7, 'exclude_other_institution': 3})
supp = read(C / 'local-use-review.json')['supplementary_use']
start, end = supp['span_zero_based']
check('C supplementary grammar same existing P bytes and source', supp['existing_P_combination'] in (P / 'use-notes.md').read_text('utf-8') and paragraphs[supp['anchor']]['zh_critical'][start:end] == supp['source_surface'])

ah = ROOT / 'build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-02/producer.md'
ah_lines = ah.read_text('utf-8-sig').splitlines()
outscope = []
for n, affected, fragment in [
    (410, 'NOM-000693', 'the earth-grade envoys of the Thunder Immortal Hall'),
    (238, 'SU-000368#heading', 'The Inner Precincts of the Soul-Refining Sect'),
]:
    check('bounded outside carrier ' + str(n), fragment in ah_lines[n-1])
    outscope.append({'input': record(ah), 'line_one_based': n, 'line_sha256_utf8': sha(ah_lines[n-1].encode('utf-8')), 'affected': affected, 'existing_fragment': fragment, 'A_disposition': 'outside_current_chain_no_new_English_approved', 'consumer': 'main task existing single candidate assembler; reuse exact independently adjudicated value if available, otherwise bounded local successor for this fragment only', 'replacement_value': None})

index = {
    'adjudicator_task_id': A_ID, 'role': 'adjudicator', 'stage': 'M3',
    'local_disposition': 'adopt specified local P/C deltas with explicit inherited/excluded boundaries',
    'formal_install': False, 'PROJECT_acceptance': False, 'future_formal_subject_signed': False,
    'P': {'task_id': P_ID, 'payload': record(P / 'precise-payload.json'), 'decisions': record(P / 'local-use-decisions.json'), 'bindings': record(P / 'local-use-bindings.json'), 'routes': record(P / 'actual-use-routes.jsonl')},
    'C': {'task_id': C_ID, 'review': record(C / 'review.md'), 'operations': record(C / 'delta-review.json'), 'decisions': record(C / 'local-use-review.json'), 'routes': record(C / 'route-dispositions.tsv')},
    'index_convention': 'One-based display indexes; JSON pointer indexes are zero-based. Record hash is SHA256 UTF-8 json.dumps(ensure_ascii=False,sort_keys=True,separators=(comma,colon)). Exact bytes live only in referenced frozen P/C files.',
    'operations': op_index, 'local_decisions': local_index, 'bindings': binding_index, 'routes': route_index,
    'supplementary_existing_use': {'C_json_pointer': '/supplementary_use', 'C_record_sha256_canonical_json': objhash(supp), 'A_disposition': 'adopt_existing_P_plural_FORM6_rule_at_C_explicit_source_locator; no C-origin new English, no 288th P route'},
    'outside_carriers': outscope,
    'retained_unknown': {'dispatch_literal': '2037秦季彦身份未知', 'A_disposition': 'retain_unknown; no identification with Qin Jiuyan or Xingfa Lumo; no Chinese or English replacement value'},
    'inherited_title_A': {'task_id': '01a12964-d510-7a60-a127-19d25342cba5', 'artifact': record(TITLE / 'adjudication.md'), 'scope': 'all unchanged semantics/heads/actual-use limits; old BS and CB chains never branched'},
    'inherited_organization_A': {'task_id': '01a0b8cd-4168-7bb2-a7fd-afa33b150d85', 'artifact': record(ORG / 'adjudication.md'), 'scope': 'exact already-adjudicated institution/branch/peak heads and full phrases; no package reopening'},
    'not_in_scope': ['IF08', 'IF09', 'IF10', 'DY Dao-Demon offices', 'new source patches', 'M4/TP5', 'pilot/full translation'],
    'application_rule': payload['application_rule'],
}

registry = ROOT / 'data/governance/task-receipts.tsv'
matches = [line for line in registry.read_text('utf-8-sig').splitlines() if any(t in line for t in (A_ID, P_ID, C_ID))]
check('no existing formal child chain for this new local P/C in targeted registry query', not matches)
write('input-locks.json', {'adjudicator_task_id': A_ID, 'producer_task_id': P_ID, 'counter_task_id': C_ID, 'locks': locks, 'policy_difference': {'old_sha256': sha(old_agents), 'current': record(ROOT/'AGENTS.md'), 'evidence_event': 'P stdout.jsonl item_1 aggregated_output minus terminal CRLF; host log mutable, not globally hashed', 'reason': 'latest authorized scheduling/responsibility instructions; exact literary payload unaffected'}, 'identity_evidence': [{'path': (d/'stdout.jsonl').relative_to(ROOT).as_posix(), 'event': 'first thread.started', 'thread_id': tid} for d,tid in [(JOB,A_ID),(P,P_ID),(C,C_ID)]], 'registry_targeted_query': {'at_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'), 'task_ids': [P_ID,C_ID,A_ID], 'matching_rows': 0, 'not_a_full_registry_audit': True}})
write('adoption-index.json', index)
write('source-reading-register.json', {'adjudicator_task_id': A_ID, 'paragraph_manifest': record(ROOT/'build/manifests/paragraphs.jsonl'), 'zh_critical': record(ROOT/'build/zh-critical.txt'), 'count_full_paragraphs_read_by_A': len(source_records), 'records': source_records, 'heading_fragments': [{'source_unit_id': k, 'heading_critical': x['heading_critical'], 'heading_text_sha256': sha(x['heading_critical'].encode('utf-8')), 'source_unit_record_sha256_canonical_json': objhash(x), 'scope': 'outside carrier only' if k=='SU-000368' else 'adjudicated designation fragment only'} for k,x in headings.items()], 'inherited_reading': 'Other unchanged full-use reading belongs to locked original P/C/A; no whole-book or whole-package rereading claimed.'})
write('qa-report.json', {'adjudicator_task_id': A_ID, 'passed': all(x['pass'] for x in checks), 'checks': checks, 'counts': {'input_unique_locks': len(locks), 'operations': 25, 'local_decisions': 39, 'bindings': 110, 'routes': 287, 'adopted_combination_routes': 277, 'inherited_head_routes': 7, 'excluded_routes': 3, 'FORM6_paragraphs': 141, 'FORM6_occurrences': 153, 'source_paragraphs_actually_read': 431, 'heading_fragments': 3}, 'limits': 'Identity/hash/anchor/record correspondence only. The A literary judgment is adjudication.md; no future formal payload or PROJECT acceptance certified.'})

if len(sys.argv) > 1 and sys.argv[1] == '--freeze':
    files = ['adjudication.md', 'adoption-index.json', 'input-locks.json', 'source-reading-register.json', 'reading-scope.md', 'qa-report.json', 'package_adjudication.py', 'read_scope.py']
    handoff = {
        'adjudicator_task_id': A_ID, 'role': 'adjudicator', 'stage': 'M3',
        'status': 'completed and frozen actual local adjudication; adopt specified exact P/C scope; not formal installation or PROJECT acceptance',
        'frozen_at': datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'identity_evidence': {'path': (JOB/'stdout.jsonl').relative_to(ROOT).as_posix(), 'event': 'first thread.started', 'thread_id': A_ID, 'mutable_host_log_not_hashed': True},
        'producer_task_id': P_ID, 'counter_task_id': C_ID,
        'reviewed_P_handoff': record(P/'handoff-locks.json'), 'reviewed_P_payload': record(P/'precise-payload.json'), 'reviewed_P_subject_manifest': record(P/'subject-manifest.json'),
        'reviewed_C_handoff': record(C/'handoff-locks.json'), 'reviewed_C_review': record(C/'review.md'),
        'scope': {'items': payload['scope'], 'forms': ['FORM-000006'], 'interfaces': [f'IF{i:02d}' for i in range(1,8)], 'exact_operations': 25, 'local_decisions': 39, 'bound_records': 110, 'routes': 287, 'FORM6_paragraphs': 141, 'FORM6_occurrences': 153},
        'local_disposition': index['local_disposition'],
        'required_rework_within_scope': None,
        'outside_scope_not_closed': outscope,
        'retained_limits': ['NOM3178 destroyed/reappearing source continuity unresolved; no identity invention', 'dispatch literal 2037秦季彦 remains unidentified; no merge', 'source patches not installed'],
        'unchanged_inheritance': [index['inherited_title_A'], index['inherited_organization_A']],
        'current_zh_sha256': sha((ROOT/'build/zh-critical.txt').read_bytes()), 'current_M2_sha256': sha((ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json').read_bytes()),
        'input_manifest': record(JOB/'input-locks.json'), 'outputs': [record(JOB/f) for f in files],
        'next_consumer': 'Main task alone archives under original real A identity, preserves original receipt chains, checks scope/version/interfaces and runs existing actual-candidate assembly/QA. Literary review within this local scope is complete.',
        'suggested_archive_parent': 'data/nomenclature/batches/attempts/',
        'formal_receipts_written': False, 'formal_subject_presigned': False, 'PROJECT_acceptance': False,
        'freeze_rule': 'All listed outputs frozen; stop. Handoff excludes itself to avoid circular digest; host may bind its exact actual hash.',
    }
    write('handoff-locks.json', handoff)
    print(json.dumps({'frozen': True, 'adjudicator_task_id': A_ID, 'adjudication_sha256': sha((JOB/'adjudication.md').read_bytes()), 'handoff_sha256': sha((JOB/'handoff-locks.json').read_bytes()), 'QA_checks': len(checks)}, ensure_ascii=False))
else:
    print(json.dumps({'draft_packaged': True, 'checks_passed': len(checks), 'input_locks': len(locks), 'routes': len(route_index)}, ensure_ascii=False))
