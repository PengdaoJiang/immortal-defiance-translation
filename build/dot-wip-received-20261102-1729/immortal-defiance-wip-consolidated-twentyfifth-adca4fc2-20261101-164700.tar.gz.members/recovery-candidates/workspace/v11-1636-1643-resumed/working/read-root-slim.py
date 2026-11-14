from pathlib import Path
import json,sys,hashlib
sys.path.insert(0,'scripts');from judgment_references import read_judgment_view
b=Path('../v11-1636-1643-resumed');idx=json.loads((b/'working/root-index.json').read_text());wanted=sys.argv[1:]
for stem in dict.fromkeys(idx[k]['stem'] for k in wanted):
 if stem=='OTHER.final-m2-20261015':stem='OTHER.cultural-20261022'
 base=Path('data/nomenclature/batches/attempts/M3-N2N4-20261011-'+stem);v=base.with_name(base.name+'.producer.reading.json');h=json.loads(v.read_text())['original'] if v.exists() else {'path':str(base.with_name(base.name+'.producer.json'))};d=read_judgment_view(Path.cwd(),v,h['path'],h['sha256'],h['bytes']) if v.exists() else json.loads(Path(h['path']).read_text());print('P',h)
 cp=(base/'counter-review/counter-review.json') if stem=='0080.next-locals-20261025' else base.with_name(base.name+'-counter')/'counter-review.json';ap=(base/'adjudication/dot-20261028/adjudication.json') if stem=='0080.next-locals-20261025' else base.with_name(base.name+'-adjudication')/'adjudication.json';C=json.loads(cp.read_text());A=json.loads(ap.read_text());print('C',cp,len(cp.read_bytes()),hashlib.sha256(cp.read_bytes()).hexdigest().upper());print('A',ap,len(ap.read_bytes()),hashlib.sha256(ap.read_bytes()).hexdigest().upper())
 for i,r in enumerate(d['item_records']):
  if r['item_id'] not in wanted:continue
  q=r['exact_current_projection'];print('\nITEM',i,r['item_id']);print(json.dumps({k:r[k] for k in ['n2_correspondence','n3_rendering_design','n4_system_review'] if k in r},ensure_ascii=False,indent=2)); chain=r.get('effective_inherited_literary_chain',{});print('effective prior',json.dumps(chain.get('historical_predecessor',chain) if 'current_original_P_operations' not in chain else {k:v for k,v in chain.items() if k!='current_original_P_operations'},ensure_ascii=False,indent=2));print(json.dumps({k:q[k] for k in ['item','selection'] if k in q},ensure_ascii=False,indent=2)); print('selected design',json.dumps([x for x in q.get('rendering_candidates',[]) if x.get('rendering_id')==r['selected_rendering_id']],ensure_ascii=False,indent=2))
  for label,z,key in [('C',C,'item_reviews'),('A',A,'item_adjudications')]:
   x=next(x for x in z[key] if x.get('item_id')==r['item_id']);print(label,json.dumps(x,ensure_ascii=False,indent=2))
