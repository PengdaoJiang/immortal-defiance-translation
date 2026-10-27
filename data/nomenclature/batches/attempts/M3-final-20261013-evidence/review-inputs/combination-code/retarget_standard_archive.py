"""Version an unchanged-subject standard package with an exact successor archive entrance."""
import argparse,shutil
from pathlib import Path
from prepare_use_association import sha,js,save,rel,verify
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--source',required=True);ap.add_argument('--source-lock',required=True);ap.add_argument('--archive-index',required=True);ap.add_argument('--output',required=True);a=ap.parse_args()
 src=WORK/a.source;out=WORK/a.output;assert not out.exists();verified=verify(src/'output-locks.json',a.source_lock);archive=ROOT/a.archive_index;archivehash=sha(archive)
 shutil.copytree(src/'installation-root',out/'installation-root')
 reports=[]
 for oldlock in sorted(src.glob('M3-*.output-locks.json')):
  batch=oldlock.name.removesuffix('.output-locks.json');base='data/nomenclature/batches/attempts/'+batch+'.final-20261013';path=out/'installation-root'/(base+'.producer.json');doc=js(path);subject=doc['subject_sha256'];manifest=doc['input_manifest_sha256']
  doc['complete_literary_evidence_archive']={'formal_target_path':archive.relative_to(archive.parents[6]).as_posix() if False else 'data/nomenclature/batches/attempts/M3-final-20261013-evidence/'+archive.name,'candidate_local_path':rel(archive),'sha256':archivehash,'outcome':'exact successor archive entrance; original literary identity and source bytes preserved; historical host-file notices are not substituted'}
  for x in doc['attachments']:
   p=out/'installation-root'/x['formal_target_path'];assert sha(p)==x['sha256'];x['candidate_local_path']=rel(p)
  doc['unchanged_subject_archive_successor']={'predecessor_package_lock':rel(oldlock),'predecessor_package_lock_sha256':sha(oldlock),'subject_and_manifest_unchanged':True,'new_M2_guard_claimed':False,'mechanical_task_id':'/root/m3_final_combination_astra','final_producer_confirmed':False}
  save(path,doc);files=sorted((out/'installation-root'/base).iterdir())+[path]
  lock=out/oldlock.name;save(lock,{'status':'original P exact-byte confirmation candidate, unchanged naming subject','predecessor_package_lock_sha256':sha(oldlock),'archive_index_sha256':archivehash,'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in files]})
  reports.append({'batch_id':batch,'package_lock_sha256':sha(lock),'producer_sha256':sha(path),'subject_sha256':subject,'input_manifest_sha256':manifest})
 shutil.copyfile(src/'guard-and-input-binding.json',out/'inherited-real-guard-and-input-binding.json')
 save(out/'qa.json',{'packages':reports,'real_guard_origin':rel(src/'guard-and-input-binding.json'),'subject_fields_unchanged':True,'no_guard_reuse_or_new_guard_claimed':True,'script_sha256':sha(Path(__file__)),'archive_index':{'path':rel(archive),'sha256':archivehash}})
 save(out/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(out.rglob('*')) if p.is_file()]})
 print({'output':rel(out),'lock':sha(out/'output-locks.json'),'packages':reports})
if __name__=='__main__':main()
