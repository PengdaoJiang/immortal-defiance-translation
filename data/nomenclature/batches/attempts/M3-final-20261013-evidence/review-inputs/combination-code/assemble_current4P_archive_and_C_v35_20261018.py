"""Four actual resumed P archive increment and unjudged standard C skeletons."""
import copy,json,shutil,sys
from pathlib import Path
from prepare_current14_receipt_archive_v34_20261018 import ROOT,W,TASK,ref,evidence_time,V39,PREFIX,BASE
from prepare_use_association import sha,sha_bytes,js,tsv,save,savejl,rel
from compose_scoped_candidate import write_tsv
from prepare_abilities_rework_v8 import files_lock
SOURCE=ROOT/'build/native-construction/m3-p-places-materials-20261013/final-M2-resumed-20261018'
OUT=W/'current4P-receipt-archive-v35-20261018';CT=OUT/'C-mechanical-templates'
HASHES={'0078':'40F771FC8945E16F997A1D27CB0EEEC772D1552B77771F20106C69B24C04E666','FORMATIONS':'BB457C31392A6ECAC447BF7488E28A1B57CC27CDB3C07E82703198732C12145B','MATERIALS':'A816DB5E09016434E7BA85CDB3104970909A2AD1AF0A2457EEC0BF8C4FB690F5','MEASURES':'F8119175B3B1BDAADAABBF99541C4DE607086F8E54E3B611E9194093558CBA6F'}

def main():
 assert not (OUT/'output-locks.json').exists();lp=SOURCE/'output-locks.json';assert sha(lp)=='92880379189A0FD16191B432CE46533279BF35A350A55AFA365FF3ED358D4421';assert sha(SOURCE/'handoff.md')=='C26936351F0C3B6A6736EEB931915A9FC9B12BD84C898D213E0F3B1AE544A207'
 v40=V39.with_name('completed-receipts-v40.tsv');assert sha(v40)=='A6C673BCBB3FA7ADA3BA10C40D4129D8EF169FC5F212AB9B3F0FDBCB9B285FEE';old=tsv(v40);assert len(old)==105;reservation={(r['batch_id'],r['role']):r for r in tsv(W/'all-scopes-v30/receipt-id-reservations-final-m2.tsv')};ids={r['receipt_id'] for r in old}
 known_context=next(r for r in old if r['receipt_id']=='RCP-20261015-7140');assert known_context['task_id']=='/root/m3_p_places_materials' and known_context['context_policy']=='full-context'
 candidate=OUT/'candidate-root';mappings=[];lock=js(lp)
 for entry in lock['files']+[ref(lp)]:
  p=ROOT/entry['path'];assert sha(p)==entry['sha256'];assert p.stat().st_size==entry['bytes'];rp=p.relative_to(SOURCE)
  if len(rp.parts)==2:
   name=rp.parts[0].upper();base=BASE+PREFIX+name+'.final-m2-20261015'
   target=base+'.producer.json' if p.name=='producer.json' else base+'/P-final-confirmation.md' if p.name=='confirmation.md' else base+'/producer-evidence/'+p.name
  else:target=BASE+PREFIX+'0078-FORMATIONS-MATERIALS-MEASURES.final-m2-20261018-producer-evidence/'+p.name
  dst=candidate/target;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst);assert sha(dst)==entry['sha256'];fp=ROOT/target;existing=sha(fp) if fp.is_file() else None;assert existing in (None,entry['sha256'])
  mappings.append({'source_path':rel(p),'source_sha256':sha(p),'candidate_local_path':rel(dst),'formal_target_path':target,'candidate_sha256':sha(dst),'bytes':p.stat().st_size,'formal_existing_sha256':existing,'root_action':'already-identical-do-not-overwrite' if existing else 'new-exact-byte-archive'})
 rows=[];templates=[];inputs=[]
 for name,h in HASHES.items():
  p=SOURCE/name.lower()/'producer.json';assert sha(p)==h;d=js(p);assert d['producer_task_id']=='/root/m3_p_places_materials';confirm=d['actual_producer_confirmation'];assert confirm['task_id']==d['producer_task_id']
  exact=ROOT/confirm['exact_mechanical_input']['path'];assert sha(exact)==confirm['exact_mechanical_input']['sha256'];basis=js(exact);assert (basis['subject_sha256'],basis['input_manifest_sha256'])==(d['subject_sha256'],d['input_manifest_sha256'])
  pr=reservation[(d['batch_id'],'producer')];cr=reservation[(d['batch_id'],'counter-reviewer')];assert pr['reserved_receipt_id'] not in ids
  row={'receipt_id':pr['reserved_receipt_id'],'task_id':d['producer_task_id'],'role':'producer','stage':'M3','scope_id':d['batch_id'],'input_sha256':d['input_manifest_sha256'],'output_path':pr['future_output_path'],'output_sha256':sha(p),'review_of_receipt_id':'','context_policy':known_context['context_policy'],'status':'completed','created_at':evidence_time(p),'notes':'Actual same native original P resumed and confirmed exact current final-M2 bytes; 0078 uses corrected v33, other3 v32. All governed values/uses and inherited limits retained. Full-context identity continues the same actual P. Frozen output last-write UTC records evidence creation; independent C/A pending.'};rows.append(row)
  chain=d['final_binding_and_inheritance']['actual_prior_receipts_not_new_signatures'];priorC=next(r for r in reversed(chain) if r['role']=='counter-reviewer');priorA=next(r for r in reversed(chain) if r['role']=='adjudicator');cp=ROOT/priorC['output_path'];ap=ROOT/priorA['output_path'];assert sha(cp)==priorC['output_sha256'] and sha(ap)==priorA['output_sha256'];a=js(ap)
  if cp.suffix=='.json':
   c=js(cp);cb={r['item_id']:{'path':rel(cp),'sha256':sha(cp),'pointer':'/item_reviews/'+str(n),'item_id':r['item_id'],'old_item_subject_sha256':r['item_subject_sha256']} for n,r in enumerate(c['item_reviews'])}
  else:
   # FORMATIONS actual C is deliberately a readable Markdown artifact, not a
   # nonexistent standard JSON. Point to each exact actual table row, never
   # manufacture a JSON pointer, item fingerprint or review record for it.
   cb={}
   for n,line in enumerate(cp.read_text(encoding='utf-8-sig').splitlines(),1):
    if line.startswith('|NOM-'):
     item_id=line.split('|')[1];assert item_id not in cb;cb[item_id]={'path':rel(cp),'sha256':sha(cp),'line_1_based':n,'exact_line_sha256':sha_bytes(line.encode('utf-8')),'item_id':item_id,'actual_format':'Readable original C per-item table; no standard JSON or per-item subject hash was emitted by that C.'}
  ab={r['item_id']:(n,r) for n,r in enumerate(a['item_adjudications'])};assert {r['item_id'] for r in d['item_records']}==set(cb)==set(ab)
  item_reviews=[]
  for n,r in enumerate(d['item_records']):
   ai,av=ab[r['item_id']]
   item_reviews.append({'item_id':r['item_id'],'item_subject_sha256':r['item_subject_sha256'],'recommendation':None,'reason':None,'current_P_pointer':'/item_records/'+str(n),'current_P_actual_uses_pointer':'/item_records/'+str(n)+'/actual_uses','current_selected_rendering_id':r['selected_rendering_id'],'inherited_exact_C_reference':cb[r['item_id']],'inherited_exact_A_reference':{'path':rel(ap),'sha256':sha(ap),'pointer':'/item_adjudications/'+str(ai),'item_id':r['item_id'],'old_item_subject_sha256':av['item_subject_sha256'],'actual_old_disposition':av['disposition']},'current_changed_governed_subject':r['item_id'] in d['final_binding_and_inheritance']['M3_subject_changed_item_ids'],'reading_claim':None})
  template={'schema_version':1,'dossier_type':'m3-n2-n4-naming-counter-review','stage':'M3','batch_id':d['batch_id'],'producer_receipt_id':pr['reserved_receipt_id'],'producer_output_sha256':sha(p),'subject_sha256':d['subject_sha256'],'input_manifest_sha256':d['input_manifest_sha256'],'item_reviews':item_reviews,'counter_reviewer_task_id':None,'context_policy':None,'recommendation':None,'reason':None,'reading_scope':None,'current_locked_P':ref(p),'current_P_confirmation':ref(ROOT/confirm['confirmation_path']),'current_P_input_lock':ref(ROOT/confirm['input_lock_path']),'current_input_manifest':copy.deepcopy(d['input_manifest']),'current_P_attachment_bindings':copy.deepcopy(d['attachments']),'complete_literary_evidence_archive':copy.deepcopy(d['complete_literary_evidence_archive']),'mechanical_template':{'task_id':TASK,'intended_actual_C_task_id':'/root/m3_final_four_repairs_c_20261018','reserved_counter_receipt_only':cr['reserved_receipt_id'],'not_a_review_or_reading_claim':True,'instructions':'Only actual locked P identities and previous C/A pointers are prefilled. Actual C writes its own recommendation/reasons/read scope/context and freezes accurate result. Prior rework-required or per-item acceptance is historical, never a prefilled current decision. Current-use-only changes also require the assigned bounded check even where subject is unchanged.'}}
  target=CT/name.lower()/'counter-review.template.json';save(target,template);templates.append({'batch_id':d['batch_id'],'items':len(item_reviews),'template':ref(target),'actual_P':ref(p),'prior_C':ref(cp),'prior_A':ref(ap),'reserved_counter_receipt_id':cr['reserved_receipt_id']});inputs.extend([ref(p),ref(SOURCE/name.lower()/'output-locks.json'),ref(cp),ref(ap)])
 rows.sort(key=lambda r:(r['created_at'],r['receipt_id']));rp=OUT/'completed-receipts-supplement-4P.tsv';write_tsv(rp,list(old[0]),rows)
 sys.path.insert(0,str(ROOT/'scripts'));from pipeline_governance import validate_task_receipts
 result=validate_task_receipts(rp,workspace_root=candidate);assert result['valid'] and result['receipt_count']==4 and result['accepted_chains']==0,result['errors']
 save(CT/'input-locks.json',{'files':inputs,'scope':'Exact new4P and existing directly named C/A only; no global archive reread or guard'});save(CT/'handoff.json',{'mechanical_task_id':TASK,'packages':templates,'total_items':260,'all_current_literary_decisions_reason_context_and_reading_unfilled':True,'no_current_C_or_A_receipt_created':True});files_lock(CT)
 savejl(OUT/'source-target-hash-manifest.jsonl',mappings);save(OUT/'handoff.json',{'mechanical_task_id':TASK,'candidate_root_absolute':str(candidate),'exact_source_delivery':ref(lp),'actual4P_receipts':ref(rp),'source_target_manifest':ref(OUT/'source-target-hash-manifest.jsonl'),'unique_mappings':len(mappings),'hash_differences':0,'supplement_only':True,'previous14_delivery_not_modified':True,'root_combined_preparation_expected_rows':109,'validation':{k:v for k,v in result.items() if k!='by_id'},'context_basis':{'same_actual_native_P_identity':known_context['task_id'],'established_full_context_actual_receipt':known_context['receipt_id'],'resumption_confirmed_by_current_P_and_root':True},'C_templates':ref(CT/'output-locks.json'),'timestamp_basis':'Each frozen primary output actual filesystem last-write UTC, not invented completion time','no_guard_or_formal_write_or_new_number':True,'remaining':'Root archives exact bytes and appends actual4P separately; root transfers templates to actual independent C. No future decisions or final54 transaction issuance.'});files_lock(OUT)
 print(json.dumps({'root':rel(OUT),'output_lock_sha256':sha(OUT/'output-locks.json'),'handoff_sha256':sha(OUT/'handoff.json'),'four_P_receipt_sha256':sha(rp),'C_template_lock_sha256':sha(CT/'output-locks.json'),'source_target_manifest_sha256':sha(OUT/'source-target-hash-manifest.jsonl'),'mapping_count':len(mappings)}),flush=True)

if __name__=='__main__':main()
