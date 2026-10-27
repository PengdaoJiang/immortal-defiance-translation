"""Prepare the exact unaccepted v2 activation bundle; no formal writes."""
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path('.')
JOB = Path(__file__).resolve().parent
CANDIDATE = JOB / 'candidate'
TASK = '01a0b8cd-4168-7bb2-a7fd-afa33b150d85'
CRITICAL = 'D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def canonical(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest().upper()

def write(relative, value):
    path = CANDIDATE / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return path

def ref(relative, candidate=False):
    return {'path': relative, 'sha256': sha((CANDIDATE if candidate else ROOT) / relative)}

old_manifest = json.loads((ROOT/'data/nomenclature/manifest.json').read_text(encoding='utf-8'))
prior_path = 'data/governance/incidents/M0-OPERATIONAL-COMPATIBILITY-20261003.json'
prior = json.loads((ROOT/prior_path).read_text(encoding='utf-8'))
milestone_path = 'data/editorial/milestones.json'
new_payload = copy.deepcopy(prior['foundation']['current_payload'])
new_payload['milestone_contract_sha256'] = sha(CANDIDATE/milestone_path)
proof = {
    'schema_version': 2,
    'compatibility_id': 'M0-M2-EXTERNAL-COMPATIBILITY-20261003',
    'predecessor': ref(prior_path),
    'before_milestones': ref('data/editorial/history/milestones-before-m2-external-route-FD9C9CB137A8590340A192563B64119822061D1B2EB43384938D7B0F5B328E02.json'),
    'file_transitions': [
        {'path': 'AGENTS.md', 'before_sha256': next(r['sha256'] for r in prior['current_files'] if r['path']=='AGENTS.md'), 'after_sha256': sha(ROOT/'AGENTS.md')},
        {'path': milestone_path, 'before_sha256': prior['foundation']['current_payload']['milestone_contract_sha256'], 'after_sha256': sha(CANDIDATE/milestone_path)},
    ],
    'current_payload': new_payload,
    'stable_projection_sha256': canonical({k:v for k,v in new_payload.items() if k!='milestone_contract_sha256'}),
    'new_literary_acceptance': False,
    'technical_evidence': [],
    'notes': 'Exact operational inheritance only. Historical M0 P/C/A and accepted M1 are unchanged; this is not M2 acceptance.',
}
subject = canonical({k:v for k,v in proof.items() if k not in {'technical_evidence','notes'}})
prefix='data/governance/incidents/m2-external-route-20261004'
producer_path=prefix+'.producer.md'
producer_text=f'''# M2 v2 有界技术接管生产

生产任务：{TASK}；2026-10-04。subject_sha256 只绑定本次 M0 操作性承接载荷，不是重新批准 M0 文学决定。

subject_sha256: {subject}

继承临时任务 01a1025c-a70c-7f31-aa60-c53501b5691a 的未完成候选贡献。原任务因连接时限与模型容量于2026-10-04 00:27失败，未交冻结稿；其 request/stdout 与原件不改，不署为成功生产。本任务已在独占候选接管并负责当前完整技术版本。

当前版本把既有条目＋427 TP的有据书外需求处置作为M2入口，保存旧N0诊断而不恢复旧2093配额。修正TP真实AF047源、可序列化报告、文学固定槽强制条件及有独立N1链的有界无上游结案；继承并核验受控v2组装、旧快照原字节历史及M3只能消费正式接受结果。36项新版本针对性测试通过（含当前旧源迁移与事务）；这不是全项目测试或文学通过。独立技术核验尚待完成。

M0只承接操作差分：确切AGENTS及M2里程碑字段改变，底本、英文目标、本地用途、来源政策、三任务文学责任与DAG不变；旧M0三任务链和全部M1原签名保留。独立技术生产／核验的两份实际任务记录并不产生新M0文学收据。不能把本技术变更变成新的文学批准层。

实际启用的manifest是v2、inventory_frozen=false、chinese_research_complete=false。input-dispositions当前为空，明确表示文学处置尚未正式装配；已存在的生产／反审／裁稿不因此归零或被批准。实际输入分母3317条目＋427TP，未编号新发现仍须由最终PROJECT生产纳入，不允许机械分母代替文学完整性。旧M2快照继续stale，gate与2283条现有收据不改。正式标准build/QA必须显示M0/M1维持有效、M2不通过、M3阻塞，才采用本次技术包。

全部候选文件与36项测试见同目录 freeze.json；原始正式文件回退副本在 before/。后续只允许按独立核验锁定的组合受控采用，失败回退；不运行历史M1合并脚本。不新派文学、不启用M4/TP5或翻译。
'''
path=CANDIDATE/producer_path
path.parent.mkdir(parents=True,exist_ok=True)
path.write_text(producer_text,encoding='utf-8')
producer_binding={'task_id':TASK,'subject_sha256':subject,'readable_evidence':ref(producer_path,True)}
write(prefix+'.producer.json',producer_binding)
proof['technical_evidence']=[{'task_id':TASK,'artifact':ref(prefix+'.producer.json',True)}]
write('data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json',proof)

source_job=ROOT/'build/cli-construction/resume-m2-external-route-and-tp-screening-20261003-a/job-01'
screen=json.loads((source_job/'probe-only-empty-screening.json').read_text(encoding='utf-8'))
screen['tp_source_migration']={
    'from_critical_sha256':'AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46',
    'to_critical_sha256':CRITICAL,
    'evidence':[ref('data/nomenclature/discovery/r1-20261003-tp-current-source-consumption.producer.md')],
}
screen['prior_snapshot']=ref('data/editorial/history/m2-chinese-nomenclature-snapshot-E32D51DD6AABAD758811C1184CD7CFA0253AC7C8406CC56917D1B3D4AF4F7504.json')
screen['notes']='真实未完成状态：已存在的筛选生产/审裁仍待整体受控装配。空处置不冒充完成，也不宣称已做工作为零。不因本技术入口启用批准任何文学结论。'
screen_path='data/nomenclature/input-dispositions.json'
write(screen_path,screen)
old_manifest.update(schema_version=2,acceptance_profile='zh-external-screening-v2',source_critical_sha256=CRITICAL,
    inventory_frozen=False,chinese_research_complete=False,english_naming_complete=False,
    screening_evidence=ref(screen_path,True),
    notes='2026-10-04 active external-screening v2 route. TP in-book preparation inherited; actual M2 disposition/research acceptance remains incomplete. Historical tables/snapshot/English rows unchanged; no M3 release.')
write('data/nomenclature/manifest.json',old_manifest)
files=['scripts/novel_pipeline.py','scripts/m2_recovery_successor.py','scripts/pipeline_governance.py',
    'data/editorial/milestones.json','data/nomenclature/schema.md','tests/test_m2_external_route.py','tests/test_m2_external_foundation.py',
    'data/nomenclature/manifest.json',screen_path,'data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json',producer_path,prefix+'.producer.json']
manifest={'producer_task_id':TASK,'technical_subject_sha256':subject,'files':[ref(f,True) for f in files],
    'pending':'Independent technical review; compatibility proof intentionally has only producer reference until the review is complete. No formal writes.'}
(JOB/'freeze.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'files':len(files),'subject':subject,'freeze_sha256':sha(JOB/'freeze.json')},ensure_ascii=False))
