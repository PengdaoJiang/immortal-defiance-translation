"""Serialize this C's stated judgments and exact inherited pointers; no root writes."""
from datetime import datetime, timezone
import sys
from audit import *
sys.path.insert(0,str(ROOT/'scripts'))
import novel_pipeline as n

TASK='01a11436-4252-73e0-b918-187e69fc8ac5'
P_HASH='0B6C7FE4DFB8ABF63FC4791704AA97A6020D245E914058D5A48F162CC124CFAB'
FORMAL='data/nomenclature/discovery/m2-local-version-bind-20261007.counter-review.json'
with (JOB/'stdout.jsonl').open(encoding='utf-8') as f:
    identity=next(json.loads(line) for line in f if json.loads(line).get('type')=='thread.started')
assert identity['thread_id']==TASK
save('identity-evidence.json',{'event':identity,'source':'本job stdout.jsonl 首个thread.started；只读取，不改宿主日志。'})

current=read(OUT/'standard-candidate-validation.json')
summary=read(OUT/'standard-candidate-summary.json')
governance=read(OUT/'governance-projection-summary.json')
assert governance['subject_unchanged']
oldc=read(ROOT/'data/nomenclature/discovery/m2-external-project-20261004.counter-review.json')
olda=read(ROOT/'data/nomenclature/discovery/m2-external-project-20261004.adjudication.json')
groups={g['group_id']:g for g in current['external_screening']['groups']}
old_index={g['group_id']:i for i,g in enumerate(oldc['group_reviews'])}
a_index={g['group_id']:i for i,g in enumerate(olda['group_adjudications'])}
different={g['group_id']:g['changes'] for g in read(OUT/'group-record-differences.json')}

reasons={
 'inherited-unchanged':'支持有限版本继承。当前组的选中命题、来源、称名内容、成员、义界及原审裁限制没有文学差分；逐字段比对回到旧PROJECT已锁C/A。继续采用所指原判断的完整限度，其文学研究及外访责任仍属原任务。本次只判断该载荷在B571上的适用性，不冒称重研本组。',
 'inherited-file-locks':'支持有限版本继承。此组只刷新critical和paragraph manifest两类整文件锁；局部锚、成员、去向、命题与限制不变。M1三字正式链说明源变化的边界，因此两文件新锁不产生新的文化或排除结论；旧C/A理由按原定位继承。',
 'second-spirit-anchor':'支持F388-0203只将289P26两处段锁及成员projection重绑；selected ZHOR-007524、S33/SRC-M2-F388-040、原C/A完整义界不变。独立读到成功化神、失珠后修为降低的条件和日后第二元神；从化神中期引句符合B571。ZHOR-006643历史能力式义文不因此成为本次新采用判断，当前items/selected仍为另修魂体，不把黑珠等同第二元神或已完成的能力。',
 'form-black-title':'支持FORM-000552挂NOM-001836。136P32为自称我黑衣魔君，136P37直接写黑衣魔君上官墨，足证称号表层与既有人物共指；不另立人物，不从称号附会服色、宗教身份或典源。保该输入原无需追加外证的有界去向，不声称穷尽无源；不新增上官老魔。',
 'form-eight-title':'支持FORM-000201首锚145P47。该段第一人称我八极魔君为较早可见称号，151P6八极魔君端木极提供明确同位；保留后者，不将称号拆成人名或新对象。形式首见前移不使145段提前披露端木本名。保原无需追加外证的有界去向，不新加八极文化命题。'
}
reviews=[]
for prior in oldc['group_reviews']:
    gid=prior['group_id'];g=groups[gid]
    key='second-spirit-anchor' if gid=='M2-SCREEN-F388-0203' else ('inherited-file-locks' if gid in different else 'inherited-unchanged')
    reviews.append({'group_id':gid,'record_sha256':n.canonical_payload_sha256(g),'disposition':'pass','checked_input_ids':prior['checked_input_ids'],'review_basis_key':key,'reason':reasons[key],'inheritance_basis':{'chain_key':'old-project-20261004','counter_review_pointer':f'/group_reviews/{old_index[gid]}','adjudication_pointer':f'/group_adjudications/{a_index[gid]}','old_record_sha256':prior['record_sha256'],'adopted_scope':'完整原reason、current_adopted_limits、inheritance_basis与A明确处置；非本次重新访源或逐组文学重研。'},'actual_change_pointers':[x['pointer'] for x in different.get(gid,[])]})
for gid,key in [('M2-SCREEN-M329-0148','form-black-title'),('M2-SCREEN-M329-0149','form-eight-title')]:
    assert gid not in old_index
    g=groups[gid]
    reviews.append({'group_id':gid,'record_sha256':n.canonical_payload_sha256(g),'disposition':'pass','checked_input_ids':g['input_ids'],'review_basis_key':key,'reason':reasons[key],'actual_scope':'本次指定称号表层/首锚的独立局部实读；不是新增文化研究或排除池全面复审。'})
required={gid for gid,g in groups.items() if g['mode'] in ['reuse','new-research'] or g.get('identity_change')}|set(current['external_screening']['identity_review_group_ids'])
assert len(required)==1511 and required<={r['group_id'] for r in reviews} and len(reviews)==1514
assert len({r['group_id'] for r in reviews})==1514
for r in reviews:
    assert set(r['checked_input_ids'])<=set(groups[r['group_id']]['input_ids'])
    if r['group_id'] in required: assert set(r['checked_input_ids'])==set(groups[r['group_id']]['input_ids'])

local_ids={'SU-000136-P0032','SU-000136-P0037','SU-000145-P0046','SU-000145-P0047','SU-000151-P0006','SU-000289-P0026'}
local=[];first={}
for line in (ROOT/'build/manifests/paragraphs.jsonl').open(encoding='utf-8'):
    r=json.loads(line)
    if r['paragraph_id'] in local_ids:local.append(r)
    for name in ['八极魔君','黑衣魔君']:
        if name in r['zh_critical'] and name not in first:first[name]=r['paragraph_id']
assert first=={'黑衣魔君':'SU-000136-P0032','八极魔君':'SU-000145-P0047'}
save('local-reading-evidence.json',{'read_paragraphs':local,'mechanical_first_occurrences':first,'scope_note':'六段完整实读；首现定位为检索，不声称通读全书。'})

old_artifacts={role:{'path':f'data/nomenclature/discovery/m2-external-project-20261004.{role}.json','sha256':sha(ROOT/f'data/nomenclature/discovery/m2-external-project-20261004.{role}.json')} for role in ['producer','counter-review','adjudication']}
doc={
 'schema_version':2,'stage':'M2','scope_id':'PROJECT','task_id':TASK,
 'producer_task_id':'01a11408-846e-70b1-9e08-ac3888f8768a','producer_output_sha256':P_HASH,
 'subject_sha256':summary['subject_sha256'],'screening_sha256':summary['external_screening']['screening_sha256'],'chinese_projection_sha256':summary['chinese_projection_sha256'],
 'source_critical_sha256':summary['critical_sha256'],'status':'completed','overall_disposition':'pass',
 'meaning_of_pass':'支持锁P的有限中文版本绑定与列明106项治理接续，交第三真实A。不是accepted，不宣布M2接受，不默许其它身份或文学改变；最终表须在A后由根精确合并C治理差分并运行完整接受QA。',
 'review_of_receipt_id':'RCP-20261007-4001','counter_review_receipt_id':'RCP-20261007-4002','created_at':datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
 'candidate_root':str(CAND.relative_to(ROOT)).replace('\\','/'),
 'locked_input_basis':{'producer_json':{'path':'data/nomenclature/discovery/m2-local-version-bind-20261007.producer.json','sha256':P_HASH},'producer_md':{'path':'data/nomenclature/discovery/m2-local-version-bind-20261007.producer.md','sha256':'C0CAF4858BBA21005925CEBEBA593B34A2940E12104FAF6B18931C1580C5C9C9'},'producer_inputs':{'path':'data/nomenclature/discovery/m2-local-version-bind-20261007.inputs.json','sha256':'3A0331BDB5082DA93D6B8B43A0847583453C840D0744B81ABCDD944DB3D26128'},'producer_handoff':{'path':str((PJOB/'build/handoff-locks.json').relative_to(ROOT)).replace('\\','/'),'sha256':'CB3781E8EF8027F160A8330B35B48F69911D03A560CE237359ECA7E95F60328B'}},
 'inheritance_chains':{'old-project-20261004':{'receipt_ids':['RCP-20261004-0001','RCP-20261004-0002','RCP-20261004-0003'],'task_ids':['01a0b8cd-4168-7bb2-a7fd-afa33b150d85','01a105f1-b039-72b0-9eb6-d05cacd23d40','01a10619-79fc-7dc3-a7e5-6568554afc31'],'artifacts':old_artifacts,'historical_subject_sha256':'010B970CB10A7000070E92B26055D33D2997AEAF7A390B1A4AA5A866DABC0B00','current_applicability':'旧整包已有真实独立审裁及captured快照；本C核全部真实字段差分后继承未变判断，不改原责任。候选旧PROJECT三行只变status/notes为stale，不回写锁稿或接受当前新subject。'}},
 'actual_review_scope':{'input_dispositions':3765,'screening_groups':2118,'required_project_groups':1511,'group_reviews_count':1514,'inherited_old_checked_groups':1512,'new_direct_local_form_groups':2,'directly_read_current_novel_paragraph_ids':sorted(local_ids),'current_name106_content_equality_checks':106,'name106_original_literary_fields_inherited':848,'receipt_only_tp_claims':13,'file_reference_refresh_groups':443,'file_reference_refresh_count':886,'inherited_original_negative_spot_checks':27,'inherited_extra_tea_input':'item:NOM-001921','current_limited_checked_no_additional_input_ids':['item:NOM-001836','item:NOM-001840'],'historical_negative_unread_count_retained':1458,'external_urls_revisited':0,'new_external_cultural_claims':0,'scope_note':'1514 records为既有1512的当前版本适用性继承，加本次两称号输入；不是1514次新文学研究。其它443整文件锁逐字段核对不计为新增负向逐项实读。'},
 'shared_review_reasons':reasons,
 'global_binding_judgment':{
   'disposition':'pass','reason':'894处dispositions逐字段差分仅886整文件锁、3处289P26段锁/成员投影、source目标1、精确stale前件路径及锁2、TP目标1、证据数组追加1。443组两类锁集合相同，未改去向、成员、claim选择、意义、来源或条件。manifest仅source、screening path/hash及说明；items/dossiers/N0/sources逐字段不变，英语表仅核字节相同。',
   'exact_stale_predecessor':{'path':'data/editorial/history/m2-chinese-nomenclature-snapshot-135F8451A6D25AE9E1E4EED02CD1F2163C44EEF7C9AD6F447D093A1FB5FE1AE1.json','sha256':'135F8451A6D25AE9E1E4EED02CD1F2163C44EEF7C9AD6F447D093A1FB5FE1AE1'},
   'tp_migration':'from AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46不变；原四证及顺序/理由不变，to绑定B571。追加三批9件真实P/C/A、共同裁定及安装记录共11件，全部锁符；三字只在M1已接受边界内消费，不重签TP、182批或全书。'},
 'governance_continuation':{
   'claim13':'ZHOR-019252—019263及019266相对正式表只将evidence_receipt_id由RCP-20261004-0001接为RCP-20261007-4001；supported状态、文字、来源、限制及选择组完全相同，原PROJECT审裁保留。',
   'name106':'P候选来自旧pre-receipt表，故相对正式表106个review_receipt_id从RCP-20261004-0002回到各八月值。全部106行中文仍逐字段等于原锁C-after，旧PROJECT C/A覆盖及原身份/848栏不丢失。它们不能以旧八月ID冒作当前已审；本C交106行精确接到4002，明确仅担本次版本继承反审责任。',
   'delta_path':str((OUT/'name106-review-receipt-delta.json').relative_to(ROOT)).replace('\\','/'),'delta_sha256':sha(OUT/'name106-review-receipt-delta.json'),'subject_invariant_standard_check':governance},
 'producer_description_discrepancies':[
   {'severity':'non-substantive-baseline-description','finding':'step-02中origins before D4B3…及step-02c的13个before空值是旧pre-receipt候选基准，不是正式原表950897…；正式13个before均为RCP-20261004-0001。此C以真实正式表和锁候选作比较，未静默改P。'},
   {'severity':'governance-handoff-required','finding':'五份差分没有完整列出相对正式表的106个review_receipt_id回退；P正文仅称待C。这106项是实际存在的治理差分，不是中文文学改动，精确before/after见本C独立差分及旧原审裁定位。'},
   {'severity':'scope-clarification','finding':'P required_review_scope_note泛称全部required正向/身份组，依本次短任务解释为完整受影响投影及适用性继承，不是重研1512组或外访全部来源。'},
   {'severity':'qa-timing','finding':'P 119错误报告确在补13 P字段前。本C复跑锁定最终P得到107错误，含106姓名C缺口及1无accepted PROJECT A；不把P后文remaining 106当最终总错误数。'},
   {'severity':'historical-input-version','finding':'旧PROJECT输入清单18锁中16仍匹配；AGENTS.md和novel_pipeline.py已随现行路线更新。本次P锁定当前版本，两套历史声明不混称全符；旧文学表、P/C/A输出及captured subject吻合。'}
 ],
 'qa':{'standard_interface':'scripts.novel_pipeline.validate_nomenclature(..., _chinese_only=True) + m2_nomenclature_snapshot_subject_sha256','candidate_valid':False,'screening_valid':True,'screening_complete':True,'error_count':107,'errors_by_class':{'unknown_name_counter_review_receipt':106,'no_current_accepted_project_adjudication':1},'warning_count':24,'warnings_byte_equal_to_old_report':True,'formal_acceptance_qa_run':False,'m2_repair_dry_run':False,'note':'106治理差分另在本job副本用同一标准接口验证三锁不变。该次仍用锁P registry，不预填C/A求绿，不能当正式接受QA。'},
 'bounded_uncertainty':'沿旧27有限负向查漏及茶境单项的实际范围继承；1458历史未逐项反审仍未逐项反审。无外访、无全822源或427 TP重读，未证明所有排除项无上游。六段之外的全文判断只承接旧链；未重研三字、N0或1512组文化判断。没有新增英语候选或英译工作，M3阶段选择与批准不在本C范围。',
 'substantive_rework_required':[],
 'remaining_formal_steps':['第三个与P/C不同的真实任务读锁P/C并明确A；4003尚未发生。','根归档C工件并将106精确治理差分连同当前真实P/C/A装配；不得改其它身份或文学字段。','根唯一运行完整接受QA、正式归档/合并并写接受状态；此前M2仍未接受。'],
 'group_reviews':reviews,
 'evidence_base':str(JOB.relative_to(ROOT)).replace('\\','/'),
 'evidence_files':['counter-review.md','build/input-lock-verification.json','build/actual-table-differences.json','build/actual-json-differences.json','build/actual-receipt-differences.json','build/inheritance-verification.json','build/group-record-differences.json','build/local-reading-evidence.json','build/standard-candidate-validation.json','build/standard-candidate-summary.json','build/name106-review-receipt-delta.json','build/governance-projection-summary.json']
}
(JOB/FORMAL).parent.mkdir(parents=True,exist_ok=True)
(JOB/FORMAL).write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
save('review-structure-check.json',{'group_reviews':len(reviews),'required_covered':len(required),'all_group_record_hashes_from_standard_report':True,'old_1512_original_checked_input_sets_preserved':True,'additional_local_inputs':['item:NOM-001836','item:NOM-001840'],'no_A_created':True,'not_formal_acceptance_QA':True})
receipt={'receipt_id':'RCP-20261007-4002','task_id':TASK,'role':'counter-reviewer','stage':'M2','scope_id':'PROJECT','input_sha256':P_HASH,'output_path':FORMAL,'output_sha256':sha(JOB/FORMAL),'review_of_receipt_id':'RCP-20261007-4001','context_policy':'isolated-context','status':'completed','created_at':doc['created_at'],'notes':'有限B571中文版本绑定反审；继承旧PROJECT实际审裁，支持106项治理接续；非accepted，待第三真实A及根完整QA。'}
with (OUT/'c-receipt-candidate.tsv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(receipt),delimiter='\t',lineterminator='\n');w.writeheader();w.writerow(receipt)
print(json.dumps({'review_path':FORMAL,'sha256':receipt['output_sha256'],'receipt':receipt['receipt_id'],'groups':len(reviews),'status':'completed; not accepted'},ensure_ascii=False))
