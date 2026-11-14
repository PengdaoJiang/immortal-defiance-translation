from pathlib import Path
import json,sys
sys.dont_write_bytecode=True;r=Path.cwd();sys.path.insert(0,str(r));from scripts.editorial_delta import read_evidence_selection
o=r.parent/'v11-1612-1619-resumed';terms=['尘归尘','土归土','天地不仁','相由心生','散灵','星魂','闪雷']
for fam in ['ALLUSIONS','CULTURE','PERSONS','TITLES','OTHER','ORGANIZATIONS']:
 v=f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{fam}.cultural-20261022.producer.reading.json';w=json.loads((r/v).read_text());a=w['original'];rows=read_evidence_selection(r,a['path'],a['sha256'],judgment_view=v,pointer='/item_records')['content'];out=[]
 for i,x in enumerate(rows):
  pr=x.get('exact_current_projection',{});it=pr.get('item',{});z=it.get('zh_form','')
  if any(t in z for t in terms):
   out.append({'index':i,'full_record':x});print(fam,i,json.dumps({k:pr.get(k) for k in ['item','selection','promotion']},ensure_ascii=False))
 (o/f'next1618-{fam}.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
