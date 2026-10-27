"""Bounded read-only C verification; optional report writes only this unfrozen job."""
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
PJOB = ROOT / 'build/cli-construction/m3-formations-local-closures-20261007-bc/job-02'
P_ID = '01a1155d-545c-7f11-8de8-c3299399494b'
C_ID = '01a11577-a374-72e1-a66b-80184bc0d73a'

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def rows(rel):
    with (ROOT / rel).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def only(records, **selector):
    found = [r for r in records if all(r.get(k) == v for k, v in selector.items())]
    assert len(found) == 1, selector
    return found[0]

def identity(directory):
    with (directory / 'stdout.jsonl').open(encoding='utf-8') as f:
        event = json.loads(next(f))
    assert event['type'] == 'thread.started'
    return event

p_identity, c_identity = identity(PJOB), identity(JOB)
assert p_identity['thread_id'] == P_ID
assert c_identity['thread_id'] == C_ID and C_ID != P_ID
assert sha(PJOB / 'handoff-locks.json') == '023B4087F4ABBD0F8AF82119C1D1E0B6087BFE01D39D8BA137CB820B70A2F55D'
assert sha(PJOB / 'producer.md') == '67528E697BDC5A40EB28AFCB740A153D782B47E698F0D272FFAF74CD25D3FE40'
assert sha(PJOB / 'chinese-delta.json') == 'E65D5A7116A5B65A6500B384E37F3BEA09F64EC340816DB4685EDC65354B8AA0'
ph = read(PJOB / 'handoff-locks.json')
assert ph['task_id'] == P_ID
p_outputs = []
for ref in ph['output_files']:
    path = PJOB / ref['path']
    assert sha(path) == ref['sha256'] and path.stat().st_size == ref['bytes']
    p_outputs.append({'path': path.relative_to(ROOT).as_posix(), 'sha256': sha(path)})
locks = read(PJOB / 'input-locks.json')
checked_inputs = []
for ref in locks['files']:
    assert sha(ROOT / ref['path']) == ref['sha256'], ref['path']
    checked_inputs.append({'path': ref['path'], 'sha256': ref['sha256']})

current = read(PJOB / 'current-records.json')
delta = read(PJOB / 'chinese-delta.json')
assert delta['task_id'] == P_ID
manifest = read(ROOT / 'data/nomenclature/manifest.json')
assert manifest['screening_evidence'] == {'path': current['screening_path'], 'sha256': current['screening_sha256']}
screen = read(ROOT / current['screening_path'])
group = only(screen['dispositions'], group_id='M2-SCREEN-M391-0080')
assert group == current['group']
assert group['item_ids'] == ['NOM-002146']
assert group['input_ids'] == ['item:NOM-002146']
assert group['required_claim_ids'] == ['ZHOR-009328']
assert len(group['inherited_chain']['members']) == 1
member = group['inherited_chain']['members'][0]
assert member['claim_ids'] == ['ZHOR-009328']
old_evidence = []
for ref in group['evidence']:
    assert sha(ROOT / ref['path']) == ref['sha256']
    old_evidence.append(ref)

items = rows('data/nomenclature/items.tsv')
origins = rows('data/nomenclature/chinese-origins.tsv')
forms = rows('data/nomenclature/forms.tsv')
names = rows('data/nomenclature/name-analysis.tsv')
sources = rows('data/research/sources.tsv')
assert current['item'] == only(items, item_id='NOM-002146')
assert current['origins'] == [r for r in origins if r['item_id'] == 'NOM-002146']
assert current['source'] == only(sources, source_id='SRC-M2-M391-071')
assert current['local_source'] == only(sources, source_id='SRC-LOCAL-CRITICAL')
assert current['forms'] == [r for r in forms if r['item_id'] == 'NOM-002146'] == []
assert current['name_analysis'] == [r for r in names if r['item_id'] == 'NOM-002146'] == []

evidence = [json.loads(s) for s in (PJOB / 'evidence.jsonl').read_text(encoding='utf-8').splitlines()]
indexed = {r['anchor']: r for r in evidence}
assert len(evidence) == len(indexed) == 85
expected = {}
spans = {139:[(1,10)],140:[(1,6)],141:[(1,4)],142:[(7,32)],144:[(24,28)],188:[(30,35)],260:[(49,56)],318:[(65,68)],875:[(21,24),(31,34)],1111:[(34,37)],2078:[(42,45)]}
for chapter, ranges in spans.items():
    for low, high in ranges:
        for number in range(low, high+1):
            expected[f'SU-{chapter:06d}-P{number:04d}'] = None
assert set(expected) == set(indexed)
seen = set()
with (ROOT / 'build/manifests/paragraphs.jsonl').open(encoding='utf-8') as f:
    for line in f:
        r = json.loads(line)
        key = r['paragraph_id']
        if key in indexed:
            e = indexed[key]
            assert r['zh_critical'] == e['text']
            assert r['critical_sha256'] == e['sha256']
            assert hashlib.sha256(e['text'].encode('utf-8')).hexdigest().upper() == e['sha256']
            seen.add(key)
assert seen == set(indexed)
assert len(delta['changes']) == 8
field_results = []
for d in delta['changes']:
    assert sha(ROOT / d['input_path']) == d['input_sha256']
    if d['change_id'] == 'CN-01':
        target = only(items, **d['selector'])
    elif d['change_id'] == 'CN-02':
        target = only(origins, **d['selector'])
    else:
        assert d['input_path'] == current['screening_path']
        assert d['selector']['dispositions.group_id'] == group['group_id']
        target = group
        if 'inherited_chain.members.item_id' in d['selector']:
            target = only(group['inherited_chain']['members'], item_id=d['selector']['inherited_chain.members.item_id'])
    assert target[d['field']] == d['old_value']
    assert d['old_value'] != d['new_value']
    assert set(d['evidence_anchors']) <= seen
    if d['field'] == 'local_anchors':
        assert len(d['new_value']) == len({r['anchor'] for r in d['new_value']}) == 24
        for r in d['new_value']:
            assert indexed[r['anchor']]['sha256'] == r['sha256']
    field_results.append({'change_id': d['change_id'], 'field': d['field'], 'unique_selector_exact_old_value': True})
assert delta['changes'][6]['new_value'] == delta['changes'][7]['new_value']

# Existing standard functions, current state only; no proposed subject or full gate.
sys.path.insert(0, str(ROOT / 'scripts'))
spec = importlib.util.spec_from_file_location('novel_pipeline', ROOT / 'scripts/novel_pipeline.py')
pipeline = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = pipeline
spec.loader.exec_module(pipeline)
tables = {'forms': forms, 'chinese-origins': origins, 'name-analysis': names}
payload = pipeline._m2_external_inherited_member_projection(group, member, tables=tables, source_metadata={r['source_id']: r for r in sources})
member_hash = pipeline.canonical_payload_sha256(payload)
assert member_hash == member['projection_sha256']
assert [r['claim_id'] for r in payload['claims']] == ['ZHOR-009328']
item_hash = pipeline.nomenclature_item_subject_sha256('NOM-002146','M2',item_owners={'NOM-002146': current['item']},tables=tables)
assert item_hash == '47D842761BADEDECB293937FD1D3A8968BC87884FE12A0C50DA2BEFDAB1A802C'
snapshot = read(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json')
assert snapshot['chinese_projection_sha256'] == ph['source_bindings']['current_chinese_projection_sha256']
assert sha(ROOT / 'build/zh-critical.txt') == ph['source_bindings']['critical_sha256']
assert sha(ROOT / 'data/editorial/m2-chinese-nomenclature-snapshot.json') == ph['source_bindings']['m2_snapshot_sha256']

report = {
 'task_id': C_ID, 'role': 'counter-reviewer', 'result': 'passed',
 'meaning': '有限身份、锁、旧值、原文、锚和当前局部投影核验，不是文学判定、安装或PROJECT验收',
 'identity_event': c_identity, 'producer_identity_event': p_identity,
 'producer_handoff': {'path': (PJOB / 'handoff-locks.json').relative_to(ROOT).as_posix(), 'sha256': sha(PJOB / 'handoff-locks.json')},
 'producer_output_locks_checked': p_outputs,
 'producer_input_locks_checked': checked_inputs,
 'inherited_external_evidence_locks_checked': old_evidence,
 'governance_schema': {'path':'data/governance/schema.md','sha256':sha(ROOT / 'data/governance/schema.md')},
 'field_checks': field_results,
 'source_paragraphs_equal_to_B571_manifest': 85,
 'paragraph_read_ranges': spans,
 'group_member_count': 1, 'selected_claim_ids': ['ZHOR-009328'],
 'historical_unselected_claim_ids': ['ZHOR-004018','ZHOR-004019'],
 'anchors_per_level':24, 'group_member_anchors_equal':True,
 'current_member_projection_sha256':member_hash, 'current_item_M2_subject_sha256':item_hash,
 'source_bindings':ph['source_bindings'],
 'literary_coverage_note':'全文阅读责任见counter-review.md与reading-notes.md；锁验证范围不等于全部文学实读。',
 'future_subjects_computed':False, 'full_gate_run':False, 'external_or_root_files_written':False,
}
if '--write-report' in sys.argv:
    assert not (JOB / 'handoff-locks.json').exists(), 'frozen; do not overwrite'
    (JOB / 'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'result':'passed','task_id':C_ID,'P_outputs':len(p_outputs),'P_inputs':len(checked_inputs),'old_source_chain_files':len(old_evidence),'exact_deltas':len(field_results),'paragraphs':85,'anchors_each_level':24,'selected_claims':['ZHOR-009328'],'current_member_projection':member_hash,'current_item_M2_subject':item_hash},ensure_ascii=False,indent=2))
