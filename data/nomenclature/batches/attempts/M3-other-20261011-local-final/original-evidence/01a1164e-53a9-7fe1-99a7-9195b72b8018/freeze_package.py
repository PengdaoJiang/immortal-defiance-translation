import sys, json, hashlib
from datetime import datetime, timezone
from collections import defaultdict
sys.dont_write_bytecode=True
from work_support import ROOT, JOB, sha, write
from build_package import BP,BY,AC1,AC2,AY4,BZ,BL,CG,BX,CB,ATT,TASK
assert not (JOB/'handoff-locks.json').exists(), 'already frozen'
qa=json.loads((JOB/'qa.json').read_text(encoding='utf-8'))
assert qa['status']=='passed'
inputs=json.loads((JOB/'input-locks.json').read_text(encoding='utf-8'))
assert all(sha(ROOT/x['path'])==x['sha256'] for x in inputs['files']), 'input changed since QA'
event=json.loads((JOB/'stdout.jsonl').read_text(encoding='utf-8-sig').splitlines()[0])
assert event=={'type':'thread.started','thread_id':TASK}
byunit=defaultdict(list)
for x in map(json.loads,(JOB/'source-extracts.jsonl').read_text(encoding='utf-8').splitlines()):
    u,p=x['anchor'].rsplit('-P',1);byunit[u].append(int(p))
ranges=[]
for u,ps in sorted(byunit.items()):
    ps=sorted(set(ps)); a=b=ps[0]
    for n in ps[1:]:
        if n==b+1:b=n
        else:ranges.append({'source_unit_id':u,'first_paragraph':a,'last_paragraph':b});a=b=n
    ranges.append({'source_unit_id':u,'first_paragraph':a,'last_paragraph':b})
write('reading-scope.json',{'producer_task_id':TASK,'new_continuous_paragraph_count':450,'ranges':ranges,
 'additional_single_paragraph_reads':'BP final-short-recall F entries for 936 and F2; BP short-recall S278/S492/S497/S498/S511/S514; material S245/S246; seven exact 魔道，生死逆动 locations. Overlap not counted again.',
 'direct_counter_read':'all four BY files: counter-review, item-review, usage-review, n2-review',
 'direct_producer_read':'corresponding literary/usage/handoff passages and complete n2-sources; not all 129 entries anew',
 'inherited_reading':{'BP_task': '01a115a4-fd20-7ed3-adef-4851dc6fbba5','BP_indexed_complete_paragraphs':6041,'BP_remaining_boundary_only':1048,'BY_task':'01a115fc-be34-7e60-bb59-a63f1206944a','BY_new_continuous_paragraphs':460,'responsibility':'retained with original task IDs; not this producer reading'},
 'external_evidence':'no new external visits; full BP/BY N2 limitations and dates inherited, including 2026-10-07 contacts and 2026-08-26 old records; lexical compositions are new literary choices, not attested whole names',
 'not_read':'in-flight cultural 206 manuscript; continuation history; unrelated package histories; CG six rework points beyond interface lines; no comprehensive whole-book negative scan'})

handoff='''# 本地返修P交接

生产者：`01a1164e-53a9-7fe1-99a7-9195b72b8018`，本job首条thread.started确认。状态：已完成并冻结的新P提案，待不同真实C与根A；未accepted、未安装、未签M3通过。全部产物仅本job。

先读producer.md、usage-routing.md，再读precise-delta.json的62处old/new和combined-preview.json的50行组合预览。affected-use-routing.json有260条实际入口/明确排除路由，246个不同源锚；source-extracts.jsonl与reading-scope.json记录450段本次连续B571实读。它们不是全129重审、全候选真用法证明或继承阅读改署。

本P选择：太古两项接Primordial Starfield地域根；1088自述仅double，P27后金线投影明示；树魂撤取魂许可，1523/1524/1525接Mountain-and-Sea Tree并保soul/Tree Essence及数量；古魔链选Ancient Demon并同步材料及功法实际派生，其它魔名不作全局替换；2662接Mystic Yin Cauldron、1437接Great Heavenly Venerable、1765接Tusi。苍龙1253P16/1265P37/1406P24只更正为尚未裁，不给新中英文句，2146旧A不覆盖。

精确差分只对锁定旧行的指定span建立后继消费规则。禁止改原P/C/A、旧锁、根表、源文或收据；禁止把预览旧整行覆盖其它局部新稿。档案镜像列在identical_archive_carriers，sha相等，只是同一旧文字的另一个消费地址。BL旧Ancient Demon Devours Heaven和Primordial Devil Dao等早案继续被BZ后继覆盖，不能因预览再出现便恢复为有效主选。未改语义/用法/外源访问及阅读身份仍按原链。

直接旧链：P 01a115a4-fd20-7ed3-adef-4851dc6fbba5 → C 01a115fc-be34-7e60-bb59-a63f1206944a → A 01a0b8cd-4168-7bb2-a7fd-afa33b150d85。新链由本P开始，尚没有本稿的C或A，旧C不算已审这些新字节。根仍为后续A，本任务未派生助手。

QA仅只读输入、标准管线重建、哈希、old唯一、span无重叠、预览组合、锚和继承优先保护：86锁定输入不变，4派单锁及108直接引用相符，57条相关接口引用相符，B571复现。脚本verify_package.py不带--save可只读重核；这些机械事实不替代双语反审、裁定或正式M3 QA。完整hash见handoff-locks.json；本交接不签未来formal subject。

复现文学差分可在新的未冻结同构job使用build_package.py与prepare_provenance.py；本job冻结后生成脚本拒绝写入。中文摘录由标准novel_pipeline._current_corpus_for_assembly()重建，verify_package.py按锚逐段复核。没有绕过管线写出新定本。

元神/本源接口仍交后继，未读在途文化206稿，CG六项返修不在此承接；称号、人物、器物、族类、材料和功法整包未由本P另签通过。原M1/M2接受与未安装中文修订状态不变。止于M3，不启动M4/TP5、试译、全文翻译、发布或推送。冻结即停。
'''
(JOB/'handoff.md').write_text(handoff,encoding='utf-8')
outputs=['producer.md','usage-routing.md','precise-delta.json','combined-preview.json','affected-use-routing.json','source-extracts.jsonl','reading-scope.json','input-locks.json','input-verification.json','interface-verification.json','read-inputs.json','qa.json','work_support.py','build_package.py','prepare_provenance.py','verify_package.py','freeze_package.py','handoff.md']
outputlocks=[{'path':x,'sha256':sha(JOB/x),'bytes':(JOB/x).stat().st_size} for x in outputs]
bound=lambda p:{'path':p,'sha256':sha(ROOT/p)}
manifest={
 'producer_task_id':TASK,'role':'producer','stage':'M3','status':'frozen_completed_local_producer_submission_not_accepted',
 'identity_evidence':{'path':'stdout.jsonl','selector':'first line only','event':event,'host_maintained_not_modified':True},
 'frozen_at_utc':datetime.now(timezone.utc).isoformat(),'job_directory':str(JOB),'context_policy':'full-context',
 'scope':{'repairs':['R1 3033/3042','R2 1088','R3 1524/FORM057 with 1523/1525','R4 936 and explicitly listed material/technique Ancient Demon derivatives'],'interfaces':['I1 2662','I2 1437','I3 1765'],'status_only':['B1 SU1253P16/SU1265P37/SU1406P24'], 'not_new_approval':'all adjacent complete packages, M3 project, Chinese source corrections'},
 'direct_old_chain':{'producer_task_id':'01a115a4-fd20-7ed3-adef-4851dc6fbba5','producer_handoff':bound(BP+'handoff-locks.json'),'counter_task_id':'01a115fc-be34-7e60-bb59-a63f1206944a','counter_handoff':bound(BY+'handoff-locks.json'),'adjudicator_task_id':'01a0b8cd-4168-7bb2-a7fd-afa33b150d85','adjudication':bound(ATT+'M3-other-20261007-complete/adjudication.md')},
 'frozen_interface_chains':{'technique_producer':bound(BZ+'handoff-locks.json'),'technique_counter':bound(CG+'handoff-locks.json'),'title_producer':bound(BX+'handoff-locks.json'),'title_counter':bound(CB+'handoff-locks.json'),'other_direct_chains':'exact files, SHA and read limits in input-locks.json; actual identities remain in each direct locked P/C/A'},
 'source_binding':{'critical_sha256':'B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0','m2_snapshot_sha256':'D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA','host_declared_chinese_projection_sha256':'F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C','pending_source_changes_installed':False,'three_canglong_loci':'unadjudicated; old NOM2146 formation decision not applicable'},
 'canonical_input_manifest':{'path':'input-locks.json','sha256':sha(JOB/'input-locks.json')},
 'local_actual_payloads':[x for x in outputlocks if x['path'] in ['producer.md','usage-routing.md','precise-delta.json','affected-use-routing.json']],
 'formal_subject':'not produced or signed; no future representation digest certified',
 'output_files_relative_to_job':outputlocks,
 'qa':qa['checks'],'qa_limits':qa['limits'],
 'next_chain':'distinct real bilingual C must read these locked actual bytes; root A then explicitly adjudicates. Neither is signed by this task.',
 'stop_condition':'Frozen now; producer stops. No further mutation, dispatch, root write, receipt, accepted state, translation or publication.'}
write('handoff-locks.json',manifest)
print(json.dumps({'status':manifest['status'],'producer_task_id':TASK,'handoff_sha256':sha(JOB/'handoff-locks.json'),'output_files':len(outputlocks),'operations':qa['checks']['old_new_operations'],'input_unchanged_at_freeze':True},ensure_ascii=False))
