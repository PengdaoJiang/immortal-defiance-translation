import pathlib,json,hashlib,csv,ast,collections
R=pathlib.Path('.');J=pathlib.Path(__file__).resolve().parent
C=R/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ALLUSIONS.final-20261013-counter'
def js(p):return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest().upper()
def canonical(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest().upper()
def write(n,d):
 p=J/n;assert p.parent==J;p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
Ppath=R/'data/nomenclature/batches/attempts/M3-N2N4-20261011-ALLUSIONS.final-20261013.producer.json';P=js(Ppath);CR=js(C/'counter-review.json')
PH='67711EDED337A9741A81C05CB1536DF44A24E10C262DF9CADC92BDF03E1C0599';CH='0C1AFCE72FD806A6BE809CD05F98EFA3D7E0E4204302B98CCF35C8D7B87393EF'
thread=json.loads((J/'stdout.jsonl').open(encoding='utf-8').readline());assert thread['type']=='thread.started';aid=thread['thread_id']
request=js(J/'request.json');locks=js(C/'input-locks.json')['files']
def lp(i):return R/locks[i]['path']
def rows(i):return [json.loads(l) for l in lp(i).read_text(encoding='utf-8-sig').splitlines() if l.strip()]
uses=rows(21);old=js(lp(58));olditems={x['item_id']:x for x in old['items']}
auth=list(csv.DictReader((J/'authored-judgments.tsv').open(encoding='utf-8'),delimiter='\t'));by={x['item_id']:x['reason'] for x in auth};assert len(by)==len(auth)==174
assert set(by)=={x['item_id'] for x in P['item_records']}
write('identity.json',{'task_id':aid,'role':'adjudicator','stage':'M3','scope_id':P['batch_id'],'context_policy':'full-context','identity_source':'this job stdout.jsonl first thread.started','thread_started_record':thread,'producer_task_id':P['producer_task_id'],'reviewer_task_id':CR['reviewer_task_id'],'requested_model':request['requested_model'],'requested_effort':request['requested_effort'],'launch_model':request['args'][request['args'].index('--model')+1],'launch_effort_argument':next(x for x in request['args'] if x.startswith('model_reasoning_effort=')),'runtime_attestation_limit':'Launch configuration verified; no separate server-side model attestation available in the inspected event. No fallback observed.','reserved_adjudication_receipt_id':'RCP-20261013-6015','formal_receipt_created':False})
# A-authored judgment selects the disposition; source fields are copied only for exact location.
findings=[]
for f in js(C/'current-field-findings.json')['findings']:
 itemid=f['item_id'];n=next(k for k,x in enumerate(P['item_records']) if x['item_id']==itemid);x=P['item_records'][n]['exact_current_projection'];targets=[]
 for t in f['targets']:
  sourceid=t['exact_current_ENPR']['source_id'];srcidx=next(k for k,z in enumerate(x['linked_sources']) if z['source_id']==sourceid)
  targets.append({'producer_json_pointer':t['json_pointer'],'current_record':t['exact_current_ENPR'],'linked_source_pointer':f'/item_records/{n}/exact_current_projection/linked_sources/{srcidx}','current_linked_source':t['exact_linked_source']})
 findings.append({'finding_id':'A-ENPR-'+itemid[4:],'item_id':itemid,'disposition':'rework-required','C_finding_id':f['finding_id'],'A_reason':by[itemid],'effective_N2_locator':f['basis_in_complete_effective_N2'],'targets':targets,'required_successor':'原P区分准确见证、分析对应及不采用/保史；修正当前资格、定位和所指书目，沿真实既锁接触及访问日期，不新造访问。不要求更换已裁主名或等量新源。','source_of_target_transcription':'Exact current-P rows located by C; checked against exact signed P. Judgment is this A own.'})
for itemid in ['NOM-000439','NOM-000627','NOM-001164']:
 n=next(k for k,x in enumerate(P['item_records']) if x['item_id']==itemid);i=P['item_records'][n];cs=i['exact_current_projection']['rendering_candidates'];k=next(k for k,c in enumerate(cs) if c['rendering_id']==i['selected_rendering_id'])
 findings.append({'finding_id':'A-STRATEGY-'+itemid[4:],'item_id':itemid,'disposition':'rework-required','C_finding_id':None,'A_reason':by[itemid],'targets':[{'producer_json_pointer':f'/item_records/{n}/exact_current_projection/rendering_candidates/{k}/strategy','rendering_id':i['selected_rendering_id'],'current_value':cs[k]['strategy']}],'effective_P_definition':{'path':locks[68]['path'],'sha256':locks[68]['sha256'],'lines':[13,17]},'required_successor':'由原P明确准确构造路线并锁定局部后继；此A不替P修改字段、不预签未来字节，主名与实际用途不重选。'})
write('field-adjudications.json',{'adjudicator_task_id':aid,'producer_output_sha256':PH,'review_output_sha256':CH,'disposition':'rework-required','findings':findings,'scope':'17 ENPR rows and related current-source representations; 3 selected-strategy fields; 16 distinct items. No source/owner/name reallocation.'})
rework={f['item_id'] for f in findings};assert len(rework)==16
item_results=[]
for n,i in enumerate(P['item_records']):
 itemid=i['item_id'];x=i['exact_current_projection'];c=next(c for c in x['rendering_candidates'] if c['rendering_id']==i['selected_rendering_id']);lines=[k+1 for k,u in enumerate(uses) if u['current_projection']['item_id']==itemid]
 item_results.append({'item_id':itemid,'item_subject_sha256':i['item_subject_sha256'],'disposition':'rework-required' if itemid in rework else 'accepted','selected_rendering_id':i['selected_rendering_id'],'canonical_owner_id':i['n4_system_review']['canonical_owner_id'],'selected_english_main':x['selection']['english_main'],'reviewed_strategy':c['strategy'],'strategy_disposition':'rework-required' if itemid in ['NOM-000439','NOM-000627','NOM-001164'] else 'accepted','reason':by[itemid],'current_P_pointer':f'/item_records/{n}','current_C_pointer':f'/item_reviews/{n}','naming_and_actual_uses_disposition':'accepted within exact inherited and current-P limits; item-wide rework status still governs','actual_use_attachment_lines_1_based':lines,'inherited_N4_units':olditems[itemid]['usage_units'],'inherited_group':olditems[itemid]['group_id'],'inherited_final_A_task_id':old['adjudicator_task_id'],'inherited_local_A_rule':'原局部A只在其真实已裁范围继承；有效后继优先，旧待决及撤证不复活。','field_findings':[f['finding_id'] for f in findings if f['item_id']==itemid]})
A={'schema_version':1,'dossier_type':'m3-n2-n4-naming-adjudication','stage':'M3','batch_id':P['batch_id'],'producer_receipt_id':'RCP-20261013-6013','producer_output_sha256':PH,'review_receipt_id':'RCP-20261013-6014','review_output_sha256':CH,'subject_sha256':P['subject_sha256'],'input_manifest_sha256':P['input_manifest_sha256'],'disposition':'rework-required','item_adjudications':item_results,'adjudicator_task_id':aid,'producer_task_id':P['producer_task_id'],'reviewer_task_id':CR['reviewer_task_id'],'context_policy':'full-context','adjudication_date':'2026-10-13','reserved_adjudication_receipt_id':'RCP-20261013-6015','formal_receipt_created':False,'disposition_summary':dict(collections.Counter(x['disposition'] for x in item_results))|{'unresolved':0},'attempt_disposition':'This exact PH/CH attempt is closed with rework required; no conditional acceptance and no signature for future bytes.','repair_author':P['producer_task_id'],'readable_adjudication':'adjudication.md','item_opinions':'item-adjudications.md','field_adjudications':'field-adjudications.json','use_adjudications':'use-adjudications.json','reading_scope':'reading-scope.md','limits':'Only assigned ALLUSIONS attempt; no formal writes, technical-channel acceptance, new M2 guard, M3 acceptance, M4 or translation.'}
write('adjudication.json',A)
text=['# 174项终裁意见','',f'A：{aid}。准确P {PH}；准确C {CH}。accepted为本准确项的裁定，不使整体返修尝试自动通过。每项所引U单元含全部条件、排除及短形，不把两个聚合载体当成两个独立原文用例。','']
for i in item_results:
 text += [f"## {i['item_id']} — {i['selected_english_main']}",'',f"**{i['disposition']}** · {i['selected_rendering_id']} · {i['canonical_owner_id']} · strategy `{i['reviewed_strategy']}`（{i['strategy_disposition']}）。",'',i['reason'],'',f"P主体 `{i['item_subject_sha256']}`；P {i['current_P_pointer']}；C {i['current_C_pointer']}。实际载体行 {','.join(map(str,i['actual_use_attachment_lines_1_based']))}；N4 {','.join(i['inherited_N4_units'])}；旧组 {i['inherited_group']}。当前字段返修：{','.join(i['field_findings']) or '无'}。",'']
(J/'item-adjudications.md').write_text('\n'.join(text),encoding='utf-8')
ub=[]
for n,u in enumerate(uses):
 x=u['current_projection'];ub.append({'line_1_based':n+1,'item_id':x['item_id'],'carrier_kind':'source-anchor' if n<174 else 'selection-and-complete-usage','source_key_sha256':u['association']['source_key_sha256'],'raw_record_sha256':u['association']['raw_record_sha256'],'aggregate_line_1_based':u['association']['aggregate_line_1_based'],'current_projection_sha256':canonical(x),'disposition':'accepted','reason_reference':x['item_id'],'limit':'Only exact complete current representation and effective successors; unchanged quoted raw/before/old-A stays historical. Overall item/attempt rework governs separately.'})
nu=[]
for u in old['usage']:
 nu.append({'unit_id':u['unit_id'],'item_ids':u['item_ids'],'effective_P_line':u['effective_p_line'],'exact_effective_clause':u['exact_effective_clause'],'clause_sha256':u['clause_sha256'],'inherited_A_task_id':old['adjudicator_task_id'],'inherited_A_disposition':u['adjudication'],'inherited_CN_changes':u['inherited_cn_changes'],'A_disposition':'accepted','A_reason':'继承该完整有效命题及原局部/完整A处分，连短形、排除、声源和例外；当前表示按本A逐项意见及明确后继消费。','A_reason_references':u['item_ids']})
forms=[{'form_id':f,'item_id':i,'disposition':'accepted','reason':r} for f,i,r in [('FORM-000104','NOM-001638','反朴与返朴同次授道，不造另一思想；返璞分支依N4。'),('FORM-000105','NOM-001640','向家血令在该发布链同东临血令，不并其他血令。'),('FORM-000108','NOM-001651','诏曰起语及载体短称只在秘诏链，不并1645。'),('FORM-000197','NOM-001759','基础手册是同册描述书称，不增新书。'),('FORM-000374','NOM-000871','entered another life的比况保好似/疑惑，不认证转生。'),('FORM-000506','NOM-003020','同追杀榜短称保provisionally，与功勋榜分开。')]]
bounded=[]
for idx in [25,26,28,29]:
 for n,u in enumerate(rows(idx)):
  bounded.append({'input_path':locks[idx]['path'],'input_sha256':locks[idx]['sha256'],'line_1_based':n+1,'record_sha256_canonical':canonical(u),'disposition':'accepted','scope':'current-P-specific operation/representation' if idx in [25,26] else 'inherit exact shared or additional record only within original anchor/span/identity/conditions; not an additional naming use for every item','record_item_id':u.get('item_id'),'association':u.get('association'),'reason_reference':'adjudication.md / 新P与未变用途的明确处分'})
write('use-adjudications.json',{'adjudicator_task_id':aid,'actual_use_attachment_sha256':sha(lp(21)),'aggregate_carriers':ub,'N4_units':nu,'registered_forms':forms,'bounded_attachments':bounded,'counts':{'aggregate_carriers':348,'N4_units':151,'registered_forms':6,'current_P_operations':18,'explicit_N4_representations':5,'shared':47,'additional':3},'limits':'Aggregate and shared counts are not independent source-use counts. Inherited unresolved 掌尊会 remains bounded unresolved surface, not a newly accepted organization. Historical pending/old heads cannot override explicit successors.'})
# Pin every consumed source as evidence, without claiming all hashed metadata was literary reading.
files={}
def pin(p,expected=None,why='input'):
 p=pathlib.Path(p);h=sha(p)
 if expected:assert h==expected,(str(p),h,expected)
 files[str(p.relative_to(R)).replace('\\','/')]={'path':str(p.relative_to(R)).replace('\\','/'),'sha256':h,'bytes':p.stat().st_size,'use':why}
for f in locks:pin(R/f['path'],f['sha256'],'exact C input and effective chain/attachment binding')
pin(C/'output-locks.json','9EC897988F2A872F54583BABC7E2ED5061C59D94C3EEDF944DB75D117E1B0E66','exact C output lock')
pin(C/'input-locks.json',why='exact C input manifest')
for f in js(C/'output-locks.json')['files']:pin(C/f['path'],f['sha256'],'C archived output; literary texts read as specified in reading-scope; other files mechanical')
pin(Ppath,PH);pin(C/'counter-review.json',CH)
pin(R/'build/zh-critical.txt','D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A','hash only; paragraphs read from critical paragraph manifest')
pin(R/'data/editorial/m2-chinese-nomenclature-snapshot.json','423640F5628517F02977E7523BB51BE3B320B8809DBBBDE3FA8467C49B5C1C53','M2 accepted snapshot binding; no new guard claim')
write('input-locks.json',{'task_id':aid,'role':'adjudicator','files':list(files.values()),'identity_event':thread,'launch_request_model':request['requested_model'],'launch_request_effort':request['requested_effort'],'limits':'A hash pin is not a claim of literary reading or fresh source access. Host stdout/request remain host-maintained and are not output-locked.'})
checks=[]
def check(name,v,detail=None):checks.append({'check':name,'pass':bool(v),'detail':detail});assert v,(name,detail)
check('real distinct A/P/C',len({aid,P['producer_task_id'],CR['reviewer_task_id']})==3)
check('exact P/C hashes',sha(Ppath)==PH and sha(C/'counter-review.json')==CH)
check('model effort launch',request['requested_model']=='gpt-6-astra' and request['requested_effort']=='xhigh' and 'model_reasoning_effort="xhigh"' in request['args'])
tree=ast.parse(lp(5).read_text(encoding='utf-8'));keys={}
for node in tree.body:
 if isinstance(node,ast.Assign):
  for t in node.targets:
   if isinstance(t,ast.Name) and t.id in ['M3_N2N4_ADJUDICATION_REQUIRED_KEYS','M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS']:keys[t.id]=ast.literal_eval(node.value)
check('existing pipeline A root required keys',keys['M3_N2N4_ADJUDICATION_REQUIRED_KEYS']<=A.keys())
check('existing pipeline A item required keys',all(keys['M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS']<=x.keys() for x in item_results))
check('174 unique exact P/C/A item subjects and selected REND',len(item_results)==174 and all(a['item_id']==p['item_id']==c['item_id'] and a['item_subject_sha256']==p['item_subject_sha256']==c['item_subject_sha256'] and a['selected_rendering_id']==p['selected_rendering_id'] for a,p,c in zip(item_results,P['item_records'],CR['item_reviews'])))
check('canonical M2 manifest hash',canonical(js(lp(27)))==P['input_manifest_sha256'])
check('174 exact M2 input bindings',all(i['m2_item_subject_sha256']==m['m2_item_subject_sha256'] and i['item_id']==m['item_id'] for i,m in zip(P['item_records'],js(lp(27))['item_inputs'])))
check('174 C textual reasons present in fully read item opinions',all(x['reason'] in (C/'item-opinions.md').read_text(encoding='utf-8') for x in CR['item_reviews']))
check('current template view exact reproduction',js(J/'reading-dedup-audit.json')['template_reproduction'])
check('348 two-carrier associations',len(uses)==348 and collections.Counter(x['current_projection']['item_id'] for x in uses)=={x['item_id']:2 for x in P['item_records']})
for a,p in zip(item_results,P['item_records']):
 check('selected owner/head '+a['item_id'],a['canonical_owner_id']==p['exact_current_projection']['selection']['standard_owner_id'] and all(uses[k-1]['current_projection']['selected_english_main']==a['selected_english_main'] for k in a['actual_use_attachment_lines_1_based']))
check('151 N4 unique units; clause byte hashes',len(nu)==151 and len({u['unit_id'] for u in nu})==151 and all(hashlib.sha256(u['exact_effective_clause'].encode()).hexdigest().upper()==u['clause_sha256'] for u in nu))
check('18/5/47/3 attachments',list(map(lambda i:len(rows(i)),[25,26,29,28]))==[18,5,47,3])
check('17 exact ENPR findings and 3 exact strategies',sum(len(f['targets']) for f in findings if f['finding_id'].startswith('A-ENPR'))==17 and len(findings)==17)
def pointer(obj,p):
 for k in p.split('/')[1:]:obj=obj[int(k)] if isinstance(obj,list) else obj[k]
 return obj
for f in findings:
 for t in f['targets']:
  check('exact finding '+f['finding_id']+' '+t['producer_json_pointer'],pointer(P,t['producer_json_pointer'])==t.get('current_record',t.get('current_value')))
  if 'linked_source_pointer' in t:check('exact linked source '+f['finding_id']+' '+t['linked_source_pointer'],pointer(P,t['linked_source_pointer'])==t['current_linked_source'])
check('158/16/0 final actual dispositions',A['disposition_summary']=={'accepted':158,'rework-required':16,'unresolved':0})
check('A direct four-window 31 paragraphs',len(js(J/'A-current-Chinese-windows.json'))==31)
check('all locked inputs unchanged',all(sha(R/f['path'])==f['sha256'] for f in files.values()),len(files))
write('qa.json',{'task_id':aid,'passed':True,'checks':checks,'scope':'Applicable existing-pipeline schema constants, exact identities/bytes/member subjects/selected REND/owner/input manifest/attachments/reading-view reproducibility. Literary dispositions were authored by A, not computed.','not_run':['validate_m3_n2n4_batch_artifacts full formal acceptance: requires installed tables/registered exact receipts and accepted dispositions; this is a rework artifact for an uninstalled attempt','new complete M2 guard','technical compatibility channel acceptance','independent whole-project delivery verification'],'formal_acceptance':False})
print(json.dumps({'A':aid,'items':len(item_results),'dispositions':A['disposition_summary'],'locked_inputs':len(files),'qa_checks':len(checks),'passed':True},ensure_ascii=False))
