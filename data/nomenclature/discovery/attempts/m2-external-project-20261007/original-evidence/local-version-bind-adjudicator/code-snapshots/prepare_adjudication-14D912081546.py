"""Represent this task's explicit decisions; all outputs stay in this job."""
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

JOB=Path(__file__).resolve().parent
ROOT=Path('.')
DISC=ROOT/'data/nomenclature/discovery'
CJOB=ROOT/'build/cli-construction/m2-local-version-bind-counter-20261007-m/job-01'
assert not (JOB/'handoff-locks.json').exists(), 'Frozen output cannot be rewritten'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest().upper()
def write(p,x):
    p=JOB/p;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def ref(p):return {'path':str(p.relative_to(ROOT)).replace('\\','/'),'sha256':sha(p)}
P=read(DISC/'m2-local-version-bind-20261007.producer.json')
C=read(DISC/'m2-local-version-bind-20261007.counter-review.json')
audit=read(JOB/'build/audit-summary.json')
with (JOB/'stdout.jsonl').open(encoding='utf-8-sig') as f:
    event=next(json.loads(l) for l in f if json.loads(l).get('type')=='thread.started')
task=event['thread_id']
assert task==audit['task_id'] and task not in [P['task_id'],C['task_id'],'01a0b8cd-4168-7bb2-a7fd-afa33b150d85']
now=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
# Literary decisions were made and recorded in adjudication.md before creating any receipt.
reasons={
 'inherited-unchanged':'采用本组当前版本适用性继承。已核当前载荷无实质差分、C与旧C/A的确切组锁及checked范围相接；完整原reason、current_adopted_limits、inheritance_basis和原A特别处置继续有效。源改版没有取消这些局部条件，故无需重作原研究；原文学与外访责任仍属原任务，未选历史文字不恢复采用。',
 'inherited-file-locks':'采用本组仅整文件锁刷新的接续。M1三字实际P/C/A及正式安装已锁定改动边界；当前局部锚、成员、所选命题、来源和限制未变，critical/manifest锁更新不另造文化或排除结论。采用C的适用性意见及所指旧C/A完整限制，原实质判断不改署。',
 'second-spirit-anchor':'采用F388-0203两处289P26段锁及成员投影更新，采用ZHOR-006643两引句改为从化神中期。完整段落的成功化神、他的修为与元婴相承，失珠后果及日后成就仍是条件和将来用途。selected ZHOR-007524、S33/SRC-M2-F388-040及原元神类义可用而第二与并行修成机制独立的限界不变；不重新采用006643历史能力式义文，不把黑珠等同第二元神或已完成能力。',
 'form-black-title':'采用FORM-000552→NOM-001836及136P32首锚。第一人称我黑衣魔君和136P37黑衣魔君上官墨的直接同位足证称号表层共指，不另立人物，不附会服色、宗教身份或典源，不增上官老魔稳定形式。接续该输入原有界无需追加去向，只裁本次局部称号，不证明穷尽无上游来源。',
 'form-eight-title':'采用FORM-000201首锚145P47及保留151P6同位。第一人称我八极魔君是较早可见表层，后文八极魔君端木极使既有人物归属有据；首锚前移不使145段提前披露端木本名，不另立身份或八极文化命题。接续原有界无需追加去向，不把局部核读扩大为排除池复审。'
}
groups=[]
for i,r in enumerate(C['group_reviews']):
    key=r['review_basis_key']
    g={'group_id':r['group_id'],'record_sha256':r['record_sha256'],'checked_input_ids':r['checked_input_ids'],'disposition':'accepted','reason':reasons[key],'adjudication_basis_key':key,'counter_review_pointer':f'/group_reviews/{i}','C_opinion_disposition':'采用本条C意见及完整限制；原研究不改署本A。'}
    if 'inheritance_basis' in r:
        g['inheritance_basis']=r['inheritance_basis'];g['actual_change_pointers']=r['actual_change_pointers']
    else:g['actual_scope']=r['actual_scope']
    groups.append(g)
discrepancies=[
 {'C_finding_index':0,'disposition':'accepted-with-baseline-correction','reason':'D4B3及13空before属于pre-receipt旧候选；正式before为950897原表及旧PROJECT P收据。采用C相对正式表的实际差分，不改P锁稿。中文命题/状态/来源无额外变化，无须新P文学返修。'},
 {'C_finding_index':1,'disposition':'accepted-governance-delta','reason':'106审阅ID回退是真实遗漏描述，不可原样装成已审。明确采用锁C106差分仅接4002；原106中文与锁C-after一致，原实质P/C/A不改署。标准三锁不变，足以有界接续。'},
 {'C_finding_index':2,'disposition':'accepted-scope-clarification','reason':'required全覆盖指本次有限版本适用性，按精确旧链继承1512组；不解释为新增全源/全文重研。'},
 {'C_finding_index':3,'disposition':'accepted-qa-timing-correction','reason':'119是补13P字段前的报告，最终107是106姓名C缺口加1当前PROJECT无accepted A。24警告保旧有界处置；此处未进行正式接受QA。'},
 {'C_finding_index':4,'disposition':'accepted-version-distinction','reason':'旧18输入只有AGENTS/pipeline两个版本不同，不能说全符；本次P锁定现行版本，文学载荷及原输出锁真实对应，历史版本差异不抹除旧研究责任。'}
]
artifact={
 'schema_version':2,'stage':'M2','scope_id':'PROJECT','task_id':task,
 'producer_task_id':P['task_id'],'counter_reviewer_task_id':C['task_id'],
 'review_output_sha256':sha(DISC/'m2-local-version-bind-20261007.counter-review.json'),
 'producer_output_sha256':sha(DISC/'m2-local-version-bind-20261007.producer.json'),
 'subject_sha256':P['subject_sha256'],'chinese_projection_sha256':P['chinese_projection_sha256'],
 'screening_sha256':P['screening_sha256'],'source_critical_sha256':P['source_critical_sha256'],
 'status':'accepted','overall_disposition':'accepted','stage_accepted':False,'created_at':now,
 'meaning_of_acceptance':'采用锁P有限中文绑定、锁C全部实际checked意见及精确106治理接续。仅文学裁定accepted，不表示正式M2门通过；根尚须原标准完整装配dry-run及正式QA。',
 'candidate_root':P['candidate_root'],'readable_adjudication':ref(JOB/'adjudication.md'),
 'reference_resolution':{'base':'.','counter_review_attachment_base':str(CJOB.relative_to(ROOT)).replace('\\','/'),'A_attachment_base':str(JOB.relative_to(ROOT)).replace('\\','/'),'rule':'原链定位及本C记录完整限制共同消费；旧P/C/A的摘句、历史时态与未选文字不独立晋升。'},
 'locked_P_C':C['locked_input_basis'] | {'counter_review_json':ref(DISC/'m2-local-version-bind-20261007.counter-review.json'),'counter_review_md':ref(DISC/'m2-local-version-bind-20261007.counter-review.md'),'counter_handoff':ref(CJOB/'handoff-locks.json')},
 'inheritance_chains':C['inheritance_chains'],'shared_adjudication_reasons':reasons,
 'global_adjudications':{
   'file_locks':{'disposition':'accepted','groups':443,'updates':886,'reason':'两个整文件锁同组刷新；894筛查差分仅另含F388-0203三处、source一处、prior路径/锁两处、TP目标一处及证据数组追加一处。其余去向、成员、命题和条件保留。'},
   'TP_migration':{'disposition':'accepted','from_critical_sha256':'AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46','to_critical_sha256':P['source_critical_sha256'],'original_evidence_preserved':4,'added_M1_evidence':11,'reason':'原四证完整次序和实际消费条件保持。战星野、炼魂、王林推断及未融合等限定不因三字绑定改变；新增证据仅承接三批M1真实链及安装，不重签TP或182批。'},
   'exact_stale_predecessor':P['source_and_subject_locks']['exact_stale_predecessor'],
   'captured_104BB_not_the_stale_predecessor':True,
   'old_project_lifecycle':{'disposition':'accepted','receipt_ids':['RCP-20261004-0001','RCP-20261004-0002','RCP-20261004-0003'],'allowed_changed_fields':['status','notes'],'target_status':'stale','reason':'旧研究与明确限制保留，但旧subject不能接受新源版本；原身份、边及输入输出锁不改。'},
   'unmodified_payload':{'disposition':'accepted','reason':'正式原表到锁候选的中文差分已全字段核清；items、dossiers、N0历史和sources无内容差分，英文历史表只核字节。未选历史义文不因保留重新采用。完整3765输入/2118组去向保旧责任及有界关闭，不宣布旧N0或未做研究完成。'}
 },
 'governance_adjudications':{
   'claim13':{'disposition':'accepted','field':'evidence_receipt_id','before':'RCP-20261004-0001','after':'RCP-20261007-4001','claim_ids':[f'ZHOR-{n:06d}' for n in [*range(19252,19264),19266]],'reason':'仅接本次版本生产责任，正文、支持状态、来源、限界及原实质审裁均不变。'},
   'name106':{'disposition':'accepted','delta_path':C['governance_continuation']['delta_path'],'delta_sha256':C['governance_continuation']['delta_sha256'],'rows':106,'field':'review_receipt_id','after':'RCP-20261007-4002','candidate_after_table_sha256':audit['governance_after_name_table_sha256'],'reason':'精确采用C逐行正式before/锁P before/after。当前中文逐字段等于原106锁C-after，原实质P/C/A不改署；C4002只担本次版本适用性反审。标准报告及原函数复算证明三锁不变，省略delta或改其它文学字段超出本裁。'}
 },
 'producer_description_discrepancy_adjudications':discrepancies,
 'actual_scope':{
   'input_dispositions':3765,'screening_groups':2118,'required_groups':1511,'adjudicated_groups':1514,'accepted_groups':1514,'rework_required_groups':0,'inherited_old_checked_groups':1512,'shared_reason_counts':audit['shared_reason_counts'],
   'extra_checked_input_ids':['item:NOM-001921','item:NOM-001836','item:NOM-001840'],'inherited_negative_spot_checks':27,'historical_negative_unread_count_retained':1458,'name106_literary_fields_inherited':848,'governance_claims':13,'governance_name_rows':106,
   'A_read_current_paragraph_ids':C['actual_review_scope']['directly_read_current_novel_paragraph_ids'],
   'paragraph_read_method':'完整展示锁C的六个自然段，再独立逐字段回对当前生成manifest；其余全书不伪记实读。',
   'reading_method':'完整消费本次P/C，1514记录按五类相同理由读一次，各自组锁、checked及原C/A精确指针全核。旧P完整，旧C/A顶层责任/全部特别裁定及F388原记录实读；旧1512组研究不重读或改署。',
   'external_urls_revisited':0,'new_external_cultural_claims':0,'english_candidates_read':False,
   'limits':'完整去向继承不表示排除池逐项反审；27旧有限查漏与茶境单项不改署；1458仍未逐项反审。不重读822来源或427TP，不重开旧N0，不消除原未定意义与来源盲点，不做M3/M4或翻译。'
 },
 'qa_evidence':{
   'audit_summary':ref(JOB/'build/audit-summary.json'),'upstream_locks':ref(JOB/'build/upstream-lock-verification.json'),'group_consumption_map':ref(JOB/'build/group-consumption-map.json'),
   'reused_standard_reports':[ref(CJOB/'build'/n) for n in ['standard-candidate-validation.json','standard-governance-projection-validation.json']],
   'current_P_errors':107,'C106_projection_errors':107,'warnings':24,'error_classes':{'unknown_name_C_receipt':106,'no_accepted_current_PROJECT_A':1},'screening_valid':True,'screening_complete':True,
   'A_standard_function_use':'原m2_nomenclature_snapshot_subject_sha256从两份锁C标准报告复算；未重跑完整validate_nomenclature，复用其有效锁定证据。',
   'formal_acceptance_QA_run':False,'m2_repair_dry_run':False,'A_receipt_generated_to_get_green':False
 },
 'group_adjudications':groups,'rework_required':[],
 'root_assembly_contract':['本A受审结果仅为锁P加锁C106治理差分，三锁严格保持。','根原字节归档本A，另副本装配真实4001/4002/4003；本A输入为C JSON精确锁。','按原m2-repair-assemble完整dry-run与正式QA决定安装，不能以107错误或本Aaccepted冒充正式M2通过。','不改subject协议或validator，不回写P/C与历史，不做M3/M4翻译。']
}
path='data/nomenclature/discovery/m2-local-version-bind-20261007.adjudication.json'
write(path,artifact)
# Actual output and disposition now exist. Issue only this task's genuine A candidate.
receipt={'receipt_id':'RCP-20261007-4003','task_id':task,'role':'adjudicator','stage':'M2','scope_id':'PROJECT','input_sha256':artifact['review_output_sha256'],'output_path':path,'output_sha256':sha(JOB/path),'review_of_receipt_id':'RCP-20261007-4002','context_policy':'full-context','status':'accepted','created_at':datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),'notes':'第三真实A采用有限中文版本绑定及锁C106治理接续；原实质审裁不改署；仅文学裁定，正式M2仍待根原标准装配QA。'}
with (JOB/'build/a-receipt-candidate.tsv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(receipt),delimiter='\t',lineterminator='\n');w.writeheader();w.writerow(receipt)
write('build/runtime-identity.json',{'source':'本job宿主管理stdout.jsonl中的thread.started','event':event,'distinct_from':[P['task_id'],C['task_id'],'01a0b8cd-4168-7bb2-a7fd-afa33b150d85']})
print(json.dumps({'adjudication':path,'sha256':receipt['output_sha256'],'receipt':'build/a-receipt-candidate.tsv','group_count':len(groups),'stage_accepted':False},ensure_ascii=False))
