"""Read-only bounded checks; writes a report only in this job before freeze.

No canonical transformation, subject calculation, literary judgment or gate run.
"""
import copy
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
assert ROOT == Path('.')
assert not (JOB / 'handoff-locks.json').exists(), 'Frozen output must not be rewritten'
sys.path.insert(0, str(ROOT))


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def jsonlines(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8-sig').splitlines()]


spec = importlib.util.spec_from_file_location('novel_pipeline_bj02_readonly', ROOT / 'scripts/novel_pipeline.py')
pipeline = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pipeline
spec.loader.exec_module(pipeline)
checks = []


def check(name, value):
    checks.append({'name': name, 'pass': bool(value)})


def matching(rows, selector):
    return [i for i, row in enumerate(rows) if all(row.get(k) == v for k, v in selector.items())]


locks = read(JOB / 'input-locks.json')
delta = read(JOB / 'precise-delta.json')
anchors = read(JOB / 'source-anchors.json')
for entry in locks['files']:
    check('input lock: ' + entry['path'], pipeline.sha256_bytes((ROOT / entry['path']).read_bytes()) == entry['sha256'])
identity = json.loads((JOB / 'stdout.jsonl').read_text(encoding='utf-8-sig').splitlines()[0])
check('real identity from first thread.started', identity == locks['identity_evidence']['event'] and identity['thread_id'] == delta['producer_task_id'])
check('identity distinct from direct P, C and A', identity['thread_id'] not in ['01a1154c-ca19-79f0-944d-ed06509bd22d', '01a11568-c381-7b53-b3ab-efe82722d779', '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'])
routes = jsonlines(ROOT / delta['routing_file']['path'])
ba_dir = (ROOT / delta['baseline_entry']['path']).parent
ba_delta = read(ba_dir / 'literary-delta.json')
effective = copy.deepcopy(routes)
for op in ba_delta['current_route_replacements']:
    hits = matching(effective, op['selector'])
    check('unique inherited ba replacement: ' + op['selector']['overlay_id'], len(hits) == 1)
    if len(hits) == 1:
        effective[hits[0]] = op['replacement']
before = copy.deepcopy(effective)
pars = {x['paragraph_id']: x for x in jsonlines(ROOT / 'build/manifests/paragraphs.jsonl')}
map_rows = jsonlines(ROOT / anchors['existing_mapping_file']['path'])
ops = delta['route_overrides']
expected_ids = ['R06-ORD-001', 'U04-GRADE-57', 'U04-GRADE-62']
check('exact three selectors, no extra operation', [op['selector']['overlay_id'] for op in ops] == expected_ids)
consumption_views = []
for op in ops:
    ident = op['selector']['overlay_id']
    hits = matching(effective, op['selector'])
    check('unique selector: ' + ident, len(hits) == 1)
    if len(hits) != 1:
        continue
    i = hits[0]
    old, new, consume = op['old'], op['new'], op['consumption']
    check('exact old record: ' + ident, effective[i] == old)
    effective[i] = new
    check('selector identity retained: ' + ident, all(new[k] == v for k, v in op['selector'].items()))
    check('old reader retained and new P identified: ' + ident, new['reader_task_id'] == old['reader_task_id'] and new['producer_task_id'] == identity['thread_id'])
    p = pars[new['source_anchor']]
    text = p['zh_critical']
    check('paragraph hash: ' + ident, pipeline.sha256_text(text) == p['critical_sha256'] == old['source_paragraph_sha256'] == new['source_paragraph_sha256'])
    check('B571 binding: ' + ident, new['source_critical_sha256'] == delta['source_binding']['critical_sha256'])
    start, stop = new['source_span']
    check('complete lexical span: ' + ident, text[start:stop] == new['source_surface'] == new['expanded_source_unit'])
    trigger = consume['original_trigger']
    ts, te = trigger['source_span']
    check('original literal trigger preserved: ' + ident, [ts, te] == old['source_span'] and text[ts:te] == old['source_surface'] == trigger['source_surface'])
    cs, ce = consume['source_span']
    check('complete consumption span: ' + ident, text[cs:ce] == consume['source_unit'] and cs <= start < stop <= ce)
    check('one emission; no new objects, hits or routes: ' + ident, consume['english_emissions'] == 1 and all(consume[k] == 0 for k in ['new_objects', 'new_map_hits', 'new_route_records']))
    for covered in consume['covered_existing_map_uses']:
        selector = {k: v for k, v in covered.items() if k != 'form_id'}
        found = [row for row in map_rows if all(row.get(k) == v for k, v in selector.items()) and any(x['form_id'] == covered['form_id'] for x in row['registered_relation'])]
        check('exact covered original map use: ' + ident + '/' + covered['surface'], len(found) == 1 and cs <= covered['span_start'] < covered['span_end'] <= ce)
    if ident.startswith('U04'):
        prefix = consume['determiner_prefix']
        check('one determiner prefix: ' + ident, text[slice(*prefix['source_span'])] == prefix['source_surface'] == '一股' and prefix['source_span'] == [cs, start])
        check('selected characteristic-of English: ' + ident, new['english_unit'] == 'an aura characteristic of a secondary Void-Nie-grade magic treasure' and new['target_item_ids'] == ['NOM-001055'])
    consumption_views.append({'selector': ident, 'source_anchor': new['source_anchor'], 'lexical_span': [start, stop], 'consumed_span': [cs, ce], 'consumed_text': text[cs:ce], 'unconsumed_prefix': text[:cs], 'unconsumed_suffix': text[ce:], 'english_unit': new['english_unit'], 'emissions': 1})

changed = [after.get('overlay_id') for old, after in zip(before, effective) if old != after]
check('exactly three changed effective records', len(effective) == len(before) == 1638 and sorted(changed) == sorted(expected_ids))
check('remaining 1635 effective records unchanged', sum(a == b for a, b in zip(before, effective)) == 1635)
protected = ['M1-01', 'M1-02', 'M1-03', 'M1-04', 'U04-GRADE-39', 'U04-GRADE-40', 'U04-GRADE-42', 'U04-GRADE-74']
for ident in protected:
    x = [a for a in before if a.get('overlay_id') == ident]
    y = [a for a in effective if a.get('overlay_id') == ident]
    check('protected effective record: ' + ident, len(x) == len(y) == 1 and x == y)
positive = ops[0]['new']
check('exact four-realm English and five existing interfaces', positive['english_unit'] == 'the Four Void Realms: Void-Nie, Void Spirit, Void Mystery, and Void Ordeal' and positive['target_item_ids'] == ['NOM-001051', 'NOM-001055', 'NOM-001009', 'NOM-001056', 'NOM-001054'] and 'NOM-001981' not in positive['target_item_ids'])
choices = jsonlines((ROOT / delta['routing_file']['path']).parent / 'item-choices.jsonl')
byid = {row['item_id']: row for row in choices}
check('all five interfaces already present; form identity intact', all(k in byid for k in positive['target_item_ids']) and any(x['form_id'] == 'FORM-000190' and x['zh_form'] == '空之四境' and x['producer_choice'] == 'Four Void Realms' for x in byid['NOM-001051']['current_forms']))
earlier = ops[0]['consumption']
check('earlier 空涅 is outside the enumeration', pars[positive['source_anchor']]['zh_critical'][slice(*earlier['outside_source_span'])] == '空涅' and earlier['outside_source_span'][1] <= positive['source_span'][0])
check('only original five mapping rows captured', len(anchors['existing_map_uses_at_three_target_paragraphs']) == 5 and anchors['existing_map_uses_at_three_target_paragraphs'] == [x for x in map_rows if x['source_anchor'] in {op['new']['source_anchor'] for op in ops}])
expected_paragraphs = {f'SU-{c:06d}-P{x:04d}' for c, lo, hi in [(1354, 30, 35), (1178, 48, 52), (1182, 18, 23)] for x in range(lo, hi + 1)}
check('17 complete paragraphs; no omissions', len(anchors['paragraphs']) == 17 and {p['paragraph_id'] for p in anchors['paragraphs']} == expected_paragraphs)
for p in anchors['paragraphs']:
    check('exact full source paragraph: ' + p['paragraph_id'], all(pars[p['paragraph_id']][k] == v for k, v in p.items()) and pipeline.sha256_text(p['zh_critical']) == p['critical_sha256'])
exp = delta['explanation_overrides']
prose = (ROOT / exp['file']).read_text(encoding='utf-8-sig')
check('exact three effective explanation overrides', len(exp['operations']) == 3)
for number, op in enumerate(exp['operations'], 1):
    check('unique exact old prose: ' + str(number), prose.count(op['old']) == 1 and op['new'] != op['old'])
    prose = prose.replace(op['old'], op['new'])
m2 = read(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
check('inherited M2 B571/F0CA binding unchanged', m2['source_critical_sha256'] == delta['source_binding']['critical_sha256'] and m2['chinese_projection_sha256'] == delta['source_binding']['chinese_projection_sha256'])
check('no future subject or receipt', delta['formal_subject'] is None and delta['formal_receipt'] is None)
report = {'status': 'pass' if all(c['pass'] for c in checks) else 'fail', 'producer_task_id': identity['thread_id'], 'checked_delta_sha256': pipeline.sha256_bytes((JOB / 'precise-delta.json').read_bytes()), 'checks': checks, 'counts': {'locked_inputs': len(locks['files']), 'route_replacements': 3, 'inherited_unchanged_routes': 1635, 'explanation_overrides': 3, 'full_source_paragraphs': 17, 'new_objects': 0, 'new_mapping_hits': 0}, 'consumption_views': consumption_views, 'standard_functions': ['sha256_bytes', 'sha256_text'], 'limits': 'This validates local identity, equality, anchors and consumption boundaries only. It is not bilingual C, adjudication, all-book QA, assembly, a stage subject, receipt or acceptance. No English paragraph translation produced.'}
(JOB / 'verification.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'status': report['status'], 'checks': len(checks), 'failures': [c['name'] for c in checks if not c['pass']], 'delta_sha256': report['checked_delta_sha256']}, ensure_ascii=False))
if report['status'] != 'pass':
    raise SystemExit(1)
