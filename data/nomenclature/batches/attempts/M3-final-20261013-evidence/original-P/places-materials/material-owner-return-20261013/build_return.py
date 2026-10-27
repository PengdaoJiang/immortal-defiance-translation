import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[4];O=Path(__file__).resolve().parent;I='/root/m3_p_places_materials'
def ref(p):return {'path':p.relative_to(R).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest().upper(),'bytes':p.stat().st_size}
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf-8')
if (O/'output-locks.json').exists():
 for x in json.loads((O/'output-locks.json').read_text())['files']:assert ref(R/x['path'])==x
 print('Frozen verified');raise SystemExit
p=R/'build/native-construction/m3-final-combination-astra-20261013/standard-package-materials-archive-v9/installation-root/data/nomenclature/batches/attempts/M3-N2N4-20261011-MATERIALS.final-20261013.producer.json'
assert ref(p)['sha256']=='2028BAF89E9876A5C8FBF0F37BFB158B9E7FE92723A5577EF1F3BFD4B944120F'
o=json.loads(p.read_text());ops=[];controls=[]
choices={111:'Three-Corpse Threadworm Herb',218:'Goldburn Fruit',295:'Mojian Stone',359:'Violet Crystal Stone',443:'Tripod-Questioning crystal',556:'crystal of immortal power',558:'yao-power crystal',596:'Immortal Bliss Fruit',698:'Moon Radiance',877:'Ecstasy and Death',1115:'Fan Crystal',1124:'Strange Flame Crystal'}
for i,r in enumerate(o['item_records']):
 k=int(r['item_id'].split('-')[1]);q=r['exact_current_projection'];a=q['promotion']['owner_rows'];assert len(a)==1
 if k in choices:
  new=choices[k];assert q['selection']['english_main']==new and a[0]['en_preferred']!=new
  ops.append({'producer_task_id':I,'item_id':r['item_id'],'owner_id':q['promotion']['owner_id'],'carrier':ref(p),'pointer':f'/item_records/{i}/exact_current_projection/promotion/owner_rows/0/en_preferred','before':a[0]['en_preferred'],'after':new,'disposition':'inherit exact existing AC/AN/A selection, not a new name','basis':{'P':q['selection']['selection_locator'],'P_sha256':q['selection']['selection_source_sha256'],'A':q['selection']['effective_A_path'],'A_sha256':q['selection']['effective_A_sha256']},'preserve':'all Chinese, NAME, notes, source conditions and old historical English unchanged'})
 elif a[0]['en_preferred']!=q['selection']['english_main']:controls.append({'item_id':r['item_id'],'owner':a[0]['en_preferred'],'main':q['selection']['english_main'],'decision':'retain owner index form; actual prose follows complete adopted construction and conditions, see producer.md'})
assert len(ops)==12 and len(controls)==4
(O/'exact-owner-delta.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in ops),'utf-8');write(O/'retained-controls.json',controls)
files=[p,*[R/a['candidate_local_path'] for a in o['attachments']]]
for s in ['data/nomenclature/batches/attempts/M3-materials-20261007-complete/producer-choices.md','data/nomenclature/batches/attempts/M3-materials-20261007-complete/adjudication.md','build/cli-construction/m3-materials-complete-counter-20261007-an/job-01/item-opinions.tsv','build/cli-construction/m3-resume-review-rework-20261007-ax/job-06/producer.md','build/cli-construction/m3-resume-review-rework-20261007-ax/job-06/precise-delta.json','build/cli-construction/m3-ready-literary-closures-20261007-bd/job-02/counter-review.md','data/nomenclature/batches/attempts/M3-materials-20261007-local-rework/adjudication.md','build/cli-construction/m3-bounded-closeout-20261007-bg/job-02/precise-delta.json','data/nomenclature/batches/attempts/M3-materials-20261007-final-will/adjudication.md','build/native-construction/m3-p-places-materials-20261013/local-effective-successor-repairs-20261013/output-locks.json']:files.append(R/s)
write(O/'input-locks.json',{'producer_task_id':I,'files':[ref(p) for p in files],'reading_boundary':'producer.md; hashes not whole-book rereading'})
write(O/'output-locks.json',{'producer_task_id':I,'status':'frozen local owner-carrier return; not final package P','files':[ref(p) for p in sorted(O.iterdir()) if p.is_file() and p.name!='output-locks.json']})
print(json.dumps(ref(O/'output-locks.json')))
