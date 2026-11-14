from pathlib import Path
import json,sys,re
sys.path.insert(0,'scripts');from judgment_references import read_judgment_view
stems=['0079.cultural-20261022','0080.next-locals-20261025','ABILITIES.cultural-20261022','ALLUSIONS.cultural-20261022','ARTIFACTS.m5-eight-source-20261023','CULTURE.cultural-20261022','FORMATIONS.cultural-20261022','MATERIALS.cultural-20261022','ORGANIZATIONS.cultural-20261022','PERSONS.cultural-20261022','PLACES.m5-three-existing-20261022','SPECIES.cultural-20261022','TECHNIQUES.m5-eight-source-20261023','TITLES.cultural-20261022']
pat=re.compile('神长老|七夕|东临|向家|血神|西子|吕菲烟|鲁夫子|周丛云|红颜|炉鼎|诛九|凌迟|文斗|战字|罗天|青灵|云动|天幕|东莱|紫渺|水罗|破空|寻灵|阳实|窥涅|净涅|天人.*衰|幻神|一木子|黄泉|因果|相忘|炎雷子|烈云子|血噬|神通|道古|本源')
for stem in stems:
 p=Path(f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{stem}.producer.reading.json');o=json.loads(p.read_text())['original'];d=read_judgment_view(Path.cwd(),p,o['path'],o['sha256'],o['bytes'])
 for i,r in enumerate(d['item_records']):
  q=r['exact_current_projection'];zh=q['item']['zh_form']
  if pat.search(zh):print(stem,i,r['item_id'],zh,json.dumps(q['selection'],ensure_ascii=False))
