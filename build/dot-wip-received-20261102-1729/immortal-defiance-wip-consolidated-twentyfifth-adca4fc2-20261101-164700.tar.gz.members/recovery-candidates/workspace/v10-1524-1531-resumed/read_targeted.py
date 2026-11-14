from pathlib import Path
import json,sys,hashlib
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()))
from scripts.editorial_delta import read_evidence_selection
r=Path.cwd();o=r.parent/'v10-1524-1531-resumed';b=Path('data/nomenclature/batches/attempts');out=[];terms=['南诏','红杉','西子凤','谢青','申公虎','战空烈','灵动','周瑾','司徒','周茹','大头','雷吉','十三','幽冥','云海十宗','召河','罗天','雨界','役灵','焚界','李广','七彩','小红','小桂','桃红','银道','古国','池墨','纣刑','道圣','梦果','飞飞','无仙','三印','不灭','元仙','仙族','仙祖','九曲','三相','天逆','极古','始古','三损','空涅','道果','仙罡','玄武','道古','烨寞']
for fam in ['PERSONS','TITLES','CULTURE','PLACES','ORGANIZATIONS','ALLUSIONS','TECHNIQUES','ARTIFACTS','SPECIES','OTHER','0079','0080','ABILITIES']:
 stem={'TECHNIQUES':'m5-eight-source-20261023','ARTIFACTS':'m5-eight-source-20261023','0080':'next-locals-20261025','PLACES':'m5-three-existing-20261022','0079':'cultural-20261022'}.get(fam,'cultural-20261022');v=b/f'M3-N2N4-20261011-{fam}.{stem}.producer.reading.json';w=json.loads(v.read_text());a=w['original'];d=read_evidence_selection(r,a['path'],a['sha256'],judgment_view=str(v),pointer='/item_records');ap=b/f'M3-N2N4-20261011-{fam}.{stem}-adjudication/adjudication.json'
 if fam=='0080':ap=b/f'M3-N2N4-20261011-{fam}.{stem}/adjudication/dot-20261028/adjudication.json'
 ad=json.loads(ap.read_text())
 for i,x in enumerate(d['content']):
  pr=x.get('exact_current_projection',{});it=pr.get('item',{})
  if any(t in it.get('zh_form','') for t in terms):
   z={'family':fam,'index':i,'source':d['source'],'item':it,'projection':pr,'chain':x.get('effective_inherited_literary_chain',{}),'A_path':str(ap),'A_sha256':hashlib.sha256(ap.read_bytes()).hexdigest().upper(),'A':ad['item_adjudications'][i]};out.append(z);print(fam,i,it['zh_form'],pr.get('selection',{}).get('english_main'))
(o/'targeted-roots.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
