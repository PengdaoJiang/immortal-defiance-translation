"""Build this job's unsubmitted proposal only; never install repository data."""
import copy
import csv
import hashlib
import json
import pathlib
import sys

sys.dont_write_bytecode = True
JOB = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path(r'.')
assert JOB == ROOT / 'build/cli-construction/m3-four-local-closures-20261007-bq/job-02'
assert not (JOB / 'handoff-locks.json').exists(), 'Frozen: do not regenerate'
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as pipeline

ITEM = 'NOM-000463'
def digest(b):
    return hashlib.sha256(b).hexdigest().upper()
def readj(rel):
    return json.loads((ROOT / rel).read_text(encoding='utf-8-sig'))
def table(name):
    with (ROOT / f'data/nomenclature/{name}.tsv').open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))
def writej(name, value):
    (JOB / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
def ref(path):
    p = pathlib.Path(path)
    if not p.is_absolute():
        p = ROOT / p
    return {'path': p.relative_to(ROOT).as_posix(), 'sha256': digest(p.read_bytes())}

identity_line = (JOB / 'stdout.jsonl').read_bytes().splitlines()[0]
identity = json.loads(identity_line)
assert identity['type'] == 'thread.started'
TASK = identity['thread_id']
assert TASK == '01a115aa-f8fc-7da3-b716-e9c1d780667e'
AP = 'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-06/'
CP = 'build/cli-construction/m3-species-persons-counters-20261007-bh/job-02/'
SELECTED = 'data/nomenclature/batches/M2-N1-0024.m2-repair-20260828.producer.json'
SCREEN = 'build/cli-construction/m2-local-version-bind-producer-20261007-g/job-01/build/candidate-root/nomenclature/input-dispositions.json'
SNAP = 'data/editorial/m2-chinese-nomenclature-snapshot.json'
expected = {
    AP+'handoff-locks.json': '9107B054DA09D7BBCAC305B2EB636C5C3C45841BF1FD86612870B053FA67AF2A',
    CP+'handoff-locks.json': '2C35054E3E87F89A44365B8D79B93DDFAF4FD8F9030BAE9FB43988BA87861180',
    SNAP: 'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA',
    'build/zh-critical.txt': 'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0',
    'build/manifests/paragraphs.jsonl': '4D6960D72CB039F5C23557820204448EAB82B8301E06C9F21AC8B3FEB40328BD',
    SCREEN: '83ACC5C2193ED3A6F25DF305BA013CA8EBEB9FEBE67AAF61BA3EF12B07CC53D4',
}
for rel, sha in expected.items():
    assert ref(rel)['sha256'] == sha, rel
for base, names in [(AP, ['producer.md','decisions.md']), (CP, ['counter-review.md','use-review.md'])]:
    lock = readj(base+'handoff-locks.json')
    for entry in lock['outputs']:
        if pathlib.Path(entry['path']).name in names:
            assert ref(entry['path'])['sha256'] == entry['sha256']

paths = [
    'AGENTS.md', 'data/governance/schema.md', 'data/nomenclature/schema.md',
    'data/nomenclature/batches/attempts/M3-persons-20261007-local-issues/adjudication.md',
    *expected.keys(), AP+'producer.md', AP+'decisions.md', CP+'counter-review.md', CP+'use-review.md',
    'build/manifests/source-units.jsonl', 'data/nomenclature/manifest.json',
    *[f'data/nomenclature/{n}.tsv' for n in ['items','name-analysis','dossiers','chinese-origins','forms']],
    SELECTED,
    'data/nomenclature/discovery/m2-n1-final-producer-literary-ledger.jsonl',
    'data/nomenclature/discovery/m2-repair-20260828-literary-morphology-ledger.jsonl',
    'data/nomenclature/discovery/r1-20261004-items-0001-1100-external-screening.dispositions.json',
    'build/cli-construction/resume-m2-items-first-screening-20261003-a/job-01/screening.md',
    'scripts/novel_pipeline.py', 'scripts/pipeline_governance.py',
    'scripts/m2_recall_projection.py', 'scripts/m3_m2_validation_reuse.py',
]
tables = {n: table(n) for n in ['items','name-analysis','dossiers','chinese-origins','forms']}
item = next(x for x in tables['items'] if x['item_id'] == ITEM)
name = next(x for x in tables['name-analysis'] if x['name_analysis_id'] == 'NAME-001033')
selected_doc = readj(SELECTED)
selected = next(x for x in selected_doc['item_records'] if x['item_id'] == ITEM)
screen = readj(SCREEN)
group = next(x for x in screen['dispositions'] if 'item:'+ITEM in x['input_ids'])
assert group['group_id'] == 'M2-SCREEN-NEG-FIRST-N02'
assert group['mode'] == 'no-additional-external'
assert 'in_book_interpretation' not in group
assert name['structure_type'] == 'non-han-or-uncertain'
assert name['surname_zh'] == name['given_name_zh'] == name['pinyin_form'] == name['recommended_strategy'] == ''
assert '没有姓乾、名风的内证' in name['allusion_or_resonance']
snapshot = readj(SNAP)
current_subject = pipeline.nomenclature_item_subject_sha256(
    ITEM, 'M2', item_owners={x['item_id']:x for x in tables['items']}, tables=tables)
input_manifest = {
    'producer_task_id': TASK,
    'identity': {'source': (JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),
                 'record': identity, 'first_line_sha256_without_line_ending': digest(identity_line)},
    'scope_id': ITEM, 'inputs': [ref(p) for p in dict.fromkeys(paths)],
    'read_scope': 'A的R1；ay与bh中乾风/450P18直接相关段；现行NOM-000463 items/NAME/selected中文记录、挂接DOS与ZHOR；筛选仅N02和该项行/成员；源文完整段窗口见source-evidence.json。完整文件哈希不表示全文审阅。代码仅读相关subject/projection/装配契约，依赖模块只作执行锁。',
    'version': {'critical_sha256': expected['build/zh-critical.txt'],
                'm2_snapshot_sha256': expected[SNAP],
                'chinese_projection_sha256': snapshot['chinese_projection_sha256'],
                'screening_sha256': expected[SCREEN],
                'current_m2_item_subject_sha256': current_subject,
                'historical_selected_item_subject_sha256': selected['item_subject_sha256'],
                'historical_selected_batch_subject_sha256': selected_doc['subject_sha256']},
}
writej('input-manifest.json', input_manifest)

windows = {352:[(1,14),(23,55)],405:[(30,42)],450:[(12,24),(52,59)],451:[(1,12),(32,39)]}
paragraphs = {}
for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8-sig'):
    row = json.loads(line)
    u = int(row['source_unit_id'].split('-')[1])
    if u in windows and any(a<=row['ordinal']<=b for a,b in windows[u]):
        paragraphs[row['paragraph_id']] = row
critical = (ROOT/'build/zh-critical.txt').read_text(encoding='utf-8-sig')
for row in paragraphs.values():
    assert digest(row['zh_critical'].encode('utf-8')) == row['critical_sha256']
    assert row['zh_critical'] in critical
unit = next(json.loads(line) for line in (ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8-sig') if json.loads(line)['source_unit_id']=='SU-000352')
evidence = {
    'source_id': 'SRC-LOCAL-CRITICAL', 'accessed_at': '2026-10-07',
    'source': ref('build/zh-critical.txt'), 'paragraph_manifest': ref('build/manifests/paragraphs.jsonl'),
    'heading': {'anchor':'SU-000352#heading', 'text':unit['heading_critical'], 'sha256':unit['source_anchor_sha256']},
    'windows': {str(k):v for k,v in windows.items()},
    'paragraph_count': len(paragraphs),
    'paragraphs': [{k:row[k] for k in ['paragraph_id','source_unit_id','ordinal','source_line','zh_critical','critical_sha256','patch_ids']} for row in paragraphs.values()],
    'limits': '为姓界判断回读的局部完整段及邻文；不是乾风全用法、全人物史或全书查漏。450P0018保持前锋原字。',
}
writej('source-evidence.json', evidence)

morphology = '[乾（姓）]＋[风（单字名）]。'
rationale = 'SU-000352#heading、SU-000352-P0025—P0026及P0037确立完整人物称名“乾风”；SU-000450-P0059“我乾家老祖”的说话者由SU-000451-P0001“乾风说完”明确，SU-000451-P0008叙述“他乾家一族”并再称“乾家”，与SU-000405-P0038、SU-000451-P0036由乾风说出的“乾某”相互支持，可确认乾为姓、风为单字名。此判断不以单独某字自称、姓表或既有外语拼写为据。'
uncertainty = '中文姓—名结构可确认；字音、取名寓意、是否出生时所取之名、赐改名经过及具体父系传承未证，不由姓界补定。'
anchors = ['SU-000352-P0025','SU-000352-P0026','SU-000352-P0037','SU-000405-P0038','SU-000450-P0059','SU-000451-P0001','SU-000451-P0008','SU-000451-P0036']
new_selected_fields = {
    'morphology': morphology, 'morphology_rationale': rationale,
    'uncertainty_confidence': uncertainty,
    'search_scope': '本次局部姓名结构补核：SU-000352#heading；SU-000352-P0023—P0055、SU-000405-P0030—P0042、SU-000450-P0052—P0059与SU-000451-P0001—P0012、P0032—P0039；另读SU-000450-P0012—P0024只核P0018前锋的当地同指。既有全量称名阅读及其它未变本书义沿原锁稿，不冒本P重读。',
}
interpretation = {
    'producer_task_id': TASK, 'scope_id': ITEM, 'status': 'producer-proposal-not-accepted',
    'replaces_only_interpretation_of': {'path':SELECTED,'selector':{'item_id':ITEM}, 'old_item_record':selected},
    'new_fields': new_selected_fields,
    'inherited_unchanged_fields': {k:selected[k] for k in ['alignment_issue_ids','counterexamples','novel_sense','upstream_or_no_source']},
    'source_id': 'SRC-LOCAL-CRITICAL', 'accessed_at':'2026-10-07',
    'direct_anchors': anchors, 'source_evidence':ref(JOB/'source-evidence.json'),
    'scope_limit': '只确认既用称名的中文姓—名边界；不产生新外源、英语、源字或人物身份合并结论。',
}
writej('selected-interpretation.proposal.json', interpretation)

new_notes = item['notes'].replace('“乾风”（意义性完整称名，姓氏结构未决）。', morphology).replace(
    '高：自报、同门称呼与人物行动链明确；称名是否本名或道号未明。', uncertainty).replace(
    '证据锚：SU-000352#heading。',
    '证据锚：SU-000352#heading；SU-000352-P0025、SU-000352-P0026、SU-000352-P0037；SU-000405-P0038；SU-000450-P0059—SU-000451-P0001；SU-000451-P0008、SU-000451-P0036。')
new_name_fields = {
    'structure_type':'han-surname-given', 'surname_zh':'乾', 'given_name_zh':'风',
    'literal_elements':morphology,
    'allusion_or_resonance':'构形说明：'+rationale+'；局部排除：'+selected['counterexamples'],
    'notes':'NOM-000463局部中文结构后继提案；原NAME-001033的姓界未决/无内证判断由本文具锚判断接替，其旧文与旧锁保留。对象初见锚仍为SU-000352#heading。'+uncertainty+' 独立中文C/A完成前本行不表示采用，不沿用旧审裁收据。',
}
screen_text = '仅对NOM-000463的当前中文解释作局部替代：'+morphology+rationale+uncertainty+' 原N02为历史筛选路由，组内其余39项不变；本项no-additional-external去向不变，不把姓界判断扩成字音、完整词源或宗教身份结论。旧筛选稿关于本项“姓氏结构未决”的解释保留为旧版本，不再作为本项当前姓界依据。'
new_anchor_refs = [{'anchor':a, 'sha256':paragraphs[a]['critical_sha256']} for a in anchors]
new_evidence_refs = [ref(JOB/'selected-interpretation.proposal.json'),ref(JOB/'source-evidence.json')]
payload = {
    'schema_version':1, 'producer_task_id':TASK, 'scope_id':ITEM,
    'status':'proposal-for-independent-Chinese-C-and-A; not installed; not accepted',
    'input_manifest':ref(JOB/'input-manifest.json'),
    'item_changes': {'path':'data/nomenclature/items.tsv','selector':{'item_id':ITEM},
        'old_row_assertion':item, 'fields':{'notes':{'old':item['notes'],'new':new_notes}}},
    'name_changes': {'path':'data/nomenclature/name-analysis.tsv','selector':{'name_analysis_id':'NAME-001033'},
        'old_row_assertion':name,
        'fields':{k:{'old':name[k],'new':v} for k,v in new_name_fields.items()},
        'preserve_fields':{k:name[k] for k in ['item_id','pinyin_form','relationship_scope','disclosure_constraint','recommended_strategy']},
        'installation':'这些old/new为语义差分，不是原位覆写许可。按正式m2-repair-assemble生命周期规则保留NAME-001033旧实质字段，另设后继行；后继唯一NAME ID由主任务装配时分配，受审中文字段按此载荷固定。NAME-000064/NAME-000335及其既有status、指针与全文不动。状态/收据待真实C/A，本文不填未来收据。'},
    'selected_interpretation_changes': {'path':SELECTED,'selector':{'item_records.item_id':ITEM},
        'old_record_assertion':selected,
        'fields':{k:{'old':selected[k],'new':v} for k,v in new_selected_fields.items()},
        'successor_proposal':ref(JOB/'selected-interpretation.proposal.json'),
        'installation':'旧selected producer和literary ledger均为锁稿，不改写；新记录在本项实际替代包中承接未变意义，并绑定装配后实算的新item subject。'},
    'screening_attachment_changes': {'path':SCREEN,'selector':{'group_id':group['group_id']},
        'old_group_assertion':group,
        'fields':{
            'in_book_interpretation':{'old_exists':False,'old':None,'new':screen_text},
            'local_anchors':{'old':group['local_anchors'],'new':group['local_anchors']+new_anchor_refs},
            'evidence':{'old':group['evidence'],'new':group['evidence']+new_evidence_refs}},
        'preserve':{'mode':group['mode'],'input_ids':group['input_ids'],'item_ids':group['item_ids'],'required_claim_ids':group['required_claim_ids']},
        'installation':'不修改此锁定筛选文件；在下一完整受控筛选候选中施用这些字段差分。当前新evidence只指向本job锁定P/源段，供C/A核验；正式安装须按实际落盘后的data/docs文稿及真实C/A补齐证据引用并重算文件锁。不得将本P提案当作accepted证据。'},
    'unchanged_direct_attachments': {
        'dossier':next(x for x in tables['dossiers'] if x['dossier_id']=='DOS-007054'),
        'origin_claim':next(x for x in tables['chinese-origins'] if x['claim_id']=='ZHOR-007029'),
        'disposition':'ZHOR-007029只证明题名和人物词界，未声称无姓界内证，保留实质不扩成姓界证据；DOS-007054 member-of→NOM-001973的归属沿原义，旧链不替本修订签名。若实际替代包使旧DOS/链失效，仅由主任务作适用生命周期与新挂接。',
        'forms':'不新增独立乾某/前锋别名；乾某为当地自称构式，前锋只作450P18当地同指界限。本份不改变乾家对象。'},
    'source_anchors':new_anchor_refs,
    'm2_impact':{
        **input_manifest['version'],
        'changed_subject_fields':['items.notes','name-analysis的上述中文字段与最终后继行身份','本项替代中文解释及适用dossier挂接','screening N02本项解释/evidence/local_anchors'],
        'binding':'正式后继NAME ID、替代dossier及真实收据尚未产生，不预报最终M2 item/batch/PROJECT/projection新hash。独立中文C审本payload与producer实字节，适格A审锁定P/C并明确裁定；主任务随后以standard pipeline受控装配重算受影响item、实际包、筛选文件、中文projection和PROJECT/snapshot绑定。原snapshot接受仅属旧版本；不得用其旧hash表示新语义已通过。未变对象与M1沿原证据，不重开全M2文学研究。'},
    'not_authorized_here':['源字补丁','英语候选/拼音新值','其它人物疑字清理','正式表和收据写入'],
}
writej('old-new-payload.json', payload)
print(json.dumps({'task_id':TASK,'paragraph_count':len(paragraphs),'current_m2_item_subject_sha256':current_subject,
                  'payload_sha256':ref(JOB/'old-new-payload.json')['sha256']},ensure_ascii=False))
