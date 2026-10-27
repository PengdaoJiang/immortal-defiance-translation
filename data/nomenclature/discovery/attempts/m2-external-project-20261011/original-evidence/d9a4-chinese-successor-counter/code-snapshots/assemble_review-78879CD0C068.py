"""Assemble only this C's draft artifacts from explicit C judgments; never a P writer."""
import collections, datetime, hashlib, json, pathlib, sys
sys.dont_write_bytecode = True
import audit_read as a
sys.path.insert(0, str(a.ROOT))
from scripts import novel_pipeline as np

TARGET = a.JOB/'data/nomenclature/discovery'
TARGET.mkdir(parents=True,exist_ok=True)
STEM = 'm2-d9a4-chinese-successor-20261011.counter-review'
C_ID = '01a12a68-23f4-7892-b453-9f4f4d255d46'
P_ID = '01a12a2f-6a30-7fd1-84e6-309c3f1cf4b5'
with (a.JOB/'stdout.jsonl').open(encoding='utf-8-sig') as f:
    event=json.loads(f.readline())
assert event['type']=='thread.started' and event['thread_id']==C_ID
now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def dump(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def ref(path):
    p=pathlib.Path(path)
    if not p.is_absolute():p=a.ROOT/p
    return {'path':p.relative_to(a.ROOT).as_posix(),'sha256':a.sha(p)}

content=json.loads((a.JOB/'review_content.json').read_text(encoding='utf-8'))
p_path='data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.json'
p=a.js(p_path)
s=a.js(a.CAND/'nomenclature/input-dispositions.json')
groups={g['group_id']:g for g in s['dispositions']}
old_c_path='data/nomenclature/discovery/m2-local-version-bind-20261007.counter-review.json'
old_a_path='data/nomenclature/discovery/m2-local-version-bind-20261007.adjudication.json'
old_p_path='data/nomenclature/discovery/m2-local-version-bind-20261007.producer.json'
oldc=a.js(old_c_path); olda=a.js(old_a_path); oldp=a.js(old_p_path)
oldai={r['group_id']:i for i,r in enumerate(olda['group_adjudications'])}
oldgroups={g['group_id']:g for g in a.js('build/cli-construction/m2-local-version-bind-producer-20261007-g/job-01/build/candidate-root/nomenclature/input-dispositions.json')['dispositions']}
diff=a.lines(a.CAND/'chinese-successors/field-diff.jsonl')
pm=a.para_map(); units={u['source_unit_id']:u for u in a.lines('build/manifests/source-units.jsonl')}
pm.update({u['paragraph_id']:u for u in a.lines('build/manifests/paratext.jsonl')})
for u in a.lines('build/manifests/volumes.jsonl'):
    units[u['volume_id']]=u
items={x['item_id']:x for x in a.rows(a.CAND/'nomenclature/items.tsv')}
forms={x['form_id']:x for x in a.rows(a.CAND/'nomenclature/forms.tsv')}
origins={x['claim_id']:x for x in a.rows(a.CAND/'nomenclature/chinese-origins.tsv')}
def group_for(item):return next(g for g in groups.values() if 'item:'+item in g['input_ids'])

# All existing local locks checked separately from literary reading.
oldanchors=[x for g in oldgroups.values() for x in g.get('local_anchors',[])]
bad=[]
for x in oldanchors:
    anchor=x['anchor']
    h=hashlib.sha256(units[anchor.split('#')[0]]['heading_critical'].encode('utf-8')).hexdigest().upper() if '#heading' in anchor else pm[anchor]['critical_sha256']
    if h!=x['sha256']:bad.append(anchor)
dump(a.JOB/'build/old-anchor-verification.json',{'total':len(oldanchors),'paragraphs':3433,'headings':315,'mismatches':bad,'meaning':'hash compatibility only; not 3748 newly reread passages'})
assert not bad

# Every old checked scope retains the actual old subset and complete locked chain pointers.
reviews={}
for i,r in enumerate(oldc['group_reviews']):
    gid=r['group_id']; g=groups[gid]
    reviews[gid]={
      'group_id':gid,'record_sha256':np.canonical_payload_sha256(g),'disposition':'pass',
      'checked_input_ids':r.get('checked_input_ids',g['input_ids']),
      'review_basis_key':'inherited-current-version-applicability',
      'reason':'未变文学判断沿B571有效PROJECT完整C/A及其所承原链继承；本C核当前组精确差分与D9A4锚兼容，未重研本组、未将原外访/原文学实读转署本次。原声源、条件、当地用法、所选来源和残余歧义全部继续约束。',
      'inheritance_basis':{'producer':ref(old_p_path),'counter_review':ref(old_c_path),'adjudication':ref(old_a_path),
        'counter_review_pointer':f'/group_reviews/{i}','adjudication_pointer':f'/group_adjudications/{oldai[gid]}',
        'old_record_sha256':r['record_sha256'],'adopted_fields':'entire old reason, bounds, checked scope, inheritance chain and explicit A disposition; no summary substitutes for the locked judgments'},
      'actual_change_pointers':a.js(a.JOB/'build/screening-group-deltas.json')[gid] if False else []}
# Store only pointers, never duplicate millions of historical characters.
deltas=json.loads((a.JOB/'build/screening-group-deltas.json').read_text(encoding='utf-8'))
for gid,r in reviews.items():r['actual_change_pointers']=[x['pointer'] for x in deltas[gid]]

note_reviews=[]
for d in diff[:26]:
    item=d['row_key'];g=group_for(item);gid=g['group_id'];n=str(int(item.split('-')[-1]))
    note_reviews.append({'item_id':item,'group_id':gid,'field':'notes','old_sha256_utf8':d['old_sha256_utf8'],
       'new_sha256_utf8':d['new_sha256_utf8'],'literary_successor_disposition':'support-inherited-adjudicated-content',
       'effective_screening_disposition':'rework-required','reason':content['note_reasons'][n],
       'producer_payload':d['producer_payload'],'effective_adjudication':d['adjudication'],'finding_ids':['C04']+(['C05','C06'] if n=='1980' else [])})
    if gid not in reviews:
        reviews[gid]={'group_id':gid,'record_sha256':np.canonical_payload_sha256(g),'disposition':'rework-required','checked_input_ids':[],
          'review_basis_key':'actual-changed-member-successor','reason':'只审本次实际变更成员的新旧字段与有效局部A，未审本大组其它排除成员。'}
    r=reviews[gid]
    r['disposition']='rework-required';r['finding_ids']=sorted(set(r.get('finding_ids',[])+['C04']))
    r.setdefault('changed_member_reviews',[]).append(note_reviews[-1])
    r['checked_input_ids']=sorted(set(r['checked_input_ids']+['item:'+item]))
    r['reason']+=' 当前含义后继已实读；支持其既裁受限文学值，但有效筛查中的优先级/范围/附件未落实，按C04返修。' if '当前含义后继已实读' not in r['reason'] else ''

org_reviews=[]
findings_for={3362:['C02'],3381:['C02'],3386:['C02'],3390:['C03'],3392:['C07'],3393:['C07'],3394:['C07'],3395:['C07']}
for d in p['chinese_production_decisions']:
    number=int(d['item_id'].split('-')[-1]);g=groups[d['group_id']]
    ids=findings_for.get(number,[])
    rr={'group_id':g['group_id'],'record_sha256':np.canonical_payload_sha256(g),
       'disposition':'rework-required' if ids else 'pass','checked_input_ids':g['input_ids'],
       'review_basis_key':'direct-complete-new-input-and-listed-uses','reason':content['organization_reasons'][str(number)],
       'item_id':d['item_id'],'canonical_zh':d['canonical_zh'],'kind_review':'organization supported with locked local/metonymic limits',
       'first_literal_anchor_under_review':d['first_literal_anchor'],'field_completeness':'all required fields present; three first-anchor corrections and related recurrence review required',
       'local_anchor_locks_read_in_full':d['local_anchor_locks'],'local_claim_id':d['local_claim_id'],
       'claim_review':'all listed paragraphs read; exact trimmed paragraph quotations and joined locators verified, not merely generic claim text',
       'external_warning_review':content['external_warning_decisions'].get(str(number),'not one of the fourteen warnings; bounded disposition examined in the reason'),
       'finding_ids':ids}
    reviews[g['group_id']]=rr;org_reviews.append(rr)

form_notes={
 'FORM-000241':'府壁之层/府壁局部同指可以保留，不据同一空间断确定界内外拓扑。该FORM载荷正确；不能冒充DOS8004后继。',
 'FORM-000473':'昆虚短式归昆虚星域835；昆虚之境909为域内九级修真国/大陆，不是835全形。',
 'FORM-000474':'召河短式归星域1206；七彩界1228在其中，不能按共享子串列全形。',
 'FORM-000553':'魂飞破散在1344P8为已死魂散且怨气残存，不等普通惊恐或所有痕迹永绝；other只保单锚实际表面关系，不修破字、不放开替换。',
 'FORM-000554':'1391P42/47及P50、1393连续自称支持朱雀圣族的局部朱雀一族表面；不迁用星象claim证明族群身份或祖史。'}
form_reviews=[]
for fid,reason in form_notes.items():
    row=forms[fid];g=group_for(row['item_id']);gid=g['group_id']
    fr={'form_id':fid,'item_id':row['item_id'],'row_sha256':np.canonical_payload_sha256(row),'disposition':'support-local-surface-with-limits','reason':reason}
    form_reviews.append(fr)
    if gid not in reviews:
        reviews[gid]={'group_id':gid,'record_sha256':np.canonical_payload_sha256(g),'disposition':'pass',
         'checked_input_ids':['item:'+row['item_id']],'review_basis_key':'local-form-successor','reason':'本次只审所列FORM实际后继及有效局部裁定。'}
    reviews[gid].setdefault('form_reviews',[]).append(fr)

claim_reviews=[]
for d in diff[33:41]:
    row=d['new_candidate_row'];cid=row['claim_id']
    claim_reviews.append({'claim_id':cid,'item_id':row['item_id'],'row_sha256':np.canonical_payload_sha256(row),
     'predecessor_claim_id':d['predecessor_claim_id'],'effective_adjudication':d['adjudication'],
     'literary_disposition':'support inherited bounded successor wording; current status remains proposed',
     'attachment_disposition':'rework-required' if cid=='ZHOR-020262' else 'pending governed current application per C04',
     'reason':('缺原锚/引文，见C06。' if cid=='ZHOR-020262' else '已读实际新行与其最终A限度；旧行及访问/签名历史不改，不冒当前接受。')+
       ('020256回解与原侧载完整15引文逐字相等；字面反斜线n只是可逆存储。' if cid=='ZHOR-020256' else '')+
       ('020259不增加辞书事实，只移除本书人形战力排他适用，旧016758的字词背景保窄限。' if cid=='ZHOR-020259' else '')})

standard=a.js(a.PJOB/'build/standard-check.json')
required={gid for gid,g in groups.items() if g['mode'] in ['reuse','new-research'] or g.get('identity_change')}
required.update(standard['screening']['identity_review_group_ids'])
assert not (required-set(reviews))
assert all(set(reviews[gid]['checked_input_ids'])==set(groups[gid]['input_ids']) for gid in required)
allinputs=[x for g in groups.values() for x in g['input_ids']]
assert len(allinputs)==len(set(allinputs))==3802
anchorids=sorted({x['anchor'] for d in p['chinese_production_decisions'] for x in d['local_anchor_locks']})
assert len(anchorids)==109
inherited_only=[r for r in reviews.values() if r['review_basis_key']=='inherited-current-version-applicability' and 'changed_member_reviews' not in r and 'form_reviews' not in r]
scope={
 'input_dispositions':3802,'screening_groups_under_review':2155,'old_inputs':3765,'old_groups':2118,
 'new_inputs_fully_reviewed':37,'new_unique_listed_paragraphs_read':109,'new_listed_paragraph_ids':anchorids,
 'old_C_A_records_linkage_checked':1514,'required_groups_by_current_declared_and_structural_rule':len(required),
 'current_group_review_records':len(reviews),'inherited_only_records':len(inherited_only),
 'changed_notes':26,'changed_note_groups':len({r['group_id'] for r in note_reviews}),
 'new_NAME':3,'form_fields_or_new_rows_reviewed':5,'new_form_rows':2,'proposed_origin_successors':8,'new_local_claims':37,
 'new_upstream_warnings_individually_reviewed':14,'new_warning_bounded_closure_supported':10,'new_warning_closure_rework':4,
 'new_exclusion_spot_checks':[
  {'scope':'X001','anchors':['SU-000676-P0012','SU-000676-P0013','SU-000676-P0014','SU-000676-P0015','SU-000676-P0016'],'judgment':'张家妇人说媒及王家院落为普通家户，不立组织。'},
  {'scope':'X002','anchors':['SU-001638-P0042','SU-001638-P0043','SU-001638-P0044','SU-001638-P0045','SU-001638-P0046'],'judgment':'狼族修士收族人但无专名，不并奉天狼族。'},
  {'scope':'X003','anchors':['SU-001455-P0011','SU-001455-P0012','SU-001455-P0013','SU-001455-P0014'],'judgment':'天门三道/星门为术法显化，非宗门组织。'}],
 'inherited_negative_scope':'旧27项有限查漏、茶境单项及B571两称号输入按其原审裁继承；旧1458未逐项反审范围仍未逐项反审，本C未设置新配额。',
 'history_reading_limit':'完整阅读当前P正文/JSON、直接有效B571 PROJECT P/C/A及其全部实质共用理由；未变嵌套20261004各组文学研究明确沿该已接受锁链继承，不宣称重新逐项实读其大体量嵌入资料或1457原始来源。具体变更按本报告全部逐项复核。',
 'English_scope':'未开展英文研究或选词，英语表仅锁散列；个别既有混合裁定中出现的英文载体不属于本C评判或接受范围。',
 'machine_vs_literary':'34输入/68输出及6交接引用散列均相符；3748旧锚相容、37引文逐段精确仅是机械事实。EM复现不替本C文学判断。'}
qa=json.loads((a.JOB/'build/mechanical-summary.json').read_text(encoding='utf-8'))
qa['required_group_coverage_missing']=sorted(required-set(reviews))
qa['current_review_dispositions']=dict(collections.Counter(r['disposition'] for r in reviews.values()))
qa['standard_validation_origin']='read locked P standard-check; not rerun formal assembly, not claim C ran validate_nomenclature'
qa['declared_rule_limit']='Current required-group calculation uses locked standard structural list; C04 exposes semantic changes not declared by P.'
dump(a.JOB/'build/review-coverage.json',{'scope':scope,'required_group_ids':sorted(required),'qa':qa})
dump(a.JOB/'build/chinese-field-reviews.json',{'notes':note_reviews,'forms':form_reviews,'origin_successors':claim_reviews,'name_structures':p['name_structure_decisions'],
 'name_review':'三项实值与有效中文A及披露界限相容；均proposed/空新receipt，不代签。',
 'seven_artifact_uses':'全部继承已裁当地表面/声源：373P54→1929，404P4/405P23/622P16→477，1164P48金笔→1663；772P35与780P73→2290只作两独立声源，不证明同一物或拼空间。',
 'two_claim_supports':'005863补279/283/311—314功能证据，006700旧803题名只作位置，生机/口诀据872/1107；日期分层，不新造FORM或外部命题。'})
web={
 'accessed_at':'2026-10-11','reviewer_task_id':C_ID,'actual_external_pages_opened':3,
 'purpose':'counter-review source spot check for C07; no new P claim and no transfer of identity or historical ontology',
 'pages':[
  {'source_id':'SRC-M2-L499A-013','url':'https://dict.revised.moe.edu.tw/dictView.jsp?ID=13344&ver=4','title':'教育部重編國語辭典第四版：白虎','verified_paraphrase':'第二义将白虎用于西方七宿整体。这里只用星象义，不用其他义。'},
  {'source_id':'SRC-M2-L499A-009','url':'https://dict.revised.moe.edu.tw/dictView.jsp?ID=143683&la=1&powerMode=0','title':'教育部重編國語辭典：四星','verified_paraphrase':'第一义列四兽星宿，并以转引论衡说明方位与木火金水关系；这是辞书转引，并非本C直读古籍。'},
  {'source_id':'SRC-M2-L499A-011','url':'https://dict.revised.moe.edu.tw/dictView.jsp?ID=117934&la=0&powerMode=0','title':'教育部重編國語辭典：朱雀','verified_paraphrase':'词条列南方星宿及方位神、祥瑞动物等称名层；不据此认小说祖族与这些对象同一。'}],
 'inherited_source_access':'组织DD原有限10页面查核及既有五行/道等访问日期沿原锁记录，非本C新访问；不作无来源穷尽证明。'}
dump(a.JOB/'build/external-source-checks.json',web)

out={
 'schema_version':2,'stage':'M2','scope_id':'PROJECT','task_id':C_ID,'producer_task_id':P_ID,
 'producer_output_sha256':a.sha(a.ROOT/p_path),'subject_sha256':p['subject_sha256'],'screening_sha256':p['screening_sha256'],
 'chinese_projection_sha256':p['chinese_projection_sha256'],'source_critical_sha256':p['source_critical_sha256'],
 'status':'completed','overall_disposition':'rework-required','created_at':now,
 'meaning_of_disposition':'Independent C recommendation only; completed review is not accepted. Pass records preserve stated inherited/local findings, not a current PROJECT acceptance.',
 'review_of_receipt_id':'RCP-20261011-5001','counter_review_receipt_id':'RCP-20261011-5002',
 'receipt_state':'reserved IDs referenced for interface only; no receipt written, no A signature',
 'identity_source':{'path':'stdout.jsonl','event':event,'whole_host_log_not_locked_or_modified':True},
 'candidate_root':p['candidate_root'],'locked_producer':ref(p_path),'locked_producer_readable':ref('data/nomenclature/discovery/m2-d9a4-chinese-successor-20261011.producer.md'),
 'locked_P_handoff':ref(a.PJOB/'build/handoff-locks.json'),
 'prior_snapshot':ref('data/editorial/history/m2-chinese-nomenclature-snapshot-BFBA13B4CB45886F0826C70F2175E8B247F8B7D82703F7534088AEC3DE3A6DEC.json'),
 'actual_review_scope':scope,'findings':content['findings'],
 'inherited_project_chain':{'producer':ref(old_p_path),'counter_review':ref(old_c_path),'adjudication':ref(old_a_path),
   'task_ids':[oldp['task_id'],oldc['task_id'],olda['task_id']],
   'disposition':'historically valid literary judgments inherited within exact unchanged bounds; current receipt lifecycle requires C01, not deletion or literary reacceptance'},
 'new_external_warning_reviews':[{'item_id':f'NOM-{int(n):06d}','decision':reason} for n,reason in content['external_warning_decisions'].items()],
 'new_name_review':{'disposition':'support-three-locked-Chinese-structures-and-disclosure-limits; keep proposed/no current receipt','records':p['name_structure_decisions']},
 'new_form_review':form_reviews,'origin_successor_review':claim_reviews,
 'bounded_uncertainty':'No exhaustive negative review, original-source proof or whole-book biography. First-literal string scan supplemented full reading only for concrete earlier hits; substring hits do not establish identity. Current candidate still unaccepted.',
 'qa':qa,'group_reviews':sorted(reviews.values(),key=lambda r:r['group_id']),
 'supporting_artifacts':['build/chinese-field-reviews.json','build/external-source-checks.json','build/review-coverage.json','build/lock-verification.json','build/mechanical-summary.json','build/old-project-lifecycle-audit.json','build/organization-mechanical-checks.json','build/inherited-group-linkage.json','build/screening-group-deltas.json','build/old-anchor-verification.json'],
 'required_next_step':'Third distinct A must read exact complete P/C and explicitly dispose of all findings. If rework required, a new locked P and chain are needed; C does not edit frozen P. No installation or M2/M3 acceptance in this delivery.'}
dump(TARGET/(STEM+'.json'),out)

md=[
 '# D9A4 中文 M2 PROJECT 独立反审',
 f'2026-10-11；C `{C_ID}`，真实身份取本job首个thread.started。受审P `{P_ID}`；预留C收据5002仅接口引用，未写收据；不担任A。',
 '**建议：rework-required。** 当前37项的独立组织义、绝大多数最低用法以及既裁中文后继可在各自限制下继承，但这份具体候选尚不能接受。以下七项意见必须由第三适格A逐项处置。',
 f'受审P JSON `{out["producer_output_sha256"]}`；subject `{p["subject_sha256"]}`；筛查 `{p["screening_sha256"]}`。P handoff `{out["locked_P_handoff"]["sha256"]}`。M1为已安装D9A4；当前M2前件是BFBA stale，旧D82仅属历史。',
 '## 审读与继承范围',
 '完整读冻结P的可读稿、JSON、37决策及其109个不同所列原文段落；审canonical/kind/首字面锚/必要字段、全部所列用法和37新本书claim。直接比对26notes、3旧FORM注释、FORM553/554、三NAME与八ZHOR后继的实际值及其有效最终中文A；7器物用法和2支撑补挂沿其实际限制继承。必要前见线索另回生成原文，不从底本外抄字。',
 '旧3765输入/2118组的有效B571 PROJECT P/C/A完整直接链及全部共用实质意见已读；1514个既审记录的hash、checked_input_ids、C/A对应逐项核合。未变的嵌套20261004文学审裁沿该锁链继承，未把其大体量原研究重做或重新逐一署名。1457个reuse都由明确继承或本次变化审查覆盖；P末尾independently cover all1457不解释为重研所有旧组。',
 f'当前账为3802输入/2155组，其中1457 reuse、678 no-additional-external、20 historical-exit；输入无重漏。当前声明与结构规则需审{len(required)}组，C记录{len(reviews)}组，必审无遗漏；记录中有返修项，不能据覆盖完备冒称通过。C04指出尚未被P声明的语义变化。',
 '34输入、68输出及6交接引用散列均合；3748旧锚（3433段、315题头）仍相容；37claim引文与当前段落去首尾空白后逐字一致，locators与段锁对应。020256的JSON字符串内容回解与锁定侧载完全一致，15段引文未丢失。上述是机械事实，不替文学判断。',
 '## 必须处理的意见']
for f in content['findings']:
    md += [f'### {f["id"]}　{f["title"]}',f'范围：{ "；".join(f["scope"])}。',f'证据：{f["evidence"]}',f'影响：{f["impact"]}',f'准确处置：{f["required_action"]}']
md += ['## 37新增输入逐项意见','每项所列完整段锁、claim及机器字段结果在JSON的对应group_review；下表是本C文学意见，不能单凭脚本的引文相等生成。','| 输入／规范表层 | C结论 | 实际判断 |','|---|---|---|']
for d in p['chinese_production_decisions']:
    n=int(d['item_id'].split('-')[-1]);md.append(f'| {d["item_id"]} {d["canonical_zh"]} | {"局部返修 "+"/".join(findings_for[n]) if n in findings_for else "支持所限处置"} | {content["organization_reasons"][str(n)]} |')
md += ['## 十四上游警告与外证限度',
 '十项可维持有界关闭：3362、3363、3366、3370、3372、3373、3378、3380、3381、3391；其各自理由已逐项列明。3362/3381仍有首锚返修，不等于上游关闭失败。3392—3395按C07有限补足。豸的多义只能排误，五行只共享构件，家/族不证明现实谱系，道不等于完整道教组织史。天一道教的有限检索沿原真实记录，未检得不作不存在证明。',
 '本C于2026-10-11实际复核教育部辞书三个页面：[白虎（第四版）](https://dict.revised.moe.edu.tw/dictView.jsp?ID=13344&ver=4)、[四星](https://dict.revised.moe.edu.tw/dictView.jsp?ID=143683&la=1&powerMode=0)、[朱雀](https://dict.revised.moe.edu.tw/dictView.jsp?ID=117934&la=0&powerMode=0)。前者支持七宿层，四星支持方位/五行组合的辞书转引，朱雀支持名形层；不以它们证明小说族史、术效或直接借用。其余既有来源访问归原任务，不冒称本C重访。',
 '## 中文后继的实际采用边界',
 '| 输入 | C对已裁文字的判断 |','|---|---|']
for r in note_reviews:md.append(f'| {r["item_id"]} | {r["reason"]} |')
md += ['三NAME的第二分身属主、小兰兄妹声源与梦道限制、乾姓风名依据均可继承最终中文裁定；NAME1297—1299均维持proposed、空receipt。旧804/832/1033的superseded不构成新行已reviewed。',
 'FORM553仅1344P8的other关系，魂散仍有怨气，不修源、不扩大替换。FORM554的朱雀一族在1391P47首见，与同一老朱雀前后自称局部同指可成立；与朱雀一脉、四圣宗和鸟体无自动合并。FORM473/474的星域和域内地点区分成立。',
 '八ZHOR020255—020262均保持proposed及空新证据收据：鬼幻、吉、悼亡族、五器、傀儡、九曲三相、速神诀、府壁分别继承对应最终A实值及声源。020259只修本书适用而非新辞书结论；020262缺字段见C06；当前采用优先级统一按C04修复，旧supported字节留历史不等重新认可错误。',
 '七器物用法：金色禁幡373P54限1929；禁幡404P4、上亿魂幡405P23/622P16限477；金笔1164P48限1663并保后来回取不为王林所知；772P35/780P73分别为2290声源/指代附件，不证同一物或拼成漩外空间。005863功能补锚和006700题名/生机/口诀的角色分开，不自动新增FORM，不刷新旧访问日期。',
 '## 排除、未决与盲点',
 '本次有限原文抽查为X001普通家户676P12—16、X002匿名狼族1638P42—46、X003术法天门三道/星门1455P11—14，三项排除均可保。它们不是3802账中的新输入，故不伪造group_id。旧27项有限查漏及后继茶境/两称号检查归其原链；原1458未逐项反审仍未逐项反审。',
 '组织七个有界未决R004/R021/R036/R037/R042/R043/R044沿完整有效最终A及精确处分表保留：元奎/元兲、火焰/火雀、1992赵家地望、罗天长老团敌我归属、封命/封灭、破灭/破天、掌尊/长尊都不自动分立或改字。五派/四派、门派相似后缀、先祖感知/幻身/现实群体继续分层。有限关闭不保证已发现一切可用外源；没有具体系统问题便不扩大成第二轮穷尽负审。',
 '本次未阅读英语表内容或进行英文研究/选词；所需既有混合裁定中的英文载体不在本C接受范围。M1原补丁及不改源裁定只核当前绑定，不重做M1文学裁决。历史sidecar的尚未安装等时态不覆盖当前已安装记录。',
 '## 交接',
 '建议第三真实A对本完整P/C链作rework-required处置，明确保留上述可继承部分，限定返修七项。若A要求返修，应另有新锁定P及新链，不覆盖本稿/P稿；新subject必须据实际修复重算。当前C没有正式安装、改表/管道/旧锁、填收据或接受M2/M3。根不担任本链A。',
 '附build/input-locks.json、build/output-locks.json、build/handoff-locks.json与handoff.md。JSON中的pass只指所列确切继承/局部判断，整包仍rework-required；带返修值的group_reviews不能作为通过型标准验收输入。']
readable=''
for i,line in enumerate(md):
    separator='\n' if i and line.startswith('|') and md[i-1].startswith('|') else '\n\n'
    readable+=(separator if i else '')+line
(TARGET/(STEM+'.md')).write_text(readable+'\n',encoding='utf-8')
print(json.dumps({'review_records':len(reviews),'required':len(required),'dispositions':qa['current_review_dispositions'],'old_anchors':len(oldanchors),'output_json':str(TARGET/(STEM+'.json'))},ensure_ascii=False))
