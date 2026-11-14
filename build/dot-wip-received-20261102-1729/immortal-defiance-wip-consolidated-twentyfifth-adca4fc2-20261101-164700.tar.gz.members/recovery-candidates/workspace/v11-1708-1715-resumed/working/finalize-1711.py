from pathlib import Path
import json,hashlib,shutil
b=Path(__file__).resolve().parents[1];r=b.parent/'immortal-defiance-translation';d=r/'data/editorial/m5/local-20261101/v11-1708-1715';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest().upper()
f=b/'final/SU-001711.json';assert not f.exists();shutil.copyfile(b/'working/selfchecked-SU-001711.json',f)
x=json.loads(f.read_text());old=json.loads((b/'candidates/SU-001711.json').read_text());assert [i+1 for i,(a,z) in enumerate(zip(old['segments'],x['segments'])) if a!=z]==[42]
c=json.loads((d/'local-surfaces-03/producer/carriers.jsonl').read_text());assert x['segments'][48]['en']==c['en'] and x['segments'][48]['notes']==c['notes'];assert sum('notes'in s for s in x['segments'])==1
assert f.read_bytes()==(b/'working/qa-units/SU-001711.json').read_bytes()
q=b/'qa-1711-reception.json';shutil.copyfile(b/'qa-all.json',q)
chain=['local-surfaces-03/producer/1711-P49-P.md','local-surfaces-03/producer/carriers.jsonl','local-surfaces-03/counter-review/1711-P49-C.md','local-surfaces-03/adjudication/1711-P49-A.md']
locks='\n'.join(f'- {p}: {(d/p).stat().st_size} B/{H(d/p)}' for p in chain)
s=f'''# SU-001711《天运中计！》完整 M5 draft 生产说明

真实原作者 /root/resume_1315_1322_drafts。2026-11-01 UTC。source-native 显示第1721章，Tianyunzi Takes the Bait!，完整56段。拟正式 data/editorial/m5/local-20261101/v11-1708-1715/production-SU-001711.md。root唯一正式出口、收据与Git；本章draft不是56段全章accepted，P49局部A仅签准确联合，其余文学责任仍本人。1713等真实held不连放。

## 当前准源、有效完整读责和唯一待接稿

native于14:14:53生成本批及必要1707前接。global critical B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0；本unit critical 54BB75EAF6652F7994B6CF575420653B995F83A69B0A3D816CA03E4A1545C1B9。历史原件 data/source/history/paragraphs-BFB1F7BD9B4C.jsonl /BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD、source-units-8E0A7047DCB2.jsonl /8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141。P27实际PATCH-GLOBAL-0001一摸一样→一模一样；已逐段查patch，标题normal/空patch不能代正文。P49本段无patch，未自行把对方改对面。

14:39:47/14:45:43完整源阅读和必要根读；14:47:39全56英文写成；14:49:22全部逐段源英自核，14:49:38另轮独立连续英语全读。独立指本人另一完整读法，非虚构不同反审。未冻P42改眼睛复数满月为光芒如一轮满月：The light in Wang Lin's eyes blazed like a full moon seen from afar. 保光芒主体和皓月单一比喻，不改变眼睛数。原candidates/SU-001711.json 19049B/5062F54535FB244D8EB10F7856B7DD51619FF7B1AD4B385DD0568F856A10F292留存；仅这一段en字段改变，其他55段、全部notes和元字段原样。它不是P49 A审过的修订，不冒同链签名。

最终唯一接稿 final/SU-001711.json {f.stat().st_size} B/{H(f)}，与既有效selfchecked和native QA输入全字节同。P49一整必注；其他55段文学无注，native缺notes键不塞null。15:21:42实际完整读正式新C/A全篇并消费真实限制，15:27之后仅准确组合/机械核同和本说明，没有重做原56段有效双核或把A读责冒本人全章复读。

## P49独立全链、精确联合与实际处分

真实C /root/review_1711_spatial_surface；真实A /root/adjudicate_1711_spatial_surface，与原P互异。root已明确各本人正式cmp冻；本文引用的是正式域原件，不是临时目录替身。相对本批：
{locks}

原完整源282B/D0016456BCEA23089760962EA4401BD7CE69E0F4590237025D2AEF35D7F9E224；原EN209B/D053D14F970A15B50D1F984C87677B0B730D76DBE5796C086C06CC9A4A7BA12F；整mandatory注180B/B923D4F49D7E6EC228A6C46B3FBE4CC7E84E881C90BDAB0E3C8E5D1F06A61F1F。最终分别与正式carrier完全同，不只摘Opposite这个词。C/A接受原联合，无P2、无改变源字权限、无删注权限。

### 空间读法理由必须收窄

在[参照对象]后接“坐着一个”的处所存在式信息组织，是当前Opposite Tianyunzi sat an unconscious old man...的主要支持。中文对方也真实可以是人物对手/另一方，且紧邻P50“正是对方从青龙圣皇手中抢走的...”确用人物回指天运子；这不是想象出来的弱竞争。P49存在式位置与P50人物属事作用不同，所以后一用法不自动裁前一用法，但它足以阻止原P把人物义轻率排除。本文保该竞争，不称明显错字或必为对面。

P50两人盘坐、P52盯着再吞，是与对面位置相容的后文，不是证明。尤其P51天运子此时才睁眼，不能倒灌双方早已对视；“盘坐对景”若预设相向即循环论证，A对这类过强理由的收窄本人接受。opposite选择确加入相对位置；它不授face-to-face、面对面朝向、距离、对峙仪式或敌我角色。另一方人称读法可保人物关系但会弱化此句存在式定位，不是无成本中立替代。注不能抹掉正文方向性成本。

### 整段叙事视点、节奏、信息不扩

W处于本尊心神梦境中，看熟悉Zhaohe星空、漂浮陨石、陨石内部的天运子及另一人，不是肉身已瞬移到陨石内；within it不改在陨石表面。old man unconscious保昏迷，不造死亡或自愿修炼；legs crossed是姿势，不加lotus宗教坐式。It was Lingtianhou保末端认出姓名，前文不提前揭；赫然还的惊讶/附加在存在式与最后短促认出间承接，但不是每字等值，原显现副词力度有压缩成本。无suddenly物理移动或此前隐藏术的新增解释。

P50“若王林没有认错”的未定性只限定被改变的天道之血的识别，不能倒套P49使凌天侯身份也变猜测；不能因识出凌天侯就认证所有血来历已知。P49名字取当前PERSONS9 NOM392 Tianyunzi/12 NOM447 Lingtianhou；原早期草案脚本中错误NOM323引用已经在冻结P前更正，当前真实P为BC46...，不回跑过时生成脚本。两人名不用现成英译、不把侯拆Marquis。

### 180B整注本身的负担和限制

原整注清楚列在天运子的对方、声明采取position opposite而非只认other party，最后明确不改对方为对面。注不是假称源有清晰空间唯一解，也不是凭字形近似校源。rather than simply不许被解释为人物义无价值；它标记本次选择范围，不是排除所有人物义。对于本来紧促的揭秘场面，这条注几近正文长度，会让读者停顿进入译者判断层，是实际文学代价。独立A权衡后接受本完整注，而非准许所有多义词加注或以后自动在对方处用opposite。本人不删半句、不另写更断言的注，也不以已有注为任意加方位免责。

## 原56段连续制作的具体责任

P1道古风暴散去只留王林脚下石块，静场接P2分身/本尊从重叠影分离；英文区分两者，不能后文由一概he混淆谁守谁出行。P3由分身握鬼脸帆笼罩虚幻，P8帆布化雾脸缩向眉心，P9大半入本尊眉心而少量覆盖皮肤，未抹两个分流或把普通布面升另一宝物。P5可废分身/借三命死一次是W愿付代价的备选，P6因代价不值而不用，不预写已经丧命或保证无成本再生。

P7as though探入眉心触魂保似/仿若，不擅赋指尖真的穿刺身体。P10分身略苍白后请三人护本尊，P12蓝梦率先出现、青霖红衫子沉默跟随；P13三人其实早到目击交锋是当下披露，不提前加入前章现场。P14蓝梦“若能找到/即便再高也逃不了”是承诺和条件，不替叙述保证成功。P15离开的王林在此指分身；本尊由三人守，后P43回到本尊才睁眼启动梦追。

P16水滴和土收起仅此前所得本源，不变成新已悟水/土源；P17一方面本尊寻源、一方面分身另备，T若急会显全部分身属于W推测和期待而不是此时发生。P18吞魂可吞一切包括自己保能力，不先说已吞己；P19魂与本源汇聚/元神相连，死则消散是这具分身的后果，不把其本尊记忆一起销去。P20感悟仍在本尊魂中故可重得是W自己的推理，英语重复Origins/insight而不发明零成本恢复术。P21你输定了是自信声口，P22主动心神融T魂为诱饵，不宣W已被完全夺舍。

P23–27 T阴沉/疑虑/不信却防备的摇摆保，不把心机深改无所不知。T说自己都忘本尊所在，不由译者解释为真失忆或谎骗；其九十九次觉醒愿望、W修为使睡眠瞬间结束仍未来计划。P27数百一致分身在Zhaohe先出现，P29Kunxu、P31Luotian/CloudSea接续。近三千与随后三千简称均保，不机械把每次写approx或把早先九十多次变准确九十九已完成。P32吞来的身体与分身双重叙述保，不生造纯投影无实体论。

P34as though W成真正分身保仿佛，P35能感应每身气息是本章反算路径。P36此前本无法找到，P37普通话句里蕴乾坤在此用held a deeper meaning而非藏实体宇宙，P38过去毫无把握到如今信心，不把他早说的确定性变作者实证。P39三重归功对手的短句强调保，P40气息指向根源，P41一条路/三千路是比喻，不新建真实道路法器。

P42一轮皓月光芒普通自核修复见上；P43“以…以…借…”呼令仍人声祈使，梦道采用已有术名短形，不把轮回道另强立专门术名。P44打开追梦之路和P45似岁月逆转仍感知，P46分身世界/轮回觉醒以or并留解释竞争，不统一成客观回溯时间旅行。P47明确反击策略，P48先模糊后清晰，才P49发现陨石内场景。

P51不知多久保持梦中无量观感，虚影闪烁是其分身；P52张口无限放大吞凌天侯，随后迷茫闭眼，不添加道德评判或把吞噬减为抽魂。P53数百年流转、P54又醒与下次准备W，再由P55说明W感受只一瞬，不偷减为现实过数百年。P56为何又醒/究竟几次是W问题，画面消散后新画面出现，不提前给下一章身份答案。整56没有删成长摘要；台词、默念、梦中所见及叙述解释分别保。

## 适用准根：完整判断与责任边，不是裸头替换

本批正式production-SU-001710.md 3B028E32F6499B0F81B8A68AD89271C20BD04EFD58DC89C6828B18850F163373及1708/09有效说明记本人既读的PERSONS/TITLES/PLACES/ABILITIES等完整P/C/A；这是实际读责导航，不以生产说明代旧裁定。基本神通supernatural powers、神识spiritual consciousness，专门术名按对应根，genericimmortal不乱改Celestial。

TECH当前 data/nomenclature/batches/attempts/M3-N2N4-20261011-TECHNIQUES.m5-eight-source-20261023 完整P E70E305BD0617ECD62BEA245B0B913242FF8751EC051C7F43030B25ECD1C40BB、C039DA784ECDB38021E2AA1B38F152875AB23C3BDF37B262117AD5D70A6AA8029、A ECDFDDF3FB0B7E81558AE4996D1DC7793858E7027C1F3DFEA196759950D49959；/124 NOM1289 Three-Life Art、/108 NOM1169 Dreaming the Dao, Planting an Inner Devil/明确梦道短形Dreaming the Dao。旧delegated-final original-evidence/01a11600-c1a8-7021-beb5-2532c12b1479/selections.tsv L126/L110及use-rules、对应真实独立C原表与旧完整A7C4313198B3431E229A969D097ACF803B271142E86B1464A3F6D2D323D5AE2D6有效读取继承；不能借OTHER13早期梦道状态抹掉本次术，更不能按三命字面变Three Lives。

SPECIES current cultural-20261022 /43 NOM1541 devouring soul实际完整P/C/A14:45–46读取；旧M3-species-20261007-complete/decisions-inherited.md L59锁51B40B013E0ADB7330A8D54D8421CFC72ACD8DA14CC26B8BE75898F049CEC984及producer L95/L107、旧A0C09020A68CF94B37A2DEC0A3A88CA942721D7AD18521A7DC11C8790A0322163适用。它吃一切包括自身，不能偷换soul-devourer把对象限定魂。原包实际目录名以正式记录为准，本说明下方机械路径核若有大小写差异须独立纠正，不能借缺旧build重立名。

ARTIFACTS当前M3-N2N4-20261011-ARTIFACTS.m5-eight-source-20261023 /190 NOM2253 ghost-faced sail，P6F8B859A26F2A3ED8CE789524CB3F9ECE471187A8F3B55925F393FC22B42F7DD、C6D2F9B63E9CE82B2419EC48CAA936D4FB58C7B55739A87961CC6C6CF2D06FE50、A32064F5F3B5EAAD29B1B097C17D9A3A75E537604916615353E016410CE6C2CC6及必要完整原判断已读。真正W原件 data/nomenclature/batches/attempts/m3-artifact-naming-20261007/three-natural-packages/artifact-naming.md 225104B/E2F8873E0B71A12959B5545343580273CFA3BAEEFF70793A8539AD7958EEA8E7 L348于14:47:53实读；不是同父resumed-natural-producers的AY件5340...。帆是船帆非幡，源鬼帆可在同一已知对象用ghostly sail普通省称，不把1844同字宝物合并，也不借后来血色场景重命名。本局部A未重审此帆根。

CULTURE current /18 NOM197 the Heavenly Dao，旧CU producer L38明确撤回Heaven's Dao，已完整消费有效P/C/A；物化血液/可数切分条件保，不把全篇抽象法则预先改神。/28 NOM309 蕴含乾坤在1711话语上下文旧P-CU-item-index L30准held a deeper meaning；其world/innercosmos/战局turnthe tide实际不同不能机械扫替。旧C-DD-item-decisions.tsv L20/L30及use-review U1–4、完整A0C955D9F32300971225CB56BFA9E8208F5C65E215AD555D58B334A9341FDA2C3实际读过。P50被改变的天道之血加if W recognized it correctly，不把文化根接受误作本场判断必真。

PERSONS9 NOM392 Tianyunzi、12 NOM447 Lingtianhou、21 Qinglin、61 Dao Venerable Lanmeng按当前cultural20261022完整owner。TITLES82 NOM1218原红衫子/红杉子用Hongshanzi是AY145/137对本1709/11/13/14/15的明确旧条件，不机械替Blood-Robed Boy；TITLES63 NOM870 Sacred Emperor of the Azure Dragon实际AY52完整边14:45–46已读。全称/别形不能靠音近混人。PLACES145/120/104/70 Zhaohe/Cloud Sea/Kunxu/Luotian Star Domain及原文短形在同四域上下文可省，不用古老Star Region替代；genericstarry sky不大写为新域。单位与阶境沿既准实际构式，不增英文版惯例。

## Native QA及接收边

session63290于15:26:38实际返回exit0；7完整候选378段valid=true，errors[]/warnings[]，本56覆盖全、英语非空、标题有译。selected输入与本final全bytes相同，原native真实结果继承，不伪称局部A通过等于机械QA。报告拟正式technical/{q.name}，{q.stat().st_size} B/{H(q)}。报告含1713等held仅技术校验，不把它们计可安装；validation_only两个授权布尔false是无正式写副作用，不更改来假装许可。

root原字节置本说明/报告后本人cmp冻结，root标准安装本56；只收到实际exit0再本人末cmp。旧P/C/A原件和有损竞争保，原55段有效自核不重复。本章文学可接但在实装前不算正式增量。
'''
# Exact domain name is verified, not guessed.
p=r/'data/nomenclature/batches/attempts/M3-species-20261007-complete/decisions-inherited.md'
if not p.exists():
 p=r/'data/nomenclature/batches/attempts/M3-SPECIES-20261007-complete/decisions-inherited.md'
if not p.exists():
 raise AssertionError('SPECIES exact path requires narrow check before final production')
s=s.replace('M3-species-20261007-complete/decisions-inherited.md',str(p.relative_to(r/'data/nomenclature/batches/attempts')))
s=s.replace('原包实际目录名以正式记录为准，本说明下方机械路径核若有大小写差异须独立纠正，不能借缺旧build重立名。','必要原件在正式域存在，未以旧build失效重立名。')
p=b/'production-SU-001711.md';p.write_text(s)
for p in (f,p,q):print(p,len(p.read_bytes()),H(p))
