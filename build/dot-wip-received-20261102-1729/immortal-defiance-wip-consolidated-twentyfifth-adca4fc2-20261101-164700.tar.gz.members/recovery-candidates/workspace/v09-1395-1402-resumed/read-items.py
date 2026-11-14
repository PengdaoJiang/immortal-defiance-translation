from pathlib import Path
import sys,json
sys.path.insert(0,'scripts');from judgment_references import read_judgment_view
stem=sys.argv[1];ids=list(map(int,sys.argv[2:]));p=Path(f'data/nomenclature/batches/attempts/M3-N2N4-20261011-{stem}.producer.reading.json');o=json.loads(p.read_text())['original'];d=read_judgment_view(Path.cwd(),p,o['path'],o['sha256'],o['bytes'])
print('ROOT',stem,o)
for i in ids:
 r=d['item_records'][i];q=r['exact_current_projection'];print('ITEM',i,r['item_id'],q['item']['zh_form']); print(json.dumps({'item':q['item'],'selection':q['selection'],'selected_candidate':[c for c in q['rendering_candidates'] if c['rendering_id']==r['selected_rendering_id']],'promotion':q.get('promotion'),'n3':r['n3_rendering_design'],'n4':r['n4_system_review']},ensure_ascii=False,indent=2))
