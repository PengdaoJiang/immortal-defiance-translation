#!/usr/bin/env python3
"""Read locked inputs; emit apply_patch text only, or run the unchanged standard validator.

No file is written by this script. Generated artifacts are materialized with apply_patch.
The exact 24 real census records are an explicit local diagnostic scope, not PROJECT.
"""
from __future__ import annotations
import ast
import copy
import csv
import difflib
import hashlib
import io
import json
import sys
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = JOB.parents[3]
PJOB = ROOT / 'build/cli-construction/resume-m2-last24-payload-20261004-e/job-01'
BASE = ROOT / 'build/staging/m2-external-20261004-current-candidate/nomenclature'
C_TASK = '01a104d6-0bca-79f3-a5ac-f66c510ac62d'
P_TASK = '01a1049e-48c0-7b90-81bd-515ff570833e'
PIPELINE_SHA = '31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294'
PLOCKS = {
    'handoff.md': 'C9DC1D7BC14E96B69B434479F8DC76944878009754893AD948041C7C7F01054E',
    'request.json': '6301797D7C59F39B81BF8BC7A50B46B2511C64430B326F30E6274FF6F534BBAD',
    'stdout.jsonl': 'A07E49149C18295DAECB6D4BBFFEC845AB0678A96C0385EC7CC95C194AC1D1E5',
    'payload/chinese-origins.tsv': '645302AAB482456F46FD4541BFA768A2D0CD789FC86F4DA5570A708B97169629',
    'payload/sources.tsv': '7B3154981BC1EC0A646104A85B30F944A6072E8566F9E115F6CAF8B405D77FB3',
    'payload/input-dispositions.fragment.json': 'D26A1FEEA5CA80FDD49D759B85FB745DFB5D4BFC05F7E94EC2FB846ADBC27564',
    'generate_payload.py': 'C5D4E70EF4CE76E621636688417AF9C7AE59DBC736BA41F6AEED1777B4F1B7FF',
}
BASE_LOCKS = {
    'items.tsv': 'BF0942E4B7C7D2ACEC4215A6F96B0D8F0615310C2527A2FA10C9FC68AE27B7FF',
    'name-analysis.tsv': 'FAA46258EA412F82A0651BF4C9D2702541B547ED0E4CD95E88F7E557E9623A8C',
    'forms.tsv': '4045C849B5422AE3CA057F01C1ADFC196D0CBF6CD379D58FF6811EECD09DCB04',
}
DEPENDENCIES = {
    'scripts/novel_pipeline.py': PIPELINE_SHA,
    'scripts/pipeline_governance.py': '29B559D8D9FB5022A5B62986FAEA0AF25A8AB0039FE5F4D097386F96D09D14AC',
    'scripts/m2_recall_projection.py': 'BE4A0F11186A5F2E89D4AC2F9E91B11CBF03BFFE34D279656FC33CC825BE5775',
    'data/research/sources.tsv': 'E546C05DE99EA08F48C4BF4BAA974474D565754E0E9A4E2A577AF5DCAB41CE66',
    'data/governance/task-receipts.tsv': '878894B9C11FE09E1465E2268CD3252CA0560E20B49CD81A71FC543386852E3A',
    'build/zh-critical.txt': 'D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00',
    'build/manifests/paragraphs.jsonl': '86572BC3DFF9B2AE4E7BAECEB4906BBE2F93E4B9FA67DB209E07F6AD9DBB6FDB',
    'build/manifests/source-units.jsonl': '8DCBAE75A03321343D21F290B8DA3E9B5262866D620DCB47FC9A3C8D095E9E20',
    'build/cli-construction/root-m2-three-social-projection-20261004-b/chinese-origins.tsv': '9DAD828803495F66B2B161B173DF4B02518C1476F7AEE7403ECB1008A42AD926',
    'build/cli-construction/root-m2-three-social-projection-20261004-b/sources.tsv': '14F9DF23292EBE664F952C15C41D376591E2DECD9F43B130D6BC016DD6F3C52E',
    'build/cli-construction/root-m2-eighteen-known-projection-20261004-b/chinese-origins.tsv': '69CC1DCC034FF2A874631C013F4D3BB044C5F8BE711FBB7D31CE4295B5300D57',
    'build/cli-construction/root-m2-eighteen-known-projection-20261004-b/sources.tsv': '059167209970C5103D8924EBA82A1C56D2154DE5B2FB28ED79DEC82EB4A4786A',
}

def sha(data):
    return hashlib.sha256(data).hexdigest().upper()

def lock(path, expected):
    actual = sha(path.read_bytes())
    assert actual == expected, (str(path), expected, actual)

def read_tsv(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream, delimiter='\t')
        header = reader.fieldnames
        rows = list(reader)
    assert all(None not in row for row in rows)
    return header, rows

def tsv(header, rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=header, delimiter='\t', lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()

def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=False) + '\n'

def rel(path):
    return path.relative_to(ROOT).as_posix()

def ref(path):
    return {'path': rel(path), 'sha256': sha(path.read_bytes())}

def started(job):
    with (job / 'stdout.jsonl').open(encoding='utf-8') as stream:
        first = json.loads(next(stream))
    assert first['type'] == 'thread.started'
    return first['thread_id']

def initial_checks():
    assert started(PJOB) == P_TASK
    assert started(JOB) == C_TASK and C_TASK != P_TASK
    for job, model, effort in [(PJOB, 'gpt-6-luna', 'max'), (JOB, 'gpt-6-astra', 'xhigh')]:
        request = json.loads((job / 'request.json').read_text(encoding='utf-8-sig'))
        assert request['requested_model'] == model and request['requested_effort'] == effort
    for name, digest in PLOCKS.items():
        lock(PJOB / name, digest)
    for name, digest in BASE_LOCKS.items():
        lock(BASE / name, digest)
    for name, digest in DEPENDENCIES.items():
        lock(ROOT / name, digest)


initial_checks()
sys.path.insert(0, str(ROOT))
from scripts import novel_pipeline as p


def prepare():
    oh, original_claims = read_tsv(PJOB / 'payload/chinese-origins.tsv')
    sh, original_sources = read_tsv(PJOB / 'payload/sources.tsv')
    original_document = json.loads((PJOB / 'payload/input-dispositions.fragment.json').read_text(encoding='utf-8'))
    old_claim_map = {row['claim_id']:row for row in original_claims}
    old_source_map = {row['source_id']:row for row in original_sources}
    projected_claim_count = projected_source_count = 0
    for stem in ('root-m2-three-social-projection-20261004-b','root-m2-eighteen-known-projection-20261004-b'):
        projection_dir = ROOT/'build/cli-construction'/stem
        for old in read_tsv(projection_dir/'chinese-origins.tsv')[1]:
            actual = old_claim_map[old['claim_id']]
            assert all(old[k] == actual[k] for k in old if k not in {'status','evidence_receipt_id'})
            projected_claim_count += 1
        for old in read_tsv(projection_dir/'sources.tsv')[1]:
            assert old_source_map[old['source_id']] == old
            projected_source_count += 1
    assert projected_claim_count == 53 and projected_source_count == 10
    ih, items = read_tsv(BASE / 'items.tsv')
    nh, names = read_tsv(BASE / 'name-analysis.tsv')
    _, registry = read_tsv(ROOT / 'data/research/sources.tsv')
    assert tuple(oh) == p.NOMENCLATURE_TABLE_SCHEMAS['chinese-origins']
    assert tuple(sh) == p.RESEARCH_SOURCE_HEADER
    item_map = {row['item_id']: row for row in items}
    assert len(item_map) == len(items) == 3338
    census = p.m2_external_input_census(item_map)
    assert len(census) == 3765
    wanted = {f'item:NOM-{n:06d}' for n in range(3338, 3359)} | {'item:NOM-000698','item:NOM-001109','item:NOM-003336'}
    assert {k for g in original_document['dispositions'] for k in g['input_ids']} == wanted
    assert len(original_document['dispositions']) == 24
    _, forms = read_tsv(BASE/'forms.tsv')
    for n in range(3338,3359):
        item_id = f'NOM-{n:06d}'
        token = item_map[item_id]['zh_form']
        assert [r['item_id'] for r in items if r['zh_form'] == token] == [item_id]
        assert not [r for r in forms if r.get('zh_form') == token and r['item_id'] != item_id]
    claims = copy.deepcopy(original_claims)
    sources = copy.deepcopy(original_sources)
    document = copy.deepcopy(original_document)
    groups = {g['item_ids'][0]: g for g in document['dispositions']}
    claim_map = {row['claim_id']: row for row in claims}
    name_map = {row['name_analysis_id']: row for row in names}
    deltas = []

    def change(table, row, key, field, new, reason):
        old = row[field]
        assert old != new, (table, row[key], field)
        deltas.append({'table': table, 'key': {key: row[key]}, 'field': field, 'before': old, 'after': new, 'reason': reason})
        row[field] = new

    # These are inherited A/C corrections, not new external research.
    old_phrase = '保留柳眉当地表里有情、内心冷漠'
    new_phrase = '保留柳眉当地外有情而内无情、内心冷漠'
    for table, row, key in [('chinese-origins', claim_map['ZHOR-007238'], 'claim_id'), ('items', item_map['NOM-003353'], 'item_id')]:
        assert old_phrase in row['notes']
        change(table, row, key, 'notes', row['notes'].replace(old_phrase, new_phrase), '十一文化C第6项外有情而内无情；A完整采用该边界。当前371P56/P64另核相符。')
    change('chinese-origins', claim_map['ZHOR-007250'], 'claim_id', 'accessed_at', '2026-10-03', '十一文化A明示S10继承P/C于10月3日实访，本A未重开；10月4日装配不是新的访问。')
    for field in ('claim_text', 'evidence_excerpt_or_fact'):
        row = claim_map['ZHOR-007246']
        assert '入侵、占星、撤离' in row[field]
        change('chinese-origins', row, 'claim_id', field, row[field].replace('入侵、占星、撤离', '入侵、星体被占、撤离'), '按十一文化P/C/A第9项明确星体被占的既有含义，避免占星缩写与术数词混淆。')
    change('chinese-origins', claim_map['ZHOR-020254'], 'claim_id', 'source_id', 'SRC-MOE-REVISED', '祭祀最新A明确复用既有SRC-MOE-REVISED，不为88912同页新造来源；访问仍归10月4日C。')
    removed = [row for row in sources if row['source_id'] == 'SRC-M2-LAST24-003']
    assert len(removed) == 1
    sources = [row for row in sources if row['source_id'] != 'SRC-M2-LAST24-003']
    deltas.append({'table':'sources', 'key':{'source_id':'SRC-M2-LAST24-003'}, 'field':'$row', 'before':removed[0], 'after':None, 'reason':'按祭祀A撤该未采用的重复登记；不重新分配此预留号。'})

    jisi_notes = '本书义：“祭祀”在服务绿魔蝎复活的蝎庙语境中，是凡人持职者的职衔／称谓。SU-001882-P0013由道魔宗主当面呼称；后出SU-001889-P0007由老者自陈“我族代代绿魔祭祀的身份”，职分连续不证明血缘世袭、人数或选任制度。“绿魔蝎”是服务对象，不据此认定持职者族属；所献为王林肉身供夺舍，并非老者自献。SU-001889-P0017所谓无神智、无元神为老者声称，不升级为叙述事实。书外仅采用教育部《重編國語辭典修訂本》“祭祀”88912条的祭神祀祖基础义，不据辞书認定职官制度、人祭制度或作者直接取源。NOM-000511保礼仪行为，本项保持职者称谓，不合并owner。研究可用后证，首见呼称不提前披露后出身份与职责；同场“祭司”仅沿既有受控形式，不扩成全局同义、规范异体或校字。'
    jisi_notes = jisi_notes.replace('認定', '认定')
    change('items', item_map['NOM-003336'], 'item_id', 'notes', jisi_notes, '审核P handoff建议：核心分层正确；采用最新祭祀A/C，并补齐说话者、后证披露、511区别与祭司限界，替换旧族属及自献歧义。')
    name_new = {
        'literal_elements':'[祭祀]：礼仪名称在服务绿魔蝎复活的蝎庙语境中转指凡人持职者；“绿魔蝎”是服务对象，不证明持职者族属。',
        'allusion_or_resonance':'词面保留祭神祀祖的基础祭仪语域；书内当面呼称、后出任职自陈及献王林肉身的职责支持职衔用法。辞书不证明礼官制度、人祭制度或作者取源；非老者自献。',
        'relationship_scope':'属于服务绿魔蝎复活的蝎庙及仪式语境；老者是凡人持职者，正式族名未定，不由服务对象认定族属。NOM-000511仍为礼仪行为，不与本项合并。',
        'disclosure_constraint':'SU-001882-P0013只呈道魔宗主对老者的当面呼称；后出SU-001889-P0007才有老者自陈代代任职、念咒与献王林肉身供夺舍的职责。首见不倒填后证；1889P17无神智、无元神是老者声称，不改成叙述事实。',
    }
    assert name_map['NAME-000852']['item_id'] == 'NOM-003336'
    for field, value in name_new.items():
        change('name-analysis', name_map['NAME-000852'], 'name_analysis_id', field, value, '最新祭祀A/C已明确的族属、献身对象与披露限制；保NAME-000852→NOM-003336及title结构，不新增姓名或称名关系。')

    # Only corresponding current fields are changed; historical evidence and role identities stay exact.
    g = groups['NOM-003353']
    assert g['limits'].count(old_phrase) == 2
    g['limits'] = g['limits'].replace(old_phrase, new_phrase)
    g = groups['NOM-003356']
    assert g['in_book_interpretation'].count('入侵、占星、撤离') == 2
    g['in_book_interpretation'] = g['in_book_interpretation'].replace('入侵、占星、撤离','入侵、星体被占、撤离')
    g = groups['NOM-001109']
    assert '1997不是初版年。' in g['limits']
    g['limits'] = g['limits'].replace('1997不是初版年。','1997仅为所查版本年，不据此认定作品初版年。')
    g = groups['NOM-003336']
    g['limits'] += ' 首锚1882P13为道魔宗主当面呼称，研究可用后证，早处措辞不倒填后出的身份与职责；1889P17无神智、无元神是老者声称。既有同场“祭司”形式不扩成全局同义、规范异体或校字。'
    g['inherited_chain']['members'][0]['source_ids'] = ['SRC-MOE-REVISED']
    g['rationale'] += '本C替换稿须与绑定当前items/name-analysis锁的字段差分一并消费；NAME-000852关系不变，旧status/receipt字段不构成当前接受。'
    combined = {row['source_id']:row for row in registry}
    for row in sources:
        assert row['source_id'] not in combined
        combined[row['source_id']] = row

    # Capture exact fragment field deltas, including the changed name-dependent projection hashes.
    for group, old in zip(document['dispositions'], original_document['dispositions'], strict=True):
        if 'inherited_chain' in group:
            member = group['inherited_chain']['members'][0]
            member['projection_sha256'] = p.canonical_payload_sha256(p._m2_external_inherited_member_projection(group, member, tables={'chinese-origins':claims,'name-analysis':names}, source_metadata=combined))
        for field in ('in_book_interpretation','limits','rationale'):
            if group[field] != old[field]:
                deltas.append({'table':'input-dispositions','key':{'group_id':group['group_id']},'field':field,'before':old[field],'after':group[field],'reason':'同步本次限定差分，完整历史P/C/A不改。'})
        if 'inherited_chain' in group:
            before = old['inherited_chain']['members'][0]
            after = group['inherited_chain']['members'][0]
            for field in ('source_ids','projection_sha256'):
                if before[field] != after[field]:
                    deltas.append({'table':'input-dispositions','key':{'group_id':group['group_id']},'field':'inherited_chain.members[0].'+field,'before':before[field],'after':after[field],'reason':'来源/释义/NAME-000852限改的标准v2投影重算；不让旧任务签当前包装。'})
    assert len(claims) == 56 and sum(r['claim_type'] != 'novel-sense' for r in claims) == 35
    assert len(sources) == 12
    assert [r['claim_id'] for r in claims] == [r['claim_id'] for r in original_claims]
    assert sum('inherited_chain' in g for g in document['dispositions']) == 23
    assert groups['NOM-003358']['required_claim_ids'] == [] and 'inherited_chain' not in groups['NOM-003358']
    assert groups['NOM-003336']['inherited_chain']['members'][0]['name_analysis_ids'] == ['NAME-000852']
    assert item_map['NOM-001109']['kind'] == 'poetic-compound'
    assert all(not r['evidence_receipt_id'] for r in claims)
    return locals()


def artifacts(result):
    delta_document = {
        'status':'counter-review-proposal; requires distinct root adjudication; no formal table write',
        'producer_task_id':P_TASK,'counter_reviewer_task_id':C_TASK,
        'input_payload_locks':[{'path':rel(PJOB/name),'sha256':value} for name,value in PLOCKS.items()],
        'base_table_locks':[{'path':rel(BASE/name),'sha256':value} for name,value in BASE_LOCKS.items()],
        'application':'原payload三文件用本job完整替换稿；items/name-analysis仅按本表原值断言后应用。NAME-000852四项差分须同步，否则3336 projection不匹配。旧status/receipt字段原样保留仅是历史，不等于当前接受。SRC-M2-LAST24-003撤出本新增片段，不分配给其他对象。',
        'deltas':result['deltas'],
    }
    return {
        'payload/chinese-origins.tsv':tsv(result['oh'],result['claims']),
        'payload/sources.tsv':tsv(result['sh'],result['sources']),
        'payload/input-dispositions.fragment.json':dump(result['document']),
        'field-deltas.json':dump(delta_document),
        'validation-inputs/combined-sources.tsv':tsv(result['sh'],[result['combined'][key] for key in sorted(result['combined'])]),
        'validation-inputs/original-combined-sources.tsv':tsv(result['sh'],result['registry']+result['original_sources']),
    }


def audit_and_validate(result):
    generated = artifacts(result)
    for name, content in generated.items():
        assert (JOB/name).read_bytes() == content.encode('utf-8'), name
    # Check every actual cited byte lock, every old selected scope, and all three relevant four-file runtime witnesses.
    refs = {}
    for group in result['document']['dispositions']:
        for entry in group['evidence']:
            lock(ROOT/entry['path'],entry['sha256'])
            refs[entry['path']] = entry
    runtime_path = ROOT/'build/cli-construction/resume-m2-runtime-identity-20261004-e/job-01/runtime-witnesses.json'
    lock(runtime_path,'1C3889C74F83A65FFABEBE5268D711F0FD5E7428F72EF4C027E257E3287DAB8E')
    runtime = []
    for row in json.loads(runtime_path.read_text(encoding='utf-8')):
        if row['name'] not in {'three-social','seven','eleven'}:
            continue
        evidence = row['runtime_evidence']
        for entry in evidence.values():
            lock(ROOT/entry['path'], entry['sha256'])
        assert started((ROOT/evidence['stdout']['path']).parent) == row['task_id']
        req = json.loads((ROOT/evidence['request']['path']).read_text(encoding='utf-8-sig'))
        assert req['task_id'] == row['task_id'] and req['status'] == 'completed'
        runtime.append({'name':row['name'],'task_id':row['task_id'],'verified_four_references':evidence})
    tokens=[]
    for group in result['document']['dispositions']:
        if 'inherited_chain' not in group:continue
        member=group['inherited_chain']['members'][0]
        scope=member['reviewed_scope'];entry=scope['artifact']
        lines=(ROOT/entry['path']).read_text(encoding='utf-8').splitlines(keepends=True)
        selected=''.join(lines[scope['start_line']-1:scope['end_line']])
        assert p.sha256_text(selected)==scope['sha256']
        if 'original_member_token' in scope:
            token=scope['original_member_token']
            assert token==result['item_map'][member['item_id']]['zh_form'] and token in selected
            pair=(entry['sha256'],token)
            assert pair not in tokens
            tokens.append(pair)
        roles=group['inherited_chain']
        assert len({roles[k]['task_id'] for k in ('producer','counter_review','adjudication')})==3
    assert len(tokens)==20  # 青霖之血 is the 21st actual addition, with no external chain.
    addition_rows=[]
    for n in range(3338,3359):
        item=f'NOM-{n:06d}';row=result['census']['item:'+item]
        assert all(v['source']=='actual-addition' for v in row['variants'])
        addition_rows.append({'item_id':item,'original_member_token':result['item_map'][item]['zh_form'],'external_chain':item!='NOM-003358'})
    contexts={}
    for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
        row=json.loads(line);contexts[row['paragraph_id']]=row['zh_critical']
    for line in (ROOT/'build/manifests/source-units.jsonl').open(encoding='utf-8'):
        row=json.loads(line);contexts[row['source_unit_id']+'#heading']=row['heading_critical']
    receipts=p.validate_task_receipts()
    assert receipts['valid']
    scoped={key:result['census'][key] for key in sorted(result['wanted'])}
    original_census=p.m2_external_input_census
    reports={}
    for label, path, source_path, claims, names, owners, scope in [
        ('original_local24',PJOB/'payload/input-dispositions.fragment.json',JOB/'validation-inputs/original-combined-sources.tsv',result['original_claims'],read_tsv(BASE/'name-analysis.tsv')[1],{row['item_id']:row for row in read_tsv(BASE/'items.tsv')[1]},True),
        ('replacement_local24',JOB/'payload/input-dispositions.fragment.json',JOB/'validation-inputs/combined-sources.tsv',result['claims'],result['names'],result['item_map'],True),
        ('replacement_full_pool_diagnostic',JOB/'payload/input-dispositions.fragment.json',JOB/'validation-inputs/combined-sources.tsv',result['claims'],result['names'],result['item_map'],False),
    ]:
        manifest={'source_critical_sha256':result['document']['source_critical_sha256'],'screening_evidence':ref(path)}
        try:
            if scope:
                p.m2_external_input_census=lambda _owners: scoped
                owners={key.removeprefix('item:'):owners[key.removeprefix('item:')] for key in scoped}
            report=p.validate_m2_external_screening(manifest,manifest['source_critical_sha256'],item_owners=owners,tables={'chinese-origins':claims,'name-analysis':names},context_anchors=contexts,research_sources_path=source_path,receipts=receipts)
        finally:
            p.m2_external_input_census=original_census
        reports[label]={k:report[k] for k in ('valid','complete','input_total','disposed_inputs','external_required_inputs','external_satisfied_inputs','errors')}
        reports[label]['covered_item_ids']=sorted(report['covered_item_ids'])
        reports[label]['inherited_group_ids']=report['inherited_group_ids']
    assert reports['original_local24']['valid'],reports['original_local24']['errors']
    assert reports['replacement_local24']['valid'] and reports['replacement_local24']['disposed_inputs']==24,reports['replacement_local24']['errors']
    assert not reports['replacement_full_pool_diagnostic']['valid']
    # Local diagnostic failure in the full pool must not be read as another literary backlog.
    field_rows=['| 表 / 键 | 字段 | 原值 | 建议值 | 依据 |','| --- | --- | --- | --- | --- |']
    def cell(value):
        if not isinstance(value,str):value=json.dumps(value,ensure_ascii=False,separators=(',',':'))
        return value.replace('|','\\|').replace('\n','<br>')
    for d in result['deltas']:
        field_rows.append('| '+' | '.join(cell(v) for v in (d['table']+'/'+next(iter(d['key'].values())),d['field'],d['before'],d['after'],d['reason']))+' |')
    report={
        'counter_reviewer_task_id':C_TASK,'producer_task_id':P_TASK,'pipeline':ref(ROOT/'scripts/novel_pipeline.py'),
        'scope':'24/3765 inputs; all 23 positive members, 35 required external claims, 21 novel-sense rows; one bounded no-extra case; no PROJECT acceptance',
        'counts':{'inputs':24,'positive':23,'no_extra':1,'claims':56,'required_external_claims':35,'original_new_sources_checked':13,'replacement_new_sources':12,'retained_name_ids':['NAME-000852']},
        'standard_screening':reports,'actual_addition_bindings':addition_rows,'runtime':runtime,
        'verified_evidence_locks':sorted(refs.values(),key=lambda x:x['path']),
        'output_locks':{name:sha(content.encode('utf-8')) for name,content in generated.items()},
        'limitations':'程序不判文学正确。原稿局部结构亦通过；本C差分依据真实读到的完整P/C/A与必要原段。全池诊断缺3741项，不认证其他组完成或另开旧N1。NAME852旧收据不重新认证。',
    }
    return {'validation-report.json':dump(report),'field-before-after.md':'# 最后24准确性反审字段前后表\n\n确切基表锁、机器可用差分与应用顺序见 field-deltas.json；本表不是正式写入。\n\n'+'\n'.join(field_rows)+'\n'}


def emit_patch(name, content):
    path=(JOB/name).resolve()
    assert path.is_relative_to(JOB.resolve()) and name not in {'prompt.txt','request.json','stdout.jsonl','stderr.log','result.md'}
    if path.exists():
        assert '--update-own-draft' in sys.argv, 'Refuse to overwrite existing artifact: '+str(path)
        current=path.read_text(encoding='utf-8')
        if current==content:
            print('UNCHANGED')
            return
        diff=list(difflib.unified_diff(current.splitlines(),content.splitlines(),lineterm=''))[2:]
        print('*** Begin Patch\n*** Update File: '+path.as_posix())
        print('\n'.join('@@' if line.startswith('@@') else line for line in diff))
        print('*** End Patch')
        return
    print('*** Begin Patch\n*** Add File: '+path.as_posix())
    print('\n'.join('+'+line for line in content.splitlines()))
    print('*** End Patch')


if __name__=='__main__':
    result=prepare()
    mode=sys.argv[1]
    if mode=='emit':
        files=artifacts(result);emit_patch(sys.argv[2],files[sys.argv[2]])
    elif mode=='audit-emit':
        files=audit_and_validate(result);emit_patch(sys.argv[2],files[sys.argv[2]])
    elif mode=='verify':
        extra=audit_and_validate(result)
        for name,content in extra.items():assert (JOB/name).read_bytes()==content.encode('utf-8'),name
        print(dump({'status':'reproducible','counter_task_id':C_TASK,'outputs':{name:sha((JOB/name).read_bytes()) for name in artifacts(result)},'local24':json.loads(extra['validation-report.json'])['standard_screening']['replacement_local24']}))
    else:raise SystemExit('emit NAME | audit-emit NAME | verify')
