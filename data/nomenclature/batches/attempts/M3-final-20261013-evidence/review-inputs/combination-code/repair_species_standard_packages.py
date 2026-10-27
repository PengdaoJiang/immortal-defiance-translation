"""Apply the same P's exact current-use repair and restore seven named evidence edges."""
import copy, json, shutil
from pathlib import Path
from prepare_use_association import sha,js,jl,save,savejl,rel,verify,pointer

ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
SP=ROOT/'build/native-construction/m3-p-species-artifacts-20261013'
OLD=WORK/'standard-packages-culture-species-v1';OUT=WORK/'standard-packages-species-repair-v3'
BA='build/cli-construction/m3-0079-literary-fields-producer-20261007-ba/job-01/'
BF='build/cli-construction/m3-ready-independent-counters-20261007-bf/'
ADDITIONS={
 BA+'effective-representation.json':'1C21798770C8064B4AB0DE3CDBB589BD5E498400386954F6849EDB8D7DDAF3CD',
 BA+'handoff-locks.json':'789A8E27F4CB35097B1369C9E7995AEEE18DC46A97198B04A70B6E1066140DEA',
 BF+'job-03/counter-review.md':'5C6365E02901D074919C5D526ED0EB911D8A7CA652D4BEEFA48C6D08890685D3',
 BF+'job-03/handoff-locks.json':'ADD6BDBF0C22B75C02E9BCDA1D18579FA9AC261FA88B335E634643011B9E6079',
 BF+'job-02/counter-review.md':'6E5D2D9776D1986E026CF0F469D5087AB011DA038962D7A03C0779698920809E',
 BF+'job-02/form-review.md':'F2B369B4B0CAD02BE12BF132029E0EDB8A74FB16F9BE45AFB6C2CEA49708A28F',
 BF+'job-02/n2-counter-evidence.md':'1082CB4394B26F9868AEBAFC5987731CB7291908A46BACDC8BA9BB9732D9BFEA'}

def main():
 assert not OUT.exists()
 repair=SP/'final-standard-0079-20261013';verify(repair/'output-locks.json','ED88F83A3FDE464EF2E87B4183015452FBC3B07D3CC8B6C1B6C5F996FFFCEBC4')
 delta=js(repair/'current-use-delta.json');assert sha(repair/'current-use-delta.json')=='14A57BD6C6FAF185533AE2112E9EF78007DFAF0FD45C72FF1C38A97439A7D588'
 archivepath=WORK/'evidence-archive-v1/installation-root'/TARGET/'archive-index.json';archive=js(archivepath)
 assert sha(archivepath)=='F7F9DBFB079F8ED85F5620101C27D695A39675F03199E27D3D83E5B2C7BBE6D4'
 added=[]
 for raw,h in ADDITIONS.items():
  src=ROOT/raw;assert sha(src)==h
  dst=OUT/'installation-root'/TARGET/'original-files'/raw;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
  added.append({'original_path':raw,'sha256':h,'bytes':src.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(OUT/'installation-root').as_posix(),'role':'exact effective A-locked original evidence; restored archive entrance, no new review','installed':False})
 for folder in (repair,SP/'final-standard-abilities-20261013'):
  for src in sorted(folder.iterdir()):
   if not src.is_file():continue
   dst=OUT/'installation-root'/TARGET/'same-P-final-confirmation-repairs'/folder.name/src.name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
   added.append({'original_path':rel(src),'sha256':sha(src),'bytes':src.stat().st_size,'candidate_local_path':rel(dst),'formal_target_path':dst.relative_to(OUT/'installation-root').as_posix(),'role':'actual same-P precise standard-package repair, not final acceptance','installed':False})
 archive['files']+=added;archive['predecessor_index']={'path':rel(archivepath),'sha256':sha(archivepath)}
 idx=OUT/'installation-root'/TARGET/'archive-index-v2.json';save(idx,archive)
 # Bound the follow-through to the exact BA effective representation explicitly named by P.
 refs=[]
 def walk(x):
  if isinstance(x,dict):
   if isinstance(x.get('path'),str) and isinstance(x.get('sha256'),str):refs.append((x['path'],x['sha256']))
   for v in x.values():walk(v)
  elif isinstance(x,list):
   for v in x:walk(v)
 walk(js(ROOT/(BA+'effective-representation.json')))
 archived={(x['original_path'],x['sha256']) for x in archive['files']}
 missing=[{'path':p,'sha256':h} for p,h in refs if (p,h) not in archived and not any(x['sha256']==h for x in archive['files'])]
 reports=[];applied=[]
 for package,lockhash in [('0079','6A7610595F253CC6F54CAF7D24DA55FFEDA4C5C4195EED2D129CF5445B91ED84'),('ABILITIES','810561D113E3B9B66262DF63783D86E1C2A8A85C43D4077027F469D06A98408B')]:
  batch='M3-N2N4-20261011-'+package;verify(OLD/(batch+'.output-locks.json'),lockhash)
  base='data/nomenclature/batches/attempts/'+batch+'.final-20261013';srcfolder=OLD/'installation-root'/base;folder=OUT/'installation-root'/base;shutil.copytree(srcfolder,folder)
  docpath=OLD/'installation-root'/(base+'.producer.json');doc=js(docpath);item_before=copy.deepcopy(doc['item_records'])
  if package=='0079':
   p=folder/'actual-use-current.jsonl';assert sha(p)==delta['source_sha256'];rows=jl(p)
   for group in delta['groups']:
    for t in group['targets']:
     row=rows[t['file_line_1based']-1];assert row['association']['source_key_sha256']==t['source_key_sha256'];assert row['association']['aggregate_line_1_based']==t['aggregate_line_1based']
     obj,k=pointer(row,group['field']);assert obj[k]==group['before'],(t,group['field']);obj[k]=group['after']
     applied.append({'aggregate_line_1_based':t['aggregate_line_1based'],'source_key_sha256':t['source_key_sha256'],'json_pointer':group['field'].removeprefix('/current_projection'),'before':group['before'],'after':group['after'],'item_id':group['item_id'],'source_delta_sha256':sha(repair/'current-use-delta.json'),'producer_task_id':delta['producer_task_id']})
   savejl(p,rows)
  doc['attachments']=[{'formal_target_path':p.relative_to(OUT/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())]
  doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v2.json','candidate_local_path':rel(idx),'sha256':sha(idx),'outcome':'candidate archive index with seven P-identified effective-chain files restored; historical authors and bytes unchanged'}
  doc['same_P_standard_repair']={'predecessor_producer_path':rel(docpath),'predecessor_producer_sha256':sha(docpath),'naming_item_records_unchanged':True,'input_manifest_unchanged':True,'subject_unchanged':True,'new_M2_guard_claimed':False,'raw_history_unchanged':True,'final_producer_confirmed':False}
  assert doc['item_records']==item_before
  path=OUT/'installation-root'/(base+'.producer.json');save(path,doc)
  files=sorted(folder.iterdir())+[path,idx]+[ROOT/x['candidate_local_path'] for x in added]
  lock=OUT/(batch+'.output-locks.json');save(lock,{'status':'exact same-P repair candidate, unsigned','mechanical_task_id':'/root/m3_final_combination_astra','files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in files]})
  reports.append({'batch_id':batch,'package_lock_sha256':sha(lock),'producer_sha256':sha(path),'subject_sha256':doc['subject_sha256'],'input_manifest_sha256':doc['input_manifest_sha256']})
 assert len(applied)==542 and len({x['source_key_sha256'] for x in applied})==365
 savejl(OUT/'applied-current-use-deltas.jsonl',applied)
 save(OUT/'qa.json',{'packages':reports,'exact_current_field_operations':len(applied),'affected_source_records':365,'seven_required_archive_files_added':7,'BA_explicit_representation_references_checked':len(refs),'unresolved_bounded_reference_edges':missing,'script_sha256':sha(Path(__file__))})
 save(OUT/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(OUT.rglob('*')) if p.is_file()]})
 print(json.dumps({'output':rel(OUT),'output_lock_sha256':sha(OUT/'output-locks.json'),'packages':reports,'missing':missing},ensure_ascii=False))
if __name__=='__main__':main()
