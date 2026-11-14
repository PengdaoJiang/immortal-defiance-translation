import json,sys
from pathlib import Path
sys.path.insert(0,'scripts');from judgment_references import read_judgment_view
queries={'PERSONS':['林殇','遁天','鲁云','大头','司墨'],'TITLES':['远古仙尊','死士','奴士','圣皇','朱雀'],'CULTURE':['死士','奴士','逆鳞','道心','归墟','香火','闻道','千夫','双修'],'PLACES':['生灵界'],'TECHNIQUES':['长生印','炎龙','闻道','古魂禁'],'ARTIFACTS':['天方','古魂','魂幡','天逆'],'ORGANIZATIONS':['炼魂宗','朱雀圣宗','破天宗']}
for f,qs in queries.items():
 stem={'PLACES':'m5-three-existing-20261022','TECHNIQUES':'m5-eight-source-20261023','ARTIFACTS':'m5-eight-source-20261023'}.get(f,'cultural-20261022');v=Path(f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{f}.{stem}.producer.reading.json');o=json.loads(v.read_text())['original'];d=read_judgment_view(Path.cwd(),str(v),o['path'],o['sha256'],o['bytes'])
 for i,r in enumerate(d['item_records']):
  p=r['exact_current_projection'];h=p['item']['zh_form']
  if any(q in h for q in qs):print(f,i,r['item_id'],h,'=>',p['selection']['english_main'])
