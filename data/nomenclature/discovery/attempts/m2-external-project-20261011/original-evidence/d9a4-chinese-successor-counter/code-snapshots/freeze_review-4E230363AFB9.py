"""Freeze only the independently authored C delivery after read-only self-checks."""
import datetime, hashlib, json, pathlib, sys
sys.dont_write_bytecode=True
import audit_read as a
sys.path.insert(0,str(a.ROOT))
from scripts import novel_pipeline as np
stem='data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.counter-review'
def js(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def dump(path,x):path.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def localref(path):return {'path':path.relative_to(a.JOB).as_posix(),'sha256':a.sha(path)}
assert not (a.JOB/'build/handoff-locks.json').exists(), 'Frozen delivery exists; do not rewrite.'
r=js(a.JOB/(stem+'.json'))
p_path=a.ROOT/'data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.json'
p=js(p_path)
assert r['producer_output_sha256']==a.sha(p_path)=='0C8AA6C367C75E16A5026E2D4EA02DA5989FC474B5F06AF64C9727A78BF3A6A6'
assert r['subject_sha256']==p['subject_sha256']=='2562A365325361EADD250003841B7C8A78A83B87C54F43CD86EA5F7C64AD25AC'
assert r['status']=='completed' and r['overall_disposition']=='rework-required'
assert r['task_id']!=r['producer_task_id']
groups={x['group_id']:x for x in js(a.CAND/'nomenclature/input-dispositions.json')['dispositions']}
seen=set()
for g in r['group_reviews']:
    gid=g['group_id'];assert gid not in seen;seen.add(gid)
    assert g['record_sha256']==np.canonical_payload_sha256(groups[gid])
    assert g['checked_input_ids'] and len(g['checked_input_ids'])==len(set(g['checked_input_ids']))
    assert set(g['checked_input_ids'])<=set(groups[gid]['input_ids'])
    assert g['disposition'] in ['pass','rework-required']
    if g['disposition']=='rework-required':assert g.get('finding_ids')
assert len(seen)==1566
cov=js(a.JOB/'build/review-coverage.json')
assert set(cov['required_group_ids'])<=seen
assert len(cov['required_group_ids'])==1548
assert len(r['findings'])==7
assert len(r['new_external_warning_reviews'])==14
assert len([g for g in r['group_reviews'] if g.get('review_basis_key')=='direct-complete-new-input-and-listed-uses'])==37
assert all(x['p_status']=='proposed' and not x['p_receipt_id'] for x in r['new_name_review']['records'])
checks=js(a.JOB/'build/lock-verification.json')['checks']
assert len(checks)==108 and all(x['ok'] for x in checks)
assert not js(a.JOB/'build/old-anchor-verification.json')['mismatches']
assert js(a.JOB/'build/mechanical-summary.json')['Z20256_decoded_equals_locked_payload']

# Lock all actually accessed inputs and the supplied P's complete byte-verified basis.
basis={}
for line in (a.JOB/'build/read-locks.jsonl').read_text(encoding='utf-8').splitlines():
    x=json.loads(line);q=a.ROOT/x['path']
    if a.JOB==q or a.JOB in q.parents:continue
    previous=basis.get(x['path'])
    assert previous is None or previous['sha256']==x['sha256'],x['path']
    basis[x['path']]={'path':x['path'],'sha256':x['sha256'],'access':'read or targeted parse; literary completeness is stated only in the review scope'}
for x in checks:
    basis.setdefault(x['path'],{'path':x['path'],'sha256':x['actual'],'access':'P input/output byte-lock checked; not a claim of full literary reading'})
extra=['AGENTS.md','data/governance/schema.md','data/nomenclature/schema.md','scripts/novel_pipeline.py',
 'build/cli-construction/m2-d9a4-producer-and-chinese-verification-20261011-eo/job-01/build/handoff-locks.json',
 'build/cli-construction/root-m1-thirty-install-20261011/installation-result.json',
 'data/editorial/history/m2-chinese-nomenclature-snapshot-BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC.json']
for path in extra:
    basis.setdefault(path,{'path':path,'sha256':a.sha(a.ROOT/path),'access':'dispatch/governance/current-version basis inspected'})
for x in basis.values():assert a.sha(a.ROOT/x['path'])==x['sha256'],'Input changed before freezing: '+x['path']
dump(a.JOB/'build/input-locks.json',{'schema_version':1,'root':str(a.ROOT),'task_id':r['task_id'],
 'interpretation':'Hash access is not literary-reading credit. Explicit complete/inherited/limited scopes in C MD/JSON govern.',
 'identity_event':r['identity_source'],'inputs':sorted(basis.values(),key=lambda x:x['path'])})

# C generator self-check, expressly not a further independent reviewer or A.
validation={'task_id':r['task_id'],'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
 'role':'C author self-check; not independent verification or adjudication','valid_delivery_structure':True,
 'locked_P_and_subject_match':True,'unique_group_records':1566,'currently_declared_required_groups':1548,
 'required_group_missing':[],'record_hash_or_scope_errors':[],'input_lock_count':len(basis),
 'meaning':'Delivery structure and coverage are consistent. Literary recommendation remains rework-required; no acceptance validation claimed.',
 'no_formal_writer_or_receipt_tool_run':True}
dump(a.JOB/'build/delivery-self-check.json',validation)
hand='\n'.join([
 '# 独立C交接', '',
 f'C `{r["task_id"]}`；真实身份为本job首个thread.started。预留RCP-20261011-5002未写入正式表。', '',
 '**建议返修（rework-required），本C工作完成。** 已完整审37新增输入/所列109不同源段、14警告、中文字段后继及直接旧PROJECT有效链；未变旧文学判断按锁链继承。', '',
 f'受审P JSON：`{r["producer_output_sha256"]}`；subject：`{r["subject_sha256"]}`。', '',
 f'C JSON：[counter-review.json]({stem}.json)，SHA256 `{a.sha(a.JOB/(stem+".json"))}`。',
 f'C 正文：[counter-review.md]({stem}.md)，SHA256 `{a.sha(a.JOB/(stem+".md"))}`。', '',
 '七项返修：C01旧4001—4003整链stale及13/106活动依赖；C02三项首锚；C03公孙家同指不确定性；C04既裁含义/筛查挂接与优先级；C05 DOS8004错载FORM241；C06 ZHOR020262缺locator/引文；C07四圣族有用名形背景的有限适用说明。', '',
 '1566条机器记录只覆盖实际继承/检查，1534 pass、32 rework-required；当前声明规则1548必审组无遗漏，但整包未通过。没有为未查负项编造pass。', '',
 '第三真实A应读完整锁P/C并逐项处置；根不任本链A。若A判返修，另立新P/链，不覆盖本稿。未正式装配、改表/管道/旧锁/收据，未进行英文选词。', '',
 'build/input-locks.json列实际输入锁；build/output-locks.json列C输出锁；build/handoff-locks.json锁定本交接。build/delivery-self-check.json只是生成者自检。', ''])
(a.JOB/'handoff.md').write_text(hand,encoding='utf-8')

excluded={'prompt.txt','request.json','request.json.tmp','stdout.jsonl','stderr.log','result.md'}
files=[]
for q in sorted(a.JOB.rglob('*')):
    if not q.is_file() or '__pycache__' in q.parts:continue
    if q.name in excluded or q.name.startswith('request.json.'):continue
    rel=q.relative_to(a.JOB).as_posix()
    if rel in ['build/output-locks.json','build/handoff-locks.json','build/read-locks.jsonl']:continue
    files.append(localref(q))
dump(a.JOB/'build/output-locks.json',{'schema_version':1,'task_id':r['task_id'],'status':'frozen-independent-C-not-accepted','files':files})
dump(a.JOB/'build/handoff-locks.json',{'schema_version':1,'task_id':r['task_id'],'status':'frozen','recommendation':'rework-required',
 'producer_json':r['locked_producer'],'producer_handoff':r['locked_P_handoff'],'subject_sha256':r['subject_sha256'],
 'counter_review_json':localref(a.JOB/(stem+'.json')),'counter_review_markdown':localref(a.JOB/(stem+'.md')),
 'input_locks':localref(a.JOB/'build/input-locks.json'),'output_locks':localref(a.JOB/'build/output-locks.json'),
 'self_check':localref(a.JOB/'build/delivery-self-check.json'),'handoff':localref(a.JOB/'handoff.md')})
print(json.dumps({'frozen':True,'input_count':len(basis),'output_count':len(files),'C_json_sha256':a.sha(a.JOB/(stem+'.json')),
 'C_md_sha256':a.sha(a.JOB/(stem+'.md')),'handoff_lock_sha256':a.sha(a.JOB/'build/handoff-locks.json')},ensure_ascii=False))
