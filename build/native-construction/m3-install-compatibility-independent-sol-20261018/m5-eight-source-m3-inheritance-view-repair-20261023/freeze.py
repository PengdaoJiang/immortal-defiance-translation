"""Direct immutable references and a small exact repair handoff only."""
from pathlib import Path
import ast
import hashlib
import json
from candidate_loader import ROOT,HERE,BASE,candidate_source

def ref(path):
    raw=path.read_bytes()
    return dict(path=path.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(raw).hexdigest().upper(),bytes=len(raw))
def write(name,value):
    (HERE/name).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')

actual=json.loads((HERE/'results.json').read_bytes())
boundaries=json.loads((HERE/'boundary-results.json').read_bytes())
assert actual['real_source_precheck_calls']==1 and actual['formal_24_unchanged'] and actual['all_negatives_rejected']
assert len(actual['unchanged_16_actual_inherited_inputs'])==16 and len(actual['actual_8_inherited_carriers'])==8
assert actual['downstream_cascade_interfaces']['exact_orthographic_precedents']==273
assert actual['downstream_cascade_interfaces']['approved_rendering_scope_receipts']==3355 and boundaries['all_rejected']
expected=['_m2_accepted_successor_evidence','_m3_inherited_m2_input_sha256','_m3_locked_package_predecessor_context','validate_m3_n2n4_batch_artifacts']
assert actual['modified_functions']==expected and actual['new_functions']==['_m3_locked_input_manifest']
before,candidate=candidate_source()
code=dict(base_raw_sha256=BASE,base_LF_sha256=hashlib.sha256(before.encode()).hexdigest().upper(),
    candidate_LF_sha256=hashlib.sha256(candidate.encode()).hexdigest().upper(),patch=ref(HERE/'candidate.patch'),
    modified_functions=expected,new_functions=actual['new_functions'],
    prior_two_function_install_path_architecture_preserved=True)
write('code-lock.json',code)
inputs={row['path']:row for row in json.loads((HERE/'direct-inputs.json').read_bytes())['files']}
def add(path):
    value=ref(path)
    assert value['path'] not in inputs or inputs[value['path']]==value
    inputs[value['path']]=value
for logical in ('scripts/novel_pipeline.py','scripts/pipeline_governance.py','scripts/m3_m2_validation_reuse.py','scripts/m2_recovery_successor.py','scripts/editorial_delta.py','AGENTS.md','data/governance/schema.md','docs/editorial/codex-governance.md'):
    add(ROOT/logical)
combo=ROOT/'build/native-construction/m3-final-combination-astra-20261013/cultural-transfer-correction/m5-eight-source-successor-combination-20261023'
for path in (combo/'m3-install-ready/input-locks.json',combo/'m3-install-ready/output-locks.json',combo/'m2-project/PROJECT-input-manifest.json',combo/'physical-m2/output-locks.json',ROOT/'build/native-construction/root-cultural-transfer-correction-20261018/ketu-632-m2-candidate-v1/PROJECT-input-manifest.json',ROOT/'build/native-construction/root-cultural-transfer-correction-20261018/ketu-632-m2-candidate-v1/output-locks.json'):
    add(path)
# Normalize only references actually relevant to the current eighteen P's
# manifest layouts and carrier inheritance; no recursive historical tree copy.
producer_paths=[ROOT/row['path'] for row in list(inputs.values()) if row['path'].endswith('.producer.json') and '/nomenclature/batches/' in row['path']]
seen=set()
while producer_paths:
    path=producer_paths.pop()
    if path in seen:continue
    seen.add(path);add(path);doc=json.loads(path.read_bytes())
    binding=doc.get('final_binding_and_inheritance',{})
    for field in ('actual_package_predecessor','actual_prior_P'):
        value=binding.get(field)
        if isinstance(value,dict) and value.get('path'):
            target=ROOT/value['path'];add(target);assert ref(target)['sha256']==value['sha256'];producer_paths.append(target)
    for value in doc.get('attachments',[]):
        if isinstance(value,dict) and isinstance(value.get('formal_target_path'),str) and Path(value['formal_target_path']).name=='input-manifest.json':
            target=ROOT/value['formal_target_path'];add(target);assert ref(target)['sha256']==value['sha256']
    current=doc.get('current_producer_confirmation',{})
    if isinstance(current.get('statement'),dict):
        target=ROOT/current['statement']['path'];add(target);assert ref(target)['sha256']==current['statement']['sha256']
for row in inputs.values():assert ref(ROOT/row['path'])==row
write('input-locks.json',dict(schema_version=1,scope='actual direct interface reads and exact current/historical P/manifest references; complete earlier signed manifests retained as references, no recursive evidence payload copy',files=sorted(inputs.values(),key=lambda x:x['path'])))
report=f'''# M3 继承输入／原作者表示：限定私有修复

执行者 `/root/m3_install_compatibility_independent_sol`，GPT-6.1 Sol / xhigh / ordinary。正式文件、旧文学、候选锁稿、接受状态与Git均未写。

## 实际失败及共因

原失败 `m5-eight-source-m3-standard-install-20261023.json` 原件为 `2D256633665C0BB081E2147EEE8E44FB744E3791D96E38BB6DFFD1B68832265B`，3679 errors／2591 warnings，21正式文件前后同hash。没有向报告或本目录复制其18.7MB载荷。

- 13未变P没有顶层input_manifest，但已签当前manifest在原attachments／final_binding的canonical引用中。旧读取器取None，错误呈现为workspace-relative，非13个真正逃逸路径。
- 0078／0080／WANGLIN确签4D M2；其完整当前M2 item输入逐项未变，但旧helper硬限定立即前态2698。真实受控链是当前FE219→2698→4D；不能刷旧锁或直接换M2 hash。
- 新7641／7644 P采用准确锁定statement及真实当前C/A确认完整组合，不再有旧exact_unsigned_input_path。旧carrier读取器误取None；变化范围也用已有current_source_successor_scope，而非上次current_literary_change_item_ids字段。
- 包接口未成功输出后，273条正字法ENPR失去已验pinyin route、3355条REND失去batch membership，遂级联专业来源／scope错误；两个总完成错误同样派生。本修复不放宽这三个现有质量条件。

## 最小改动与保护

唯一基底raw `{BASE}`，LF `{code['base_LF_sha256']}`；候选LF `{code['candidate_LF_sha256']}`。仅四个原函数加一个纯manifest布局读取函数，见code-lock。根刚接入的两函数架构增量完整保留，validate_nomenclature及assembler AST不变。

1. 只读P已锁的现有manifest表示，raw hash／canonical digest／真实producer input／stage／batch全部相接，必须唯一；任意非空附件、路径逃逸或错hash不接受。
2. 更早M2只能沿真实已签24前态、原三方身份/subject/output及确切prior_snapshot逐跳取得；每跳复核相关完整screening组、中文claim和source，最后完整item_inputs相等。旧行仅在签定的旧registry字节内解析，不恢复live状态或创接受。
3. statement路线要求实际当前P完整原字节、本人准确context、真正当前同scope P/C/A和canonical M2绑定；原unsigned路线照旧。完整变化集合、未变计数及前代整项逐值一致后，才允许旧carrier保原作者；两真变化项不能借此继承旧carrier责任。
4. 生产调用仅可消费现成同次M3M2AcceptanceReuseProof：seal、scope、snapshot/source、code/readset保持原检查，且签定三source引用仍须对应原D9/新B180；离开继承结果前再次核验。不加public skip、持久cache或跨运行共享。没有现成proof时原完整源/M1前检照常执行。

## 实测范围及未做项

- 实际18个canonical输入及其全部current M2 item subject标准重算相符；16未变包输入（13份2698、3份4D）均回到各自真实原输入hash；8个原报错carrier均保准确旧作者。
- 原273条orthographic ENPR的既有正字法应用接口及3355个实际review scope均相符；不是把中文正字法来源改成英语专业来源，也不是重裁3355项文学。
- {len(actual['negatives'])}+{boundaries['negative_count']}个反例全部拒绝：绝对/逃逸路径、坏raw锁、错作者/scope、真item变化、变化项借旧作者、错旧M2／projection／batch、坏statement，以及坏proof scope/snapshot/source/code/seal/readset。错误原文见两results文件。
- 真正严格M2/source/M1/24前检总共**一次**。首轮有限脚本在合法n2=null上误用.get，已完成的真前检、16包和8carrier结果原样保在prior-core-results；修正测试遍历后，仅在所有21失败后态及当前24仍同值的固定状态续测纯接口，没有再跑大前检。最终当前候选已再次续测相同接口；声明源/M1与数据未变，不声称曾以新代码重跑完整文学验收。
- **同次proof的生产正向没有另启fresh publicguard来制造证据**；仅原完整前检正向和坏proof反例。该调用点由不同技术身份独立窄核／后续真正标准入口确认；不得把本报告当作完整18包artifact QA或第二次安装成功。

没有publicguard、完整nomenclature、全书QA、assemble、正式安装或Git。实际53分钟只能由观察到的重复前检调用解释，未实测候选端到端省时；不作速度承诺。全部输入/输出锁按本有限范围建立，不复制整表或证据树。
'''
(HERE/'REPORT.md').write_text(report,encoding='utf-8',newline='\n')
files=[ref(path) for path in sorted(HERE.iterdir()) if path.is_file() and path.name!='output-locks.json']
write('output-locks.json',dict(schema_version=1,scope='private exact M3 inheritance compatibility candidate and bounded technical evidence only; not literary acceptance or installation',files=files))
for name in ('REPORT.md','input-locks.json','output-locks.json','candidate.patch','code-lock.json','results.json','boundary-results.json'):
    print(json.dumps(ref(HERE/name)))
print(json.dumps(dict(input_count=len(inputs),output_count=len(files))))
