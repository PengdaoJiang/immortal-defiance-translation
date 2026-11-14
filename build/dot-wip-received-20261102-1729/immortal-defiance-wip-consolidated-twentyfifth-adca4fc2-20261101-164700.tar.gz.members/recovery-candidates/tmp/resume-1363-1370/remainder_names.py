from pathlib import Path
import json,sys,hashlib
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()))
from scripts.editorial_delta import read_evidence_selection
r=Path.cwd();o=Path('[historical staging path omitted]');b=Path('data/nomenclature/batches/attempts')
terms=set('暗蝎族 龙甲族 火雀族 落生会 长尊会 颠落之地 颠落星域 颠落大帝 大帝 少帝 司墨子 司马墨 拓森 云落 掌尊 贪狼 炎火异晶 炎火之晶 龙甲鳞 白骨龙 龙崩丹 毒命丹 七彩神空钉 万古蝎尸 流月 流月之术 山崩 破天道 翻天印 岁月禁 天荒地老 道灵 极劫之雷 血脉之雷 逆命之雷 破天宗 朱雀四次觉醒 朱雀第四变 香火之界 空门 空之大门 大供奉 大帝使者 落生会第九长老 太古星辰令 大司'.split())
terms=set('雷图 每临大事有静气 山魂 天地之力 天道 真言族 不灭雷霆 天劫 太古星辰令 香火 七彩界 少族长 道术 极劫之雷'.split())
for fam in sys.argv[1:]:
 stem={'ARTIFACTS':'m5-eight-source-20261023','TECHNIQUES':'m5-eight-source-20261023','PLACES':'m5-three-existing-20261022'}.get(fam,'cultural-20261022');vp=b/f'M3-N2N4-20261011-{fam}.{stem}.producer.reading.json';wrapper=json.loads(vp.read_text());orig=wrapper['original']
 selected=read_evidence_selection(r,orig['path'],orig['sha256'],judgment_view=str(vp),pointer='/item_records');items=selected['content']
 ap=b/f'M3-N2N4-20261011-{fam}.{stem}-adjudication/adjudication.json';a=json.loads(ap.read_text());ads={v.get('item_id'):v for v in a['item_adjudications']}
 chosen=[]
 for i,x in enumerate(items):
  pr=x.get('exact_current_projection',{});item=pr.get('item',{});zh=item.get('zh_form','')
  if zh in terms:
   y={'family':fam,'index':i,'source':selected['source'],'item':item,'owner':pr.get('promotion',{}),'selection':pr.get('selection',{}),'chain':x.get('effective_inherited_literary_chain',{}),'n4':x.get('n4_system_review'), 'actual_uses':x.get('actual_uses'), 'A_path':str(ap),'A_sha256':hashlib.sha256(ap.read_bytes()).hexdigest().upper(),'A':ads.get(x['item_id'])};chosen.append(y)
   print(json.dumps({k:v for k,v in y.items() if k not in ['actual_uses','chain','n4']},ensure_ascii=False))
 (o/f'remainder-names-{fam}.json').write_text(json.dumps(chosen,ensure_ascii=False,indent=2)+'\n')
