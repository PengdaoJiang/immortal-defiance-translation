from pathlib import Path
import json,sys,re
sys.path.insert(0,'scripts');from judgment_references import read_judgment_view
stems=['0079.cultural-20261022','0080.next-locals-20261025','ABILITIES.cultural-20261022','ALLUSIONS.cultural-20261022','ARTIFACTS.m5-eight-source-20261023','CULTURE.cultural-20261022','FORMATIONS.cultural-20261022','MATERIALS.cultural-20261022','ORGANIZATIONS.cultural-20261022','PERSONS.cultural-20261022','PLACES.m5-three-existing-20261022','SPECIES.cultural-20261022','TECHNIQUES.m5-eight-source-20261023','TITLES.cultural-20261022']
pat=re.compile('奉天|周瑾|九天|焚界|隔山|天门三|星门|井中|仁和|古魂|魔魂|道古|烨寞|道门|左旋|道忆|李广|轮回门|古奴|仙妃|空玄|流月|岁月|天地人|天府|人府|地府|群狼|毒海|紫海|人灯|寒目|朱雀墓|柳眉|二代朱雀|古息|天皇')
for stem in stems:
 p=Path(f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{stem}.producer.reading.json');o=json.loads(p.read_text())['original'];d=read_judgment_view(Path.cwd(),p,o['path'],o['sha256'],o['bytes'])
 for i,r in enumerate(d['item_records']):
  q=r['exact_current_projection'];zh=q['item']['zh_form']
  if pat.search(zh):print(stem,i,r['item_id'],zh,json.dumps(q['selection'],ensure_ascii=False))
