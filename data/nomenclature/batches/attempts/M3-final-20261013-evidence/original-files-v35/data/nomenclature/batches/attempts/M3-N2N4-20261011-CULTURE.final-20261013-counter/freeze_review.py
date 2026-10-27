"""Freeze completed local C outputs once; never change host or source files."""
import pathlib,json,hashlib,datetime
JOB=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def write(name,obj):
 (JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert not (JOB/'handoff-locks.json').exists(),'Already frozen; do not rewrite.'
r=json.loads((JOB/'counter-review.json').read_text(encoding='utf-8'))
q=json.loads((JOB/'qa.json').read_text(encoding='utf-8'))
assert not q['errors'] and q['check_count']==850
assert r['recommendation_counts']=={'accepted':189,'rework-required':17}
task=r['counter_reviewer_task_id']
stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
host={'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}
exclude=host|{'output-locks.json','handoff.md','handoff-locks.json','working-findings.md'}
files=[]
for p in sorted(JOB.rglob('*')):
 if not p.is_file() or '__pycache__' in p.parts or p.name in exclude or p.suffix=='.tmp':continue
 assert p.resolve().is_relative_to(JOB)
 files.append({'path':p.relative_to(JOB).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size})
write('output-locks.json',{'task_id':task,'role':'counter-reviewer','frozen_at_utc':stamp,'batch_id':r['batch_id'],'producer_output_sha256':r['producer_output_sha256'],'subject_sha256':r['subject_sha256'],'status':'frozen completed C recommendations; not accepted','files':files,'excluded':'Host-maintained files, caches and rolling working-findings.md are not frozen C artifacts. Handoff separately sealed by handoff-locks.json.'})
handoff=f'''# CULTURE独立C冻结交接

C真实身份：`{task}`。受审P `123F900C4AFB6DCA6D6B8DCD6C7C907D00C590BD8C64A37463A3452A6B2EB84C`，P `/root/m3_p_culture_techniques`；未审成未签71605EA版本。

206项：**189建议采用，17限定返修，0未决**。419完整聚合用法、24明确N4、有效主／局部P/C/A及N2适用限度已审。C01—C07分别为九当前禁用冲突、420旧头回流、221/369证据资格、1073及112失配toh263来源、五项HAU题名、333 TERM读音fu。完整理由与精确当前pointer在review.md、item-review.md、findings.json；未改源／NAME／M2或受审稿，不预签修后。

标准C：`counter-review.json`，SHA `{sha(JOB/'counter-review.json')}`。
可读主稿：`review.md`，SHA `{sha(JOB/'review.md')}`。
输出锁：`output-locks.json`，SHA `{sha(JOB/'output-locks.json')}`，{len(files)}个文件。

真实M2 manifest：`{r['input_manifest_sha256']}`；M3 subject：`{r['subject_sha256']}`。P6019/C6020/A6021按预留引用，C只完成本份建议，主任务唯一登记；未伪造A或receipt-chain通过。

QA：850项适用机械检查通过，130项输入文件锁定；206实际受管subject、整包subject、所附manifest、源锚、419用法及24关系绑定一致。这不消除17项文学／载体返修，也不是新M2 guard或M3验收。

指定archive-index-v9内未见EF/EI九份直接P/C同SHA副本；本C已沿有效A原路径完整读到，声明锁相符，并在` supplemental-evidence/EF/`、`supplemental-evidence/EI/`原字节随件提供。逐件来源／SHA见evidence-bindings.json，交既有唯一出口／独立最终交付核验接入，不需重研，不冒已装入最终根。

本稿完整读域与继承界限见reading-scope.md，实际组合判断见use-review.md。保各原URL、真实访问日和片段／失败层级；本C未新外访、未读现成英语小说或平台目录。止于M3，无翻译、外发、辅助派生或正式写入。

本交付于{stamp}冻结；handoff-locks.json封存本交接及输出锁。之后不追改。由不同于P/C的实际A明确处分；旧有效A保持原身份，未来字节不在本次C接受建议内。
'''.replace('` supplemental-evidence','`supplemental-evidence')
(JOB/'handoff.md').write_text(handoff,encoding='utf-8')
write('handoff-locks.json',{'task_id':task,'role':'counter-reviewer','status':'frozen-completed-C-recommendations-only','frozen_at_utc':stamp,'batch_id':r['batch_id'],'producer_output_sha256':r['producer_output_sha256'],'subject_sha256':r['subject_sha256'],'files':[{'path':n,'sha256':sha(JOB/n),'bytes':(JOB/n).stat().st_size} for n in ['handoff.md','output-locks.json','counter-review.json','review.md','input-locks.json','qa.json']],'next_responsibility':'Distinct actual adjudicator; main task alone formal writer. No future-version approval.'})
print(json.dumps({'frozen_files':len(files),'counter_sha256':sha(JOB/'counter-review.json'),'handoff_locks_sha256':sha(JOB/'handoff-locks.json')},ensure_ascii=False))
