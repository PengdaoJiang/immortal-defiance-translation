"""Finalize preparation-only paths and remove the actual old P signature."""
import copy,json,shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,save,rel,verify
from prepare_abilities_rework_v8 import files_lock
from prepare_techniques_rework_v19 import ROOT,W,BASE,OLDP,OH,TARGET
CAND=W/'all-scopes-v19';CL='5C3F13ED576A778E4BC81C534C8E887D8676D02238FD2AC5661578B34E783289';OUT=W/'prepared-techniques-rework-v23';AR=W/'evidence-archive-v23';AL='B99C3617FC1F26F8DC7B83CB9F900FFDB68185E2B95140AFFF76D95FD449D6F8'

def main():
 assert not OUT.exists();verify(CAND/'output-locks.json',CL);verify(AR/'output-locks.json',AL);assert sha(OLDP)==OH
 old=js(OLDP);doc=js(CAND/'prepared-standard-root'/(BASE+'.producer.json'));oldassets=[]
 for r in old['attachments']:
  src=ROOT/r['candidate_local_path'];assert sha(src)==r['sha256'];dst=OUT/'installation-root'/r['formal_target_path'];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);oldassets.append({**r,'candidate_local_path':rel(dst)})
 folder=OUT/'installation-root'/BASE;shutil.copytree(CAND/'prepared-standard-root'/BASE,folder)
 signature=doc.pop('actual_producer_confirmation');assert signature==old['actual_producer_confirmation']
 for k in ('producer_task_id','producer_confirmation','role','status'):assert k not in doc
 metadata={k:doc.pop(k) for k in ('safe_representation_successor','current_use_only_successor','bounded_literary_archive_successor') if k in doc};doc['historical_predecessor_delivery_metadata_not_current_signature']=metadata
 doc['signature_boundary']={'actual_old_P_path':rel(OLDP),'actual_old_P_sha256':OH,'actual_old_confirmation_preserved_only_in_predecessor':True,'unsigned_new_current_bytes':True,'same_original_P_must_confirm_exact_future_standard':True}
 doc['input_manifest']={**doc['input_manifest'],'formal_target_path':BASE+'/input-manifest.json'}
 archive=AR/'installation-root'/TARGET/'archive-index-v22.json';doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v22.json','candidate_local_path':rel(archive),'sha256':sha(archive),'outcome':'Version-appended actual closed TECHNIQUES P/C/A and exact original-P condition/field return. Original authorship/raw retained. Prepared candidate, not installed or accepted.'}
 doc['candidate_state']='unsigned preparation only; no actual old P confirmation applies to these bytes; real new guard and exact same-P final confirmation still pending'
 doc['attachments']=oldassets+[{'formal_target_path':p.relative_to(OUT/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())];pnew=OUT/'installation-root'/(BASE+'.producer.json');save(pnew,doc)
 needed=['build/cli-construction/m3-techniques-cultural-producers-20261007-bl/job-01/producer.md','build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03/selections.tsv','build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03/use-rules.md','build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-01/item-review.tsv','build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-01/counter-review.md','data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/adjudication.md','data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/dispositions.tsv','data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.final-20261013-counter/source-window-1.json'];catalog={(r['original_path'],r['sha256']):r for r in js(archive)['files']};verified=[]
 for p in needed:
  r=catalog[(p,sha(ROOT/p))];assert sha(ROOT/r['candidate_local_path'])==r['sha256'];verified.append(r)
 report={'unsigned_producer_path':rel(pnew),'unsigned_producer_sha256':sha(pnew),'subject_sha256':doc['subject_sha256'],'M2_input_manifest_unmodified_not_new_guard':doc['input_manifest_sha256'],'candidate_output_lock_sha256':CL,'archive_output_lock_sha256':AL,'archive_index_sha256':sha(archive),'old_actual_confirmation_removed_from_new_doc':True,'two_current_condition_after_values_materialized_not_sidecar_only':True,'current_records':len(jl(folder/'actual-use-current.jsonl')),'eight_direct_original_P_named_dependencies_verified':verified,'reserved_receipts_only':doc['reserved_receipts_only'],'guard_not_yet_run':True,'producer_confirmed':False,'supersedes_provisional_doc_only':rel(CAND/'prepared-standard-root'/(BASE+'.producer.json')),'script_sha256':sha(Path(__file__))};save(OUT/'qa.json',report);files_lock(OUT);print(json.dumps({'prepared_lock':sha(OUT/'output-locks.json'),'unsigned_producer_sha256':sha(pnew),'subject':doc['subject_sha256']}),flush=True)

if __name__=='__main__':main()
