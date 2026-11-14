from pathlib import Path
import json,sys,hashlib
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()))
from scripts.editorial_delta import read_evidence_selection
r=Path.cwd();o=r.parent/'v10-1500-1507-resumed';b=Path('data/nomenclature/batches/attempts');out=[]
for fam in ['PERSONS','0080','TITLES','CULTURE']:
 stem='next-locals-20261025' if fam=='0080' else 'cultural-20261022';v=b/f'M3-N2N4-20261011-{fam}.{stem}.producer.reading.json';w=json.loads(v.read_text());a=w['original'];d=read_evidence_selection(r,a['path'],a['sha256'],judgment_view=str(v),pointer='/item_records')
 ap=(b/f'M3-N2N4-20261011-{fam}.{stem}/adjudication/dot-20261028/adjudication.json') if fam=='0080' else b/f'M3-N2N4-20261011-{fam}.{stem}-adjudication/adjudication.json';ad=json.loads(ap.read_text())
 for i,x in enumerate(d['content']):
  pr=x.get('exact_current_projection',{});it=pr.get('item',{})
  if it.get('item_id') in [] or any(t in it.get('zh_form','') for t in ['木冰眉','柳眉','李慕婉','李倩梅','王平','命魂','昆虚圣女','孽缘']):
   z={'family':fam,'index':i,'source':d['source'],'item':it,'projection':pr,'chain':x.get('effective_inherited_literary_chain',{}),'n4':x.get('n4_system_review'),'A_path':str(ap),'A_sha256':hashlib.sha256(ap.read_bytes()).hexdigest().upper(),'A':ad['item_adjudications'][i]};out.append(z);print(json.dumps({k:v for k,v in z.items() if k!='projection'},ensure_ascii=False,indent=2));print(json.dumps(pr['selection'],ensure_ascii=False));print(json.dumps(pr['promotion'],ensure_ascii=False))
(o/'1505-targeted-roots.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
