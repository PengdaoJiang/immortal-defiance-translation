"""Freeze only the expressly bounded standard-read segment; no final P signature."""
import hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[3]
M=ROOT/'build/native-construction/m3-final-combination-astra-20261013';STD=M/'standard-packages-culture-species-v2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def j(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def jl(p):return [json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x.strip()]
def rel(p):return p.relative_to(ROOT).as_posix()
def canonical(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest().upper()
def jb(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
def lb(x):return ''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in x).encode()
def save(n,b):
 p=OUT/n
 if p.exists():assert p.read_bytes()==b,n
 else:p.write_bytes(b)
def objects(x):
 if isinstance(x,dict):
  yield x
  for v in x.values():yield from objects(v)
 elif isinstance(x,list):
  for v in x:yield from objects(v)
assert sha(STD/'output-locks.json')=='3F3AB83623BCD4C249A854A762557EF8447A9E0C10129AC6FFD43C68E228388E'
assert sha(M/'culture-species-v3/output-locks.json')=='04E011FF4694F89BB637D23CCE02E6E068CF4A9D550F1E2E487BE60BDDAAB8ED'
pkgsha={'ALLUSIONS':'3D5888E6DD67A985B0D195F5E92D9325A99C3618D4EE9136B56F29B5CF8B365A','CULTURE':'D28A14237198D9B6292ED50BBBA25136AA32CB60C495CA8353327E5B7A91A013','OTHER':'9A57D67788F5C8870C04705CC93378672E836E2721A06039B8FAE89BE244B9D4','TECHNIQUES':'5E5CAD2E5B62C09AAB83B5F4B5B24E77938F2E4682A1A188C5EF3F2289DEB22B'}
inputs=[STD/'output-locks.json',STD/'guard-and-input-binding.json',M/'culture-species-v3/output-locks.json',OUT/'promotion-representation-output-locks.json']
records={};pkgchecks=[];checked=[]
for group,h in pkgsha.items():
 batch='M3-N2N4-20261011-'+group;lock=STD/(batch+'.output-locks.json');assert sha(lock)==h;inputs.append(lock)
 for f in j(lock)['files']:
  p=ROOT/f['path'];assert sha(p)==f['sha256'] and p.stat().st_size==f['bytes'];checked.append(f)
 base=STD/'installation-root/data/nomenclature/batches/attempts'/(batch+'.final-20261013')
 doc=j(Path(str(base)+'.producer.json'));manifest=j(base/'input-manifest.json')
 assert canonical(manifest)==doc['input_manifest_sha256']==doc['input_manifest']['canonical_payload_sha256']
 assert sha(base/'input-manifest.json')==doc['input_manifest']['file_sha256']
 projected=[{'item_id':r['item_id'],'item_subject_sha256':r['item_subject_sha256']} for r in sorted(doc['item_records'],key=lambda r:r['item_id'])]
 assert canonical(projected)==doc['subject_sha256']
 records.update({r['item_id']:r for r in doc['item_records']})
 pkgchecks.append({'package':group,'members':len(doc['item_records']),'manifest_canonical_sha256':doc['input_manifest_sha256'],'declared_item_subject_set_sha256':doc['subject_sha256'],'individual_item_subjects_recomputed_from_tables':False,'final_producer_confirmed':False})
props=jl(OUT/'promotion-representation-deltas.jsonl')
for d in props:
 p=d['after'];r=records[d['item_id']];x=r['exact_current_projection'];o=x['promotion']['owner_rows'][0]
 assert p['selected_rendering_id']==r['selected_rendering_id']
 assert p['canonical_owner_id']==o['term_id']==x['item']['canonical_owner_id']
 assert p['item_zh_form']==x['item']['zh_form'] and p['owner_zh_form']==o['zh']
 assert p['owner_english_preferred']==o['en_preferred'] and p['selected_english_form']==x['selection']['english_main']
archive=M/'evidence-archive-v1/installation-root/data/nomenclature/batches/attempts/M3-final-20261013-evidence/archive-index.json'
assert sha(archive)=='F7F9DBFB079F8ED85F5620101C27D695A39675F03199E27D3D83E5B2C7BBE6D4';inputs.append(archive)
byhash={}
for f in j(archive)['files']:byhash.setdefault(f['sha256'],[]).append(f)
defs={
 'allusions':('build/cli-construction/m3-ready-counters-species-local-20261007-by/job-02',['counter-review.md','item-review.md','usage-review.md','external-review.md','usage-introduction.md'],'data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final/input-audit.json'),
 'other':('build/cli-construction/m3-ready-counters-species-local-20261007-by/job-01',['counter-review.md','item-review.md','usage-review.md','n2-review.md'],'build/cli-construction/m3-ready-counters-species-local-20261007-by/job-01/handoff-locks.json'),
 'techniques':('build/cli-construction/m3-techniques-changzun-counters-20261007-cg/job-01',['counter-review.md','item-review.tsv','form-review.tsv','surface-review.tsv','sources-review.md','review-decisions.json'],'data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/input-locks.json')}
deps=[]
for group,(folder,names,lockpath) in defs.items():
 lock=ROOT/lockpath;inputs.append(lock);declared=list(objects(j(lock)))
 for name in names:
  p=ROOT/folder/name;h=sha(p);path=rel(p)
  matching=[r for r in declared if (r.get('path','').replace('\\','/').endswith(path) or (group=='other' and r in j(lock)['output_files_relative_to_job'] and r.get('path')==name)) and r.get('sha256')==h]
  assert matching,(path,'not locked by declared effective C/A input')
  matches=byhash.get(h,[])
  for a in matches:assert sha(ROOT/a['candidate_local_path'])==h
  deps.append({'package':group,'required_original_path':path,'sha256':h,'bytes':p.stat().st_size,'effective_chain_lock':lockpath,'effective_chain_lock_sha256':sha(lock),'original_bytes_match_effective_lock':True,'archive_index_sha256':sha(archive),'archive_same_content_matches':[{'candidate_local_path':x['candidate_local_path'],'formal_target_path':x['formal_target_path']} for x in matches],'missing_from_delivered_archive_index':not bool(matches),'required_action':'copy exact old bytes and retain original C identity/limits; no new review' if not matches else 'retain existing byte-identical attachment'})
assert len(deps)==15 and sum(r['missing_from_delivered_archive_index'] for r in deps)==13
save('direct-C-dependency-check.jsonl',lb(deps))
guard=j(STD/'guard-and-input-binding.json');assert guard['candidate_output_lock_sha256']==sha(M/'culture-species-v3/output-locks.json')
save('safe-segment-checks.json',jb({'producer_task_id':'/root/m3_p_culture_techniques','package_file_hash_checks':len(checked),'packages':pkgchecks,'promotion_representation_exact_bindings':len(props),'direct_C_components_checked':15,'direct_C_components_missing_from_archive':13,'formal_guard_reexecuted':False,'guard_version_binding_verified':True,'all_954_individual_subjects_verified':False,'full_actual_use_comparison_completed':False,'final_P_frozen_packages':[],'standard_candidate_files_checked':checked}))
save('safe-segment-input-locks.json',jb({'files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in inputs]}))
outs=[OUT/n for n in ['safe-segment-report.md','safe-segment-checks.json','safe-segment-input-locks.json','direct-C-dependency-check.jsonl','lock_safe_segment.py','promotion-representation-output-locks.json']]
save('safe-segment-output-locks.json',jb({'producer_task_id':'/root/m3_p_culture_techniques','status':'bounded read/check completed at parent-requested release boundary; no final package signed or accepted','files':[{'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in outs]}))
print(json.dumps({'files_checked':len(checked),'exact_relations':len(props),'missing_direct_C':13,'output_lock_sha256':sha(OUT/'safe-segment-output-locks.json')},ensure_ascii=False))
