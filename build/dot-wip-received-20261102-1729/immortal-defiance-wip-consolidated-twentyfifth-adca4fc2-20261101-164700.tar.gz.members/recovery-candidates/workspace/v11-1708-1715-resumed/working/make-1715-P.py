from pathlib import Path
import json,hashlib
b=Path(__file__).resolve().parents[1];s=json.loads((b/'source-reading.json').read_text());es=(b/'working/1715-en.txt').read_text().splitlines();H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest().upper()
def pc(n,note=''):
 p=next(p for p in s['paragraphs'] if p['paragraph_id']==f'SU-001715-P{n:04}')
 return {'source_paragraph_id':p['paragraph_id'],'source_critical_sha256':p['critical_sha256'],'zh':p['zh_critical'],'en':es[n-1],'notes':note}
def dump(p,x):p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists();p.write_text(x)
D='data/editorial/m5/local-20261101/v11-1708-1715'
p=b/'local-surfaces-05/producer/1715-P28-P36-P.md';c=p.parent/'carriers.jsonl'
cs=[pc(28,'The source reads 算出了第二次. The English takes the second reckoning as another miscalculation, following the two failures described next; the source does not explicitly say “miscalculated.”'),pc(36,'The source reads 肉身蹦, with 蹦 meaning “jump.” The English takes this as the body bursting apart, in continuity with its collapse in paragraph 34; it does not change 蹦 to 崩 (“collapse”).')]
dump(c,''.join(json.dumps(v,ensure_ascii=False)+'\n'for v in cs))
blocks='\n\n'.join(f"### C{i:02} {v['source_paragraph_id']}\n源（段patch空）：{v['zh']}\n源SHA {v['source_critical_sha256']}\n\n完整英文：{v['en']}\n\n完整mandatory注：{v['notes']}\n\nEN {len(v['en'].encode())} B/{hashlib.sha256(v['en'].encode()).hexdigest().upper()}；注 {len(v['notes'].encode())} B/{hashlib.sha256(v['notes'].encode()).hexdigest().upper()}" for i,v in enumerate(cs,1))
dump(p,f'''# SU1715 P28/P36：两真实源面完整联合薄P

真实P /root/resume_1315_1322_drafts，2026-11-01 UTC。仅两完整en+各整mandatory注，未accepted，需不同真实C/A。显示1725《逐鹿的资格！！》；标题/末鹿喻另文化案不混。拟正式 {D}/local-surfaces-05/producer/{p.name} 与carriers.jsonl。root原字节放后本人cmp冻结，才交独立C/A。原生成中文不改，整54仍制作/核读中，不把两段P当全章ready。

## 准源与准确对象
native当前global B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0；unit {s['units']['SU-001715']['critical_sha256']}。P13的PATCH-GLOBAL-0120化做→化作不覆盖本两处，本两段patch确空，heading空不是判据。真实历史 data/source/history/paragraphs-BFB1F7BD9B4C.jsonl BFB1F7BD9B4CC9C5E24F211E1BA83B0241C9D18CF65C034AFBB8931B7E1D60AD与source-units-8E0A7047DCB2.jsonl 8E0A7047DCB2B6A968360736C9C8F6B8F2CE8A27A87B0ECB0BE37D7A449E6141。54源已15:33:35完整实读，54英文已15:37:03写成；本P只所列两个语义读法，不伪称全章双核已完成。

carrier {c.stat().st_size} B/{H(c)}；每对象英文和必注不可拆接受，C可分别处置而不连坐另一项。

{blocks}

## C01 算出了第二次：不是原文明写算错
P27肉身无法承受三千魂而将崩；P29明列他没有算到找出本尊，也没算到W还能控制分身，继P30三个为什么。当前在这场反算中第二次落空由这两个具体未料到事项支撑，故正文miscalculated a second time；P28被无限算天算地算万古的夸张推进，末一转有反讽。不是由他恐惧一词就直接校字。

真实竞争1：算出可以是积极推得结果，literal worked out a second outcome/a second reckoning为计算新结果，不必错；“第二次”本身也不名错误。当前正文的mis-确实加强失败判断，注中必须公开源无此明词，不能说原文就是“算错第二次”。真实竞争2：只说W又挫败了他可得叙事反转却抹算的词链、不给其主动思量。真实竞争3：second time he had been outwitted把双方关系、施事W加得更强；作者此处未具体说这次究竟第几轮对手计算。当前选miscalculated是对P29所列两件失算的局部解释，不授逐一计算全书失败次数，也不建立万古第一次/第二次历史台账。

前半He had schemed against heaven and earth, had schemed through countless ages保算的层累、万古不机械定年；恐惧seemed保持一样比况。末with Wang Lin保这里对手处境，不把heaven/earth两次算作一二次数量证明。整注second reckoning是英译说明中的概括而非声称原中文词汇化术语；following the two failures described next是证据所在不是把下一段新增事实塞进人物嘴里。注不删除miscalculation实际解释成本，也不以读者看到注为错误正文免责。本P请求独立判断是否该失败读法足够，不预认C一定支持。出/错不静替换，不以字形接近当版本校勘。

## C02 肉身蹦：保前次崩裂事件，不定作者漏字
P34天运子身子轰然崩溃、血肉四散、两千九百九十九魂从崩溃身体爆开已明确完整过程；P35–36是散出群魂大喊，P36再次描述群魂散开成雾。英文as the body burst apart把此处蹦放回同一事件，不加第二次重建再炸，不当P36以后才第一次崩。源“在肉身蹦中”形态不整，不能只以流畅消除它。

蹦的跳跃/弹跳真实竞争：身体或碎片跃动、弹出伴随魂散开在玄幻场景并非语义绝不可能；把它看成bounce/jump不是笨读。但本段未明言碎片，正文若添fragments bouncing会增受事；若the body jumped则需把已崩的身体仍作统一跃动主体。当前collapse-event延续强，仍会损失蹦的蹦跳词面。不能把现代字典释跳当崩的许可，不能断言错字/唯一正解。整注给实际字、jump英文释义、P34连续证据、不改蹦→崩，必要公开选择。

完整引语首段是T自称知道记忆、三命也做不到、千次也不亡、质问身份；not do this不把三命本体判无用，只对已发生控制过程。原一千次次相邻重复在英语a thousand times本职整句语法收口，保准确千次数，不当另未知名词或作者有意口吃已证。中文重复原样留源，不加读者注校正。两千九百九十九源实际数保，不补三千整数；群魂含其九十多次吞过的一切众生，more than ninety不改准确99全已完成。hazy mist原模糊地不校的；代词主体群魂，非肉身成为三千个人。

## 必要准根与无外部新义主张
Three-Life Art沿TECH124/NOM1289完整current P E70E305BD0617ECD62BEA245B0B913242FF8751EC051C7F43030B25ECD1C40BB/C039DA784ECDB38021E2AA1B38F152875AB23C3BDF37B262117AD5D70A6AA8029/A ECDFDDF3FB0B7E81558AE4996D1DC7793858E7027C1F3DFEA196759950D49959，旧selections L126/use-rules及完整旧A7C4313198B3431E229A969D097ACF803B271142E86B1464A3F6D2D323D5AE2D6本作者已实际读。M3-techniques-20261011-delegated-final/original-evidence/01a11600-c1a8-7021-beb5-2532c12b1479及独立C01a11632-d628-74a0-9637-ec56e528431c为旧真实域，具体有效读责见同批1711生产说明966597612BAFC07BB7114D2AE4B09A08472D44E36BF21ACE981F37469B733A7A。Tianyunzi取PERSONS9/NOM392整名；普通魂soul不强拆固定hun/po。本两案是本源句语法/叙事解释，不是新教义、古典起源或术名构词，没有为此无关外证或虚构辞典证小说真读。

## 请求处分及边界
分别对C01/C02的完整EN+整注作真实独立比较，保准源、强竞争、实际损失。无自动原文字校正，无先行全章准许；若退任一则仅该联合另名后继，P1原锁保，其他有效已读段不重做。正式放域后本人核冻才作C输入，不把本候选临时地址当永久依赖。
''')
# Cultural joint: title + two whole paragraphs, explicitly no reader notes.
p=b/'local-culture-01/producer/1715-deer-hunt-P.md';c=p.parent/'objects.jsonl';research=b/'working/1715-deer-hunt-P-sources.md'
objs=[{'source_unit_id':'SU-001715','source_heading':s['units']['SU-001715']['heading_critical'],'source_critical_sha256':s['units']['SU-001715']['critical_sha256'],'field':'chapter_title_en','en':'Qualified to Join the Hunt!','notes':''},pc(53),pc(54)]
dump(c,''.join(json.dumps(v,ensure_ascii=False)+'\n'for v in objs))
dump(research,'''# 1715逐鹿：最低中文语义/来源与本地限界
真实研究/P /root/resume_1315_1322_drafts，2026-11-01 UTC 15:34–35实际检索并打开原站。拟正式 data/research/m5/local-20261101/1715-deer-hunt-P-sources.md。不是现成英文小说/目录，不声称全史无已准条目。

唯一采用外部源：中华民国教育部《重編國語辭典修訂本》2021，逐鹿条，https://dict.revised.moe.edu.tw/dictView.jsp?ID=118254&la=0&powerMode=0 。2026-11-01 15:35实际open全文59行，实读L20–32定义/读音及释义。检索命中和open同一原站、同一条，不装两独立来源。

词条将鹿作猎取对象、帝位比喻，逐鹿释争夺政权，并归语本《史记》卷92淮阴侯传。只据该政府辞典直接确认传统争权比喻，不宣本次独立查阅《史记》原典、不证原文最早/作者直接引用韩信情节。当前研究不需复制完整引文；关键短释“逐鹿意指爭奪政權”供C核语义，网页其他原文未整体转载。

本书P53明确王林不再畏惧洞府界任何人，才具逐鹿资格，P54更把鹿重指第三魂，不是实际野鹿或已成帝位。故采用争取目标的猎逐喻，不补帝王、国家、战国、中原、秦或皇位；将传统帝位固定映射到第三魂的政治制度无证。词条没有英文整句许可，所有hunt/deer/qualified/注态取舍由本P提出给独立C/A。

deer保源性别未定；stag会另加雄鹿、威权感，当前不选。hunt可指搜索或猎杀，在本例因“追逐/争夺目标”而取，但不证明一定杀掉第三魂而非取得/融合。compete for the prize明白却丢源最后一鹿的回扣；contend for the throne则误加本地政权目标。P54短句自行释喻，因此提出无读者注而将必要中文背景留此责任记录，仍需C/A判断是否足够，不因透明英语免审。
''')
blocks='\n\n'.join('### '+('Heading' if i==0 else v['source_paragraph_id'])+'\n'+json.dumps(v,ensure_ascii=False,indent=2) for i,v in enumerate(objs))
dump(p,f'''# SU1715题头/P53/P54逐鹿：一个局部文化联合P

真实P /root/resume_1315_1322_drafts；2026-11-01 UTC。source-native显示1725《逐鹿的资格！！》，本案只有题头与末两完整段三对象，全部明确文学无注（notes空串，native可缺键）。不是全章/全书逐鹿定名，非此前源面P28/P36准许。拟正式 {D}/local-culture-01/producer/{p.name} 与objects.jsonl；研究拟 data/research/m5/local-20261101/1715-deer-hunt-P-sources.md。root放域本人cmp后独立C/A，未冻候选不当准根。

## 准源与完整联合
native global B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0，unit {s['units']['SU-001715']['critical_sha256']}。题头及53/54无patch；P13独立已有化做→化作不泛化本处。历史source两精确原件见本批既正式1711生产966597612BAFC07BB7114D2AE4B09A08472D44E36BF21ACE981F37469B733A7A所锁，不以源目录换英文平台章号。
objects {c.stat().st_size} B/{H(c)}；研究 {research.stat().st_size} B/{H(research)}。正文对象下列zh为实际generated、hash包含原空格，题头unit锁唯一。题头没自行造paragraph ID。

{blocks}

## 中文最低义、文化实际应用与真竞争
逐鹿传统从猎取鹿比喻争夺权位，政府辞典的准确源与阅读层级见锁定研究。本文只接受最低追逐/竞争所欲目标路线；本小说P54明言鹿就是第三魂，替换了传统固定帝位所指。不能拿辞典反过来要求本场有皇位，更不认为故事在照演淮阴侯传、证明作者直接取典。source“资格”是凭实力才可进入争逐的资格，不新增谁正式授予许可证、政治合法性、道德应得或神授权利。

当前题Qualified to Join the Hunt!把资格与逐的活动保成行动资格，省题头的鹿而P53补完整hunt for the deer、P54重复deer并释第三魂；英文题不提前露第三魂。A Place in the Hunt有分得席位联想，The Right to...更像应有权利，A Contender只余人身份，The Hunt for Supremacy直接政治强而丢鹿。当前题也有新闻式形容词起句，但其主体在章内王林清楚；不是把他已经抓住目标或胜出。

P53先保with the nether beast条件和洞府界内任何人不惧这一叙述强断，再Only now truly qualified限定至此刻才有资格，不削为人物自称、不扩大成全仙罡宇宙无敌。鹿是可被追逐的目标而不换prize把活物意象擦去；for the deer的the回指中文传统喻的猎物概念，非主张已经命名一只具体野鹿。P54that deer回扣前句，was the third soul保原第三/那，而非有三魂的第三颗已知具体身份、未另加hun实体教义。三对象必须同时读，孤立thedeer会像真实狩猎而本末句即揭喻指。

真实竞争1：争夺/compete for the prize可让英语直接明白但题+末句应当如何保鹿的回扣？若P54也译prize就整个动物喻丢失；当前宁保猎逐意象而接受英文读者可能瞬时想到实猎的成本。竞争2：hunt通常含寻找、追捕、甚至杀死，源逐可竞争追求而不保捕杀；本人不许从当前英语推出第三魂必须被杀或猎物无主体。competition for power可保传统功能却本地多加权力所指。竞争3：chase the deer更字面但像已经追见实体目标，hunt兼具寻找范围；并非chase错误，只是当前全篇尚争取资格而未描追赶现场，hunt的活动外延适用。stag会凭空添雄性，因此用deer。

## 为什么本案提无读者注
本地P54一短句已主动解释鹿的实际目标；若脚注说争帝位又得立即否认此处帝位，会在本已自释的结尾加入不必要政治支线。当前英读者未必知道古典出处，这是有意不追满文化识别，不是假称完全等价。中文原也没提秦/韩信，直接加史记典源到正文会提升论述声源；若A认为无注不足须实际返修完整联合，不能由我预先标“透明”免审。阅读成本与信息差由本真实C/A判断。

## 必要已准根/非本案新增
nether beast沿SPECIES29/NOM759 REND004828，当前完整P ABF978416DFB7437D24FFDD558CAC5FCDE2CCC5D5A735AEB60D9D3322F8902BA/C075E52C8D4C69802E9A17C3A20EE564223F5D7FB514A665C2436A9B1402B6087/A3CBE25BA5BE93CBF831334B6912045769D6CAC559289F252AED653529F4DA9D3。真实旧producer-inherited L273、decisions-inherited L40、C item-review L38与完整A0C09020A68CF94B37A2DEC0A3A88CA942721D7AD18521A7DC11C8790A0322163实读责任已见本人正式 data/editorial/m5/local-20261031/v10-1508-1515/production-current-forms-02.md 1FD903BB...的完整锁，以该正式原件复算为准；不是Netherworld Beast，也不连写netherbeast。此兽从胆怯转无情属于叙事条件，不更改类根。本处和1510同兽，当前P41后53真实重新完整认识但不是换种族。
Abode World沿当前PLACES既准同owner洞府界，不由本P新立“abode realm”；third soul不是新专名，仅当前已有第三魂叙事目标，不在本案定其人物身份。

有限已查current CULTURE/ALLUSIONS/OTHER/TECH reader及items/forms相关表面，没有手持此本1715准确阳性导航；根也明确无现持准行。这个事实不证明全史无准，本P为真实新文化适用负责，不展开全史排空、不用现成英文小说。请求只此题头/两段/无注态独立处分，普通全章另外双核，其他局部hold互不代放。
''')
for z in [b/'local-surfaces-05/producer/1715-P28-P36-P.md',b/'local-surfaces-05/producer/carriers.jsonl',p,c,research]:print(z,len(z.read_bytes()),H(z))
