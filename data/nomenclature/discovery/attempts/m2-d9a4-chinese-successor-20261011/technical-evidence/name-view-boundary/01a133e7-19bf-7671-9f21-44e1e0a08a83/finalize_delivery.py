"""Freeze this technical proposal and its actual read/input/output witnesses."""
import hashlib
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def read(name):
    return json.loads((JOB/name).read_text(encoding='utf-8'))

def write(name, data):
    (JOB/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def main():
    identity_line = (JOB/'stdout.jsonl').read_bytes().splitlines()[0]
    identity = json.loads(identity_line)
    assert identity['type'] == 'thread.started'
    task = identity['thread_id']
    tests = read('tests-results.json')
    extra = read('installed-full-tests-results.json')
    fields_tests = read('english-fields-tests-results.json')
    assert tests['task_id'] == task and tests['failed'] == extra['failed'] == fields_tests['failed'] == 0
    passed = tests['passed'] + extra['passed'] + fields_tests['passed']
    expected = {
        'scripts/novel_pipeline.py':'C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750',
        'data/editorial/m2-chinese-nomenclature-snapshot.json':'423640F5628517F02977E7523BB51BE3B320B8809DBBBDE3FA8467C49B5C1C53',
        'data/nomenclature/name-analysis.tsv':'FC9F0D4FA28A475E596C356014B32ABC83DCB6200359527F5108117995B68560',
        'data/governance/task-receipts.tsv':'FCFAC98CAE0E3E1601A662241A6A0A5F4CEDC611551B5DB1C8328D455C96B125',
        'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v4/output-locks.json':'A9B782508496AB0419136C4CE56C0CD56E8387369DBFD7146B8D59FABA64838C',
        'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v4-pipeline-preflight/output-locks.json':'5A4AD624C343790D34390F604434A8D7B24406539644B9B966B55BB129F90227',
    }
    inputs = {}
    for rel, sha in expected.items():
        path = ROOT/rel
        assert digest(path) == sha, 'assigned input drifted: '+rel
        inputs[rel] = {'path':rel,'sha256':sha,'bytes':path.stat().st_size}
    for path in (ROOT/'AGENTS.md', ROOT/'scripts/m3_m2_validation_reuse.py',
                 ROOT/'scripts/pipeline_governance.py', ROOT/'scripts/m2_recall_projection.py',
                 ROOT/'scripts/m2_recovery_successor.py'):
        rel = path.relative_to(ROOT).as_posix()
        inputs[rel] = {'path':rel,'sha256':digest(path),'bytes':path.stat().st_size}
    read_sets = ('original-formal-guard-read-set.json','patched-formal-guard-read-set.json',
                 'installed-NAME-real-guard-read-set.json','installed-full-v4-real-guard-read-set.json')
    local_read_dependencies = []
    missing_or_directory = set()
    for name in read_sets:
        for entry in read(name)['dependencies']:
            path = Path(entry['path'])
            if 'sha256' not in entry:
                missing_or_directory.add(entry['path'])
                continue
            assert digest(path) == entry['sha256'], 'guard dependency drifted: '+str(path)
            if path.is_relative_to(JOB):
                local_read_dependencies.append({'path':path.relative_to(JOB).as_posix(),'sha256':entry['sha256']})
                continue
            rel = path.relative_to(ROOT).as_posix()
            if rel in inputs:
                assert inputs[rel]['sha256'] == entry['sha256'], rel
            inputs[rel] = {'path':rel,'sha256':entry['sha256'],'bytes':entry['bytes']}
    # Bind the exact v4 tables used in full validation to the supplied frozen
    # combination output locks, not merely to their current directory location.
    combo = json.loads((ROOT/'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v4/output-locks.json').read_text(encoding='utf-8'))
    combo_files = {e['path'].lower():e for e in combo['files']}
    prefix = 'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v4/candidate-root/'
    candidate_paths = [path for directory in ('nomenclature', 'termbase', 'research')
                       for path in (ROOT/prefix/directory).glob('*')]
    for path in candidate_paths:
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        entry = combo_files[rel.lower()]
        assert digest(path) == entry['sha256'], rel
        inputs[rel] = {'path':rel,'sha256':entry['sha256'],'bytes':path.stat().st_size}
    preflight_dir = ROOT/'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v4-pipeline-preflight'
    preflight_locks = json.loads((preflight_dir/'output-locks.json').read_text(encoding='utf-8'))
    for entry in preflight_locks['files']:
        assert digest(ROOT/entry['path']) == entry['sha256'], entry['path']
    for path in preflight_dir.iterdir():
        if path.is_file():
            rel = path.relative_to(ROOT).as_posix()
            inputs[rel] = {'path':rel,'sha256':digest(path),'bytes':path.stat().st_size}
    write('input-locks.json', {
        'task_id':task,'kind':'technical proposal inputs; no literary acceptance',
        'identity_source':{'path':'stdout.jsonl','record':'first thread.started; excludes line terminator',
                           'sha256':hashlib.sha256(identity_line).hexdigest().upper(),'thread_id':task},
        'assigned_input_hashes_verified':True,
        'files':sorted(inputs.values(),key=lambda e:e['path']),
        'read_sets':list(read_sets),'local_fixture_dependencies':local_read_dependencies,
        'missing_or_directory_observations':sorted(missing_or_directory),
    })
    delta = read('candidate-error-delta.json')
    old = read('original-formal-guard-summary.json')
    new = read('patched-formal-guard-summary.json')
    installed = read('installed-full-v4-real-guard-summary.json')
    inspection = read('inspection.json')
    history = inspection['name_history']
    changed_fields = inspection['changed_fields']
    patch_sha = digest(JOB/'m2-name-view.patch')
    text = f'''# M2 NAME 视图边界技术交接

真实 task_id：`{task}`，仅取本 job 首条 `thread.started`。本稿为技术候选，未安装、未签文学 P/C/A、未改变 M2/M3 接受状态。

## 原因及实际范围

基底 pipeline 为 `C1C084B7…`。旧 `_m2_external_inherited_member_projection` 将 NAME 全 schema（排除 review_receipt_id）写入旧投影；M3 的拼音、英文策略及 approved 状态会改变其哈希。另有 proposed→approved 使旧 reviewed/approved 成员集合变化。旧链因此整组失效，随后扩张 N1 检查及 claim/source 检查。

v4 共 772 条 NAME 改动：pinyin_form 270、recommended_strategy 378、status 772；其他 NAME 字段不变。原 5645 错误中有 106 条直接投影漂移、103 条成员资格漂移，涉及 209 个独立 disposition（两类分别 106/103，无重叠），并引发 N1/claim/source 下游错误。完整差分在 `candidate-error-delta.json`：修正后 {delta['after_count']} 条，消除 {delta['removed_count']} 条，新增 {delta['added_count']} 条；只按真实前后差分计数，不将其余错误归给本边界。

NOM-001632 / NAME-000886 的实值只变空拼音→Li Guang、reviewed→approved。恢复后投影的完整 payload 与原版相等，旧哈希精确为 `448CDCEBAB8F556CA195996A82C1720B24B5EDFA20BA12B3F23ECA5A3F522A25`；当前英文直接入旧合同则为 `344381A26A7AEE984ABB02A67BE7D3779CB38C22219D9C5482930C71BC9D95D6`。实 payload 见 `nom1632-restored-projection.json`，完整旧链机械检查实际通过。

## 最小方案与绑定

只增加 `_m2_external_accepted_name_view`，在 `validate_nomenclature` 既有路径供旧筛选使用；Chinese-only guard 同样读取该视图，完整 M3 验证继续使用实际英文表。旧投影函数、group/member hash 合同、继承链函数、M2 snapshot、真实 guard、复用证明及三身份均不变。

历史 NAME 直接复用原已接受 P 的不可变锁稿：`{history['path']}`，SHA `{history['expected_sha256']}`。绑定链为：当前真实有效 registry → 原 M2 PROJECT P/C/A 和 subject → 哈希锁定 P 输出（并核其中文 projection）→ P 已锁 candidate_output_locks → 唯一 NAME 表条目与准确字节。不是默认信任现行正式英文列；安装后也继续读原锁定稿。无需新增或补存 M2 NAME 见证，无需重新接受 M2。

历史稿与正式 NAME 的唯一差异为 106 个 review_receipt_id 的既有 PROJECT 转接，旧 projection 本来排除此字段。视图只恢复 pinyin_form/recommended_strategy/status；当前复核链接保留并仍受原 M2 校验。NAME 所有中文、构词、身份关系、limits/disclosure、notes 和 ID 均逐格与历史稿比较；集合须精确且无重复。只容许 proposed/reviewed→approved 或状态不变，拒绝退役、复活及降级。claim/source/anchor/limit/coverage 继续走原完整投影和继承链检查。实际英文状态、策略与拼音仍由 M3 subject/检查负责。

## 实际验证

{passed} 项检查通过。原版真实正式 guard、候选代码对当前正式 M2 的真实 guard、NAME 安装 fixture 及全 v4 安装读取 fixture 的真实 guard 均零错；中文投影始终 `{old['chinese_projection_sha256']}`。全 v4 读取 fixture 使用全部现行候选表及来源，当前真实 registry，无新造 M3 收据。实际读集分别保存，原版观察 {old['read_dependencies']} 个依赖，全 v4 安装观察 {installed['read_dependencies']} 个依赖；逐文件哈希收进 input-locks。独立的三列 English-only fixture 均保持 M2 视图与 M2 item subject，并使实际 M3 item subject 改变。

测试覆盖中文姓名结构/关系/notes 漂移、状态退役/复活/降级、成员缺失及重复、claim/source/锚/limits/coverage 漂移、历史字节错 hash、历史入口脱离原 P 锁，以及没有 accepted M2 A 的 fixture。实际安装 guard 也拒绝 NAME notes 改动；实际 true guard 拒绝 stale/unaccepted M2 fixture。负例 fixture 不造真实收据、不修改原档案；仅组件测试使用已验证 registry 字典的显式失败副本。没有 mock guard、伪造 reuse proof 或跨调用 acceptance cache。

完整候选仍不 valid：保留 394 空 NAME 策略、81 空拼音、273 条 ENPR 来源资格错误及未完成 M3 P/C/A 等原检查。该技术补丁不解决这些另案，也不宣称 M3 接受。测试路由明示于 `verify_boundary.py` 和两份 path-routing JSON：只改测试模块的输入路径 globals/defaults，guard/receipt/hash/文学检查函数未替换，原根用于真实档案可达性。fixture 文件全在本 job；未调用正式 assemble/install。

## 安装提案与边界

主任务可审核 `m2-name-view.patch`（SHA `{patch_sha}`）或隔离 `candidate/scripts/novel_pipeline.py`，与另一 promotion 技术补丁合并后交独立准确版本核验。仅该 pipeline 小差分需安装；其他四份 scripts 是原字节依赖副本。没有新数据、ID、收据、门槛或文学字段。

本稿核验实际当前 v4 与已接受 M2 的边界；未核正式安装事务、完整最终 M3 接受链及另一 promotion 补丁的合并版本。新增读入口要求原已接受 P 锁稿继续可达；缺件或旧锁漂移会拒绝。NAME.review_receipt_id 属当前中文复核链接，未来若要改其含义须另有明确受控依据，本补丁不将其宽免。

在新的 job 副本中依次运行 `python verify_boundary.py`、`python verify_installed_full.py` 和 `python verify_english_fields.py` 可重复检查；须使用已交付 candidate 树及当前锁定输入，不重写本份冻结产物。`prepare_candidate.py` 仅负责原版复制，会覆盖草稿，不能代替应用已审 patch。`input-locks.json` 与 `output-locks.json` 锁定本稿准确输入和产物；宿主维护的 prompt/request/stdout/stderr/result 不作为本人的可写产物。
'''
    # Verify the counted union before recording it in readable prose.
    direct = set(inspection['preflight']['affected_groups'])
    preflight_path = ROOT/'build/native-construction/m3-final-combination-astra-20261013/all-scopes-v4-pipeline-preflight/nomenclature-full-report.json'
    preflight = json.loads(preflight_path.read_text(encoding='utf-8'))
    membership = {e.split('/')[0] for e in preflight['errors'] if 'inherited name-analysis membership differs' in e}
    assert len(direct) == 106 and len(membership) == 103 and not direct & membership
    (JOB/'handoff.md').write_text(text,encoding='utf-8')
    reserved = {'prompt.txt','request.json','request.json.tmp','prompt.txt.tmp','stdout.jsonl','stderr.log','result.md','output-locks.json'}
    outputs = []
    for path in sorted(JOB.rglob('*')):
        if path.is_file() and path.relative_to(JOB).as_posix() not in reserved:
            outputs.append({'path':path.relative_to(JOB).as_posix(),'sha256':digest(path),'bytes':path.stat().st_size})
    write('output-locks.json', {'task_id':task,'status':'frozen technical proposal; unaccepted',
                             'input_locks_sha256':digest(JOB/'input-locks.json'),
                             'files':outputs})
    print(json.dumps({'task_id':task,'tests':passed,
                      'input_files':len(inputs),'output_files':len(outputs),
                      'output_lock_sha256':digest(JOB/'output-locks.json')},indent=2))


if __name__ == '__main__':
    main()
