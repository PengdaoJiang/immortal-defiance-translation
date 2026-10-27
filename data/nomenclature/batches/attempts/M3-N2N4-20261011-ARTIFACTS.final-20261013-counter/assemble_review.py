"""Package this task's already-authored opinions; never generate literary decisions."""
import json, pathlib, hashlib, collections, sys, importlib.util, csv, io
import read_support as s
R=s.ROOT; J=s.JOB; D=s.D
TASK='01a1342e-03b3-7542-b21d-23c1af660349'
PSHA='E17D2F151A291AC4D15029E323C40CEB5ADC2771521BAE037C4D56F9312952B8'
def write(name,obj): (J/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def record(p):
    p=pathlib.Path(p); p=p if p.is_absolute() else R/p
    b=p.read_bytes(); return {'path':p.relative_to(R).as_posix(),'sha256':hashlib.sha256(b).hexdigest().upper(),'bytes':len(b)}
with (J/'stdout.jsonl').open('rb') as f: first=f.readline()
event=json.loads(first); assert event=={'type':'thread.started','thread_id':TASK}
identity={'task_id':TASK,'role':'counter-reviewer','stage':'M3','context_policy':'isolated-context','identity_source':{'path':(J/'stdout.jsonl').relative_to(R).as_posix(),'line_1_based':1,'event':event,'exact_line_sha256':hashlib.sha256(first).hexdigest().upper()},'producer_task_id_as_locked':D['producer_task_id'],'distinct_from_producer':TASK!=D['producer_task_id'],'model_assignment':'GPT-6 Astra/xhigh per host task assignment; this file does not attest a process audit','reserved_counter_receipt_id':'RCP-20261013-6017','receipt_written':False,'adjudication_performed':False,'formal_acceptance':False}
write('identity.json',identity)

# These are individually authored opinions, saved while the corresponding material was read.
opinions={}
for f in [J/'item-opinions-draft.tsv']+sorted(J.glob('opinions-*.tsv')):
    for line in f.read_text(encoding='utf-8-sig').splitlines():
        if not line.startswith('NOM-'): continue
        item,rec,reason=line.split('\t'); assert item not in opinions,(item,f)
        opinions[item]=(rec,reason)
assert set(opinions)=={x['item_id'] for x in D['item_records']}

findings=[
 {'finding_id':'C-F01','item_id':'NOM-000068','recommendation':'rework-required',
  'current_pointers':['/item_records/5/exact_current_projection/english_precedents/1','/item_records/5/exact_current_projection/english_precedents/0/locator','/item_records/5/exact_current_projection/linked_sources/1/notes'],
  'current_carriers':['ENPR-000101','ENPR-000100','SRC-M3-WARWICK-JADE'],
  'reason':'ENPR-000101把jade tablet列为SRC-M3-LOC-PINYIN的attested/verified对译，而该来源自身allowed_use明确只准拼音、不作语义翻译证据。这不是jade tablet是否可用的文学偏好：当前外证断言没有该源支持。ENPR-000100及Warwick来源注仍把图3.2定位为PDF90，未传递有效BR C已经直接核实的印本89–91/PDF91–93、图起PDF92续PDF93。',
  'evidence':[{'path':s.PP,'pointer':'/item_records/5/exact_current_projection/linked_sources/0/allowed_use','exact_value':'Romanization of Chinese names and retained terms; not semantic translation evidence'},
              {'path':'build/cli-construction/m3-three-local-and-artifacts-counters-20261007-br/job-04/n2-review.md','locator':'lines 11–12; full document read','scope':'LOC拼音用途；C实际读Warwick PDF91–93且查PDF92图，明确拒绝旧PDF90定位'},
              {'path':'data/nomenclature/batches/attempts/M3-artifacts-20261007-complete/adjudication.md','locator':'完整N2用途及器物主名采用限制'}],
  'minimum_affected_scope':'只处理NOM-000068上述两条ENPR及对应Warwick现行定位字段。将jade tablet与LOC的虚假attestation解除或降为不冒外证的比较记录，由适格P/A确定准确后继；不得伪填另一来源。玉简主名jade slip、具体储物/信息差别、既有M2及旧访问历史保持。',
  'not_a_request_for':'不要求新查整篇论文、重选主名、全局清洗同源ENPR或修改旧锁稿。'},
 {'finding_id':'C-F02','item_id':'NOM-000753','recommendation':'rework-required',
  'current_pointers':['/item_records/64/exact_current_projection/promotion/owner_rows/0/first_source_unit','/item_records/64/exact_current_projection/promotion/owner_rows/0/description'],
  'current_carriers':['ENT-0315'],
  'reason':'当前NOM-000753锚为1276P26，有效AY116的blood sword/Blood-Bane Sword是破峰取出、掌大血体、欢鸣入手并引归属感的兵器。当前owner却用786P60定义其accepted M2 artifact sense，首单元也为786。独立回读786P55–64：雷仙殿使者喝追魂后溃散鲜血化虚幻长剑，P60即被王林捏散为红雾；这不是1276取出的同一物证。英语同为blood sword不能抹掉对象差异。',
  'evidence':[{'path':s.PP,'pointer':'/item_records/64/exact_current_projection/item/context_anchor','exact_value':'SU-001276-P0026'},
              {'path':'build/cli-construction/m3-resume-natural-producers-20261007-ay/job-03/artifact-naming.md','locator':'line 116; full effective 753 chain; lines 124–125 distinguish 1652/1653'},
              {'path':'build/zh-critical.txt','sha256':'D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A','locator':'SU-000786-P0055–0064; SU-001276-P0021–0031','local_read_record':'specific-chinese-windows.json'}],
  'minimum_affected_scope':'仅ENT-0315当前绑定说明/首单元与753有效链同步；可由适格A要求同P出准确局部后继。本C不自行分编号、并物或修改中文研究。blood sword与明确后揭Blood-Bane Sword的名面及披露条件可保；1652于非诸剑、1653灰衣天运子血剑继续独立。',
  'not_a_request_for':'不以同名强造跨786/1276持有史，不重开全书同名搜索。'},
 {'finding_id':'C-F03','item_id':'NOM-002290','recommendation':'rework-required',
  'current_pointers':['/item_records/192/exact_current_projection/promotion/owner_rows/0/description'],
  'current_carriers':['ENT-1237'],
  'reason':'当前item.notes已经保白发者向清水质问及炎雷子叙旧的两条声源，owner.description仍写清水脱困后两次说明、白凡疗伤阵则在漩外、清水的脱困回忆相互补足。最新有效A明确拒绝这种声源/空间拼接：772P35–36是白发者对清水说封印之漩外，780P73–74是炎雷子述清水自封九份及白凡在其九大封印之上布阵。当前owner正用于交付，不能当历史before放过。',
  'evidence':[{'path':s.PP,'pointer':'/item_records/192/exact_current_projection/item/notes'},
              {'path':'data/nomenclature/batches/attempts/M3-artifacts-20261011-chinese-remaining/adjudication.md','locator':'D12 (line 24) and A06/A07 (line 32); full A read','scope':'A采用两声源纠正，拒绝旧空间短句；772P31–37与780P67–77为其实际复核范围'},
              {'path':'data/nomenclature/batches/attempts/M3-artifacts-20261011-chinese-remaining/C-review.md','locator':'D12；C当前字节建议在空间片段被有效A限定，不反盖较新A'}],
  'minimum_affected_scope':'仅同步ENT-1237当前description到已在同项notes生效的声源/方位边界，不强判两处漩为同一件或不同件，不画新空间图。Sealing Vortex主名及已有效A06/A07局部附件可保。',
  'not_a_request_for':'不修旧raw、source_line_exact、历史P/C/A或重开中文M2。'}
]
for f in findings:
    for ptr in f['current_pointers']:
        v=D
        for part in ptr.strip('/').split('/'): v=v[int(part)] if isinstance(v,list) else v[part]
    assert opinions[f['item_id']][0]=='rework-required'
write('findings.json',findings)

item_reviews=[]
for i,x in enumerate(D['item_records']):
    rec,reason=opinions[x['item_id']]
    p=x['exact_current_projection']; chain=x['effective_inherited_literary_chain']
    item_reviews.append({'item_id':x['item_id'],'item_subject_sha256':x['item_subject_sha256'],'recommendation':rec,'reason':reason,'reviewed_item_pointer':f'/item_records/{i}','reviewed_english_main':p['selection']['english_main'],'reviewed_strategy':next(c['strategy'] for c in p['rendering_candidates'] if c['rendering_id']==x['selected_rendering_id']),'current_anchor':p['item']['context_anchor'],'inherited_literary_locator':chain['selection_locator'],'effective_history_boundary':'reading-boundary.md','finding_ids':[f['finding_id'] for f in findings if f['item_id']==x['item_id']]})
counts=dict(collections.Counter(x['recommendation'] for x in item_reviews)); assert counts=={'accepted':313,'rework-required':3},counts
review={'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':D['batch_id'],'producer_receipt_id':'RCP-20261013-6016','producer_output_sha256':PSHA,'subject_sha256':D['subject_sha256'],'item_reviews':item_reviews,'counter_reviewer_task_id':TASK,'input_manifest_sha256':D['input_manifest_sha256'],'producer_path':s.PP,'review_status':'completed-independent-counter-review','recommendation_summary':counts,'findings':findings,'reading_boundary_path':'reading-boundary.md','identity_path':'identity.json','readable_review_path':'review.md','qa_path':'qa.json','receipt_boundary':'P6016实际稿已归档；C6017/A6018仅预留。本C未登记任何收据，未用缺登记伪造链。','acceptance_boundary':'accepted仅为此C对准确item subject的建议。最终处分由适格独立A给出；未接受整包、M3或未来版本。'}
write('counter-review.json',review)
buf=io.StringIO(newline=''); w=csv.writer(buf,delimiter='\t',lineterminator='\n')
w.writerow(['item_id','item_subject_sha256','recommendation','zh_form','english_main','reason','finding_ids'])
for x,rv in zip(D['item_records'],item_reviews):w.writerow([x['item_id'],x['item_subject_sha256'],rv['recommendation'],x['exact_current_projection']['item']['zh_form'],rv['reviewed_english_main'],rv['reason'],';'.join(rv['finding_ids'])])
(J/'item-opinions.tsv').write_text(buf.getvalue(),encoding='utf-8')

# Compile actual inputs. Opening/locking alone is never counted as full literary reading.
inputs={}
for l in (J/'access-log.jsonl').read_text(encoding='utf-8').splitlines():
    z=json.loads(l); inputs[z['path']]=z
audit=json.loads((J/'input-audit.json').read_text(encoding='utf-8'))
assert audit['status']=='pass'
for z in audit['checked_files']: inputs[z['path']]=z
extras=['AGENTS.md','data/governance/schema.md','docs/editorial/codex-governance.md','scripts/m3_m2_validation_reuse.py',
 'data/nomenclature/batches/attempts/M3-artifacts-20261011-chinese-partial/adjudication.md',
 'data/nomenclature/batches/attempts/M3-artifacts-20261011-chinese-remaining/adjudication.md',
 'build/native-construction/m3-p-species-artifacts-20261013/producer-preparation.md',
 'build/native-construction/m3-p-species-artifacts-20261013/strategy-supplement-20261013/producer-supplement.md',
 'build/native-construction/m3-p-species-artifacts-20261013/final-candidate-check-20261013/producer-candidate-check.md',
 'build/native-construction/m3-p-species-artifacts-20261013/final-standard-bounded-followup-20261013/handoff.md',
 'build/native-construction/m3-p-species-artifacts-20261013/final-standard-v7-check-20261013/handoff.md']
for p in extras:inputs.setdefault(p,record(p))
input_drift=[]
for p,z in inputs.items():
    now=record(p)
    if now!=z: input_drift.append({'locked':z,'now':now})
assert not input_drift,input_drift
write('input-locks.json',{'task_id':TASK,'path_base':'repository root .','purpose':'Exact files actually accessed or mechanically checked; reading-boundary.md distinguishes full literary reading, scoped inheritance, navigation and hash-only verification.','files':sorted(inputs.values(),key=lambda z:z['path']),'input_drift':input_drift,'external_access_record':'external-recheck.md','external_access_date':'2026-10-13'})

sys.path.insert(0,str(R)); spec=importlib.util.spec_from_file_location('review_qa_pipeline',R/'scripts/novel_pipeline.py'); pipe=importlib.util.module_from_spec(spec);sys.modules[spec.name]=pipe;spec.loader.exec_module(pipe)
errors=pipe._required_object_keys(review,pipe.M3_N2N4_REVIEW_REQUIRED_KEYS,label='M3 N2-N4 counter-review')
indexed=pipe._records_by_declared_item_set(review['item_reviews'],[x['item_id'] for x in D['item_records']],label='M3 review item_reviews',errors=errors)
for x in D['item_records']:
    i,rv=indexed[x['item_id']]; errors+=pipe._required_object_keys(rv,pipe.M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS,label=f'item_reviews[{i}]')
    if rv['item_subject_sha256']!=x['item_subject_sha256']:errors.append('item subject drift '+x['item_id'])
    if rv['recommendation'] not in {'accepted','rework-required','unresolved'}:errors.append('invalid recommendation '+x['item_id'])
    if not rv['reason'].strip(): errors.append('missing authored reason '+x['item_id'])
expected={'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':'M3-N2N4-20261011-ARTIFACTS','producer_receipt_id':'RCP-20261013-6016','producer_output_sha256':PSHA,'subject_sha256':'76D71EBE628344EEE0A52DF9AD467B2C404BAFCB21E747E57025D397A899C60F'}
for k,v in expected.items():
    if review.get(k)!=v: errors.append('root binding '+k)
assert record(s.PP)['sha256']==PSHA
assert record('scripts/novel_pipeline.py')==audit['pipeline_used']
qa={'task_id':TASK,'status':'pass' if not errors else 'failed','errors':errors,'producer_sha256':PSHA,'subject_sha256':D['subject_sha256'],'pipeline':audit['pipeline_used'],'validation_scope':'Existing M3 required-key functions, exact root contract, declared set, 316 exact item subjects and permitted recommendations; substantive authored reasons separately supplied. No fabricated receipt table.','item_count':len(item_reviews),'unique_item_count':len(indexed),'recommendation_counts':counts,'all_reasons_distinct':len({r['reason'] for r in item_reviews})==316,'finding_pointer_resolution_count':sum(len(f['current_pointers']) for f in findings),'input_lock_count':len(inputs),'input_drift':input_drift,'input_audit_status':audit['status'],'M2_guard_run':False,'full_registry_chain_validator_run':False,'formal_acceptance':False,'future_bytes_accepted':False,'limitations':['C6017/A6018 are reserved only. This QA cannot establish a completed three-task receipt chain.','M2 manifest bindings inherited and hash-checked; no claim to have rerun formal M2 guard.','Literary rework remains for 3 exact items despite format QA passing.']}
write('qa.json',qa); assert not errors,errors
print(json.dumps({'identity':TASK,'recommendations':counts,'qa':qa['status'],'inputs':len(inputs)},ensure_ascii=False))
