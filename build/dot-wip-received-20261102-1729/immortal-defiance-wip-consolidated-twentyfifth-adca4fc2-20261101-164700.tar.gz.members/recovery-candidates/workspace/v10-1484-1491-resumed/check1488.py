from pathlib import Path
import sys,json
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()))
from scripts.editorial_delta import read_evidence_selection
b=Path('data/nomenclature/batches/attempts');out=[]
for fam,terms in [('TITLES',['掌尊']),('PLACES',['颠落之地']),('CULTURE',['天地元气','天道']),('SPECIES',['天狼']),('FORMATIONS',['封界大阵'])]:
 stem={'PLACES':'m5-three-existing-20261022'}.get(fam,'cultural-20261022');v=b/f'M3-N2N4-20261011-{fam}.{stem}.producer.reading.json';w=json.loads(v.read_text());o=w['original'];s=read_evidence_selection(Path.cwd(),o['path'],o['sha256'],judgment_view=str(v),pointer='/item_records')['content'];ap=b/f'M3-N2N4-20261011-{fam}.{stem}-adjudication/adjudication.json';a=json.loads(ap.read_text())
 for i,x in enumerate(s):
  pr=x.get('exact_current_projection',{});z=pr.get('item',{}).get('zh_form','')
  if z in terms:
   y={'family':fam,'index':i,'full_record':x,'A':[y for y in a['item_adjudications'] if y.get('item_id')==x['item_id']]};out.append(y)
   print(fam,i,z,json.dumps({'item':pr['item'],'selection':pr['selection'],'candidates':pr.get('rendering_candidates'),'A':y['A'],'chain':x['effective_inherited_literary_chain'],'uses':x['actual_uses']},ensure_ascii=False))
Path('[historical staging path omitted]').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
