"""Serialize A5012's actual written decisions; never writes the candidate or registry."""
import csv, io, json, hashlib
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter

JOB=Path(__file__).resolve().parents[1]
ROOT=JOB.parents[3]
FL=ROOT/'build/cli-construction/m2-d9a4-completion-state-counter-20261011-fl/job-01'
FJ=ROOT/'build/cli-construction/m2-d9a4-completion-state-producer-20261011-fj/job-01'
FI=ROOT/'build/cli-construction/m2-d9a4-three-sentences-adjudicator-20261011-fi/job-01'
FF=ROOT/'build/cli-construction/m2-d9a4-three-sentences-producer-20261011-ff/job-01'
FH=ROOT/'build/cli-construction/m2-d9a4-three-sentences-counter-20261011-fh/job-01'
NEW='data/nomenclature/discovery/m2-d9a4-completion-state-20261011'
OLD='data/nomenclature/discovery/m2-d9a4-three-sentences-20261011'
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def canonical(v): return sha(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,v):
    assert p.resolve().is_relative_to(JOB)
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def ref(p,base=ROOT):
    return {'path':p.relative_to(base).as_posix(),'sha256':sha(p.read_bytes()),'bytes':p.stat().st_size,
            'path_base':'this-adjudicator-job' if base==JOB else 'repository-root'}
def pointer(p,s): return dict(ref(p),pointer=s)
def identity(job):
    b=(job/'stdout.jsonl').read_bytes().splitlines()[0]; e=json.loads(b)
    assert e['type']=='thread.started'
    return {'path':(job/'stdout.jsonl').relative_to(ROOT).as_posix(),'event':e,'first_event_sha256':sha(b),
            'hash_scope':'first event bytes excluding line terminator','host_owned_read_only':True}

FINDING_REASONS={
 'FL-C01':'采用。FJ/FF完整68文件与真实收据差分均已核；只有完成标记进入新中文投影，另有真实生命周期接续，66文件原字节相同。旧291E链superseded只结束旧subject活动链，FI未变文学接受继续有效；新3DCADE链须真实成立，manifest=true不独自构成正式接受。',
 'FL-C02':'采用附四项明确勘误的有限pass。正确字节锁、身份、subject及FH/FI完整有效链唯一确定两个P；FL-E01—03以本A确认的准确引用解析，FL-E04排除失真英文概述，仅承接FI中文实值。冻结P保持原字节，不产生新选义或英文候选。',
 'FL-C03':'接受有限当前责任接续。119行全部实值及C当前责任已读，FI与FJ全字段/行位/hash零差分；P5010明确生产承接，C5011在新P冻结后逐行独立复核充分。实际5010→5011→5012链及最终QA成立时，仅13origin接5010、106NAME接5011；所有来源、日期、status、notes及历史签名不改，不冒称新外访或全窗口重读。',
 'FL-C04':'采用FI七项全部适用处分及实值的精确继承。1566组与C逐条保持同ID/hash/checked集合；1533旧有效、30FE限域支持、3FI已接受修复本轮均为继承。完整声源、条件、歧义、披露、锚、实际用法及优先级照FI，不以整包接受扩大未查成员；负项点检和盲点不扩。',
 'FL-C05':'采用证据范围限制。标准报告与驱动实际保存120总数及前12原始诊断，拒绝把P的完整标准输出措辞解释为120条逐条原始输出均已存。119旧指针/stale状态及缺新subject接受链另已核，其解释有依据但不冒另108原诊断逐条核证；最终标准QA仍必需，本A未重跑缺链慢QA。'
}
ERRATA_REASONS={
 'FL-E01':'接受准确路径勘误；6BBE全文锁唯一对应completion-state生产正文，拒绝旧three-sentences错路径的定位效力。',
 'FL-E02':'接受准确路径勘误；6749锁、P5007身份、旧291E subject及FH/FI链确定three-sentences生产JSON，拒绝误指新P。',
 'FL-E03':'接受准确hash勘误；旧MD实际字节与FJ输入锁及FH/FI绑定一致，正确hash为9232D16DA5B1A2EB95DC58D98F75EE596DED425405C935738C6893F2FCB582C8。抄错hash无核验效力。',
 'FL-E04':'接受排除错误概述的意见。化灵草NOM-000058仅单项组，前日消气/妨凝不混次日药汤促凝及灵根泄漏；乾风NOM-000463姓乾名风，读音/得名未定，N02只承接8锚、2附件及指定解释，不扩另39成员。错误英文无释义或命名效力，M2不批准英文候选。'
}
INHERITED_REASONS=[
 '继承119未变实值和有限当前责任原则；新subject的当前指针只依FL-C03及本A逐行表接5010/5011，旧5007/5008的实际责任和历史记录不改。',
 '三条已接受当前修复继承：四派联盟247P38、吕家655P19、孙家645P35；保后出用途、四派成员限度、杂役原字、向家分支方向与后出少数知情、刘家1472P26及支系/本家区分。FE旧返修行仅为历史。',
 '公孙家196P80与866P59同指未证，不裁为相同或不同；金纹木雕不变成金雕新名，封仙奖励承诺不写已履行。',
 '26notes、8proposed claim、3NAME、5FORM、3DOS、7器物局部用法及2本地补充按确切实值、声源、条件、后出披露和条目限定优先级继承；旧宽义不与后继并列优先。化灵草单组、乾风局部不扩组；各项细限见完整FI对象和本A正文，proposed/空receipt不擅变。',
 'DOS-008004用successor-03，FORM-000241用successor-04；保component-of与边界层/整体分层，不扩具体拓扑、封界阵或阵营位置。',
 'ZHOR-020262保1603P71完整定位引文及2026-10-11新读取日期；旧006049整行及2026-08-28保留，不回写旧访问史。',
 '五份中文辞书只支名称构件及并列意象，URL/旧访问日/版本/转引层次均继承；不新增外访或声称直读古籍/最早出处/直接借用。四族局部同指、玄武身份未证、青龙想必/不换苍龙、白虎战将自述/老朱雀反事实/显化/虎灵心绪各层全保，不迁旧整对象签名。'
]

def main():
    assert not (JOB/'build/output-locks.json').exists(),'Already frozen; do not overwrite.'
    p=read(ROOT/(NEW+'.producer.json')); c=read(ROOT/(NEW+'.counter-review.json')); fi=read(ROOT/(OLD+'.adjudication.json'))
    ident=identity(JOB); task=ident['event']['thread_id']
    metadata_path=JOB/'build/adjudication-metadata.json'
    if metadata_path.exists():
        created=read(metadata_path)['created_at']
    else:
        existing=JOB/(NEW+'.adjudication.json')
        created=read(existing)['created_at'] if existing.exists() else datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        write(metadata_path,{'task_id':task,'created_at':created,'identity_source':ident})
    assert task=='01a12b81-4f48-73e3-a16a-86e01dd0056b'
    assert len({task,p['task_id'],c['task_id']})==3
    assert set(FINDING_REASONS)=={x['finding_id'] for x in c['findings']}
    assert set(ERRATA_REASONS)=={x['erratum_id'] for x in c['errata']}
    common={'schema_version':2,'stage':'M2','scope_id':'PROJECT','task_id':task,'created_at':created,'subject_sha256':p['subject_sha256']}
    # Lock all exact direct inputs and the checked input manifest closure. This is
    # mechanical scope, never a claim that all inherited novel windows were reread.
    paths={ROOT/x['path'] for x in read(FL/'build/input-locks.json')['locked_inputs']}
    paths.update(FL/x['path'] for x in read(FL/'build/output-locks.json')['files'])
    paths.update(ROOT/(NEW+s) for s in ['.producer.json','.producer.md','.counter-review.json','.counter-review.md'])
    paths.update(ROOT/(OLD+s) for s in ['.producer.json','.producer.md','.counter-review.json','.counter-review.md','.adjudication.json','.adjudication.md'])
    paths.update([ROOT/'AGENTS.md',ROOT/'data/governance/schema.md',ROOT/'scripts/novel_pipeline.py',
       FL/'build/input-locks.json',FL/'build/output-locks.json',FJ/'build/input-locks.json',FJ/'build/output-locks.json',
       FJ/'build/standard-check.json',FJ/'build/run_standard_check.py',FJ/'build/preparation-check.json',FJ/'build/receipt-candidate.json',
       FI/'build/inherited-effective-values.json',FI/'build/governance-119-adjudication.json',FI/'build/receipt-candidate.json',
       FH/'build/receipt-candidate.json',FH/'build/v2-required-coverage.json'])
    input_lock={**common,'locked_inputs':[ref(q) for q in sorted(paths,key=lambda q:q.relative_to(ROOT).as_posix())],
       'identity_evidence':[identity(q) for q in [JOB,FJ,FL,FF,FH,FI]],
       'lock_scope':'读稿及定点机械核验的文件锁；包含已核FL输入/输出闭包。锁定不等于重新全文阅读所有历史小说窗口。',
       'read_scope':'完整当前P/C正文与JSON、五意见四勘误、119完整行、FI七项处分和有效实值附件；重复控制原文去重读，1566绑定逐条核验；其余原研究精确继承。'}
    write(JOB/'build/input-locks.json',input_lock)
    locked_c=ref(ROOT/(NEW+'.counter-review.json')); locked_fi=ref(ROOT/(OLD+'.adjudication.json'))
    condition='仅由根在原字节归档并装配真实5010→5011→5012链后，于标准dry-run所用候选落实；经受控安装与最终标准QA成立方构成正式接受。除此字段不改。'
    rows=[]; changes=[]
    for i,x in enumerate(read(FL/'build/governance-119-current-review.json')['rows']):
        change=dict(x['proposed_pointer_change']); change['condition']=condition
        before=x['current_exact_row']; after=dict(before); after[x['field']]=change['after']
        assert before[x['field']]==change['before'] and canonical(before)==x['current_row_sha256']
        is_origin=x['table']=='chinese-origins.tsv'
        row={k:x[k] for k in ['id','table','line_1based','field','current_exact_row','current_row_sha256','changed_literary_fields']}
        row.update({'locked_current_C':pointer(FL/'build/governance-119-current-review.json',f'/rows/{i}'),
           'locked_FI':x['locked_FI_adjudication'],'P_assumption_of_responsibility':x['producer_assumption_of_responsibility'],
           'current_actual_P_C':{'producer_task_id':p['task_id'],'producer_receipt_id':'RCP-20261011-5010',
               'counter_reviewer_task_id':c['task_id'],'counter_review_receipt_id':'RCP-20261011-5011'},
           'C_disposition':x['C_disposition'],'C_reason':x['C_reason'],
           'A_disposition':'accepted-bounded-current-responsibility',
           'A_reason':('完整外源命题、定位、证据、来源、日期、status和notes均已读；实值与FI/FJ一致。P5010明确承接及C5011锁后复核充分。仅接当前P5010证据责任，不改旧外访和作者。' if is_origin else
               '完整中文结构、构件、关系、共鸣、披露、status和notes均已读；实值与FI/FJ一致。P5010承接和C5011锁后有限当前复核充分。仅接实际C5011，不改声源、歧义、条件或旧研究署名。'),
           'authorized_pointer_change':change,'expected_after_row_sha256':canonical(after),
           'immutable_history':x['immutable_history'],'not_claimed':x['limitations']})
        rows.append(row)
        changes.append({'table_path':'data/nomenclature/'+x['table'],'id':x['id'],'line_1based':x['line_1based'],
                        'field':x['field'],'before':change['before'],'after':change['after'],
                        'before_row_sha256':canonical(before),'after_row_sha256':canonical(after)})
    write(JOB/'build/governance-119-adjudication.json',{**common,'row_count':119,'rows':rows,'literary_differences':0,
          'formal_pointer_changes_made':False,'condition':condition})
    out=io.StringIO(newline=''); w=csv.DictWriter(out,fieldnames=list(changes[0]),delimiter='\t',lineterminator='\n'); w.writeheader(); w.writerows(changes)
    (JOB/'build/governance-pointer-changes.tsv').write_text(out.getvalue(),encoding='utf-8',newline='\n')
    groups=[]
    for i,x in enumerate(c['group_reviews']):
        groups.append({k:x[k] for k in ['group_id','record_sha256','checked_input_ids','subject_sha256']} | {
          'disposition':'accepted','adjudication_basis_key':'inherit-exact-FI-completion-state-successor',
          'inherited_basis':x['inherited_basis'],'counter_review_pointer':f'/group_reviews/{i}',
          'locked_counter_review':locked_c,'effective_FI_adjudication':x['effective_FI_adjudication'],
          'C_opinion_disposition':'采用；仅该条实际checked集合及完整继承限度。',
          'reason':'接受该确切未变值在完成态subject的继承；原声源、条件、歧义、锚、实际用法、采用优先级及盲点按所指完整FI对象继续有效。本A未重做原组研究，不为未查负项成员签认。',
          'finding_ids':['FL-C04'],'scope_limit':'严格同C实际checked成员；正式M2接受仍须实际链、规定治理装配及标准QA。'})
    findings=[{'finding_id':x['finding_id'],'C_record':x,'A_disposition':'accepted-with-stated-limits',
               'A_reason':FINDING_REASONS[x['finding_id']],'C_opinion_disposition':'采用全部明确限制。'} for x in c['findings']]
    errata=[{'erratum_id':x['erratum_id'],'C_record':x,'A_disposition':'accepted-explicit-erratum',
            'A_reason':ERRATA_REASONS[x['erratum_id']],'frozen_P_modified':False,'english_candidate_approved':False} for x in c['errata']]
    inherited=[{'finding_id':'FI-'+x['finding_id'],'effective_FI_finding':dict(locked_fi,pointer=f'/finding_adjudications/{i}'),
                'A_disposition':'inherit-exact-valid-disposition-and-limits','A_reason':INHERITED_REASONS[i]} for i,x in enumerate(fi['finding_adjudications'])]
    d={**common,'producer_task_id':p['task_id'],'counter_reviewer_task_id':c['task_id'],
       'producer_output_sha256':c['producer_output_sha256'],'review_output_sha256':locked_c['sha256'],
       'input_sha256':locked_c['sha256'],'screening_sha256':p['screening_sha256'],
       'source_critical_sha256':p['source_critical_sha256'],'chinese_projection_sha256':p['chinese_projection_sha256'],
       'input_census_sha256':p['input_census_sha256'],'status':'accepted','overall_disposition':'accepted','context_policy':'full-context',
       'adjudication_receipt_id':'RCP-20261011-5012','review_of_receipt_id':'RCP-20261011-5011','receipt_written':False,
       'literary_adjudication_complete':True,'stage_accepted':False,'formal_acceptance':False,
       'meaning_of_disposition':'本实际第三A最终接受完成态后继及明确勘误后的继承范围；根核版本/范围/跨包接口和正式装配。实际链与标准dry-run、受控安装及最终QA合取成立前不称M2正式接受。',
       'identity_source':ident,'identity_evidence':[identity(q) for q in [FJ,FL,JOB]],
       'candidate_root':p['candidate_root'],'locked_P_C':{s:ref(ROOT/(NEW+'.'+s)) for s in ['producer.json','producer.md','counter-review.json','counter-review.md']},
       'locked_FI_adjudication':locked_fi,'locked_FI_readable':ref(ROOT/(OLD+'.adjudication.md')),
       'locked_candidate_outputs':ref(FJ/'build/output-locks.json'),
       'reference_resolution':{'default':'repository-root','this-adjudicator-job':JOB.relative_to(ROOT).as_posix(),
          'FL_original_job':FL.relative_to(ROOT).as_posix(),'FJ_original_job':FJ.relative_to(ROOT).as_posix(),
          'FI_original_job':FI.relative_to(ROOT).as_posix(),'FH_original_job':FH.relative_to(ROOT).as_posix(),
          'FF_original_job':FF.relative_to(ROOT).as_posix(),
          'rule':'本稿build附件从FM原job解析；旧锁稿build附件从各原job解析；FL-E01—03按本明确勘误映射，不修改旧字节。'},
       'input_lock_manifest':ref(JOB/'build/input-locks.json',JOB),
       'readable_adjudication':ref(JOB/(NEW+'.adjudication.md'),JOB),
       'finding_adjudications':findings,'erratum_adjudications':errata,'inherited_finding_adjudications':inherited,
       'governance_119_adjudication':ref(JOB/'build/governance-119-adjudication.json',JOB),
       'governance_pointer_changes':ref(JOB/'build/governance-pointer-changes.tsv',JOB),
       'inherited_effective_values':ref(FI/'build/inherited-effective-values.json'),
       'inherited_accepted_three_repairs':dict(locked_fi,pointer='/repair_adjudications'),
       'group_adjudications':groups,
       'actual_scope':{'current_P_complete_json_md_read':True,'current_C_complete_effective_contents_and_all_substantive_opinions_read':True,
          'FI_seven_complete_applicable_findings_read':True,'governance_full_current_rows_read':119,'governance_literary_differences':0,
          'FI_effective_value_sections_read':{k:len(v['FE_records']) for k,v in read(FI/'build/inherited-effective-values.json')['sections'].items()},
          'accepted_current_repair_rows_and_group_values_read':3,'control_group_records':1566,
          'inherited_composition':{'prior_valid':1533,'FE_bounded_support':30,'FI_accepted_repairs':3},
          'positive_identity_groups_bound':1549,'other_actual_checked_groups':17,
          'repeated_control_statements':'按原文去重阅读；1566逐条核对C/FI及当前group hash/checked绑定；非全原研究重审。',
          'newly_researched_groups':0,'new_external_visits':0,'new_negative_spot_checks':[],
          'new_independent_full_novel_window_reading':False,
          'quoted_novel_evidence':'已读有效实值/裁定所含引文；未冒称新读全部原小说窗口或FI42段独立再核。',
          'negative_inheritance':c['actual_review_scope']['negative_inheritance'],
          'bounded_nonaddition_ids':c['actual_review_scope']['bounded_nonaddition_ids'],
          'bounded_nonaddition_disposition':'有界未决、声源、条件和发现盲点继续有效，不改为已证排除。'},
       'qa_evidence':{'targeted_consistency':ref(JOB/'build/targeted-consistency.json',JOB),
          'P_standard_calculation':ref(FJ/'build/standard-check.json'),'P_standard_driver':ref(FJ/'build/run_standard_check.py'),
          'full_standard_QA_run':False,'subject_independently_recomputed_by_A':False,'final_standard_QA_required':True,
          'standard_report_scope':{'total_reported_errors':120,'raw_diagnostics_saved':12,'all_120_raw_diagnostics_saved_or_read':False,
             'other_108_individually_reconstructed':False,'old_pointer_count_directly_verified':119,
             'missing_new_subject_accepted_chain_directly_verified':True,
             'interpretation':'119旧指针和缺新链是锁定历史与当前结构支持的解释，不冒声称全部120原诊断逐条已存已读或未来QA必绿。'},
          'screening_counts':'3802输入/2156组/1457外源需求均满足沿锁定同hash标准报告继承；不是本A新研究或无盲点证明。'},
       'mechanical_reference_clarifications':[
          {'id':'FM-M01','source':ref(FJ/'build/output-locks.json'),'pointer':'/changed_paths',
           'observed_value':['nomenclature/manifest.json'],'effective_complete_delta':['nomenclature/manifest.json','task-receipts.tsv'],
           'disposition':'不得将便利字段作完整差分；逐文件锁、整树核对、P正文/JSON及preparation-check支持两文件差分。无文学返修。'},
          {'id':'FM-M02','source':ref(ROOT/(NEW+'.producer.md')),'quoted_locator':'candidate-preparation-check',
           'actual_attachment':ref(FJ/'build/preparation-check.json'),
           'disposition':'以准确原job附件消歧该正文简称；不改冻结稿，不新增研究。'}],
       'lifecycle_adjudication':{'old_5007_5009':'superseded for completion-state subject succession only',
          'FI_literary_acceptance_revoked':False,'old_5001_5006':'closed-rework attempts preserved',
          'old_4001_4003':'stale preserved','FJ_registry_rows':3396,'new_5010_5011_5012_in_FJ_registry':False,
          'receipt_provenance_preserved':'原身份/创建时间/输入输出hash/审查边不动；5007—9仅status/notes生命周期变更。'},
       'governance_assembly':{'origin_13_only':'RCP-20261011-5010','NAME_106_only':'RCP-20261011-5011',
          'actual_A_receipt':'RCP-20261011-5012','actual_A_task_id':task,'condition':condition,
          'formal_writer':'主任务唯一正式出口','required_final_checks':['原字节归档及完整真实链','标准m2-repair-assemble --dry-run','受控安装','最终标准QA'],
          'completed_here':False,'snapshot':'按真实三收据与本subject装配receipt/dossier/capture字段，不复用旧subject接受链。'},
       'precise_literary_rework_requests':[],'new_unresolved_findings':[],
       'formal_actions':{'candidate_modified':False,'frozen_inputs_modified':False,'formal_tables_or_registry_modified':False,
          'project_code_modified':False,'formal_M2_acceptance':False,'English_research_or_selection':False,'english_candidate_approved':False,'M3_accepted':False}}
    write(JOB/(NEW+'.adjudication.json'),d)
    receipt={'receipt_id':'RCP-20261011-5012','task_id':task,'role':'adjudicator','stage':'M2','scope_id':'PROJECT',
       'input_sha256':locked_c['sha256'],'output_path':NEW+'.adjudication.json',
       'output_sha256':sha((JOB/(NEW+'.adjudication.json')).read_bytes()),'review_of_receipt_id':'RCP-20261011-5011',
       'context_policy':'full-context','status':'accepted','created_at':created,
       'notes':'实际第三中文终裁接受完成态后继；明确采用FL-C01—05和FL-E01—04，119指针仅接5010/5011、1566实际checked范围继承。正式M2接受仍须根真实链装配与标准QA。'}
    write(JOB/'build/receipt-candidate.json',{'schema_version':1,'formal_registry_written':False,'row':receipt,'identity_source':ident})
    print(json.dumps({'task_id':task,'created_at':created,'adjudication_sha256':receipt['output_sha256'],
         'input_count':len(paths),'groups':len(groups),'rows':len(rows),'frozen':False},ensure_ascii=False))

if __name__=='__main__': main()
