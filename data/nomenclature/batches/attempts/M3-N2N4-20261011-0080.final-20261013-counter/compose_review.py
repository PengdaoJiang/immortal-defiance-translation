from review_tools import *
from probe_source import ps,windows,PAR
import csv,datetime

TASK='01a13449-100f-77a1-9edf-04683f134dea'
BATCH='M3-N2N4-20261011-0080'
assert json.loads((JOB/'stdout.jsonl').read_text('utf-8').splitlines()[0])=={'type':'thread.started','thread_id':TASK}
by={x['item_id']:x for x in P['item_records']}
indices={x['item_id']:i for i,x in enumerate(P['item_records'])}
H={x['item_id']:x for x in asset('exact-P-scope-handoffs.jsonl')}
manual=list(csv.DictReader((JOB/'item-reasons-draft.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
assert len(manual)==280 and len({x['item_id'] for x in manual})==280
reasons={x['item_id']:x['reason'] for x in manual}
findings=[]
def finding(fid,n,title,explanation,impact,repair,anchors):
    item=f'NOM-{n:06d}';x=by[item];q=x['exact_current_projection'];i=indices[item]
    selected=next((j,r) for j,r in enumerate(q['rendering_candidates']) if r['rendering_id']==x['selected_rendering_id'])
    j,r=selected
    f={'finding_id':fid,'item_id':item,'title':title,'recommendation':'rework-required','main_rendering_retained':q['selection']['english_main'],'explanation':explanation,'translation_impact':impact,'minimum_repair':repair,'producer_file':PP,'producer_sha256':sha(ROOT/PP),'current_fields':[{'pointer':f'/item_records/{i}/exact_current_projection/rendering_candidates/{j}/ecological_review','row_id':r['rendering_id'],'value':r['ecological_review']},{'pointer':f'/item_records/{i}/exact_current_projection/promotion/owner_rows','value':q['promotion']['owner_rows']}],'source_anchors':anchors,'protected_history':'Do not edit the frozen P/C/A, Chinese M2 item/NAME fields, or baseline. State the narrow effective M3 successor explicitly; retain all unrelated choices and use limits.','requested_A_action':'Adjudicate this concrete conflict and, if sustained, return only the identified current M3 carrier/use scope to the same P. This C does not install or accept a correction.'}
    findings.append(f);return f
f=finding('C0080-01',951,'许芸的九条旧异人排除仍被当前M3继承',
 '当前M2 item.notes已明确1126的排行、三人、师命、阁楼和接续动作支持许芸／孙芸同人。当前REND-002175.derivatives却按锁定n/item-decisions及其whole_book_use_binding继承g/job-02全部排除；该链的FORM-000529说明和九条different-person-form仍把许芸视为另一弟子。没有0080当前after解除这九条判定。',
 '同一人物的许芸写形会被从当前孙芸命名用法中排除，且local_english_adaptation为空；这关系到实际身份和表层路由，不能由Sun Yun主名正确或owner笼统继承M2自动化解。',
 '沿已接受M2同人边界，原P给出九个精确源位的当前M3指称／英文表层处置，并明确覆盖旧different-person-form；保孙芸处Sun Yun，许芸原字不改，不据本C静默把许芸全改Sun Yun或另造owner。',
 ['SU-001126-P0009','SU-001126-P0010','SU-001126-P0014','SU-001126-P0016','SU-001126-P0017','SU-001126-P0020','SU-001219-P0021','SU-001219-P0022','SU-001219-P0023','SU-001219-P0024'])
q=by['NOM-000951']['exact_current_projection'];j=next(j for j,r in enumerate(q['rendering_candidates']) if r['rendering_id']=='REND-002175')
f['current_fields'].append({'pointer':f'/item_records/{indices["NOM-000951"]}/exact_current_projection/rendering_candidates/{j}/derivatives','value':q['rendering_candidates'][j]['derivatives']})
f['handoff_pointer']='/81/effective_sources/complete_selection_source_record (decoded JSON): /current_registered_forms/0/notes and /whole_book_use_binding'
gpath='build/cli-construction/m3-han-uses-continue-20261006-g/job-02/use-map.jsonl'
gp=resolve(gpath,'104A8F0E1C53E5CA2384F48DD65CD33532757E6F0B930931DE2AAE0B1F9862D3')
grows=[]
for ln,line in enumerate(gp.read_text('utf-8-sig').splitlines(),1):
    r=json.loads(line)
    if r.get('item_id')=='NOM-000951' and r.get('surface')=='许芸':grows.append({'path':gpath,'sha256':sha(gp),'line_1_based':ln,'record':r})
assert len(grows)==9
f['affected_exact_use_rows']=grows
f=finding('C0080-02',1847,'当前生态／披露说明把孟驼子称号说成后出',
 'REND-004132.ecological_review仍把孟驼子写为“同人后出尊称表层”，锁定source P的disclosure_boundary复述“后出称号”。但152P52已先以孟驼子出场，186P44才由云妃述孟庆凡；current_registered_forms/FORM-000203和当前ENT-0880也明言称号较早。',
 '该不一致是称名时间和声源边界：不应以错误“后出”规则压掉152的称号，也不能在186云妃本名发言中擅添称号。当前owner较早说明正确，但不明确解除当前REND相反约束。',
 '只对当前M3生态／称号时间约束作同P窄后继，明确152较早称号、186本名及云妃实际措辞；保Meng Qingfan与孟驼子同人，保源位语气，不改M2历史中文或重选称号译法。',
 ['SU-000152-P0052','SU-000186-P0044'])
f=finding('C0080-03',2266,'唐言枫的当前生态说明错认发话人为女子',
 'REND-004171.ecological_review写“与发话女子相识且被其否定志向”。722P26—29是申公虎与中年修士唐言枫对话：唐先讥讽，申公虎称唐言枫并以燕雀／雕鹗自陈志向差别。当前M2与ENT-0919已正确锁申公虎。',
 '错误会把呼名声源和代词性别交给不存在的发话女子，并倒置此句自辩与讥讽关系，影响名字所指的对话绑定。',
 '在当前M3生态／话语绑定中明确呼名者申公虎、受话者唐言枫，保双方实际讥讽和自辩；Tang Yanfeng及唐言云分人均继承。不要修写M2的NAME中文关系栏或旧AO字节。',
 ['SU-000722-P0026','SU-000722-P0027','SU-000722-P0028','SU-000722-P0029'])
f=finding('C0080-04',3061,'宋英的当前生态说明多出一名同行女子',
 'REND-004243.ecological_review称宋英“与两名女子同行并受其催促”。1812P1是一男两女的三人组（包含宋英），P4由另一女子点宋英名，P5宋英转去送果，余下一男一女离开。当前M2也排除同行未名男子与另一名女弟子。',
 '把“两名女子”算在宋英之外会多造女性同行人并误配催促声音；姓名Song Ying本身正确，与2417宋莹仍分立。',
 '只更新当前M3生态／同行及声源说明：宋英的两名同伴是一男一女，点名催促者为另一女子；保送果、会合的当地动作和Song Ying主名，不向M2中文倒写。',
 ['SU-001812-P0001','SU-001812-P0004','SU-001812-P0005'])
f=finding('C0080-05',3272,'施洛刑的当前生态说明把独行和无宗门当作常设事实',
 'REND-004253.ecological_review写“独行受伤修士…未见宗门归属”。1136P40起四名弟子出现，P47十九弟子仅余四人，P48山谷五人，P50说明华清宗大弟子；当前M2和ENT-1001已有华清宗归属。首锚P39的局部视野不能扩成全条不知宗门。',
 '该现行关系规则会遗漏师徒在场并妨碍随后已经披露的归属称名；修复应保信息在源位出现，不把P50归属强塞回P39。',
 '只给当前M3生态／关系约束作窄后继，保1136中先见人后见弟子及说明宗门的原顺序，解除泛称独行／未见宗门；Shi Luoxing、交易条件和与毒婆子分人不变，不重做人物履历。',
 ['SU-001136-P0039','SU-001136-P0040','SU-001136-P0041','SU-001136-P0047','SU-001136-P0048','SU-001136-P0050'])
for f in findings:
    x=by[f['item_id']];i=indices[f['item_id']]
    f['M2_context_not_edit_request']={'pointer':f'/item_records/{i}/exact_current_projection/item/notes','value':x['exact_current_projection']['item']['notes']}
    f['source_texts']=[{'paragraph_id':k,'zh_critical':ps[k]['zh_critical']} for k in f['source_anchors']]
    f['paragraph_table']={'path':str(PAR.relative_to(ROOT)).replace('\\','/'),'sha256':sha(PAR)}
    reasons[f['item_id']]=f['main_rendering_retained']+'主名及未变命名选择可保留；'+f['explanation']+' '+f['translation_impact']+' 最小处理：'+f['minimum_repair']

uses=asset('actual-use-current.jsonl')
eff=[x['current_projection']['payload'] for x in uses if 'effective_use_after' in x['current_projection']['payload']]
byfind={f['item_id']:f for f in findings}
reviews=[]
for x in P['item_records']:
    n=x['item_id'];q=x['exact_current_projection'];s=json.loads(H[n]['effective_sources']['complete_selection_source_record'])
    review={'item_id':n,'item_subject_sha256':x['item_subject_sha256'],'recommendation':'rework-required' if n in byfind else 'accepted','selected_rendering_id':x['selected_rendering_id'],'english_main':q['selection']['english_main'],'reason':reasons[n],'finding_ids':[byfind[n]['finding_id']] if n in byfind else [],'evidence':{'producer_item_pointer':f'/item_records/{indices[n]}','original_P_selection_asset':'exact-P-scope-handoffs.jsonl','original_P_selection_line_1_based':indices[n]+1,'inherited_A':'data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/adjudication.md','inherited_A_sha256':'F011570CA49C31B70A3C48F67B9738D6704ACCA7A8C534A963A7D90312BF0211','effective_delta_ids':[d['delta_id'] for d in eff if n in d['effective_use_after']['item_ids']],'source_local_use_overrides':s.get('local_use_overrides',[]),'whole_book_inheritance_boundary':s.get('whole_book_use_binding')},'limits':'Recommendation on this exact P item subject and its effective uses only; accepted is a C recommendation, not adjudication or final package acceptance. Prior unchanged whole-book mappings are inherited within their exact locked exclusions/limits, subject to an explicit finding here.'}
    reviews.append(review)
review={'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':BATCH,'producer_receipt_id':'RCP-20261013-6007','producer_output_sha256':sha(ROOT/PP),'subject_sha256':P['subject_sha256'],'input_manifest_sha256':P['input_manifest_sha256'],'counter_reviewer_task_id':TASK,'role':'counter-reviewer','context_policy':'isolated-context','status':'completed','recommendation':'rework-required','counts':{'items':280,'accepted_recommendations':275,'rework_required_recommendations':5,'unresolved_recommendations':0},'readable_review':'review.md','reading_scope':'reading-scope.md','findings_artifact':'findings.json','item_reviews':reviews,'authority_limit':'Independent C only. Reserved receipt RCP-20261013-6008 is not a registry row; no A6009, installation, M3 acceptance, later-stage translation or publication is asserted.'}
write('counter-review.json',review)
write('findings.json',{'counter_reviewer_task_id':TASK,'batch_id':BATCH,'producer_output_sha256':sha(ROOT/PP),'findings':findings})
with (JOB/'item-review.tsv').open('w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['item_id','item_subject_sha256','selected_rendering_id','english_main','recommendation','finding_ids','reason'],delimiter='\t',lineterminator='\n');w.writeheader()
    for r in reviews:w.writerow({k:(';'.join(r[k]) if k=='finding_ids' else r[k]) for k in w.fieldnames})
write('identity.json',{'task_id':TASK,'identity_source':'stdout.jsonl first thread.started record','observed_event':json.loads((JOB/'stdout.jsonl').read_text('utf-8').splitlines()[0]),'role':'independent bilingual counter-reviewer','context_policy':'isolated-context','producer_task_id':P['producer_task_id'],'distinct_from_producer':TASK!=P['producer_task_id'],'reserved_receipt_only':'RCP-20261013-6008','not_adjudicator':True})
read_anchors=set()
for group in windows.values():
    for ch,lo,hi in group:
        for n in range(lo,hi+1):
            k=f'SU-{ch:06d}-P{n:04d}'
            if k in ps:read_anchors.add(k)
for ch,lo,hi in [(1136,45,55),(1219,19,25)]:
    for n in range(lo,hi+1):
        k=f'SU-{ch:06d}-P{n:04d}'
        if k in ps:read_anchors.add(k)
embedded_title_anchors=['SU-000509-P0054','SU-000509-P0061','SU-000509-P0063','SU-000887-P0024','SU-001563-P0058','SU-001564-P0021','SU-001564-P0022','SU-001564-P0027']
write('reading-ledger.json',{'task_id':TASK,'producer_sha256':sha(ROOT/PP),'item_fields':{'count':280,'all_item_ids':[x['item_id'] for x in P['item_records']],'method':'Read every item-specific current N2/N3/N4, selected and alternative rendering, active NAME structure/spelling, owner, aliases, forms, source applicability, conditions and inherited P selection. Identical recurring long literals displayed once with item-specific forms and IDs, not summarized into a blanket acceptance; historical NAME.notes not re-adjudicated.'},'effective_uses':{'count':487,'delta_ids':[x['delta_id'] for x in eff],'method':'Read complete current English, local role, span/anchor, route, note and distinct inherited C reasons; retain exact adjudicated after. Read all eight nonduplicate local overrides and 23 title-interface records; duplicate retained uses verified exactly.'},'aggregate_boundaries':{'current_records':1552,'coverage':553,'effective':487,'raw_inherited':487,'navigation':2,'title_interfaces':23,'not_unique_occurrence_count':True},'current_source_paragraphs':{'path':str(PAR.relative_to(ROOT)).replace('\\','/'),'sha256':sha(PAR),'fresh_targeted_anchors':sorted(read_anchors),'count':len(read_anchors),'embedded_title_contexts_read':embedded_title_anchors},'additional_targeted_use_map':{'path':gpath,'sha256':sha(gp),'read_scope':'Nine FORM-000529 Xu Yun different-person rows in full; associated 1126/1219 current paragraphs as listed. Other g mappings inherited under unchanged effective P/C/A, not freshly reread wholesale.','line_numbers_1_based':[r['line_1_based'] for r in grows]},'shared_records':{'bounded':47,'additional':3,'scope':'Read the carried current operation/span, A reason and limit; none is a declared direct owner assignment to an 0080 member. Preserve them as bounded cross-package source records. Do not certify new culture/species roots, Changzun831 identity, or whole source dossiers.'},'not_claimed':['Fresh whole-book re-reading','Fresh access to every external URL or new pronunciation attestation','Literary reading of every archive-index file','Independent acceptance of all excluded upstream possibilities','Formal M2 guard or final end-to-end installation validation','Any A adjudication or M3 acceptance']})
print(dump({'review_count':len(reviews),'recommendations':collections.Counter(r['recommendation'] for r in reviews),'current_source_paragraphs':len(read_anchors),'findings':len(findings)}))
