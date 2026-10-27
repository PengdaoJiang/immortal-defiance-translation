"""Freeze exact original-P N4/form carriers and seven unchanged-subject package successors."""
import copy,json,shutil,sys
from pathlib import Path
from prepare_use_association import sha,js,jl,tsv,save,savejl,rel,verify
from compose_scoped_candidate import load_table,write_tsv
ROOT=Path(__file__).resolve().parents[3];WORK=Path(__file__).resolve().parent
TARGET='data/nomenclature/batches/attempts/M3-final-20261013-evidence'
PRE=WORK/'all-scopes-v4';CAND=WORK/'all-scopes-v5';ARCH=WORK/'evidence-archive-v6';OUT=WORK/'standard-packages-representations-v7'
CP=ROOT/'build/native-construction/m3-p-culture-techniques-20261013/final-standard-check-20261013'
SP=ROOT/'build/native-construction/m3-p-species-artifacts-20261013'
def main():
 assert not any(p.exists() for p in (CAND,ARCH,OUT))
 verify(PRE/'output-locks.json','A9B782508496AB0419136C4CE56C0CD56E8387369DBFD7146B8D59FABA64838C')
 sr=verify(SP/'final-standard-bounded-followup-20261013/output-locks.json','4D3EE7D1DA3B8C33A8C24EFA6AF35D6DDAE75C19ABE39D09330593D264B51C77')
 verify(CP/'promotion-representation-output-locks.json','F3A6B3C031AA8C35BA6A38F290B8539FA80DC5202BA3ECF9E68EA30F1BAEC7C6')
 corepath=SP/'nom138-representation-20261013/conditional-carrier-addition.jsonl';verify(corepath.parent/'output-locks.json','59F0E2CE809B49C0B1C8B690912C25C73715C8B6CC00A38CB0818003D548088D')
 n4=jl(CP/'promotion-representation-deltas.jsonl')+jl(SP/'final-standard-bounded-followup-20261013/promotion-representation-delta.jsonl');assert len(n4)==47
 byitem={r['item_id']:r['after'] for r in n4};assert len(byitem)==47
 oldindex=WORK/'evidence-archive-v5/installation-root'/TARGET/'archive-index-v4.json';archive=js(oldindex);known={(r['original_path'],r['sha256']) for r in archive['files']};added=[]
 def add(p,h,role):
  assert sha(p)==h
  if (rel(p),h) in known:return
  target=ARCH/'installation-root'/TARGET/'original-files'/rel(p);target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,target)
  r={'original_path':rel(p),'sha256':h,'bytes':p.stat().st_size,'candidate_local_path':rel(target),'formal_target_path':target.relative_to(ARCH/'installation-root').as_posix(),'role':role,'installed':False};archive['files'].append(r);known.add((rel(p),h));added.append(r)
 missing=js(SP/'final-standard-bounded-followup-20261013/missing-effective-archive-files.json')['files'];assert len(missing)==8
 for r in missing:add(ROOT/r['original_path'],r['sha256'],'exact original P/C component directly required by effective ARTIFACTS/SPECIES A')
 for r in sr['files']:add(ROOT/r['path'],r['sha256'],'same original species P bounded final carrier/attachment disposition')
 p=SP/'final-standard-bounded-followup-20261013/output-locks.json';add(p,sha(p),'same P bounded followup lock')
 # Keep the already signed 0079 predecessor, without pretending it signed this successor.
 for p in (SP/'final-standard-0079-repaired-20261013').iterdir():
  if p.is_file():add(p,sha(p),'prior actual 0079 final P retained as predecessor; does not sign new 53 N4 bytes')
 targets={}
 for r in archive['files']:
  key=r['formal_target_path'];assert key not in targets or targets[key]==r['sha256'],key;targets[key]=r['sha256']
 archive['predecessor_index']={'path':rel(oldindex),'sha256':sha(oldindex)}
 archivepath=ARCH/'installation-root'/TARGET/'archive-index-v5.json';save(archivepath,archive)
 save(ARCH/'qa.json',{'original_P_named_effective_files_verified':len(missing),'all_eight_hashes_archived':all(r['sha256'] in {x['sha256'] for x in archive['files']} for r in missing),'newly_archived_files':len(added),'formal_target_different_hash_collisions':0,'script_sha256':sha(Path(__file__))})
 save(ARCH/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(ARCH.rglob('*')) if p.is_file()]})
 # Single successor root: no new global ID and no changes to selected names, owners or source metadata.
 shutil.copytree(PRE/'candidate-root',CAND/'candidate-root');shutil.copytree(PRE/'installation-root',CAND/'installation-root')
 for name in ('receipt-id-reservations.tsv','inherited-id-allocation-candidate.tsv','successor-id-allocation.jsonl'):shutil.copyfile(PRE/name,CAND/name)
 dest=CAND/'candidate-root';cols,dossiers=load_table(dest/'nomenclature/dossiers.tsv');formal={r['dossier_id']:r for r in tsv(ROOT/'data/nomenclature/dossiers.tsv')};dosfix=[]
 for r in dossiers:
  if r['stage']=='M2' and r!=formal[r['dossier_id']]:
   f=formal[r['dossier_id']];assert r['dossier_id']=='DOS-008004' and all(r[k]==f[k] for k in r if k!='notes')
   dosfix.append({'dossier_id':r['dossier_id'],'field':'notes','before':r['notes'],'after':f['notes'],'source_path':'data/nomenclature/dossiers.tsv','source_sha256':sha(ROOT/'data/nomenclature/dossiers.tsv'),'reason':'inherit current formally accepted M2 scope limit exactly; no new interpretation'});r['notes']=f['notes']
 write_tsv(dest/'nomenclature/dossiers.tsv',cols,dossiers)
 condfile=dest/'materialization/conditional-forms-and-local-limits.jsonl';conditions=jl(condfile);assert not any(r['item_id']=='NOM-000138' for r in conditions);conditions+=jl(corepath);savejl(condfile,conditions)
 savejl(dest/'materialization/exact-P-promotion-representations.jsonl',n4);savejl(CAND/'formal-M2-dossier-carrier-restoration.jsonl',dosfix)
 sys.path.insert(0,str(ROOT/'scripts'));import novel_pipeline as np
 tables={n:tsv(dest/'nomenclature'/f'{n}.tsv') for n in np.NOMENCLATURE_TABLE_SCHEMAS};owners={r['item_id']:r for r in tables['items']};tb={n:tsv(dest/'termbase'/f'{n}.tsv') for n in np.TERMBASE_TABLE_SCHEMAS};sources={r['source_id']:r for r in tsv(dest/'research/sources.tsv')}
 ftab={n:tsv(ROOT/'data/nomenclature'/f'{n}.tsv') for n in ('items','forms','chinese-origins','name-analysis')};fo={r['item_id']:r for r in ftab['items']}
 members={r['item_id']:r['package'] for r in tsv(dest/'materialization/m3-package-membership-after-reservations.tsv')}
 for i in members:assert np.nomenclature_item_subject_sha256(i,'M2',item_owners=owners,tables=tables)==np.nomenclature_item_subject_sha256(i,'M2',item_owners=fo,tables=ftab),i
 save(CAND/'qa.json',{'status':'candidate only; 573 NAME proposals and GB28039 disposition remain unapplied','parent_candidate_lock_sha256':sha(PRE/'output-locks.json'),'all_M2_item_fingerprints_equal_formal':3355,'table_field_operations':dosfix,'exact_original_P_N4_carriers':47,'NOM138_exact_condition_added':True,'new_global_IDs':0,'formal_writes':0,'script_sha256':sha(Path(__file__))})
 save(CAND/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(CAND.rglob('*')) if p.is_file()]})
 current=jl(dest/'materialization/current-use-payloads.jsonl');indices=jl(dest/'materialization/source-association-index.jsonl');indexby={r['source_key_sha256']:r for r in indices};extra=jl(dest/'materialization/additional-current-use-projections.jsonl');cond={r['item_id']:r for r in conditions};reports=[]
 basev2=WORK/'standard-packages-culture-species-v2';baserepair=WORK/'standard-packages-species-repair-v4'
 for package in ('0079','ALLUSIONS','CULTURE','OTHER','TECHNIQUES','ARTIFACTS','SPECIES'):
  previous=baserepair if package=='0079' else basev2;batch='M3-N2N4-20261011-'+package;base='data/nomenclature/batches/attempts/'+batch+'.final-20261013';oldpath=previous/'installation-root'/(base+'.producer.json');doc=js(oldpath);ids=[r['item_id'] for r in doc['item_records']];idset=set(ids)
  subject=np.m3_n2n4_batch_subject_sha256(ids,item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb);assert subject==doc['subject_sha256'],batch
  folder=OUT/'installation-root'/base;shutil.copytree(previous/'installation-root'/base,folder)
  uses=jl(folder/'actual-use-current.jsonl')
  for r in uses:
   key=r['association']['source_key_sha256'];x=indexby[key];r['association']=x;r['current_projection']=current[x['aggregate_line_1_based']-1]
  savejl(folder/'actual-use-current.jsonl',uses)
  savejl(folder/'conditional-forms-and-local-limits.jsonl',[cond[i] for i in ids if i in cond])
  localextra=[r for r in extra if package.lower() in r['packages']]
  savejl(folder/'additional-current-use-projections.jsonl',localextra);savejl(folder/'shared-additional-source-records.jsonl',[r for r in extra if not r['packages']])
  savejl(folder/'exact-P-promotion-representations.jsonl',[r for r in n4 if r['item_id'] in idset])
  for item in doc['item_records']:
   i=item['item_id'];before=np.nomenclature_item_subject_sha256(i,'M3',item_owners=owners,tables=tables,research_source_metadata=sources,termbase_tables=tb);assert before==item['item_subject_sha256']
   if i in byitem:
    assert 'promotion_representation' not in item['n4_system_review'];item['n4_system_review']['promotion_representation']=byitem[i]
   item['actual_uses']['conditional_carrier']=cond.get(i)
   item['actual_uses'].update(additional_source_key_sha256s=[r['source_key_sha256'] for r in localextra if i in r['linked_item_ids']],additional_current_source_asset=base+'/additional-current-use-projections.jsonl',shared_additional_asset=base+'/shared-additional-source-records.jsonl')
  doc['attachments']=[{'formal_target_path':p.relative_to(OUT/'installation-root').as_posix(),'candidate_local_path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())]
  doc['complete_literary_evidence_archive']={'formal_target_path':TARGET+'/archive-index-v5.json','candidate_local_path':rel(archivepath),'sha256':sha(archivepath),'outcome':'candidate exact original P/C/A archive with named direct dependencies restored; original host-history hash notices retained without substitution'}
  doc['safe_representation_successor']={'mechanical_task_id':'/root/m3_final_combination_astra','predecessor_producer':{'path':rel(oldpath),'sha256':sha(oldpath)},'canonical_naming_subject_recomputed_unchanged':True,'input_manifest_unchanged':True,'new_M2_guard_claimed':False,'candidate_root_output_lock_sha256':sha(CAND/'output-locks.json'),'exact_original_P_relationships_added':sum(i in byitem for i in ids),'final_producer_confirmed':False,'prior_actual_P_does_not_sign_new_bytes':True}
  doc['candidate_state']='exact original-P relationship/condition successor; not signed, accepted or installed'
  path=OUT/'installation-root'/(base+'.producer.json');save(path,doc)
  lock=OUT/(batch+'.output-locks.json');save(lock,{'mechanical_task_id':'/root/m3_final_combination_astra','status':'exact original P confirmation candidate, not accepted','files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(folder.iterdir())+[path]]})
  reports.append({'batch_id':batch,'package_lock_sha256':sha(lock),'producer_sha256':sha(path),'subject_sha256':subject,'input_manifest_sha256':doc['input_manifest_sha256'],'item_count':len(ids),'N4_exact_additions':sum(i in byitem for i in ids),'additional_current_sources':len(localextra)})
 save(OUT/'qa.json',{'packages':reports,'ABILITIES_not_touched':True,'candidate_root_lock':sha(CAND/'output-locks.json'),'archive_lock':sha(ARCH/'output-locks.json'),'original_real_guard_versions_retained_in_predecessor_packages':True,'no_new_guard_or_acceptance_claimed':True,'script_sha256':sha(Path(__file__))})
 save(OUT/'output-locks.json',{'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(OUT.rglob('*')) if p.is_file()]})
 print(json.dumps({'candidate_lock':sha(CAND/'output-locks.json'),'archive_lock':sha(ARCH/'output-locks.json'),'archive_index':sha(archivepath),'standard_packages_lock':sha(OUT/'output-locks.json'),'packages':reports},ensure_ascii=False))
if __name__=='__main__':main()
