"""Last operation for this C submission: bind existing bytes, then stop."""
import sys
sys.dont_write_bytecode=True
import json
from datetime import datetime, timezone
from review_support import ROOT, JOB, P, load, sha_bytes
from verify_review import C_TASK, P_TASK, A_TASK, P_HANDOFF, EXPECTED, M2, PROJECTION

assert not (JOB/'handoff-locks.json').exists(), 'already frozen'
qa=load(JOB/'qa.json')
assert qa['mechanical_status']=='passed' and not qa['failures']
manifest=load(JOB/'input-locks.json')
for row in manifest['files']:
    assert sha_bytes((ROOT/row['path']).read_bytes())==row['sha256'], 'input changed: '+row['path']
assert sha_bytes((P/'handoff-locks.json').read_bytes())==P_HANDOFF
counter_hash=sha_bytes((JOB/'counter-review.md').read_bytes())
handoff=f'''# 限定英语返修独立C交接

C：`{C_TASK}`，由本job首条thread.started确认。P：`{P_TASK}`；后续根A：`{A_TASK}`，三者互异。本件为完成并冻结的counter-review，未accepted、未安装、未签正式收据或M3通过。

直接受审P：`build/cli-construction/m3-other-local-rework-20261007-cl/job-01`，handoff SHA256 `{P_HANDOFF}`。本C主稿counter-review.md SHA256 `{counter_hash}`。

结论：支持62处指定差分及50行预览中对应span；260条路由中第138条必须退回，其余按C所列用法/嵌套/语境限制支持。第138条是SU-001847-P0040“原本／阳光明媚”，不是本阳，却在P JSON中标true并给大天尊之阳称名。P用法文字本已明确排除，因此仅此实际记录需回到旧有词界排除；不改变Great Heavenly Venerable主选，不要求重审129项，也不改中文源。本C不修改冻结P，不预签修后字节。

先读counter-review.md，再读delta-review.md及准确old/new的delta-review.json、preview-review.json、route-review.json。逐条路由保P原记录与C独立处分；第236条能力动宾语境及10条嵌套记录不产生额外独立名字。预览35/37/39中的旧古妖Demon/Primordial Devil早案继续被BZ覆盖，不可整行安装而恢复。

reading-scope.md、c-reading-windows.json、c-source-read.json记录C独立连续463段：与P摘录重合384段、另79段，P摘录剩66段只机械核，不冒本C读过。未重审129包、原6041段或所有旧排除；未读在途文化206稿及CG其它六返修。sources-and-limits.md保原外源2026-10-07/2026-08-26日期、责任和接触层级；本C无新外访，未用既有英文小说或平台目录。

qa.json：18个冻结P输出、86个P输入、112条上游核对、57条接口核对相符；145个不同输入路径锁定；62差分、50预览、260路由/246不同锚已只读验证，450段P摘录与463段C实读均核B571。机器通过不消除C01，不代文学采用、正式表示或PROJECT QA。verify_review.py不带--save只读重核；不要对冻结job运行保存/生成模式。

源B571完整锁：`{EXPECTED}`。M2：`{M2}`。中文projection `{PROJECTION}`为宿主声明，未冒称重算。苍龙1253P16/1265P37/1406P24仍只待中文新链，2146阵旧A不覆盖；没有安装任何源修订。

完整输出和输入锁见handoff-locks.json及input-locks.json。宿主维护的prompt/request/stdout/stderr/result及其临时文件未写，实时日志只取首条身份事件。本人只写本job，没有派生助手、协调任务或服务，未改源、他人稿、旧锁、正式表或收据。止于M3；本交接锁写成即冻结停止。
'''
(JOB/'handoff.md').write_text(handoff,encoding='utf-8')
names=[
    'counter-review.md','delta-review.md','delta-review.json','preview-review.json','route-review.json',
    'sources-and-limits.md','reading-scope.md','c-reading-windows.json','c-source-read.json',
    'identity-evidence.json','input-locks.json','qa.json','review_support.py','assemble_review.py',
    'verify_review.py','freeze_review.py','handoff.md'
]
files=[]
for name in names:
    path=JOB/name
    assert path.is_file() and path.stat().st_size>0
    files.append({'path':name,'sha256':sha_bytes(path.read_bytes()),'bytes':path.stat().st_size})
identity=load(JOB/'identity-evidence.json')
assert identity['counter']['event']['thread_id']==C_TASK
assert identity['producer']['event']['thread_id']==P_TASK
assert len({C_TASK,P_TASK,A_TASK})==3
lock={
    'counter_task_id':C_TASK,'role':'counter-reviewer','stage':'M3','context_policy':'full-context',
    'status':'frozen_completed_counter_review_with_limited_return_not_accepted',
    'frozen_at_utc':datetime.now(timezone.utc).isoformat(),
    'job_directory':str(JOB),
    'identity_evidence':identity['counter'],
    'reviewed_producer':{'task_id':P_TASK,'path':P.relative_to(ROOT).as_posix(),'handoff_sha256':P_HANDOFF,'identity_evidence':identity['producer']},
    'expected_adjudicator_task_id':A_TASK,
    'adjudication_not_performed_by_this_task':True,
    'direct_adjudication_dependency':{'path':'data/nomenclature/batches/attempts/M3-other-20261007-complete/adjudication.md','sha256':'88BE5C33E5D969608D411F2DAE71A19CBFC3ECAA7BCBF1190AE13BF646FA4375'},
    'scope':['R1 3033/3042','R2 1088','R3 1524/FORM057 and 1523/1525 interfaces','R4 936 and declared material/technique Ancient Demon derivatives','I1 2662','I2 1437','I3 1765','B1 status only'],
    'recommendation':{'supported_exact_delta_operations':62,'scoped_combined_previews':50,'route_rows_reviewed':260,'returned_route_ordinals_1_based':[138],
        'finding_id':'C01','finding_anchor':'SU-001847-P0040','finding':'Original sunny noon is not the Venerable sun. Frozen routing row contradicts P prose exclusion.',
        'other_routes':'Support only within source/voice/time/word-boundary limits; route 236 is context only, ten nested records emit no duplicate name.',
        'not_unconditional_package_acceptance':True},
    'source_binding':{'critical_sha256':EXPECTED,'m2_snapshot_sha256':M2,'chinese_projection_sha256_host_declared_only':PROJECTION,'pending_source_changes_installed':False},
    'canonical_input_manifest':{'path':'input-locks.json','sha256':sha_bytes((JOB/'input-locks.json').read_bytes())},
    'readable_counter_review':{'path':'counter-review.md','sha256':counter_hash},
    'output_files_relative_to_job':files,
    'read_scope_summary':qa['summary'],
    'external_sources':'No new external access. Original source URLs/dates/identities/contact levels remain BP/BY and the locked interface chains.',
    'formal_subject':'No future formal representation or subject digest certified; only locked actual P bytes reviewed.',
    'qa_limits':'Finite read-only integrity/reproduction QA; literary C01 remains despite mechanical pass. No formal M3/PROJECT QA or acceptance.',
    'host_files_excluded':'prompt.txt, request.json and temporary forms, stdout.jsonl, stderr.log, result.md are host maintained; first identity line only is selected, never whole live logs.',
    'stop_condition':'Frozen now. No further mutation, dispatch, root writing, receipt, adjudication, accepted state, M4/TP5, pilot/full translation, publication or push.'
}
out=JOB/'handoff-locks.json'
out.write_text(json.dumps(lock,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'status':lock['status'],'counter_task_id':C_TASK,'handoff_sha256':sha_bytes(out.read_bytes()),'counter_review_sha256':counter_hash,'locked_output_files':len(files),'returned_route':138,'stop':'frozen; task stops'},ensure_ascii=False))
