"""Materialize this reviewer's authored decisions and exact locked references locally."""
import sys
sys.dont_write_bytecode=True
import json, pathlib, hashlib, csv
from datetime import datetime,timezone
from functools import lru_cache

JOB=pathlib.Path(__file__).resolve().parents[1]
ROOT=pathlib.Path(r'.')
FF=ROOT/'build/cli-construction/m2-d9a4-three-sentences-producer-20261011-ff/job-01'
FE=ROOT/'build/cli-construction/m2-d9a4-seven-fixes-adjudicator-20261011-fe/job-01'
FC=ROOT/'build/cli-construction/m2-d9a4-seven-fixes-counter-20261011-fc/job-01'
CAND=FF/'build/candidate-root'
STEM='data/nomenclature/discovery/m2-d9a4-three-sentences-20261011'
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest().upper()
@lru_cache(maxsize=None)
def file_sha(p):return sha(p.read_bytes())
def ch(x):return sha(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def ref(p,base=ROOT,pointer=None):
    x={'path':p.relative_to(base).as_posix(),'sha256':file_sha(p),'path_base':'repository-root' if base==ROOT else 'this-counter-review-job'}
    if pointer is not None:x['pointer']=pointer
    return x
def save(path,obj):
    p=JOB/path; assert p.resolve().is_relative_to(JOB)
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))

assert not (JOB/'build/handoff-locks.json').exists(),'Already frozen; do not rewrite'
event_bytes=(JOB/'stdout.jsonl').read_bytes().splitlines()[0]
event=json.loads(event_bytes);assert event['type']=='thread.started'
TASK=event['thread_id'];assert TASK=='01a12b3a-b2d6-7e10-91f2-55a6de61c42d'
PFILE=ROOT/(STEM+'.producer.json');P=load(PFILE)
AFE=ROOT/'data/nomenclature/discovery/m2-d9a4-seven-fixes-20261011.adjudication.json'; A=load(AFE)
CFC=ROOT/'data/nomenclature/discovery/m2-d9a4-seven-fixes-20261011.counter-review.json'; C=load(CFC)
assert len({TASK,P['task_id'],A['task_id'],C['task_id']})==4
stamp=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
items={x['item_id']:x for x in rows(CAND/'nomenclature/items.tsv')}
groups={x['group_id']:x for x in load(CAND/'nomenclature/input-dispositions.json')['dispositions']}
checks=load(JOB/'build/targeted-consistency.json')
govvalues=load(JOB/'build/governance-119-checked-values.json')
gova=load(FE/'build/governance-119-adjudication.json')
assert [x['id'] for x in govvalues[:13]]==P['governance_119']['supported_origin_rows']['ids']
assert [x['id'] for x in govvalues[13:]]==P['governance_119']['reviewed_name_rows']['ids']

reasons={
 'NOM-003362':'支持。247P38直接称四派联盟，P37—39的对话承接完整。250P27的国境、250P34的四派动员及259P6战场继续有各自用途；新句只纠正首个称名，不删后出锚。完整notes前段、context_anchor和组rationale现在一致。四方仍限水墨门、白云宗、青木崖、黑魂派；境内修士不因此全成成员，不并五派联盟，不推成立时间。',
 'NOM-003381':'支持。655P19为孙泰回述在东临星做吕家百年杂役，P20叙烙印、P21王林复问、P22列三姓；杂役原字保留。1472P24—25禁制、1474P1/P11/P46后出用法照存，P11仍是传闻声源。1472P28才披露许、吕、刘为向家分支，且仅少数老怪知晓；不倒写655，不倒转分支方向、不并许家或东临家族。完整notes和字段现同指655P19，cross-volume保留。刘家完整组织称名仍1472P26，655P22仅姓氏线索；341P66刘家村是地名，不能代作此组织首称。',
 'NOM-003386':'支持。645P35孙雪山自报冉云星孙家族人，明确早于647P17的独立称名；647P19/P31城池、650P34家族修士、650P53支系、651P31孙启明自报负责人及本家老祖保持分层。完整notes前后、字段和组解释无新矛盾。不把本城支系扩成所有孙姓或完整族史。196P80的公孙家是复姓构成的另一称名，子串孙家不改变本项首锚。'
}
repair_reviews=[]
for i,p in enumerate(P['repair_decisions']):
    row=items[p['item_id']];g=groups[p['group_id']]
    assert row['notes']==p['new_notes'] and row['context_anchor']==p['anchor']
    repair_reviews.append({'finding_id':f'FH-C0{i+1}','item_id':p['item_id'],'group_id':p['group_id'],'line_1based':p['line_1based'],'field':'notes','before_sentence':p['old_sentence'],'reviewed_sentence':p['new_sentence'],'current_exact_row':row,'current_row_sha256':ch(row),'notes_sha256_utf8':sha(row['notes'].encode()),'current_exact_group':g,'record_sha256':ch(g),'disposition':'pass','reason':reasons[p['item_id']],'producer_pointer':f'/repair_decisions/{i}','FE_repair_authority':ref(AFE,pointer=f'/C02_residual_adjudications/{i}'),'scope':'本次直接中文反审；未变正确部分依FE完整适用意见继承，不迁移旧链接受状态。'})
save('build/three-sentences-reviewed-values.json',repair_reviews)

gov=[]
for i,x in enumerate(govvalues):
    role='producer' if i<13 else 'counter-reviewer'
    support='已逐行读取原命题、定位、证据、来源、访问日期、status、notes及旧指针；与FE/FC锁定实值和新候选全部字段相同，未添源流断言。只承接该行既裁外源背景及小说应用限度的当前版本责任。' if i<13 else '已逐行读取结构、姓/名、构件、文化共鸣、关系、披露限制、status、notes及旧指针；与FE/FC锁定实值和新候选全部字段相同。只承接既裁中文结构与声源、条件、歧义的当前版本有限反审，不新选读音或英语。'
    gov.append({**x,'P承接':ref(PFILE,pointer='/governance_119'),'FE有效裁定':ref(FE/'build/governance-119-adjudication.json',pointer=f'/rows/{i}'),'FC原承接':ref(FC/'build/governance-119-continuation.json',pointer=f'/rows/{i}'),'current_actual_responsibility':{'producer_task_id':P['task_id'],'producer_receipt_id':'RCP-20261011-5007','counter_reviewer_task_id':TASK,'counter_review_receipt_id':'RCP-20261011-5008'},'C_disposition':'support-unchanged-value-and-bounded-current-responsibility','C_reason':support,'conditional_pointer':{'field':x['field'],'before':x['current_exact_row'][x['field']],'actual_responsible_role':role,'actual_responsible_receipt':'RCP-20261011-5007' if i<13 else 'RCP-20261011-5008','state':'not-applied; requires third actual A disposition, final applicable accepted chain and standard QA'},'immutable_history':'原作者、原研究来源、访问日、状态、完整P/C/A锁稿、原receipt身份/创建时间/输入输出hash及审查边均不改署；不复制5004/5005作新链。','future_A_identity_or_hash':None})
save('build/governance-119-current-review.json',{'schema_version':2,'task_id':TASK,'counter_review_receipt_id':'RCP-20261011-5008','producer_output_sha256':sha(PFILE.read_bytes()),'subject_sha256':P['subject_sha256'],'created_at':stamp,'status':'bounded-current-review-completed; pointers-not-applied','rows':gov,'historical_chain':load(FC/'build/governance-119-continuation.json')['historical_chain'],'limits':'继承原文学研究，不冒称本C新访13条外源、重审106项全部小说窗口或为旧研究作者。真实后继责任限此119条锁定实值；正式指针由根依第三A最终处分装配。'})

group_reviews=[]
for i,(a,c) in enumerate(zip(A['group_adjudications'],C['group_reviews'],strict=True)):
    g=groups[a['group_id']];assert ch(g)==a['record_sha256']==c['record_sha256']
    repair=next((x for x in repair_reviews if x['group_id']==g['group_id']),None)
    if repair:
        basis='direct-three-sentence-review';reason=repair['reason'];findings=[repair['finding_id']]
    elif a['adjudication_basis_key']=='inherit-exact-unchanged-effective-judgment':
        assert a['disposition']=='accepted'
        basis='inherit-FE-1533-exact-effective-judgment';reason='本次核当前组对象、checked范围及源版本未漂移，精确继承下列FE及其完整有效P/C/A实质判断。原声源、条件、歧义、锚、实际用法、适用成员与盲点全部保留；不是本C重新阅读该组全套小说和外源，也不是逐负项新增pass。';findings=['FH-C05']
    else:
        assert a['disposition']=='accepted'
        basis='inherit-FE-30-bounded-current-support';reason='精确继承FE对此未变当前应用的限域支持及完整有效P/C理由。候选只有另三格notes改变，本组实值、采用优先级及源版本未漂移；不把该局部支持扩大到同组未改成员的新审。';findings=['FH-C05']
    group_reviews.append({'group_id':g['group_id'],'record_sha256':ch(g),'checked_input_ids':a['checked_input_ids'],'subject_sha256':P['subject_sha256'],'disposition':'pass','review_basis_key':basis,'reason':reason,'finding_ids':findings,'effective_FE_adjudication':ref(AFE,pointer=f'/group_adjudications/{i}'),'effective_FC_review':ref(CFC,pointer=f'/group_reviews/{i}'),'inherited_chain_and_limits':'按精确FE对象连同其inheritance_basis和实际适用附件全部继承；FE整个PROJECT的rework-required仍为历史关闭，不移成当前接受。','current_repair_evidence':ref(JOB/'build/three-sentences-reviewed-values.json',JOB,f'/{repair_reviews.index(repair)}') if repair else None})

identity={'path':(JOB/'stdout.jsonl').relative_to(ROOT).as_posix(),'event_type':'thread.started','thread_id':TASK,'first_event_sha256':sha(event_bytes),'hash_scope':'first event bytes excluding line terminator','host_owned_read_only':True}
save('build/identity-evidence.json',identity)
allref=load(JOB/'build/input-locks.json')
for p in [ROOT/'data/governance/schema.md',ROOT/'scripts/novel_pipeline.py',PFILE.with_suffix('.md')]:
    rec={'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size}
    if rec not in allref['locked_inputs']:allref['locked_inputs'].append(rec)
allref.update(task_id=TASK,identity_source=identity,meaning='字节锁清单；不代表全文重读清单。直接阅读、机械核验和精确继承分别见本C正文及actual_review_scope。')
save('build/input-locks.json',allref)
inherited_values={}
for field in ['finding_adjudications','changed_notes_adjudications','origin_successor_adjudications','artifact_use_adjudications','claim_support_supplement_adjudications','name_structure_adjudications','form_adjudications','dossier_adjudications','organization_current_applications']:
    inherited_values[field]={'effective_locked_FE':ref(AFE,pointer='/'+field),'count':len(A[field]),'scope':'完整继承既裁实值、理由、voice/条件/歧义/采用优先级；三条组织notes只以本次准确新值替换FE残句，除此未改。'}

doc={'schema_version':2,'stage':'M2','scope_id':'PROJECT','task_id':TASK,'producer_task_id':P['task_id'],'counter_review_receipt_id':'RCP-20261011-5008','review_of_receipt_id':'RCP-20261011-5007','producer_output_sha256':sha(PFILE.read_bytes()),'input_sha256':sha(PFILE.read_bytes()),'subject_sha256':P['subject_sha256'],'screening_sha256':P['screening_sha256'],'source_critical_sha256':P['source_critical_sha256'],'chinese_projection_sha256':P['chinese_projection_sha256'],'input_census_sha256':P['input_census_sha256'],'created_at':stamp,'status':'completed','overall_disposition':'pass','context_policy':'full-context','stage_accepted':False,'receipt_written':False,'meaning_of_disposition':'本C支持新P三句修复、119行有限当前责任承接及未变有效裁定继承，未发现新的文学返修或新增未决；是反审意见，仍待第三真实A和最终标准QA，不构成M2接受。','identity_source':identity,'locked_producer':ref(PFILE),'locked_producer_readable':ref(PFILE.with_suffix('.md')),'candidate_root':CAND.relative_to(ROOT).as_posix(),'locked_candidate_outputs':ref(FF/'build/output-locks.json'),'candidate_tree_sha256':checks['candidate_tree_sha256'],'candidate_file_count':68,'locked_predecessor_chain':P['locked_predecessor_chain'],'reference_resolution':{'default':'repository-root','this-counter-review-job':JOB.relative_to(ROOT).as_posix(),'FF_original_job':FF.relative_to(ROOT).as_posix(),'FE_original_job':FE.relative_to(ROOT).as_posix(),'FC_original_job':FC.relative_to(ROOT).as_posix(),'rule':'归档正文中的相对build路径从各原job解析；不以新根文件替换旧输入。'},'input_lock_manifest':ref(JOB/'build/input-locks.json',JOB),'readable_counter_review':{'path':STEM+'.counter-review.md','path_base':'this-counter-review-job'},'repair_reviews':repair_reviews,'governance_119_current_review':ref(JOB/'build/governance-119-current-review.json',JOB),'governance_finding':{'finding_id':'FH-C04','disposition':'support-bounded-current-responsibility-awaiting-third-A','reason':'已读新P承接声明、FE完整治理处分和119行完整实值；当前全行及准确位置与FE/FC相同，差分为零。13个4001和106个4002现仍存在，是待新真实链落地的治理步骤。允许根在真实P5007/C5008/第三A链成立并通过最终校验后仅改两类当前责任指针；不要求P伪造未来A，不将旧5004/5005写入新链，也不按v1要求119份新研究。'},'inherited_value_support':inherited_values,'group_reviews':group_reviews,'actual_review_scope':{'producer_complete_json_and_md_read':True,'previous_EW_P_complete_json_and_md_read':True,'FC_complete_readable_and_all_seven_substantive_findings_read':True,'FE_complete_readable_and_all_applicable_substantive_findings_read':True,'full_group_library_reread':False,'groups_bound':1566,'inherited_unchanged_effective_groups':1533,'inherited_FE_bounded_supported_groups':30,'directly_reviewed_modified_groups':3,'governance_full_current_rows_read':119,'governance_row_changes':0,'full_current_organization_rows_read':4,'complete_unique_source_paragraphs_directly_read':42,'source_paragraphs':ref(JOB/'build/source-paragraphs-for-review.json',JOB),'FE_source_paragraphs_mechanically_rechecked_without_claiming_all_reread':88,'mechanical_paragraph_anchor_checks':2112,'mechanical_unique_paragraphs':1932,'new_external_page_visits':0,'negative_spot_checks_new':[],'negative_inheritance':'原X001的676P12—16、X002/X003、原27项、茶境单项及B571两称号只保其已裁实际checked范围与盲点；本次未新增逐负项检查，历史1458未逐项范围不冒已读。','bounded_nonaddition_ids':A['actual_scope']['bounded_nonaddition_ids'],'bounded_nonaddition_disposition':'原有同指未决与声源、条件、有限处置原样继承，不改成已证排除。'},'findings':[{'finding_id':x['finding_id'],'disposition':'pass','reason':x['reason']} for x in repair_reviews]+[{'finding_id':'FH-C05','disposition':'inherit-valid-bounded-support','reason':'1533原有效及30前轮当前限域支持按精确FE对象继承；公孙家同指未证、单项化灵草与N02局部乾风、DOS/FORM分载、府壁引文日期、四象声源/转引限制均不改。'}],'qa_evidence':{'targeted_consistency':ref(JOB/'build/targeted-consistency.json',JOB),'candidate_differences':ref(JOB/'build/candidate-differences.json',JOB),'group_consistency':ref(JOB/'build/group-consistency.json',JOB),'v2_required_coverage':ref(JOB/'build/v2-required-coverage.json',JOB),'P_standard_calculation':ref(FF/'build/standard-check.json'),'subject_binding_method':'采用已逐字核锁的新P唯一标准计算结果，独立核当前68文件、三格差分、source critical、screening文件hash及输入census；本C未重跑全套subject/nomenclature QA。','current_registry_archive_observation':'5005/5006/5007的canonical output已逐字节匹配；P报告的2个当时归档诊断不作为现存内容缺陷。','full_standard_QA_run':False,'final_standard_QA_required':True},'precise_literary_rework_requests':[],'new_unresolved_findings':[],'remaining_governance_actions':['第三真实A读取完整有效新P/本C及全部实质意见，独立处分；未预填A身份、hash或接受结论。','根按真正P5007／本C5008／第三A最终处分装配119当前责任指针、真实receipt和快照字段，保护旧研究史。','最终完整标准QA仍须完成；若装配改变文学值或版本则按实际影响重核。'],'prior_snapshot_status':'BFBA remains stale; old 5004→5005→5006 attempt remains closed rework-required','formal_actions':{'candidate_modified':False,'P_or_prior_locked_artifacts_modified':False,'formal_tables_or_registry_modified':False,'future_A_prefilled':False,'English_research_or_selection':False,'formal_M2_acceptance':False}}
save(STEM+'.counter-review.json',doc)

md=f'''本轮真实独立中文 C5008 反审已完成，整体意见为 **pass（限于下列实际审理及继承范围）**。三句首锚修复成立，119行未变实值的当前责任承接可支持，未发现新的文学返修项或新增未决。这是交第三真实A的反审稿，M2尚未接受。

本C任务 `{TASK}`／`RCP-20261011-5008`，创建 `{stamp}`，身份只取本job宿主 `stdout.jsonl` 第一条 `thread.started`。P为 `{P['task_id']}`／5007，前轮C为 `{C['task_id']}`／5005，FE为 `{A['task_id']}`／5006，与本C互异。没有用owner或继承环境ID代签。

本C绑定P JSON `{sha(PFILE.read_bytes())}`，P正文 `{sha(PFILE.with_suffix('.md').read_bytes())}`；subject `{P['subject_sha256']}`，screening `{P['screening_sha256']}`，当前批判文本 `{P['source_critical_sha256']}`。候选为FF原job的68文件，tree `{checks['candidate_tree_sha256']}`。归档P/FC/FE正文中的相对build链接按各原job解析；具体路径和hash见[控制稿](./m2-d9a4-three-sentences-20261011.counter-review.json)和[输入锁](../../../build/input-locks.json)。

**三句实际修复均支持。** 我已读新P完整正文和JSON、前轮EW完整P、FC完整正文和全部七项实质意见、FE完整适用裁定及其精确记录，并读三条当前整行notes与对应组完整解释、限制。以下是本次新值的实际反审，不借前轮返修处分代审。

| 条目／items行 | 本次完整替换句 | 意见 |
| --- | --- | --- |
| NOM-003362／3343 | 当前首个字面称名锚为SU-000247-P0038。 | 支持；与字段和notes前段一致 |
| NOM-003381／3362 | 当前首个字面称名锚为SU-000655-P0019。 | 支持；保杂役原字、后出披露及跨卷复现 |
| NOM-003386／3367 | 当前首个字面称名锚为SU-000645-P0035。 | 支持；保城池、支系与本家区分 |

{reasons['NOM-003362']}

{reasons['NOM-003381']}

{reasons['NOM-003386']}

上述三个旧句在各条notes中各替换一次，除此之外的文字和字段均未改。三项当前完整实值及理由在[逐项反审表](../../../build/three-sentences-reviewed-values.json)。field-diff.jsonl第133、137、141行为历史before/after，随其文件原字节保留，不能追改；P的repair_authority还保留FE旧整句作为返修依据，具有明确历史层次，不是候选现行矛盾。

**119行是本次实际承担的有限当前责任。** 我逐行读了13条supported origin与106条reviewed NAME的完整实值，并核当前候选与FE／FC准确行号、全字段和整行hash，119行零差分。13条是ZHOR-019252—019263及019266，位于chinese-origins.tsv第8877—8889行；106个NAME的ID、位置、完整值和本C逐行承接均在[119行当前反审](../../../build/governance-119-current-review.json)。未以总数或索引代替实际值。

13条保其原来源、定位、访问日、命题与限度：题名互文和候选术图owner分开；干鱼画对象李倩梅、原CText与后出另核来源分开；山水三段只供梦中比较；浮生若梦辞书义与李白原序分载；业火文化背景不替小说效力；井月经文叙述层次与实际抽魂对照不改作者意图；杉／衫、九／久的构形限度保留。106条保原中文结构、关系、声源、条件与披露边界，例如朴南子与柳三不硬拆姓界、称号不变俗名、拟授和许诺不写成已履职、同形人物不自动合并、当地仙阶对照不扩成完整换算表。旧日期或历史版本措辞是原证据记录，不以此次读取日重签。

本C明确承担这些未变实值在P5007锁定当前版本中的有限独立复核；P5007已明确承担生产承接。13个evidence_receipt_id仍4001、106个review_receipt_id仍4002，尚未落地是治理步骤，并非P必须伪造未来A的内容缺项。现行v2允许在真实链成立并通过最终校验后，由根仅将这13个当前字段指向实际P5007、106个当前字段指向本实际C5008；第三A须另行处分。不得照搬旧5004/5005为新链，不改变原作者、来源、日期、status、原P/C/A锁稿、receipt身份与审查边；不恢复stale的旧PROJECT。此责任不宣称本C重访全部外源或重读106项全部小说窗口，不套v1要求119份新研究。

**未变有效裁定按精确范围继承。** 控制JSON共1566条：1533条原有效裁定、FE的30条当前限域支持、3条本次直接实审。每条绑定当前组hash、实际checked成员和精确FE／FC对象；组本身字节未变，三项改变的是items里的notes和整体subject，已另绑新P。全体积极／身份必审范围保持完整，负向组只继承原实际checked范围，不能把1566条pass理解为本次重读1566组全部原文。

FE的C01治理原则和C02正确部分依上述实际承接。C03公孙家保持同指未证，不证明相同或不同；原196P80金纹木雕不能用FC概述“金雕”另立物名。C04的26条notes、8条proposed origin及其局部采用优先级不变，原声源、模态和后出披露全部保留。化灵草只移058入单项组，identity_change仍反映实质改义，不外推其余10成员；乾风只沿N02已裁局部支持，不把另39成员签为新审。三条NAME提案、五条FORM、七项器物实际用法及两项本地支持补充继承各自旧裁，proposed／空receipt不伪改。

C05的DOS-008004守successor-03，FORM-000241守successor-04，保空间层与洞府界整体区别及component-of关系。C06的020262保1603P71完整定位引文及2026-10-11新读取日，006049旧行和2026-08-28不改。C07四象五份中文辞书的名称／并列背景、辞书转引层次、小说实际价值与禁限完整继承：1633P21归白虎战将；1392P43老朱雀反事实、术法显化、虎灵心绪不合为族史；青龙不换苍龙，玄武不据神兽词义证明族祖肉身；004303/011312/011313/011332旧整对象签名不迁用。本次无外源新增或重访，采用的是FE已经成立且未漂移的审理。

排除项不新增逐项pass。原X001的676P12—16、X002/X003、原27项、茶境单项、B571两称号及其盲点只继承原真实有限检查；本C未重扫负项池。R004/R021/R036/R037/R042/R043/R044保原有界未决和声源条件，不改写成已证排除。小规模外源发现盲点仍在。

**已核事实与尚待步骤分开记录。** 31项P输入、FF68文件、EW68文件、FE157项输入及18项输出锁全部匹配。FF相对EW只有items.tsv与task-receipts.tsv变；前者仅三格notes，后者仅追加真实5005/5006/5007，原字节前缀未动，其余66文件原字节一致。当前source通过标准管道重建为D9A4；screening文件hash、3802输入census和1566控制组hash／checked范围均核实。FE88段原文与当前逐字一致，控制组的2112个段落锚（1932个不重复段落）核hash；这些是机械一致性，不冒称全部全文重读。本次直接阅读42个完整段落见[原文集](../../../build/source-paragraphs-for-review.json)，包括三项首锚、必要后出语境及两处字符子串排误。

P一次标准计算的3802输入／2156组valid、complete可继承作该锁版本的计算事实；120项nomenclature错误仍是119治理依赖加1缺accepted PROJECT A。P当时本地registry两诊断出于canonical归档未完成，如今根P原字节和新增5005/5006/5007输出均已核，不把它们当现存内容缺陷。本C没有循环运行缺接受链时的慢全QA，也没有另称已独立重算subject；准确绑定P输出hash及其标准计算结果。最终完整标准QA仍必须完成。

本稿冻结后可交第三真实A读取完整有效P/C和全部实质意见。根以后只按实际P5007／本C5008／第三A处分装配119指针、真实receipt及快照字段，并执行最终QA；无需等待英文准备。当前未改P、候选、他人或冻结稿、正式表及宿主文件；未替A裁定、未选英语、未接受M2或推进M4/TP5、试译、全文翻译。
'''
path=JOB/(STEM+'.counter-review.md');path.write_text(md,encoding='utf-8',newline='\n')
receipt={'receipt_id':'RCP-20261011-5008','task_id':TASK,'role':'counter-reviewer','stage':'M2','scope_id':'PROJECT','input_sha256':sha(PFILE.read_bytes()),'output_path':STEM+'.counter-review.json','output_sha256':sha((JOB/(STEM+'.counter-review.json')).read_bytes()),'review_of_receipt_id':'RCP-20261011-5007','context_policy':'full-context','status':'completed','created_at':stamp,'notes':'真实独立中文C；三句修复pass，119行未变实值有限当前责任支持，1533旧有效及30前轮支持精确继承；待第三真实A与最终QA。仅job交付，正式归档与registry由主任务办理。'}
save('build/receipt-candidate.json',{'schema_version':1,'formal_registry_written':False,'row':receipt,'identity_source':identity})
print(json.dumps({'task_id':TASK,'created_at':stamp,'json_sha256':receipt['output_sha256'],'md_sha256':sha(path.read_bytes()),'group_records':len(group_reviews),'gov_rows':len(gov),'state':'draft materialized; validate before freeze'},ensure_ascii=False))
