from pathlib import Path
import json,sys
sys.path.insert(0,'scripts');from judgment_references import read_judgment_view
b=Path('../v10-1508-1515-resumed');want={f'NOM-{n:06d}' for n in [437,831,834,905,1005,1012,1014,1022,1025,1077,1180,1204,1212,1213,1214,1215,1216,1217,1218,1219,1533,2670,3020,3035,3164,3167,3175,3179,1682,2585,2586,3034,3161,3172,3173,3174,1023,1153,1009,1056]}; found=json.loads((b/'working/root-index.json').read_text())
stems=['0078.final-m2-20261015','0079.cultural-20261022','0080.next-locals-20261025','ABILITIES.cultural-20261022','ALLUSIONS.cultural-20261022','ARTIFACTS.m5-eight-source-20261023','CULTURE.cultural-20261022','FORMATIONS.cultural-20261022','MATERIALS.cultural-20261022','ORGANIZATIONS.cultural-20261022','OTHER.cultural-20261022','PERSONS.cultural-20261022','PLACES.m5-three-existing-20261022','SPECIES.cultural-20261022','TECHNIQUES.m5-eight-source-20261023','TITLES.cultural-20261022']
for stem in stems:
 p=Path(f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{stem}.producer.reading.json')
 if p.exists():
  o=json.loads(p.read_text())['original'];d=read_judgment_view(Path.cwd(),p,o['path'],o['sha256'],o['bytes'])
 else:
  p=p.with_name(p.name.replace('.reading',''))
  if not p.exists():continue
  d=json.loads(p.read_text())
 for i,r in enumerate(d['item_records']):
  if r['item_id'] in want:
   q=r['exact_current_projection'];found[r['item_id']]={'stem':stem,'index':i,'path':str(p)};print(stem,i,r['item_id'],q['item']['zh_form'],q['selection'].get('english_main'),flush=True)
(b/'working/root-index.json').write_text(json.dumps(found,ensure_ascii=False,indent=2)+'\n');print('MISSING',sorted(want-set(found)))
