"""Verify this P's precise successor without re-authoring any literary field."""
import copy,hashlib,json
from collections import Counter,defaultdict
from pathlib import Path
OUT=Path(__file__).resolve().parent;P=OUT.parent;ROOT=OUT.parents[3]
M=ROOT/'build/native-construction/m3-final-combination-astra-20261013'
OLD=M/'standard-packages-representations-v7';NEW=M/'standard-packages-culture-current-v12'
PRE=P/'final-standard-inspection-v7-20261013'
def j(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def jl(p):return [json.loads(s) for s in p.read_text(encoding='utf-8-sig').splitlines() if s.strip()]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest().upper()
def rel(p):return p.relative_to(ROOT).as_posix()
def save(n,x,lines=False):
 b=(''.join(json.dumps(r,ensure_ascii=False,sort_keys=True)+'\n' for r in x) if lines else json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode();p=OUT/n
 if p.exists():assert p.read_bytes()==b,n
 else:p.write_bytes(b)
def lock(p):return {'path':rel(p),'sha256':sha(p),'bytes':p.stat().st_size}
assert sha(NEW/'output-locks.json')=='CE59E6417EA97361250645F7093A60FB3BC491ACAAC67F9395DECEAC0E539844'
assert sha(PRE/'current-use-repair-output-locks.json')=='5FD689310CCFCE02909917B059697C8939AFD2FB4F6C311122F3C33B713346A3'
assert sha(PRE/'archive-requirement-output-locks.json')=='C16D1814254BA1A6C63B87A1531A37BDEB8EA00FA79B8F09D2958D693FD3AC27'
for f in j(NEW/'output-locks.json')['files']:
 assert sha(ROOT/f['path'])==f['sha256'] and (ROOT/f['path']).stat().st_size==f['bytes']
ops=jl(PRE/'current-use-exact-repairs.jsonl');noops=jl(PRE/'current-use-explicit-noops.jsonl')
qa=j(NEW/'qa.json');reports=[];usebindings=[];inputs=[lock(NEW/'output-locks.json'),lock(NEW/'qa.json'),lock(PRE/'current-use-repair-output-locks.json'),lock(PRE/'archive-requirement-output-locks.json'),lock(PRE/'inspection-counts.json')]
archive=None
for q in qa['packages']:
 batch=q['batch_id'];group=batch.rsplit('-',1)[1].lower()
 suffix='installation-root/data/nomenclature/batches/attempts/'+batch+'.final-20261013'
 new=NEW/suffix;old=OLD/suffix;newdoc=j(Path(str(new)+'.producer.json'));olddoc=j(Path(str(old)+'.producer.json'))
 assert sha(Path(str(new)+'.producer.json'))==q['producer_sha256']
 assert sha(NEW/(batch+'.output-locks.json'))==q['package_lock_sha256']
 for f in j(NEW/(batch+'.output-locks.json'))['files']:
  assert sha(ROOT/f['path'])==f['sha256'] and (ROOT/f['path']).stat().st_size==f['bytes']
 for k in ['schema_version','dossier_type','stage','batch_id','input_manifest_sha256','subject_sha256','input_manifest','item_records']:
  assert newdoc[k]==olddoc[k],(group,k)
 for a in newdoc['attachments']:
  p=ROOT/a['candidate_local_path'];assert sha(p)==a['sha256'] and p.stat().st_size==a['bytes']
 for a in olddoc['attachments']:
  name=Path(a['candidate_local_path']).name
  if name!='actual-use-current.jsonl':assert (new/name).read_bytes()==(old/name).read_bytes(),(group,name)
 before=jl(old/'actual-use-current.jsonl');after=jl(new/'actual-use-current.jsonl');expected=copy.deepcopy(before)
 scopedops=[r for r in ops if r['package']==group]
 for r in scopedops:
  record=expected[r['standard_package_line_1_based']-1]
  assert record['association']['source_key_sha256']==r['source_key_sha256']
  assert record['association']['raw_record_sha256']==r['raw_record_sha256']
  target=record['current_projection'];parts=r['json_pointer'].split('/')[1:]
  for s in parts[:-1]:target=target[int(s)] if isinstance(target,list) else target[s]
  key=int(parts[-1]) if isinstance(target,list) else parts[-1]
  if r['before'] is None:assert key not in target
  else:assert target[key]==r['before'],(group,r['json_pointer'])
  target[key]=r['after']
 assert after==expected,(group,'full records differ beyond exact authorized operations')
 assert jl(new/'current-P-use-carrier-operations.jsonl')==scopedops
 itemids={r['item_id'] for r in newdoc['item_records']}
 assert jl(new/'current-P-explicit-historical-noops.jsonl')==[r for r in noops if r['item_id'] in itemids]
 for n,(b,a) in enumerate(zip(before,after),1):
  assert a['association']==b['association']
  usebindings.append({'package':group,'package_line_1_based':n,'source_key_sha256':a['association']['source_key_sha256'],'raw_record_sha256':a['association']['raw_record_sha256'],'full_record_relation':'exact same-P authorized successor' if a!=b else 'entire record unchanged','source_path':a['current_projection']['source_path'],'source_sha256':a['current_projection']['source_sha256']})
 archive=ROOT/newdoc['complete_literary_evidence_archive']['candidate_local_path']
 assert sha(archive)==newdoc['complete_literary_evidence_archive']['sha256']=='9320A8DE35906347F083D75333DCA62BB7C4464CA02CA2AD6F38DC1319483169'
 reports.append({'package':group,'input_producer':lock(Path(str(new)+'.producer.json')),'package_output_lock':lock(NEW/(batch+'.output-locks.json')),'item_records':len(newdoc['item_records']),'all_item_records_subject_and_manifest_unchanged':True,'actual_use_records':len(after),'changed_records':sum(a!=b for a,b in zip(after,before)),'exact_value_operations':sum(r['before'] is not None for r in scopedops),'explicit_current_P_compositions':sum(r['before'] is None for r in scopedops),'extra_record_or_condition_changes':0,'subject_sha256':newdoc['subject_sha256'],'input_manifest_sha256':newdoc['input_manifest_sha256'],'all_other_existing_attachments_byte_unchanged':True})
 inputs.extend([lock(Path(str(new)+'.producer.json')),lock(NEW/(batch+'.output-locks.json'))])
# The exact 160 requested components, all fifteen previous direct C dependencies,
# and the concrete U1/U2 after-chain used by three technique items, not a history sweep.
byhash=defaultdict(list)
for f in j(archive)['files']:byhash[f['sha256']].append(f)
required={r['required_original_path']:r['sha256'] for r in jl(PRE/'required-literary-archive-check.jsonl')}
rootafter=ROOT/'build/cli-construction/m3-final-candidate-and-independent-channel-20261013-fs/job-01/build/candidate-combination/evidence/streams/EN03/techniques-root-afters.json'
required[rel(rootafter)]=sha(rootafter)
aroot=ROOT/'data/nomenclature/batches/attempts/M3-techniques-20261011-notes-roots-final'
for name in ['adjudication.md','adoption-index.json','P-DP-english-span-successor.json','C-DW-review.md','C-DW-delta-review.md','C-DW-usage-review.md','C-DW-actual-use-review.tsv']:
 required[rel(aroot/name)]=sha(aroot/name)
archivechecks=[]
for path,h in sorted(required.items()):
 assert sha(ROOT/path)==h
 copies=byhash[h];assert copies,path
 for c in copies:assert sha(ROOT/c['candidate_local_path'])==h
 archivechecks.append({'original_path':path,'sha256':h,'exact_copies':[{'candidate_local_path':c['candidate_local_path'],'formal_target_path':c['formal_target_path']} for c in copies]})
save('successor-checks.json',{'producer_task_id':'/root/m3_p_culture_techniques','packages':reports,'total_items':sum(r['item_records'] for r in reports),'total_actual_use_records':len(usebindings),'exact_operations':len(ops),'archive_components':len(archivechecks),'unexpected_differences':0,'scope':'read-only transmission proof of this P literary decisions; not an acceptance or fresh full-source audit'})
save('all-current-use-inheritance-bindings.jsonl',usebindings,True)
save('effective-literary-archive-bindings.jsonl',archivechecks,True)
inputs.append(lock(archive));save('input-locks.json',{'producer_task_id':'/root/m3_p_culture_techniques','files':inputs})
print(json.dumps({'packages':[{k:r[k] for k in ['package','item_records','actual_use_records','changed_records','exact_value_operations','explicit_current_P_compositions']} for r in reports],'checked_components':len(archivechecks),'unexpected_differences':0},ensure_ascii=False))
