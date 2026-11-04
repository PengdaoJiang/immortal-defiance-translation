# SU-002060 恢复接续独立 C 临时报告

role: counter-reviewer
actual_task_id: /root/review_unit_2060
reviewed_at_utc: 2026-11-04T07:35:00Z
scope_id: SU-002060；重点六源面联合 P0012/P0035/P0039/P0043/P0045/P0053，另实际完成54段源英对读及完整英文连续阅读
status: SUPPORT_FOUR_EXACT_JOINTS_RETURN_TWO_LOCAL_WORDING_POINTS；待真实 P 回应及不同 A

本任务是用户“招不回就重做”授权下的新独立 C，不是找回的旧 C，也不是原 P。本件不替换原稿、原证据或旧责任，不是 accepted，不是 M6/M7。暂未入正式域、未冻结收据；报告字节校验只供临时交接，正式领域位置由唯一正式写入者安排并作必要作者确认。

## 1. 可立即使用的结果

1. 原 P、六联合载体和54段工作稿都已找到并核准，原 P 不需重做。
2. 在已恢复 WIP、recovery-incoming、attachments、当前正式域、相关 Git 路径历史及已给清单中未找到2060旧 C。这个结论限定于本次可访问恢复材料，不声称宇宙范围内从未有旧 C。
3. P12、P35、P39、P53的现有完整英文＋完整必注可以送不同 A；六处源面疑义都不能因此改字或宣称解决。
4. P43、P45的源面解释和现有完整必注可支持，但整段正文各有一处可定位损失，要求 P 作有界回应：P43恢复“蓦然临近”的突然逼近，P45恢复“低喝”的喝问力度。仅这两完整联合待 P；不是重写整章或重开名链。C所给方向不是已批准后继文字。
5. working/2060-en.txt 是较早英语视图，不等于当前 JSON：仍有P2 dictate、P5悬垂结构、P20旧比较、P22双重否定、P23/P36旧确定性、P43少many、P44 standing...rose等。不能用其单独证明当前稿英文连读。本次最终连续阅读直接从锁定工作 JSON 提取完整正文，未使用旧TXT代替。

## 2. 确切输入、恢复边界与有限机械核验

正式仓相对路径前缀：
- P：data/editorial/m5/local-20261102/v13-2056-2063/local-surfaces-03/producer/2060-six-surfaces-P.md，13292 B，SHA-256 FBFFF1D6016773014FC8DDE8D4DF8474BD6C9AFD4ECA62A54B102E6128A210BA。
- 六完整联合：同域2060-six-surfaces-carriers.jsonl，6792 B，SHA-256 5DDBD1EF3DCEFF60A8D9B901438715327B74E015798D024ED0FBE367BA8F73A6。

上述原件与 recovered-wip/recovery-candidates/workspace/v13-2056-2063-resumed/ 内同名恢复件逐字节相同。原 P 身份 /root/resume_1315_1322_drafts，时间2026-11-03 20:54 UTC，依其原件保留，不将原作者双读归作本C完成。

完整英文候选为同恢复根 working/SU-002060.json，19378 B，SHA-256 7C34258FB7C17A020F8A30D1227FFD7673BCA792F1C577FB41720325CC4C1008；较早 candidates/SU-002060.initial.json，19367 B，SHA-256 77F823E4581137FB6EDDE98A810DEFFCEBAB64BAAAA73AB2D5E020F8BF046E3D，仅历史，不回退。

source-reading.json，359307 B，SHA-256 6E2AF1A93FD618BC2C6EAC43E1D2A3BB809B71A5341B3207B851BD344C6DED99。本C实际调用正式 scripts/novel_pipeline.py 的只读 _current_corpus_for_assembly，当前 SU2060 为display2069/occ1、题《司南！》、54段、heading125701/body125702–125755，unit critical 3CDC2FDF05C06ED2905262302F15EA0194CFFC712821C296814A92CD96E38175、anchor 7D515FD1AA80D61FA0D1B9B05F01CE816582B0C94E42601096B6EA4B7F029605，与恢复读稿及候选一致；本单元patch全空。另逐段核了54个原基线行、段hash、顺序一对一映射，以及六载体源锚/英文/注/UTF-8字节数/hash均与当前JSON相同。源与正式库未写入。这不是标准全M5 QA或文学接受。

旧C查找：inventory-2045-2061.json的2060项只列原P和carrier；恢复WIP中对SU-002060、2060-six-surfaces的内容查找未见C；recovery-incoming/attachments同样未见；Git相关local-surfaces-03路径历史仅有P/carrier。当前历史提交94d3666fc“Receive 2056 targeted adjudication and 2060 joints”只支持P已落域的事实，不能冒作C已完成。

## 3. 本C实际阅读与必要依赖

2026-11-04本轮实际阅读：54段中文及54段当前英文逐一对读，补齐首次长输出截断的P21–34；完整原P论证和六载体各整注；从当前JSON直接打印的54段英文和章题连续阅读。先前旧TXT阅读单列为版本辨识，不计当前正文连读。边界另读SU2059 P52–60与SU2061 P1–8：前章疯子选择责任，后章深夜驻营与司南对南王称号的反感连续。只为本单元接口，不代签两相邻单元。

当前必要名链采用其已准判断，不重新裁上游：
- PLACES.m5-three-existing-20261022 的193/194/195：先由producer.reading.json准确指针读M3-cultural-transfer-20261022-evidence/original-evidence/final-combination-20261022/M3-N2N4-20261011-PLACES.producer-C7CB673C39D4.json相应项，核当前C/A同索引。实际读旧P M3-places-20261007-local-issues/original-evidence/01a1154b-0615-7310-a33f-60e1ccc150a7/producer.md第523行完整段；旧C ../01a11617-3144-7942-ac64-85f15ffa55a8/review-index.md 202–204及counter-review.md G1–G8；旧A M3-places-20261011-delegated-final/adjudication.md A01–A05/A10和item-form-adjudication.tsv 195–197。Wuxuan/Zhoulin为正文国名根，必要时state of；不复活索引Wuxuan State/Zhoulin State为强制表层。Tianla Province、Central Region的上下地类保持，P8源明确偏北不能用旧不确定说明删掉。Zhoulin是否也属天蜡洲仍不新增。
- PERSONS.cultural-20261022第98项Sinan：读当前完整相关selection/name结构/继承边以及C/A同项；旧P M3-persons-20261007-complete/inherited-decisions.md第29行、C item-review.md第105行、完整adjudication.md。Sinan是今生整名，不写Si Nan，不译指南器，不被前世名抹去。相关旧A SHA-256 3415B2C2D81753D6548150B3CB2C43CF9FA16E29CE108C437821808AE61DE2C1。
- 0078.final-m2-20261015第0项Situ Nan：当前名称结构/选择/有效继承与C/A本项读到完整条件，旧M3-N2N4-0078-20261007-representation的P第21行及完整组合条件、C第24行及相关完整用法条件、完整A实读。司徒复姓连写，南为名单字；2060P7原文已明确司徒南，允许该处Situ Nan，不把Sinan实际名全换为它，也不能反用旧“2061后揭”摘要压掉P7明文。旧A SHA-256 272D209D7EB0E7A988254B266C8DBE71E141F87A5D2E0456018D7809C20D6501。
- TITLES.cultural-20261022第28项Prince of the South：当前结构、选择、C/A同项；旧P M3-titles-20261007-local-issues/original-evidence/01a1154b-065c-7313-91c7-d8c2073b81ee/producer.md第143行，旧C ../01a115c3-0f74-7f70-af99-79e0ecbfbb49/item-review.tsv第228行，A M3-titles-20261011-delegated-final/item-adjudication.tsv第228行及adjudication.md AY05。王是帝制王爵、非独立King；2060到访王与司南分人。the prince及第一人称I不另添身份。
- 其余既有根按本章真实用法核当前正式entities/terms/aliases以及相关PERSONS/PLACES规则：Abode World、Vermilion Bird Planet、Primordial Divine Realm、Xiangang Continent/Xiangang、Central Region；Tianyunzi不带后章身份解释，Zhou Ru不并其他周姓人，Wan'er是李慕婉亲称。li/zhang/shichen保原量制，不换算、不向十丈大小添加特定长宽高；“近”及“又几里”保。没有新名、新外源结论或现成英译查询。

## 4. 六联合逐项反审

联合的全中文、全英文与全必注以正式carrier原件为准，本C不再复制整套载荷。下列哈希为该原件所载、已实算相同的整英/整注，不是选句。

### C01 / P12：支持原完整联合，源字不改

EN B186A65DC67BA0E109352E15C7644CC9B17141C3C570F50AB0D7E6B58FA23055；NOTE 862245DEA27D8ABAD196B4D0AC58DD6F571FACD10EBEBED298436B2B2AC25CF4。

“一批黑色的骏马”明确给复数集合，后文“战马/那马上/一人”聚焦一骑。先group再a warhorse能够在不将批改匹的情况下给读者可跟随的动作；英语确实选择了从群到一匹的切镜，而不是证明源字本来就写了该转接。全注恰好披露此选择。最强反案是批为匹扰动，传令一人也支持单骑，但并无安装校字。另案让全群起前蹄，反而把无明确复数的动作扩给所有马。本C支持现有有限选择，不推断每匹马均有骑手或余人职务。穿过数千士兵、停在将领前数十丈、下马次序保。

### C02 / P35：支持原完整联合，命令是解释性译法

EN D878D096D5DC2CA52F043C056CADC926CA75B8717DC2C449AAA68D6DEB8C3698；NOTE E2109C47D84C25E1AC8F8BDBB8DF1907A032A4D7A403D872DF7279F6E769A773。

P34发令、P36“随着其话语”车队渐停、P38换人后继续，是halt的连续动作支持。听仍为听，不能宣判停字正确或直接修源。listen to the march可保字面听觉，但该语境没有命令众人听行军声的目的，后文反应却是停队；现有完整注没有把解释伪装校字。Prince头及for now都适配。

### C03 / P39：支持原完整联合，数量冲突明确留存

EN 5B5F68C23C703522D5B8971060ABAEFF73E08BCC54D80D17F1DE3F2EE0D16DA2；NOTE A46489472E0121E478DE86D1863C0C1C89C4B23C45DA94CC17DCD6E4EBE052A7。

P17一万多确照译more than ten thousand；P27元帅说前营千人；P39一千多、P40千人各保，没有用一处纠另一处。前军/前营差别不足认定不同队伍，原注把不同部队和数量不一致都留为可能，不暗补九千人返营。“似能看到”被Seemingly seeing保为推测，男子由P32声口及车内连续情形可指，不新增探头或全知观测。该英语组合略显书面，但可理解，不以润色偏好退回它。

### C04 / P43：源面路线/注支持；整正文有界返 P

旧EN 8263E892D80C343BCA531EF32413179CAC913C621E6F4B5379E13D57DF0BECB6；原NOTE DDDCE44ACE07A035C327551FFD409AD1B885B597816E39460023A7158F0D6C0C。

“诸多文官降临跟随”中的降临作到来动词并非不可能；P11/P16同场已有文官与将领，后文“他到来”也使“文官将领”扰动路线有据。现civil officials and generals所得是角色类别，失去降临动词层，完整注如实披露，并未宣称将领校字已成立。支持该源面解决边界与many，不因其可读便删注。

但源随后另有“带着一股杀伐之势，蓦然临近”，不是降临疑字的同一内容。现They approached with an air of slaughter仅保接近和气势，未保蓦然的突然动作。本章要让车外侍卫瞬间紧张，突然逼近有实际叙事作用；不能说被末句恐惧自动补足。请P仅回应此点，使英文显出突然临近。可比较“suddenly drew near”方向；主语应保持老将带头、身后众人随行，不将此建议当已签后继。其余侍卫受体、老将身上煞气、发抖均已保，不要求重写整段。原187 B注可原样继承，只在P更换解释路线时才需要重审其适用性。

### C05 / P45：源面路线/注支持；整正文有界返 P

旧EN 72416E765800D08E793F3DEC59D5CDA38CB27EEBDF86868BA4DC867B46573D9C；原NOTE 6E7E027D68A0F207DF1622C5FBE03D8A1D92BAAECEFE05BD8E531DBEE67D51A1。

“一个中年降临”可勉强按省略人字＋到来解，也可能是将领扰动；前后军将场面支持general而不证明此人正式军衔。原注已声明解释性，不校字；P17男子是否同一人仍不能确定。打断小厮者是老将旁中年人，不是小厮问老将，现句未错配。

独立问题为“低喝”：spoke in a low voice只写低音，削掉喝问/厉声。目中凶光能保威胁神色，不能替代说话动作；P46全军注视、小厮不敢开口是接下来的威慑反应。请P恢复低声却厉声喝问的力度，例如比较“barked in a low voice”方向，而非改成大喊/吼得震天。此为局部声口修复，general路线和原194 B注不必改变。新完整英文需P真实确认后再C2，不由本C把建议直接当成定稿。

### C06 / P53：支持原完整联合，但晚间读法不能被抹除

EN B2DD3558074098319DFDDA2FF993658C28235CD250C018581F1276E3A22254C1；NOTE 68137BF59E68FD3F2197A1BCF37B33A58285E2103EBB200095A272FEB7C0CF43。

“从头到晚”确有晚/傍晚时间义，不能说本来就是尾。“这里的一幕/全部看清/始终”使全过程读法有根据，正文from beginning to end为这一解释路线。原整注明确写late/evening并承认末字可能标时，故可以作为有损解释的完整联合送裁。

本C补充反证强度：下一单元P1确为“深夜”，因此from beginning until evening不是无上下文的僵硬备选，而与随后进入深夜相容；但后章深夜没有证明本章眼前动作必已到傍晚，也没有推翻本幕完整过程线。采用现有正文不等于晚义已排除，原注必留，不得在生产说明写“两义均保”或“晚必为尾”。未将观察范围扩大为整个军旅人生，也未把P54将来唤醒提前写为已发生。

## 5. 54段对读记录（逐段处置）

- P1：尊重疯子决定与人人责任保，非王林替他作决定。
- P2：当前guide保提点；早期dictate已退出。唤醒已尽朋友所能，不新增强制引路。
- P3：道路与回洞府界/朱雀星/成长地三重归向保。
- P4：perhaps、三百年、如今最强与仍迷茫并存，三个疑团不提前解答。
- P5：两次whether/truly保，当前As he walked消除旧悬垂结构。
- P6：perhaps及新生选择仍归王林思想，周茹已选另起生活，不替所有故人决断。
- P7：拒绝意志代选择、停步远望保；源已有Situ Nan，非英文提前揭名。
- P8：四凡间国、偏北与天蜡洲层级保，不增修真统辖或战乱规模。
- P9：源自己称四大帝国，英语保称法，不暗改四个修真帝国或另立上级。
- P10：武轩/周临边界、大量军营和凡间萧杀保，非虚构超自然战场。
- P11：营门朝国内一侧、数千兵、竖列及似等待保。
- P12：见C01，完整群马转一骑须带注。
- P13：单膝和抱拳保，没有西式军礼程序。
- P14：报讯短促声口保。
- P15：巡团距百里、洪亮、低头静候保。
- P16：继续探查和迎护两命令保，老者中心位置表现统领，不新增具体官衔。
- P17：一万多与骑马尘土保，未受后千人数目倒改。
- P18：不善仍是文官担忧，“恐怕”保。
- P19：they say保传闻，almost everyone保几乎。
- P20：妻妾/私造宫殿及不敢说出的比较保，现稿不强限为宫殿数量超过皇帝。
- P21：as if没听见保，冷光和萧杀为显态，不证明真的听不见。
- P22：nearly fifty万、非皇族与离不开他才未卸甲的反事实因果保；he would probably保怕是。
- P23：当前seems保样子，迎接规模与不悦为发言者判断。
- P24：十万/百里为拟议排场，未译为已派出。
- P25：卑鄙/针对归下属声口，未完“我们”保。
- P26：右手一抬静场、威望不可替代保。
- P27：血战英雄、拒绝送兵、前营千人与本人在场保，不为解人数矛盾私添撤军命令。
- P28：肃然抱拳应命保。
- P29：反感南王词与不配为内心评价，不先替王林说明前世。
- P30：十丈大小不指定轴，近一里/普通衣服武者/傲然保。
- P31：隐隐曲乐、女子娇笑、似热闹的听觉推测保。
- P32：称赞舞蹈、奖赏、男子笑与原色情声音保，没有扩写身体行为或强迫事实。
- P33：习惯声响与不在意保，不把无动于衷解释为赞同。
- P34：又几里、青衣小厮由坐闭眼到睁眼尖声保。
- P35：见C02，halt解释与听字原注联合。
- P36：渐停、女子/国色一般、衣衫刚穿样子和疲惫保，未增确定性行为。
- P37：大致几十人的估计及难想象均保。
- P38：数十新女子如替换、换后行进与声音再起保；changing shifts为如替换的比拟，不立固定轮班制度。
- P39：见C03，千/万冲突与似见视点保。
- P40：千人护送不停保，没有把more than a thousand后的约称强改整精确人数。
- P41：一时辰与淫声若隐若现保，没有新增日落时点。
- P42：所有兵听闻、老将不喜保，前句淫声续指未消。
- P43：见C04，突然临近局部返P。
- P44：侍卫惧而上前、小厮车上起身尖声保。源“站在...站起”按所在位置＋起身处理，未新增先坐下动作。
- P45：见C05，低喝声口局部返P。
- P46：军兵齐视小厮、无形煞气/苍白/不敢说话保。
- P47：车内南王低吼、淫声戛止保；Sinan当处名与另一人发话保持。
- P48：老将自称Sinan、距车十丈、缓缓开口保。
- P49：衣帘掀、中年男子酒色掏空样子、阴沉转笑保；looked不把样子转医学诊断。
- P50：奉旨犒赏与有帅边疆能安为南王自述，不认证其真意。
- P51：冷面邀入、周围煞气使王额汗保；Please的疏冷由场景承托。
- P52：拒绝入营、挤笑与忙答保，没有加追杀计划。
- P53：见C06，末字时间义未决，完整注保留。
- P54：未做王反做帅、将来恢复记忆之想与开心笑保，角色前世未提前全解释。

## 6. 英文连续阅读与下一步

当前54段作为一章可连续阅读：先从朋友的责任退到王林对唤醒故人的疑虑，再切边疆军营，围绕元帅与南王的权势对峙，最后回到王林的观察和开心笑。普通命令、文官的顾虑、下属的激烈提议、元帅的强硬及南王由嚣张到挤笑，都没有被同一旁白口吻吞掉。没有遗漏源段、复制段、错误章题或悬空未译占位。

尚有两处局部文气/语义返P如上；P39的Seemingly seeing、P48的This old general自称、P50的Worthy indeed略正式，在当前中国世俗军政语境仍能读通，不追加仅为平滑的强制返工。

下一步只需真实P对P43/P45作回应并确认完整后继字节；本新C核实际差分和受影响P42–46场景，再交身份不同的A处理六联合的完整有效链与未决。若后继仅修上述声口/动作，四个原联合与两原注无需重签为新P成果。54段仍是held draft candidate，独立A、最终生产确认、正式组合与标准QA均未由本C完成。无上传、无正式库修改、无accepted、无M6/M7。
