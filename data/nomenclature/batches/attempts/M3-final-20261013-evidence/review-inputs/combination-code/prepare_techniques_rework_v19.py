"""Literal original-P TECHNIQUES field and two source-bound current conditions."""
import copy,json,re,shutil
from pathlib import Path
from prepare_use_association import sha,sha_bytes,js,jl,tsv,save,savejl,rel,verify,pointer
from compose_scoped_candidate import load_table,write_tsv
from prepare_abilities_rework_v8 import files_lock
from materials_owner_successor_v11 import model
ROOT=Path(__file__).resolve().parents[3];W=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra';AUTHOR='/root/m3_p_culture_techniques'
P=ROOT/'build/native-construction/m3-p-culture-techniques-20261013';NEW=P/'literary-rework-20261015/techniques-use-successor.md';NH='CAB461A9DF8817278165BFD35DA8B04A3BDBAD1D0083C4382610F1C637E17B88';PART=P/'literary-rework-20261013/techniques-partial.md';PH='E754658A2CE1F4AC4E663126278416580F8BF94C904CB16A2531FF4E7F2DC312'
BATCH='M3-N2N4-20261011-TECHNIQUES';BASE='data/nomenclature/batches/attempts/'+BATCH+'.rework-01-20261015';OLDP=ROOT/('data/nomenclature/batches/attempts/'+BATCH+'.final-20261013.producer.json');OH='51EEEA60290C2F1CEB057847EC2943C5759D31854241E7F35488A46B9823182C'
A=ROOT/'build/cli-construction/m3-final-culture-techniques-adjudication-astra-20261013/job-02';AH='60E8BC5E0B7CA6FF99BE15D22F675BC32ECA703C06033D41E3ED9361D00E97E6';C=ROOT/('data/nomenclature/batches/attempts/'+BATCH+'.final-20261013-counter')
PRE=W/'all-scopes-v18';OUT=W/'all-scopes-v19';AR=W/'evidence-archive-v23';TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'

def main():
 assert not OUT.exists() and not AR.exists();prior=verify(PRE/'output-locks.json','6506644AFC0D8E256FCD8960FA7AF3B665FA8B0B138053DBD266E5E561E97710')
 for p,h in [(NEW,NH),(PART,PH),(OLDP,OH),(A/'adjudication.json',AH)]:assert sha(p)==h
 old=js(OLDP);doc=copy.deepcopy(old);ad=js(A/'adjudication.json');assert len(old['item_records'])==445 and sum(r['disposition']=='accepted' for r in ad['item_adjudications'])==443
 locks=[verify(A/'output-locks.json',sha(A/'output-locks.json')),verify(C/'output-locks.json',sha(C/'output-locks.json'))]
 text=PART.read_text(encoding='utf-8-sig');m=re.search(r'## NOM-001361.*?before：`([^`]*)`\s*\nafter：`([^`]*)`',text,re.S);assert m;b,a=m.groups();ptr='/item_records/132/exact_current_projection/promotion/owner_rows/0/en_forbidden';obj,k=pointer(doc,ptr);assert obj[k]==b;obj[k]=a
 dest=OUT/'candidate-root';shutil.copytree(PRE/'candidate-root',dest);shutil.copytree(PRE/'installation-root',OUT/'installation-root')
 for p in PRE.iterdir():
  if p.is_file() and (p.suffix=='.tsv' or p.name=='successor-id-allocation.jsonl'):shutil.copyfile(p,OUT/p.name)
 cols,terms=load_table(dest/'termbase/terms.tsv');term=next(r for r in terms if r['term_id']=='TERM-0700');assert term['en_forbidden']==b;term['en_forbidden']=a;write_tsv(dest/'termbase/terms.tsv',cols,terms)
 field={'item_id':'NOM-001361','table':'termbase/terms.tsv','row_key':{'term_id':'TERM-0700'},'field':'en_forbidden','pointer':ptr,'before':b,'after':a,'original_P_path':rel(PART),'original_P_sha256':PH,'producer_task_id':AUTHOR,'actual_A_sha256':AH,'actual_A_finding':'F01'}
 text=NEW.read_text(encoding='utf-8-sig');mat=dest/'materialization';rows=jl(mat/'current-use-payloads.jsonl');index=jl(mat/'source-association-index.jsonl');raw=(mat/'raw-use/actual-use-payloads.jsonl').read_bytes().splitlines();indexby={r['source_key_sha256']:(n,r) for n,r in enumerate(index)};assets={Path(r['formal_target_path']).name:ROOT/r['candidate_local_path'] for r in old['attachments']};olduses=jl(assets['actual-use-current.jsonl']);assert sha(assets['actual-use-current.jsonl'])=='BF96F844707F2CE21718020A26877FEEAEE38C328E62739B3842D6FB9BC2B327';current=copy.deepcopy(olduses);ops=[]
 authority={'producer_task_id':AUTHOR,'original_P_path':rel(NEW),'original_P_sha256':NH,'actual_A_path':rel(A/'adjudication.json'),'actual_A_sha256':AH,'actual_A_finding':'F02','actual_A_task_id':ad['adjudicator_task_id'],'boundary':'This current condition follows the real 2026-10-13 A F02 and original-P successor. The prior delegated A, BZ source_row, quoted selection and their hashes remain historical; no old author is credited with this correction.'}
 specs=[('NOM-001557',613,36458,'3EA2AC07F9174CBC101F321873AE45D478EFE09CE8E4B23E9F908F8CA1F116E5','CA241F5D8341E34220D546DA37E48D7B8B8E1938F952AEE1272AB624B0BF103E'),('NOM-001667',653,36508,'1C46DCC7D30CDD543091D7C2525E80B1BD65F1A5E8F3A87FDBC6F8182CC04ADD','890881DA008D46BF19B17AA476F90EA05B46A4F2195CF0C439D194785485CFC1')]
 currentptr='/current_projection/payload/package_specific_actual_use_payload/effective_A_disposition_row/effective_local_limit'
 for no,(i,ln,agg,key,rawhash) in enumerate(specs,1):
  section=text.split('## '+str(no)+'. '+i,1)[1].split('\n## ',1)[0];m=re.search(r'before：`([^`]*)`\s*\nafter[^：]*：`([^`]*)`',section);assert m;b,a=m.groups();n,ix=indexby[key];assert n+1==agg and ix['raw_record_sha256']==rawhash==sha_bytes(raw[n]);u=current[ln-1];assert u['association']['source_key_sha256']==key and u['current_projection']==rows[n];obj,k=pointer(u,currentptr);assert obj[k]==b
  historical=copy.deepcopy(u['current_projection']['payload']['package_specific_actual_use_payload']['effective_A_disposition_row']);obj[k]=a;op={'item_id':i,'source_key_sha256':key,'raw_record_sha256':rawhash,'aggregate_line_1_based':agg,'old_standard_line_1_based':ln,'pointer':currentptr,'before':b,'after':a,'authority':authority};u['current_projection']['current_original_P_condition_successor']={'operation':op,'historical_effective_A_disposition_row':historical,'current_effective_A_disposition_row_is_successor_projection_not_old_source_quote':True};rows[n]=copy.deepcopy(u['current_projection']);ops.append(op)
  # Only the explicitly current field plus authority/before carrier changes.
  probe=copy.deepcopy(u);probe['current_projection'].pop('current_original_P_condition_successor');o,q=pointer(probe,currentptr);o[q]=b;assert probe==olduses[ln-1]
 savejl(mat/'current-use-payloads.jsonl',rows);savejl(mat/'techniques-rework-current-condition-operations.jsonl',ops);save(mat/'techniques-rework-owner-field-operation.json',field);shutil.copyfile(NEW,mat/'techniques-original-P-current-use-successor.md');shutil.copyfile(PART,mat/'techniques-original-P-fields.md')
 np,tables,owners,tb,sources=model(dest);_,pt,po,ptb,ps=model(PRE/'candidate-root');changes=[]
 for i in owners:
  assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=po,tables=pt)
  before=np.nomenclature_item_subject_sha256(i,'M3',item_owners=po,tables=pt,research_source_metadata=ps,termbase_tables=ptb);after=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if before!=after:changes.append({'item_id':i,'before':before,'after':after})
 assert len(changes)==1 and changes[0]['item_id']=='NOM-001361';assert sha(mat/'source-association-index.jsonl')==sha(PRE/'candidate-root/materialization/source-association-index.jsonl')
 for p in (mat/'raw-use').rglob('*'):
  if p.is_file():assert sha(p)==sha(PRE/'candidate-root'/p.relative_to(dest))
 reservations=[];known=[]
 for p in PRE.glob('receipt-id-reservations*.tsv'):known+=tsv(p)
 for number,role,suffix in [(6110,'producer','.producer.json'),(6111,'counter-reviewer','-counter/counter-review.json'),(6112,'adjudicator','-adjudication/adjudication.json')]:
  rid=f'RCP-20261015-{number}';assert not any(r['receipt_id']==rid for r in tsv(ROOT/'data/governance/task-receipts.tsv'));assert not any(r['reserved_receipt_id'].endswith('-'+str(number)) for r in known);reservations.append({'batch_id':BATCH,'role':role,'reserved_receipt_id':rid,'future_output_path':BASE+suffix,'reservation_only':'true'})
 write_tsv(OUT/'receipt-id-reservations-techniques-rework-01.tsv',list(reservations[0]),reservations)
 folder=OUT/'prepared-standard-root'/BASE;folder.mkdir(parents=True)
 for name,p in assets.items():
  if name!='P-final-confirmation.md':shutil.copyfile(p,folder/name)
 savejl(folder/'actual-use-current.jsonl',current)
 for name in ('techniques-rework-current-condition-operations.jsonl','techniques-rework-owner-field-operation.json','techniques-original-P-current-use-successor.md','techniques-original-P-fields.md'):shutil.copyfile(mat/name,folder/name)
 inheritance={'actual_prior_P_path':rel(OLDP),'actual_prior_P_sha256':OH,'actual_A_path':rel(A/'adjudication.json'),'actual_A_sha256':AH,'actual_A_disposition':ad['disposition'],'full_item_dispositions':ad['item_adjudications'],'443_adopted_dispositions_inherited_not_reopened':True,'old_closed_chain_not_signature_for_current_bytes':True};save(folder/'actual-A-inheritance.json',inheritance)
 oldby={r['item_id']:r for r in old['item_records']}
 for r in doc['item_records']:
  i=r['item_id'];h=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb)
  if i=='NOM-001361':r['item_subject_sha256']=h;r['effective_original_P_rework']=field
  elif i in ('NOM-001557','NOM-001667'):
   assert h==r['item_subject_sha256'];r['actual_uses']['current_use_asset']=BASE+'/actual-use-current.jsonl';r['actual_uses']['current_condition_successor_asset']=BASE+'/techniques-rework-current-condition-operations.jsonl';r['actual_uses']['current_condition_successor_source_key']=next(o['source_key_sha256'] for o in ops if o['item_id']==i);r['effective_original_P_current_condition_authority']=authority
  else:assert r==oldby[i] and h==r['item_subject_sha256']
 for key in ('producer_task_id','producer_confirmation','role','status'):doc.pop(key,None)
 doc['subject_sha256']=np.m3_n2n4_batch_subject_sha256(sorted(oldby),item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb);doc['candidate_state']='unsigned exact original-P TECHNIQUES rework-01; no new guard, final signature or acceptance';doc['mechanical_preparation']={'task_id':TASK,'literary_authorship':False,'intended_actual_producer_task_id':AUTHOR,'final_producer_confirmed':False};doc['reserved_receipts_only']=reservations;doc['actual_prior_adjudication_inheritance']={**{k:v for k,v in inheritance.items() if k!='full_item_dispositions'},'full_item_dispositions_asset':BASE+'/actual-A-inheritance.json'};doc['current_original_P_rework_materialization']={'one_owner_field':field,'two_current_condition_operations':ops,'candidate_root_version':'all-scopes-v19','guard_not_yet_run':True,'all445_main_names_and_M2_unchanged':True,'442_other_item_records_literal':True};save(OUT/'prepared-standard-root'/(BASE+'.producer.json'),doc)
 save(OUT/'qa.json',{'changed_M3_items':changes,'all3355_M2_unchanged':True,'owner_fields':1,'current_condition_fields':2,'current_record_count':len(current),'43723_raw_and_source_association_unchanged':True,'other43721_current_aggregate_records_unchanged':True,'442_other_item_records_literal':True,'old_C_A_raw_quotes_preserved':True,'guard_not_yet_run':True,'prepared_subject':doc['subject_sha256'],'receipt_reservations':reservations});save(OUT/'input-locks.json',{'previous':prior,'actual_closed_chain':locks,'exact_P_files':[{'path':rel(p),'sha256':sha(p)} for p in (NEW,PART,OLDP)],'script_sha256':sha(Path(__file__))});files_lock(OUT)
 previous=W/'evidence-archive-v22/installation-root'/TARGET/'archive-index-v21.json';assert sha(previous)=='5B075B069C4A67134D80C84275654622D66F90DFFC2A79D283E90A088C4F8A7C';idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[]
 def add(p,h):
  assert sha(p)==h
  if (rel(p),h) in known:return
  dst=AR/'installation-root'/TARGET/'original-files-v22'/rel(p);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst);r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(AR/'installation-root').as_posix(),'role':'Exact original-P TECHNIQUES rework or actual closed P/C/A component, original identity retained','installed':False};idx['files'].append(r);known.add((rel(p),h));added.append(r)
 for p in (NEW,PART,OLDP):add(p,sha(p))
 for lock in locks:
  add(ROOT/lock['path'],lock['sha256'])
  for r in lock['files']:
   p=ROOT/r['path']
   if p.suffix not in ('.py','.ps1','.log') and p.name not in ('stdout.jsonl','prompt.txt','request.json'):add(p,r['sha256'])
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)};idx['techniques_rework_scope']='Exact original-P two current condition successors and one en_forbidden field, with actual closed P/C/A full substantive components. Earlier valid bounded literary dependencies retained; no whole-history completeness claim.';ap=AR/'installation-root'/TARGET/'archive-index-v22.json';save(ap,idx);save(AR/'qa.json',{'added_files':added,'script_sha256':sha(Path(__file__))});files_lock(AR)
 print(json.dumps({'candidate_lock':sha(OUT/'output-locks.json'),'archive_lock':sha(AR/'output-locks.json'),'archive_index_sha256':sha(ap),'subject':doc['subject_sha256']}),flush=True)

if __name__=='__main__':main()
