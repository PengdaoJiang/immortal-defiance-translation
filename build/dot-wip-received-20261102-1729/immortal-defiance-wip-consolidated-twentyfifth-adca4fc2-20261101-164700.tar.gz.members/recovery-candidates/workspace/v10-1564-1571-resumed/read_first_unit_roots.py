from pathlib import Path
import json,sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()));from scripts.editorial_delta import read_evidence_selection
r=Path.cwd();b=Path('data/nomenclature/batches/attempts');p=r.parent/'v10-1564-1571-resumed';out=[]
for fam,indices in {'PERSONS':[21,35,75,100],'TITLES':[9,65],'ORGANIZATIONS':[47],'PLACES':[15],'0079':[40,54],'ABILITIES':[4],'OTHER':[25]}.items():
 stem={'PLACES':'m5-three-existing-20261022'}.get(fam,'cultural-20261022');v=b/f'M3-N2N4-20261011-{fam}.{stem}.producer.reading.json';orig=json.loads(v.read_text())['original']
 for i in indices:
  d=read_evidence_selection(r,orig['path'],orig['sha256'],judgment_view=str(v),pointer=f'/item_records/{i}/exact_current_projection/selection');out.append({'family':fam,'index':i,**d});print(fam,i,json.dumps(d,ensure_ascii=False))
(p/'first-unit-exact-current-selections.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
