import pathlib,sys,json
sys.path.insert(0,str(pathlib.Path('scripts').resolve()))
from judgment_references import read_judgment_view
stem=sys.argv[1];indices=sys.argv[2]
p='data/nomenclature/batches/attempts/M3-N2N4-20261011-'+stem+'.producer.reading.json'
v=json.load(open(p));o=v['original'];d=read_judgment_view(pathlib.Path('.'),p,o['path'],o['sha256'],o['bytes'])
if indices=='find':
 for i,r in enumerate(d['item_records']):
  e=r.get('exact_current_projection',{}); h=e.get('item',{}).get('zh_form','')
  if sys.argv[3] in str(h):print(i,h,json.dumps(e.get('selection'),ensure_ascii=False))
else:
 a='data/nomenclature/batches/attempts/M3-N2N4-20261011-'+stem+'-adjudication/adjudication.json'
 if stem=='0080.next-locals-20261025':a='data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.next-locals-20261025/adjudication/dot-20261028/adjudication.json'
 ad=json.load(open(a))
 for i in map(int,indices.split(',')):
  e=d['item_records'][i]['exact_current_projection'];print('INDEX',i,'HEAD',e['item']['zh_form']);print('SELECTION',json.dumps(e.get('selection'),ensure_ascii=False));print('A',json.dumps(ad['item_adjudications'][i],ensure_ascii=False))
  if len(sys.argv)>3 and sys.argv[3]=='full':print('ITEM',json.dumps(e['item'],ensure_ascii=False));print('ANALYSIS',json.dumps(e.get('name_analysis'),ensure_ascii=False))
