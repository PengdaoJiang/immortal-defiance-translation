from pathlib import Path
import json,sys,re
sys.path.insert(0,'scripts');from judgment_references import read_judgment_view
stems=['0079.cultural-20261022','0080.next-locals-20261025','ABILITIES.cultural-20261022','ALLUSIONS.cultural-20261022','ARTIFACTS.m5-eight-source-20261023','CULTURE.cultural-20261022','FORMATIONS.cultural-20261022','MATERIALS.cultural-20261022','ORGANIZATIONS.cultural-20261022','PERSONS.cultural-20261022','PLACES.m5-three-existing-20261022','SPECIES.cultural-20261022','TECHNIQUES.m5-eight-source-20261023','TITLES.cultural-20261022']
pat=re.compile('人方|地方|天方|苍香|朱雀|业火|业障|业劫|轮回|不灭魂火|虚火|实火|道火|火之本源|九色|九彩|天逆|元磁|颠落|大帝星|苏城|赵国|天运星|恒岳|火焚|洛河|云天宗|修魔海|避天棺|水月草|桂花|龙炎血|王天水|周英素|李慕婉|司墨子|云落|蓝梦|妙音|鲁云|若魂悲|狼烟|炉鼎|黄泉|九幽|地狱|涅|五行|空门|少帝|仙尊|\A融\Z')
for stem in stems:
 p=Path(f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{stem}.producer.reading.json');o=json.loads(p.read_text())['original'];d=read_judgment_view(Path.cwd(),p,o['path'],o['sha256'],o['bytes'])
 for i,r in enumerate(d['item_records']):
  q=r['exact_current_projection'];zh=q['item']['zh_form']
  if pat.search(zh):print(stem,i,r['item_id'],zh,json.dumps(q['selection'],ensure_ascii=False))
