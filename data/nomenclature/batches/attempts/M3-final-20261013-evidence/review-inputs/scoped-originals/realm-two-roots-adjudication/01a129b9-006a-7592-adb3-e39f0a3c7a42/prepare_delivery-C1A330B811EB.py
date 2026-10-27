"""Serialize this A's stated dispositions and reading record; no novel/table transformation.
Refuses to run once this job has a final handoff. Writes only this script's directory.
"""
import difflib
import hashlib
import json
from pathlib import Path

JOB = Path(__file__).resolve().parent
ROOT = Path('.')
P = ROOT / 'build/cli-construction/m3-realms-two-shared-roots-20261011-dq/job-01'
C = ROOT / 'build/cli-construction/m3-realm-counter-spirit-interfaces-20261011-du/job-01'
N = ROOT / 'build/cli-construction/m3-reviewed-representation-20261007-n/job-02'
BA = ROOT / 'build/cli-construction/m3-0079-literary-fields-producer-20261007-ba/job-01'
CUL = ROOT / 'data/nomenclature/batches/attempts/M3-cultural-20261011-complete'
LOC = ROOT / 'data/nomenclature/batches/attempts/M3-cultural-20261011-local-final'
A_ID = '01a129b9-006a-7592-adb3-e39f0a3c7a42'
P_ID = '01a12993-b706-7d20-8f3f-8878d4392c80'
C_ID = '01a129a3-ce00-7bf2-8c26-c0972a9cddc0'


def sha(b):
    return hashlib.sha256(b).hexdigest().upper()


def readj(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def rel(p):
    return p.relative_to(ROOT).as_posix()


def dump(name, value):
    path = JOB / name
    assert path.parent == JOB and name not in {'prompt.txt', 'request.json', 'stdout.jsonl', 'stderr.log', 'result.md'}
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def lock(p):
    b = p.read_bytes()
    return {'path': rel(p), 'sha256': sha(b), 'bytes': len(b)}


def main():
    assert not (JOB / 'handoff-locks.json').exists(), 'Frozen: do not regenerate'
    assert JOB == ROOT / 'build/cli-construction/m3-five-ready-adjudications-spirit-counter-20261011-dz/job-03'
    identities = []
    for role, path, expected in [('adjudicator', JOB, A_ID), ('producer', P, P_ID), ('counter-reviewer', C, C_ID)]:
        with (path / 'stdout.jsonl').open('rb') as f:
            b = f.readline()
        e = json.loads(b)
        assert e == {'type': 'thread.started', 'thread_id': expected}
        identities.append({'role': role, 'task_id': expected, 'source': rel(path / 'stdout.jsonl'),
                           'locator': 'first line / thread.started', 'event': e,
                           'exact_event_utf8': b.decode('utf-8'), 'event_bytes_sha256': sha(b)})
    dump('identity.json', {'adjudicator_task_id': A_ID, 'pairwise_distinct': len({A_ID, P_ID, C_ID}) == 3,
                           'identity_source': 'actual first thread.started records; no inherited owner/environment ID',
                           'events': identities})

    scopes = {}
    def scope(path, mode, detail):
        scopes[rel(path)] = {'mode': mode, 'scope': detail}
    for name in ['producer.md', 'successor-spec.json', 'precise-operations.json', 'composition-preview.md', 'affected-uses.jsonl', 'source-read-scope.json', 'input-locks.json', 'handoff-locks.json', 'qa.md']:
        scope(P/name, 'read-full', '本 A 全文读；32/25操作全部实质、81用途及189段/2标题分别记录。机械元数据另核。')
    for name in ['counter-review.md', 'operation-review.md', 'use-review.md', 'handoff-locks.json', 'qa.md']:
        scope(C/name, 'read-full', '本 A 全文读；实际采用及C1处置由adjudication.md承担。')
    scope(C/'decisions.json', 'substance-read-via-identical-tables-plus-direct-fields', '32/25/81实质经operation-review/use-review全读；JSON元数据、findings/explicit_inheritance直接读，逐字段核可读表同一文本。')
    scope(C/'verify_review.py', 'technical-excerpt-only', '前140行及函数/写操作定位；未运行此旧脚本，未声称全读。')
    scope(ROOT/'AGENTS.md', 'read-full', '现行规则全文；针对唯一哈希变化核P的具体读取事件，旧锁不改。')
    scope(ROOT/'data/governance/schema.md', 'read-full', '收据及真实身份契约；未创建或预签正式收据/subject。')
    a79 = ROOT/'data/nomenclature/batches/attempts/M3-N2N4-0079-20261011-remaining/adjudication.md'
    for path in [a79, CUL/'adjudication.md', LOC/'adjudication.md', LOC/'payload/Q1-BL-producer293.new.txt']:
        scope(path, 'read-full-inherit-original-responsibility', '完整读既裁限制及准确继承值；不重签原C、不复裁原整包。')
    for name in ['effective-representation.json','producer.md','literary-delta.json','use-confirmation.md','source-mapping.json']:
        scope(BA/name, 'read-full-dependency', '完整读以确认本案有效组合、长形继承及来源限度；其他原决定不新裁。')
    scope(BA/'rendering-decisions.tsv','exact-address','第48行（952）镜像完整old/new，其余仅核锁。')
    scope(N/'representation.md','exact-address','第28/29行两形式镜像完整old/new，其余仅核锁。')
    scope(N/'item-choices.jsonl','complete-selected-records','第10/11/30/32/33/47/61/73/91/94行，即095/096/374/435/438/952/1283/1982/3276/3320全部字段，截断部分另补读。')
    scope(N/'derived-use-routing.jsonl','complete-selected-records','4个R06-ORD-140..143、8个d2 n=6,7,38..43及8个manifest理由完整读，其余只继承核锁。')
    ap = ROOT/'build/cli-construction/m3-0079-existing-fields-projection-20261007-ap/job-01/packages/0079/producer-candidate.json'
    scope(ap,'complete-selected-record-and-fields','1982完整locked_literary_record及25镜像涉及的字段；非全文件文学阅读。')
    bf = ROOT/'build/cli-construction/m3-ready-independent-counters-20261007-bf/job-03/counter-review.md'
    scope(bf,'selected-dependency-sections','49—81的当前字段、形式、路由边界，94—104来源意见；十个本案item行及相关owner行通过定向检索全文显示。其他原范围不重审。')
    d = ROOT/'build/cli-construction/m3-0079-literary-resume-20261007-d/job-01/decisions.md'
    scope(d,'selected-dependency-sections','R02完整决定、R06导言与140/141/142/143表行；其余已裁部分不重审。')
    for name, detail in {
        'P-BZ-producer.md':'33—48魂神七项完整组。',
        'P-BL-producer.md':'281—301完整组，293仅通过Q1有效行消费。',
        'P-BL-use-decisions.md':'180—185损劫完整使用组。',
        'P-CU-producer.md':'第30、46行完整意见，46之2033旧锚受Q1覆盖。',
        'P-CU-use-decisions.md':'第47、55行完整构件/缩称边界。',
        'C-DD-external-review.md':'E2完整节、E9及访问限度；非新外访。',
        'C-DD-use-review.md':'U4及U12完整相关组。',
        'C-DD-item-decisions.tsv':'221/409/604完整行；DA历史与DD实责保留。'
    }.items(): scope(CUL/name,'selected-dependency-sections',detail)
    usepath=ROOT/'build/cli-construction/m3-first-production-20261006-a/job-05/n4-usage-map.jsonl'
    scope(usepath,'selected-records-and-anchor-verification','69本案分配定位核验；6669/6670含form关系的原记录完整显示。其它元数据扫描不算新文学阅读。')
    scope(ROOT/'build/manifests/paragraphs.jsonl','189-selected-paragraphs','先全文阅读P source-read-scope的189段，随后与现zh_critical逐字/摘要核对；非全文件文学阅读。')
    scope(ROOT/'build/manifests/source-units.jsonl','two-selected-headings','两条标题完整读并与现heading_critical逐字核对；非全书目录阅读。')
    scope(ROOT/'build/zh-critical.txt','hash-only','整本哈希；中文通过生成段表的上述189段阅读。')
    scope(ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json','hash-only-inherit','当前D82B版本和既有接受状态继承。')

    p_inputs = readj(P/'input-locks.json')['inputs']
    expected = {x['path']: {'sha256': x['sha256'], 'bytes': x['bytes'], 'basis': 'P input-locks'} for x in p_inputs}
    for base in [P,C]:
        for x in readj(base/'handoff-locks.json')['outputs']:
            expected[rel(base/x['path'])]={'sha256':x['sha256'],'bytes':x['bytes'],'basis':rel(base/'handoff-locks.json')}
    for base,h in [(P,'3ED554C20E5A0C837CD278C6E353F9EEBAC05E9FDA018E18A50ACE9F48775DEF'),(C,'5C659ACD8662C03B500D7FF32AF972AB4C58CA0F94E2DF82E2C4BB134A99445B')]:
        expected[rel(base/'handoff-locks.json')]={'sha256':h,'bytes':(base/'handoff-locks.json').stat().st_size,'basis':'user short dispatch'}
    inputs=[]
    for path, old in sorted(expected.items()):
        rec=lock(ROOT/path)
        rec.update({'expected_upstream_sha256':old['sha256'],'expected_upstream_bytes':old['bytes'],'expected_basis':old['basis'],
                    'matches_upstream':rec['sha256']==old['sha256'] and rec['bytes']==old['bytes']})
        rec.update(scopes.get(path,{'mode':'hash-only-inherit','scope':'核确切字节，原责任及证据继承；不声明本A全文阅读。'}))
        inputs.append(rec)
    differences=[x for x in inputs if not x['matches_upstream']]
    assert len(inputs)==69 and [x['path'] for x in differences]==['AGENTS.md']
    policy_event=None
    for raw in (P/'stdout.jsonl').open('rb'):
        e=json.loads(raw); i=e.get('item',{})
        if e.get('type')=='item.completed' and i.get('type')=='command_execution' and 'AGENTS.md' in i.get('command','') and i.get('aggregated_output','').startswith('# Workspace rules'):
            # Strip only Get-Content's extra trailing output newline; exact old file digest confirms recovery.
            old_text=i['aggregated_output'].rstrip()+'\n'
            assert sha(old_text.encode('utf-8'))==expected['AGENTS.md']['sha256']
            current=(ROOT/'AGENTS.md').read_text(encoding='utf-8')
            policy_event={'source':rel(P/'stdout.jsonl'),'event_id':i['id'],'event_type':e['type'],
                          'event_line_sha256':sha(raw),'old_file_text_recovered':old_text,
                          'recovery_method':'aggregated_output.rstrip()+LF; exact expected file SHA-256 and byte count match',
                          'old_file_sha256':sha(old_text.encode()),'current_file_sha256':sha((ROOT/'AGENTS.md').read_bytes()),
                          'text_diff':''.join(difflib.unified_diff(old_text.splitlines(True),current.splitlines(True),fromfile='P locked AGENTS',tofile='current AGENTS')),
                          'A_disposition':'Latest dispatch/concurrency and responsibility authorization only; no literary/source rule change. Current user dispatch authorizes this A. Preserve old lock and use current rules.'}
            break
    assert policy_event is not None
    dump('input-locks.json',{'adjudicator_task_id':A_ID,'date':'2026-10-11','files':inputs,
                           'upstream_hash_summary':{'unique_files':69,'exact_matches':68,'authorized_rule_change':1},
                           'rule_change_evidence':policy_event,
                           'chinese_projection_inherited_only':'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C',
                           'formal_subject':'not computed or pre-signed'})

    payload=readj(P/'precise-operations.json')
    uses=[json.loads(s) for s in (P/'affected-uses.jsonl').read_text(encoding='utf-8').splitlines()]
    reviews=readj(C/'decisions.json')
    # These explicit groups implement the A's written dispositions, not an automatic literary judgment.
    new_units={1,5,6,7,21,25,27,28,29,30,33,34,70,71,72,73}
    reason_units=set(range(74,82))
    excluded={2,3}
    def argument(n):
        if n<=5:return 'adjudication.md#R1：952主名、两形式与正文单位'
        if n==6:return 'adjudication.md#R1：1283第三损内部序数与分神轮次'
        if n<=10:return 'adjudication.md#R1骨肉说明及C1长形继承'
        if n<=20:return 'adjudication.md#R2五项婴变十说明'
        if n<=28:return 'adjudication.md#R2八d2理由与当地步骤'
        return 'adjudication.md#R2四R06完整单位'
    op_index=[]
    for x in payload['operations']:
        n=x['operation']
        op_index.append({'operation':n,'P_pointer':f'/operations/{n-1}','C_pointer':f'/operation_decisions/{n-1}',
                         'disposition':'adopt-exact-locked-P-operation','destination_path':x['path'],
                         'selector':x['selector'],'field':x['field'],'new_utf8_sha256':x['new_utf8_sha256'],
                         'A_reason_ref':argument(n)})
    projection_index=[]
    for n,x in enumerate(payload['projection_addresses'],1):
        projection_index.append({'projection_address':n,'P_pointer':f'/projection_addresses/{n-1}',
                                 'C_pointer':f'/projection_decisions/{n-1}','of_operation':x['of_operation'],
                                 'disposition':'adopt-as-same-operation-view','destination_path':x['path'],
                                 'field':x.get('field'),'line_number':x.get('line_number'),
                                 'rule':'Resolve only in new candidate view; no write to frozen baseline; no extra literary decision.'})
    use_index=[]
    for n,(u,v) in enumerate(zip(uses,reviews['use_decisions']),1):
        assert v['affected_record']==n
        disposition=('adopt-exact-locked-P-unit' if n in new_units else 'adopt-reason-only-inherit-route' if n in reason_units else
                     'exclude-parent-english-override-inherit-form' if n in excluded else 'inherit-current-name-or-title-and-limits')
        row={'affected_record':n,'P_jsonl_line':n,'C_pointer':f'/use_decisions/{n-1}',
             'selector':v['selector'],'anchor':v['anchor'],'disposition':disposition,
             'P_record_utf8_sha256':sha((P/'affected-uses.jsonl').read_text(encoding='utf-8').splitlines()[n-1].encode()),
             'limits':'Consume P complete record and prose plus exact C per-use limits, adopted by this A; C1 exclusion has priority.',
             'A_reason_ref':'adjudication.md / C1' if n in excluded else 'adjudication.md / R1' if n<=69 else 'adjudication.md / R2'}
        if n in excluded:
            flesh=n==2
            row['exclude']={'field':'/english_unit','value':'Flesh Ordeal' if flesh else 'Bone Ordeal',
                            'scope':'Only as the actual English at this form span. Parent old_selected_name/new_selected_name remain provenance, not form overrides.'}
            row['retain']={'source_path':rel(N/'item-choices.jsonl'),'source_sha256':sha((N/'item-choices.jsonl').read_bytes()),
                           'source_line':94 if flesh else 91,'selector':{'item_id':'NOM-003320' if flesh else 'NOM-003276'},
                           'field':'/current_forms/0/producer_choice','form_id':'FORM-000530' if flesh else 'FORM-000531',
                           'value':'Ordeal of the Flesh' if flesh else 'Ordeal of the Bones',
                           'span':[10,13] if flesh else [14,17],'base_assignment_line':6669 if flesh else 6670,
                           'authority':{'path':rel(a79),'sha256':sha(a79.read_bytes())},
                           'type':'existing-effective-value; not A/C-authored new English'}
        use_index.append(row)
    inherited=[]
    for path,producer,counter,detail in [
        (a79,'01a1154c-ca19-79f0-944d-ed06509bd22d','01a11568-c381-7b53-b3ab-efe82722d779','Unchanged 94/14/9666; 765 unchanged main-name assignments; existing three-route and both DL A chains; C1 existing forms.'),
        (CUL/'adjudication.md','01a11670-4c74-7da1-9579-3be75e0a4013','01a1292c-315d-7933-91bc-fa4cca3b5d2e','original spirit / Three Impairments and existing titles, with all source and usage limits; not a new A on 206.'),
        (LOC/'adjudication.md','01a12946-2333-7b61-9760-f6fd3552d599','01a1294f-1342-7af3-9578-bf8add61350f','Q1: 2033P50 and unchanged 1994P51 Second Impairment; no new judgment of the unrelated fused-Dao issue.')]:
        inherited.append({**lock(path),'producer_task_id':producer,'counter_reviewer_task_id':counter,
                          'adjudicator_task_id':'01a0b8cd-4168-7bb2-a7fd-afa33b150d85','disposition':'inherit-exact-original-chain','scope':detail})
    dump('disposition-index.json',{'artifact':'0079 R1/R2 exact A consumption index','adjudicator_task_id':A_ID,
         'producer_task_id':P_ID,'counter_reviewer_task_id':C_ID,'stage':'M3','local_adjudicator_disposition':'accepted',
         'acceptance_scope':'Only locked R1/R2 composition with two explicit parent-field exclusions and inherited effective forms; no PROJECT/stage/installation/receipt claim.',
         'payload_locks':{'P_operations':lock(P/'precise-operations.json'),'P_uses':lock(P/'affected-uses.jsonl'),
                          'P_prose':lock(P/'producer.md'),'P_spec':lock(P/'successor-spec.json'),
                          'C_decisions':lock(C/'decisions.json'),'C_prose':lock(C/'counter-review.md')},
         'operations':op_index,'projection_addresses':projection_index,'uses':use_index,
         'counts':{'canonical_operations_adopted':32,'same_operation_mirrors':25,'use_records':81,
                   'new_units_adopted':16,'reason_successors_adopted':8,'unchanged_names_titles_inherited':55,
                   'parent_fields_excluded_existing_forms_inherited':2,'R1_assignments':69,'R06_complete_units':4,'d2_reasons':8,
                   'unchanged_main_name_assignments_inherited_only':765},
         'C1':{'disposition':'closed-by-exclusion-and-existing-form-inheritance','new_English_from_C_or_A':False,
               'remaining_local_successor_required':False,'consumer':'main task / sole final candidate assembler',
               'instruction':'Apply operations/mirrors in new candidate only. For uses 2/3 suppress /english_unit parent-name overrides and resolve the existing form pointers above. Preserve parent metadata, spans and all other limits; do not rewrite locked P/C.'},
         'explicit_inheritance':inherited,
         'unclosed_or_outside':[
             {'anchor':'SU-000383-P0077','disposition':'inherit-bounded-unresolved','destination':'existing unresolved complete unit under remaining A; no operation','limit':'Keep 结期; no supplied 丹, no Jie Stage, no whole-unit approval by omitting the word.'},
             {'scope':'DP technique interface','disposition':'outside-this-A','destination':'its separate P/C/A chain; no byte change or conclusion here'},
             {'scope':'future source/M2 successors and final installation','disposition':'not-pre-signed','destination':'main task controlled assembly and ordinary QA of actual bytes'}],
         'formal_receipt_or_subject':'none; archive with real A attribution; preserve old chains without branches'})

    source=readj(P/'source-read-scope.json')
    dump('reading-scope.json',{'adjudicator_task_id':A_ID,'actual_reading':'Full new P/C substance and all affected source paragraphs/headings; original unchanged whole-package reading not reassigned.',
         'source_evidence':lock(P/'source-read-scope.json'),'source_critical_sha256':source['source_critical_sha256'],
         'paragraphs_sha256':source['paragraphs_sha256'],'paragraph_count':189,'heading_count':2,'windows':source['windows'],
         'paragraphs':[{'anchor':x['anchor'],'text_sha256':x['text_sha256'],'read':'full paragraph'} for x in source['paragraphs']],
         'headings':[{'anchor':x['anchor'],'text_sha256':x['text_sha256'],'read':'full heading'} for x in source['headings']],
         'file_reading_scopes':[{'path':k,**v} for k,v in sorted(scopes.items())],
         'not_claimed':['765 unchanged main-name uses reread','whole 94/206 packages re-adjudicated','whole novel reread','new external access','full technical verification scripts read'],
         'log_access':'Only first thread.started identities and one concrete AGENTS hash-change read event; no narrative-history reconstruction.'})
    print('Prepared identity, input locks, exact dispositions and actual reading scope; not yet frozen.')


if __name__ == '__main__':
    main()
