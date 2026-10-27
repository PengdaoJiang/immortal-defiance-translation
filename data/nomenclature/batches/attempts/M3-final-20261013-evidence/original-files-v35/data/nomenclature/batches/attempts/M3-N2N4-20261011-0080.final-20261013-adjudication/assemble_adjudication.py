"""Materialize this A's authored decisions; never infer a disposition from a C vote.
Run only before output-locks.json is frozen. All writes are within this job.
"""
from read_view import *
from review_tools import sha, PP
import datetime, collections

JOB = Path(__file__).resolve().parent
if (JOB/'output-locks.json').exists():
    raise SystemExit('Frozen A: refuse to rewrite')

def write(name, value):
    p=JOB/name
    assert p.parent == JOB
    p.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

event=json.loads((JOB/'stdout.jsonl').read_text('utf-8').splitlines()[0])
ME=event['thread_id']
assert ME=='01a13484-7f91-7643-9320-a4a51e09b05f'
assert len({ME,P['producer_task_id'],C['counter_reviewer_task_id']})==3
request=json.loads((JOB/'request.json').read_text('utf-8-sig'))
assert request['requested_model']=='gpt-6-astra' and request['requested_effort']=='xhigh'
assert '--ignore-user-config' in request['args'] and '--model' in request['args']
write('identity.json',{
 'task_id':ME,'identity_source':'this job stdout.jsonl first thread.started; not owner_task_id or inherited environment',
 'observed_event':event,'role':'independent final adjudicator for all 280 items of 0080','context_policy':'full-context',
 'producer_task_id':P['producer_task_id'],'counter_reviewer_task_id':C['counter_reviewer_task_id'],
 'reserved_receipt_only':'RCP-20261013-6009','registry_written':False,
 'observed_launch':{'model':request['requested_model'],'effort':request['requested_effort'],'args':request['args'],
 'boundary':'Observed explicit launch configuration; no claim of unavailable backend telemetry.'}})

# These five dispositions and the adoption of the remaining 275 are this A's
# literary decisions, recorded before materialization, not computed from C votes.
REWORK={
 'NOM-000951':{
  'reason':'采纳C0080-01。1126三弟子及三位入门者的连续动作支持现行M2同人判断；REND-002175.derivatives却仍继承g九条许芸different-person-form及空referent/英语。主名与owner正确不能消除实际排除。九处中文许芸保留，由原P明确当地英语表层及指称后继；本A不代选Xu Yun或Sun Yun，不宣称未来已通过。1219师徒关系终止仍是当地未来条件。',
  'repair':'仅为九个精确candidate/span给出当前M3 referent和英语选择，明确覆盖旧异人排除及相关FORM解释；REND派生规则应能准确指到该后继。保持中文许芸、孙芸主名Sun Yun和现行M2同人边界，不新造owner。'},
 'NOM-001847':{
  'reason':'采纳C0080-02。152-P52孟驼子称号早于186-P44云妃述孟庆凡；REND-004132的“后出”与源时序冲突。保同人及Meng Qingfan主名，分别承接早称号与后本名，不向云妃句补称号。当前owner的正确说明不能抵销当前REND错误。',
  'repair':'修当前REND-004132.ecological_review及确实继承错误的M3披露载体，明确称号先出／本名后述；保持186-P44原句本名表层。'},
 'NOM-002266':{
  'reason':'采纳C0080-03。722中唐言枫为中年男子，申公虎呼名并以燕雀／雕鹗自辩；当前REND-004171将发话女子及志向关系写错，影响讥讽和自辩的主体。保Tang Yanfeng和唐言云分人，原P准确恢复声源与发话方向。',
  'repair':'修REND-004171.ecological_review及承接该句的当前M3说明，删除发话女子／被其否定志向误述，保申公虎自辩及唐言枫回应。'},
 'NOM-003061':{
  'reason':'采纳C0080-04。1812一男两女已包含宋英，另女催促，宋英送果，其余一男一女离去；REND-004243“与两名女子同行”添出一人并模糊声源。保Song Ying和2417宋莹独立，仅修群体构成与催促者。',
  'repair':'修REND-004243.ecological_review及实际承接的当前M3说明，表达宋英为两女之一、催促者为另一女子；不扩人数、不合宋莹。'},
 'NOM-003272':{
  'reason':'采纳C0080-05。1136-P39初见单个人，P40后见四弟子，P50明华清宗大弟子；REND-004253把初见视点泛化成独行及无宗门，违背后续明文。保Shi Luoxing、交易条件与毒婆子分人；先见人后披露同门宗门的叙述顺序不能倒置。',
  'repair':'修REND-004253.ecological_review及实际承接的当前M3说明，限定P39视点而准确保后出四同门和华清宗；不把后见知识加入P39表层。'}
}
CORRECTED={
 'NOM-001091':'采纳Yu Fei及于非的本名、王林操控时点和记忆声源边界；与NOM-002415的于非为不同owner。C写“2415雨菲”为字形笔误，本A不采该字形，不把记忆来源改成全局别名。',
 'NOM-001860':'采纳Song Qing。宋青为云天内宗掌门，与外宗NOM-001861柳斐分人；职衔在当地外接，不吞本名。C将对比者写刘斐，本A以锁定P柳斐纠正该理由，不改C原稿。',
 'NOM-002187':'采纳Guo Xingyi，保郭邢佚原身体与石方意识之别。原字为邢佚，邢的Xing与佚的有界Yi/Die材料分开，不能套用行字读法。C“行的当前Xing”理由不采；当前P字形与主名无须因C笔误重选。',
 'NOM-002188':'采纳Shi Fang。石方在郭邢佚身体中自称石某，I/me随当地发话意识而非身体owner；C郭兴弈为笔误，以郭邢佚限定本A理由，不合并二人。',
 'NOM-002192':'采纳Lü Songyi，受命采果者与发令长老NOM-002044吕嵩分立；姓前、双字名连写，ü保留。C吕松的字形不采，不影响当前P吕松义／吕嵩的正确分人。'
}
CASE={
 224:'昵称与李慕婉的关系随当地；393-P45的I依李慕婉声源，不能依周茹身体或一般昵称规则改写。',
 226:'Li Muwan保本名，婉儿自称／亲称和魂体承载各有来源；Song Zhi接口不授予owner合并。',
 549:'本名Xu Yunshan与孙云山当地Sun Yunshan竞争写形并存；保原姓，不静默修中文。',
 554:'遵称谓BX/CB/A八局部优先；Huang Long the Perfected、Exalted Immortal、Sect Leader与裸名分槽，不受别包86通刷。',
 629:'Juan’er仅在626/627已披露的胡娟亲称与伴侣语境中承接；不提前补关系。',
 650:'Mei’er的眉儿保师长亲称与柳眉所指；隔音号不是新增语义后缀或作者个体音证。',
 771:'正文Yao Changdong、章题Yao Changkong分别承接长东／长空，不替中文裁字。',
 955:'Lü Zihao原人物、被借身份与王林实际声源分层，1132/1144不倒灌揭名；死亡消息和他人称呼保原宣称。',
 1032:'Jinbiaozi作为外号整体保文学路由，不能靠Jin字面拆出未经接受的姓氏结构。',
 1407:'Great Immortal Jin的来源支持仅为Great Immortal构件；Jin非因此成为金姓，保刘姓限制及夸敬声源。',
 1447:'Song Zhi与Li Muwan随魂体／当地所知分别路由，不因承载关系合owner，不倒灌后见知识。',
 1452:'全衔Great Heavenly Venerable Song Tian与Song Tian裸名、短称／后人各槽分开；专业来源仅支持称谓构件。',
 1534:'Yang Sen保本名；镖师文化背景可解释角色语境，不推断原字的词义译名，不并同名1554。',
 1632:'Li Guang可保M2弓射联想而不等同历史李广，不把可能呼应写成已证直接借用。',
 1845:'Qian Kun主名与钱锋处Qian Feng保竞争字形；不全局校成钱昆。',
 2415:'本项于非早期人物与1091于非分owner；相同拼音不产生复活、记忆或操控关系。',
 2417:'Song Ying对应宋莹，与3061宋英分人；3061群体误述的返修不波及本项有效选择。',
 2609:'陈研／陈妍当前中文关系保留，Chen Yan同拼写不等于校正原字，不并其他陈欢等人。',
 2645:'无相的佛教多义是背景，不使当前本名自动成为教义英译、信仰或功法标签。',
 2807:'高姓未披露的启明处用Qiming，后披露才按Gao Qiming，不回填早段姓氏。',
 3326:'五德的多种文化释义不替本名选择，不给人物直接加道德属性或古代体系身份。'
}
records=[]
CI={r['item_id']:r for r in C['item_reviews']}
for r in P['item_records']:
    n=r['item_id'];x=r['exact_current_projection'];c=CI[n]
    main=x['selection']['english_main']
    if n in REWORK:
        reason=REWORK[n]['reason'];action='采纳发现，返原P限定当前字段／用法；不重选主名'
    elif n in CORRECTED:
        reason=CORRECTED[n];action='采纳当前P选择；限定／纠正C理由字形'
    else:
        reason='本A审理后采纳的C逐项理由：'+c['reason'];action='采纳C本项有界理由及当前P选择'
    case=CASE.get(int(n[-6:]),'')
    if case:reason+=' 本A补充裁定：'+case
    a={
     'item_id':n,'item_subject_sha256':r['item_subject_sha256'],
     'disposition':'rework-required' if n in REWORK else 'accepted',
     'selected_rendering_id':r['selected_rendering_id'],
     'canonical_owner_id':x['item']['canonical_owner_id'],'zh_form':x['item']['zh_form'],
     'selected_english':main,'reason':reason,'counter_review_disposition':action,
     'counter_review_reason_as_locked':c['reason'],
     'reason_attribution':'C wording explicitly attributed where adopted; A independently decides after full effective-chain reading.',
     'scope':'Exact current main/alternatives, six tests, NAME structure, owner, N2/N3/N4, applicable complete use and source limits; general and exceptional reasoning in adjudication.md.',
     'inheritance':'Unchanged valid prior decisions retain actual P/C/A identities and exact conditions; no future-byte acceptance.',
     'repair_required':REWORK[n]['repair'] if n in REWORK else '',
     'current_P_record_pointer':'/item_records/'+str(len(records)),
     'C_record_pointer':'/item_reviews/'+str(list(CI).index(n)),
     'adjudicator_task_id':ME}
    records.append(a)
assert len(records)==280 and set(REWORK)<={r['item_id'] for r in records}
root={
 'schema_version':1,'dossier_type':'m3-n2-n4-naming-adjudication','stage':'M3','batch_id':P['batch_id'],
 'producer_receipt_id':'RCP-20261013-6007','review_receipt_id':'RCP-20261013-6008',
 'review_output_sha256':sha(CBASE/'counter-review.json'),'subject_sha256':P['subject_sha256'],
 'disposition':'rework-required','item_adjudications':records,
 'producer_output_sha256':sha(ROOT/PP),'input_manifest_sha256':P['input_manifest_sha256'],
 'producer_bundle_lock_sha256':'E6369DE3D98188B0930528425B01CB873B1B80F3E72A4F54CD3F19164F5E47C7',
 'review_bundle_lock_sha256':sha(CBASE/'output-locks.json'),
 'adjudicator_task_id':ME,'producer_task_id':P['producer_task_id'],'counter_reviewer_task_id':C['counter_reviewer_task_id'],
 'context_policy':'full-context','role':'adjudicator','status':'completed',
 'reserved_adjudication_receipt_only':'RCP-20261013-6009',
 'counts':dict(collections.Counter(r['disposition'] for r in records)),
 'attempt_closure':'Close exactly 8CE1/B954 with rework-required; not conditionally accepted; no successor bytes pre-signed.',
 'readable_reasoning':'adjudication.md','reading_scope':'reading-scope.md','findings_artifact':'findings-disposition.json',
 'receipt_boundary':'No formal receipt/registry/installation/M3 acceptance is written by this job.'}
write('adjudication.json',root)
with (JOB/'item-adjudications.tsv').open('w',encoding='utf-8',newline='') as f:
    keys=['item_id','item_subject_sha256','disposition','selected_rendering_id','zh_form','selected_english','canonical_owner_id','counter_review_disposition','reason','repair_required']
    w=csv.DictWriter(f,keys,delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader();w.writerows(records)

cf=json.loads((CBASE/'findings.json').read_text('utf-8-sig'))['findings']
findings=[]
for f in cf:
    n=f['item_id'];a={
     'finding_id':f['finding_id'],'item_id':n,'A_disposition':'sustain-rework-required',
     'A_reason':REWORK[n]['reason'],'minimum_new_P_scope':REWORK[n]['repair'],
     'main_rendering_retained':f['main_rendering_retained'],
     'exact_current_P_fields_as_C_located_and_A_verified':f['current_fields'],
     'source_anchors':f['source_anchors'],'protected_history':f['protected_history'],
     'current_P_sha256':sha(ROOT/PP),'C_findings_sha256':sha(CBASE/'findings.json'),
     'adjudicator_task_id':ME,'no_future_P_C_A_presign':True}
    if 'affected_exact_use_rows' in f:
        a['nine_historical_use_rows_as_locked']=f['affected_exact_use_rows']
        a['new_english_surface_selected_by_A']=False
        a['new_surface_status']='Required original-P literary choice; A leaves no preselected English.'
    findings.append(a)
write('findings-disposition.json',{'task_id':ME,'findings':findings,'C_reason_corrections':CORRECTED})

actual=asset('actual-use-current.jsonl')
effective=[x['current_projection']['payload'] for x in actual if 'effective_use_after' in x['current_projection']['payload']]
assert len(effective)==487
with (JOB/'use-adjudications.tsv').open('w',encoding='utf-8',newline='') as f:
    keys=['delta_id','family','item_ids','anchor','span_0_based','surface','english','role','route','note','disposition','inherited_A_task_id','inherited_A_sha256','A_reason']
    w=csv.DictWriter(f,keys,delimiter='\t',lineterminator='\n',extrasaction='ignore');w.writeheader()
    for p in effective:
        e=p['effective_use_after'];out=dict(e)
        out.update(item_ids=','.join(e['item_ids']),span_0_based=json.dumps(e['span_0_based']),
         disposition='inherit-unchanged-effective-use',inherited_A_task_id=p['A_task_id'],inherited_A_sha256=p['A_adjudication_sha256'],
         A_reason='本A保留此完整span的准确英语、角色、route、note和原A条件；嵌套短词不重复消费，详见adjudication.md。')
        w.writerow(out)

cl=json.loads((CBASE/'reading-ledger.json').read_text('utf-8-sig'))
anchors=sorted(set(cl['current_source_paragraphs']['fresh_targeted_anchors']+cl['current_source_paragraphs']['embedded_title_contexts_read']+['SU-000393-P0045','SU-001132-P0027','SU-001132-P0038','SU-001144-P0029']))
assert len(anchors)==108
write('reading-ledger.json',{
 'task_id':ME,'context_policy':'full-context','producer_sha256':sha(ROOT/PP),'C_sha256':sha(CBASE/'counter-review.json'),
 'current_items_read':{'count':280,'item_ids':[x['item_id'] for x in records],
 'fields':'Main and alternatives/six tests/NAME active structure/owner/N2/N3/N4/forms/aliases/effective conditions; exact repeated prose read once with unique fields retained.'},
 'effective_uses_read':{'count':487,'delta_ids':[p['delta_id'] for p in effective],
 'scope':'Entire effective English/span/role/route/note, AX opinions and n original equivalence; historic full-book provenance inherited.'},
 'coverage':{'count':553,'exact_relevant_field_matches':485,'individually_read_nonidentical_mappings':68,'nested_complete_span_mappings':66,'other_two':['D0424 complete threat successor','D0337 item order']},
 'local_overrides':{'count':551,'exact_subset_of_effective_uses':543,'distinct_residuals_read':8,'artifact':'override-residuals-A.json'},
 'current_operations':{'NAME':306,'AO_REND':1046,'AO_ENPR':2,'boundary':'Exact original-P after-values; not machine-created literary equivalence'},
 'title_interfaces':{'count':23,'Huang_local_priority':8,'complete_REND':1,'Song_short_or_descendant':14,
 'P':'01a115ea-4430-7811-9d81-0e1e74a8775f','C':'01a11607-50b7-7f92-8895-d5b36e00b858','A':'01a12964-d510-7a60-a127-19d25342cba5','inherited_A_sha256':'7BA062F77A19B9AF1892FC9B58EF44114F8A07A366E022F76A6AFA286811DAA6'},
 'n_AO_AX_A_chain':{'P':'01a114ba-c151-7ac2-8356-eb7efd2dc025','C':'01a11549-734e-78f2-b6d3-c4c7f6e86746','A':'01a0b8cd-4168-7bb2-a7fd-afa33b150d85','A_sha256':'F011570CA49C31B70A3C48F67B9738D6704ACCA7A8C534A963A7D90312BF0211','scope':'Complete current effective package chain read; unchanged adjudications inherited, not reopened.'},
 'current_source_paragraphs':{'path':'build/manifests/paragraphs.jsonl','sha256':'EBE43470FE1D43775AB76999A4E1C69BE93487AC96F20287F88C80C5C70C9204','count':108,'anchors':anchors},
 'additional_g_rows_read':findings[0]['nine_historical_use_rows_as_locked'],
 'shared':{'bounded_records_read':47,'additional_records_read':3,'boundary':'No new owner/use from shared/context/linked/cross-word/exclusion; Yunluo cross-word and Zhangzunhui uncertainty preserved.'},
 'external_sources':'No new visit. Existing actual access dates and source excerpts/applicability retained, orthographic and lexical support separated.',
 'not_claimed':'No whole-book reread; no entire exclusion-pool reread; no new TP/N0, M2, 18-package delivery or formal installation acceptance.',
 'remaining_required_literary_read_scope':[],
 'open_production_scope':'Five bounded current-P repairs; nine Xu Yun English surfaces await original P rather than A selecting them.'})
print(json.dumps({'written_items':len(records),'counts':root['counts'],'use_rows':len(effective),'source_paragraphs':len(anchors)},ensure_ascii=False))
