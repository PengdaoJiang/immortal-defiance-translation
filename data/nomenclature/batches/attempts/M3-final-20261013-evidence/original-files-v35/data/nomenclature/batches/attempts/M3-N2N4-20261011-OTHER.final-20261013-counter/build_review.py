"""Serialize this C's authored opinions and run bounded, read-only pipeline QA.

All generated files stay in this job. No input, registry or pipeline mutation.
Run before freezing; frozen output-locks.json intentionally blocks rebuilding.
"""
import sys
sys.dont_write_bytecode = True
import csv
import hashlib
import importlib.util
import json
import pathlib
from collections import Counter

JOB = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path('.')
TASK = '01a13436-53f5-7a70-8230-a8267fe9de00'
BATCH = 'M3-N2N4-20261011-OTHER'
P_PATH = 'data/nomenclature/batches/attempts/' + BATCH + '.final-20261013.producer.json'
P_SHA = '382EBA0395137F678E10BE9346EB96E9118AF8F4FBA4740E85BE285F77F744F2'
MANIFEST = 'B949E5C8BB718432572DBD9DF9B953422FAB09C8DF3ADB12843DD4DE0B72212D'
SUBJECT = 'A1D596F083588711F9223083353063BE9590A306FAADEDDD8450B4527474ED00'
PDIR = 'build/native-construction/m3-p-culture-techniques-20261013/'
LOCK = PDIR + 'final-standard-other-20261013/output-locks.json'
CODE = 'scripts/novel_pipeline.py'
CODE_SHA = 'C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def read(p):
    return p.read_text(encoding='utf-8-sig')

def jread(p):
    return json.loads(read(p))

def jl(p):
    return [json.loads(s) for s in read(p).splitlines() if s.strip()]

def write(name, obj):
    p = JOB / name
    assert p.parent == JOB
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def pointers(obj, prefix=''):
    if isinstance(obj, dict):
        for key, value in obj.items():
            yield from pointers(value, prefix + '/' + key)
    elif isinstance(obj, list):
        for i, value in enumerate(obj):
            yield from pointers(value, prefix + '/' + str(i))
    else:
        yield prefix, obj

def resolve(obj, pointer):
    for part in pointer.strip('/').split('/'):
        part = part.replace('~1', '/').replace('~0', '~')
        obj = obj[int(part)] if isinstance(obj, list) else obj[part]
    return obj

if (JOB / 'output-locks.json').exists():
    raise SystemExit('Frozen output exists: no rewriting.')

errors = []
checks = {}
inputs = {}

def check(condition, message):
    if not condition:
        errors.append(message)

def lock(path, role, expected=None, expected_bytes=None):
    p = pathlib.Path(path)
    if not p.is_absolute():
        p = ROOT / p
    p = p.resolve()
    rel = p.relative_to(ROOT).as_posix()
    if not p.is_file():
        errors.append('Missing input: ' + rel)
        return None
    value = inputs.get(rel)
    if value is None:
        value = {'path': rel, 'sha256': digest(p), 'bytes': p.stat().st_size,
                 'uses': [], 'declared_hashes': []}
        inputs[rel] = value
    if role not in value['uses']:
        value['uses'].append(role)
    if expected:
        if expected not in value['declared_hashes']:
            value['declared_hashes'].append(expected)
        check(value['sha256'] == expected, 'Hash mismatch: ' + rel)
    if expected_bytes is not None:
        check(value['bytes'] == expected_bytes, 'Size mismatch: ' + rel)
    return value

lock(P_PATH, 'exact signed reviewed P', P_SHA)
p = jread(ROOT / P_PATH)
check(p['batch_id'] == BATCH and p['subject_sha256'] == SUBJECT, 'Wrong reviewed subject')
check(p['producer_task_id'] == '/root/m3_p_culture_techniques', 'Wrong P identity')
check(p['input_manifest_sha256'] == MANIFEST, 'Wrong P manifest')
ids = [x['item_id'] for x in p['item_records']]
check(len(ids) == len(set(ids)) == 129, 'P member coverage')

with (JOB / 'stdout.jsonl').open(encoding='utf-8-sig') as f:
    identity_line = f.readline().rstrip('\r\n')
event = json.loads(identity_line)
check(event.get('type') == 'thread.started' and event.get('thread_id') == TASK,
      'Own thread.started identity does not match')
write('identity.json', {'task_id': TASK, 'role': 'counter-reviewer', 'batch_id': BATCH,
    'source': 'host-maintained stdout.jsonl, first thread.started event only',
    'event': event, 'event_text_sha256_utf8_without_newline': hashlib.sha256(identity_line.encode()).hexdigest().upper(),
    'producer_task_id': p['producer_task_id'], 'distinct_from_producer': TASK != p['producer_task_id'],
    'reserved_counter_receipt_id': 'RCP-20261013-6035',
    'formal_receipt_written_by_this_job': False, 'adjudicator_identity_claimed': False})

with (JOB / 'item-opinions.tsv').open(encoding='utf-8-sig', newline='') as f:
    opinion_rows = list(csv.DictReader(f, delimiter='\t'))
opinions = {x['item_id']: x['independent_reason'] for x in opinion_rows}
check(len(opinion_rows) == len(opinions) == 129 and set(opinions) == set(ids), 'Authored opinion coverage')
check(all(len(x) > 40 for x in opinions.values()), 'Empty or mechanically short opinion')

findings = [
    {'finding_id': 'F01', 'item_id': 'NOM-001352', 'kind': 'current-forbidden-field-conflict',
     'owner_id': 'TERM-0697', 'selected_rendering_id': 'REND-005211',
     'selected_english_main': 'soul of the Celestial Bull',
     'producer_json_pointer': '/item_records/43/exact_current_projection/promotion/owner_rows/0/en_forbidden',
     'observed_value': 'Soul of the Celestial Bull',
     'reason': '现行无条件禁用列入已选主名的同一词组。首字母大写不是另一个明确义项或禁用条件。',
     'requested_scope': '原P移除或明确限定这一现行禁用；保持主名、旧REND-003039/003040及旧理由原样留史，保持实际条件。',
     'main_name_reselection_requested': False, 'future_repair_preaccepted': False},
    {'finding_id': 'F02', 'item_id': 'NOM-001526', 'kind': 'current-forbidden-field-conflict',
     'owner_id': 'TERM-0759', 'selected_rendering_id': 'REND-005320',
     'selected_english_main': 'principal soul',
     'producer_json_pointer': '/item_records/50/exact_current_projection/promotion/owner_rows/0/en_forbidden',
     'observed_value': 'Principal Soul; Sovereign Soul; Zhuhun',
     'reason': '现行无条件禁用Principal Soul与当前principal soul直接冲突；旧NOM-000466占用理由可保史，而466现为chief soul。',
     'requested_scope': '仅由原P移除或限定现行Principal Soul禁用；不取消其他两禁用、不删旧REND/ENPR历史，保留三魂分工与声源限制。',
     'main_name_reselection_requested': False, 'future_repair_preaccepted': False}
]
for f in findings:
    check(resolve(p, f['producer_json_pointer']) == f['observed_value'], 'Finding pointer/value: ' + f['finding_id'])
    item = next(x for x in p['item_records'] if x['item_id'] == f['item_id'])
    check(item['selected_rendering_id'] == f['selected_rendering_id'], 'Finding selected REND')
    check(item['exact_current_projection']['selection']['english_main'] == f['selected_english_main'], 'Finding current main')
write('findings.json', {'producer_output_sha256': P_SHA, 'findings': findings,
    'scope': 'Two finite, reviewed current fields; no blanket casefold cleanup or historical rewrite.'})
finding_by_id = {x['item_id']: x['finding_id'] for x in findings}
origin_ids = {f'NOM-{n:06d}' for n in (1207,1235,1295,1310,1402,1405,1414,2598,3068)}
elements_ids = {f'NOM-{n:06d}' for n in (1295,1768,1769,1770,1771,1772,2023,2755,2830)}
records = []
for item in p['item_records']:
    iid = item['item_id']
    records.append({'item_id': iid, 'item_subject_sha256': item['item_subject_sha256'],
        'recommendation': 'rework-required' if iid in finding_by_id else 'accepted',
        'selected_rendering_id': item['selected_rendering_id'],
        'english_main_reviewed': item['exact_current_projection']['selection']['english_main'],
        'independent_reason': opinions[iid],
        'finding_ids': [finding_by_id[iid]] if iid in finding_by_id else [],
        'origin_root_effective_old_inheritance': iid in origin_ids,
        'five_elements_is_current_new_P_proposal': iid in elements_ids,
        'actual_use_source_keys_reviewed': item['actual_uses'].get('source_key_sha256s', [])})
c = {'schema_version': 1, 'dossier_type': 'm3-n2-n4-naming-counter-review',
     'stage': 'M3', 'batch_id': BATCH, 'producer_receipt_id': 'RCP-20261013-6034',
     'producer_output_sha256': P_SHA, 'subject_sha256': SUBJECT, 'item_reviews': records,
     'counter_reviewer_task_id': TASK, 'review_date': '2026-10-13',
     'input_manifest_sha256': MANIFEST,
     'review_status': 'complete independent C; limited rework requested; no A or formal acceptance',
     'recommendation_counts': dict(Counter(x['recommendation'] for x in records)),
     'required_repairs': ['F01', 'F02'],
     'recommendation_semantics': 'accepted means C recommends adoption under preserved limits, never A acceptance; future repair bytes are not preapproved.',
     'readable_artifacts': ['review.md','item-opinions.tsv','use-review.md','n2-review.md','reading-scope.md','findings.json'],
     'integrity_artifacts': ['identity.json','input-locks.json','applicable-qa.json','output-locks.json']}
write('counter-review.json', c)

lock(CODE, 'read-only canonical schema and subject helpers', CODE_SHA)
lock('scripts/m3_m2_validation_reuse.py', 'pipeline import dependency; no M2 guard invoked')
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location('review_canonical_pipeline', ROOT / CODE)
pipeline = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pipeline
spec.loader.exec_module(pipeline)
errors.extend(pipeline._required_object_keys(c, pipeline.M3_N2N4_REVIEW_REQUIRED_KEYS, label='C root'))
indexed = pipeline._records_by_declared_item_set(c['item_reviews'], ids, label='C members', errors=errors)
recomputed = []
for item in p['item_records']:
    iid = item['item_id']; q = item['exact_current_projection']; promotion = q['promotion']
    tables = {'english-precedents': q['english_precedents'], 'rendering-candidates': q['rendering_candidates'],
              'name-analysis': q['name_analysis']}
    termbase = {promotion['owner_table']: promotion['owner_rows'],
                'aliases': promotion['matching_alias_rows'], 'term-variants': promotion['matching_variant_rows'],
                'relations': promotion['entity_relation_rows']}
    sources = {row['source_id']: row for row in q['linked_sources']}
    subject = pipeline.nomenclature_item_subject_sha256(iid, 'M3', item_owners={iid:q['item']},
        tables=tables, research_source_metadata=sources, termbase_tables=termbase)
    check(subject == item['item_subject_sha256'], 'Recomputed M3 item differs: ' + iid)
    recomputed.append({'item_id': iid, 'item_subject_sha256': subject})
    rec = indexed[iid][1]
    errors.extend(pipeline._required_object_keys(rec, pipeline.M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS, label=iid))
    check(rec['item_subject_sha256'] == subject, 'C item subject differs: ' + iid)
    check(rec['recommendation'] in {'accepted','rework-required','unresolved'}, 'C recommendation enum')
    check(rec['independent_reason'] == opinions[iid], 'C opinion serialization differs')
    selected = [x for x in q['rendering_candidates'] if x['rendering_id'] == item['selected_rendering_id']]
    check(len(selected) == 1 and selected[0]['english_form'] == q['selection']['english_main'], 'Selected REND/current name mismatch: ' + iid)
check(pipeline.canonical_payload_sha256(sorted(recomputed,key=lambda x:x['item_id'])) == SUBJECT, 'Batch subject differs')
checks['canonical_M3_subjects'] = {'items':len(recomputed), 'batch_subject_sha256':SUBJECT, 'source':'existing pipeline functions; exact embedded P tables, not mutable formal target tables'}
checks['standard_C_schema'] = {'item_count':len(records), 'recommendation_counts':c['recommendation_counts'], 'producer_receipt_reference':'RCP-20261013-6034'}

assets = {}
for a in p['attachments']:
    name = pathlib.PurePosixPath(a['formal_target_path']).name
    assets[name] = ROOT / a['candidate_local_path']
    lock(a['candidate_local_path'], 'exact P attachment', a['sha256'], a['bytes'])
m = jread(assets['input-manifest.json'])
check(pipeline.canonical_payload_sha256(m) == MANIFEST, 'Canonical M2 input manifest differs')
check({x['item_id']:x['m2_item_subject_sha256'] for x in m['item_inputs']} ==
      {x['item_id']:x['m2_item_subject_sha256'] for x in p['item_records']}, 'M2 item fingerprints mismatch')
checks['M2_inheritance'] = {'manifest_sha256':MANIFEST, 'matching_item_fingerprints':len(m['item_inputs']), 'new_guard_run':False}

lock(LOCK, 'original P freeze lock', '837A9203E804D97242DAFEA3464CBEF5B3DB0C43A9D29BBC3144F2815E65E8C8')
plock = jread(ROOT / LOCK)
for row in plock['files'] + plock['shared_confirmation_files']:
    lock(row['path'], 'P freeze direct file', row['sha256'], row.get('bytes'))
pil = jread(ROOT / (PDIR+'final-standard-other-20261013/input-locks.json'))
for row in pil['files']:
    lock(row['path'], 'P declared direct input; hash validation only unless independently listed as read', row['sha256'],row.get('bytes'))
for row in p['actual_producer_confirmation']['confirmation_and_interpretation_artifacts']:
    lock(row['path'], 'P confirmed inheritance artifact',row['sha256'],row['bytes'])

index_ref = p['complete_literary_evidence_archive']
lock(index_ref['candidate_local_path'], 'exact archive index v9',index_ref['sha256'])
archive = jread(ROOT / index_ref['candidate_local_path'])
archive_by_original = {}
archive_by_copy = {}
for row in archive['files']:
    archive_by_original.setdefault(row['original_path'], []).append(row)
    archive_by_copy[row['candidate_local_path']] = row
bindings = jl(ROOT / (PDIR+'final-standard-inspection-v12-20261013/effective-literary-archive-bindings.jsonl'))
copy_count = 0
renamed_original_count = 0
for row in bindings:
    expected = row['sha256']
    if not any(x['sha256']==expected for x in archive_by_original.get(row['original_path'],[])):
        renamed_original_count += 1
    lock(row['original_path'], 'shared four-package literary binding; hash-only unless reading scope says otherwise', expected)
    check(bool(row['exact_copies']), 'Binding has no exact archived copy: '+row['original_path'])
    for cp in row['exact_copies']:
        indexed_copy = archive_by_copy.get(cp['candidate_local_path'])
        check(indexed_copy is not None and indexed_copy['sha256']==expected and
              indexed_copy['formal_target_path']==cp['formal_target_path'],
              'Binding exact copy absent or different in index: '+cp['candidate_local_path'])
        lock(cp['candidate_local_path'], 'exact archived copy of declared literary binding; hash-only', expected)
        copy_count += 1
checks['declared_shared_archive_bindings'] = {'originals':len(bindings), 'exact_copies':copy_count,
    'originals_reached_via_explicit_renamed_exact_copies':renamed_original_count,
    'scope':'Hash/reachability check of P-declared shared bindings. Not literary rereading of all four packages or whole archive.'}

# Automatically logged actual reads; retained displayed scope is not widened.
for row in jl(JOB/'read-log.jsonl'):
    lock(row['path'], 'actual displayed read; scope in read-log.jsonl',row['sha256'])

# These reads used direct tools before/alongside audit_read; do not invent line logs.
supplemental = {
    'AGENTS.md':'instructions read in full',
    'data/cli-construction/m3-final-ready-counters-common-20261013.txt':'common C instructions read in full',
    'data/governance/schema.md':'governance schema read',
    'docs/editorial/codex-governance.md':'governance role and evidence rules read',
    'data/nomenclature/batches/attempts/M3-other-20261007-complete/adjudication.md':'main A read in full',
    PDIR+'final-standard-other-20261013/confirmation.md':'confirmation read in full',
    PDIR+'final-standard-inspection-v12-20261013/producer-inheritance-confirmation.md':'shared confirmation read in full',
    'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-CU-producer.md':'bounded Origin/Five Elements paragraph line32',
    'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-BZ-producer.md':'bounded lines60,77',
    'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-BL-producer.md':'bounded full matched paragraphs in lines111-140; not entire range or file',
    'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/P-BZ-n2-sources.md':'bounded line18',
    'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/C-DD-item-review.md':'bounded lines19,33',
    'data/nomenclature/batches/attempts/M3-cultural-20261011-complete/C-DD-external-review.md':'bounded lines19,31,71',
    'build/cli-construction/m3-changzun-cross-package-local-20261007-ce/job-01/producer.md':'bounded full paragraphs68,80,82 and relevant context',
    'build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-02/counter-review.md':'bounded full paragraphs47,69,71 and relevant context',
}
for path, scope in supplemental.items():
    lock(path, 'direct-tool reading: ' + scope)

# Verify reached archived copies for actually used literary originals where indexed.
read_paths = {x['path'] for x in jl(JOB/'read-log.jsonl')} | set(supplemental)
read_archive_count = 0
for path in sorted(read_paths):
    if path not in inputs:
        continue
    matches = [x for x in archive_by_original.get(path,[]) if x['sha256']==inputs[path]['sha256']]
    if matches:
        cp = matches[0]
        lock(cp['candidate_local_path'], 'archive reachability for actually read original', cp['sha256'], cp.get('bytes'))
        read_archive_count += 1
checks['actually_read_originals_with_indexed_copies'] = read_archive_count

lock('build/zh-critical.txt', 'generated critical source version; hash-only whole file',
     'D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A')
lock('build/manifests/paragraphs.jsonl', 'current paragraph source; only declared windows literary-read',
     'EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204')
lock('build/manifests/source-units.jsonl', 'current heading source; supplied 15 primary heading records checked',
     'EA5035101542553EB03324434E023E7B57A21A11868B577740519E84A03FAB64')
paras = {x['paragraph_id']:x for x in jl(ROOT/'build/manifests/paragraphs.jsonl')}
units = {x['source_unit_id']:x for x in jl(ROOT/'build/manifests/source-units.jsonl')}
uses = jl(assets['actual-use-current.jsonl'])
use_by_key = {x['association']['source_key_sha256']:x for x in uses}
check(len(uses)==len(use_by_key)==304, '304 distinct aggregate source keys')
anchor_count = 0
anchor_types = Counter()
for row in uses:
    payload = row['current_projection'].get('payload',{})
    if isinstance(payload,dict) and 'zh_critical' in payload and 'context_anchor' in payload:
        anchor_count += 1
        anchor_types[payload['anchor_type']] += 1
        if payload['anchor_type']=='source-unit-heading':
            unit = units.get(payload['source_unit_id'])
            text = unit['heading_critical'] if unit else None
            check(text == payload['zh_critical'], 'Current heading mismatch: '+payload['context_anchor'])
            check(text is not None and hashlib.sha256(text.encode('utf-8')).hexdigest().upper()==payload['critical_text_sha256'], 'Heading-text hash mismatch')
        else:
            par = paras.get(payload['context_anchor'])
            check(par is not None and par['zh_critical']==payload['zh_critical'], 'Current Chinese paragraph mismatch: '+payload['context_anchor'])
            check(par is not None and par['critical_sha256']==payload['critical_text_sha256'], 'Paragraph hash mismatch')
        check(payload['critical_source_version_sha256']=='D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A', 'Anchor critical version')
check(anchor_count == 129, '129 current Chinese primary anchors')
for item in p['item_records']:
    for key in item['actual_uses'].get('source_key_sha256s',[]):
        check(key in use_by_key, 'Item actual-use key missing: '+item['item_id'])
        if key in use_by_key:
            check(item['item_id'] in use_by_key[key]['association']['linked_item_ids'], 'Item/use structural association mismatch')
window_count = 0
for path in sorted(JOB.glob('source-window-*.jsonl')):
    for par in jl(path):
        check(par == paras.get(par['paragraph_id']), 'Copied window paragraph differs: '+par['paragraph_id'])
        window_count += 1
checks['Chinese_source_and_uses'] = {'aggregate_records':len(uses),'current_primary_anchors':anchor_count,
    'anchor_types':dict(anchor_types),
    'additional_read_window_paragraph_records':window_count, 'whole_book_reread_claimed':False}

ops = jl(assets['current-P-use-carrier-operations.jsonl'])
op_counts = Counter()
for op in ops:
    op_counts['records'] += 1
    key = op.get('source_key_sha256')
    if key in use_by_key and 'json_pointer' in op and 'after' in op:
        check(resolve(use_by_key[key]['current_projection'],op['json_pointer']) == op['after'], 'Current operation after not installed: '+str(key)+op['json_pointer'])
        op_counts['after_values_checked'] += 1
checks['current_carrier_operations'] = dict(op_counts)
checks['attachment_records'] = {name:len(jl(path)) for name,path in assets.items() if path.suffix=='.jsonl'}
for name,count in {'conditional-forms-and-local-limits.jsonl':2,'current-P-explicit-historical-noops.jsonl':3,
    'current-P-use-carrier-operations.jsonl':50,'exact-P-promotion-representations.jsonl':9,
    'shared-additional-source-records.jsonl':3,'shared-package-bounded-records.jsonl':47,
    'additional-current-use-projections.jsonl':0}.items():
    check(checks['attachment_records'][name]==count, 'Attachment count differs: '+name)
lineage=jl(ROOT/(PDIR+'final-standard-other-20261013/lineage-head-interpretations.jsonl'))
check(len(lineage)==23,'Lineage interpretation count')
checks['lineage_head_interpretations']=len(lineage)

# Recheck all input bytes after the read-only QA; record drift as errors.
for entry in inputs.values():
    check(digest(ROOT/entry['path'])==entry['sha256'], 'Input changed during QA: '+entry['path'])
check(digest(ROOT/CODE)==CODE_SHA, 'Pipeline changed during QA')
write('input-locks.json', {'task_id':TASK,'batch_id':BATCH,'producer_output_sha256':P_SHA,
    'policy':'Hash-only checks do not imply full literary reading; exact reading limits in reading-scope.md and read-log.jsonl.',
    'files': sorted(inputs.values(),key=lambda x:x['path'])})
checks['input_files_locked']=len(inputs)
write('applicable-qa.json', {'task_id':TASK,'batch_id':BATCH,'status':'pass' if not errors else 'failed',
    'checks':checks,'errors':errors,'literary_findings':['F01','F02'],
    'limits':['No adjudication or receipt fabricated.','No whole M2 guard or full registry validation run.',
              'Input archive integrity is not whole-archive literary reading.','Passing QA does not erase literary rework recommendations.'],
    'pipeline_sha256':CODE_SHA})
print(json.dumps({'errors':errors,'checks':checks},ensure_ascii=False,indent=2))
raise SystemExit(1 if errors else 0)
