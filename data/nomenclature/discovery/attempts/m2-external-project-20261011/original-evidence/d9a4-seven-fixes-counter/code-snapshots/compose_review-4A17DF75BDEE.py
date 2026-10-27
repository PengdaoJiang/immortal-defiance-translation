from inspect_review import *
from collections import Counter
from datetime import datetime, timezone
import re

TASK='01a12b00-7bbd-7ad0-87ed-79ed36ab96a9'
RECEIPT='RCP-20261011-5005'
STEM='m2-d9a4-seven-fixes-20261011.counter-review'
V=J/'build'; DEST=J/'data/nomenclature/discovery'; DEST.mkdir(parents=True,exist_ok=True)
STAMP=sys.argv[1] if len(sys.argv)>1 else datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
def save(p,v):
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def ref(p): return {'path':p.relative_to(R).as_posix(),'sha256':sha(p)}
def localref(p): return {'path':p.relative_to(J).as_posix(),'sha256':sha(p),'path_base':'this-job'}
G={x['group_id']:x for x in S['dispositions']}
OG={x['group_id']:x for x in js(O/'nomenclature/input-dispositions.json')['dispositions']}
ci={x['group_id']:(i,x) for i,x in enumerate(C['group_reviews'])}
ai={x['group_id']:(i,x) for i,x in enumerate(A['group_adjudications'])}
I={x['item_id']:x for x in tab(N/'nomenclature/items.tsv')}
OR={x['claim_id']:x for x in tab(N/'nomenclature/chinese-origins.tsv')}
diffs=js(V/'group-differences.json'); changed={x['group_id'] for x in diffs}
PJSON=D/'m2-d9a4-seven-fixes-20261011.producer.json'
PMD=PJSON.with_suffix('.md')
OLDP=D/'m2-d9a4-chinese-successor-20261011.producer.json'
OLDC=D/'m2-d9a4-chinese-successor-20261011.counter-review.json'
OLDA=D/'m2-d9a4-chinese-successor-20261011.adjudication.json'
assert sha(PJSON)=='2394EB29A5408C1571F95DD26812D300B9ABE217810B058A10EFE9F98ECFCB5F'
assert TASK==json.loads(read(J/'stdout.jsonl').splitlines()[0])['thread_id']
assert TASK not in [P['task_id'],C['task_id'],A['task_id']]

# These paragraphs and the exact full values were read by this C. Extraction is
# only an audit aid; judgments below are authored here, not inferred by checks.
orgids=['NOM-003362','NOM-003381','NOM-003382','NOM-003386','NOM-003390','NOM-003392','NOM-003393','NOM-003394','NOM-003395']
values={
 'task_id':TASK,'candidate':ref(B/'output-locks.json'),
 'meaning':'受审实值摘录；判断及本次实读/继承之分见控制稿，不以摘录或相等检查代替文学审理。',
 'changed_current_groups':[g for g in G.values() if g['group_id'] in changed],
 'notes_26':[{'item_id':x['item_id'],'current_exact_notes':I[x['item_id']]['notes'],'locked_A':x} for x in A['changed_notes_adjudications']],
 'org_current_rows_9':[I[k] for k in orgids],
 'origin_successor_rows_8':[OR[f'ZHOR-{i:06d}'] for i in range(20255,20263)],
 'origin_changed_rows_5':[OR[x['id']] for x in js(V/'table-differences.json')['chinese-origins.tsv']],
 'dossier_successors':jl(N/'chinese-successors/dossier-successors.jsonl'),
 'form_rows_5':[x for x in tab(N/'nomenclature/forms.tsv') if x['form_id'] in ['FORM-000241','FORM-000473','FORM-000474','FORM-000553','FORM-000554']],
}
save(V/'reviewed-values.json',values)

srcs={x['source_id']:x for x in tab(N/'research/sources.tsv')}
source_specs=[
 ('009','四星','https://dict.revised.moe.edu.tw/dictView.jsp?ID=143683&la=1&powerMode=0','义1转引四方、五行中的四者及相应兽名；只核辞书转引，不声称直读《论衡》。','与白虎条配合可理解1633P21战将自述的文化意象；不决定小说方位、族源或借用关系。'),
 ('011','朱雀','https://dict.revised.moe.edu.tw/dictView.jsp?ID=117934&la=0&powerMode=0','条目有南方星象、方位神及四灵称名义。','用于朱雀族的名称构件与并列背景；不将旧整对象004303签名迁到新组织。'),
 ('012','青龙','https://dict.revised.moe.edu.tw/dictView.jsp?ID=101997&la=0&powerMode=0','可核龙形、东方星象与列阵称形义。','仅青龙名形/并列背景；FB-C04不许用苍龙替青龙，不推出颜色、支系、战力或族史。'),
 ('013','白虎','https://dict.revised.moe.edu.tw/dictView.jsp?ID=13344&ver=4','第四版义2指西方七宿。','仅星象义；金的小说声源为1633P21白虎战将，009仅供对应背景。不移凶神等其它义。'),
 ('014','玄武','https://dict.revised.moe.edu.tw/dictView.jsp?ID=112159&la=0&powerMode=0','可核北方神、北方七宿及转引注中的龟蛇形。','FB-C07仅支持明示玄武名形/并列；不推出族祖、尸躯、帝尊或一般龟类同一。')]
source_checks=[]
for code,title,url,fact,limit in source_specs:
    sid='SRC-M2-L499A-'+code
    source_checks.append({'source_id':sid,'title':title,'original_registry_row':srcs[sid],
      'actual_url_opened':url,'accessed_at_by_this_C':'2026-10-11','method':'web.run open；本C实际读取所列中文辞书页面',
      'narrow_source_support_paraphrase':fact,'current_novel_application_and_limit':limit,
      'url_note':'青龙/玄武本次为同ID la=0页面；原la=1登记和2026-10-04访问记录保留。' if code in ['012','014'] else '原登记访问日期不由本次补核覆盖。'})
save(V/'external-source-checks.json',{'task_id':TASK,'checks':source_checks,'source_registry_modified':False,'new_cultural_origin_claim_created':False})

fail_specs=[('NOM-003362',3343,'SU-000250-P0027','SU-000247-P0038'),('NOM-003381',3362,'SU-001472-P0024','SU-000655-P0019'),('NOM-003386',3367,'SU-000647-P0017','SU-000645-P0035')]
residual=[]
for iid,line,old,new in fail_specs:
    before=f'当前首个字面称名锚为{old}。'; after=f'当前首个字面称名锚为{new}。'
    assert before in I[iid]['notes'] and I[iid]['context_anchor']==new
    residual.append({'item_id':iid,'table':'nomenclature/items.tsv','line_1based':line,'field':'notes',
      'current_full_value':I[iid]['notes'],'current_value_sha256_utf8':hashlib.sha256(I[iid]['notes'].encode()).hexdigest().upper(),
      'conflicting_current_sentence':before,'supported_replacement_sentence':after,
      'already_correct_context_anchor':new,'current_group_id':'M2-SCREEN-ORG-NEW-'+iid.split('-')[1],
      'scope':'仅供P决定并在新锁稿落实；本C未改候选。旧锚仍可作为后出用法，不删除历史证据。'})
carriers=[]
for x in js(B/'output-locks.json')['files']:
    p=N/x['path']
    if p.suffix not in ['.json','.jsonl','.tsv','.md']: continue
    for ln,line in enumerate(read(p).splitlines(),1):
        for rs in residual:
            if rs['conflicting_current_sentence'] in line:
                carriers.append({'path':x['path'],'line_1based':ln,'item_id':rs['item_id'],
                  'usage':'历史差分记录中的旧值/当时新值，保留锁稿历史；不单独视为现行权威' if p.name=='field-diff.jsonl' else '现行载体须随新P统一'})
save(V/'C02-residuals.json',{'task_id':TASK,'residuals':residual,'literal_carrier_hits':carriers,'no_candidate_write':True})

deps=js(V/'dependency-119-audit.json')
for x in deps:
    isorigin=x['table']=='chinese-origins.tsv'
    x['current_receipt_value']=x['row'][x['field']]
    x['supported_current_responsibility']={'producer_task_id':P['task_id'],'producer_receipt_id':'RCP-20261011-5004','counter_reviewer_task_id':TASK,'counter_review_receipt_id':RECEIPT}
    x['governance_successor_proposal']={'field':x['field'],'before':x['current_receipt_value'],
      'proposed_current_chain_value':'RCP-20261011-5004' if isorigin else RECEIPT,
      'application_state':'not-applied; conditional-on-real-adjudication-and-final-applicable-chain',
      'if_new_P_successor_is_required':'若A要求新P锁稿，使用实际承接该实值的后继P/C receipt；不得机械把本轮返修链冒充最终接受链。'}
    x['review_basis']='本C已逐行读原命题、来源/定位、证据、日期、状态、限度及旧治理值；确认当前实值未变，承接旧有效实质裁定。' if isorigin else '本C已逐行读完整中文姓名分析行、notes限度、旧receipt；106行与旧C已审治理后继范围相同，未新选字音/英文策略。'
    x['not_claimed']='不冒称本C新访所有旧外源、重读各项全套小说窗口或成为原研究作者；原P/C/A实质署名、证据、日期保留。'
save(V/'governance-119-continuation.json',{'schema_version':1,'task_id':TASK,'status':'C-supported-bounded-governance-successor-not-applied','rows':deps,
 'historical_chain':{'producer':ref(D/'m2-local-version-bind-20261007.producer.json'),'counter_review':ref(D/'m2-local-version-bind-20261007.counter-review.json'),'adjudication':ref(D/'m2-local-version-bind-20261007.adjudication.json'),
 'name106_delta':ref(R/'build/cli-construction/m2-local-version-bind-counter-20261007-m/job-01/build/name106-review-receipt-delta.json')},
 'limits':'旧4001—3整链保持stale；本附表只承接不变实值的当前版本责任，不恢复旧PROJECT，不撤销无关N1，不改status/内容/外访日期求绿。无未来A task/hash。'})

findings=[
 {'finding_id':'C01','disposition':'support-bounded-governance-continuation-awaiting-A-and-assembly','reason':'4001—3相对EO候选仅status转stale；原身份、输出、时间和原notes不变。13 supported origin、106 reviewed NAME逐行实值未变，仍连旧4001/4002，119依赖尚未实际接续。支持本C附表的纯治理后继：origin.evidence_receipt_id承接实际P的当前版本责任；NAME.review_receipt_id承接本C实际有限确认。此支持不是新外源研究或原文学重签，落实须依真实A及最终适用链。',
  'history_report':'P标准报告当时122错误＝119依赖＋1新PROJECT无A＋2 P canonical未归档路径错误。现已直接核两P归档字节，后两项历史路径问题不能作为内容缺陷；没有重跑全库或宣称当前全绿。',
  'evidence':localref(V/'governance-119-continuation.json')},
 {'finding_id':'C02','disposition':'rework-required','reason':'三条字段首锚正确，吕家杂役原字正确、cross-volume正确，后出用法保留；但三条items.notes后半段仍以【本P确认／D9A4】声称旧锚是“当前首个”。这不是标为过时的历史引文，与同一notes前半及字段相冲突，影响有效首锚解释。只返修所列三句及真正现行重复载体；后出锚继续保留。',
  'evidence':localref(V/'C02-residuals.json')},
 {'finding_id':'C03','disposition':'pass','reason':'公孙家当前items、筛查说明与限制均表达196P80和866P59同指未证，不由锚跨越断言已证不同。196P80传承金雕、866P59三大势力悬赏不足连成同一家族；现有分层登记可用，不扩族史。'},
 {'finding_id':'C04','disposition':'pass','reason':'26 notes与有效A精确原值一致，当前组按条目限定采用优先级；8 proposed claim以局部后继解释被采用，不扩大整组，status/空receipt保留待真实链。058独立组identity_change=true，原N07只移058及其首锚，另加迁出说明，其余10项原键值保持；药草前日消气与次日汤药促凝不混。乾风N02只落实A明确的解释、8补充锚、2附件，其余39项及去向不动；乾家/乾某与说话者承接足证中文姓界，不推出字音、取名史或父系谱。化灵草多附旧EU的JSON/MD锁属有效修复依据，无新语义；当前新P/C/A最终evidence装配仍待主任务真实链。'},
 {'finding_id':'C05','disposition':'pass','reason':'DOS-008004 notes及dossier-successors第3行payload精确采用successor-03，保component-of→NOM-001248和空间层/整体分层，撤去确定位于两界之间的过强拓扑。FORM-000241仍承接其适用successor-04，全forms表与EO候选相同；没有以FORM载荷替DOS。'},
 {'finding_id':'C06','disposition':'pass','reason':'ZHOR-020262第8897行定位1603P71，证据恢复完整当前段落引文，accessed_at=2026-10-11；旧ZHOR-006049字节字段不变，原2026-08-28日期保留。新日期仅为本轮新读取，未伪改旧证据日期。'},
 {'finding_id':'C07','disposition':'pass','reason':'已审四族当前应用并补读5份所涉中文辞书。朱雀仅名形背景；玄武守FB-C07，不能由神兽义证族祖/帝尊/尸躯；青龙守FB-C04，不用苍龙替本字。白虎013/009可作西方七宿/五行组背景，而1633P21的西方、七宿、金为白虎战将自述；1392P43老朱雀反事实、1633大术显化、P44虎灵心绪分别保留。对照来源支持、小说适用和翻译价值，这些实际有限用途足够，不强制四族各新claim；旧整对象签名与源流断言不得迁用。来源表没增加不是免审理由，本C已独立审当前应用。'}]

g_reasons={
 'M2-SCREEN-ORG-NEW-003362':('C02','247P38为称名，250/259为后出组织/地域用法；首字段正确，notes仍把250P27称当前首锚，需定点修复。'),
 'M2-SCREEN-ORG-NEW-003381':('C02','655P19原字杂役、P20—22承接吕家线索；1472/1474组织用法仍保，V07→V10故cross-volume有据。notes后段仍称1472P24当前首锚，需定点修复。'),
 'M2-SCREEN-ORG-NEW-003386':('C02','645P35孙雪山自称冉云星孙家族人支持前移；647/650/651只展支系且均V07。notes后段仍称647P17当前首锚，需定点修复。'),
 'M2-SCREEN-ORG-NEW-003382':('C02','655P22列许、吕、刘为姓氏线索，不是完整刘家字面称名；1472P26首锚可保。受限补充说明已落实，不由先出并列姓氏提前披露支族信息。'),
 'M2-SCREEN-ORG-NEW-003390':('C03',findings[2]['reason']),
 'M2-SCREEN-ORG-NEW-003392':('C07','朱雀来源011与本书明示名称相合，有名形辨识价值；不复制004303整对象结论，不由词形证后出族史。'),
 'M2-SCREEN-ORG-NEW-003393':('C07','玄武来源014限明示玄武名形/并列，FB-C07沿用；族祖、躯体和帝尊说法仍由各自小说声源约束，不能用传统神义补证。'),
 'M2-SCREEN-ORG-NEW-003394':('C07','013星象义与009四星转引用于构件背景；1633P21白虎战将自述西方/七宿/金，不升级为叙述者族史。1392P43反事实、1633显化及P44虎灵心绪分层，不证同指或血缘。'),
 'M2-SCREEN-ORG-NEW-003395':('C07','012/FB-C04足作青龙名称与并列背景；不借009苍龙代青龙，不从SU1404人物推想补确切存续史。'),
 'M2-SCREEN-NEG-FIRST-N02':('C04','只审NOM-000463局部承接；8补充锚中的乾家/乾某和说话者足证中文姓—名，A指定三字段精确落实；同组其它39项未逐项重审。'),
 'M2-SCREEN-LOCAL-HUALING-20261007':('C04','058前日化灵草消气及妨凝、次日汤药促凝、灵根泄漏分开；已独立单组并申报identity_change。17本地段落锁与最低义保持，原N07其它10项未另签新审。')}
failgroups={x['current_group_id'] for x in residual}
groups=[]
for old in C['group_reviews']:
    gid=old['group_id']
    if gid=='M2-SCREEN-NEG-FIRST-N07': continue
    g=G[gid]; cidx,_=ci[gid]; aidx,oa=ai[gid]
    inh={'producer':ref(OLDP),'counter_review':ref(OLDC),'adjudication':ref(OLDA),
      'counter_review_pointer':f'/group_reviews/{cidx}','adjudication_pointer':f'/group_adjudications/{aidx}',
      'old_group_record_sha256':digest(OG[gid]),'adopted_scope':'完整旧C/A理由、原声源、条件、锚、实际用法和限制及所承前序链；不恢复旧PROJECT接受。'}
    rec={'group_id':gid,'record_sha256':digest(g),'disposition':'rework-required' if gid in failgroups else 'pass',
      'checked_input_ids':old['checked_input_ids'],'subject_sha256':P['subject_sha256'],'inheritance_basis':inh}
    if gid in changed:
        fid,reason=g_reasons.get(gid,('C04','本C已读本组当前rationale/解释与所涉条目完整有效值。采用26条既裁局部中文后继及8 proposed claim的逐项限制；组内旧宽义不再与当前notes并列优先。仅承接下列checked成员，未扩审其它排除成员。'))
        rec.update(review_basis_key='current-repair-application-examined',finding_ids=[fid],reason=reason,
          actual_change_pointer='/'+str(next(i for i,x in enumerate(diffs) if x['group_id']==gid)),actual_change_file=localref(V/'group-differences.json'))
    else:
        assert oa['disposition']=='accepted' and g==OG[gid]
        rec.update(review_basis_key='inherit-unchanged-effective-judgment',reason='继承此确切未变组原有效C/A的完整局部裁定和限制；本次核版本和适用范围，无该组新增反证，不冒称重访来源或重读原全套窗口。',finding_ids=[])
    groups.append(rec)
gid='M2-SCREEN-LOCAL-HUALING-20261007'; cidx,oc=ci['M2-SCREEN-NEG-FIRST-N07'];aidx,oa=ai['M2-SCREEN-NEG-FIRST-N07']
groups.append({'group_id':gid,'record_sha256':digest(G[gid]),'disposition':'pass','checked_input_ids':['item:NOM-000058'],
 'subject_sha256':P['subject_sha256'],'review_basis_key':'current-single-member-semantic-repair-examined','finding_ids':['C04'],'reason':g_reasons[gid][1],
 'inheritance_basis':{'counter_review':ref(OLDC),'adjudication':ref(OLDA),'counter_review_pointer':f'/group_reviews/{cidx}','adjudication_pointer':f'/group_adjudications/{aidx}',
 'bounded_semantics_pointer':'/bounded_repair_evidence/C04_hualing','scope':'仅058既裁中文后继与本次单组落地；旧N07其余10成员没有本C新group pass。'}})

# Lock exact inputs. Whole-file byte verification is recorded separately from reading scope.
input_paths=[R/'AGENTS.md',R/'data/governance/schema.md',R/'data/nomenclature/schema.md',R/'scripts/novel_pipeline.py',
 PJSON,PMD,OLDP,OLDP.with_suffix('.md'),OLDC,OLDC.with_suffix('.md'),OLDA,OLDA.with_suffix('.md'),B/'input-locks.json',B/'output-locks.json',B/'handoff-locks.json',B/'standard-check.json',
 R/'build/manifests/paragraphs.jsonl',R/'build/manifests/source-units.jsonl',O/'nomenclature/input-dispositions.json',O/'task-receipts.tsv']
for stem in ['m2-local-version-bind-20261007.producer','m2-local-version-bind-20261007.counter-review','m2-local-version-bind-20261007.adjudication']:
    input_paths += [D/(stem+'.json'),D/(stem+'.md')]
input_paths += [R/'build/cli-construction/m2-local-version-bind-counter-20261007-m/job-01/build/name106-review-receipt-delta.json']
prior_candidate=R/js(D/'m2-local-version-bind-20261007.counter-review.json')['candidate_root']
input_paths += [prior_candidate/'nomenclature/chinese-origins.tsv',prior_candidate/'nomenclature/name-analysis.tsv']
input_paths += [N/x['path'] for x in js(B/'output-locks.json')['files']]
for f in ['items.tsv','chinese-origins.tsv','name-analysis.tsv','forms.tsv','dossiers.tsv']: input_paths.append(O/'nomenclature'/f)
for x in A['bounded_repair_evidence'].values():
    if isinstance(x,dict) and isinstance(x.get('source'),dict): input_paths.append(R/x['source']['path'])
for x in A['changed_notes_adjudications']:
    for key in ['effective_adjudication','producer_payload']:
        if isinstance(x.get(key),dict):input_paths.append(R/x[key]['path'])
for x in A['bounded_repair_evidence']['C04_qianfeng']['exact_three_field_changes']['evidence']['new'][-2:]: input_paths.append(R/x['path'])
unique={str(p.resolve()):p for p in input_paths}
missing=[str(p) for p in unique.values() if not p.exists()]; assert not missing,missing
save(V/'input-locks.json',{'schema_version':1,'task_id':TASK,'created_at':STAMP,'path_base':'repository-root',
 'scope_note':'字节锁不等于全文文学重读；新实审、承接、机械检查分别记于C控制稿。', 'files':[ref(p) for p in unique.values()]})

md=f'''真实独立中文反审C：{TASK}；预留receipt {RECEIPT}。本稿于{STAMP}完成，交另一真实A终裁；整体建议 **rework-required**。唯一新增的文学/现行说明返修是C02三条首锚句冲突。C01的119条当前治理依赖仍待真实裁定和最终装配，但不应以“现在还没有A”要求P伪造未来接受；其余修复在以下限度内支持。

受审P为{P['task_id']}／RCP-20261011-5004，JSON SHA256={sha(PJSON)}，MD SHA256={sha(PMD)}。受审subject={P['subject_sha256']}；screening={P['screening_sha256']}；68文件候选树按P锁为BA6BF9A2DB02CFA216334E9216BDF35DA1AB687DF48F60A3667930C9B0328522，逐文件独立核锁无漂移。当前M1为D9A4；旧M2快照BFBA仍stale，筛查valid/complete不等于M2接受。

**实际审理与继承。** 已读完整本P正文/JSON、旧EU七项处分和旧ES适用完整意见、有效局部后继实际值；读9项组织变化全部相关当前锚、化灵草17段、乾风8个补充锚及必要府壁/公孙家语境，共75个当前批判文本完整段落。读26条notes、8条proposed origin后继、5条FORM与3条DOS载荷、119条治理依赖的完整当前行。对未变有效裁定保留精确旧P/C/A链及原声源、条件、用法、歧义；没有把前序的160段实读、其它外访或1566组全部原始研究冒称本次重做。

当前有3802输入、2156组。控制JSON含1566条当前组记录：1533条继承未变有效局部裁定，33条本轮实际修复应用审理；其中三组返修，其余1563条为限域pass。1549个正面/identity必审组均有记录；另17个负向组只记实际checked成员。旧N07的058记录由新单项组承接，未对其余10成员编造新pass。N02只记乾风，不把其它39项签作新审。旧5001—3闭合返修链及4001—3整链stale均未恢复。

**C01——119条依赖的合法后继。** 相对EO候选，4001—3只有status转stale；原task、hash、时间及notes保留。13条supported origin和106条reviewed NAME内容、旧日期、证据与旧指针未变，故119项依赖问题确实仍在，不能把“保留旧史”说成已完成当前接续。本C已逐行读119行，并支持其未变实值及原有效裁定在当前版本的有限承接。精确行号、全行实值、字段、旧值、真实P/C责任与条件性新值见[119条承接表](../../../build/governance-119-continuation.json)。

13条为ZHOR-019252—019263及019266，`chinese-origins.tsv`第8877—8889行的`evidence_receipt_id`，当前均4001；106条为附表逐列的`name-analysis.tsv.review_receipt_id`，当前均4002。可以在真实A允许及最终适用链确定后，以实际P的当前版本承接receipt和实际C的有限反审receipt更新这两个治理字段。本次对应5004/{RECEIPT}，且只为现有实值的当前版本责任：不重签原文学作者，不改内容、来源、accessed_at、status或原历史receipt身份来求绿。若A要求新P，则需由真实后继链承接本C支持的精确实值，不能照抄本轮receipt当作已接受链。未填任何未来A task/hash。

此做法遵守当前v2 PROJECT装配契约（`novel_pipeline.py`的v2分支、origin/NAME receipt验证）：原治理receipt历史行身份/输出不得改署；当前表责任指针可由有实际责任的后继链接续。不能误用另一v1路径的限制逼迫119条不变结论重新研究或新造文学行。旧B571 P/C/A及其106条治理delta的精确锁在附表中；这里继承原研究而不复活旧PROJECT。

P在12:38:35Z的报告122错误由119依赖、1个新PROJECT缺A、2个当时P canonical尚未归档组成。两P文件现已核归档字节一致，不能再把那两项历史路径错误列为当前内容错误。本C没有循环跑全库求绿；最终标准QA仍待完整真实链及正式装配前检查。

**C02——三处首锚修复尚有同条现行句冲突。**

| 对象／items行 | 已正确的字段首锚 | notes后半仍称“当前首个”的旧锚 | 建议 |
|---|---|---|---|
| NOM-003362 四派联盟／3343 | SU-000247-P0038 | SU-000250-P0027 | 仅将该现行句换成247P38；250/259保留后出用法 |
| NOM-003381 吕家／3362 | SU-000655-P0019 | SU-001472-P0024 | 仅将该现行句换成655P19；1472/1474及分支限度保留 |
| NOM-003386 孙家／3367 | SU-000645-P0035 | SU-000647-P0017 | 仅将该现行句换成645P35；647/650/651支系用法保留 |

三处旧句都跟在“【本P确认／D9A4】”之后，不是显式保留的旧稿引用；与notes前半和context_anchor并列冲突。精确整值、局部替换建议与重复命中载体见[C02证据](../../../build/C02-residuals.json)。field-diff.jsonl中的旧值/当时新值属于历史差分，不作为现行权威反复返修。这里只交P新稿的定点任务，不改本冻结P或候选。

247P38直接称四派联盟，后出四成员/战场/地域用法应继续分层；不推成立时间，不并五派联盟。655P19确为“吕家百年的杂役”，P20—22进一步承接，不能引成“家奴”；吕家V07早锚与V10后出组织用法支持cross-volume。孙家645P35为孙雪山自报冉云星孙家族人；与647/650/651同属V07，volume可保。刘家在655P22仅并列“刘”姓，不是完整刘家称名，1472P26首锚可保；这次补充没有提前披露后出的向家支族关系。

**C03——公孙家同指未证：支持。** 已对196P80传承金雕和866P59三大势力悬赏用法核读。当前notes、筛查rationale/解释/limits以“同指未证”限制自动合并，没有把证据不足改写为“已证不同”。不据同姓补族史。

**C04——26 notes、8 proposed claim及两个局部筛查：支持。** 26条notes与EU所锁精确值相同；当前rationale把本次采用限定到各具体NOM，不把新解释扩为同组其它条目的后继。8条为ZHOR-020255—020262：鬼幻、吉、悼亡族、道器、傀儡、九曲三相、速神诀、府壁；只承接各自既裁局部限制，保留proposed与空receipt，不冒称它们现在已经supported。傀儡的本书局部用法不变成新辞书命题；吉等原引文不截成泛义。完整逐条值及有效A记录见[受审实值](../../../build/reviewed-values.json)。

化灵草058已进入`M2-SCREEN-LOCAL-HUALING-20261007`，`identity_change=true`申报实质改义，不表示改owner/kind/FORM。前日化灵草消气并妨凝，次日另服药汤促凝；灵根造成的灵气流失另记。17段证据及原局部A限度足够，不倒灌后揭动机。原N07仅移058及19P23首锚并加迁出说明，其余10项不变。新增附入EU正文/JSON是修复依据；最终真实新链的evidence与最终组锁需由正式出口统一，不能由C虚填未来A。

乾风N02的实际变化恰为A指定解释、8个补充锚（352P25/P26/P37、405P38、450P59、451P1/P8/P36）及2份附件。450P59的乾家、451P1说话者承接、P8叙述及405P38/451P36乾某合看足证乾为姓、风为单字名；不靠单个“某”或姓表。其它39成员原值及去向不动，不推出字音、寓意、出生名、赐改名或具体父系谱。

**C05——府壁DOS载荷：支持。** DOS-008004第8005行notes及dossier-successors第3行现在精确采用successor-03。FORM-000241自己的successor-04保持适用，不能再拿它替DOS。保component-of→NOM-001248和空间层/整体分层，仅收束“界内界外之中”的拓扑解读，不由这句话证明府壁必在两界之间或相对于封界阵的位置。

**C06——府壁证据与访问日：支持。** ZHOR-020262第8897行locator=SU-001603-P0071，证据为该段完整原文，accessed_at=2026-10-11；旧ZHOR-006049实值/证据/2026-08-28均不变。新旧记录各记真实日期。

**C07——四象背景当前实际应用：支持限域使用。** 来源表未变不能免除当前应用审查。本C实际补读如下中文页面（本次访问2026-10-11；来源表原2026-10-04日期不改），每条只作名称或明确意象的背景，不形成新组织起源命题：

| 中文来源 | 可用部分与当前用途 | 不采用的外推 |
|---|---|---|
| [四星／009](https://dict.revised.moe.edu.tw/dictView.jsp?ID=143683&la=1&powerMode=0) | 辞书转引的四方与木火金水对应，供白虎段组合背景 | 不声称直读《论衡》，不证小说直接借用/先源 |
| [朱雀／011](https://dict.revised.moe.edu.tw/dictView.jsp?ID=117934&la=0&powerMode=0) | 星象、方位神和四灵称名，说明本书名形 | 不移旧004303整对象签名，不证族史 |
| [青龙／012](https://dict.revised.moe.edu.tw/dictView.jsp?ID=101997&la=0&powerMode=0) | 青龙名形及并列背景 | FB-C04：不以苍龙代青龙，不推支系/战力/颜色 |
| [白虎第四版义2／013](https://dict.revised.moe.edu.tw/dictView.jsp?ID=13344&ver=4) | 西方七宿星象背景，必要时配009 | 不移凶神等旁义，不据辞书造小说兽体或族系 |
| [玄武／014](https://dict.revised.moe.edu.tw/dictView.jsp?ID=112159&la=0&powerMode=0) | 明示玄武名形/并列背景 | FB-C07：不证族祖、尸躯、帝尊或一般龟类同一 |

1633P21“西方／七宿／金”的小说声源明确是白虎战将本人；其后大术显化是另层用法。1392P43是老朱雀“早知道就传”的反事实内心盘算，P44虎灵先祖图景属于其心绪。三层互不代证，不自动证同族、血缘、术效或通史。保BEAST81及FB-C04/C07，不迁用004303、011312、011313、011332旧整对象结论。这些背景有助辨认名称构件及对应意象，且当前P明确收束在此，不要求四族各造一条新claim。

**排除项与未核盲点。** 本次有限点检X001普通家户：676P12—16中“张家妇人”说媒及王家大院为家庭场景，没有把该用法登记为修真组织的依据；维持本地排除。此前其它排除裁定按完整旧链及各自checked范围继承，本C没有重扫所有TP/N0或证明无上游来源，也未逐项重读N07其余10和N02其余39的全部窗口。三条同类首锚句残留只扩核三项当前重复载体；没有发现要求扩大为全书族史或穷尽外源检索的系统性意义问题。

**交付边界。** [控制JSON](./{STEM}.json)绑定本P output hash、当前subject和实际组对象；[输入锁](../../../build/input-locks.json)、[输出锁](../../../build/output-locks.json)及[交接锁](../../../build/handoff-locks.json)提供精确版本。只有主任务可正式写入。另一真实A须读本C完整意见及所涉P链，明确处分三句残留和119条治理承接；若需P后继，则仅对受影响的新值/新锁继续真实审裁。没有M2接受，没有改旧P/C/A、候选或正式表，没有选择英语。最终标准QA尚未运行；本C的必要一致性检查不替代最终独立审理或正式验收。
'''
(DEST/(STEM+'.md')).write_text(md,encoding='utf-8')
report={'schema_version':2,'stage':'M2','scope_id':'PROJECT','task_id':TASK,'producer_task_id':P['task_id'],
 'producer_output_sha256':sha(PJSON),'subject_sha256':P['subject_sha256'],'screening_sha256':P['screening_sha256'],
 'source_critical_sha256':P['source_critical_sha256'],'chinese_projection_sha256':P['chinese_projection_sha256'],'input_census_sha256':P['input_census_sha256'],
 'created_at':STAMP,'status':'completed','overall_disposition':'rework-required','stage_accepted':False,
 'meaning_of_disposition':'限域反审完成；C02三条现行首锚句返修。119条治理承接已实际审理并限域支持，尚未落实，不把缺未来A当作P必须伪造的错误。其它局部pass与继承不等于PROJECT接受。',
 'review_of_receipt_id':'RCP-20261011-5004','counter_review_receipt_id':RECEIPT,'receipt_written':False,
 'identity_source':{'path':(J/'stdout.jsonl').relative_to(R).as_posix(),'line':1,'event':'thread.started','thread_id':TASK},
 'candidate_root':N.relative_to(R).as_posix(),'locked_producer':ref(PJSON),'locked_producer_readable':ref(PMD),
 'locked_candidate_outputs':ref(B/'output-locks.json'),'locked_previous_P_C_A':{'producer':ref(OLDP),'counter_review':ref(OLDC),'adjudication':ref(OLDA)},
 'input_locks':localref(V/'input-locks.json'),'readable_counter_review':localref(DEST/(STEM+'.md')),
 'actual_review_scope':{'input_count':3802,'group_count':2156,'current_group_reviews':len(groups),
 'unchanged_effective_judgments_inherited':sum(x['review_basis_key']=='inherit-unchanged-effective-judgment' for x in groups),
 'current_changed_applications_reviewed':sum(x['review_basis_key']!='inherit-unchanged-effective-judgment' for x in groups),
 'group_dispositions':dict(Counter(x['disposition'] for x in groups)),'paragraphs_read_in_full':localref(V/'source-paragraphs-read.json'),
 'paragraph_count_read_in_full':75,'notes_read':26,'proposed_origin_successor_rows_read':8,'governance_rows_read':119,
 'negative_spot_check':'X001；SU-000676-P0012—P0016；普通家户，不扩大为组织/外源穷尽审查。',
 'not_newly_read':'不冒称重读所有前序小说窗口、外源页面、2156组、N07其余10成员及N02其余39成员；未变有效裁定以所列精确链继承。'},
 'findings':findings,'group_reviews':groups,
 'governance_continuation':localref(V/'governance-119-continuation.json'),'current_values_examined':localref(V/'reviewed-values.json'),
 'external_application_checks':localref(V/'external-source-checks.json'),'targeted_consistency_checks':localref(V/'targeted-consistency-checks.json'),
 'bounded_uncertainty':'保留小规模外源发现盲点；未增加穷尽负向复核。传承的声源、条件、当地用法与歧义继续约束。',
 'formal_actions':{'candidate_modified':False,'formal_files_modified':False,'future_adjudicator_prefilled':False,'old_chains_restored':False,'english_research_or_selection':False,'formal_acceptance':False},
 'required_next_step':'另一真实A审本冻结P/C和全部实质意见。三句残留有限返修；119治理值按实际适用链承接。需要新P时，继承本稿未变有效审理范围并对准确新锁独立检查，不把本稿自行升为接受。'}
save(DEST/(STEM+'.json'),report)
out({'drafts_written':[str(DEST/(STEM+'.md')),str(DEST/(STEM+'.json'))],'created_at':STAMP,'group_counts':report['actual_review_scope']['group_dispositions'],'carrier_hits':carriers})
