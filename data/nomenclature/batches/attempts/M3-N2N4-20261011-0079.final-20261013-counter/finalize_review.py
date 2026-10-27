"""Freeze this completed C's local deliverables; never install or mutate inputs."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,csv,collections
ROOT=Path('.')
JOB=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest().upper()
def dump(n,x):(JOB/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if (JOB/'FREEZE.json').exists():raise SystemExit('Already frozen; no changes permitted.')
C=json.loads((JOB/'counter-review.json').read_text('utf-8'))
QA=json.loads((JOB/'qa.json').read_text('utf-8'))
assert QA['status']=='pass' and not QA['errors']
assert len(C['item_reviews'])==94 and C['recommendation_counts']=={'rework-required':15,'accepted':79}
observed=[json.loads(s) for s in (JOB/'observed-inputs.jsonl').read_text('utf-8').splitlines()]
by_path=collections.defaultdict(set)
for x in observed:by_path[x['path']].add(x['sha256'])
inputs=[];errors=[]
for p,hashes in sorted(by_path.items()):
    b=(ROOT/p).read_bytes();h=sha(b)
    ok=hashes=={h}
    inputs.append({'path':p,'observed_sha256s':sorted(hashes),'final_sha256':h,'bytes':len(b),'unchanged':ok,'reading_claim':'See reading-scope.md; byte observation alone is not literary full reading.'})
    if not ok:errors.append({'path':p,'observed':sorted(hashes),'current':h})
# Some instructions/contract reads were through the terminal, rather than the
# display helper. Record their delivery bytes without inventing old observations.
for p in ['AGENTS.md','data/cli-construction/m3-final-0079-counter-astra-20261013.txt','data/governance/schema.md','docs/editorial/codex-governance.md']:
    if p not in by_path:
        b=(ROOT/p).read_bytes();inputs.append({'path':p,'final_sha256':sha(b),'bytes':len(b),'kind':'instructions/contract read directly; delivery-byte lock'})
# Exact authority pointers in findings are separately checked against what C cites.
F=json.loads((JOB/'findings.json').read_text('utf-8'));authorities={}
for f in F['findings']:
    for a in f['authority']:authorities[a['path']]=a
for a in authorities.values():
    b=(ROOT/a['path']).read_bytes()
    if sha(b)!=a['sha256']:errors.append({'authority_drift':a['path']})
for a in C['supporting_artifacts']:
    b=(ROOT/a['candidate_local_path']).read_bytes()
    if sha(b)!=a['sha256']:errors.append({'support_drift':a['candidate_local_path']})
with (JOB/'receipt-candidate.tsv').open(encoding='utf-8',newline='') as f:receipt=list(csv.DictReader(f,delimiter='\t'))
assert len(receipt)==1
receipt=receipt[0]
assert receipt['output_sha256']==sha((JOB/'counter-review.json').read_bytes())
assert receipt['input_sha256']==C['producer_output_sha256']
assert receipt['task_id']==C['counter_reviewer_task_id'] and receipt['status']=='completed'
assert not errors,errors
dump('input-locks.json',{'task_id':C['counter_reviewer_task_id'],'scope':C['batch_id'],'producer_sha256':C['producer_output_sha256'],'observed_input_files':inputs,'authority_files':list(authorities.values()),'archive_byte_checks':'input-byte-qa.json','drift_errors':errors,'no_original_input_modified':True})

groups=[]
for n in range(1,9):
    q=json.loads((JOB/f'reading-views/group-{n}.json').read_text('utf-8'))
    groups.append({'group':n,'record_count':sum(len(x['attachment_lines']) for x in q),'display_record_count':len(q),'view':f'reading-views/group-{n}.json'})
dump('reading-index.json',{'task_id':C['counter_reviewer_task_id'],'actual_current_asset_groups':groups,'route_display':'reading-views/routes-unique.json','source_paragraphs_actually_read_here':'targeted-source-reading.json','unique_targeted_source_paragraph_count':len(json.loads((JOB/'targeted-source-reading.json').read_text('utf-8'))),'literary_scope_authority':'reading-scope.md','hash_lists_do_not_prove_full_reading':True})

with (JOB/'reading-progress.md').open('a',encoding='utf-8') as f:
    f.write('\n\n最终完成：已完成准确DC8C版全94项独立C，79建议采用、15限定返修；F01八N2/16字段、F02六当前路由、F03一owner定义。三路由、相关DL及两共享根后继已按有效范围实读；17现行中文定点段补核。最终阅读/继承边界见reading-scope.md，精确意见见counter-review.json及findings.json。原中断身份无完成稿，本次未借其责任。格式QA和输入字节检查通过；只是completed C，非A、非M3接受。自写锚校验的段首缩进误报已纠正。稳定交付后冻结，不追改。\n')

handoff=f'''# 0079 独立C交接（完成，未接受）

实际C：`{C['counter_reviewer_task_id']}`。准确P：`{C['producer_output_sha256']}`。

已完成94项：79建议采用、15限定返修。三组问题是8项/16字段N2来源适用说明、6条当前用法路由及029的一处owner定义；不重选主名。完整证据和最小修复见 [review.md](review.md)、[findings.json](findings.json)；逐项意见见 [item-opinions.md](item-opinions.md)。

标准C：[counter-review.json](counter-review.json)，SHA `{sha((JOB/'counter-review.json').read_bytes())}`。
主任务预定正式路径：`{receipt['output_path']}`。支持附件的准确formal_target/candidate_local/hash映射在C的supporting_artifacts；本job均未正式安装。

预留6005的 [receipt-candidate.tsv](receipt-candidate.tsv) 为completed C登记候选；须唯一正式写入者先原字节归档C和附件。A6006未创建，registry未改，M3未接受。返修由同一P按锁定有效结论完成，再按实际新字节进入适格独立链；本C不接受未来稿。

[qa.json](qa.json)仅适用格式/同版本/hash/锚核验；[input-locks.json](input-locks.json)与[input-byte-qa.json](input-byte-qa.json)记录字节。12122聚合记录不是12122独立中文阅读；[reading-scope.md](reading-scope.md)说明本C实读与原链继承，未以数量代审。

仅写当前job。宿主文件、原P/旧C/旧锁稿、正式表及pipeline均未改。最终文件锁见output-locks.json；FREEZE.json锁定该清单，冻结后停止改稿。
'''
    
(JOB/'handoff.md').write_text(handoff,encoding='utf-8')
dump('completion-qa.json',{'status':'pass','task_id':C['counter_reviewer_task_id'],'observed_input_count':len(inputs),'authority_file_count':len(authorities),'input_drift_count':0,'C_support_locks_equal':True,'receipt_matches_exact_C':True,'94_item_subjects_and_selected_values':'qa.json','candidate_receipt_only':True,'formal_registry_qa_not_run':True,'literary_issues_remain':3})
host={'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}
out=[]
for p in sorted(JOB.rglob('*')):
    if not p.is_file() or '__pycache__' in p.parts:continue
    rel=p.relative_to(JOB).as_posix()
    if rel in host or rel in {'output-locks.json','FREEZE.json'} or rel.startswith('request.json.'):continue
    b=p.read_bytes();out.append({'path':rel,'sha256':sha(b),'bytes':len(b)})
dump('output-locks.json',{'task_id':C['counter_reviewer_task_id'],'status':'frozen-completed-counter-review-not-accepted','files':out,'excluded_host_owned':sorted(host),'excluded_disposable_python_cache':True})
dump('FREEZE.json',{'task_id':C['counter_reviewer_task_id'],'frozen_at':datetime.now(timezone.utc).isoformat(timespec='seconds'),'output_locks_sha256':sha((JOB/'output-locks.json').read_bytes()),'counter_review_sha256':sha((JOB/'counter-review.json').read_bytes()),'status':'completed C; 79 recommend adoption / 15 bounded rework; not accepted','future_edits_forbidden':True})
print(json.dumps({'counter_review_sha256':sha((JOB/'counter-review.json').read_bytes()),'output_locks_sha256':sha((JOB/'output-locks.json').read_bytes()),'locked_files':len(out),'input_files':len(inputs),'status':'frozen'},ensure_ascii=False))
