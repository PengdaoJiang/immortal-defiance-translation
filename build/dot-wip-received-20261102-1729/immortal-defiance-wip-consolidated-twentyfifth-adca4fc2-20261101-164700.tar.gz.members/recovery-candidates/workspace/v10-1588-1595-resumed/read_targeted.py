from pathlib import Path
import json,sys,hashlib
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()))
from scripts.editorial_delta import read_evidence_selection
r=Path.cwd();o=r.parent/'v10-1588-1595-resumed';b=Path('data/nomenclature/batches/attempts');out=[];terms=['念天','大福','苏道','苏三','苏一','苏城','苏山','恒岳','周蕊','徐飞','柳眉','铁柱','董云','桂花','画舫','科举','科考','秀才','苏举','大儒','儒生','君师','帝师','因果','归墟','浩然','千金','古井','看山','逆旅','光阴','柳絮','桃花','耳根','学富','江南','琴','炼魂宗','炼魂幡','主魂','元婴']
for fam in ['PERSONS','TITLES','CULTURE','PLACES','ORGANIZATIONS','ALLUSIONS','TECHNIQUES','ARTIFACTS','SPECIES','OTHER','0079','0080','ABILITIES']:
 stem={'TECHNIQUES':'m5-eight-source-20261023','ARTIFACTS':'m5-eight-source-20261023','0080':'next-locals-20261025','PLACES':'m5-three-existing-20261022','0079':'cultural-20261022'}.get(fam,'cultural-20261022');v=b/f'M3-N2N4-20261011-{fam}.{stem}.producer.reading.json';w=json.loads(v.read_text());a=w['original'];d=read_evidence_selection(r,a['path'],a['sha256'],judgment_view=str(v),pointer='/item_records');ap=b/f'M3-N2N4-20261011-{fam}.{stem}-adjudication/adjudication.json'
 if fam=='0080':ap=b/f'M3-N2N4-20261011-{fam}.{stem}/adjudication/dot-20261028/adjudication.json'
 ad=json.loads(ap.read_text())
 for i,x in enumerate(d['content']):
  pr=x.get('exact_current_projection',{});it=pr.get('item',{})
  if any(t in it.get('zh_form','') for t in terms):
   z={'family':fam,'index':i,'source':d['source'],'item':it,'projection':pr,'chain':x.get('effective_inherited_literary_chain',{}),'A_path':str(ap),'A_sha256':hashlib.sha256(ap.read_bytes()).hexdigest().upper(),'A':ad['item_adjudications'][i]};out.append(z);print(fam,i,it['zh_form'],pr.get('selection',{}).get('english_main'))
(o/'targeted-roots.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
