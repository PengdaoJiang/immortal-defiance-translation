"""Read-only, bounded attachment verification. Prints JSON; writes no files.

Uses the pinned current pipeline's hash functions. This is a comparison harness,
not an assembler, source transformation, literary decision, or acceptance gate.
"""
import csv
import importlib.util
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path('.')
sys.path.insert(0, str(ROOT))
JOB = Path(__file__).resolve().parent
PJOB = ROOT / 'build/cli-construction/resume-m2-dawn-and-literary115-20261004-g/job-01'
PIPELINE_HASH = '31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294'
import hashlib
pipeline_path = ROOT / 'scripts/novel_pipeline.py'
assert hashlib.sha256(pipeline_path.read_bytes()).hexdigest().upper() == PIPELINE_HASH
spec = importlib.util.spec_from_file_location('dawn_check_pipeline', pipeline_path)
pipeline = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pipeline
spec.loader.exec_module(pipeline)
C = pipeline.canonical_payload_sha256
H = pipeline.sha256_bytes
T = pipeline.sha256_text


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def read_tsv(path):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle, delimiter='\t'))


def pointer(obj, ptr):
    for part in ptr.strip('/').split('/'):
        obj = obj[int(part)] if isinstance(obj, list) else obj[part]
    return obj


def select_jsonl(path, key, wanted):
    selected = {}
    with path.open(encoding='utf-8-sig') as handle:
        for line in handle:
            record = json.loads(line)
            if record[key] in wanted:
                assert record[key] not in selected
                selected[record[key]] = record
    assert set(selected) == wanted
    return selected


errors = []
checks = []
file_locks = {}


def check(label, actual, expected):
    ok = actual == expected
    checks.append({'check': label, 'equal': ok})
    if not ok:
        errors.append({'check': label, 'actual': actual, 'expected': expected})
    return ok


def lock(path, expected=None):
    path = Path(path)
    if not path.is_absolute():
        path = ROOT / path
    relative = path.relative_to(ROOT).as_posix()
    value = {'path': relative, 'bytes': path.stat().st_size, 'sha256': H(path.read_bytes())}
    file_locks[relative] = value
    if expected:
        check('file:' + relative, value['sha256'], expected.upper())
    return value


patch = read_json(PJOB / 'item-fields.patch.json')
identity = read_json(PJOB / 'identity-attachments.json')
new_forms = read_tsv(PJOB / 'forms.append.tsv')
for name in ['handoff.md', 'item-fields.patch.json', 'identity-attachments.json', 'forms.append.tsv',
             'request.json', 'stdout.jsonl', 'result.md']:
    lock(PJOB / name)
lock(pipeline_path, PIPELINE_HASH)
request = read_json(PJOB / 'request.json')
events = [json.loads(line) for line in (PJOB / 'stdout.jsonl').read_text(encoding='utf-8').splitlines()]
starts = [e for e in events if e.get('type') == 'thread.started']
check('P.thread.started', starts, [{'type': 'thread.started', 'thread_id': '01a104d3-2dd7-71b1-b5d6-f1f45a3997ab'}])
check('P.request.task_id', request['task_id'], starts[0]['thread_id'])
check('P.request.status', request['status'], 'completed')
check('P.request.exit_code', request['exit_code'], 0)
check('P.turn.completed.count', sum(e.get('type') == 'turn.completed' for e in events), 1)
check('P.failed.events', [e for e in events if e.get('type') in ('turn.failed', 'error')], [])
check('P.result.lock', H((PJOB / 'result.md').read_bytes()), request['result_sha256'].upper())
with (JOB / 'stdout.jsonl').open(encoding='utf-8') as handle:
    current_start = json.loads(handle.readline())
check('C.thread.started.type', current_start['type'], 'thread.started')
check('P.and.C.distinct', starts[0]['thread_id'] != current_start['thread_id'], True)

base = patch['base']
for kind in ('items', 'forms'):
    lock(base[kind + '_path'], base[kind + '_sha256'])
    check('identity.base.' + kind, identity['current_candidate'][kind + '_path'], base[kind + '_path'])
    check('identity.base.lock.' + kind, identity['current_candidate'][kind + '_sha256'], base[kind + '_sha256'])
items = {r['item_id']: r for r in read_tsv(ROOT / base['items_path'])}
forms = read_tsv(ROOT / base['forms_path'])
auth = patch['authority']
for role in ('producer_md', 'producer_json', 'counter_review', 'adjudication'):
    lock(auth[role]['path'], auth[role]['sha256'])
old = read_json(ROOT / auth['producer_json']['path'])
check('old.payload', C(old['payload']), auth['producer_json']['payload_sha256'])
components = {c['proposal_key']: c for c in old['component_locks']}
used_components = set()


def component(key, expected):
    ref = components[key]
    obj = pointer(old, ref['pointer'])
    check('component.key:' + key, obj['proposal_key'], key)
    check('component.lock:' + key, C(obj), ref['canonical_sha256'])
    check('attachment.component.lock:' + key, C(obj), expected)
    used_components.add(key)
    return obj


def chain_ref(ref, role):
    check('chain.path:' + role, ref['path'], auth[role]['path'])
    check('chain.hash:' + role, ref.get('sha256', ref.get('file_sha256')), auth[role]['sha256'])
    check('chain.identity:' + role, ref['task_id'], auth[role]['task_id'])


expected_fields = {
    'NOM-000875': ['notes'], 'NOM-000877': ['notes'],
    'NOM-000878': ['notes', 'first_source_unit', 'context_anchor', 'depth', 'cultural_density', 'recurrence_scope', 'mistranslation_risk'],
    'NOM-000880': ['notes'], 'NOM-000881': ['notes'], 'NOM-001729': ['research_status', 'notes'],
}
check('patch.item.set', sorted(u['item_id'] for u in patch['updates']), sorted(expected_fields))
field_results = []
for u in patch['updates']:
    item = u['item_id']
    check('patch.fields:' + item, sorted(f['field'] for f in u['fields']), sorted(expected_fields[item]))
    operation = 'change_activity_status_and_attach_history' if item == 'NOM-001729' else 'replace_only_listed_fields'
    check('patch.operation:' + item, u['operation'], operation)
    check('patch.current.anchor:' + item, u['current_item_anchor'], items[item]['context_anchor'])
    for f in u['fields']:
        a = f['authority']
        ref = a['producer_component']
        comp = component(a['proposal_key'], ref['canonical_sha256'])
        check('component.pointer:' + item + '.' + f['field'], ref['pointer'], components[a['proposal_key']]['pointer'])
        check('component.target:' + item, comp['target']['item_id'], item)
        check('component.path:' + item, ref['path'], auth['producer_json']['path'])
        check('component.file.lock:' + item, ref['file_sha256'], auth['producer_json']['sha256'])
        chain_ref(a['applicable_counter_review'], 'counter_review')
        chain_ref(a['applicable_adjudication'], 'adjudication')
        check('before:' + item + '.' + f['field'], f['original_value'], items[item][f['field']])
        check('adopted:' + item + '.' + f['field'], f['adopted_value'], comp['revised_fields'][f['field']])
        field_results.append({'item_id': item, 'field': f['field'], 'before': f['original_value'],
                              'after': f['adopted_value'], 'component_key': a['proposal_key'],
                              'component_sha256': ref['canonical_sha256']})
check('field.count', len(field_results), 13)
check('1729.canonical_owner_id.stays.empty', items['NOM-001729']['canonical_owner_id'], '')

form_results = []
proposed = identity['proposed_form_appends']
check('form.count', len(new_forms), 5)
check('form.metadata.count', len(proposed), 5)
check('form.allocated.ids', [f['form_id'] for f in new_forms], [f'FORM-{i:06}' for i in range(546, 551)])
for form, meta in zip(new_forms, proposed):
    comp = component(meta['component_key'], meta['component_sha256'])
    check('form.entire.record:' + form['form_id'], {k: v for k, v in form.items() if k != 'form_id'}, comp['record'])
    for key in ('form_id', 'item_id', 'zh_form'):
        check('form.metadata:' + form['form_id'] + '.' + key, meta[key], form[key])
    check('form.metadata.anchor:' + form['form_id'], meta['anchor'], form['context_anchor'])
    check('form.producer.lock:' + form['form_id'], meta['producer_file_sha256'], auth['producer_json']['sha256'])
    chain_ref(meta['counter_review'], 'counter_review')
    chain_ref(meta['adjudication'], 'adjudication')
    same_surface = [f['form_id'] for f in forms if (f['item_id'], f['zh_form']) == (form['item_id'], form['zh_form'])]
    used_id = [f for f in forms if f['form_id'] == form['form_id']]
    check('form.no.duplicate.surface:' + form['form_id'], same_surface, [])
    check('form.id.available:' + form['form_id'], used_id, [])
    check('form.metadata.duplicate.count:' + form['form_id'], meta['prior_same_item_surface_matches'], len(same_surface))
    check('form.metadata.id.used:' + form['form_id'], meta['form_id_previously_used'], bool(used_id))
    form_results.append({'record': form, 'component_key': meta['component_key'], 'component_sha256': meta['component_sha256'],
                         'same_item_surface_matches': same_surface, 'id_used': bool(used_id)})

chains = identity['decision_chains']
dawn_chain = chains['dawn_five_rework']
check('dawn.chain.producer.id', dawn_chain['producer']['task_id'], auth['producer_task_id'])
check('dawn.chain.producer.md', dawn_chain['producer']['md'], auth['producer_md'])
check('dawn.chain.producer.json', dawn_chain['producer']['json'], auth['producer_json'])
chain_ref(dawn_chain['counter'], 'counter_review')
chain_ref(dawn_chain['adjudicator'], 'adjudication')
ret_chain = chains['retirements_1189_1199']
for role in ('producer', 'counter', 'adjudicator'):
    lock(ret_chain[role]['path'], ret_chain[role]['sha256'])
attachments = {a['item_id']: a for a in identity['attachments']}
check('attachment.items', sorted(attachments), sorted(list(expected_fields) + ['NOM-001189', 'NOM-001199']))
check('attachment.unique.count', len(identity['attachments']), 8)
retirement_results = []
for item, a in attachments.items():
    if item in expected_fields:
        ref = a['producer_component']
        comp = component(ref['key'], ref['canonical_sha256'])
        check('identity.component.item:' + item, comp['target']['item_id'], item)
        check('identity.component.file:' + item, ref['path'], auth['producer_json']['path'])
        check('identity.component.file.lock:' + item, ref['file_sha256'], auth['producer_json']['sha256'])
        check('identity.current.anchor:' + item, a['current_item_anchor'], items[item]['context_anchor'])
        chain_ref(a['counter_review'], 'counter_review')
        chain_ref(a['adjudication'], 'adjudication')
        if item == 'NOM-000878':
            check('878.proposed.anchor', a['proposed_item_anchor'], 'SU-000524-P0006')
            check('878.duplicated.form.metadata', a['form_appends'], proposed[:2])
        continue
    current = items[item]
    check('retired.current.row:' + item, C(current), a['current_candidate_record_sha256'])
    for key, value in a['verified_current_fields'].items():
        if key == 'notes_sha256':
            check('retired.notes.lock:' + item, T(current['notes']), value)
        elif key == 'adjudicated_target_item':
            check('retired.target:' + item, value, 'NOM-001289')
        else:
            check('retired.field:' + item + '.' + key, current[key], value)
    ref = a['producer_record']
    raw = (ROOT / ref['path']).read_text(encoding='utf-8-sig').splitlines()[ref['line'] - 1]
    record = json.loads(raw)
    check('retirement.record:' + item, C(record), ref['record_c'])
    check('retirement.record.item:' + item, record['item_id'], item)
    check('retirement.record.target:' + item, record['target_item_id'], 'NOM-001289')
    check('retirement.producer.identity:' + item, record['producer_task_id'], ref['task_id'])
    check('retirement.chain.record:' + item, {'item_id': item, 'line': ref['line'], 'record_c': ref['record_c']},
          next(r for r in ret_chain['producer_records'] if r['item_id'] == item))
    for key, role in [('producer_record', 'producer'), ('counter_evidence', 'counter'), ('adjudication', 'adjudicator')]:
        rr = a[key]
        check('retirement.chain.path:' + item + role, rr['path'], ret_chain[role]['path'])
        check('retirement.chain.id:' + item + role, rr['task_id'], ret_chain[role]['task_id'])
        if role != 'producer':
            check('retirement.chain.hash:' + item + role, rr['file_sha256'], ret_chain[role]['sha256'])
            cited_line = (ROOT / rr['path']).read_text(encoding='utf-8-sig').splitlines()[rr['line'] - 1]
            check('retirement.chain.cited.line:' + item + role, item in cited_line, True)
    retirement_results.append({'item_id': item, 'current_record_sha256': C(current), 'notes': current['notes'],
                               'producer_record': record, 'producer_record_c': C(record), 'field_patch_count': 0})

hist = attachments['NOM-001729']['original_history']
ret_component = component(hist['exit_component']['proposal_key'], hist['exit_component']['canonical_sha256'])
check('1729.exit.record', C(ret_component['revised_proposal_record']), hist['exit_component']['proposal_record_c'])
for key, oldkey in [('n1_ledger', 'original_n1_record'), ('package_record', 'original_package_record')]:
    ref = hist[key]
    lock(ref['path'])
    if 'line' in ref:
        raw = (ROOT / ref['path']).read_bytes().splitlines()[ref['line'] - 1]
        record = json.loads(raw)
        check('1729.history.raw', H(raw), ref['raw_sha256'])
    else:
        record = pointer(read_json(ROOT / ref['path']), ref['pointer'])
    check('1729.history.record:' + key, C(record), ref['record_c'])
    check('1729.history.original.literal:' + key, record, ret_component[oldkey]['record'])

anchor_info = patch['source_anchor_checks']
lock(anchor_info['current_critical']['path'], anchor_info['current_critical']['sha256'])
lock(anchor_info['current_paragraph_manifest']['path'], anchor_info['current_paragraph_manifest']['sha256'])
lock('build/manifests/source-units.jsonl')
ret_anchors = anchor_info['retirement_anchors_for_1189_1199']
required = {e['anchor'] for e in old['source_evidence']}
required |= {e['anchor'] for e in ret_anchors if '#heading' not in e['anchor']}
required |= {f['context_anchor'] for f in new_forms}
required |= {items[i]['context_anchor'] for i in expected_fields if '#heading' not in items[i]['context_anchor']}
paragraphs = select_jsonl(ROOT / anchor_info['current_paragraph_manifest']['path'], 'paragraph_id', required)
unit_ids = {a.split('#')[0] for a in old['heading_evidence']} | {'SU-001702'}
units = select_jsonl(ROOT / 'build/manifests/source-units.jsonl', 'source_unit_id', unit_ids)
paragraph_results = []
for e in old['source_evidence']:
    cur = paragraphs[e['anchor']]
    for key in ('critical_sha256', 'source_line'):
        check('source.' + key + ':' + e['anchor'], cur[key], e[key])
    check('source.hash.recomputed:' + e['anchor'], T(cur['zh_critical']), cur['critical_sha256'])
    check('source.excerpt:' + e['anchor'], e['excerpt'] in cur['zh_critical'], True)
    paragraph_results.append({'anchor': e['anchor'], 'source_line': cur['source_line'],
                              'locked_sha256': e['critical_sha256'], 'current_sha256': cur['critical_sha256'],
                              'patch_ids': cur['patch_ids']})
check('dawn.paragraph.count', len(paragraph_results), 78)
check('P.paragraph.summary', anchor_info['dawn_locked_paragraph_anchors'], {'count': 78, 'hash_mismatches': 0, 'source_line_mismatches': 0})
heading_results = []
for anchor, e in old['heading_evidence'].items():
    cur = units[anchor.split('#')[0]]
    check('heading.text:' + anchor, cur['heading_critical'], e['heading_critical'])
    check('heading.unit.hash:' + anchor, cur['critical_sha256'], e['critical_sha256'])
    proposal = next(a for a in anchor_info['dawn_locked_heading_anchors'] if a['anchor'] == anchor)
    check('heading.proposed.lock:' + anchor, proposal['critical_sha256'], cur['critical_sha256'])
    check('heading.proposed.patch:' + anchor, proposal['patch_ids'], cur['patch_ids'])
    check('heading.proposed.match:' + anchor, proposal['matches_locked_text'], True)
    check('heading.identity.lock:' + anchor, identity['source_anchor_checks']['dawn_headings'][anchor], cur['critical_sha256'])
    heading_results.append({'anchor': anchor, 'heading_critical': cur['heading_critical'],
                            'critical_sha256_is_source_unit_hash': cur['critical_sha256'], 'patch_ids': cur['patch_ids']})
ret_anchor_results = []
for e in ret_anchors:
    cur = units[e['anchor'].split('#')[0]] if '#heading' in e['anchor'] else paragraphs[e['anchor']]
    check('retirement.current.hash:' + e['anchor'], cur['critical_sha256'], e['critical_sha256'])
    check('retirement.no.patch:' + e['anchor'], cur['patch_ids'], [])
    check('retirement.proposed.patch:' + e['anchor'], e['patch_ids'], cur['patch_ids'])
    check('retirement.identity.hash:' + e['anchor'], identity['source_anchor_checks']['retirement_1189_1199_anchor_hashes'][e['anchor']], cur['critical_sha256'])
    ret_anchor_results.append({'anchor': e['anchor'], 'critical_sha256': cur['critical_sha256'], 'patch_ids': cur['patch_ids'],
                               'text': cur.get('zh_critical', cur.get('heading_critical')),
                               'historical_per_anchor_equality_claimed': False})
for form in new_forms:
    check('form.current.surface:' + form['form_id'], form['zh_form'] in paragraphs[form['context_anchor']]['zh_critical'], True)
check('identity.critical.hash', identity['source_anchor_checks']['current_critical_sha256'], anchor_info['current_critical']['sha256'])
check('identity.paragraph.manifest.hash', identity['source_anchor_checks']['paragraphs_manifest_sha256'], anchor_info['current_paragraph_manifest']['sha256'])
check('pipeline.metadata', patch['validation_pipeline_fingerprint'], PIPELINE_HASH)

out = {
    'artifact': 'bounded-attachment-checks', 'counter_task_id': current_start['thread_id'],
    'producer_runtime': {'task_id': starts[0]['thread_id'], 'status': request['status'], 'exit_code': request['exit_code'],
                         'finished_at': request['finished_at'], 'requested_model': request['requested_model'],
                         'requested_effort': request['requested_effort']},
    'summary': {'errors': len(errors), 'equality_checks': len(checks), 'field_differences': len(field_results),
                'new_forms': len(form_results), 'identity_attachments': len(attachments),
                'used_old_payload_components': len(used_components), 'dawn_paragraph_locks': len(paragraph_results),
                'dawn_heading_locks': len(heading_results), 'retirement_current_anchors': len(ret_anchor_results)},
    'pipeline_sha256': PIPELINE_HASH, 'errors': errors, 'file_locks': list(file_locks.values()),
    'field_checks': field_results, 'form_checks': form_results,
    'used_old_components': [components[k] for k in sorted(used_components)],
    'dawn_paragraph_checks': paragraph_results, 'dawn_heading_checks': heading_results,
    'retirement_unchanged_items': retirement_results, 'retirement_current_anchor_checks': ret_anchor_results,
    'history_limit': anchor_info['retirement_anchor_comparison_limit'],
    'equality_checks': checks,
    'authority_limit': 'Read-only equalities only; no literary re-adjudication, current PROJECT acceptance, M2 acceptance, or assembly.',
}
print(json.dumps(out, ensure_ascii=False, indent=2))
sys.exit(1 if errors else 0)
