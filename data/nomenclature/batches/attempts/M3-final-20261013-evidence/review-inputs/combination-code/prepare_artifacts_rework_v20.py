"""Materialize six exact original-P ARTIFACTS locations; never sign or write formal data."""
import copy,json,re,shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify,pointer
from compose_scoped_candidate import load_table,write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];W=Path(__file__).resolve().parent
TASK='/root/m3_final_combination_astra';AUTHOR='/root/m3_p_species_artifacts'
P=ROOT/'build/native-construction/m3-p-species-artifacts-20261013/bounded-repairs-20261015'
PL='1A2EA393EDFDF067DA9906477368125CD664CC995BBA8B8BEA5069BB26E9AEDE';IL='0EF801DFC5C61B6833B3E83B24DDA952DD0DA9DF2E7454892BCC3CBEC0A5AA76'
PROSE=P/'artifacts-68-753-2290.md';PH='7E6FF47A72C7035A309F9D1A0494198AC1119AE41FF3CA0D08ABD9E3D986ECC3'
BATCH='M3-N2N4-20261011-ARTIFACTS';OLD='data/nomenclature/batches/attempts/'+BATCH+'.final-20261013';BASE='data/nomenclature/batches/attempts/'+BATCH+'.rework-01-20261015'
OLDP=ROOT/(OLD+'.producer.json');OH='E17D2F151A291AC4D15029E323C40CEB5ADC2771521BAE037C4D56F9312952B8'
A=ROOT/(OLD+'-adjudication');AH='95ACC74A7C4C6D7F9A983381790B62AD01FB8B73BBA6792EAB3C4844005F571D';C=ROOT/(OLD+'-counter')
PRE=W/'all-scopes-v19';CL='5C3F13ED576A778E4BC81C534C8E887D8676D02238FD2AC5661578B34E783289';OUT=W/'all-scopes-v20'
AR=W/'evidence-archive-v24';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence';PREP=W/'prepared-artifacts-rework-v24'

def main():
 assert not any(x.exists() for x in (OUT,AR,PREP))
 locks=[verify(PRE/'output-locks.json',CL),verify(P/'output-locks.json',PL),verify(P/'input-locks.json',IL)]
 assert sha(PROSE)==PH and sha(OLDP)==OH and sha(A/'adjudication.json')==AH
 old=js(OLDP);doc=copy.deepcopy(old);ad=js(A/'adjudication.json');assert len(old['item_records'])==316 and sum(x['disposition']=='accepted' for x in ad['item_adjudications'])==313
 chain=[verify(C/'output-locks.json',sha(C/'output-locks.json')),verify(A/'output-locks.json','E35A2455212C2ED1FF0B15103C49110FDB74FECF76821B41B6A7F51E80BFE602')]
 text=PROSE.read_text(encoding='utf-8-sig');full=json.loads(re.search(r'```json\s*(.*?)\s*```',text,re.S)[1]);assert full['precedent_id']=='ENPR-000101'
 # Extract exact author text, not an independently paraphrased repair.
 operations=[]
 def op(i,ptr,b,a,table,key,field):
  o,k=pointer(doc,ptr);assert o[k]==b,(ptr,o[k],b);o[k]=a
  operations.append({'item_id':i,'pointer':ptr,'before':b,'after':a,'table':table,'row_key':key,'field':field,'producer_task_id':AUTHOR,'original_P_path':rel(PROSE),'original_P_sha256':PH,'actual_A_path':rel(A/'adjudication.json'),'actual_A_sha256':AH})
 before=old['item_records'][5]['exact_current_projection']['english_precedents'][1]
 authored_before=dict(re.findall(r'^\| ([a-z_]+) \| (.*?) \|$',text,re.M))
 for field,value in full.items():
  if value!=before[field]:
   assert before[field]==authored_before[field],field
   op('NOM-000068','/item_records/5/exact_current_projection/english_precedents/1/'+field,before[field],value,'nomenclature/english-precedents.tsv',{'precedent_id':'ENPR-000101'},field)
 for heading,ptr,table,key,field in [
  ('### ENPR-000100.locator','/item_records/5/exact_current_projection/english_precedents/0/locator','nomenclature/english-precedents.tsv',{'precedent_id':'ENPR-000100'},'locator'),
  ('### SRC-M3-WARWICK-JADE.notes','/item_records/5/exact_current_projection/linked_sources/1/notes','research/sources.tsv',{'source_id':'SRC-M3-WARWICK-JADE'},'notes')]:
  section=text.split(heading,1)[1].split('\n## ',1)[0];m=re.search(r'before：`([^`]*)`\s*\nafter：`([^`]*)`',section);assert m;op('NOM-000068',ptr,*m.groups(),table,key,field)
 sec=text.split('## 2. NOM-000753',1)[1].split('\n## ',1)[0];m=re.search(r'before：`([^`]*)`\s*\nafter：`([^`]*)`',sec);assert m
 op('NOM-000753','/item_records/64/exact_current_projection/promotion/owner_rows/0/first_source_unit',*m.groups(),'termbase/entities.tsv',{'entity_id':'ENT-0315'},'first_source_unit')
 b=re.search(r'/description`\s*\nbefore：`([^`]*)`',sec)[1];a=re.search(r'^> (.*)$',sec,re.M)[1]
 op('NOM-000753','/item_records/64/exact_current_projection/promotion/owner_rows/0/description',b,a,'termbase/entities.tsv',{'entity_id':'ENT-0315'},'description')
 sec=text.split('## 3. NOM-002290',1)[1].split('\n## ',1)[0];quotes=re.findall(r'^> (.*)$',sec,re.M);assert len(quotes)==2
 op('NOM-002290','/item_records/192/exact_current_projection/promotion/owner_rows/0/description',*quotes,'termbase/entities.tsv',{'entity_id':'ENT-1237'},'description')
 assert len(operations)==13
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for p in PRE.iterdir():
  if p.is_file() and (p.suffix=='.tsv' or p.name=='successor-id-allocation.jsonl'):shutil.copyfile(p,OUT/p.name)
 for name in sorted({o['table'] for o in operations}):
  cols,rows=load_table(dest/name)
  for o in operations:
   if o['table']!=name:continue
   matches=[r for r in rows if all(r[k]==v for k,v in o['row_key'].items())];assert len(matches)==1;row=matches[0];assert row[o['field']]==o['before'];row[o['field']]=o['after']
  write_tsv(dest/name,cols,rows)
 mat=dest/'materialization';savejl(mat/'artifacts-original-P-field-operations.jsonl',operations);shutil.copyfile(PROSE,mat/'artifacts-original-P-six-locations.md')
 np,tables,owners,tb,sources=model(dest);_,pt,po,ptb,ps=model(PRE/'candidate-root');changed=[]
 consumers=[{'precedent_id':r['precedent_id'],'item_id':r['item_id']} for r in tables['english-precedents'] if r['source_id']=='SRC-M3-WARWICK-JADE'];assert consumers==[{'precedent_id':'ENPR-000100','item_id':'NOM-000068'}]
 for i in owners:
  assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=po,tables=pt)
  b=np.nomenclature_item_subject_sha256(i,'M3',item_owners=po,tables=pt,research_source_metadata=ps,termbase_tables=ptb);a=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if b!=a:changed.append({'item_id':i,'before':b,'after':a})
 assert {x['item_id'] for x in changed}=={'NOM-000068','NOM-000753','NOM-002290'}
 for p in (dest/'materialization').rglob('*'):
  prior=PRE/'candidate-root'/p.relative_to(dest)
  if p.is_file() and prior.exists():assert sha(p)==sha(prior)
 reservations=[];known=[]
 for p in PRE.glob('receipt-id-reservations*.tsv'):known+=tsv(p)
 for n,role,suffix in [(6113,'producer','.producer.json'),(6114,'counter-reviewer','-counter/counter-review.json'),(6115,'adjudicator','-adjudication/adjudication.json')]:
  rid=f'RCP-20261015-{n}';assert not any(r['receipt_id']==rid for r in tsv(ROOT/'data/governance/task-receipts.tsv'));assert not any(r['reserved_receipt_id'].endswith('-'+str(n)) for r in known)
  reservations.append({'batch_id':BATCH,'role':role,'reserved_receipt_id':rid,'future_output_path':BASE+suffix,'reservation_only':'true'})
 write_tsv(OUT/'receipt-id-reservations-artifacts-rework-01.tsv',list(reservations[0]),reservations)
 # Append bounded actual dependencies without recopying the existing archive.
 previous=W/'evidence-archive-v23/installation-root'/TARGET/'archive-index-v22.json';assert sha(previous)=='10E7CFC0A37A7F13DAFFC13CBBBAA64C6017C7AD9D673C75CA22F7DDD134CBA3';idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[]
 def add(p,h):
  assert sha(p)==h
  if (rel(p),h) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v23'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
  r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':'Exact same-P bounded return or actual inherited literary dependency; original authorship and access limits retained','installed':False};idx['files'].append(r);known.add((rel(p),h));added.append(r)
 for lock in locks[1:]+chain:
  add(ROOT/lock['path'],lock['sha256'])
  for r in lock['files']:
   p=ROOT/r['path']
   if r['path'].startswith(rel(W)+'/') or r['path'] in ('build/zh-critical.txt','build/manifests/paragraphs.jsonl'):continue
   if p.suffix not in ('.py','.ps1','.log') and p.name not in ('stdout.jsonl','prompt.txt','request.json'):add(p,r['sha256'])
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};idx['bounded_artifacts_rework']='Six original-P locations, actual closed ARTIFACTS P/C/A and the 57 exactly locked bounded input dependencies. Full raw history retained; no new whole-history or whole-book reading claim.';archive=AR/'installation-root'/TARGET/'archive-index-v23.json';save(archive,idx);save(AR/'qa.json',{'added_files':added,'script_sha256':sha(Path(__file__))});files_lock(AR)
 # Preserve every unchanged record and attachment at its original target.
 oldassets=[]
 for a in old['attachments']:
  src=ROOT/a['candidate_local_path'];assert sha(src)==a['sha256'];dst=PREP/'installation-root'/a['formal_target_path'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);oldassets.append({**a,'candidate_local_path':rel(dst)})
 folder=PREP/'installation-root'/BASE;folder.mkdir(parents=True)
 shutil.copyfile(PROSE,folder/'original-P-six-locations.md');savejl(folder/'exact-field-operations.jsonl',operations)
 inheritance={'actual_prior_P_path':rel(OLDP),'actual_prior_P_sha256':OH,'actual_A_path':rel(A/'adjudication.json'),'actual_A_sha256':AH,'actual_A_disposition':ad['disposition'],'full_item_dispositions':ad['item_adjudications'],'313_adopted_dispositions_inherited_not_reopened':True,'old_closed_chain_not_signature_for_current_bytes':True};save(folder/'actual-A-inheritance.json',inheritance)
 manifest=next(x for x in old['attachments'] if x['formal_target_path'].endswith('/input-manifest.json'));shutil.copyfile(ROOT/manifest['candidate_local_path'],folder/'input-manifest.json')
 oldby={r['item_id']:r for r in old['item_records']}
 for r in doc['item_records']:
  i=r['item_id'];h=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  assert r['m2_item_subject_sha256']==np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)
  if i in {x['item_id'] for x in changed}:r['item_subject_sha256']=h;r['effective_original_P_rework']={'operation_asset':BASE+'/exact-field-operations.jsonl','producer_task_id':AUTHOR,'original_P_sha256':PH,'actual_A_sha256':AH}
  else:assert r==oldby[i] and h==r['item_subject_sha256']
  x=r['exact_current_projection'];assert x['promotion']==np.m3_item_promotion_projection(i,item_owners=owners,termbase_tables=tb);assert x['english_precedents']==[v for v in tables['english-precedents'] if v['item_id']==i];assert all(v==sources[v['source_id']] for v in x['linked_sources'])
 for k in ('producer_task_id','producer_confirmation','actual_producer_confirmation','role','status'):doc.pop(k,None)
 historical={k:doc.pop(k) for k in ('safe_representation_successor','unchanged_subject_archive_successor') if k in doc};doc['historical_predecessor_delivery_metadata_not_current_signature']=historical
 doc['subject_sha256']=np.m3_n2n4_batch_subject_sha256(sorted(oldby),item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb);doc['candidate_state']='unsigned exact same-original-P ARTIFACTS preparation; no new guard, signature or acceptance';doc['mechanical_preparation']={'task_id':TASK,'literary_authorship':False,'intended_actual_producer_task_id':AUTHOR,'final_producer_confirmed':False};doc['reserved_receipts_only']=reservations;doc['actual_prior_adjudication_inheritance']={**{k:v for k,v in inheritance.items() if k!='full_item_dispositions'},'full_item_dispositions_asset':BASE+'/actual-A-inheritance.json'}
 doc['current_original_P_rework_materialization']={'operation_asset':BASE+'/exact-field-operations.jsonl','six_locations_thirteen_fields':True,'actual_use_conditional_shared_byte_unchanged':True,'Warwick_actual_ENPR_consumers':consumers,'candidate_root_version':'all-scopes-v20','guard_not_yet_run':True,'313_other_item_records_literal':True};doc['input_manifest']={**doc['input_manifest'],'formal_target_path':BASE+'/input-manifest.json'};doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v23.json','candidate_local_path':rel(archive),'sha256':sha(archive),'outcome':'Version-appended exact original-P and actual closed chain with bounded full literary attachments. Candidate only, not installed or accepted.'}
 doc['attachments']=oldassets+[{'formal_target_path':p.relative_to(PREP/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())];pnew=PREP/'installation-root'/(BASE+'.producer.json');save(pnew,doc)
 report={'mechanical_task_id':TASK,'original_P_output_lock':PL,'original_P_input_lock':IL,'six_locations':True,'field_operations':13,'changed_M3_items':changed,'all3355_M2_subjects_unchanged':True,'all_raw_current_use_conditions_and_shared_assets_unchanged':True,'313_other_item_records_literal':True,'Warwick_actual_ENPR_consumers':consumers,'guard_not_yet_run':True,'producer_confirmed':False,'prepared_producer_sha256':sha(pnew),'subject_sha256':doc['subject_sha256'],'M2_input_manifest_unmodified_not_new_guard':doc['input_manifest_sha256'],'receipt_reservations':reservations,'archive_output_lock_sha256':sha(AR/'output-locks.json'),'archive_index_sha256':sha(archive)}
 save(OUT/'qa.json',report);save(OUT/'input-locks.json',{'locks':locks,'actual_closed_chain':chain,'script_sha256':sha(Path(__file__))});files_lock(OUT);report['candidate_output_lock_sha256']=sha(OUT/'output-locks.json');save(PREP/'qa.json',report);files_lock(PREP);print(json.dumps({**report,'prepared_output_lock_sha256':sha(PREP/'output-locks.json')}),flush=True)

if __name__=='__main__':main()
