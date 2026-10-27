"""Preserve the exact full EN03 source cited by retained MATERIALS D015."""
import shutil
from pathlib import Path
from prepare_use_association import sha,js,save,rel,verify
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence';OUT=WORK/'evidence-archive-v8'
def main():
 assert not OUT.exists()
 old=WORK/'evidence-archive-v7/installation-root'/TARGET/'archive-index-v6.json';assert sha(old)=='7640E1096B5D5FF573E1FF1C9637C319097EB2FC72BA55F54AF75D2834E546AE';index=js(old)
 p=ROOT/'build/cli-construction/m3-four-unfinished-english-streams-20261011-en/job-03/build/candidate-delivery/other-local-afters.jsonl';h='341758AA034FFA060EBE437949E369BB4DE0212ACA5698D12FAB12E2C6CE7CAA';assert sha(p)==h
 dst=OUT/'installation-root'/TARGET/'original-files-v7'/rel(p);dst.parent.mkdir(parents=True);shutil.copyfile(p,dst)
 index['files'].append({'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(OUT/'installation-root').as_posix(),'role':'Exact full EN03 source directly cited by original places P retained-correct-D015 record; adds reachability, no current use change','installed':False})
 index['predecessor_index']={'path':rel(old),'sha256':sha(old)};idx=OUT/'installation-root'/TARGET/'archive-index-v7.json';save(idx,index)
 save(OUT/'qa.json',{'mechanical_task_id':'/root/m3_final_combination_astra','one_explicit_original_source_added':rel(p),'sha256':h,'record_hash_not_treated_as_file_hash':True,'script_sha256':sha(Path(__file__)),'pending_other_scope_edges':'ARTIFACTS/SPECIES bounded original P supplement not yet received; no claim of their completion'})
 save(OUT/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(OUT.rglob('*')) if p.is_file()]})
 print({'archive_lock':sha(OUT/'output-locks.json'),'index_sha256':sha(idx)})
 # Only MATERIALS gets this new unsigned archive-reference successor. Other issued packages stay exact.
 src=WORK/'standard-packages-names-places-v8';verify(src/'output-locks.json','D04248685A23B36A0CB1EB9753A7AA46BA171091DD691B3C1A5E6B2CEDE42B19')
 out=WORK/'standard-package-materials-archive-v9';assert not out.exists();batch='M3-N2N4-20261011-MATERIALS';base='data/nomenclature/batches/attempts/'+batch+'.final-20261013';folder=out/'installation-root'/base
 shutil.copytree(src/'installation-root'/base,folder);oldp=src/'installation-root'/(base+'.producer.json');doc=js(oldp)
 for x in doc['attachments']:x['candidate_local_path']=rel(out/'installation-root'/x['formal_target_path'])
 doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v7.json','candidate_local_path':rel(idx),'sha256':sha(idx),'outcome':'Exact added full EN03 source; all earlier original literary bytes retained. Not final P, installed evidence or independent acceptance.'}
 doc['unchanged_subject_archive_successor']={'predecessor_producer_sha256':sha(oldp),'subject_and_manifest_unchanged':True,'no_new_M2_guard_claimed':True,'mechanical_task_id':'/root/m3_final_combination_astra'}
 pnew=out/'installation-root'/(base+'.producer.json');save(pnew,doc)
 report={'batch_id':batch,'producer_sha256':sha(pnew),'subject_sha256':doc['subject_sha256'],'input_manifest_sha256':doc['input_manifest_sha256'],'archive_index_sha256':sha(idx),'inherited_real_guard_path':rel(src/'guard-and-input-binding.json'),'inherited_real_guard_sha256':sha(src/'guard-and-input-binding.json'),'status':'unsigned original P exact-byte confirmation candidate, naming fields and uses unchanged'};save(out/'qa.json',report)
 plock=out/(batch+'.output-locks.json');save(plock,{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())+[pnew]]})
 save(out/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(out.rglob('*')) if p.is_file()]});print({'standard_lock':sha(out/'output-locks.json'),'package_lock':sha(plock),**report})
if __name__=='__main__':main()
