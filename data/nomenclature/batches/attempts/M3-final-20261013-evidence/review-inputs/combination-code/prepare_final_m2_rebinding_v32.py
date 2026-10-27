"""One final accepted-M2 binding; inherited literary bytes are not new signatures."""
import argparse,copy,json,re,shutil
from collections import defaultdict
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify
from compose_scoped_candidate import load_table,write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model

ROOT=Path(__file__).resolve().parents[3];W=Path(__file__).resolve().parent
TASK='/root/m3_final_combination_astra';PREFIX='M3-N2N4-20261011-'
PRE=W/'all-scopes-v29';CAND=W/'all-scopes-v30';PREP=W/'prepared-final-m2-v32';OUT=W/'standard-packages-final-m2-v32';AR=W/'evidence-archive-v36'
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
V38=ROOT/'build/native-construction/root-m3-final-receipts-20261013/completed-receipts-v38.tsv'
SNAP=ROOT/'data/editorial/m2-chinese-nomenclature-snapshot.json'
CODE='C1C084B790F4A75990EFA5B9AAC39B3918BD85D989605A63E6317FBB35F87750'
SNAPHASH='4D4DC08565F74F1E07C38214E16FADFD005F968DC0DD60CC5DE67DEEF9DD5418'
LOCKS=[(PRE/'output-locks.json','65116F756EC9D92FCA13E4CAF3E3F031551BCC69F4AB07C481F528DFEF10C477'),
 (W/'prepared-formations-measures-v29/output-locks.json','3040827F050CA727153285E2827243B44B2B486EC8D5BA519BD77B451EF3831B'),
 (W/'prepared-titles-0078-v30/output-locks.json','367DFB97ECFB441D6EA5EA30DF7EC7AC072DE14E83A894FDDB70131DEB682480'),
 (W/'prepared-materials-558-v31/output-locks.json','434A4909105CDC53A3ED7DDF83A8E0E123EB369733F71E0CE68D782A84C34107'),
 (W/'prepared-0079-seven-source-binding-v28/output-locks.json','972F54A0E7EFA5DFE04F928AA2CFE2E4AD5588F3B60D188B47824434F220B161')]
PREPARED={'FORMATIONS':W/'prepared-formations-measures-v29/formations','MEASURES':W/'prepared-formations-measures-v29/measures','TITLES':W/'prepared-titles-0078-v30/titles','0078':W/'prepared-titles-0078-v30/0078','MATERIALS':W/'prepared-materials-558-v31'}
CONTEXT={'ORGANIZATIONS':'M3-N2N4-20261011-ORGANIZATIONS.rework-01-20261015-adjudication/adjudication.json','CULTURE':'M3-N2N4-20261011-CULTURE-OTHER.rework-01-20261015-adjudication/CULTURE/adjudication.json','OTHER':'M3-N2N4-20261011-CULTURE-OTHER.rework-01-20261015-adjudication/OTHER/adjudication.json'}

def ref(p):return {'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size}
def copyto(p,dst):
 dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists():assert sha(dst)==sha(p),(str(dst),'conflicting candidate target')
 else:shutil.copyfile(p,dst)
def remap(value,mapping):
 if isinstance(value,str):return mapping.get(value,value)
 if isinstance(value,list):return [remap(v,mapping) for v in value]
 if isinstance(value,dict):return {k:remap(v,mapping) for k,v in value.items()}
 return value
def binding(path,formal=None):
 return {'formal_target_path':formal or path.relative_to(PREP/'installation-root').as_posix(),'candidate_local_path':rel(path),'sha256':sha(path),'bytes':path.stat().st_size}

def prepare():
 assert not CAND.exists() and not PREP.exists() and not AR.exists()
 assert sha(ROOT/'scripts/novel_pipeline.py')==CODE and sha(SNAP)==SNAPHASH
 assert sha(V38)=='2785BA33E6C5C1B3B020724A9B74045CC0DDC0CAFF19112108E05E61A94DDD56'
 inputs=[verify(p,h) for p,h in LOCKS]
 staged=tsv(V38);formal=tsv(ROOT/'data/governance/task-receipts.tsv');assert len(staged)==89 and len(formal)==3402
 latest={r['scope_id']:r for r in staged if r['role']=='producer' and r['scope_id'].startswith(PREFIX)};assert len(latest)==18
 names=sorted(b[len(PREFIX):] for b in latest);ids={r['receipt_id'] for r in staged+formal}
 reserved_old=[]
 for p in PRE.glob('*receipt*reservation*.tsv'):reserved_old+=tsv(p)
 ids.update(r['reserved_receipt_id'] for r in reserved_old)
 reservations=[]
 for n,name in enumerate(names):
  for offset,role,suffix in [(0,'producer','.producer.json'),(1,'counter-reviewer','-counter/counter-review.json'),(2,'adjudicator','-adjudication/adjudication.json')]:
   number=7101+3*n+offset;rid=f'RCP-20261015-{number}';assert not any(v.endswith('-'+str(number)) for v in ids)
   reservations.append({'batch_id':PREFIX+name,'role':role,'reserved_receipt_id':rid,'future_output_path':'data/nomenclature/batches/attempts/'+PREFIX+name+'.final-m2-20261015'+suffix,'reservation_only':'true','actual_task_id':''})
 dest=CAND/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',CAND/'installation-root')
 for p in PRE.glob('*.tsv'):copyto(p,CAND/p.name)
 copyto(PRE/'successor-id-allocation.jsonl',CAND/'successor-id-allocation.jsonl')
 write_tsv(CAND/'receipt-id-reservations-final-m2.tsv',list(reservations[0]),reservations)
 gov=jl(W/'canglong-2146-m2-install-ready-v3/applied-governance-119.jsonl');assert len(gov)==119
 for filename,key in [('chinese-origins.tsv','claim_id'),('name-analysis.tsv','name_analysis_id')]:
  cols,rows=load_table(dest/'nomenclature'/filename);by={r[key]:r for r in rows};formalby={r[key]:r for r in tsv(ROOT/'data/nomenclature'/filename)}
  for g in gov:
   if g['table']!=filename:continue
   r=by[g['id']];assert r[g['field']]==g['before'];assert formalby[g['id']][g['field']]==g['after'];r[g['field']]=g['after']
  write_tsv(dest/'nomenclature'/filename,cols,rows)
 manifest=js(ROOT/'data/nomenclature/manifest.json');screen=ROOT/manifest['screening_evidence']['path'];assert sha(screen)=='2627A97D64541BDCAA59F17388C73E2A29B94923A40E88F25859237C9098888E'
 shutil.copyfile(ROOT/'data/nomenclature/manifest.json',dest/'nomenclature/manifest.json');shutil.copyfile(screen,dest/'nomenclature/input-dispositions.json')
 merged=copy.deepcopy(formal);byreceipt={r['receipt_id']:r for r in merged};dedup=[]
 for r in staged:
  if r['receipt_id'] in byreceipt:assert byreceipt[r['receipt_id']]==r;dedup.append(r['receipt_id'])
  else:merged.append(copy.deepcopy(r));byreceipt[r['receipt_id']]=r
 assert set(dedup)=={'RCP-20261015-7004','RCP-20261015-7005','RCP-20261015-7006'}
 shutil.copyfile(ROOT/'data/governance/task-receipts.tsv',dest/'receipts.tsv')
 write_tsv(CAND/'historical-evidence-verification-receipts.tsv',list(formal[0]),merged)
 save(CAND/'accepted-M2-governance-and-registry-binding.json',{'snapshot':ref(SNAP),'manifest':ref(ROOT/'data/nomenclature/manifest.json'),'screening_actual_manifest_target':ref(screen),'applied_119_governance':ref(W/'canglong-2146-m2-install-ready-v3/applied-governance-119.jsonl'),'staged_actual_receipts':ref(V38),'formal_registry':ref(ROOT/'data/governance/task-receipts.tsv'),'deduplicated_real_receipts':dedup,'historical_evidence_verification_registry_rows':len(merged),'candidate_registry_formal_only_rows':len(formal),'new_reserved_receipts_not_inserted':True,'transaction_boundary':'Historical verification registry is NOT m3-assemble input. Final incoming must contain exactly54 actually completed current chain rows after real P/C/A; prior history lifecycle disposition/append is a separate root-controlled existing receipts-assemble operation. No future lifecycle completion or acceptance claimed.'})
 # One append-only archive: exact current actual P/C/A payloads and prior attachments.
 previous=W/'evidence-archive-v35/installation-root'/TARGET/'archive-index-v34.json';assert sha(previous)=='8C898474C9B2CAC2136474AE66F1261AE3A74CDF57BF53CF693B069291DCB6B0'
 idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[]
 def archive(p,expected=None):
  h=sha(p);assert expected is None or h==expected.upper(),str(p)
  if (rel(p),h) in known:return
  d=AR/'installation-root'/TARGET/'original-files-v35'/rel(p);copyto(p,d)
  r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(d),'formal_target_path':d.relative_to(AR/'installation-root').as_posix(),'role':'Exact actual locked predecessor/current bounded return; original author and context declaration retained, not a new signature','installed':False}
  idx['files'].append(r);known.add((rel(p),h));added.append(r)
 bundle_dirs=set()
 for r in staged:
  if r['scope_id'] not in latest:continue
  p=ROOT/r['output_path'];archive(p,r['output_sha256'])
  if r['role']!='producer':
   parent=p.parent
   if parent.name in ('CULTURE','OTHER','ALLUSIONS','TECHNIQUES') and (parent.parent/'output-locks.json').exists():parent=parent.parent
   bundle_dirs.add(parent)
 context_refs={}
 for name,path in CONTEXT.items():
  p=ROOT/'data/nomenclature/batches/attempts'/path;archive(p);context_refs[name]=ref(p);bundle_dirs.add(p.parent.parent if name!='ORGANIZATIONS' else p.parent)
 for directory in sorted(bundle_dirs):
  # Only already formally archived direct completed bundles, not recursive upstream history.
  for p in sorted(directory.rglob('*')):
   if p.is_file():archive(p)
 np,tables,owners,tb,sources=model(dest)
 formal_tables={n:tsv(ROOT/'data/nomenclature'/f'{n}.tsv') for n in ('items','forms','chinese-origins','name-analysis')};formal_owners={r['item_id']:r for r in formal_tables['items']}
 member=tsv(dest/'materialization/m3-package-membership-after-reservations.tsv');groups=defaultdict(set)
 for r in member:groups[r['package'].upper()].add(r['item_id'])
 reports=[];invariance=[];m2all={};m3all={};pending=[]
 for name in names:
  batch=PREFIX+name;pr=latest[batch];oldpath=ROOT/pr['output_path'];old=js(oldpath);assert sha(oldpath)==pr['output_sha256']
  oldby={r['item_id']:r for r in old['item_records']};records=copy.deepcopy(old['item_records']);prepdir=PREPARED.get(name)
  if prepdir:records=jl(prepdir/'prepared-item-records.jsonl')
  if name=='0079':
   replacements={r['item_id']:r['exact_current_item_record'] for r in jl(W/'prepared-0079-seven-source-binding-v28/seven-current-item-projections.jsonl')}
   records=[copy.deepcopy(replacements.get(r['item_id'],r)) for r in records]
  assert {r['item_id'] for r in records}==groups[name]
  base='data/nomenclature/batches/attempts/'+batch+'.final-m2-20261015';assets={};mapping={}
  for a in old['attachments']:
   p=ROOT/a['candidate_local_path'];assert sha(p)==a['sha256'];archive(p,a['sha256'])
   target=a['formal_target_path'];cp=PREP/'installation-root'/target;copyto(p,cp);assets[target]=binding(cp,target)
   assets[target]['inherited_from_actual_prior_P']=True
   if Path(target).name=='input-manifest.json':assets[target]['scope']='Historical prior input manifest only; current input manifest is the new final-m2 target.'
   if 'confirmation' in Path(target).name.lower():assets[target]['scope']='Historical actual prior confirmation; not a signature of this new candidate.'
  if prepdir:
   for p in sorted(prepdir.iterdir()):
    if not p.is_file() or p.name in ('prepared-item-records.jsonl','output-locks.json','qa.json'):continue
    target=base+'/'+p.name;cp=PREP/'installation-root'/target;copyto(p,cp);assets[target]=binding(cp,target);mapping[rel(p)]=target
    for a in old['attachments']:
     if Path(a['formal_target_path']).name==p.name:mapping[a['formal_target_path']]=target;mapping[a['candidate_local_path']]=target
  if name=='0079':
   for p in sorted((W/'prepared-0079-seven-source-binding-v28').iterdir()):
    if p.is_file():cp=PREP/'installation-root'/base/'seven-source-interface'/p.name;copyto(p,cp);assets[cp.relative_to(PREP/'installation-root').as_posix()]=binding(cp)
  changed=[];m2changed=[];governance_mirrors=[]
  for r in records:
   i=r['item_id'];x=r['exact_current_projection'];prior=oldby[i]
   for nr in x['name_analysis']:
    current=next(v for v in tables['name-analysis'] if v['name_analysis_id']==nr['name_analysis_id'])
    if nr['review_receipt_id']!=current['review_receipt_id']:
     assert (nr['review_receipt_id'],current['review_receipt_id'])==('RCP-20261011-5011','RCP-20261015-7005')
     governance_mirrors.append({'item_id':i,'name_analysis_id':nr['name_analysis_id'],'before':nr['review_receipt_id'],'after':current['review_receipt_id']});nr['review_receipt_id']=current['review_receipt_id']
   assert x['item']==owners[i],(name,i,'item projection')
   assert x['promotion']==np.m3_item_promotion_projection(i,item_owners=owners,termbase_tables=tb),(name,i,'promotion')
   for table,key in [('name-analysis','name_analysis'),('rendering-candidates','rendering_candidates'),('english-precedents','english_precedents')]:assert x[key]==[v for v in tables[table] if v['item_id']==i],(name,i,key)
   assert all(sources[v['source_id']]==v for v in x['linked_sources']),(name,i,'source metadata')
   assert {v['source_id'] for v in x['linked_sources']}=={v['source_id'] for v in x['english_precedents'] if v['source_id']}
   m2=np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables);assert m2==np.nomenclature_item_subject_sha256(i,'M2',item_owners=formal_owners,tables=formal_tables),(name,i,'formal M2')
   m3=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb);assert m3==r['item_subject_sha256'],(name,i,'prepared M3 subject')
   if m2!=prior['m2_item_subject_sha256']:m2changed.append(i)
   if m3!=prior['item_subject_sha256']:changed.append(i)
   r['m2_item_subject_sha256']=m2;m2all[i]=m2;m3all[i]=m3
   for key in ('actual_uses','n2_correspondence','n3_rendering_design','n4_system_review'):
    if key in r:r[key]=remap(r[key],mapping)
   invariance.append({'batch_id':batch,'item_id':i,'actual_prior_P_item_subject_sha256':prior['item_subject_sha256'],'current_item_subject_sha256':m3,'M3_subject_unchanged':m3==prior['item_subject_sha256'],'actual_prior_M2_item_subject_sha256':prior['m2_item_subject_sha256'],'current_M2_item_subject_sha256':m2,'actual_prior_P_path':rel(oldpath),'actual_prior_P_sha256':sha(oldpath)})
  # Preserve all old metadata under an explicitly historical boundary, never old current signature fields.
  historical={k:v for k,v in old.items() if k not in ('item_records','attachments','schema_version','dossier_type','stage','batch_id','input_manifest_sha256','subject_sha256')}
  chain=[copy.deepcopy(r) for r in staged if r['scope_id']==batch]
  change={'mechanical_task_id':TASK,'actual_prior_P':ref(oldpath),'actual_prior_receipts_not_new_signatures':chain,'M3_subject_changed_item_ids':changed,'M2_subject_changed_item_ids':m2changed,'M2_governance_mirrors':governance_mirrors,'prepared_current_scope':ref(prepdir/'prepared-item-records.jsonl') if prepdir else (ref(W/'prepared-0079-seven-source-binding-v28/seven-current-item-projections.jsonl') if name=='0079' else None),'current_asset_exact_path_resolution':mapping,'unchanged_valid_literary_reasoning_and_all_voice_conditions_directly_inherited':True,'current_confirmation_and_applicable_independent_responsibility_pending':True}
  if name in context_refs:change['existing_substantive_A_requires_current_full_context_responsibility']={'artifact':context_refs[name],'reason':'Actual isolated-context declaration is preserved; no accepted receipt was issued for this artifact. Current final binding chain must explicitly inherit its real judgment/read scope with actual full-context responsibility; no forged declaration or new whole-package literary research.'}
  cp=PREP/'installation-root'/base/'changes-and-inheritance.json';save(cp,change);assets[base+'/changes-and-inheritance.json']=binding(cp)
  doc={'schema_version':old['schema_version'],'dossier_type':old['dossier_type'],'stage':'M3','batch_id':batch,'input_manifest_sha256':None,'subject_sha256':np.canonical_payload_sha256([{'item_id':i,'item_subject_sha256':m3all[i]} for i in sorted(groups[name])]),'item_records':records,'candidate_state':'Unsigned exact final accepted-M2 binding; actual literary P confirmation and applicable C/A pending. Prior signatures are historical evidence only.','mechanical_preparation':{'task_id':TASK,'literary_authorship':False,'actual_P_pending':True,'expected_original_P_task_id':old.get('producer_task_id') if name in ('0078','0080','PERSONS','TITLES','ORGANIZATIONS','FORMATIONS','MATERIALS','MEASURES','PLACES','WANGLIN') else None,'culture_species_current_real_P_to_be_assigned_by_root':name in ('0079','ABILITIES','ARTIFACTS','SPECIES','ALLUSIONS','CULTURE','OTHER','TECHNIQUES')},'historical_predecessor_delivery_metadata_not_current_signature':historical,'final_binding_and_inheritance':change,'attachments':list(assets.values()),'reserved_receipts_only':[r for r in reservations if r['batch_id']==batch],'limits':'No future receipt, signature, acceptance, formal installation, M4 or translation. Unchanged accepted literary content is inherited, not reopened. Current controlled fields and full naming-use assets are bound exactly.'}
  pending.append((name,base,doc));reports.append({'batch':name,'batch_id':batch,'base':base,'member_count':len(records),'subject_sha256':doc['subject_sha256'],'M3_changed_item_ids':changed,'M2_changed_item_ids':m2changed,'actual_prior_P':ref(oldpath),'prepared_scope_path':rel(prepdir) if prepdir else None})
  print('Prepared exact current records and full inherited assets: '+name,flush=True)
 assert len(m2all)==3355 and [i for r in reports for i in r['M2_changed_item_ids']]==['NOM-002146']
 idx['predecessor_index']=ref(previous);idx['final_M2_binding_actual_chains']={'staged_actual_receipts':ref(V38),'new_added_files':len(added),'context_dependency_artifacts':context_refs,'scope':'Direct already completed P/C/A bundles and exact prior standard attachments; prior index reused, no recursive historical rereading or changed literary judgment.'}
 ap=AR/'installation-root'/TARGET/'archive-index-v35.json';save(ap,idx);save(AR/'qa.json',{'added_files':added,'script':ref(Path(__file__))});files_lock(AR)
 for name,base,doc in pending:
  doc['complete_literary_evidence_archive']={'formal_target_path':ap.relative_to(AR/'installation-root').as_posix(),'candidate_local_path':rel(ap),'sha256':sha(ap),'scope':'Append-only complete already-effective chain plus exact current direct additions; old authors/context preserved. Candidate-local is not installed.'}
  p=PREP/'installation-root'/(base+'.producer.json');save(p,doc)
  next(r for r in reports if r['batch']==name)['prepared_producer']=ref(p)
 savejl(PREP/'item-subject-inheritance.jsonl',invariance);save(PREP/'m2-item-subjects.json',m2all)
 save(PREP/'qa.json',{'mechanical_task_id':TASK,'packages':reports,'all3355_current_M2_subjects_equal_formal':True,'only_changed_M2_item':'NOM-002146','archive_index':ref(ap),'archive_output_lock':ref(AR/'output-locks.json'),'actual_guard_not_yet_run':True,'reserved_receipts':reservations,'input_locks':inputs})
 save(CAND/'qa-final-M2-binding.json',{'M2_snapshot':ref(SNAP),'all3355_M2_subjects_equal_current_formal':True,'candidate_registry_formal_only':len(formal),'separate_historical_verification_registry':len(merged),'no_final54_incoming_yet':True,'all_other_prior_M3_fields_and_raw_current_uses_inherited':True});files_lock(CAND);files_lock(PREP)
 print(json.dumps({'candidate_lock':sha(CAND/'output-locks.json'),'prepared_lock':sha(PREP/'output-locks.json'),'archive_lock':sha(AR/'output-locks.json'),'packages':len(reports),'reserved_receipts':'7101-7154; not issued'}),flush=True)

def standard():
 assert not OUT.exists();assert sha(SNAP)==SNAPHASH and sha(ROOT/'scripts/novel_pipeline.py')==CODE
 pl=verify(PREP/'output-locks.json',sha(PREP/'output-locks.json'));cl=verify(CAND/'output-locks.json',sha(CAND/'output-locks.json'));qa=js(PREP/'qa.json');specs=qa['packages'];m2=js(PREP/'m2-item-subjects.json');assert len(m2)==3355
 np,tables,owners,tb,sources=model(CAND/'candidate-root')
 from m3_m2_validation_reuse import M3M2GuardReadSet,assert_m3_m2_guard_dependencies_unchanged
 paths=[ROOT/'scripts'/x for x in ('novel_pipeline.py','pipeline_governance.py','m2_recall_projection.py','m2_recovery_successor.py','m3_m2_validation_reuse.py')]+[SNAP,ROOT/'data/governance/task-receipts.tsv',ROOT/'data/nomenclature/manifest.json',Path(__file__),V38]
 paths += [ROOT/r['path'] for lock in (pl,cl) for r in lock['files']]
 before={rel(p):sha(p) for p in paths};reads=M3M2GuardReadSet();first=specs[0];firstdoc=js(ROOT/first['prepared_producer']['path'])
 print('Starting one genuine public M2 acceptance guard: '+first['batch_id']+'; same synchronous call will bind all18/3355',flush=True)
 with reads:actual=np.m3_n2n4_batch_input_manifest_sha256(first['batch_id'],[r['item_id'] for r in firstdoc['item_records']],item_owners=owners,tables=tables)
 observed=reads.freeze();print('Genuine public guard returned '+actual,flush=True);snapshot=js(SNAP);shutil.copytree(PREP/'installation-root',OUT/'installation-root');reports=[]
 for s in specs:
  d=js(ROOT/s['prepared_producer']['path']);ids=sorted(r['item_id'] for r in d['item_records']);manifest={'schema_version':1,'stage':'M3','batch_id':s['batch_id'],'m2_snapshot_sha256':sha(SNAP),'m2_chinese_projection_sha256':snapshot['chinese_projection_sha256'],'item_inputs':[{'item_id':i,'m2_item_subject_sha256':m2[i]} for i in ids]}
  calculated=np.canonical_payload_sha256(manifest)
  if s==first:assert calculated==actual
  for r in d['item_records']:assert r['m2_item_subject_sha256']==m2[r['item_id']]
  d['input_manifest_sha256']=calculated;mp=OUT/'installation-root'/s['base']/'input-manifest.json';save(mp,manifest);d['input_manifest']={'formal_target_path':s['base']+'/input-manifest.json','candidate_local_path':rel(mp),'sha256':sha(mp),'canonical_payload_sha256':calculated}
  d['attachments'].append({'formal_target_path':s['base']+'/input-manifest.json','candidate_local_path':rel(mp),'sha256':sha(mp),'bytes':mp.stat().st_size})
  for a in d['attachments']:
   p=OUT/'installation-root'/a['formal_target_path'];assert sha(p)==a['sha256'];a['candidate_local_path']=rel(p)
  d['final_binding_and_inheritance']['guard_binding']={'mode':'Actual public guard for first package; exact pipeline canonical manifest projection for all other packages in this same synchronous preparation call only','first_batch':first['batch_id'],'actual_first_return':actual,'snapshot_sha256':sha(SNAP),'code_execution_sha256':CODE,'code_hash_is_not_part_of_canonical_input_manifest':True,'no_independent_acceptance_claimed_for_pure_projection':True}
  assert all(k not in d for k in ('producer_task_id','producer_confirmation','actual_producer_confirmation','status','context_policy'))
  p=OUT/'installation-root'/(s['base']+'.producer.json');save(p,d);assert np.M3_N2N4_PRODUCER_REQUIRED_KEYS<=d.keys()
  package_lock=OUT/(s['batch_id']+'.final-m2.output-locks.json');save(package_lock,{'scope':'Unsigned accurate current binding; old actual judgment directly inherited, no future signatures','files':[{'path':a['candidate_local_path'],'sha256':a['sha256'],'bytes':a['bytes'],'formal_target_path':a['formal_target_path']} for a in d['attachments']]+[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size,'formal_target_path':s['base']+'.producer.json'}]})
  reports.append({**s,'producer_path':rel(p),'producer_sha256':sha(p),'input_manifest_sha256':calculated,'package_lock_path':rel(package_lock),'package_lock_sha256':sha(package_lock),'producer_confirmed':False});print('Locked unsigned package '+s['batch']+' '+sha(package_lock),flush=True)
 assert_m3_m2_guard_dependencies_unchanged(observed);assert all(sha(ROOT/p)==h for p,h in before.items())
 save(OUT/'guard-and-input-binding.json',{'mechanical_task_id':TASK,'guard_mode':'One actual current public guard plus17 exact canonical manifest projections in the same synchronous call; no cache/proof minting or monkeypatch','actual_first_batch_id':first['batch_id'],'actual_function_return':actual,'before_and_after_locks':before,'actual_guard_observed_path_count':len(observed.dependencies),'actual_guard_glob_count':len(observed.glob_memberships),'actual_observed_dependencies_path_and_stat_only':observed.dependencies,'actual_observed_glob_memberships':observed.glob_memberships,'observed_dependencies_unchanged':True,'all3355_M2_subjects_equal_current_formal':True,'snapshot':ref(SNAP),'candidate_output_lock':ref(CAND/'output-locks.json'),'prepared_output_lock':ref(PREP/'output-locks.json'),'script':ref(Path(__file__)),'execution_proof_scope':'This completed synchronous C1C084 window only. Canonical M3 input manifest has no code hash; later compatible tooling does not itself change literary subjects.'})
 save(OUT/'qa.json',{'mechanical_task_id':TASK,'packages':reports,'archive_index':qa['archive_index'],'archive_output_lock':qa['archive_output_lock'],'reserved_receipts_only':qa['reserved_receipts'],'item_count':3355,'new_M2_snapshot_sha256':SNAPHASH,'full_acceptance_QA_not_claimed':True,'remaining':'Actual P confirms accurate current binding and changed governed values/uses; distinct C/A inherit unchanged valid judgments and resolve exact current responsibility, including ORG/CULTURE/OTHER full-context contract. Root alone controlled installation.'});files_lock(OUT)
 print(json.dumps({'output_lock_sha256':sha(OUT/'output-locks.json'),'guard_sha256':sha(OUT/'guard-and-input-binding.json'),'packages':18,'items':3355,'formal_input_window_work_complete':True}),flush=True)

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('mode',choices=('prepare','standard'));args=parser.parse_args();globals()[args.mode]()
