"""Serialize this C's authored judgments and apply existing format contracts.
No formal input/table/registry mutation; --freeze only locks this job's outputs.
"""
import sys
sys.dont_write_bytecode=True
import json,csv,importlib.util,re,collections
import review_reader as r

if (r.JOB/'output-locks.json').exists():
    raise SystemExit('Frozen review: no regeneration or alteration permitted.')

def dump(name,obj):
    (r.JOB/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n','utf-8')

with (r.JOB/'stdout.jsonl').open('r',encoding='utf-8') as f:event=json.loads(f.readline())
assert event=={'type':'thread.started','thread_id':'01a13436-53a3-7593-91fb-830692fabda6'}
cid=event['thread_id'];p=r.pj();P_SHA=r.sha((r.ROOT/r.P_PATH).read_bytes())
assert p['producer_task_id']=='/root/m3_p_species_artifacts'
dump('identity.json',{'task_id':cid,'role':'counter-reviewer','context_policy':'isolated-context','identity_evidence':{'path':r.JOB.relative_to(r.ROOT).as_posix()+'/stdout.jsonl','first_event':event,'whole_live_log_hashed':False},'producer_task_id':p['producer_task_id'],'reserved_receipt_id':'RCP-20261013-6044','receipt_written':False,'adjudicator_not_assumed':True,'scope':p['batch_id'],'host_assignment':'GPT-6 Astra/xhigh; model selection is host-owned, identity comes only from thread.started'})
opinions={f"NOM-{int(x['number']):06}":x['judgment'] for x in csv.DictReader((r.JOB/'judgments.tsv').read_text('utf-8').splitlines(),delimiter='\t')}
assert len(opinions)==106
index=next(i for i,x in enumerate(p['item_records']) if x['item_id']=='NOM-000190')
assert index==8
ep=p['item_records'][index]['exact_current_projection']
f01={'finding_id':'F01','item_id':'NOM-000190','recommendation':'rework-required','scope':'Current N2 source representation only; essence-soul main selection retained','producer_output_sha256':P_SHA,'current_fields':[],
     'effective_evidence':[],
     'reason':'Current negative-control wording does not cure the incorrect HAU title or unsupported full soul-vocabulary locator retained with verified status and a positive allowed_use. The inherited P explicitly withdrew that argumentative use, and independent C supported withdrawal.',
     'minimum_successor':'Have the actual P confirm a bounded successor for ENPR-000246 and its NOM-000190 source attachment: express the previously rejected argument as excluded historical comparison, withdraw the unsupported system locator/positive permission, retain the actual title and abstract/metadata-only access limit if displayed. Route any shared source-row correction through the sole combination outlet with its existing users checked. Do not replace essence-soul, add a source, change Chinese/M2, or rewrite frozen history.',
     'not_claimed':'This C does not say the row attests essence-soul as a whole term; its negative-control wording was read. No new web access, no judgement on an unread article, no blanket rejection of other sources.'}
for parent,fields in [('english_precedents/0',['precedent_id','source_id','english_form','status','locator','strengths','notes']),('linked_sources/0',['source_id','title','locator','accessed_at','allowed_use','notes'])]:
    arr,i=parent.split('/');row=ep[arr][int(i)]
    for field in fields:f01['current_fields'].append({'pointer':f'/item_records/{index}/exact_current_projection/{parent}/{field}','before':row[field]})
for name,locator in [('sources-inherited.md','line 18: explicit P refusal of the HAU soul-system argument'),('source-review.md','line 25: independent C supports withdrawal'),('adjudication.md','complete effective P/C acceptance with bounded source support')]:
    path='data/nomenclature/batches/attempts/M3-species-20261007-complete/'+name
    f01['effective_evidence'].append({'path':path,'sha256':r.sha((r.ROOT/path).read_bytes()),'locator':locator})
dump('findings.json',{'counter_reviewer_task_id':cid,'findings':[f01]})

# This is a delivery observation, not a replacement of the independent delivery lane.
idx=json.loads(r.read(p['complete_literary_evidence_archive']['candidate_local_path'],'exact index for bounded A-sidecar observation',p['complete_literary_evidence_archive']['sha256']))
archive_hashes={a['sha256'] for a in idx['files']}
observed=[]
for name in ['input-locks.json','reading-scope.md','read-anchors.json','handoff-locks.json']:
    path='data/nomenclature/batches/attempts/M3-spirit-interfaces-20261011-final/'+name
    t=r.read(path,'O01 A sidecar readability and index membership only' if name in ['read-anchors.json','handoff-locks.json'] else 'A actual read-boundary evidence as scoped in reading-scope.md')
    b=(r.ROOT/path).read_bytes();h=r.sha(b)
    observed.append({'path':path,'sha256':h,'bytes':len(b),'repository_original_readable':True,'same_sha_in_P_archive_index':h in archive_hashes})
assert all(not a['same_sha_in_P_archive_index'] for a in observed)
dump('interface-observations.json',{'counter_reviewer_task_id':cid,'observations':[{'observation_id':'O01','item_interface':'NOM-000631 only','category':'bounded-delivery-observation-not-a-new-literary-rework','archive_index_sha256':p['complete_literary_evidence_archive']['sha256'],'files':observed,'disposition':'Exact original files remain readable and were used with the scoped access stated. A main/use-adjudication/adoption-index and direct P/C are available. The existing end-to-end lane should verify how these A reading/locking sidecars stay reachable in final delivery, or carry their exact bytes at their actual paths. This C neither certifies final self-contained delivery nor treats index omission alone as a wrong name or reopens U4 adjudication.'}]})

item_reviews=[];md=['# SPECIES 106项独立逐项意见','',f'C `{cid}`；本表全部针对P `{P_SHA}`。accepted仅为建议，非接受。','']
for n,x in enumerate(p['item_records'],1):
    iid=x['item_id'];e=x['exact_current_projection'];selected=next(z for z in e['rendering_candidates'] if z['rendering_id']==x['selected_rendering_id'])
    rec={'item_id':iid,'item_subject_sha256':x['item_subject_sha256'],'recommendation':'rework-required' if iid=='NOM-000190' else 'accepted','selected_rendering_id':x['selected_rendering_id'],'english_form':selected['english_form'],'strategy':selected['strategy'],'current_projection_pointer':f'/item_records/{n-1}/exact_current_projection','review_reason':opinions[iid],'effective_chain':'Complete AC/AY/BH/A with explicit local-final and scoped U4 successors; see review.md and reading-scope.md for exact applicability. Unchanged inherited decisions do not become new authorship.','finding_ids':['F01'] if iid=='NOM-000190' else []}
    item_reviews.append(rec)
    md.extend([f"## {iid} {e['item']['zh_form']} — {selected['english_form']}",'',f"建议：{rec['recommendation']}；策略：{selected['strategy']}；受审主选：{x['selected_rendering_id']}。",'',opinions[iid],'',f"当前投影：`{rec['current_projection_pointer']}`；item_subject：`{x['item_subject_sha256']}`。",''])
review={'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':p['batch_id'],'producer_receipt_id':'RCP-20261013-6043','producer_output_sha256':P_SHA,'subject_sha256':p['subject_sha256'],'counter_reviewer_task_id':cid,'producer_task_id':p['producer_task_id'],'context_policy':'isolated-context','input_manifest_sha256':p['input_manifest_sha256'],'reserved_counter_review_receipt_id':'RCP-20261013-6044','overall_recommendation':'rework-required','recommendation_summary':{'accepted':105,'rework-required':1,'unresolved':0},'item_reviews':item_reviews,'finding_ids':['F01'],'delivery_observation_ids':['O01'],'readable_review':'review.md','reading_scope':'reading-scope.md','formal_acceptance':False,'registry_receipt_written':False,'future_successor_bytes_not_reviewed':True}
dump('counter-review.json',review);(r.JOB/'item-reviews.md').write_text('\n'.join(md),'utf-8')

# Record initial full-document reads in the lock ledger; do not redisplay them.
for path in ['AGENTS.md','data/cli-construction/m3-final-ready-counters-common-20261013.txt','data/governance/schema.md','docs/editorial/codex-governance.md','build/native-construction/m3-p-species-artifacts-20261013/producer-preparation.md','build/native-construction/m3-p-species-artifacts-20261013/strategy-supplement-20261013/producer-supplement.md','build/native-construction/m3-p-species-artifacts-20261013/final-standard-bounded-followup-20261013/handoff.md','build/native-construction/m3-p-species-artifacts-20261013/final-standard-v7-check-20261013/handoff.md']:
    r.read(path,'initial full read documented in reading-scope.md; hash backfill without repeated display')
critical='build/zh-critical.txt';r.read(critical,'whole-file hash only; new Chinese read from exact paragraph manifest','D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A')

pipeline_path=r.ROOT/'scripts/novel_pipeline.py'
before=r.sha(pipeline_path.read_bytes())
sys.path.insert(0,str(r.ROOT))
spec=importlib.util.spec_from_file_location('species_review_readonly_pipeline',pipeline_path)
np=importlib.util.module_from_spec(spec);sys.modules[spec.name]=np;spec.loader.exec_module(np)
errors=[]
errors.extend(np._required_object_keys(review,np.M3_N2N4_REVIEW_REQUIRED_KEYS,label='M3 counter-review'))
indexed=np._records_by_declared_item_set(review['item_reviews'],list(opinions),label='item_reviews',errors=errors)
for x in p['item_records']:
    _,z=indexed[x['item_id']]
    errors.extend(np._required_object_keys(z,np.M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS,label=x['item_id']))
    if z['item_subject_sha256']!=x['item_subject_sha256']:errors.append('item_subject mismatch '+x['item_id'])
    if z['recommendation'] not in {'accepted','rework-required','unresolved'}:errors.append('bad recommendation '+x['item_id'])
assert len(review['item_reviews'])==len(indexed)==106
aggregate=np.canonical_payload_sha256([{'item_id':x['item_id'],'item_subject_sha256':x['item_subject_sha256']} for x in sorted(p['item_records'],key=lambda x:x['item_id'])])
assert aggregate==p['subject_sha256'],aggregate
for field,expected in {'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':'M3-N2N4-20261011-SPECIES','producer_receipt_id':'RCP-20261013-6043','producer_output_sha256':'F8D6D5831BB2A1246D1131946888472C5560C47960A7CFE09346B2614C88A97F','subject_sha256':'332C52B8680678350AF76D2B5FF61CB12BB72163BDC3894E13E58D98C62FBF96'}.items():
    if review[field]!=expected:errors.append('root field mismatch '+field)
after=r.sha(pipeline_path.read_bytes());assert before==after
counts=dict(collections.Counter(x['recommendation'] for x in item_reviews))
new_windows=len((r.JOB/'new-chinese-windows.jsonl').read_text('utf-8').splitlines());assert new_windows==126
ledger=json.loads(r.LEDGER.read_text('utf-8'))
for row in ledger.values():
    path=r.ROOT/row['path'];b=path.read_bytes()
    assert r.sha(b)==row['sha256'] and len(b)==row['bytes'],('input drift',row['path'])
dump('input-locks.json',{'counter_reviewer_task_id':cid,'scope':p['batch_id'],'producer_output_sha256':P_SHA,'access_scope_contract':'reading-scope.md is authoritative; whole-file byte access is not full literary rereading','identity_event_locked_in':'identity.json','files':list(ledger.values())})
qa={'counter_reviewer_task_id':cid,'kind':'existing-contract-format-and-byte-QA-only','errors':errors,'schema_contract_path':'scripts/novel_pipeline.py','schema_contract_sha256':before,'existing_functions_used':['M3_N2N4_REVIEW_REQUIRED_KEYS','M3_N2N4_ITEM_REVIEW_REQUIRED_KEYS','_required_object_keys','_records_by_declared_item_set','canonical_payload_sha256'],'item_reviews':106,'unique_items':len(indexed),'recommendations':counts,'all_item_subjects_equal_exact_P':True,'aggregate_subject_recomputed_from_locked_P_item_subjects':aggregate,'item_subjects_recomputed_from_final_tables':False,'P_sha256':P_SHA,'critical_sha256':'D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A','new_Chinese_paragraphs':new_windows,'input_locks_rechecked':len(ledger),'formal_receipt_chain_validator_run':False,'M2_guard_run':False,'formal_tables_changed':False,'M3_acceptance':False,'explanation':'P is exact; its declared per-item subjects and canonical aggregate bind this C. No future tables or receipt chain are invented. Literary F01 is a real rework recommendation and does not count as a format error.'}
dump('qa.json',qa);assert not errors,errors
(r.JOB/'handoff.md').write_text(f'''# SPECIES 独立C交接

真实C：{cid}。仅M3-N2N4-20261011-SPECIES，准确P SHA {P_SHA}，预留C6044，未写正式收据。

106项完整逐项建议：105 accepted、1 rework-required（NOM-000190/F01）。精魂主名essence-soul保留；返修限HAU现行来源论证载体对既裁失效范围的表达。详见review.md及findings.json，不能用修主名代替。O01是631共享U4 A侧件的有界交付观察，原件可读，交既有独立交付通道核最终可达性，不另开文学裁判层。

标准成稿counter-review.json；完整逐项意见item-reviews.md；真实身份identity.json；实际阅读/继承范围reading-scope.md；输入锁input-locks.json；格式QA qa.json及输入/阅读视图QA。输出精确字节以output-locks.json为准。所有accepted仅为C建议；需要另一真实A处分。本C不签6045、M3接受、未见修复或最终全池交付。

原P/旧PCA和受审稿未改；所有新增文件只在本job。收据、唯一出口合成与正式写入仍由主任务负责。冻结后停止，不追改。
''','utf-8')
if '--freeze' in sys.argv:
    chosen=['identity.json','counter-review.json','item-reviews.md','judgments.tsv','review.md','reading-scope.md','findings.json','interface-observations.json','input-locks.json','read-inputs.json','qa.json','input-integrity-qa.json','reading-view-qa.json','new-chinese-windows.jsonl','navigation-map.json','projection-value-map.json','navigation-value-map.json','review_reader.py','verify_inputs.py','audit_views.py','finalize_review.py','handoff.md']
    for directory in ['projection-values','nav-prose','local-current','new-chinese','complete-counter-review','complete-decisions-final','complete-decisions-inherited','complete-form-review','complete-item-review','complete-producer','complete-producer-inherited','complete-reading-notes','complete-source-review','complete-sources-inherited','local-final-counter-review','local-final-external-notes','local-final-producer']:
        chosen.extend(f.relative_to(r.JOB).as_posix() for f in sorted((r.JOB/'read-views'/directory).glob('*.txt')))
    files=[]
    for name in chosen:
        b=(r.JOB/name).read_bytes();files.append({'path':name,'sha256':r.sha(b),'bytes':len(b)})
    dump('output-locks.json',{'counter_reviewer_task_id':cid,'status':'frozen-completed-independent-C-not-accepted','scope':p['batch_id'],'producer_sha256':P_SHA,'files':files,'self_hash_excluded':True,'host_files_not_outputs':['prompt.txt','request.json','stdout.jsonl','stderr.log','result.md']})
print(json.dumps({'status':'frozen' if '--freeze' in sys.argv else 'draft serialization and QA complete','C':cid,'recommendations':counts,'format_errors':errors,'input_files':len(ledger)},ensure_ascii=False))
