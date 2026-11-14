from pathlib import Path
import json,hashlib
b=Path(__file__).resolve().parents[1]
domain='data/editorial/m5/local-20261031/v10-1476-1483/'
def lock(p):
 a=p.read_bytes();return f'{len(a)} B / {hashlib.sha256(a).hexdigest().upper()}'
def write(p,s):
 p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists();p.write_text(s);print(p.relative_to(b),lock(p))
base='''实际作者 `/root/resume_1315_1322_drafts`。这是本人现行准根复核后的窄后继，不覆写原冻P，不由机械脚本替文学选择，不声明本后继已独立接受。拟域为同批下文所列producer-successor，root先原字节放域、本人cmp确认后才冻结交不同C/A。\n\n## 已准道友接口及本次边界\n\n当前PERSONS `data/nomenclature/batches/attempts/M3-N2N4-20261011-PERSONS.cultural-20261022.producer.reading.json`对应原P SHA `766E0B82A7CB18CB918AE7BF5DD019F28198F8634AD450B94BF4B78ABD46D21E`，/item_records/31有效继承仍明确指`data/nomenclature/batches/attempts/M3-persons-20261007-complete/current-decisions.md` L32（该文件SHA `82C1E516B181FB5DE9019B432651E8E0DCE7ADAC38A5681C6E5FA19020E4E478`）：SU1481前辈转道友用Fellow Cultivator Yanleizi。L117明确共享实际礼称Fellow Cultivator [name]与Senior [name]区分。/31 selection_state明文旧有效包A保留，除非锁定路线给准确after-value；当前该记录无相反after-value。完整有效旧A同域adjudication.md SHA `3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1`本人已完整实读；此处消费现有接口，不另创全书禁用字典。\n\n本人初稿用了Fellow Daoist，不能拿习惯英语当可自由变体。这次明确选择已记录的Fellow Cultivator，保同道礼称与场面中的相对敬意，而不把受称者或说话者认证成现实道教教职。Fellow Daoist的道教/道文化可读性是真实优势，Cultivator也更直接凸显本书修炼身份；这里不是重新宣布前者文化上错误或全书禁用，而是在实际已有准边内收回作者未经记录的变体。根检查不是全史搜索；若root提供真正有效当地后继，需要另明示处理，不能假装已证明全历史绝无它。\n\n所有实际变化仅英文两个词的受控恢复，不改姓名、说话人、称呼层级、时态、数量、汉字、段界、原解释注或新实体归属。原完整双核不重复；本次变动完整载体均于08:31–32实际双语/英文当地回读。如下新完整载体须由真实独立C/A消费，不能让原C的旧字节签名自动罩新字节。\n\n'''
# local names: only C02-06; original C01/C07 retained
p0=b/'local-names-01/producer/carriers.jsonl';rows=[json.loads(x) for x in p0.read_text().splitlines()];new=[]
for r in rows:
 if 'Fellow Daoist' in r['en']:
  r=dict(r);r['en']=r['en'].replace('Fellow Daoist','Fellow Cultivator');new.append(r)
assert len(new)==5
cp=b/'local-names-01/producer-successor/honorific-P2-carriers.jsonl';write(cp,''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in new))
md='# 1478–1479 Xi Zi 五完整载体：道友准根窄后继 P2\n\n'+base+'''## 原链与五对象\n\n原P同批`local-names-01/producer/1477-1479-two-surfaces-P.md` 12591 B / F623E6A244C323B2206F917AF3214B2B09A269D2DBCF1873786EFEFAF733742E；原六段carriers.jsonl 3775 B / 90694009CAED9FDDB2A174EDA06EE9D55B6D111243D01C59B4AB240AE3370F08永久原字节保留。实际C `/root/review_1334_source_control` 的同scope/counter-review/1477-1479-two-surfaces-C.md SHA FDCB21E11126F7CB8921A3A26F34BFF5C8F10851BF8B04E32A067DF5C3B0F85E及其研究 `data/research/m5/local-20261031/1477-1479-xizi-C-sources.md` 2030 B / B072B83EC705A93588B2CAC1382C066E3E3BA92A561D46EE5670C3D5D034B690已完整实读。原C自冻状态由root确认，本后继不代C确认。\n\nC新指出的西子/西施文化回声确实存在，Xi Zi会损失不懂中文读者的美人联想；这不被Cultivator的替换补偿，也不因为非同一历史人就被取消。当前五对象仍保持西姓＋短给名Zi的本地读法，完整Xi Zifeng根、可能昵称Xizi、恢复全名及Beauty/Xi Shi文化竞争均沿原P/C，不新增全局alias。关于标题，C指出一跪后三重叙写，不是三次跪下；本人采此限缩，冻结P旧措辞不涂改，正文原本已是一跪。\n\n本P2仅替C02 SU1478P15、C03 P18、C04 P22、C05 SU1479P9、C06 P11这五个完整英文段；各仍**无读者注**。C01 SU1477P37的Lü Feiyan完整段＋倒序整注和C07完整标题Xi Zi Lets Love Go都原字节保留，根不应因五段礼称后继把它们当作新增字节或撤销独立处置。\n\nC02老者同为当年获救者的语气不变；C03保地位相同、伤未愈和责难使者；C04当年单向爱恋/反问不改；C05严重伤势的反事实归咎仍由老者说；C06使者的辩解不升格为旁白事实，第二短称以We回指的现方案与百丈之外的越界精度保原C可见损失，不借本次悄悄修其他字。\n\n## 准确新载体\n\n同域 `local-names-01/producer-successor/honorific-P2-carriers.jsonl`，'''+lock(cp)+'''。五行各含原完整zh_critical及段critical SHA、完整新en、明确空notes；不是词面替换清单。源底本仍data/source/history/paragraphs-BFB1F7BD9B4C.jsonl（SHA BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD），无中文变动。最终有效组合应是原C01/C07＋本五P2完整载体，经不同C/A准确处置；现不提前宣称接受或整章交付。\n'''
write(b/'local-names-01/producer-successor/honorific-P2.md',md)
# source face P41
p=b/'local-surfaces-03/producer/carrier.jsonl';r=json.loads(p.read_text());r['en']=r['en'].replace('Fellow Daoist','Fellow Cultivator');cp=b/'local-surfaces-03/producer-successor/honorific-P2-carrier.jsonl';write(cp,json.dumps(r,ensure_ascii=False)+'\n')
md='# 1481P41：仅道友准根恢复的完整载体 P2\n\n'+base+'''## 原源义接口完整保留\n\n原P `local-surfaces-03/producer/1481-P41-P.md` 6210 B / 1DCDBA8FF84374DD6F128A2E52D2C891E8845D14600F7959D56FD15905740BE3，原carrier.jsonl 1040 B / A8B0AEBB02AAD61BD89828E56EF9E380DC4BA7D8529746B6EAB84BDA605D1A0E原字节保留。此次只把其Fellow Daoist复回Fellow Cultivator，其余每字不变，包括完整强制源面注。未收到此源面C/A时不声称原义解已接受。\n\n仍需审的原真正接口是“为何人来之时”：当前译读问来此时为何杀十一布阵者，注保为何/人/来之时三层不整与“为谁而来”的真竞争。P42马上问是否为血神子，支持为谁的读法；同句王林又说杀自有道理，支持问杀因的读法。不可因一条正证宣判删人或称不存在竞争。arrival取到来过程，不把此前先到剑气改成王林肉身先到才杀；十一人为布阵者，不扩成阵内全部修士。礼称虽有寒光与质问仍是克制的平辈外交，译成Cultivator不换Master Lu的身份或语势。\n\n同域 `local-surfaces-03/producer-successor/honorific-P2-carrier.jsonl`，'''+lock(cp)+'''。含原完整中文及critical SHA 44A932F79FF9F96BAE32135CACB88FCEDF7DB4D0B5EC6AE2A91AC3FB10A15998、完整新英文和完整mandatory注。最后C/A须消费本P2整段＋未变整注和原P真正义界，不只核两个词便当全部源面接受。若旧P后来被独立接受，也不能倒签这段新字节；只沿同角色窄继承未变实质。无新增读者注，无中文修补，无全章A。\n'''
write(b/'local-surfaces-03/producer-successor/honorific-P2.md',md)
# preserves original candidates; explicitly not install-ready
out=b/'current-honorific-01';diff=[]
for p in sorted((b/'candidates').glob('*.json')):
 j=json.loads(p.read_text());changed=False
 if 'Fellow Daoist' in j['chapter_title_en']:
  old=j['chapter_title_en'];j['chapter_title_en']=old.replace('Fellow Daoist','Fellow Cultivator');changed=True;diff.append({'source_unit_id':j['source_unit_id'],'field':'chapter_title_en','before':old,'after':j['chapter_title_en']})
 for s in j['segments']:
  if 'Fellow Daoist' in s['en']:
   old=s['en'];s['en']=old.replace('Fellow Daoist','Fellow Cultivator');changed=True;diff.append({'source_paragraph_id':s['source_paragraph_ids'][0],'field':'en','before':old,'after':s['en']})
 if changed:write(out/'candidates'/p.name,json.dumps(j,ensure_ascii=False,indent=2)+'\n')
assert len(diff)==17
write(out/'corrections.jsonl',''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in diff))
