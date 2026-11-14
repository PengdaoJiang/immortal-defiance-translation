from pathlib import Path
import json,sys,hashlib
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()))
from scripts.editorial_delta import read_evidence_selection
r=Path.cwd();o=r.parent/'v10-1564-1571-resumed';b=Path('data/nomenclature/batches/attempts');out=[];terms=['符文','仙选','朱雀星','黄龙','云雀','掌尊','封尊','青霖','道古','李广','烨寞','大头','阳实','天人第五','仙力','仙体','神识','本命','幽冥','妖灵','罗天','天皇炉','光影盾','域外','吞魂','吉穷','南诏','天兆','地府','生死','因果','真假','空门','蓝梦','空玄','空灵','香火','呼风','寂灭','役灵','葬零','土崩','魂杀','冰动','黄泉','护臂','焚界','冰封万古','五脏','仙妃','太古五','七彩道人','颠落','宣纸','血剑','远古仙']
for fam in ['PERSONS','TITLES','CULTURE','PLACES','ORGANIZATIONS','ALLUSIONS','TECHNIQUES','ARTIFACTS','SPECIES','OTHER','0079','0080','ABILITIES']:
 stem={'TECHNIQUES':'m5-eight-source-20261023','ARTIFACTS':'m5-eight-source-20261023','0080':'next-locals-20261025','PLACES':'m5-three-existing-20261022','0079':'cultural-20261022'}.get(fam,'cultural-20261022');v=b/f'M3-N2N4-20261011-{fam}.{stem}.producer.reading.json';w=json.loads(v.read_text());a=w['original'];d=read_evidence_selection(r,a['path'],a['sha256'],judgment_view=str(v),pointer='/item_records');ap=b/f'M3-N2N4-20261011-{fam}.{stem}-adjudication/adjudication.json'
 if fam=='0080':ap=b/f'M3-N2N4-20261011-{fam}.{stem}/adjudication/dot-20261028/adjudication.json'
 ad=json.loads(ap.read_text())
 for i,x in enumerate(d['content']):
  pr=x.get('exact_current_projection',{});it=pr.get('item',{})
  if any(t in it.get('zh_form','') for t in terms):
   z={'family':fam,'index':i,'source':d['source'],'item':it,'projection':pr,'chain':x.get('effective_inherited_literary_chain',{}),'A_path':str(ap),'A_sha256':hashlib.sha256(ap.read_bytes()).hexdigest().upper(),'A':ad['item_adjudications'][i]};out.append(z);print(fam,i,it['zh_form'],pr.get('selection',{}).get('english_main'))
(o/'targeted-roots.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
