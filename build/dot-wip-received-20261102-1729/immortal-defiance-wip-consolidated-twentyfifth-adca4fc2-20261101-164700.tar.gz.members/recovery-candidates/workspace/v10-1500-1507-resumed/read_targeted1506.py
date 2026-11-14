from pathlib import Path
import json,sys,hashlib
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()))
from scripts.editorial_delta import read_evidence_selection
r=Path.cwd();o=r.parent/'v10-1500-1507-resumed';b=Path('data/nomenclature/batches/attempts');out=[];terms=['南云子','南诏','东迪','云落','太古五尊','仙妃','仙尊','太古星辰榜','必杀榜','魂天族','太云族','火噬族','龙魔族','火雀族','月噬族','闪雷族','炉鼎','昆虚星域','空玄','空灵','长尊会','双修']
for fam in ['PERSONS','0080','TITLES','CULTURE','0079','PLACES','ORGANIZATIONS','ALLUSIONS']:
 stem={'0080':'next-locals-20261025','PLACES':'m5-three-existing-20261022','0079':'cultural-20261022'}.get(fam,'cultural-20261022');v=b/f'M3-N2N4-20261011-{fam}.{stem}.producer.reading.json';w=json.loads(v.read_text());a=w['original'];d=read_evidence_selection(r,a['path'],a['sha256'],judgment_view=str(v),pointer='/item_records');ap=b/f'M3-N2N4-20261011-{fam}.{stem}-adjudication/adjudication.json'
 if fam=='0080':ap=b/f'M3-N2N4-20261011-{fam}.{stem}/adjudication/dot-20261028/adjudication.json'
 ad=json.loads(ap.read_text())
 for i,x in enumerate(d['content']):
  pr=x.get('exact_current_projection',{});it=pr.get('item',{})
  if any(t in it.get('zh_form','') for t in terms):
   z={'family':fam,'index':i,'source':d['source'],'item':it,'projection':pr,'chain':x.get('effective_inherited_literary_chain',{}),'A_path':str(ap),'A_sha256':hashlib.sha256(ap.read_bytes()).hexdigest().upper(),'A':ad['item_adjudications'][i]};out.append(z);print(fam,i,it['zh_form'],pr.get('selection',{}).get('english_main'))
(o/'1506-targeted-roots.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
