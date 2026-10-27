"""Read-only verification by default; --freeze writes only this job's final lock."""
import csv
import hashlib
import json
import pathlib
import sys
from datetime import datetime, timezone

sys.dont_write_bytecode = True
JOB = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path(r'.')
assert JOB == ROOT/'build/cli-construction/m3-four-local-closures-20261007-bq/job-02'
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()
def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
def check_ref(ref):
    assert sha(ROOT/ref['path']) == ref['sha256'], ref['path']
def read_table(rel):
    with (ROOT/rel).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

inputs = load(JOB/'input-manifest.json')
payload = load(JOB/'old-new-payload.json')
interp = load(JOB/'selected-interpretation.proposal.json')
ev = load(JOB/'source-evidence.json')
first = (JOB/'stdout.jsonl').read_bytes().splitlines()[0]
assert json.loads(first) == inputs['identity']['record']
assert hashlib.sha256(first).hexdigest().upper() == inputs['identity']['first_line_sha256_without_line_ending']
assert inputs['producer_task_id'] == payload['producer_task_id'] == interp['producer_task_id'] == json.loads(first)['thread_id']
for ref in inputs['inputs']:
    check_ref(ref)
check_ref(payload['input_manifest'])
check_ref(interp['source_evidence'])
for key, rowkey, select in [('item_changes','old_row_assertion','item_id'), ('name_changes','old_row_assertion','name_analysis_id')]:
    change = payload[key]
    row = next(x for x in read_table(change['path']) if x[select] == change['selector'][select])
    assert row == change[rowkey]
    for field, delta in change['fields'].items():
        assert row[field] == delta['old']
        assert delta['new'] != delta['old']
assert set(payload['item_changes']['fields']) == {'notes'}
name = payload['name_changes']
assert name['fields']['structure_type']['new'] == 'han-surname-given'
assert name['fields']['surname_zh']['new'] + name['fields']['given_name_zh']['new'] == '乾风'
assert name['preserve_fields']['pinyin_form'] == name['preserve_fields']['recommended_strategy'] == ''
selected = payload['selected_interpretation_changes']
record = next(x for x in load(ROOT/selected['path'])['item_records'] if x['item_id']=='NOM-000463')
assert record == selected['old_record_assertion'] == interp['replaces_only_interpretation_of']['old_item_record']
for field, delta in selected['fields'].items():
    assert record[field] == delta['old']
    assert interp['new_fields'][field] == delta['new']
check_ref(selected['successor_proposal'])
screen = payload['screening_attachment_changes']
group = next(x for x in load(ROOT/screen['path'])['dispositions'] if x['group_id']==screen['selector']['group_id'])
assert group == screen['old_group_assertion']
assert len(group['item_ids']) == 40
assert 'in_book_interpretation' not in group
for field in ['local_anchors','evidence']:
    delta = screen['fields'][field]
    assert delta['old'] == group[field]
    assert delta['new'][:len(group[field])] == group[field]
for ref in screen['fields']['evidence']['new'][len(group['evidence']):]:
    check_ref(ref)
rows = {x['paragraph_id']:x for x in ev['paragraphs']}
assert len(rows) == ev['paragraph_count'] == 101
current = {}
for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig'):
    row = json.loads(line)
    if row['paragraph_id'] in rows:
        current[row['paragraph_id']] = row
critical = (ROOT/'build/zh-critical.txt').read_text(encoding='utf-8-sig')
for key, row in rows.items():
    assert row == {k:current[key][k] for k in row}
    assert hashlib.sha256(row['zh_critical'].encode('utf-8')).hexdigest().upper() == row['critical_sha256']
    assert row['zh_critical'] in critical
assert '在前锋的胸口' in rows['SU-000450-P0018']['zh_critical']
assert len(payload['source_anchors']) == 8
for ref in payload['source_anchors']:
    assert rows[ref['anchor']]['critical_sha256'] == ref['sha256']
assert screen['fields']['local_anchors']['new'][len(group['local_anchors']):] == payload['source_anchors']
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline
tables = {n:read_table(f'data/nomenclature/{n}.tsv') for n in ['items','forms','chinese-origins','name-analysis']}
itemhash = pipeline.nomenclature_item_subject_sha256('NOM-000463','M2',item_owners={x['item_id']:x for x in tables['items']},tables=tables)
assert itemhash == inputs['version']['current_m2_item_subject_sha256']
producer = (JOB/'producer.md').read_text(encoding='utf-8')
assert f"proposal_payload_sha256: {sha(JOB/'old-new-payload.json')}" in producer
assert inputs['producer_task_id'] in producer
report = {
    'status':'passed', 'producer_task_id':inputs['producer_task_id'],
    'checked_input_files':len(inputs['inputs']), 'source_paragraphs':len(rows), 'direct_anchors':8,
    'current_m2_item_subject_sha256':itemhash,
    'checks':['identity from own thread.started','input exact hashes','old rows/selected/group exact equality','Chinese field scope and empty English fields','critical anchors/text/hash','preserved old screening prefix and 40 members','proposal cross-links','standard pipeline M2 item subject'],
    'limits':'机械核验不表示文学采用；未执行正式装配，未生成未来收据或最终新projection。',
}
frozen = JOB/'handoff-locks.json'
if frozen.exists():
    lock = load(frozen)
    for ref in lock['outputs']:
        check_ref(ref)
    assert '--freeze' not in sys.argv, 'Already frozen'
    report['frozen_outputs_verified'] = True
elif '--freeze' in sys.argv:
    (JOB/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    outputs = ['producer.md','old-new-payload.json','selected-interpretation.proposal.json','source-evidence.json','input-manifest.json','build_delivery.py','verify_delivery.py','verification.json']
    lock = {
        'producer_task_id':inputs['producer_task_id'], 'scope_id':'NOM-000463',
        'status':'中文P已完成并冻结待独立中文C/A；未安装；未accepted',
        'identity':inputs['identity'], 'frozen_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),
        'input_manifest':{'path':(JOB/'input-manifest.json').relative_to(ROOT).as_posix(),'sha256':sha(JOB/'input-manifest.json')},
        'inputs':inputs['inputs'],
        'outputs':[{'path':(JOB/n).relative_to(ROOT).as_posix(),'sha256':sha(JOB/n)} for n in outputs],
        'formal_receipt_written':False, 'self_hash':'外置打印，不作循环自锁',
    }
    with frozen.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(lock,f,ensure_ascii=False,indent=2);f.write('\n')
    report['handoff_lock_sha256'] = sha(frozen)
print(json.dumps(report,ensure_ascii=False,indent=2))
