from pathlib import Path
import json,sys,hashlib
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()))
from scripts.editorial_delta import read_evidence_selection
r=Path.cwd();o=Path('[historical staging path omitted]');b=Path('data/nomenclature/batches/attempts')
terms=set(json.loads((o/'terms-query.json').read_text()))
for fam in sys.argv[1:]:
 stem={'ARTIFACTS':'m5-eight-source-20261023','TECHNIQUES':'m5-eight-source-20261023','PLACES':'m5-three-existing-20261022','0080':'next-locals-20261025','MEASURES':'final-m2-20261015'}.get(fam,'cultural-20261022');vp=b/f'M3-N2N4-20261011-{fam}.{stem}.producer.reading.json';wrapper=json.loads(vp.read_text());orig=wrapper['original']
 selected=read_evidence_selection(r,orig['path'],orig['sha256'],judgment_view=str(vp),pointer='/item_records');items=selected['content']
 ap=(b/f'M3-N2N4-20261011-{fam}.{stem}/adjudication/dot-20261028/adjudication.json') if fam=='0080' else b/f'M3-N2N4-20261011-{fam}.{stem}-adjudication/adjudication.json';a=json.loads(ap.read_text());ads={v.get('item_id'):v for v in a['item_adjudications']}
 chosen=[]
 for i,x in enumerate(items):
  pr=x.get('exact_current_projection',{});item=pr.get('item',{});zh=item.get('zh_form','')
  if zh in terms:
   y={'full_record':x,'family':fam,'index':i,'source':selected['source'],'item':item,'owner':pr.get('promotion',{}),'selection':pr.get('selection',{}),'chain':x.get('effective_inherited_literary_chain',{}),'n4':x.get('n4_system_review'), 'actual_uses':x.get('actual_uses'), 'A_path':str(ap),'A_sha256':hashlib.sha256(ap.read_bytes()).hexdigest().upper(),'A':ads.get(x['item_id'])};chosen.append(y)
   print(fam,i,zh,item['item_id'],pr.get('selection',{}).get('english'))
 (o/f'names-{fam}.json').write_text(json.dumps(chosen,ensure_ascii=False,indent=2)+'\n')
