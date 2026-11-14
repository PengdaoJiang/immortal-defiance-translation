from pathlib import Path
import json,sys,hashlib
sys.dont_write_bytecode=True;r=Path.cwd();sys.path.insert(0,str(r))
from scripts.editorial_delta import read_evidence_selection
out=r.parent/'v11-1612-1619-resumed';base=Path('data/nomenclature/batches/attempts')
terms=set('空门 万空骨门 空涅 空灵 空玄 空劫 第三步 天劫 空之四境 虚神天尊 万霞虚神道 因果印 生死印 真假道 真假之道 我意劫 我意雷劫 幻真劫 幻真之劫 因果 生死 真假 道念 因缘 本源 雷本源 火本源 杀戮本源 浩然之气 香火 香火之魂 香火界 道果 三九拂尘 镇仙宝塔 封命环 青光盾 梦回远古 射神车 十亿尊魂幡 古神护腕 古神庇佑 天逆珠 李广弓 李广 寂灭指 黄泉指 化魔指 引力术 火球术 杀戮剑诀 呼风 唤雨 山崩 地裂 逆修 炉鼎 井中捞月 奉天狼族 太古五尊 仙罡大陆 远古仙域 玄宝 星魂'.split())
for fam in sys.argv[1:]:
 stem={'ARTIFACTS':'m5-eight-source-20261023','TECHNIQUES':'m5-eight-source-20261023','PLACES':'m5-three-existing-20261022','0080':'next-locals-20261025','MEASURES':'final-m2-20261015'}.get(fam,'cultural-20261022');v=base/f'M3-N2N4-20261011-{fam}.{stem}.producer.reading.json';w=json.loads((r/v).read_text());a=w['original'];d=read_evidence_selection(r,a['path'],a['sha256'],judgment_view=str(v),pointer='/item_records')
 selected=[]
 for i,x in enumerate(d['content']):
  pr=x.get('exact_current_projection',{});it=pr.get('item',{});zh=it.get('zh_form','')
  if zh in terms:
   rec={'family':fam,'index':i,'source':d['source'],'full_record':x};selected.append(rec);s=pr.get('selection',{});print(fam,i,zh,it['item_id'],json.dumps(s,ensure_ascii=False))
 (out/f'roots-{fam}.json').write_text(json.dumps(selected,ensure_ascii=False,indent=2)+'\n')
