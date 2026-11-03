# SU1975 四完整联合：独立 C

counter_reviewer_task_id: /root/adjudicate_1913_1914_joints
producer_task_id: /root/resume_1307_1314_drafts
role: counter-review
stage: M5
scope_id: SU-001975-P0043 / P0048 / P0049 / P0055
reviewed_at_utc: 2026-11-03
formal_target: data/editorial/m5/local-20261102/v12-1969-1976/local-issues/counter-review/1975-halves-and-dragon-ghost-C.md
state: candidate; independent A required

## 结论先行

**四项均支持：P43 的242 B正文＋252 B整注；P48 的106 B正文＋notes键缺省；P49 的41 B正文＋228 B整注；P55 的325 B正文＋231 B整注。没有强制返修。** 三注均是本次支持的不可拆联合条件。P48缺省不是null、空串，也不是漏审注释。

支持不等原文歧义已消除：P43的parts损失三半及两次一半的计量张力；P49的英文不真的同音；P55选择续行then而非重复again仍有损失。P48的Black Tortoise是本次负面对照的新用法，不把1544石化兽体或1542战将根扩成同一owner，更不把龙鬼认作其中任一玄武。Immortal Clan的同形沿用保仙罡政治共同体与旧833太古谱系的范围未决，不作全体同一登记。

## 一、受审字节、源与完整载体边界

本人完整读正式P，包括所有理由、反案、四个完整EN、三条完整读者注与P48缺省声明：

data/editorial/m5/local-20261102/v12-1969-1976/local-issues/producer/1975-halves-and-dragon-ghost-P.md
11694 B／SHA256 4D59490A58FC03B85CFFC66C0143C94CADD782C4FD2AD495CD7E028D1AD912E3。

parent已接收提交6606e694；生产者为另一真实任务，本C未参与其P。准确完整载体取该件“准确完整载体及注态”的四个小节，不假定另有独立JSONL，不在C另写替代正文。

研究原件 data/research/sources/reading-extracts/20261103-su1975-turtle-and-ghost.md，2262 B／8BBA43E65E9CB6D3307CBEC6F007EE0A444159B2D6D10E3C756582458B3662AC，全文实际读。下述网页访问另属本人，不冒P既有访问。

本轮直接读 data/source/history/paragraphs-BFB1F7BD9B4C.jsonl 中 **SU1975 P35–56，共22个完整中文段**，核三色对峙、龙龟形貌到龙鬼命名、军阵煞气、崩溃／倒卷／凝形／死亡的连续动作。没有重读本章全56段或其余52段英文，不签题名He Comes!。P引文省段首排版空格，内容与critical原生核对相符，未改中文。

标准 scripts/novel_pipeline.py 的 _current_corpus_for_assembly() 独立生成并核定四目标的原文、source_line、critical_sha256及逐段patch_ids=[]；四EN及三注字节/hash复算全符。机械比较不代文学判断。

SU1975为display1984／occ1《走来！》，56段，heading120585，正文120586–120641；unit critical B3B58A432412145E7A9045CB7B79DE7D178BB6A5C7E80FBD454063D927C12CE5；anchor 00719DCCB657BD47717B0C0FEA6A3E45762E5A014CC2DA47250E1910386921E5。

完整联合锁值如下；全文均只取锁定P，注不截短：

- P43，source_line120628，critical 6802523397CAD9939294283A0F1FDC24673B6F3CAB9882BBFDE675E55F74761F；EN242 B／73CF30AD0B7FAEEE0B4EE13748C643457DC8EC2E684123F94D6418836E01CF9D；整必注252 B／24925D31C4787102257BF64242B21C4DB70324F8057D2DA0B678F1E2F3B40F8F。
- P48，source_line120633，critical CE801669E66FAFDA7A0A865A4AEA98D3ABEB037880BAFD22FF15D72DE05268FE；EN106 B／82E66971388C4FE0C2E74A9A6CAF6B8300DFE5ECD9483694DD2965D3FBB04BA8；**notes键缺省**，无隐藏注。
- P49，source_line120634，critical 64FC81C510E8CD900B77E2BF047D6E5BD5080B128A5857FEE3A43EAED7E2EF6A；EN41 B／FB365C0A4377073506CB4B395FA39C0B7A8CE0C123E6559C73E599EEAC867A09；整必注228 B／4D940FD9BA3D8D0C80CD8C9D5BF9C4DC2DAC9E926C464755A4DEAB0C7A82840C。
- P55，source_line120640，critical 4A9683D801557DB60E5EB76D4C4AD48D29828D14AE0CCD4F30C08306F0D7E4DE；EN325 B／D27C5FFC7D439DBCACF24EC0BF15DC6679D27D402DB54B0BC6BDD007D8D60097；整必注231 B／2153E968844454462C3024B1558954493A035E84AECF49C1B809C52D6D011163。

内部验证输出用来显示缺省的空值不是正式carrier添notes:null；P48正式注态仍为缺键。

## 二、必要文学根：实际接触及许可限

### 2.1 龙鬼／龙龟：本锚直接根

本轮完整读 data/nomenclature/batches/attempts/M3-N2N4-20261011-SPECIES.cultural-20261022.producer.reading.json 中39、84的展开全文，含current projection、候选、selection、N2/N3/N4、原链和实际用途索引限制；同stem的-counter/counter-review.json与-adjudication/adjudication.json对应完整行也读。

39为NOM-001432／TERM-0726／REND-005271，subject 5BCA1E28F87C40ACE7DF973AC4537D2314A7ABED8E2B19B8B8D7135AEBC544D4，主形dragon-ghost，直接源锚正是1975P48。展开引用原件 M3-N2N4-20261011-SPECIES.rework-01-20261015.producer.json 实际核SHA D845478AE0894B00674C15A3BF20910A203D1C4B419CAF3A150E65244633BF41。大写Dragon Ghost只是旧候选，不据其出现恢复为当前形。

84为NOM-002630／TERM-1740／REND-006291，subject 7FC17DF5F01FFE76F6270DE1407CFEC44578A2C5CC3F69BB4C1ECD12A70A1004，dragon-turtle承复合形貌；不同出现是否同体另判，不把龙鬼与玄武合名。

直接旧文学原件在 data/nomenclature/batches/attempts/M3-species-20261007-complete/。实际读：
- decisions-inherited.md完整55／105两项，item-review.md完整48／93两项；producer-inherited.md责任／边界及27行1975判断。
- 接续producer.md责任／覆盖顺序，decisions-final.md责任、唯一消费方式与明确保留106主形段；counter-review.md责任、覆盖顺序及相关限制。不是重读两代106项全文。
- **完整adjudication.md**，6654 B／0C09020A68CF94B37A2DEC0A3A88CA942721D7AD18521A7DC11C8790A0322163；**完整form-review.md**，6154 B／C4546E2788E3C99FAA7124C8CA1E925EDF85B20A588C20D0765F7FD8A82BDEAC。

旧主P为01a1154b-068d-76c3-b8f9-0298ea83972b，承接01a11480-8300-72c0-8663-34fd066c3cb8；C为01a1157b-60bf-7d20-864f-097978ad96f2；A为01a0b8cd-4168-7bb2-a7fd-afa33b150d85。选择表51B40B013E0ADB7330A8D54D8421CFC72ACD8DA14CC26B8BE75898F049CEC984、接续final F900FFF6F16BAD9AB62E6704F70FDA6BA412D1BD3E40E478A51DF4BBFF9958E8及item C 2E89571B087B709F6C7D985E1411031CD2911DAA973B5EAE32DEB429BF0057BA复核未变。

首轮合并显示局部截断后，两个目标原P整行另补读，不把截断冒完整。真实许可是军魂／煞气名，不是死龙亡魂；原文明否玄武，龟／鬼谐音不可强造英语替代。空结构索引不等无用途；本次未宣称把历史全部实际用途资产又读一遍。

### 2.2 Black Tortoise：不同场景准根只供比较

本轮完整读并核锁 data/editorial/m5/local-20261031/v10-1540-1547/local-issues/ 下五件有效链：

- producer/1542-1544-four-symbols-P.md：16521 B／91E2894497A1FFE61B97CDC3A0FFAB3A272C24DFD007F40EE37B161C8A32D335。
- counter-review/1542-1544-four-symbols-C.md：16630 B／2D5E129878A70444440F4AA2EE1238E745F9566F4D60D6DB80454F07D0143001。
- producer/1542-1544-four-symbols-P2.md：6457 B／3EF19AF4D91C497725216F3E4F04910B9340D316F8D7BB4BBE2BDB8F058B43DA。
- counter-review/1542-P33-four-symbols-P2-C.md：4261 B／151919673D53290DBD0AC5DD480A5E66BD7F8F196CE1FCA4D1AF7E39FC34477E。
- adjudication/1542-1544-four-symbols-P2-A.md：23737 B／EC2FAEF1B1C4E608C249E4B7F31D0281B3D60DB2E042D4626272ACF84978D4E2。

该链P/root/resume_1331_1338_drafts、C/root/review_1334_source_control、A/root/adjudicate_v09_pending_chains三身份互异。原P33地名错误由P2完整句覆盖，不因此新增1975兽称owner效力；此处不重裁旧九对象。

它确已另准四战将和石化兽体中的Black Tortoise，并保Dark Warrior／Black Warrior／Xuanwu真竞争；战将、兽体、圣皇、宗族、器物、口诀不能归一个对象。全链明认Tortoise压低武与蛇的即时意象，未述蛇不证明无蛇，Warrior也能是神兽复合名而非普通人形。这些代价与边界继续有效。

该链研究 data/research/m5/local-20261031/1542-1544-four-symbols-C-sources.md（2099 B／910265F240D13AC9BD0F1935F82F581213DA6C320F323457B7E345CA1906B2C7）亦全文读。旧访问归原作者；本C馆页访问如下。未为此另开1083、各学校／器物／口诀全套历史，不冒称读了旧链所列每一更早原件。尤其ART286 Dark Warrior与CULTURE150 Black Warrior的对照，此处消费完整有效1542链保留的边界，不声称本轮另展开二者current原项。不同owner的准根是可比较的文学依据，不是本次否定句已经获准。

### 2.3 Immortal Clan：不能沿同形暗并owner

本轮完整读ORGANIZATIONS cultural-20261022 current51展开P及对应完整C/A：NOM-000833／ENT-0359／REND-001925，subject 654E71986FB7D88374A198561415A98D950A125BDFF645A4D229A126A0CCA3D7。原件 M3-N2N4-20261011-ORGANIZATIONS.final-20261013.producer.json SHA 61FFC1672077FE94288E7B9EAF353A188D84E82748D3B5957BDB326FAE01BD58实际展开核锁。

直接原件在 data/nomenclature/batches/attempts/M3-organizations-20261007-complete/：producer-inherited.md128、接续producer.md责任／覆盖及44行、item-opinions.tsv53、group-opinions.md完整G05实际读；adjudication.md全文读，8811 B／FF44D2670607A5582682B89FA6960F55014E079D913DE404E13E158386CEAC16。大段显示中G05被截后另完整补读。未重审211项。

正面许可和限制同时存在：旧P44明确晚期仙罡总体可沿同形Immortal Clan，**不是将该政治共同体自动绑定930太古仙族833**；旧A亦保总体范围未证，散灵自命共同体也不同。本P48由当前皇宫黑甲禁兵与仙族称名的叙述关系支持局部Immortal Clan，不将所有修士称仙族、不宣每人同血统、不混散灵自命群体。P说沿“准确当前根”不能读成获得这些合并许可。本C支持这一完整句的名词应用，不新增owner关系。

P对TITLES101／108、Little Biao、稀松等的全章自核说明，不属于四目标中的新对象，本C不借摘要代签未交段，不重复已完成的1972／1973等核读。

## 三、本人实际外证接触

2026-11-03约13:42 UTC，四页均成功打开并读实际返回的必要正文：

1. [教育部简编本“龟”](https://dict.concised.moe.edu.tw/dictView.jsp?ID=17206&la=0&powerMode=0)：完整短条目，动物义guī；其他读音不搬入本句。
2. [教育部修订本“鬼”](https://dict.revised.moe.edu.tw/dictView.jsp?ID=4297&la=0&powerMode=0)：完整短条目读guǐ。二条合证当前普通话声调不同，不证明小说作者使用古音／方言；鬼的词典首义不能反推本兽为亡龙魂。
3. [教育部修订本“玄武”](https://dict.revised.moe.edu.tw/dictView.jsp?ID=112159&la=1&powerMode=0)：短条目含龟蛇合体，支持龟象对照的文化基础；未直接读取其引用古籍全篇，不移入北方、水神或星宿身份。
4. [河南博物院赵乐“四灵纹彩绘陶壶”](https://www.chnmus.net/sitesources/hnbwy/page_pc/WeeklySelection/CoveredPaintedPotteryPotwithFourSpiritsPattern/list1.html)：返回正文45–50行使用Black Tortoise对应Xuanwu，并说明龟蛇复合。这给专业英语对应正证，不证明它只指普通乌龟，也不使英文蛇意象自动可见。考古、时序与天文解释不移入小说。

上述各仅支持有限内容，不证明作者直接借某文献、龙鬼现实存在、四象唯一定译或书内生物同一。没有再次访问旧AGGV失败页，没有现成小说英译输入。本文不将P或旧C/A的访问转署自己。

## 四、逐项独立文学判断

### C01 — P43：支持242 B正文＋252 B整必注

正面依据是现场三色布局：P39只见紫与金两日，P42黑气成衣，P43天际黑暗扩展，于王林与皇宫前形成黑、金和中紫。three parts保三分布局、seemed景象判断及紫阳居中，不另算三颗太阳或三等份面积。around him接全身气的包裹；splashed ink承泼墨；wildly承疯狂。As使凝衣与扩散紧接，虽立刻未另用副词，未拉开时间或写渐慢。before Wang Lin and the palace承他与皇宫前的场域，不写二人在宫内或王林在太阳之间。the purple sun承前已见紫日，不补其内两身或据Twin称号另算三席。

**three halves是真实且可行的反案。** 三半与连续两次一半不必是数学错误，奇景、夸张、不严格量度都可能成立。不能因parts顺畅便说halves不合法。当前英文不仅将三半变parts，还将后两处一半简为one，故半量反复及数目张力均减弱。注承认half-measure与numerical tension，不能宣称损失归零。直接three halves会更早让读者接触源面异样，未必坏。

我仍支持本选，因当前可见关系由颜色及居中位置明确承担，parts未擅改到two／thirds，也未断原异常不成立；整注明确把three halves交还读者，并标英语缩限。注中not establish three equal shares防parts被误成精确均分；not correct the Chinese只是非勘误声明，不等正文完全保半量。布局可读性与源面异样之间确有取舍，本次联合有足够正证与明确披露。**删除注、缩成“中文原误”，或据本例机械改其他半量，均不在支持内。**

完整段从凝衣、墨染到三色景象，叹号保威势；不凭划分添对等实力、三方正式联盟或三轮太阳。注亦未作这些断言。

### C02 — P48：支持106 B正文＋notes键缺省

**not必须保且已保。** 这是旁白明确排玄武、报仙族特有称名，不是王林猜测或兽自报。SPECIES39准确覆盖本锚dragon-ghost，保军魂／煞气凝成的名，不倒为ghost dragon或死去龙魂。小写连字符及the沿真实主形和已见对象；双叹号保命名冲击。P47龙龟只先呈形貌，不取消随后转名。

Black Tortoise在此须独立接受。当地先写龙首龙尾龟身，继而明说不是玄武，英语可识别的龟象神兽名使“为何排除”直接可辨。专业对应和旧1544不同场景准根提供正面文学依据，不意味着本兽是那一石化兽；否定恰阻止等同。the可作惯称／原型式比较，不把旧兽当当前在场唯一候选，也不宣宇宙只有一只玄武。

Dark Warrior／Black Warrior可以指龟蛇复合神兽，不必误成人，优势是保武及玄的幽深神名意味。Xuanwu保音并减少先选形象，也真可选。当前Tortoise更直接衔接龟身→否认玄武的辨名，代价是武、幽深及蛇的即时形象下降。**龟身不证明全部传统形象，未写蛇不证明无蛇，大写不补回损失。** 这些竞争不一般性禁用。

Immortal Clan had a distinctive name for it把“在仙族有一个特有名字”英语化为群体持有称法，不添他们此刻新造名字的动作。distinctive保特有，不强宣其他群体绝不能使用；过去时随叙述，不断名称已废。Clan按前述政治共同体边界，不借833合血统。

缺省注在本句足够：否定和旧名／新名对照由正文完整承担，没有需注掩盖的源字改动；不必每次文化名称都详释武／蛇。P49语音注只管龟／鬼，**不能反算P48已有文化注**。本支持的缺键是实审全句和节奏后的选择，不是透明名称免审。

### C03 — P49：支持41 B正文＋228 B整必注

Turtle, ghost保两个字的意义顺序，使龟形转鬼名；短对举及一声叹断仍在。two characters说明已列龟、鬼两单字，不把一只兽改两只、一个复合名改两个物种。原“一字同音”压缩地谈单字的同音关系，英文显说对举的两个字符，是有元语言成本的展开，而非机械将中文数词一校成二。当前整句不增源中未列的字。

**one sound保原同音断语，不可当标准音学无条件判断。** 标准普通话声调不同已由本人实际词条核得，整注给guī／guǐ，把same-sound assertion归源，不使读者误信turtle与ghost在英语同音。注先以无调gui呈同一拼写，再显声调，服务本双关而不造古音／方言出处。正文不另造押音鬼名，符合龙鬼准根边界。

更音显的gui对举会让声音更早入正文；same syllable, different tones会在标准语音上更精确，均非坏英语。前者增加正文解释，后者替原断语改判。本次“意义对举＋保源断语＋注分声调”的联合能保短促语气及解释诚实，代价是正文不能真实重现声效，长注又打断冲杀节奏。支持不是损失归零，更不是字典证明作者说错。

**整228 B注不可删或压成“它们是同音字”。** 声调差别与英语不相似两条限制都必要；不得增“作者使用古音”抹差别。注没有把龙鬼归死龙魂或玄武变体，未越P48否定。

### C04 — P55：支持325 B正文＋231 B整必注

本人实核的事件程序：P46–50众兵凝煞成龙鬼；P51–53兽颤抖崩溃，兵士吐血倒卷；P54黑云过门、建筑腐朽；P55倒卷者仍骇然并惨叫，黑云掠体、重新凝为黑发王林之时，齐死成残骸；P56才随风灰散。**龙鬼先崩不等士兵已经死过。** 但先前未写死也不是复死绝无可能的证明。

then给再的接续动作读法，依托倒卷后又遭黑云掠过的实际程序，不默认死者第二次死。again仍有力：可能同群再死、死亡事件重现或未说明的超常关系，不能用常识封死。现英文确缩限到序列、少重复性；整注保renewed or repeated death event且明说不补复活／不否复活，留下竞争，不把再诊成错字。**并非有注便可任选**：支持有具体现场动作依据，别处再不得自动套then。

when统摄掠体与凝形，把死亡挂在该事件时间框架，不像after推成完成后的另一个时点。when主句再then稍显叠接，但能承担再的序列意味，不变成晚些时候。once more只对应重新凝形，不能冒作死亡again的替代；不可说一处once more已经保全部再。

完整句其余内容亦支持。首句仍是倒卷的数万黑甲兵，aghast承骇然，未写成已死者惊恐；screams shook heaven and earth承惊天动地的夸张，不细数声数。Wang Lin's cloud在已明化云的连续场景中正确回指所化黑云，不造另受其操控的云；本句不再重复black修饰cloud是回指压缩，不许可变云色。it同云、their bodies同群，square inside the palace保宫内广场，black-haired王林为重新凝形结果。重复tens of thousands保规模，died together承齐齐而非逐个in turn；reduced to remains保死亡残骸，未提前接下一段随风灰散，也不改成仅倒地未死。

231 B整注必须随该正文。neither supplies a resurrection nor establishes that none occurred是认识限，不偷断复活实际发生／未发生；它不把军魂兽崩溃认作首次士兵死亡。A应裁此全文与整注，不只裁then一个词。

## 五、交付边界

四项支持仅限首节锁定完整原P联合，真实竞争、三条必注及一缺省注态均保。没有中文补丁、正式稿改写、全局名／owner并合、其余52段／题名签准或M6/M7。旧源异常不静校，旧P/C/A不改；独立A仍须对本P/C完整有效组合给处分。root为唯一正式接收与写入方，本件在仓库外候选交付，不冒已安装正式结果。

