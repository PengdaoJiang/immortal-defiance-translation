"""Serialize C5011's stated review, exact inherited bindings and receipt candidate.

No literary judgment is inferred here. The readable C opinion is the authored
decision; this script assembles its evidence and deterministic control fields.
"""
from datetime import datetime, timezone
from verify_inputs import JOB, ROOT, FJ, FF, FI, FH, NEW, OLD, read, ref, sha, canonical, write, tree

def locked(p, pointer=None):
    result={**ref(p),'path_base':'repository-root'}
    if pointer is not None: result['pointer']=pointer
    return result

def local(p):
    return {'path':p.relative_to(JOB).as_posix(),'sha256':sha(p.read_bytes()),'path_base':'this-counter-review-job'}

def main():
    assert not (JOB/'build/output-locks.json').exists(), 'Frozen output must not be overwritten'
    stamp=read(JOB/'build/review-metadata.json')['created_at']
    check=read(JOB/'build/targeted-consistency.json')
    ident=check['identity_evidence'][0]
    task=ident['event']['thread_id']
    assert task=='01a12b74-b872-7c90-a568-93ff0a2a0b2d'
    p=read(ROOT/(NEW+'.producer.json'))
    a=read(ROOT/(OLD+'.adjudication.json'))
    upstream=locked(ROOT/(NEW+'.producer.json'))
    inherited=locked(ROOT/(OLD+'.adjudication.json'))
    gpath=FI/'build/governance-119-adjudication.json'
    govern=read(gpath)
    assert check['producer_input_lock_check']['mismatches']==[]
    assert p['task_id']!=task and a['task_id']!=task

    files=set()
    for x in read(FJ/'build/input-locks.json')['locked_inputs']: files.add(ROOT/x['path'])
    files.add(ROOT/'data/governance/schema.md')
    for suffix in ['.producer.json','.producer.md']: files.add(ROOT/(NEW+suffix))
    for suffix in ['.producer.json','.producer.md','.counter-review.json','.counter-review.md','.adjudication.json','.adjudication.md']:files.add(ROOT/(OLD+suffix))
    for name in ['input-locks.json','output-locks.json','preparation-check.json','standard-check.json','receipt-candidate.json','prepare_candidate.py','run_standard_check.py','write_dossier.py']:files.add(FJ/'build'/name)
    for name in ['governance-119-adjudication.json','inherited-effective-values.json']:files.add(FI/'build'/name)
    for job in [FJ,FF]:
        files.add(job/'build/output-locks.json')
        for x in read(job/'build/output-locks.json')['files']:files.add(job/'build/candidate-root'/x['path'])
    for job in [FH,FI]:files.add(job/'build/receipt-candidate.json')
    inplock={'schema_version':2,'stage':'M2','scope_id':'PROJECT','task_id':task,'created_at':stamp,
             'reviewed_producer_output_sha256':upstream['sha256'],
             'locked_inputs':[ref(x) for x in sorted(files,key=lambda x:x.as_posix())],
             'identity_evidence':check['identity_evidence'],
             'lock_scope':'Exact files used for review or targeted mechanical verification. Locking is not a claim of rereading every novel/source window. Host stdout is locked only by its first thread.started event.',
             'read_scope':'新P全部正文/JSON及实质附件；直接有效旧P/C/A及FI七项意见、119完整实值、继承实值附件；1566绑定逐条机械核验、重复声明原文去重阅读。旧有效原研究不重复外访或全量原文重审。'}
    write(JOB/'build/input-locks.json',inplock)

    rows=[]
    for i,x in enumerate(govern['rows']):
        origin=x['table']=='chinese-origins.tsv'
        rows.append({
            'id':x['id'],'table':x['table'],'line_1based':x['line_1based'],'field':x['field'],
            'current_exact_row':x['current_exact_row'],'current_row_sha256':x['current_row_sha256'],
            'changed_literary_fields':[], 'locked_FI_adjudication':locked(gpath,f'/rows/{i}'),
            'producer_assumption_of_responsibility':locked(ROOT/(NEW+'.producer.json'),'/governance_119'),
            'current_counter_reviewer_task_id':task,'current_counter_review_receipt_id':'RCP-20261011-5011',
            'C_disposition':'support-unchanged-value-and-bounded-current-responsibility',
            'C_reason':('本C已读取本行完整命题、来源、定位、证据、日期、status、notes及FI处分，并核FJ准确行位及全字段零差分。支持P5010在完成态后继中承接既裁外源背景及小说应用的当前证据责任，不改原研究署名或外访史。' if origin else '本C已读取本行完整中文结构、姓/名、构件、共鸣、关系、披露限制、status、notes及FI处分，并核FJ准确行位及全字段零差分。本C5011承担完成态后继中这些未变值的有限当前独立复核；原声源、条件、歧义和同形异主边界保持，不新选读音或英语。'),
            'proposed_pointer_change':{'field':x['field'],'before':x['current_exact_row'][x['field']],
                 'after':'RCP-20261011-5010' if origin else 'RCP-20261011-5011','applied':False,
                 'condition':'第三真实A审完整新P/C及全部勘误，实际链与标准dry-run、受控安装及最终QA成立；仅由根唯一正式出口落实。'},
            'immutable_history':'来源、日期、文学实值、status、原作者及锁定历史P/C/A、身份、创建时间、输出hash和审查边不改；不复用旧5007/5008作新subject责任指针。',
            'limitations':'有限当前版本承接；不宣称本C重访全部外源或重读本条全部小说窗口，不要求119份新研究。'})
    write(JOB/'build/governance-119-current-review.json',{'schema_version':2,'stage':'M2','scope_id':'PROJECT','task_id':task,'created_at':stamp,'subject_sha256':p['subject_sha256'],'rows':rows,'row_count':119,'literary_differences':0,'formal_pointer_changes_made':False})

    errata=[
      {'erratum_id':'FL-E01','json_pointer':'/readable_producer/path','incorrect_value':p['readable_producer']['path'],
       'correct_reference':locked(ROOT/(NEW+'.producer.md')),'disposition':'use-exact-correct-reference-without-editing-frozen-P','reason':'6BBE摘要唯一匹配新P正文；旧名路径不匹配该hash。'},
      {'erratum_id':'FL-E02','json_pointer':'/locked_predecessor_chain/producer/json/path','incorrect_value':p['locked_predecessor_chain']['producer']['json']['path'],
       'correct_reference':locked(ROOT/(OLD+'.producer.json')),'disposition':'use-exact-correct-reference-without-editing-frozen-P','reason':'6749摘要与P5007身份、旧subject及FH/FI锁链唯一匹配three-sentences旧P。'},
      {'erratum_id':'FL-E03','json_pointer':'/locked_predecessor_chain/producer/readable/sha256','also_at':'new P Markdown P5007 readable digest',
       'incorrect_value':p['locked_predecessor_chain']['producer']['readable']['sha256'],
       'correct_reference':locked(ROOT/(OLD+'.producer.md')),'disposition':'reject-miscopied-digest-use-actual-input-lock','reason':'实际旧MD与FJ输入锁、FH/FI绑定一致；正确摘要为9232D16DA5B1A2EB95DC58D98F75EE596DED425405C935738C6893F2FCB582C8。'},
      {'erratum_id':'FL-E04','json_pointer':'/inherited_valid_decisions/substantive_limits/2','incorrect_value':p['inherited_valid_decisions']['substantive_limits'][2],
       'correct_effective_meaning':'26条notes、8条proposed claim及局部采用优先级精确沿FI；化灵草NOM-000058仅单项组，乾风NOM-000463仅N02局部，不扩组。乾风为中文姓乾、名风，字音与得名未定，不是干燥之风。',
       'effective_FI_finding':{**inherited,'pointer':'/finding_adjudications/3'},
       'disposition':'reject-distorted-English-summary-inherit-only-Chinese-values','english_candidate_approved':False,
       'reason':'新P中文正文、FI实值和候选中文称名一致；不赋该英文概述选词、改义或取代FI的效力。'}]
    findings=[
      {'finding_id':'FL-C01','disposition':'pass','reason':'新subject另锁完成态成立；68文件中仅manifest中文完成标记及真实registry治理差分，66文件原字节相同。旧FI文学接受有效，superseded不复活或迁用其旧subject链。'},
      {'finding_id':'FL-C02','disposition':'pass-with-explicit-errata','reason':'采用FL-E01—04的准确引用和中文限义；冻结P不改。实际锁、身份、subject与完整FH/FI链唯一可辨，未改变候选意义或采用范围。交第三A明确处分，非自动接受。'},
      {'finding_id':'FL-C03','disposition':'support-bounded-current-responsibility-awaiting-third-A','reason':'119行完整值、准确行位及全行hash均与FI一致。P5010明确生产承接，本C5011明确有限当前独立复核。根待真实A及最终QA，仅接13origin→实际P5010、106NAME→实际C5011；历史实值不改。'},
      {'finding_id':'FL-C04','disposition':'inherit-exact-valid-bounded-support','reason':'FI七项实际意见及实质附件完整阅读；1566组逐条保原hash/checked范围/限制。1533+30+3全部为本轮精确继承，排除项无新增点检或伪签。'},
      {'finding_id':'FL-C05','disposition':'pass-with-evidence-reporting-limitation','reason':'承接锁定一次标准计算，不重跑缺链全QA。standard-check保存120总数和前12条原始诊断，不能将P的完整标准输出措辞解作120原始错误全存；119旧指针已独立核实，缺新subject链仍待真实第三A和最终验收。'}]
    group_reviews=[]
    for i,g in enumerate(a['group_adjudications']):
        group_reviews.append({'group_id':g['group_id'],'record_sha256':g['record_sha256'],'checked_input_ids':g['checked_input_ids'],
            'subject_sha256':p['subject_sha256'],'disposition':'pass','review_basis':'inherit-exact-FI-completion-state-successor',
            'inherited_basis':g['adjudication_basis_key'],
            'effective_FI_adjudication':{**inherited,'pointer':f'/group_adjudications/{i}'},
            'reason':'支持本条在新完成态subject中的精确继承；当前记录hash及checked集合与FI/FH一致，全部原声源、条件、歧义、锚、实际用法、采用优先级及盲点依所指完整FI对象保留。本C未重新研究原组，不对未查排除成员新增pass。',
            'finding_ids':['FL-C04'],'scope_limit':'仅原实际checked成员；1533旧有效、30限域支持、3已接受修复均不扩大原审范围。'})
    inherited_findings=[]
    for i,f in enumerate(a['finding_adjudications']):
        inherited_findings.append({'finding_id':f['finding_id'],'effective_FI_finding':{**inherited,'pointer':f'/finding_adjudications/{i}'},
            'C_disposition':'inherit-exact-valid-disposition-and-limits','current_application':'C01的当前责任改按FL-C03真实新P/C待A接续；其它不变。' if i==0 else '准确继承FI当前处分；所含FE返修记录保其历史层次，不复活旧拒绝或将旧值覆盖FI已修值。'})
    doc={
      'schema_version':2,'stage':'M2','scope_id':'PROJECT','task_id':task,'producer_task_id':p['task_id'],
      'counter_review_receipt_id':'RCP-20261011-5011','review_of_receipt_id':'RCP-20261011-5010',
      'producer_output_sha256':upstream['sha256'],'input_sha256':upstream['sha256'],
      **{k:p[k] for k in ['subject_sha256','screening_sha256','source_critical_sha256','chinese_projection_sha256','input_census_sha256']},
      'created_at':stamp,'status':'completed','overall_disposition':'pass','context_policy':'full-context',
      'meaning_of_disposition':'有限支持完成态后继，附明确引用/概述勘误及证据呈现限度；第三真实A须审本完整P/C并处分。本C不接受M2。',
      'stage_accepted':False,'formal_acceptance':False,'receipt_written':False,
      'identity_source':ident,'locked_producer':upstream,'locked_producer_readable':locked(ROOT/(NEW+'.producer.md')),
      'input_lock_manifest':local(JOB/'build/input-locks.json'),
      'readable_counter_review':local(JOB/(NEW+'.counter-review.md')),
      'candidate_root':p['candidate_root'],'candidate_output_locks':locked(FJ/'build/output-locks.json'),
      'locked_predecessor_chain':{suffix:locked(ROOT/(OLD+'.'+suffix)) for suffix in ['producer.json','producer.md','counter-review.json','counter-review.md','adjudication.json','adjudication.md']},
      'reference_resolution':{'default':'repository-root','this-counter-review-job':JOB.relative_to(ROOT).as_posix(),'FI_original_job':FI.relative_to(ROOT).as_posix(),'FH_original_job':FH.relative_to(ROOT).as_posix(),'FJ_original_job':FJ.relative_to(ROOT).as_posix(),'rule':'旧锁稿相对build路径按各原job解析；FL-E01—03仅公开消歧，不改旧字节。'},
      'errata':errata,'findings':findings,'inherited_finding_reviews':inherited_findings,
      'governance_119_current_review':local(JOB/'build/governance-119-current-review.json'),
      'inherited_effective_values':locked(FI/'build/inherited-effective-values.json'),
      'group_reviews':group_reviews,
      'actual_review_scope':{
        'new_P_complete_json_md_and_substantive_attachments_read':True,'direct_effective_old_P_C_A_contents_read':True,'FI_seven_substantive_findings_read':True,
        'governance_full_current_rows_read':119,'governance_literary_differences':0,
        'FI_substantive_value_sections_read':{'notes':26,'origin':8,'NAME':3,'FORM':5,'DOS':3,'artifact_uses':7,'local_supplements':2,'organization_applications':9,'accepted_current_repairs':3},
        'groups_bound':1566,'composition':{'prior_valid':1533,'FE_bounded_support':30,'FI_accepted_repairs':3},
        'inherited_positive_identity_groups':1549,'inherited_other_checked_groups':17,
        'newly_researched_groups':0,'new_external_visits':0,'new_negative_spot_checks':[],
        'new_independent_full_novel_window_reading':False,
        'repeated_control_statements':'按原文去重阅读；身份/hash/checked绑定逐条核验；不重读1533组全部原研究。',
        'negative_inheritance':'只继承FI实际checked范围；X001的676P12—16、X002/X003、原27项、茶境单项、B571两称号及原发现盲点不扩张，不为历史未逐项范围伪签。',
        'bounded_nonaddition_ids':['R004','R021','R036','R037','R042','R043','R044'],
        'bounded_nonaddition_disposition':'原有界未决、声源和条件保持，不等于已证排除。'},
      'qa_evidence':{'targeted_consistency':local(JOB/'build/targeted-consistency.json'),'P_standard_calculation':locked(FJ/'build/standard-check.json'),
        'subject_independently_recomputed':False,'full_standard_QA_run':False,'final_standard_QA_required':True,
        'standard_report_scope':'原报告保存总数120及前12条原始诊断；其余类别解释以锁定历史及119旧指针核验承接，不声称本C保存或逐条读了120原始错误。'},
      'precise_literary_rework_requests':[],'new_unresolved_findings':[],
      'remaining_governance_actions':['第三真实A审新P/C完整链，显式处分FL-C01—05及FL-E01—04；不预填A身份、输出或接受。','根按实际链及适用QA仅接13origin→5010、106NAME→5011，保历史实值、署名和访问史；另装配真实PROJECT快照。','完成标准dry-run、受控安装及最终QA后才可正式接受M2。'],
      'formal_actions':{'candidate_modified':False,'P_or_frozen_inputs_modified':False,'formal_tables_or_registry_modified':False,'future_A_prefilled':False,'new_English_research_or_selection':False,'formal_M2_acceptance':False}}
    outpath=JOB/(NEW+'.counter-review.json')
    write(outpath,doc)
    receipt={'schema_version':1,'formal_registry_written':False,'row':{
      'receipt_id':'RCP-20261011-5011','task_id':task,'role':'counter-reviewer','stage':'M2','scope_id':'PROJECT',
      'input_sha256':upstream['sha256'],'output_path':NEW+'.counter-review.json','output_sha256':sha(outpath.read_bytes()),
      'review_of_receipt_id':'RCP-20261011-5010','context_policy':'full-context','status':'completed','created_at':stamp,
      'notes':'实际独立中文C，完成态后继有限pass并附明确引用/概述勘误；119实值零差分和1566实际checked范围精确继承；待第三真实A及最终QA。'},'identity_source':ident}
    write(JOB/'build/receipt-candidate.json',receipt)
    # Delivery checks validate only the current C artifact, never fabricate A.
    assert len(doc['group_reviews'])==1566 and len(rows)==119
    assert len({g['group_id'] for g in group_reviews})==1566
    for g,ag in zip(group_reviews,a['group_adjudications'],strict=True):
        assert all(g[k]==ag[k] for k in ['group_id','record_sha256','checked_input_ids'])
        assert g['subject_sha256']==p['subject_sha256'] and g['disposition']=='pass'
    for row in rows:assert canonical(row['current_exact_row'])==row['current_row_sha256']
    for x in inplock['locked_inputs']:assert sha((ROOT/x['path']).read_bytes())==x['sha256']
    assert receipt['row']['input_sha256']==doc['producer_output_sha256']
    assert receipt['row']['output_sha256']==sha(outpath.read_bytes())
    write(JOB/'build/delivery-check.json',{'schema_version':2,'task_id':task,'created_at':stamp,'status':'passed-local-delivery-checks','scope':'输入锁、引用消歧、v2 C控制字段、1566逐组绑定、119完整实值及receipt链边；不是独立反审或M2最终QA。','group_records':1566,'governance_rows':119,'producer_output_sha256':upstream['sha256'],'counter_review_output_sha256':sha(outpath.read_bytes()),'formal_acceptance':False})
    ownfiles=[p for folder in ['build','data'] for p in (JOB/folder).rglob('*') if p.is_file()]
    outputs=[{'path':p.relative_to(JOB).as_posix(),'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size} for p in sorted(ownfiles,key=lambda x:x.relative_to(JOB).as_posix())]
    write(JOB/'build/output-locks.json',{'schema_version':2,'task_id':task,'stage':'M2','scope_id':'PROJECT','created_at':stamp,'frozen':True,'subject_sha256':doc['subject_sha256'],'files':outputs,'file_count':len(outputs),'payload_manifest_sha256':canonical(outputs),'hash_rule':'SHA256 of canonical JSON file list (UTF-8, sorted keys, compact separators); output-locks itself and host-owned files excluded.','formal_acceptance':False})
    print({'created_at':stamp,'input_files':len(files),'output_files':len(outputs),'review_sha256':sha(outpath.read_bytes()),'output_locks_sha256':sha((JOB/'build/output-locks.json').read_bytes())})

if __name__=='__main__': main()
