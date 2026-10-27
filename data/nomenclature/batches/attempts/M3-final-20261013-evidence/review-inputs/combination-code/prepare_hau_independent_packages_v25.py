"""Prepare four independent HAU successors plus two exact OTHER owner repairs."""
import copy,json,re,shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify
from compose_scoped_candidate import load_table,write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
from prepare_hau_current_v21 import ROOT,W,TASK,BASES,AUTHOR_C,AUTHOR_S,AUTHOR_M,SOURCE
PRE=W/'all-scopes-v21';CL='AC2F48EAA8A8C2D00493763DE69F00F6E894050785746293048E8C2BB1F3A688';OUT=W/'all-scopes-v22';PREP=W/'prepared-hau-independent-packages-v25';AR=W/'evidence-archive-v26';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
OTHER=ROOT/'build/native-construction/m3-p-culture-techniques-20261013/literary-rework-20261013/other-fields.md';OH='11C0BDD4EE463428840AC07E8DCB6F976A3CF63923A9200AB4377668AD85B28C'
MATERIALS=W/'standard-package-materials-v15/installation-root/data/nomenclature/batches/attempts/M3-N2N4-20261011-MATERIALS.final-20261013.producer.json';MH='CA92D7BE9DC698DA8B9D4195F9D16039CBD41694DD140FA0662D521C211D43EF'
SPECS=[('SPECIES','rework-01-20261015',6116,AUTHOR_S),('ABILITIES','rework-02-20261015',6119,AUTHOR_S),('MATERIALS','final-20261013',None,AUTHOR_M),('OTHER','rework-01-20261015',6122,AUTHOR_C)]

def main():
 assert not any(p.exists() for p in (OUT,PREP,AR));verify(PRE/'output-locks.json',CL);assert sha(OTHER)==OH and sha(MATERIALS)==MH
 old={n:js(MATERIALS if n=='MATERIALS' else ROOT/BASES[n][0]) for n,_,_,_ in SPECS}
 for n,_,_,_ in SPECS:
  if n!='MATERIALS':assert sha(ROOT/BASES[n][0])==BASES[n][1]
 text=OTHER.read_text(encoding='utf-8-sig');ops=[]
 for line in text.splitlines():
  if not line.startswith('| NOM-'):continue
  cells=[s.strip() for s in line.strip('|').split('|')];i,owner,field=[s.strip() for s in cells[0].split('/')];b=cells[1][1:-1];a='' if cells[2]=='空串 `""`' else cells[2][1:-1];assert field=='en_forbidden';ops.append({'item_id':i,'owner_id':owner,'field':field,'before':b,'after':a,'producer_task_id':AUTHOR_C,'source_path':rel(OTHER),'source_sha256':OH})
 assert len(ops)==2;dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for p in PRE.iterdir():
  if p.is_file() and (p.suffix=='.tsv' or p.name=='successor-id-allocation.jsonl'):shutil.copyfile(p,OUT/p.name)
 cols,terms=load_table(dest/'termbase/terms.tsv');byterm={x['term_id']:x for x in terms}
 for o in ops:assert byterm[o['owner_id']][o['field']]==o['before'];byterm[o['owner_id']][o['field']]=o['after']
 write_tsv(dest/'termbase/terms.tsv',cols,terms);savejl(dest/'materialization/other-original-P-forbidden-operations.jsonl',ops)
 np,tables,owners,tb,sources=model(dest);_,pt,po,ptb,ps=model(PRE/'candidate-root');globalchanges=[]
 for i in owners:
  assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=po,tables=pt)
  b=np.nomenclature_item_subject_sha256(i,'M3',item_owners=po,tables=pt,research_source_metadata=ps,termbase_tables=ptb);a=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if b!=a:globalchanges.append({'item_id':i,'before':b,'after':a})
 assert {v['item_id'] for v in globalchanges}=={'NOM-001352','NOM-001526'}
 # Bounded append of actual inherited P/C/A bundles; no rewrite of their signatures.
 previous=W/'evidence-archive-v25/installation-root'/TARGET/'archive-index-v24.json';assert sha(previous)=='7C3809F0C00614A74E10E8C5E5C0282A90A454CD3E4607136F92ED2C1928A5BB';idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[];chain={};ads={}
 def add(p,h,role):
  assert sha(p)==h
  if (rel(p),h) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v25'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst);r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':role,'installed':False};idx['files'].append(r);known.add((rel(p),h));added.append(r)
 add(OTHER,OH,'Exact same-P OTHER two forbidden-field repair')
 for n,_,_,_ in SPECS:
  if n=='MATERIALS':continue
  path=ROOT/BASES[n][0];add(path,BASES[n][1],'Actual signed antecedent, not current signature');base=str(path)[:-len('.producer.json')];chain[n]=[]
  for suffix in ('-counter','-adjudication'):
   lock=Path(base+suffix)/'output-locks.json';check=verify(lock,sha(lock));chain[n].append(check);add(lock,sha(lock),'Actual immutable predecessor bundle lock')
   for v in check['files']:
    p=ROOT/v['path']
    if p.suffix not in ('.py','.ps1','.log') and p.name not in ('stdout.jsonl','prompt.txt','request.json'):add(p,v['sha256'],'Actual immutable predecessor P/C/A literary payload and direct provenance')
  ap=Path(base+'-adjudication')/'adjudication.json';ads[n]=(ap,js(ap))
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};idx['current_addition_scope']='Exact OTHER owner return and actual full bounded closed SPECIES/ABILITIES/OTHER review-adjudication bundles; unchanged previous literary dependencies retained.';archive=AR/'installation-root'/TARGET/'archive-index-v25.json';save(archive,idx);save(AR/'qa.json',{'added_files':added,'script_sha256':sha(Path(__file__))});files_lock(AR)
 known=[]
 for p in PRE.glob('receipt-id-reservations*.tsv'):known+=tsv(p)
 reservations=[];reports=[];enops=jl(dest/'materialization/hau-twelve-original-P-ENPR-operations.jsonl');sourceops=js(dest/'materialization/hau-shared-source-operations.json')
 for n,attempt,start,author in SPECS:
  original=old[n];doc=copy.deepcopy(original);batch='M3-N2N4-20261011-'+n;base='data/nomenclature/batches/attempts/'+batch+'.'+attempt;folder=PREP/'installation-root'/base;assets=[]
  for a in original['attachments']:
   src=ROOT/a['candidate_local_path'];assert sha(src)==a['sha256'];dst=PREP/'installation-root'/a['formal_target_path'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);assets.append({**a,'candidate_local_path':rel(dst)})
  folder.mkdir(parents=True,exist_ok=True);oldby={r['item_id']:r for r in original['item_records']};ids=sorted(oldby);changed=[]
  relevant=[o for o in enops if o['item_id'] in oldby];savejl(folder/'HAU-exact-ENPR-operations.jsonl',relevant);save(folder/'HAU-exact-shared-source-operations.json',sourceops);shutil.copyfile(dest/'materialization/hau-exact-source-requests-and-interface.json',folder/'HAU-full-original-P-requests-and-interface.json')
  if n=='OTHER':savejl(folder/'OTHER-exact-forbidden-operations.jsonl',ops)
  if start is not None:
   rsv=[]
   for offset,role,suffix in [(0,'producer','.producer.json'),(1,'counter-reviewer','-counter/counter-review.json'),(2,'adjudicator','-adjudication/adjudication.json')]:
    num=start+offset;rid=f'RCP-20261015-{num}';assert not any(r['receipt_id']==rid for r in tsv(ROOT/'data/governance/task-receipts.tsv'));assert not any(r['reserved_receipt_id'].endswith('-'+str(num)) for r in known+reservations);r={'batch_id':batch,'role':role,'reserved_receipt_id':rid,'future_output_path':base+suffix,'reservation_only':'true'};rsv.append(r);reservations.append(r)
   doc['reserved_receipts_only']=rsv
  for r in doc['item_records']:
   i=r['item_id'];before=copy.deepcopy(r);x=r['exact_current_projection'];assert x['item']==owners[i];assert r['m2_item_subject_sha256']==np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)
   prs=[v for v in tables['english-precedents'] if v['item_id']==i];promo=np.m3_item_promotion_projection(i,item_owners=owners,termbase_tables=tb);linked=[copy.deepcopy(sources[v['source_id']]) for v in x['linked_sources']]
   x['english_precedents']=prs;x['promotion']=promo;x['linked_sources']=linked
   h=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
   if h!=before['item_subject_sha256']:
    changed.append({'item_id':i,'before':before['item_subject_sha256'],'after':h});r['item_subject_sha256']=h;r['effective_original_P_current_return']={'producer_task_id':author,'HAU_consumer_operations_asset':base+'/HAU-exact-ENPR-operations.jsonl','HAU_shared_source_operations_asset':base+'/HAU-exact-shared-source-operations.json','OTHER_owner_operations_asset':base+'/OTHER-exact-forbidden-operations.jsonl' if n=='OTHER' else None,'old_actual_uses_conditions_and_other_current_fields_retained':True}
   else:assert r==before
  expected={'SPECIES':{'NOM-000190'},'ABILITIES':{'NOM-000048'},'MATERIALS':{'NOM-001525'},'OTHER':{'NOM-001352','NOM-001524','NOM-001526'}}[n];assert {r['item_id'] for r in changed}==expected
  if n in ads:
   ap,a=ads[n];inherit={'actual_prior_P_path':BASES[n][0],'actual_prior_P_sha256':BASES[n][1],'actual_A_path':rel(ap),'actual_A_sha256':sha(ap),'actual_A_disposition':a['disposition'],'full_item_dispositions':a['item_adjudications'],'unchanged_valid_substance_and_limits_inherited':True,'new_HAU_qualification_not_falsely_attributed_to_old_A':True,'old_chain_not_signature_for_current_bytes':True};save(folder/'actual-A-inheritance.json',inherit);doc['actual_prior_adjudication_inheritance']={k:v for k,v in inherit.items() if k!='full_item_dispositions'};doc['actual_prior_adjudication_inheritance']['full_item_dispositions_asset']=base+'/actual-A-inheritance.json'
  manifest=next(v for v in original['attachments'] if v['formal_target_path'].endswith('/input-manifest.json'));target=folder/'input-manifest.json';src=ROOT/manifest['candidate_local_path']
  if target.resolve()!=src.resolve():shutil.copyfile(src,target)
  for key in ('producer_task_id','producer_confirmation','actual_producer_confirmation','role','status'):doc.pop(key,None)
  historical={key:doc.pop(key) for key in ('safe_representation_successor','unchanged_subject_archive_successor','bounded_literary_archive_successor','current_use_only_successor','historical_current_use_and_archive_only_successor','exact_original_P_owner_successor') if key in doc};doc['historical_predecessor_delivery_metadata_not_current_signature']=historical
  doc['subject_sha256']=np.m3_n2n4_batch_subject_sha256(ids,item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb);doc['candidate_state']='unsigned exact same-original-P preparation; new guard and precise final confirmation pending';doc['mechanical_preparation']={'task_id':TASK,'literary_authorship':False,'intended_actual_producer_task_id':author,'final_producer_confirmed':False};doc['input_manifest']={**doc['input_manifest'],'formal_target_path':base+'/input-manifest.json'};doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v25.json','candidate_local_path':rel(archive),'sha256':sha(archive),'outcome':'Exact original-P and actual inherited closed-chain components plus prior full literary attachments retained. Candidate only, not installed or accepted.'};doc['current_original_P_rework_materialization']={'candidate_root_version':'all-scopes-v22','guard_not_yet_run':True,'changed_M3_items':changed,'full_current_projection_matches_candidate_tables':True,'all_actual_use_condition_shared_assets_unchanged':True}
  # Deduplicate attachments by formal path; unchanged old references remain reachable.
  bypath={a['formal_target_path']:a for a in assets}
  for p in folder.iterdir():bypath[p.relative_to(PREP/'installation-root').as_posix()]={'formal_target_path':p.relative_to(PREP/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size}
  doc['attachments']=list(bypath.values());pnew=PREP/'installation-root'/(base+'.producer.json');save(pnew,doc);reports.append({'batch':n,'batch_id':batch,'base':base,'member_count':len(ids),'prepared_producer_path':rel(pnew),'prepared_producer_sha256':sha(pnew),'subject_sha256':doc['subject_sha256'],'input_manifest_unmodified_not_new_guard':doc['input_manifest_sha256'],'changed_items':changed,'unchanged_item_records':len(ids)-len(changed),'reserved_receipts_only':doc['reserved_receipts_only']})
 write_tsv(OUT/'receipt-id-reservations-hau-successors.tsv',list(reservations[0]),reservations);save(OUT/'qa.json',{'only_two_new_OTHER_owner_fields':ops,'changed_M3_items_relative_v21':globalchanges,'all3355_M2_unchanged':True,'HAU_v21_and_all_current_uses_conditions_unchanged':True,'new_receipt_reservations_only':reservations,'guard_not_yet_run':True});save(OUT/'input-locks.json',{'previous_candidate_lock':CL,'OTHER_original_P_path':rel(OTHER),'OTHER_original_P_sha256':OH,'actual_closed_bundles':chain,'script_sha256':sha(Path(__file__))});files_lock(OUT);save(PREP/'qa.json',{'candidate_output_lock_sha256':sha(OUT/'output-locks.json'),'archive_output_lock_sha256':sha(AR/'output-locks.json'),'archive_index_sha256':sha(archive),'packages':reports,'guard_not_yet_run':True,'producer_confirmed':False});files_lock(PREP);print(json.dumps({'candidate_lock':sha(OUT/'output-locks.json'),'archive_lock':sha(AR/'output-locks.json'),'prepared_lock':sha(PREP/'output-locks.json'),'packages':reports}),flush=True)

if __name__=='__main__':main()
