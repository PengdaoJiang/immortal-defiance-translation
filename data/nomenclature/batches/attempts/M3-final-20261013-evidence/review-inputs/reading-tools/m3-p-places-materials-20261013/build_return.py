import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[4];O=Path(__file__).resolve().parent;I='/root/m3_p_places_materials'
def ref(p):return {'path':p.relative_to(R).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest().upper(),'bytes':p.stat().st_size}
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf-8')
if (O/'output-locks.json').exists():
 for x in json.loads((O/'output-locks.json').read_text())['files']:assert ref(R/x['path'])==x
 print('Frozen verified');raise SystemExit
p=R/'build/native-construction/m3-final-combination-astra-20261013/standard-packages-names-places-v8/installation-root/data/nomenclature/batches/attempts/M3-N2N4-20261011-WANGLIN.final-20261013.producer.json'
assert ref(p)['sha256']=='B667B396BD7EF5BBA5EFA5325EDBF2BCFCA0851B2DBF03260CBAC7AB4C7D4F0E'
o=json.loads(p.read_text());ops=[]
choices={'NOM-000774':('Scion of the Demonic Dao','Demonic Adept'),'NOM-000794':('True-Rank Thunder Immortal','Zhengpin Thunder Immortal'),'NOM-000834':('Exalt of the Sealed Realm','Venerable of the Sealed Realm'),'NOM-001017':("Master of Heaven's Defiance",'Master of Heaven-Defiance'),'NOM-001204':('Sealed-Realm Exalt','Sealed-Realm Venerable')}
for i,r in enumerate(o['item_records']):
 if r['item_id'] not in choices:continue
 before,after=choices[r['item_id']];q=r['exact_current_projection'];assert q['selection']['english_main']==after
 a=q['promotion']['matching_alias_rows'];assert len(a)==1 and a[0]['en_alias']==before and a[0]['entity_id']=='ENT-0001'
 ops.append({'producer_task_id':I,'item_id':r['item_id'],'alias_id':a[0]['alias_id'],'carrier':ref(p),'pointer':f'/item_records/{i}/exact_current_projection/promotion/matching_alias_rows/0/en_alias','before':before,'after':after,'disposition':'inherit exact existing AA/AL/A main and effective use, not a new name','preserve':'Wang Lin owner name, Chinese/NAME/notes/history and all locally bounded usages unchanged'})
assert len(ops)==5
(O/'exact-alias-delta.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in ops),'utf-8')
files=[p,*[R/a['candidate_local_path'] for a in o['attachments']]]
for s in ['build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-01/choices.md','build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-01/representation.md','build/cli-construction/m3-wanglin-measures-complete-producer-20261007-aa/job-01/local-exceptions.md','build/cli-construction/m3-wanglin-complete-counter-20261007-al/job-01/counter-review.md','data/nomenclature/batches/attempts/M3-wanglin-20261007-complete/adjudication.md','data/nomenclature/batches/attempts/M3-wanglin-20261007-local-rework/adjudication.md','data/nomenclature/batches/attempts/M3-wanglin-20261007-final-benefactor/adjudication.md','build/native-construction/m3-p-places-materials-20261013/local-five-carrier-repairs-20261013/output-locks.json','build/native-construction/m3-p-places-materials-20261013/local-effective-successor-repairs-20261013/output-locks.json']:files.append(R/s)
write(O/'input-locks.json',{'producer_task_id':I,'files':[ref(p) for p in files],'reading_boundary':'producer.md; input hashing not whole-book reading'})
write(O/'output-locks.json',{'producer_task_id':I,'status':'frozen current alias-carrier return; not final package P','files':[ref(p) for p in sorted(O.iterdir()) if p.is_file() and p.name!='output-locks.json']})
print(json.dumps(ref(O/'output-locks.json')))
