"""Serialize this adjudicator's dispositions; never modifies a reviewed input."""
from audit_adjudication import ROOT, JOB, PJOB, CJOB, CAN, PREFIX, OLD, read, sha, objsha, table, save
from datetime import datetime, timezone
import json
import re

if (JOB/'build/handoff-locks.json').exists():
    raise SystemExit('Frozen delivery exists; do not overwrite.')

TASK='01a12b14-6829-7650-b224-0d1eba0bfa25'
RECEIPT='RCP-20261011-5006'
created=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
c=read(ROOT/(PREFIX+'.counter-review.json'))
p=read(ROOT/(PREFIX+'.producer.json'))
olda=read(ROOT/(OLD+'.adjudication.json'))
vals=read(CJOB/'build/reviewed-values.json')
screen=read(CAN/'nomenclature/input-dispositions.json')
groups={x['group_id']:x for x in screen['dispositions']}
identities=read(JOB/'build/identity-evidence.json')
assert identities['A']['event']['thread_id']==TASK
assert len({x['event']['thread_id'] for x in identities.values()})==3

def ref(path, pointer=None):
    path=path.resolve()
    result={'path':path.relative_to(ROOT).as_posix(),'sha256':sha(path),'path_base':'repository-root'}
    if pointer is not None:result['pointer']=pointer
    return result

def localref(path):
    path=path.resolve()
    return {'path':path.relative_to(JOB).as_posix(),'sha256':sha(path),'path_base':'this-adjudicator-job'}

def jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8-sig').splitlines() if line.strip()]

mdpath=JOB/(PREFIX+'.adjudication.md')
md=mdpath.read_text(encoding='utf-8')
sections={}
for i in range(1,8):
    match=re.search(r'\*\*C0'+str(i)+r'：[\s\S]*?(?=\n\*\*|\Z)',md)
    assert match
    sections[f'C0{i}']=match.group(0).strip()

external=[]
for sid,title,url,application,limits in [
 ('009','四星','https://dict.revised.moe.edu.tw/dictView.jsp?ID=143683&la=1&powerMode=0','辞书转引的四方、木火金水及星象成组关系，为名称构件提供背景。','没有直接读古籍原本；不证最早出处、直接借用、族史或将苍龙改写青龙。'),
 ('011','朱雀','https://dict.revised.moe.edu.tw/dictView.jsp?ID=117934&la=0&powerMode=0','星象、南方神与四灵背景支持名称构件。','不迁用ZHOR-004303整对象签名，不并朱雀一脉、四圣宗或神鸟实体。'),
 ('012','青龙','https://dict.revised.moe.edu.tw/dictView.jsp?ID=101997&la=0&powerMode=0','沿FB-C04支持名称／并列背景，服务本地族名辨识。','不推小说族群方位、颜色、外形、力量或族史，不以苍龙替青龙。原registry URL与访问日期不修改。'),
 ('013','白虎（第四版正文）','https://dict.revised.moe.edu.tw/dictView.jsp?ID=13344&ver=4','第四版义2支持西方七宿背景；009另支持五行成组背景。1633P21应用须归白虎战将发言。','词典背景不证小说术效、血缘或三处白虎族用法同指；页脚新版入口不改变此处所读正文版本。'),
 ('014','玄武','https://dict.revised.moe.edu.tw/dictView.jsp?ID=112159&la=0&powerMode=0','沿FB-C07支持名称／并列背景，和本地传承说法分层。','不合并一般龟／龙龟／相似玄字项，不证族祖、圣皇或肉身身份。原registry URL与访问日期不修改。')]:
    external.append({'source_id':'SRC-M2-L499A-'+sid,'title':'教育部重編國語辭典修訂本：'+title,'url':url,'accessed_at':'2026-10-11','read_by_task_id':TASK,'access_method':'web.open; readable Chinese entry body examined','disposition':'support-bounded-current-name-background','supported_application':application,'limits':limits,'registry_modified':False})
save('external-source-checks.json',{'task_id':TASK,'checks':external,'C_original_checks':ref(CJOB/'build/external-source-checks.json'),'meaning':'本A实际重新打开五个页面的核证记录；不替写旧来源表访问史，不新增四条整对象文化claim。'})

governance=[]
for i,x in enumerate(read(CJOB/'build/governance-119-continuation.json')['rows']):
    is_origin=x['table']=='chinese-origins.tsv'
    governance.append({
        'table':x['table'],'id':x['id'],'line_1based':x['line'],
        'current_exact_row':x['row'],'current_row_sha256':x['row_sha256'],
        'field':x['field'],'current_old_pointer':x['current_receipt_value'],
        'C_record':ref(CJOB/'build/governance-119-continuation.json',f'/rows/{i}'),
        'C_actual_this_attempt_responsibility':x['supported_current_responsibility'],
        'C_historical_conditional_proposal':x['governance_successor_proposal'],
        'A_disposition':'support-unchanged-value-and-bounded-real-successor-responsibility',
        'A_reason':'已逐行读当前完整实值、准确行号、旧指针和C实质依据；与EO及当前候选一致。继承原文学意义、来源、日期、声源、限制及原P/C/A责任，不冒新研究。现行v2允许由实际后继承担当前版本责任。',
        'successor_pointer_role':'producer' if is_origin else 'counter-reviewer',
        'successor_pointer_value':None,
        'application_state':'not-applied; this-attempt-closed-rework-required',
        'required_next_chain':'新P锁定承接该整行未变实值；新C读新锁及实际行值／差分并承担有限确认；第三真实A处分后按最终适用链装配。不得把5004/5005直接作为下一接受链，不预填未来A。',
        'immutable_history':'原始研究P/C/A身份、锁稿、hash、直接审查边、时间、来源日期和实质理由不改署。'})
assert len(governance)==119
save('governance-119-adjudication.json',{'schema_version':2,'task_id':TASK,'adjudication_receipt_id':RECEIPT,'stage_accepted':False,'rows':governance,'governance_rule':sections['C01'],'scope':{'supported_origin_evidence_pointers':13,'reviewed_NAME_review_pointers':106,'new_research_claimed':False,'formal_pointer_changes_made':False}})

residuals=[]
for i,x in enumerate(read(CJOB/'build/C02-residuals.json')['residuals']):
    residuals.append({**x,'C_record':ref(CJOB/'build/C02-residuals.json',f'/residuals/{i}'),
        'A_disposition':'rework-required','A_reason':'同一现行notes以本P确认/D9A4名义再次声称旧锚为当前首个，与字段及前半段现行判断冲突；不是已标明过时的历史记录。采用C已给准确句替换，由新P确认和冻结。',
        'repair_authority':'C已提议且P字段已确认的最小修复；本A未产生或直接安装替换候选。',
        'history_exclusion':'field-diff.jsonl历史before/after不改；旧锚保留为后出用法证据。'})
save('C02-adjudicated-remedies.json',{'task_id':TASK,'residuals':residuals,'candidate_modified':False,'only_current_literary_repairs':3})

notes=[]
for i,x in enumerate(vals['notes_26']):
    old=next(y for y in olda['changed_notes_adjudications'] if y['item_id']==x['item_id'])
    current_groups=[g['group_id'] for g in c['group_reviews'] if 'item:'+x['item_id'] in g['checked_input_ids']]
    notes.append({'item_id':x['item_id'],'current_group_ids':current_groups,'current_exact_notes':x['current_exact_notes'],
        'current_notes_sha256_utf8':__import__('hashlib').sha256(x['current_exact_notes'].encode()).hexdigest().upper(),
        'disposition':'accepted','scope':'本条后继值与当前采用优先级的局部支持；PROJECT不接受。',
        'C_actual_value':ref(CJOB/'build/reviewed-values.json',f'/notes_26/{i}'),
        'effective_previous_A':ref(ROOT/(OLD+'.adjudication.json'),'/changed_notes_adjudications/'+str(olda['changed_notes_adjudications'].index(old))),
        'inherited_literary_reason':old['A_reason'],
        'A_current_application_reason':'完整有效旧文学裁定与当前实值一致；本轮当前组明确本条后继值优先，不把组内旧宽义并列采用；化灵草单组和乾风仅局部三字段修复按C04成立。旧整包返修处分不在此复活。'})

origins=[]
for i,row in enumerate(vals['origin_successor_rows_8']):
    old=next(y for y in olda['origin_successor_adjudications'] if y['claim_id']==row['claim_id'])
    origins.append({'claim_id':row['claim_id'],'item_id':row['item_id'],'current_exact_row':row,'row_sha256':objsha(row),
        'predecessor_claim_id':old['predecessor_claim_id'],
        'effective_previous_A':ref(ROOT/(OLD+'.adjudication.json'),'/origin_successor_adjudications/'+str(olda['origin_successor_adjudications'].index(old))),
        'C_actual_value':ref(CJOB/'build/reviewed-values.json',f'/origin_successor_rows_8/{i}'),
        'A_wording_disposition':'inherit-valid-bounded-Chinese-successor',
        'A_current_application_disposition':'accepted-bounded-current-application',
        'inherited_literary_reason':old['A_reason'],
        'A_current_reason':('1603P71完整定位引文和2026-10-11新读取日修复成立；旧006049整行及2026-08-28保留。' if row['claim_id']=='ZHOR-020262' else '实际局部后继值及其条目限定优先级成立；不迁旧整对象外源签名、不覆盖同组未改项。'),
        'status_rule':'当前仍proposed、空receipt；本次不升supported，不改变前身访问／审裁历史。'})

org_reasons={
 'NOM-003362':'247P38称名、250P27地域、250P34成员、259P6战场分层正确；notes残留当前首个250P27须最小改句，后出锚保留。',
 'NOM-003381':'655P19为杂役原字和吕家字面称名；跨卷复现及1472P28少数老怪知晓的向家分支披露均保留；残留当前首个1472P24须改句。',
 'NOM-003382':'655P22仅许吕刘姓氏线索，完整刘家称名首锚1472P26正确；1472P28向家分支及披露限度不提前。',
 'NOM-003386':'645P35孙雪山自报与647城池、650—651支系/本家用法成立；notes残留当前首个647P17须改句，不扩大为全体孙姓。',
 'NOM-003390':'196P80金纹木雕世袭宝物与866P59封仙奖励承诺不足证明公孙家同指或不同；866对象语境、196同形线索分层成立。',
 'NOM-003392':'朱雀名称背景与1391老朱雀连续自称支持本地圣族/一族表层；不迁004303或并一脉、四圣宗、神鸟。',
 'NOM-003393':'FB-C07玄武名称/并列背景与本地神通传承分层；圣皇、肉身及后裔关系不由词典或角色猜测确认。',
 'NOM-003394':'013/009支持名称构件；1633P21归白虎战将自述，1392P43老朱雀反事实和1633P44虎灵心绪分别保留；术显和心绪不证同指、血缘。',
 'NOM-003395':'FB-C04青龙名称/并列背景成立，不以苍龙替青龙、不外推族群属性；1404P29想必保留推測。'}

group_adjudications=[]
for i,g in enumerate(c['group_reviews']):
    inherited=g['review_basis_key']=='inherit-unchanged-effective-judgment'
    bad=g['disposition']=='rework-required'
    if inherited:
        reason='采用本条精确未变有效旧裁定的完整理由、声源、条件、实际用法、锚、歧义及限度；核对当前对象hash与checked范围，无局部新反证。此为继承，不冒称本A或本C新读全部原小说／外源材料。'
    else:
        parts=[]
        for member in g['checked_input_ids']:
            item=member.removeprefix('item:')
            if item in org_reasons:parts.append(org_reasons[item])
            else:
                n=next(n for n in notes if n['item_id']==item)
                parts.append(item+'：采用已读完整现行notes和既裁意义；'+n['inherited_literary_reason'])
        reason='；'.join(parts)+' 本轮当前应用及C全部相关意见依C01—C07处分；未涉及的组成员不扩审。'
    a={'group_id':g['group_id'],'record_sha256':g['record_sha256'],'checked_input_ids':g['checked_input_ids'],
       'subject_sha256':c['subject_sha256'],'disposition':'rework-required' if bad else 'accepted',
       'reason':reason,'adjudication_basis_key':'inherit-exact-unchanged-effective-judgment' if inherited else 'current-repair-application-examined',
       'counter_review_pointer':f'/group_reviews/{i}','locked_counter_review':ref(ROOT/(PREFIX+'.counter-review.json')),
       'C_opinion_disposition':'采用C本条意见；当前适用范围与限度依本A七项全文。',
       'C_reason_examined':g['reason'],'finding_ids':g['finding_ids'],'inheritance_basis':g.get('inheritance_basis'),
       'scope_limit':'accepted仅限所列checked成员的实际审理/继承范围，不是整组未查成员的新审或本次PROJECT接受。'}
    if not inherited:
        a['actual_current_group']=groups[g['group_id']]
        a['actual_change_pointer']=g.get('actual_change_pointer')
        if 'actual_change_file' in g:a['actual_change_file']=ref(CJOB/'build/group-differences.json',g['actual_change_pointer'])
    group_adjudications.append(a)

# Additional unchanged actual uses are inherited under their original identities,
# not silently copied as new literary production.
artifact=jsonl(CAN/'chinese-successors/artifact-use-attachments.jsonl')
supplements=jsonl(CAN/'chinese-successors/artifact-claim-support-supplements.jsonl')
assert artifact==[x['candidate_record'] for x in olda['artifact_use_adjudications']]
assert supplements==[x['candidate_record'] for x in olda['claim_support_supplement_adjudications']]
newnames={x['name_analysis_id']:x for x in table(CAN/'nomenclature/name-analysis.tsv')}
oldnames={x['name_analysis_id']:x for x in table(ROOT/read(ROOT/(OLD+'.producer.json'))['candidate_root']/'nomenclature/name-analysis.tsv')}
for x in olda['name_structure_adjudications']:
    key=x['name_analysis_id'];assert newnames[key]==oldnames[key] and newnames[key]['status']=='proposed' and not newnames[key]['review_receipt_id']
save('additional-unchanged-consistency.json',{'artifact_7_exact_old_A_values':True,'support_2_exact_old_A_values':True,'NAME_1297_1299_exact_EO_and_proposed_empty_receipt':True,'literary_judgment_not_determined_by_code':True})

inherited_values={}
for name,rows in [('artifact_use_adjudications',artifact),('claim_support_supplement_adjudications',supplements)]:
    inherited_values[name]=[{'current_exact_record':x,'A_disposition':'inherit-unchanged-valid-local-judgment','complete_effective_old_adjudication':ref(ROOT/(OLD+'.adjudication.json'),f'/{name}/{i}'),'inherited_reason':olda[name][i]['A_reason'],'limits':olda[name][i]['limits']} for i,x in enumerate(rows)]
inherited_values['name_structure_adjudications']=[{'current_exact_row':newnames[x['name_analysis_id']],'A_disposition':'inherit-unchanged-Chinese-structure-and-disclosure-limits','complete_effective_old_adjudication':ref(ROOT/(OLD+'.adjudication.json'),f'/name_structure_adjudications/{i}'),'status_rule':'proposed与空receipt保留；不把本次返修整包冒充reviewed。'} for i,x in enumerate(olda['name_structure_adjudications'])]
inherited_values['form_adjudications']=[{'current_exact_row':x,'A_disposition':'inherit-valid-bounded-form-relation','complete_effective_old_adjudication':ref(ROOT/(OLD+'.adjudication.json'),f'/form_adjudications/{i}'),'A_application_rule':'FORM-000241使用successor-04、DOS-008004使用successor-03；其他表层限度不变，均不扩大为全局自由替换。'} for i,x in enumerate(vals['form_rows_5'])]
inherited_values['dossier_adjudications']=[{'current_exact_record':x,'A_disposition':'accepted-bounded-current-application','reason':'DOS-008004/current payload已改用successor-03；其余适用载荷继承，空间层和整体以及FORM各守载体。'} for x in jsonl(CAN/'chinese-successors/dossier-successors.jsonl')]

output={
 'schema_version':2,'stage':'M2','scope_id':'PROJECT','task_id':TASK,
 'producer_task_id':c['producer_task_id'],'counter_reviewer_task_id':c['task_id'],
 'producer_output_sha256':sha(ROOT/(PREFIX+'.producer.json')),'review_output_sha256':sha(ROOT/(PREFIX+'.counter-review.json')),
 'input_sha256':sha(ROOT/(PREFIX+'.counter-review.json')),
 **{k:c[k] for k in ['subject_sha256','screening_sha256','source_critical_sha256','chinese_projection_sha256','input_census_sha256']},
 'created_at':created,'status':'rework-required','overall_disposition':'rework-required','stage_accepted':False,
 'adjudication_receipt_id':RECEIPT,'reserved_adjudication_receipt_id':RECEIPT,'review_of_receipt_id':'RCP-20261011-5005','receipt_written':False,
 'meaning_of_disposition':'本轮实际第三终裁已完成，三句现行首锚矛盾使本尝试关闭返修；其余六项及C02已正确部分局部支持，119条未变实值有限承接合法。不得把局部accepted等同PROJECT接受。',
 'identity_source':identities['A'],'identity_evidence':localref(JOB/'build/identity-evidence.json'),
 'candidate_root':c['candidate_root'],'reference_resolution':{'default':'repository-root','upstream_archived_P_relative_build_paths':PJOB.relative_to(ROOT).as_posix(),'upstream_archived_C_relative_build_paths':CJOB.relative_to(ROOT).as_posix(),'this-job':'this adjudicator job; preserve build attachments when archiving'},
 'locked_P_C':{role:ref(ROOT/(PREFIX+suffix)) for role,suffix in [('producer','.producer.json'),('producer_readable','.producer.md'),('counter_review','.counter-review.json'),('counter_review_readable','.counter-review.md')]},
 'locked_previous_P_C_A':c['locked_previous_P_C_A'],
 'locked_candidate_outputs':ref(PJOB/'build/output-locks.json'),
 'candidate_file_count':68,'candidate_tree_sha256_declared_by_P':'BA6BF9A2DB02CFA216334E9216BDF35DA1AB687DF48F60A3667930C9B0328522',
 'candidate_lock_check_scope':'68 files independently byte-checked against exact P output manifest; no separate assertion of recomputing the producer tree serialization.',
 'input_lock_manifest':localref(JOB/'build/input-locks.json'),'readable_adjudication':localref(mdpath),
 'finding_adjudications':[{'finding_id':f['finding_id'],'counter_review_opinion':f,'C_opinion_disposition':'采用；C01的后继链约束由本A明确，C02仅三句有限返修。','A_disposition':('rework-required' if f['finding_id']=='C02' else 'support-bounded-real-successor-governance' if f['finding_id']=='C01' else 'accepted-with-stated-limits'),'A_reason_full':sections[f['finding_id']]} for f in c['findings']],
 'C02_residual_adjudications':residuals,'governance_119_adjudication':localref(JOB/'build/governance-119-adjudication.json'),
 'changed_notes_adjudications':notes,'origin_successor_adjudications':origins,
 **inherited_values,
 'organization_current_applications':[{'current_exact_row':x,'A_reason':org_reasons[x['item_id']],'disposition':'rework-required' if x['item_id'] in {r['item_id'] for r in residuals} else 'accepted','scope_limit':'本条现行应用局部处分；原声源、披露与同指条件不变。'} for x in vals['org_current_rows_9']],
 'group_adjudications':group_adjudications,
 'actual_scope':{'current_inputs':3802,'current_groups':2156,'control_group_records':1566,'exact_unchanged_inherited_groups':1533,'current_application_groups_examined':33,'current_application_dispositions':{'accepted':30,'rework-required':3},'total_local_group_dispositions':{'accepted':1563,'rework-required':3},'complete_unique_source_paragraphs_directly_read':88,'C_source_paragraphs_inherited_and_rechecked_in_full':75,'additional_unique_source_paragraphs_read':13,'additional_window':'SU-001633-P0016—P0029; P0021 overlaps C75','source_paragraphs':localref(JOB/'build/source-paragraphs-read.json'),'current_notes_read':26,'current_proposed_origin_rows_read':8,'current_organization_rows_read':9,'governance_full_rows_read':119,'other_current_values':{'NAME':3,'FORM':5,'DOS':3,'artifact_local_uses':7,'local_claim_support_supplements':2},'external_pages_read':5,'external_checks':localref(JOB/'build/external-source-checks.json'),'negative_spot_checks':[{'scope':'X001','anchors':[f'SU-000676-P{i:04d}' for i in range(12,17)],'judgment':'普通家户语境：张家妇人说媒和王家大院不立修真组织。'}],'exclusion_inheritance':'X002/X003、原27项、茶境单项、B571两称号依原实际scope继承；1458未逐项范围不冒已审；无新逐组pass。','not_claimed':'未声称重新阅读1533组全部原小说窗口、全部旧外源或2156组全体成员；未恢复TP/N0/族史穷尽工作。','bounded_nonaddition_ids':['R004','R021','R036','R037','R042','R043','R044'],'bounded_nonaddition_disposition':'继承原有限处置及同指未决、声源条件，不把未决写成已证排除。'},
 'qa_evidence':{'targeted_consistency':localref(JOB/'build/targeted-consistency-checks.json'),'repair_consistency':localref(JOB/'build/repair-consistency.json'),'group_consistency':localref(JOB/'build/group-consistency.json'),'governance_consistency':localref(JOB/'build/governance-119-consistency.json'),'additional_unchanged_consistency':localref(JOB/'build/additional-unchanged-consistency.json'),'full_standard_QA_run':False,'final_standard_QA_required':True,'limit':'本A自检只验证交付与既读输入一致，不是另一个独立文学复核或正式接受；最终实际链及装配后的标准QA不得跳过。'},
 'prior_snapshot':{'source_prefix':'BFBA','status':'stale','restored':False},
 'attempt_closure':{'closed_receipts':['RCP-20261011-5004','RCP-20261011-5005',RECEIPT],'closed_subject_sha256':c['subject_sha256'],'disposition':'rework-required','old_2562A365_attempt_remains_closed':True,'new_attempt_requires_new_real_P_C_A':True,'only_literary_repairs':[x['item_id']+'.notes: '+x['supported_replacement_sentence'] for x in residuals],'retained_support':'C01、C03—C07及C02正确部分按本稿完整限度和原有效锁链继承。','governance_successor_rule':'119行真实后继责任依C01及逐行表；不套5004/5005作新接受链，不预填未来A。','future_P_receipt_id':None,'future_C_receipt_id':None,'future_A_receipt_id':None,'root_role':'核范围、版本和跨包接口；唯一正式writer；不得替本A作第四文学终裁。'},
 'formal_actions':{'candidate_modified':False,'reviewed_inputs_modified':False,'old_receipts_modified':False,'formal_tables_modified':False,'English_research_or_selection':False,'formal_acceptance':False,'future_adjudicator_prefilled':False},
}
outpath=JOB/(PREFIX+'.adjudication.json')
outpath.write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
save('receipt-candidate.json',{'state':'proposal-only-not-formal-registry','staged_output':localref(outpath),'row':{'receipt_id':RECEIPT,'task_id':TASK,'role':'adjudicator','stage':'M2','scope_id':'PROJECT','input_sha256':sha(ROOT/(PREFIX+'.counter-review.json')),'output_path':PREFIX+'.adjudication.json','output_sha256':sha(outpath),'review_of_receipt_id':'RCP-20261011-5005','context_policy':'full-context','status':'rework-required','created_at':created,'notes':'真实独立第三中文终裁；关闭5004→5005→5006本次尝试。仅三条现行首锚句返修；其余支持与119行后继责任限度见完整锁稿。不接受M2，不预填未来链。正式registry由主任务按原字节归档后写入。'}})
print(json.dumps({'output':str(outpath),'sha256':sha(outpath),'created_at':created,'groups':len(group_adjudications),'governance_rows':len(governance),'formal_acceptance':False},ensure_ascii=False))
