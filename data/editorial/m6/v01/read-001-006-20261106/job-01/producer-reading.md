# TR-V01 M6 producer：SU-000001—SU-000006 连续审读

本片段生产审读完成：285 个源段全部逐段双语对读，六章题和完整必要注已读；精确候选又按章序作为英语小说独立顺读。提出 6 个 `en` 字段修改，279 段英语不变，章题与全部 notes 不变。本人确认 `changes.json` 中的准确候选；冻结身份和最终文件哈希见 `output-locks.json`。这是 TR-V01 内部连续片段的 producer 交付，不是全卷 canonical subject，也不是独立 C/A、REVIEW complete 或 APPROVED。

## 身份、版本及实读边界

本次真实 task_id 为 **01a1ae56-dfee-7e10-8d06-f19e96340eaa**，仅取本 job 宿主 `stdout.jsonl` 唯一 `thread.started` 记录；没有采用 owner 或继承环境 ID。宿主 `request.json` 的请求字段与启动参数均为 `gpt-6-astra` / `xhigh`；未换模型或 API，也不声称独立观察到服务端不可见路由。

准确基底是 Git `edb8cca217b424e02b647f79716cbddfaba9e7fc`。六份正式英语的当前 bytes 与该 Git 完全相同，已先锁后读。中文仅取 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 的上述 source_unit_id / paragraph_id / zh_critical 与 `data/source/history/source-units-8E0A7047DCB2.jsonl` 的六个单元、题名和绑定；全 critical 身份为 `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`。`source_line` 只作源位置，未当作 JSONL 物理行。

M5 accepted 继承指定 `676cd0d2361d45efea7d6967ba5e46fd247fc569` 基底。已完整读卷入口 `data/editorial/m5/local-20261028/v01-eight/volume-producer-reference-correction.md`，其指向的原 `volume-producer-dossier.md`（24248B，SHA `121F752180A9109139D3776E9E51161CAE8E7C75B40871E6BC97499C25E7F099`）只读本片段必要责任、开篇、声音、命名／源张力与原件导航。原 `/root/m3_final_four_repairs_c_20261018` 对 SU001—004、006 的 M5 生产，原 `/root/complete_su220_draft` 对 SU005 及卷包合成的责任均保留；这些旧身份来自原件，不是本任务代签。本人实际新读只如下表，不把原作者全卷或邻景读域移为本人完成数。

根 `AGENTS.md`、style guide、taste profile 已完整实读；workflow 只读本职上下文、卷级阅读和 M6 条款。未读取整个执行入口、其他角色待办或历史流水。未邻读 SU007、卷首 metadata 或其他原文单元；已准命名载荷附带的后出用途条件只作许可边界，不计小说完成覆盖。

## 完整覆盖与连续场景判断

P/T 后缀同序，一对一；每行范围包含全部端点。

| 源单元 | 实读源 ID 范围 | 段数 | 英文章题（保留） | 修改 / 未改 |
| --- | --- | ---: | --- | ---: |
| SU-000001 | SU-000001-P0001—P0100 | 100 | Leaving Home | 2 / 98 |
| SU-000002 | SU-000002-P0001—P0040 | 40 | Immortals | 0 / 40 |
| SU-000003 | SU-000003-P0001—P0046 | 46 | The Tests | 2 / 44 |
| SU-000004 | SU-000004-P0001—P0036 | 36 | Heartless | 0 / 36 |
| SU-000005 | SU-000005-P0001—P0037 | 37 | The Journey Home | 1 / 36 |
| SU-000006 | SU-000006-P0001—P0026 | 26 | Snobbery | 1 / 25 |
| 合计 | 六个完整单元 | 285 | 六章题全部读完 | 6 / 279 |

**SU001：家内温度、让出机会、乡邻贺喜、宗族宴席与离乡。** P1—14 从书本、木匠手艺和县试建立孩子对外界的向往；P15—44 的四叔不是无条件替他铺好仙途，推荐、试试、若被收取仍可辨。父亲既郑重训诫感恩，又给孩子落选回家的退路；英文不把两者磨成一条成功训言。P45—58 村民将推荐传成录取，旁白 P49 点明这种滑移；保留这些貌似相互不一致的话语。P59—90 公开奉承与私怨、王卓挑衅与父亲羞辱感有具体说者，未调和三祖父的前后叙述。P91—100 的新衣、甘薯、父母送别及父亲重新显老，保住家庭物件和期望的代价。两处修改只澄清 P86 被轻视的儿子和 P96 所回指的时间。

**SU002：车行、族宅、来使、飞行与山门。** 40 段全保。青年冷峻而对王卓另眼相看，王浩主动亲近、藏盒和急欲入门，王林畏惧与向往并存，声音可分。飞行的迎风疼痛、闭眼警告、来使气喘与落地放手均可跟随，未添保护法术或把速度下降写成力量等级结论。P30—35 从可感景物转为宗门往昔的叙述扩展仍成立。P29 的“一刻”是落地时点，P33 的“虚空”是空间；未借词头把它们变成时长或境阶。`Immortals` 的题名可承人物所见与乡人称呼，不补真正不死认证。`site of ... sect grounds` 略重，但确实指整个处所；本轮没有为了省几个字而改其对象范围。

**SU003：反复落选、王卓获选、王浩献盒、王林受拒与毅力测试。** 三个独立 `Not good enough.` 及 P37—38 的三词打击完整保留；这不是可删的冗余。王浩的祝颂、献盒、对王卓回击都有行动目的，不用现代俏皮话取代讨好。盒中物由中年人识别，“看来被修真者封印”的推断资格仍在，药童不因此成为已正式拜师者。P41 救援须喊放弃、第三日失败送回等条件未丢。P42—43 王浩另去丹房而三人同离的原叙次序保持，不另编分队。只改 P8 的生硬搭配和 P17 两个人名／称号之间的句法入口。

**SU004：攀登受伤、怜惜而不收、末刻失败、获药与剑阁希望再灭。** 36 段全保。少年的手、膝、脚趾、血迹及逐渐只能靠手爬行的动作不断裂；怜惜的黄脸中年人与最终冷眼宣布的黑衣中年人没有合并。`The Great Way has no sentiment` 仍是叹息中的命题，不变为译者认可的宗教教规。五丈、再一丈、再一丈、再一步及退到十多丈外的局部空间动作保全；剑灵只被说成能认可的存在，不加唯一身份或数量。`Heartless` 可同时承测试的冷酷与少年的受伤经验，不需要改成教义式标题。日期的“两天后／第二夜／第三日日出”与下一章“两丈”照有效源和旧生产限度保留，不新补算式、时间或距离。

**SU005：绝望归途与尚未获知结果的庆宴。** 希望而来、绝望而回的对句保留；族人过度庆贺与三父不同心态并置，未压成“大家都误会”。P13—17 家族关系以王天水为相应中心；P23 已用批准生成文“铁柱父亲的大哥”，与未改 patch 同一源，不复活 SU5 旧 hold。青年忆及自己入门的庆贺，又离开并命其处理世事，这种矛盾仍属人物。P32 将 `you're an immortal now` 改回将来指向，同时保下句父亲自称“王家有仙人”的兴奋话语；不是替人物做境界认证。P22 只在议亲，母亲末尾悬问不提前引下一章答案。

**SU006：落选、护子、翻脸、财产争执与四叔威吓。** 王卓明确未见后两次测试，只说听闻；他的资质判断、四叔护子、旁人恶评均保声源。父母从失望转向担心孩子，`next life`、`don't do anything foolish`、`see us to our graves` 的绝望与挽留完整，不把孩子定成已经计划自杀。P11 去掉增出的手足关系；其余父辈／叔辈排行按当地说者保留，不据一处修订重建族谱。P10 的未分家产与 P19 的夺产控诉仍是不同人物的说辞。P19—20 同一长段怒斥按英语连续对白分段标引号。四叔最后是威吓，不写成实际纵火；末段停在长辈反驳，不借未读 SU7 补一个结局。

## 六处具体修订及取舍

准确整字段 before/after、目标路径、segment ID 和 source ID 只在 `changes.json`，这里说明判断，不重抄未变全文。

| 锚 | 改动核心 | 判断与限度 |
| --- | --- | --- |
| SU001-P0086 / T0086 | `his son` → `his brother's boy` | 同段有两个父亲，旧代词容易读成王卓父亲连自己儿子也瞧不起。源“对他的孩子”指二弟的孩子，下一句才比较自家小子与铁柱。显化已唯一的关系，不提前补 Wang Tianshan 名字。 |
| SU001-P0096 / T0096 | `By then` → `By the time of the feast` | 旧句紧邻明日来接，可能把三人结果的预期提前。源先说几天后庆宴，末“那时”回接庆宴；保原明日接父母的安排。这是回指澄清，不重新校算全段日期。 |
| SU003-P0008 / T0008 | 改为 `His face fell. Bewildered, ...` | `With a fallen face and bewildered eyes` 不自然。保全部力气仿佛流失、神情黯淡、茫然去左边和沉默，不删心理层次；新分句贴近被拒后的停顿。 |
| SU003-P0017 / T0017 | 在 Wang Zhuo 后加 `that` | 无标记关系从句本来可成立，不能称为事实错译；此处两个较长的名字／师门称号紧邻，补标记减少首读歧义，既准名形与称谓完全不动。 |
| SU005-P0032 / T0032 | `you're an immortal now` → `you'll be an immortal!` | 原“以后”有将来指向，旧 now 抹平这一点。将来句和下一句当下兴奋断言均保留，不为父亲整理更严密的修仙逻辑。 |
| SU006-P0011 / T0011 | `Second Brother` → `Second` | SU005-P0016 明说此人为王天水的五叔，SU006-P0011明说是刚才坐在父亲身边的五叔，原呼“老二”而非“二哥”。原 M5 说明所谓“P11五叔对二哥用Second Brother”与实际源不合，本次仅纠正这句英语。可选 Second Nephew，但裸排行已有邻场支撑且不再加关系词，故取 Second。 |

SU002、SU004没有为显示产出而改写。六章中常见的父母期望、眉眼神情、失败判语、亲戚奉承／恶骂虽重复，却分别累积人物压力；未以“更快”删掉。拼音本名、家内小名、排行和师门称谓也未为统一表面而全部换成同一种称呼。

## 必要完整注与命名／源证据

六份 unit 级 notes 是既有生产说明／引用，全部保原文本。另有且仅有一条段级 notes：SU001-T0076 的 `/segments/75/notes`。窄检发现该字段后，已单独完整补读，并连同 P71—79 的整段对白再顺读。其说明 critical 实字为“修仙体制”，在万中无一的上下文中按 aptitude/constitution 表达，既不改中文也不冒新校源；正文与整条注一并保留，未把它截成仅保一个词。此前正文显示未展示该注，不倒称第一遍便已读；最终覆盖包含这次补读。

准用不是孤立词头。全部准确路径、bytes、SHA、Git 及实际读取范围见 `input-locks.json` 的各行 `read_scope`，整表未逐层复制到本件。主要承接如下：

- 当前 entities、terms、rendering-candidates 和 accepted dossier／receipt 的相关行，配合 WANGLIN 的 P 导航和 A `/item_adjudications/0—1`：Wang Lin 本名与 Iron Pillar 家内小名有各自叙述／呼语位置，不造铁姓或英雄封号。原有效判断和旧读域按 M5 原责任继承。
- Hengyue School 另读 `M3-organizations-20261007-complete/producer-inherited.md` L139 的完整原段；学校头是师授共同体，不是现实学校、僧团或现实衡岳。Sword Spirit Pavilion 以当前 PLACES 的 ENT-1012 / REND-004370 为准，具体阁宇与旧 institution 词头分开，不因旧表中带连字符的名形仍可见便倒退。
- TITLES 固定 Git `242df26b1efe6139c420bf3d34b7f1e602ccaccb` 的现行领域 handoff L9、169、170、173、175、176、177，实读完整 conditions 与 effective_sources 的原P整行：High Immortal Daoxu／Immortal Daoxu 保家人口吻，Junior Martial Uncle Daoxu 保师门辈分；alchemy room、registered disciple、Third Senior Brother、alchemical attendant、Office of General Duties、sect leader 各有职能和上下文限制。对应当前 A 本项处分已读。未因白衣／黑衣或后出名字给这里补实名。
- `M3-species-20261007-complete/decisions-inherited.md` L12、L76 的完整原选择：immortal 的凡俗类称不证明永生；sword spirit 可择人但不证明每把剑都有灵，也非死者魂。元婴期、灵根、里／丈及其他未改已准用法承对应 M5 原责任与当前正式表，未重选整个词族。
- 大道无情读取上述 Git 的 ALLUSIONS `actual-use-current.jsonl` L296 完整有效 N3/G06/U083/U135。SU004-P0009、SU005-P0028 是两位说者的叹息；no sentiment 不升级为邪恶的 no mercy，也不以后出斩亲段反证此处是一般宗教命令。
- NEW16 的三姓名当前 P 指针、A `/item_adjudications/0—2` 及现存 `M5-local-naming-20261022/opening/english/producer/english-proposals.jsonl` L1—3 已取用，读取完整7／4／4用途及限制。Wang Tianshui、Wang Tianshan 不释名、不提前实名；Little Tiger 的资质是人物估量，不证明实际测试或取名缘由。王天水五叔的领属中心在完整许可中也明确。
- SU005-P0023 的 `PATCH-M5-20261022-L276` 已读取，生成段带该 patch ID；本次没有编辑中文。原载荷中当时的 SU5 疑点由当前 B180 和有效 A 的优先条款覆盖，不能复活历史 hold。

若当前表指向的领域历史包在工作树中已不保留，本次只取原 SU005 生产说明明确指定的 Git242 单文件 bytes；所选 P/A 哈希与当前 receipt 相符，不检出旧树、不恢复 build、不按 hash 全库搜索、不建搬迁表。遗留格式未有 `original_record_ref` 字段的相关记录，按其实际 P/A pointer 与域内 handoff 读取，不为统一字段重造证据。

SU006-P0015 和 P0021 的完整英语载荷继承原有效链：P `/root/m4_bilingual_counter_astra`，C `/root/m3_final_four_repairs_c_20261018`，A `/root/m3_final_places_wanglin_a_20261018`。本次实际完整读下列原件，精确 hash 见输入锁：

- `data/editorial/m5/local-20261025/su6-two-sayings-english/original-evidence/m4-bilingual-counter-20261018/producer-en.md` 及唯一 `english-proposals.jsonl` 两行。
- `data/nomenclature/batches/attempts/M5-local-naming-20261025/su6-two-sayings-english-counter/original-evidence/m3-final-four-repairs-c-20261018/counter-review.md`。
- `data/editorial/pilots/attempts/M4-20261018/m5-su6-two-sayings-english-20261025/adjudication.md`。

接受结论沿原 A 完整限度继承，不由本人重新裁定：蛤蟆、天鹅与食肉图像是讥辱，非客观美丑；“幸好／不然”的别扭因果不整理；议亲作罢不是解除正式婚约，女儿态度未知。上下梁是王天山的父子恶评，仍有类推意味，但非遗传、工程规律或旁白品行结论。原 A 对合法备选及证据等级的处分一并保留。两个整段当前英语逐字符与所锁 `/actual_uses/0/english` 相同，未削注、改条件或用一句成语替整段。原外访的日期和责任不转签，本次没有重新访问外部网页或既有英语译本。

## 顺读、窄检与未决

英语顺读在六项候选均写定之后进行：内存用原六 unit 加 exact changes 合成，依章序单独显示英语，分100／86／99段读到各末尾，未复制整包到新地址。必要完整注另如上补读。SU001车行离乡接SU002车中不安，SU002山门震动接SU003王卓收敛，SU003登阶接SU004受伤，SU004最后拒绝接SU005全部落选，SU005悬问接SU006王卓抢答及父母护子，接缝成立。两种引号字形、ellipsis 的旧版差异没有妨碍声音辨别，本轮未将其扩大成全卷排版归一工作。

有限标准库核验通过：六条 exact before 均等于基底字段；target path／segment／source ID／JSON pointer 一致且不重复；after 非空；六单元 source-critical 绑定相符，285源ID有序一对一、无漏无重；仅6个en变化，279段及六章题、unit notes、唯一段注和其他字段全保；两条已裁载荷与完整源逐字符核同；49份必要直接输入的版本和hash复核无漂移。schema 与现有 pipeline 段映射检查条款作为窄检依据，未运行全库QA、安装、freeze-stage 或 Git写入。本次变化仅存在本 job 的候选文件，不改变正式 unit 或 status。

没有本片段新增的阻断性源义／命名冲突。保留的未知包括上述源面时间／距离、未具名说话者的额外身份、女儿意愿、议亲正式程度等；它们没有被本文补成事实，也不新建上游研究待办。SU006-P0011 是本片段明确可修的译文关系错误，不是要求重开M1—M5。范围终点仍为SU006-P0026，未完成也未冒称SU7之后或全TR-V01连续性验收。

本人确认以上准确候选已完成本职阅读与修改，允许按 `output-locks.json` 冻结交主任务转不同身份 C。独立 C、A 及卷级组合／正式接收仍由既有责任链完成；本件不自行配receipt/ID、不签C/A、不取消后续完整独立检查。交付后停在此片段。
