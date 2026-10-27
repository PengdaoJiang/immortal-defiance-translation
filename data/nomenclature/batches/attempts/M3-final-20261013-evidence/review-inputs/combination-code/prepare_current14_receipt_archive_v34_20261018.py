"""Bounded exact archive mappings and actual receipts; no literary decisions/guard."""
import argparse,copy,json,shutil,sys
from datetime import datetime,timezone
from pathlib import Path
from prepare_use_association import sha,js,tsv,save,savejl,rel,verify
from compose_scoped_candidate import write_tsv
from prepare_abilities_rework_v8 import files_lock
ROOT=Path(__file__).resolve().parents[3];W=Path(__file__).resolve().parent;TASK='/root/m3_final_combination_astra'
OUT=W/'current14-receipt-archive-v34-20261018';AT=W/'places-wanglin-A-mechanical-v34-20261018'
NAMES=ROOT/'build/native-construction/m3-p-names-titles-20261013/final-M2-v32-20261015'
PC=ROOT/'build/cli-construction/m3-final-m2-culture-species-producers-astra-20261015'
CR=ROOT/'build/cli-construction/m3-final-m2-places-wanglin-counter-astra-20261015/job-01'
V39=ROOT/'build/native-construction/root-m3-final-receipts-20261013/completed-receipts-v39.tsv'
PREFIX='M3-N2N4-20261011-';BASE='data/nomenclature/batches/attempts/'
CH={'places':('726DE1F72BDCA03B5673B30C6B25255ECFC6DAB56CCC6401FF3F3184043C2914','8AE5F375EB34BC5B86E0E0AA767A00B7A726699914D2C674940A348229750ABB'),'wanglin':('042B941CB6B52BC93849D60C51927CF36C4B70286FA8A747B99BEB2AED4577BA','917D3A624EFA13C3AA7B9ACF19E2D8B4A0CCA5DC00DCE573A4F9CB26A2BCBFE7')}
def ref(p):return {'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size}
def evidence_time(p):return datetime.fromtimestamp(p.stat().st_mtime,timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

def templates():
 assert not AT.exists();rows=tsv(V39);reservation=tsv(W/'all-scopes-v30/receipt-id-reservations-final-m2.tsv');inputs=[];packages=[]
 for name,(ch,cl) in CH.items():
  cp=CR/name/'counter-review.json';assert sha(cp)==ch and sha(CR/name/'output-locks.json')==cl;c=js(cp);p=ROOT/c['producer_output_path'];assert sha(p)==c['producer_output_sha256'];d=js(p)
  pr=next(r for r in rows if r['receipt_id']==c['producer_receipt_id']);assert pr['output_sha256']==sha(p);assert d['batch_id']==c['batch_id'] and d['subject_sha256']==c['subject_sha256'];assert d['input_manifest_sha256']==c['input_manifest_sha256']
  ci={r['item_id']:n for n,r in enumerate(c['item_reviews'])};assert set(ci)=={r['item_id'] for r in d['item_records']}
  cr=next(r for r in reservation if r['batch_id']==c['batch_id'] and r['role']=='counter-reviewer');ar=next(r for r in reservation if r['batch_id']==c['batch_id'] and r['role']=='adjudicator')
  items=[]
  for n,r in enumerate(d['item_records']):
   review=c['item_reviews'][ci[r['item_id']]];assert review['item_subject_sha256']==r['item_subject_sha256']
   items.append({'item_id':r['item_id'],'item_subject_sha256':r['item_subject_sha256'],'selected_rendering_id':r['selected_rendering_id'],'canonical_owner_id':r['exact_current_projection']['item']['canonical_owner_id'],'disposition':None,'reason':None,'current_P_pointer':'/item_records/'+str(n),'current_C_pointer':'/item_reviews/'+str(ci[r['item_id']]),'inherited_P_C_use_and_condition_references':{'producer_actual_uses_pointer':'/item_records/'+str(n)+'/actual_uses','counter_inheritance_reference':copy.deepcopy(review.get('inherited_adjudication_ref'))},'mechanical_status':'Identity/selection copied from actual locked P; no adjudication or reading claim has been made.'})
  template={'schema_version':1,'dossier_type':'m3-n2-n4-naming-adjudication','stage':'M3','batch_id':c['batch_id'],'producer_receipt_id':pr['receipt_id'],'review_receipt_id':cr['reserved_receipt_id'],'review_output_sha256':sha(cp),'producer_output_sha256':sha(p),'subject_sha256':d['subject_sha256'],'input_manifest_sha256':d['input_manifest_sha256'],'disposition':None,'item_adjudications':items,'adjudicator_task_id':None,'context_policy':None,'reading_scope':None,'overall_reason':None,'mechanical_template':{'task_id':TASK,'intended_actual_A_task_id':'/root/m3_final_places_wanglin_a_20261018','reserved_A_receipt_id_only':ar['reserved_receipt_id'],'not_an_A_output_or_signature':True,'instructions':'Use existing item_adjudications contract (not a new item_decisions schema). Actual A supplies its own disposition/reasons/read-scope/context declaration and freezes accurate output. Nulls are intentionally not acceptable as a final artifact. No accepted values or invented reading supplied.'},'current_locked_P':ref(p),'current_locked_C':ref(cp),'inherited_chain_from_actual_C':copy.deepcopy(c.get('inheritance_assets')),'complete_literary_evidence_archive':copy.deepcopy(c.get('complete_literary_evidence_archive'))}
  target=AT/name/'adjudication.template.json';save(target,template);packages.append({'batch':c['batch_id'],'items':len(items),'template':ref(target),'actual_P':ref(p),'actual_C':ref(cp),'reserved_A_receipt_id':ar['reserved_receipt_id']})
  for f in (p,cp,CR/name/'input-locks.json',CR/name/'output-locks.json'):inputs.append(ref(f))
 save(AT/'input-locks.json',{'scope':'Only exact P/C and their existing locks; no whole archive reread or public guard','files':inputs});save(AT/'handoff.json',{'mechanical_task_id':TASK,'packages':packages,'standard_contract_reference':'scripts/novel_pipeline.py M3_N2N4_ADJUDICATION_REQUIRED_KEYS and M3_N2N4_ITEM_ADJUDICATION_REQUIRED_KEYS','standard_contract_current_code':ref(ROOT/'scripts/novel_pipeline.py'),'all_dispositions_reason_read_scope_and_A_signature_unfilled':True,'no_receipts_or_acceptance_created':True});files_lock(AT);print(json.dumps({'template_root':rel(AT),'output_lock_sha256':sha(AT/'output-locks.json'),'handoff_sha256':sha(AT/'handoff.json')}),flush=True)

if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('mode',choices=('templates','archive'));args=a.parse_args();globals()[args.mode]()
