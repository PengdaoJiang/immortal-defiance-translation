"""Two existing Chinese-append readers; private in-memory tables, no install."""
from pathlib import Path
import ast
import copy
import csv
import difflib
import hashlib
import io
import json
import sys
import types
from unittest import mock

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[4]
HERE=Path(__file__).resolve().parent
BASE="7BF5A368D0C0A5D560C8638D9A820217B3335F84E80CC4E8D011DF6D84E7118E"
READS={}
RAW_READ=Path.read_bytes
TEXT_READ=Path.read_text

def note(path):
    if path.is_relative_to(ROOT) and not path.is_relative_to(HERE) and path.is_file():
        raw=RAW_READ(path)
        READS[path.relative_to(ROOT).as_posix()]=dict(path=path.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(raw).hexdigest().upper(),bytes=len(raw))
def read(path): note(path);return RAW_READ(path)
def doc(path):return json.loads(read(path))
def rows(path):return list(csv.DictReader(io.StringIO(read(path).decode('utf-8-sig')),delimiter='\t'))
def save(name,value):(HERE/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')

def candidate_source():
    raw=read(ROOT/'scripts/novel_pipeline.py')
    assert hashlib.sha256(raw).hexdigest().upper()==BASE
    before=raw.decode('utf-8').replace('\r\n','\n')
    old='''    current_ids = ids(current)
    if (len(set(current_ids)) != len(current_ids)
            or ids(candidate) != current_ids or ids(witness) != current_ids):
        raise PipelineError("M2 successor NAME membership/order must remain unchanged")
    result = []
    for now, old, new in zip(current, witness, candidate, strict=True):
        if any(new[field] != old[field] for field in M2_NAME_ENGLISH_FIELDS):
            raise PipelineError("M2 successor cannot introduce English NAME values or membership changes")
        result.append({**new, **{field: now[field] for field in M2_NAME_ENGLISH_FIELDS}})
    return result'''
    new='''    current_ids, candidate_ids, witness_ids = ids(current), ids(candidate), ids(witness)
    count = len(current)
    if (any(len(values) != len(set(values)) for values in (current_ids, candidate_ids, witness_ids))
            or candidate_ids[:count] != current_ids
            or witness_ids not in (current_ids, candidate_ids)):
        raise PipelineError("M2 successor NAME membership/order requires the exact old prefix")
    result = []
    for now, old, new in zip(current, witness[:count], candidate[:count], strict=True):
        if new.get("item_id") != now.get("item_id") or old.get("item_id") != now.get("item_id"):
            raise PipelineError("M2 successor cannot redirect an existing NAME item identity")
        if any(new[field] != old[field] for field in M2_NAME_ENGLISH_FIELDS):
            raise PipelineError("M2 successor cannot introduce English NAME values or membership changes")
        result.append({**new, **{field: now[field] for field in M2_NAME_ENGLISH_FIELDS}})
    additions = candidate[count:]
    if witness_ids == candidate_ids and witness[count:] != additions:
        raise PipelineError("M2 successor appended NAME differs from its exact signed witness")
    for new in additions:
        if (new.get("pinyin_form") != "" or new.get("recommended_strategy") != ""
                or new.get("status") != "proposed" or new.get("review_receipt_id") != ""):
            raise PipelineError("M2 successor appended NAME must remain Chinese-only proposed with no review receipt")
        result.append(dict(new))
    return result'''
    assert before.count(old)==1
    candidate=before.replace(old,new)
    old2='''    if ([row["item_id"] for row in current_items] != [row["item_id"] for row in tables["items"]]
            or any(before[field] != after[field]
                   for before, after in zip(current_items, tables["items"], strict=True)
                   for field in ("canonical_owner_id", "research_status"))):
        raise PipelineError("M2 successor cannot change current item membership or M3-owned item fields")'''
    new2='''    candidate_items = tables["items"]
    current_ids = [row["item_id"] for row in current_items]
    candidate_ids = [row["item_id"] for row in candidate_items]
    count = len(current_items)
    if (len(current_ids) != len(set(current_ids)) or len(candidate_ids) != len(set(candidate_ids))
            or candidate_ids[:count] != current_ids
            or any(before[field] != after[field]
                   for before, after in zip(current_items, candidate_items[:count], strict=True)
                   for field in ("canonical_owner_id", "research_status"))):
        raise PipelineError("M2 successor cannot change old item membership/order or M3-owned item fields")
    added_ids = set(candidate_ids[count:])
    if any(row.get("canonical_owner_id") != ""
            or row.get("research_status") not in {"inventoried", "zh-researching", "zh-reviewed"}
            for row in candidate_items[count:]):
        raise PipelineError("M2 successor appended items must remain Chinese-only without an owner")
    if any(row.get("item_id") not in added_ids for row in tables["name-analysis"][len(current):]):
        raise PipelineError("M2 successor appended NAME must attach to a newly appended item")'''
    assert candidate.count(old2)==1
    candidate=candidate.replace(old2,new2)
    return before,candidate

def main():
    before,candidate=candidate_source()
    def functions(source):return {node.name:ast.dump(node,include_attributes=False) for node in ast.parse(source).body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
    first,second=functions(before),functions(candidate)
    assert first.keys()==second.keys()
    changed=[name for name in first if first[name]!=second[name]]
    assert changed==['_m2_successor_name_splice','_m2_successor_candidate_english']
    (HERE/'candidate.patch').write_text(''.join(difflib.unified_diff(before.splitlines(keepends=True),candidate.splitlines(keepends=True),fromfile='a/scripts/novel_pipeline.py',tofile='b/scripts/novel_pipeline.py')),encoding='utf-8',newline='\n')
    sys.path.insert(0,str(ROOT))
    p=types.ModuleType('private_new16_chinese_append');p.__file__=str(ROOT/'scripts/novel_pipeline.py');p.__package__='scripts';sys.modules[p.__name__]=p
    exec(compile(candidate,p.__file__,'exec'),p.__dict__)
    combo=ROOT/'build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction'
    material=combo/'m5-new16-standard-materialization-20261023'
    boundary=combo/'m5-new16-m2-adoption-boundary-20261024'
    for name in ('handoff.md','output-locks.json'):read(boundary/name)
    assert READS[(boundary/'output-locks.json').relative_to(ROOT).as_posix()]['sha256']=='7603A440EBEF1560B7FDEBCA88584435EBA8DE8CC196C08A0E52134B37EDBC2F'
    append_items=rows(material/'m2-items.append.tsv');append_names=rows(material/'m2-name-analysis.append.tsv')
    assert len(append_items)==16 and len(append_names)==8
    for name in ('m2-forms.append.tsv','m2-chinese-origins.append.tsv','m2-sources.append.tsv','handoff.md','output-locks.json'):read(material/name)
    current_names=rows(p.NOMENCLATURE_DIR/'name-analysis.tsv')
    current_items=rows(p.NOMENCLATURE_DIR/'items.tsv')
    snapshot=doc(p.M2_NOMENCLATURE_SNAPSHOT_PATH)
    ids=[snapshot[key] for key in ('producer_receipt_id','review_receipt_id','adjudication_receipt_id')]
    assert ids==['RCP-20261023-7631','RCP-20261023-7632','RCP-20261023-7633']
    def tracked_read(path):note(path);return RAW_READ(path)
    def tracked_text(path,*a,**kw):note(path);return TEXT_READ(path,*a,**kw)
    with mock.patch.object(Path,'read_bytes',tracked_read),mock.patch.object(Path,'read_text',tracked_text):
        selected_ids=[f'RCP-20260919-{number:04}' for number in (1,2,3)]+ids
        receipts=p._pipeline_governance.validate_selected_task_receipts(selected_ids,p.TASK_RECEIPTS_PATH,workspace_root=ROOT)
        assert receipts['valid'],receipts['errors'][:3]
        # This is the actual already accepted old M2 chain, not a mocked or
        # future new16 permission. Only selected-output validation is reused.
        with mock.patch.object(p,'validate_task_receipts',return_value=receipts):
            permission=p._m2_external_english_permission(p.M2_NOMENCLATURE_SNAPSHOT_PATH,p.TASK_RECEIPTS_PATH)
            assert permission is True
            witness=p._m2_external_name_witness(snapshot_path=p.M2_NOMENCLATURE_SNAPSHOT_PATH,receipts=receipts)
    proposed_names=copy.deepcopy(witness)+copy.deepcopy(append_names)
    tables={name:rows(p.NOMENCLATURE_DIR/f'{name}.tsv') for name in p.NOMENCLATURE_TABLE_SCHEMAS}
    tables['items']=copy.deepcopy(current_items)+copy.deepcopy(append_items)
    tables['name-analysis']=proposed_names
    old_only=p._m2_successor_name_splice(current_names,witness,witness)
    assert all(all(out[key]==now[key] for key in p.M2_NAME_ENGLISH_FIELDS) for out,now in zip(old_only,current_names,strict=True))
    spliced=p._m2_successor_name_splice(current_names,witness,proposed_names)
    assert spliced[:len(current_names)]==old_only and spliced[len(current_names):]==append_names
    post=p._m2_successor_name_splice(current_names,proposed_names,proposed_names)
    assert post==spliced
    # The existing three call sites share exactly this helper. In particular
    # this is the unchanged post-M2 reconstruction expression, not a forged
    # accepted source/PROJECT state or a call of its enclosing full precheck.
    nom=HERE/'read-only-logical-candidate/nomenclature'
    virtual={nom/f'{name}.tsv':read(p.NOMENCLATURE_DIR/f'{name}.tsv') for name in ('english-precedents','rendering-candidates')}
    virtual[nom/'manifest.json']=read(p.NOMENCLATURE_MANIFEST_PATH)
    def candidate_read(path):return virtual[path] if path in virtual else tracked_read(path)
    def candidate_text(path,*a,**kw):return virtual[path].decode(kw.get('encoding','utf-8')) if path in virtual else tracked_text(path,*a,**kw)
    negatives=[]
    forbidden=lambda *a,**k:(_ for _ in ()).throw(AssertionError('guard/large source precheck/QA/assembly forbidden'))
    def candidate_call(t,report=receipts):
        # Test-only reuse of the one actual old-state permission/witness;
        # reject changed real receipt responsibility via the original chain
        # reader. No such callback/reuse is added to production code.
        chain=p.validate_codex_artifact_receipts(snapshot,report,stage='M2',scope_id='PROJECT',producer_required=True,review_required=True,acceptance_required=True,subject_sha256=p.governed_subject_sha256(snapshot))
        same_permission=bool(permission and report.get('valid') and not chain['errors'] and chain['receipt_chain_accepted'])
        with mock.patch.object(p,'validate_task_receipts',return_value=report),mock.patch.object(p,'_m2_external_english_permission',return_value=same_permission),mock.patch.object(p,'_m2_external_name_witness',return_value=witness):
            return p._m2_successor_candidate_english(nom,t,p.M2_NOMENCLATURE_SNAPSHOT_PATH)
    with mock.patch.object(Path,'read_bytes',candidate_read),mock.patch.object(Path,'read_text',candidate_text),mock.patch.object(p,'_m2_source_old_read_bindings',side_effect=forbidden),mock.patch.object(p,'require_m2_external_acceptance_for_m3',side_effect=forbidden),mock.patch.object(p,'validate_nomenclature',side_effect=forbidden):
        candidate_call(tables)
        def reject(name,edit,*,full_witness=False):
            changed_tables=copy.deepcopy(tables);edit(changed_tables)
            try:
                if full_witness:p._m2_successor_name_splice(current_names,changed_tables['name-analysis'],changed_tables['name-analysis'])
                else:candidate_call(changed_tables)
            except (p.PipelineError,ValueError,KeyError,TypeError) as exc:negatives.append(dict(name=name,rejected=True,error=str(exc)))
            else:raise AssertionError(name)
        n=len(current_names);m=len(current_items)
        cases=[
            ('delete-old-NAME',lambda t:t['name-analysis'].pop(0)),
            ('insert-new-NAME-before-old-prefix',lambda t:t['name-analysis'].insert(0,t['name-analysis'].pop())),
            ('duplicate-NAME',lambda t:t['name-analysis'].append(copy.deepcopy(t['name-analysis'][-1]))),
            ('replace-old-NAME-ID',lambda t:t['name-analysis'][0].update(name_analysis_id='NAME-999999')),
            ('redirect-old-NAME-item',lambda t:t['name-analysis'][0].update(item_id=append_items[0]['item_id'])),
            ('append-NAME-to-old-item',lambda t:t['name-analysis'][n].update(item_id=current_items[0]['item_id'])),
            ('append-NAME-to-unknown-item',lambda t:t['name-analysis'][n].update(item_id='NOM-999999')),
            ('new-NAME-pinyin',lambda t:t['name-analysis'][n].update(pinyin_form='Unapproved')),
            ('new-NAME-English-strategy',lambda t:t['name-analysis'][n].update(recommended_strategy='pinyin')),
            ('new-NAME-approved',lambda t:t['name-analysis'][n].update(status='approved')),
            ('new-NAME-reviewed-without-responsibility',lambda t:t['name-analysis'][n].update(status='reviewed')),
            ('new-NAME-future-review-receipt',lambda t:t['name-analysis'][n].update(review_receipt_id='RCP-20261024-9999')),
            ('old-NAME-English-change',lambda t:t['name-analysis'][0].update(pinyin_form='Rewritten')),
            ('delete-old-item',lambda t:t['items'].pop(0)),
            ('insert-new-item-before-old-prefix',lambda t:t['items'].insert(0,t['items'].pop())),
            ('duplicate-item',lambda t:t['items'].append(copy.deepcopy(t['items'][-1]))),
            ('replace-old-item-ID',lambda t:t['items'][0].update(item_id='NOM-999999')),
            ('old-item-owner-change',lambda t:t['items'][0].update(canonical_owner_id='ENT-9999')),
            ('old-item-status-change',lambda t:t['items'][0].update(research_status='inventoried')),
            ('new-item-owner',lambda t:t['items'][m].update(canonical_owner_id='ENT-9999')),
            ('new-item-English-status',lambda t:t['items'][m].update(research_status='en-researching')),
            ('new-item-approved',lambda t:t['items'][m].update(research_status='approved')),
            ('old-M3-dossier-change',lambda t:next(row for row in t['dossiers'] if row['stage']=='M3').update(dossier_path='build/not-the-signed-M3-dossier.json')),
        ]
        for name,edit in cases:reject(name,edit)
        for field,value in (('pinyin_form','New English'),('recommended_strategy','pinyin'),('status','approved')):
            reject('full-candidate-witness-new-'+field,lambda t,f=field,v=value:t['name-analysis'][n].update(**{f:v}),full_witness=True)
        reversed_witness=list(reversed(witness))
        try:p._m2_successor_name_splice(current_names,reversed_witness,proposed_names)
        except p.PipelineError as exc:negatives.append(dict(name='reordered-old-witness',rejected=True,error=str(exc)))
        else:raise AssertionError('reordered-old-witness')
        no_a=copy.deepcopy(receipts);no_a['by_id'][ids[2]]['status']='stale'
        try:candidate_call(tables,no_a)
        except p.PipelineError as exc:negatives.append(dict(name='no-actual-current-accepted-M2-A',rejected=True,error=str(exc)))
        else:raise AssertionError('no-current-A')
        producer=receipts['by_id'][ids[0]]
        try:p._m2_signed_successor_inputs(producer,snapshot,nom.parent)
        except p.PipelineError as exc:negatives.append(dict(name='old-P-cannot-authorize-unsigned-new16-root',rejected=True,error=str(exc)))
        else:raise AssertionError('unsigned new16 root')
        old_virtual=virtual[nom/'english-precedents.tsv'];virtual[nom/'english-precedents.tsv']=old_virtual+b'changed'
        try:candidate_call(tables)
        except p.PipelineError as exc:negatives.append(dict(name='new-English-candidate-bytes',rejected=True,error=str(exc)))
        else:raise AssertionError('English bytes')
        virtual[nom/'english-precedents.tsv']=old_virtual
        manifest_bytes=virtual[nom/'manifest.json'];manifest=json.loads(manifest_bytes);manifest['english_naming_complete']=not manifest.get('english_naming_complete');virtual[nom/'manifest.json']=json.dumps(manifest).encode()
        try:candidate_call(tables)
        except p.PipelineError as exc:negatives.append(dict(name='English-manifest-relabeled',rejected=True,error=str(exc)))
        else:raise AssertionError('English manifest')
        virtual[nom/'manifest.json']=manifest_bytes
    # Reuse the existing literal old-route unit method without its unrelated
    # synthetic transaction setup or any fabricated accepted fixture.
    import tests.test_m2_accepted_successor as legacy
    with mock.patch.object(legacy,'p',p):
        legacy.SuccessorContractTests('test_name_splice_preserves_current_english_and_new_chinese').test_name_splice_preserves_current_english_and_new_chinese()
    legacy_method='SuccessorContractTests.test_name_splice_preserves_current_english_and_new_chinese'
    for name in ('tests/test_m2_accepted_successor.py','scripts/pipeline_governance.py','AGENTS.md','data/governance/schema.md','docs/editorial/codex-governance.md'):read(ROOT/name)
    assert hashlib.sha256(read(ROOT/'scripts/novel_pipeline.py')).hexdigest().upper()==BASE
    for logical,ref in READS.items():assert hashlib.sha256(RAW_READ(ROOT/logical)).hexdigest().upper()==ref['sha256'],logical
    result=dict(base_raw_sha256=BASE,candidate_LF_sha256=hashlib.sha256(candidate.encode()).hexdigest().upper(),modified_functions=changed,current_items=len(current_items),current_NAME=len(current_names),exact_append_items=len(append_items),exact_append_NAME=len(append_names),actual_old_M2_receipt_ids=ids,selected_real_M0_M2_receipt_ids=selected_ids,actual_predecessor_permission=permission,permission_real_calls_this_completed_run=1,witness_real_calls_this_completed_run=1,prior_runs='one M2-only selected3 permission returned false for omitted M0 coverage; one corrected six-output permission/witness passed and reached all positive readers, but a negative harness no-op set an already superseded DOS to superseded; final run fixes that mutation to a genuinely different dossier path',total_real_permission_calls_including_prior_runs=3,total_true_permission_calls=2,repeated_consumer_tests='reuse the one actual same-state old permission/NAME return in each run; original M2 receipt-chain reader rechecks each supplied responsibility; production patch has no reuse/skip',old_NAME_route=True,append_install_splice=True,post_M2_full_candidate_witness_same_result=True,actual_candidate_english_reader=True,legacy_unit_method=legacy_method,negatives=negatives,no_new_acceptance_fixture=True,new_claim_or_NAME_status_changes=0,source_prechecks=0,guards=0,full_QA=0,assemblies=0,formal_writes=0)
    save('results.json',result)
    save('input-locks.json',dict(schema_version=1,scope='exact old accepted M2 responsibility/gate and current rows; frozen new16 proposed append/boundary only, no future candidate or registry',files=sorted(READS.values(),key=lambda row:row['path'])))
    report=f'''# 16新增：标准M2纯中文尾部追加兼容（私有）

执行者 `/root/m3_install_compatibility_independent_sol`；GPT-6.1 Sol／xhigh／ordinary。无正式写、Git、文学判断／新ID／未来收据。当前基底raw `{BASE}`，候选LF `{result['candidate_LF_sha256']}`。

## 根因与最小改动

没有另一条现成安全入口：accepted-successor的两个现有reader要求items／NAME完全同成员；非accepted-successor又要求真实旧M2／M3关闭，不能借道。仅改 `_m2_successor_name_splice` 与 `_m2_successor_candidate_english`：旧ID完整唯一有序前缀不动，保全部旧M3-owned NAME三字段和items的owner/status。旧NAME→item不重定向。新增items仅空owner／中文状态；本轮新增NAME仅proposed、pinyin/strategy/receipt空，且必须挂本次新item，不挂旧／未知item。未将新16伪装旧项，也不硬编码文学ID。

NAME witness只接受旧前缀（实际M2安装）或完整candidate（原 `_m3_post_m2_successor_prestate` 写后重建的现有调用）；后一路也检查新增行纯中文，不能用candidate自身作witness保新英文。后续函数／assembler无修改。source历史-prefix、English字节、M3 DOS、manifest约束及真实新PROJECT P/C/A／完整signed successor bytes检查均保原样。结构许可不是新资格或未签扩大范围的接受。

## 有限真调用

实际旧M2 7631／7632／7633和其gate真正需要的M0 0001／0002／0003经现成selected receipt reader核真。最后完成运行中原permission函数含原gate/兼容检查真实执行一次，NAME witness由实际签定输入／输出锁真实读取一次，不用臆造True模拟责任。全程另有两次未冻结测试尝试：最初仅选M2三输出使M0覆盖不全而诚实false；补足六输出后permission/witness与正向均通过，但负例把一条已经superseded的DOS再设superseded，未产生变化，脚本因此拒绝冒报“反例已拒”。最终改测真实不同dossier_path后全过。故真实permission调用总计3次（2 true／1 false），不伪报全程仅一次。

每次运行内重复定点测试均在所有锁同值的状态复用该次真实permission/witness返回，并用原M2 chain reader对每份责任参数复验；该测试替身不进生产patch，不充完整阶段QA。没有另跑M0/M1阶段验收；只调用本reader本来需要的permission。

现有{len(current_items)} items／{len(current_names)} NAME与原准确16／8尾行在内存组成输入，不复制全表或候选树；candidate路径只提供未变英语两表／manifest的只读字节映射。真调两个reader，原旧路线、16／8追加splice、candidate English保护及原post-M2表达式重建均通过；现有旧NAME单测方法也通过，未执行其模拟事务setup／装配。

{len(negatives)}个反例拒：删除／插入／重复／替换ID、旧NAME item重定向、新NAME挂旧／未知item、旧M3字段变动、新英文／owner／approved、full-candidate witness藏新英文、无真实当前M2 A、旧P不能授权未签新16 root、English两表和manifest漂移。每条错误见results。

## 仍需真实责任与未做项

本轮原16 items inventoried/owner空，8 NAME proposed/英语／receipt空完整保留；12拟supported仍等待原P确认，代码和测试未升级任何claim。新16完整标准候选／新PROJECT P/C/A尚不存在，**未运行完整安装或阶段QA**。root/P1仍唯一组合/编号和正式writer；需其真实完整签定载荷及不同技术者核验后才接入。已有source-registry及完整acceptance检查未弱化，函数机械正例不能替它们。

M3新包对changed-scope无条件要求旧accepted chain是另一个既有接口事实；包边界尚未定，本轮不修、不造包链。未运行guard、源/M1大前检、fullQA、standard assemble/capture；未读P1活稿或处理其它文学范围。所有正式及锁定输入末核同字节。
'''
    (HERE/'REPORT.md').write_text(report,encoding='utf-8',newline='\n')
    outputs=[]
    for path in sorted(HERE.iterdir()):
        if path.is_file() and path.name!='output-locks.json':
            raw=RAW_READ(path);outputs.append(dict(path=path.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(raw).hexdigest().upper(),bytes=len(raw)))
    save('output-locks.json',dict(schema_version=1,scope='private two-reader pure Chinese append compatibility only; no installation or literary acceptance',files=outputs))
    for name in ('REPORT.md','candidate.patch','results.json','input-locks.json','output-locks.json'):print(json.dumps(dict(name=name,sha256=hashlib.sha256(RAW_READ(HERE/name)).hexdigest().upper())))
    print(json.dumps(dict(negatives=len(negatives),inputs=len(READS),outputs=len(outputs))))

if __name__=='__main__':main()
