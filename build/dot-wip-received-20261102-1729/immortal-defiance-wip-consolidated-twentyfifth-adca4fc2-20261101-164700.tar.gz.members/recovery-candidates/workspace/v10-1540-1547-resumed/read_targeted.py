from pathlib import Path
import json,sys,hashlib
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()))
from scripts.editorial_delta import read_evidence_selection
r=Path.cwd();o=r.parent/'v10-1540-1547-resumed';b=Path('data/nomenclature/batches/attempts');out=[];terms=['龙磐','重玄','张夕','宋','清水','白凡','炎雷','申公','封尊','太上','上师','尊主','长尊','掌尊','青龙','白虎','朱雀','玄武','仙尊','仙君','空灵','空玄','空劫','地仙','罗仙','玄仙','天仙','金仙','七品','九品','山河','天皇炉','血剑','七彩钉','养道','杀戮','极境','仙体','香火','轮回','鸠占','君子','铭志','七彩','修真联盟','四圣','清水国','坠落','颠落','远古仙','元神','道骨','道心','天地五脉']
for fam in ['PERSONS','TITLES','CULTURE','PLACES','ORGANIZATIONS','ALLUSIONS','TECHNIQUES','ARTIFACTS','SPECIES','OTHER','0079','0080','ABILITIES']:
 stem={'TECHNIQUES':'m5-eight-source-20261023','ARTIFACTS':'m5-eight-source-20261023','0080':'next-locals-20261025','PLACES':'m5-three-existing-20261022','0079':'cultural-20261022'}.get(fam,'cultural-20261022');v=b/f'M3-N2N4-20261011-{fam}.{stem}.producer.reading.json';w=json.loads(v.read_text());a=w['original'];d=read_evidence_selection(r,a['path'],a['sha256'],judgment_view=str(v),pointer='/item_records');ap=b/f'M3-N2N4-20261011-{fam}.{stem}-adjudication/adjudication.json'
 if fam=='0080':ap=b/f'M3-N2N4-20261011-{fam}.{stem}/adjudication/dot-20261028/adjudication.json'
 ad=json.loads(ap.read_text())
 for i,x in enumerate(d['content']):
  pr=x.get('exact_current_projection',{});it=pr.get('item',{})
  if any(t in it.get('zh_form','') for t in terms):
   z={'family':fam,'index':i,'source':d['source'],'item':it,'projection':pr,'chain':x.get('effective_inherited_literary_chain',{}),'A_path':str(ap),'A_sha256':hashlib.sha256(ap.read_bytes()).hexdigest().upper(),'A':ad['item_adjudications'][i]};out.append(z);print(fam,i,it['zh_form'],pr.get('selection',{}).get('english_main'))
(o/'targeted-roots.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
