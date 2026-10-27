"""Serialize manually selected inherited carrier corrections; never classify strings."""
import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[4]; O=Path(__file__).resolve().parent
def ref(p):return {'path':p.relative_to(R).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest().upper(),'bytes':p.stat().st_size}
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n','utf-8')
def jl(p,x):p.write_text(''.join(json.dumps(y,ensure_ascii=False,separators=(',',':'))+'\n' for y in x),'utf-8')
if (O/'output-locks.json').exists():
 for x in json.loads((O/'output-locks.json').read_text('utf-8'))['files']:assert ref(R/x['path'])==x
 print('Frozen; no write.');raise SystemExit
B=R/'build/native-construction/m3-final-combination-astra-20261013'
P=B/'standard-packages-names-places-v8/installation-root/data/nomenclature/batches/attempts/M3-N2N4-20261011-FORMATIONS.final-20261013.producer.json'
d=json.loads(P.read_text('utf-8'));assert ref(P)['sha256']=='2C288DAA84959DC4097AA50FDA3DEC69A96EA527821463456284FAE8B7EA4A6B'
F=P.parent/P.name.removesuffix('.producer.json'); I='/root/m3_p_places_materials'
chosen={
75:('formation','阵体可数中心不能用学问 Formation Arts；学问构式另保。'),
146:('Lesser Lost-Path Formation','采用已裁迷踪路径图像及 Lesser，不退回未被终稿选定的 Bewildering-Traces。'),
157:('teleportation formation','已裁全族以 teleportation 指本书传送；Transport 未承其实际统一词根。'),
207:('Tortoiseshell Formation of Mystic Extinction','龟甲为材料图像，玄灭为名心；采用最终拆分，不将旧 Mystic-Annihilation 当并行首选。'),
240:('Great Country-Sealing Formation','锁国的通行条件对应 country/sealing，不回旧 nation/locking 命名路线。'),
243:('Blood-Devouring Heavenly-Demon Formation','继承天魔的受限 Heavenly-Demon 构件，不保不同 Celestial-Demon 首选。'),
255:('Jiuli Jiao-Dragon Formation','九离未释保 Jiuli；不再硬解 Nine-Severance，蛟龙按已裁 Jiao-Dragon。'),
278:('ancient teleportation formation','古制是普通类称，继承传送族 teleportation，非 Transport 独立术系。'),
361:('teleportation formation of high antiquity','上古不自动宇宙初生或更高制度级，弃 Primordial；古与上古可同实例不强并条目。'),
468:('spirit-gathering formation','现行灵气构件选 spirit，不另创 Numinous 命名分支；不译召魂。'),
487:('wondrous Vermilion Bird Formation','奇为当地评价修饰，不把 Wondrous 置入另一正式等级名；与 488 当地同阵。'),
775:('Ninefold-Extinction Spirit-Wounding Formation','完整 P 已替代早期 Severance；九绝不硬添切断对象，损神沿终稿 Wounding。'),
820:("A Million Beasts' Blood to Bind a Heavenly God",'动作式名保血、兽数与 Bind 宾语，不因 kind 再补 Formation 或把 bind 换 seal。'),
829:('Swallowing Formation','本书吞拳力口腹图像按终稿 Swallowing；旧 Devouring 不是另获许可主名。'),
1081:('Great God-Sealing Formation','封古神的神不可改 Spirit；不是封授神位。'),
1110:('Great Formation of Countless Lives across Seven Million Worlds','七百万修饰世界，亿万生命须保 lives 与自愿消耗，不退为泛 beings 列表。'),
1193:('Luotian Illusory Mirror','幻为无实体成像，不是内容必假；终稿 Illusory 修镜而非把对象定为 Mirror of Illusion。'),
1203:('Ninefold-Destruction Litian Formation','九灭为名内声势，保 ninefold 与未释 Litian，不把 Nine-Annihilation 另立计次机制。'),
1256:('Formation of Life and Death, Truth and Falsehood, Cause and Effect','三对本源必须分组且 Cause and Effect 保因果双向构形，不能散成五名词。'),
1261:('wheel formation','明确无名的轮形描述不可 Turning-Wheel Formation 专名化；转动由当句补。'),
1296:('Nine-Turn Mindwheel','心为认知情绪所动，不用易生理化 Heart Wheel；完整王林另拟名仍保。'),
1305:('Five Flowers and Eight Gates','保五花与末花八门结构，Myriad-Gates 吞实数及花层不能作首选。'),
1515:("Great Formation of the Heavenly Bull's Seven Acupoints",'天牛是 Heavenly Bull，穴为牛体精穴映地；Tianniu Nodes 消除已裁图像和层级。')}
ops=[];controls=[]
for n,x in enumerate(d['item_records']):
 k=int(x['item_id'].split('-')[1]);q=x['exact_current_projection'];s=q['selection'];ors=q['promotion']['owner_rows'];assert len(ors)==1
 old=ors[0]['en_preferred']
 if k in chosen:
  new,reason=chosen[k];assert s['english_main']==new and old!=new
  ops.append({'producer_task_id':I,'item_id':x['item_id'],'owner_id':q['promotion']['owner_id'],'candidate':ref(P),'pointer':f'/item_records/{n}/exact_current_projection/promotion/owner_rows/0/en_preferred','before':old,'after':new,'reason':reason,'disposition':'inherit exact already-adjudicated AF final selection; not a new name choice','basis':{'P':s['selection_locator'],'P_sha256':s['selection_source_sha256'],'A':s['effective_A_path'],'A_sha256':s['effective_A_sha256']},'preserve':'all Chinese, source conditions, NAME fields, historical owners and quotes unchanged; replace current preferred English only'})
 elif old!=s['english_main']:controls.append({'item_id':x['item_id'],'owner':old,'head':s['english_main'],'decision':'retain index spelling/article/punctuation difference; actual prose follows full adopted construction'})
assert len(ops)==23 and len(controls)==7
jl(O/'exact-owner-delta.jsonl',ops);write(O/'retained-controls.json',controls)
write(O/'five-element-priority.json',{'producer_task_id':I,'scope':['NOM-001294','NOM-002773','NOM-002779'],'already_frozen_choices':'build/native-construction/m3-p-places-materials-20261013/strategy-supplement-20261013/english-choices.json','current_priority':'additional-current-use-projections.jsonl rows 1–9 and exact-current-form-constructions.jsonl rows 1–4 override the same expressly named constructions in older base prose; original historical content remains unchanged','current_fragment_overrides':[{'item_id':'NOM-001294','before':'a formation of the Five Phases','after':'a formation of the five elements','condition':'154 temporary Wang Qingyue formation; separate instance from 1719 mother formation'},{'item_id':'NOM-001294','before':'Five-Phase Wood Formation','after':'Five-Element Wood Formation','condition':'existing wood subformation full construction; Wood Formation short remains'}],'Metal_limit':'Use the Metal Formation when source says 金阵; do not create a Five-Element Metal Formation from older general prose. This is the already-frozen P restriction, not a new name.'})
files=[P,*[R/a['candidate_local_path'] for a in d['attachments']],R/d['complete_literary_evidence_archive']['candidate_local_path'],B/'handoff-names-places-v8-20261013.json',R/'build/native-construction/m3-p-places-materials-20261013/strategy-supplement-20261013/english-choices.json',R/'build/native-construction/m3-p-places-materials-20261013/strategy-supplement-20261013/output-locks.json']
for s in ['build/cli-construction/m3-abilities-formations-complete-producer-20261007-af/job-02/formation-renderings.tsv','build/cli-construction/m3-resume-review-rework-20261007-ax/job-01/counter-review.md','build/cli-construction/m3-resume-review-rework-20261007-ax/job-01/item-review.tsv','data/nomenclature/batches/attempts/M3-formations-20261007-complete/adjudication.md','build/cli-construction/m3-formations-local-closures-20261007-bc/job-01/producer.md','build/cli-construction/m3-formations-local-closures-20261007-bc/job-01/precise-delta.json','build/cli-construction/m3-formations-local-closures-20261007-bc/job-01/local-use-decisions.tsv','build/cli-construction/m3-bounded-closeout-20261007-bg/job-03/counter-review.md','data/nomenclature/batches/attempts/M3-formations-20261007-local-final/adjudication.md']:files.append(R/s)
write(O/'input-locks.json',{'producer_task_id':I,'files':[ref(p) for p in files],'reading_boundary':'producer.md; hashing is not a new whole-book reading claim'})
write(O/'output-locks.json',{'producer_task_id':I,'status':'frozen local current-carrier return; no final package P or acceptance','files':[ref(p) for p in sorted(O.iterdir()) if p.is_file() and p.name!='output-locks.json']})
print(json.dumps({'output':ref(O/'output-locks.json'),'changes':len(ops),'controls':len(controls)},ensure_ascii=False))
