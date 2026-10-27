"""Only thirteen explicitly named C-delivery gaps; do not edit signed P bytes."""
import shutil,json
from pathlib import Path
from prepare_use_association import sha,js,save,rel
from prepare_abilities_rework_v8 import files_lock
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence';OUT=WORK/'evidence-archive-v17'

def main():
 assert not OUT.exists()
 previous=WORK/'evidence-archive-v16/installation-root'/TARGET/'archive-index-v15.json';assert sha(previous)=='133194822B412AD4C3AD7A008CCC113D0C789755BAEAC5ABD53814CB7493EF7F'
 culture=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.final-20261013-counter/evidence-bindings.json'
 species=ROOT/'data/nomenclature/batches/attempts/M3-N2N4-20261011-SPECIES.final-20261013-counter/interface-observations.json'
 cr=[r for r in js(culture) if 'archive_copy' in r and r['archive_copy'] is None];assert len(cr)==9
 sr=next(x for x in js(species)['observations'] if x['observation_id']=='O01')['files'];assert len(sr)==4
 idx=js(previous);known={(r['original_path'],r['sha256']) for r in idx['files']};added=[]
 def add(original,p,h,role):
  assert sha(p)==h
  if (original,h) in known:return
  dst=OUT/'installation-root'/TARGET/'original-files-v16'/original;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
  r={'original_path':original,'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(OUT/'installation-root').as_posix(),'role':role,'installed':False};idx['files'].append(r);known.add((original,h));added.append(r)
 for r in cr:
  p=ROOT/r['original_path'];supp=culture.parent/r['supplemental_copy_in_this_C_bundle'];assert sha(p)==sha(supp)==r['sha256']
  add(r['original_path'],p,r['sha256'],'CULTURE C explicitly named EF/EI direct literary/reading component; supplemental C copy byte-equal, no signed-P mutation')
 for r in sr:add(r['path'],ROOT/r['path'],r['sha256'],'SPECIES C O01 NOM631 U4 exact A reading/locking sidecar; no literary rework or old A reopening')
 for p in (culture,species):add(rel(p),p,sha(p),'Actual counter-reviewer delivery observation; authority and source of this bounded archive appendix')
 for r in idx['files']:assert sha(ROOT/r['candidate_local_path'])==r['sha256']
 idx['predecessor_index']={'path':rel(previous),'sha256':sha(previous)}
 idx['counter_named_delivery_appendix']={'mechanical_task_id':'/root/m3_final_combination_astra','culture_originals':cr,'species_O01_originals':sr,'all13_original_path_hash_pairs_reachable':True,'signed_P_references_and_bytes_unchanged':True,'current_subjects_and_shared_source_fields_unchanged':True,'scope':'13 specifically dispatched direct attachment gaps only, not recursive whole-history closure. Parent must carry this explicit appendix in final delivery without pretending signed P named future index bytes.'}
 out=OUT/'installation-root'/TARGET/'archive-index-v16.json';save(out,idx)
 save(OUT/'qa.json',{'source_observation_files':[{'path':rel(p),'sha256':sha(p)} for p in (culture,species)],'required_original_count':13,'added_files':added,'signed_P_bytes_not_written':True,'script_sha256':sha(Path(__file__))});files_lock(OUT)
 print(json.dumps({'output_lock_sha256':sha(OUT/'output-locks.json'),'index_sha256':sha(out),'new_files':len(added)}),flush=True)

if __name__=='__main__':main()
