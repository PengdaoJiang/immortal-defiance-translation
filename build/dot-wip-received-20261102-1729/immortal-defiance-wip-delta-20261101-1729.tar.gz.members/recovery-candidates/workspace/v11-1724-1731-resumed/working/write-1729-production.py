from pathlib import Path
import json,hashlib
b=Path('[historical staging path omitted]');r=b.parent/'immortal-defiance-translation'
def lock(p):
 a=p.read_bytes();return f'{len(a)} B / {hashlib.sha256(a).hexdigest().upper()}'
s='''# SU-001729《隔墙有耳！》完整 M5 draft 生产说明

原作者 `/root/resume_1315_1322_drafts`，2026-11-01 UTC。显示第1739章、稳定SU-001729、60段。英文题 Walls Have Ears!。拟正式本批 `data/editorial/m5/local-20261101/v11-1724-1731/production-SU-001729.md`。root唯一正式写入/收据/Git，本作者只候选。本章为完整draft，不称已获全章独立A；1727/28各新局部链不借本章解除。

## 实际源、阅读与交接字节

16:13:47 native生成本批当前critical，global B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0，本unit DFBB716108B0581BEC2978159D604E045A1111B92C178165E3E1ADF5BF3BE3ED。P0001–0060全顺序及实际段patch均提取：P10 PATCH-GLOBAL-0001（一摸一样→一模一样），P43 PATCH-GLOBAL-0100（至始至终→自始至终）；两approved全局规则17:13实际读取，英文依生成后的准确字，不静校剩余中文。其他58段patch_ids为空，不由unit normal猜全章无patch。P10再出现、P37六多花、P39浓水仍为实际源字；不更动任何中文库。

必要1723前接和1724–28全源已实际读，未用邻P未冻英文。1729全60中文17:11:35实读，17:19:06完整初稿写入；17:19:33全60逐段源英对读，17:19:55另轮连续60英文读。两轮是本人不同读法，不伪另一C。17:20–21交前现行根闭合发现本章未冻初稿七个span复用了旧英文，实际重读相应current完整record与原P/C/A边后只恢复当前准形；改处完整句及前后衔接已窄核，其余有效全读继承。

最终 `final/SU-001729.json`：__FINAL__。全60段英语非空，全部文学无注，native段notes缺省而非null；章级notes只本说明正式路径。初候选 `candidates/SU-001729.json` 19998 B / 230CEBB5A8CA5D6FC8D56EA6715019CCA32999F385C195DEEBDE4E2C4831AEDE保留。中间自核版本20004 B / 34DBAA4871D5EF9264F7D3A68CF1782532F51EA2EE2282EE9441DD99BF03A764单独保为working/pre-root-check-SU-001729.json，未正式交付。

`final-1729-selfcheck-diff.json`：__DIFF__。共10个en段变化，四处普通未冻自核P19/P31/P46/P58与七个现根span在P46重合。P19删除推加的down；P31不由无奈返回推永久放弃寻找；P46不以through把群称变传名中介；P58不用mongrel无端添血统混杂侮辱，保crude/uncouth粗野骂语。另P4/6/44/45/46/55 Immortal Astral Continent→Xiangang Continent，P33 Ancient Immortal Realm→Ancient Immortal Domain。没有本章冻结新joint可触及，没有更改1727/28载体，没有已安装本章字节需要replacement。本差分可逆完整原JSON对象/标准序列化bytes；其余50en、全部源映射、ID、章notes、题、源SHA及段注状态不变。不能将这次准根恢复说成新命名A，更不能以机械替换代替各本处owner核。

## 全章文学自核与声音/叙事范围

P1–8接前章逆动后的崩天：虚幻星崩、天空如碎片均有比况/幻景，不补真实五行星已炸毁。三人若不出手才会导致塔外全宗枯死，保反事实与范围；“不是残酷”是原叙事对王林先受同样折磨的说明，不删成译者道德裁断。三人中年外貌与腐朽气息、异服、久活矛盾并存，不强定凡俗年龄。W主动报Abode World身份，地主之谊译host hospitality是讽刺性主客反置，非土地神/新地主产权；原疑问礼貌转为I trust的带刺客套，保招呼而非叙述者承认他们住得好。金袍者因心神变化引旧伤吐血，三个来者只瞳孔变与眼神冷，不都添惊叫。

P9–19古神/妖魔星、道古巨影与拳同时动作：古神族根大写，yao/demon星依既准星用法小写，不降人物Ancient Yao/Demon。P10实际再字保again，不擅按在改无再次。顶天立地保夸张尺度，影与王林同动作而非另活人。三攻击形态龙/鬼影/五行图像保持普通词，不因透明名象立新龙法名；五行排列金木水火土源序保。先要击塔却被三人阻、后借虚影护身再爆开震退三人，清楚同一策略，不说虚影不可破或W被击伤。P17数息后才崩，P18数百zhang保数与单位不换米。P19塔最上方只空间位置，正文不强添必垂直下劈，影已炸而王林无伤依原文。

P20–28一拳目的通过重复凝聚：第二钉子是天运子之外另一危险势力比喻，不给新器物名；尖利与钉入深度都保。只有查清才可制计划找第三魂，未写魂已在塔或老者已就是第三魂。P23独立短句保命令式内心推进，不并入上一段。震波开路/阻所有本地人前行、三人再阻失败是算计落实；恐惧或修为高低不添。拳携全部修为与决心，不因后段势均力敌倒写已先算准青年也挡不住。

P29–34第四层黑衣青年不是按后来全名提前具名。叙述者认出其旧天劫裂缝来历，W自己的记忆却只古镜/古神像上一面，两个信息层保各自源位，不强令W知道叙述者往事。Zhaohe为当前星域受控短形，不翻“召河”成真河流；回星闭关出于无奈，不说永久结束搜索、找到所寻之物或受令返回。P33 ancient mirror普通物件不自动宝名，Ancient Immortal Domain与四Immortal Realms区分；as though searching保猜测。

P35–43六花、六臂、双方法力互染：英文保六个花与六只手臂，不补one arm from each、six from each或自行算36；各自盛开只各花开放，英语their centers保持集合而不增配对图。妖异用uncanny beauty保花的漂亮与诡异，非认证妖族法术。P37源六多花承紧邻同六花，英文不增six more另一批；这是普通回指，不宣称校多为朵。P39浓水选择thick fluid，保浓稠而不把源字改脓或增加医学pus诊断，腐烂仍明确。星点在青年眉心和双目各现，后化古神/古妖/古魔虚影，在心神中噬元神与魂；不混外部大影、不把原神与魂并一个魂。P43从容使W看重是W评价，虽脸白与内伤仍外在神色不变，保原对照不删前伤。

P44–49姓名揭露先读者后王林：Yun Yifeng按当前完整0080正字分姓/名，不以云逸封字意造预言；首句明确W不知，不能前段就改the young man作Yun。曾排行第三与未来能争第一的条件分开，have been/could contend/with that title保未任第一。师伯用his senior martial uncle，表示师门关系辈分及伯/叔长幼，不编血亲、不补其姓名/掌门或取某他人已准owner。九宗十三门沿旧有群称Nine Schools and Thirteen Orders，保源当前Xiangang范围，不添eastern region至此句，不从九与十三计算二十二或校任何别处数字。Immortal Clan是仙罡广泛共同体，不自动并早期某Primordial Immortal Clan谱系。P47先三花散、后其余三花为道古不灭恢复而消，未命名新的Undying Finger法术；P48吞丹是青年手段，P49慢几息明确由于吞丹所耗，非丹药失效。Three Ancient Clans在P49确对应P42三种幻形，非三王姓支。

P50–57恢复时间差即战术窗口；W没有攻青年是源明否定，不改为没能力/慈悲。第二拳命塔，源仿佛吸拳力后崩坏保as though，不建永久吸收免伤机制。塔由最下层一路至第四层粉碎，顶上三层悬空不动，这个从顶计层的空间安排照源保，不能以现代建筑楼层习惯倒置第一/第九。P55祖辈所带或只三层是似/it was as though推测，后人添下方第四第五到今天也在这个解释框架，不能讲成译者考证。第三层才发苍老威严声音，dim light未定色；如雷却胜雷与话似成法则保比况，不新雷神/法则阶位。

P58–60狂言与隔墙听者的反讽：骂W为道古蛮修、称道古为古之三族最弱都明确是未具名老者台词，保source自己的分类和诋毁，不静换Three Great Royal Lineages，不令这种台词改写现ORG三体/三王谱系。上一P49三体幻形与本P58说话者把道古纳入三族的用词张力不在英文悄悄抹平；没有叙述确认其客观正确。you elders/cultivators保持侮辱所及，不添确已来到场内。Xuanluo在星外实际听到这一句，怒色早于W反感，是全章最后转折；没有让塔内老者当时知道偷听者、也没有把恐吓结果写成已经吓瘫。题Walls Have Ears!是普通英语对应有旁听者，不主张中文典出或塔墙有器官。

## 当前完整根和原责任的实际继承

本批production1724/1726以及本人旧1660–67、1676–83相同准根全P/C/A实读责任有效，未重做所有旧源段。当前新必要姓名/群称等另实际读下列精确边，不以项头存在替整句许可。

- 云逸封：0080 next-locals的/item_records/99引用式读器指final20261013同完整record；17:17实读该完整项含语义范围、六试、备选、姓名云/逸封结构、披露与继承用法限度；17:17–20实读当前C99/当前A99及完整共同A、final-M2 C/A99、final20261013 C/A99、旧representation整A、原n item-decisions L97完整原行。Yun Yifeng优于旧连写/字译，但无姓名寓意、独立发音或新家族断言；晚云某确认不倒写首见W认知。139候选use-map计数不是本轮139源段通读，本章直接原锚P44已完整读，旧未变用途沿其条件继承。
- 九宗十三门：旧ORG use-review-inherited L15/L31明确Nine Schools and Thirteen Orders名册群称；L23直接本章核心第三/未来争第一、with that title及道古侮辱声源；完整G01/G02/G06与旧整A17:17实读。采用既有群称，不因当前head无独立条就新造名称gate；原A的表外新对象/跨包未决限制仍保，未由本次增加组织ID或统一所有宗门词。门/宗不自动低高层级。
- 师伯：已实际读TITLES176掌门的senior martial uncle关系界及181宋师叔的Junior Martial Uncle、伯叔师门长幼对照；本处普通his senior martial uncle由源明确师伯承，不借那两项合人/认证宋姓/掌门。先前本作者1582已本职采用同类师门关系界，不增加旧A已审此句的假主张。
- PLACES73 Ancient Immortal Domain：17:20完整current原record、currentC/A73、原W402完整行实际读；域与界不混，不复用Realm/Primordial旧候选。PLACES146 Xiangang Continent：17:20:46完整原record及C/A146、原AY275完整段实际读；罡未定astral/wind，本文新初稿旧误形六span已仅候选恢复，正式前三稿及held1727/28本来是Xiangang而未误用。Zhaohe Star Domain及bounded Zhaohe沿此前完整已读145条件，原current145在宽输出曾截断，不把那次部分呈现算本轮完整新读；当前C/A145已读，未变原完整读责继承。
- Xuanluo及Great Heavenly Venerable现PERSONS87、原P51/C94、TITLES AY08/D01最新Heavenly族；Ancestor、Daogu/Yemo、Three Ancient Clans、School of Return to the One、Five-Element Planet/Nine-Turn Mindwheel沿本批此前完整适用条件。后期姓名/本门关系不倒灌早披露，旧Grand Celestial、Five-Phase、Sect或Return to One省the不复活。普通鬼影/六花不自动成为术名。
- supernatural powers、spiritual consciousness、original spirit、Ancient God/Yao/Demon及zhang的现行完整根按实际用法保；普通mind/soul与肉体心脏、族根与星表面区别不机械全局替换。本章未新增外源事实、不访问英译本，也没由透明英语/拼音自动免除实审；实读后此章没有必须另裁的实质命名/校读改变。

## 必要准据原件锁（锁容器不等宣称全容器新读）
__LOCKS__

## 实际native QA
__QA__
最新结果对应本19963B准稿，不使用根恢复之前旧6/351输入冒此次通过。17:21首次改稿脚本因cwd相对路径不存在报FileNotFoundError，已确认未写；同命令随后native读旧组合，非此准稿依据。其后改绝对候选路径执行一次成功并保中间旧字节；17:21:27单独启动最新native，以下实际exit0才算通过。无正式写入/安装，validation-only的entry_authorized=false/production_authorized=false不等文学已接受。

请root原字节放本说明、完整diff、technical/qa-1729-reception.json至正式批同相对路径，再由本人cmp冻结。root实际接完整60之后才记正式交付；现有1727/28独立held不连带释放。全书M5 draft不升M6/M7。
'''
rels=['data/editorial/m5/local-20261101/v11-1724-1731/production-SU-001726.md','data/editorial/m5/local-20261101/v11-1676-1683/production-shared-inputs.md','data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.next-locals-20261025.producer.reading.json','data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-20261013.producer.json','data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.next-locals-20261025/counter-review/counter-review.json','data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.next-locals-20261025/adjudication/dot-20261028/adjudication.json','data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.next-locals-20261025/adjudication/dot-20261028/adjudication.md','data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-20261013-counter/counter-review.json','data/nomenclature/batches/attempts/M3-N2N4-20261011-0080.final-20261013-adjudication/adjudication.json','data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-representation/adjudication.md','data/nomenclature/batches/attempts/M3-N2N4-0080-20261007-bounded/original-evidence/01a11438-38e4-70f3-97a4-b78922e15bee/remaining-originals/item-decisions-53F5ED65DA6B.jsonl']
rels += ['data/nomenclature/batches/attempts/M3-organizations-20261007-complete/'+x for x in ['use-review-inherited.md','group-opinions.md','adjudication.md']]
rels += ['data/nomenclature/batches/attempts/M3-cultural-transfer-20261022-evidence/original-evidence/final-combination-20261022/M3-N2N4-20261011-PLACES.producer-C7CB673C39D4.json','data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.cultural-20261022-counter/counter-review.json','data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.cultural-20261022-adjudication/adjudication.json','data/nomenclature/batches/attempts/M3-places-20261007-local-issues/original-evidence/01a1146c-1b1a-74d2-b4c8-9b0d8c312534/producer.md','data/nomenclature/batches/attempts/M3-places-20261007-local-issues/original-evidence/01a1154b-0615-7310-a33f-60e1ccc150a7/producer.md','data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/adjudication.md']
s=s.replace('__FINAL__',lock(b/'final/SU-001729.json')).replace('__DIFF__',lock(b/'final-1729-selfcheck-diff.json')).replace('__LOCKS__','\n'.join(f'- `{p}`：{lock(r/p)}' for p in rels))
(b/'working/1729-production-template.md').write_text(s)
print('template saved; QA slot still to fill actual result')
