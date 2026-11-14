import json,sys
from pathlib import Path
sys.path.insert(0,'scripts');from judgment_references import read_judgment_view
for f,terms in [('TECHNIQUES',['神震','兵修','烽火','生死逆动','古道无仙','道古']),('PERSONS',['烨寞','李广']),('TITLES',['道记','道纪','道古']),('SPECIES',['古之三','道古']),('ORGANIZATIONS',['古之三']),('CULTURE',['古道','道古','魔道']),('ALLUSIONS',['古道无仙']),('ARTIFACTS',['李广','九羽','射日'])]:
 stem='m5-eight-source-20261023' if f in ['TECHNIQUES','ARTIFACTS'] else 'cultural-20261022';v=Path(f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{f}.{stem}.producer.reading.json');o=json.loads(v.read_text())['original'];d=read_judgment_view(Path.cwd(),str(v),o['path'],o['sha256'],o['bytes'])
 for i,r in enumerate(d['item_records']):
  p=r['exact_current_projection'];it=p['item']
  if any(t in it['zh_form'] for t in terms):print(f,i,it['zh_form'],it['item_id'],p['selection']['english_main'],it['context_anchor'])
