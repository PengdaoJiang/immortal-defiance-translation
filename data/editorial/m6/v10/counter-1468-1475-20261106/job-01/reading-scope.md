# 本次 C 的实际阅读范围与输入读法

C task_id：01a1aefc-e153-70f0-83b3-da9b562ff20f；P task_id：01a1aeda-b2d1-7e23-9354-76e11b354b3f。角色与实际身份不混用。受派范围只到 TR-V10 SU1468–1475；读完、出C意见和本job冻结不等于M6接受。

## 输入目录的准确引用

本文中 P目录严格指 data/editorial/m6/v10/read-1468-1475-20261106/job-01/；旧局部目录严格指 data/editorial/m5/local-20261031/v10-1468-1475/local-issues/。它们都是已有领域原件，不是临时build的重建位置。

P目录的 input-locks.json（37152 bytes；SHA256 91B6B9B66CAFCE7270860B22377290C0D34D64E4F631BA62CAFD2A642675A67E）保存本次所需原件的准确路径与字节身份。本 input-locks.json#/effective_input_catalog 明确选择其零基 /inputs/0–23、/inputs/26–49，共48条；读者按每条准确路径／显式Git版本核 bytes/SHA 即可。此处引用既存整表，**不另嵌全表或复制全链**。下面是本人实际阅读范围，不把整文件散列校验当全文件文学阅读。

已完整读P四件正文、所有十三项before/after及reason/source_binding、完整输入锁和输出锁；四件身份另由本 input-locks.json#/direct_producer_originals 直接锁定，不依赖动态宿主结果页。P的导航记录仅作为其说明被读，未代称本人实读该记录指向的历史文件。

## 规则与当前边界

P目录 input-locks.json 的 /inputs/8–11 对应 AGENTS.md、docs/workflow/translation-production.md、docs/editorial/translation-style-guide.md、docs/editorial/taste-profile.md，均完整读过且字节版本吻合。曾被工具展示裁短的规范开头另行补齐；没有把截断输出算全读。后面仅为具体问题复核相关条款，没有因续上下文重复全文。

现行状态／暂停边界直接用本次用户提供摘录：本机M6获准、当前无暂停，主任务唯一出口，最多16helpers，辅助不派生，M6后停。没有读整执行入口、他人待办或新恢复旧桌面任务。

## 两轮完整正文阅读

第一轮逐段把生成 zh_critical 与准确重建候选 en 对读，顺序1468→1475；逐题核源题与英题，读全部 unit notes 和所有存在的 segment notes。第二轮另从1468开始，仅按完整候选英语连续顺读到1475，包括题及注，不只重看改句。两轮均由本C本人完成，不以P的读过代替。

| 单元 | 第一轮双语段 | 第二轮连续英语段 | 源题／当前候选题 | unit notes | segment notes |
|---|---:|---:|---|---:|---|
| SU-001468 | P0001–P0062，62 | T0001–T0062，62 | 回家！／Home! | 1完整 | 无 |
| SU-001469 | P0001–P0057，57 | T0001–T0057，57 | 备战中的罗天／Luotian Prepares for War | 1完整 | P56完整 |
| SU-001470 | P0001–P0062，62 | T0001–T0062，62 | 最难风雨故人来／Rare Is the Old Friend Who Comes Through Wind and Rain | 1完整 | P15、P46完整 |
| SU-001471 | P0001–P0060，60 | T0001–T0060，60 | 今昔横云有雨／Now as Then, Rain on Cloudspan | 1完整 | 无 |
| SU-001472 | P0001–P0061，61 | T0001–T0061，61 | 东临星向家！／The Xiang Clan of Donglin Planet! | 1完整 | 无 |
| SU-001473 | P0001–P0062，62 | T0001–T0062，62 | 此事，无碍！／This Is No Cause for Concern! | 1完整 | P5、P47完整 |
| SU-001474 | P0001–P0063，63 | T0001–T0063，63 | 鲁夫子的错误！／Master Lu's Mistake! | 1完整 | P58完整 |
| SU-001475 | P0001–P0061，61 | T0001–T0061，61 | 远古诏曰／The Ancient Edict Decrees | 1完整 | P39完整 |
| 合计 | 488 | 488 | 8题 | 8 | 7 |

上表源题以 /inputs/13 中相应 source_unit 记录为准确原件，不把目录编号当印本章节号。生成源文件由ID读取；已核488段critical散列、对应单元记录散列、题署和段序。五个有patch_ids的本片源段1469P28/P43、1472P3、1473P23、1474P59照生成结果读，未当作原始未校中文或另行修补。

邻接只另读 SU-001467-P0047–P0056（10段）与 SU-001476-P0001–P0012（12段），连同所显示题／单元元数据。英语取同一 Git edb8cca217b424e02b647f79716cbddfaba9e7fc 下 /inputs/22–23 的准确同路径blob，已核与P锁记录相同。中文仍取相同历史源库ID。22段不计488，不签邻章文学接受，也没有读邻章其余正文。Family Ancestor／clan观察的具体处置和证据限度见反审末节。

## M5责任和六组完整有效链

/inputs/14：data/editorial/m5/local-20261031/v10-1468-1475/production-notes.md，完整365行，包括末尾2026-11-01身份澄清及1471后继；有过工具截断的位置已补读，未靠检索片段代替全文。

/inputs/15：data/editorial/m5/local-20261031/v10-1596-1603/volume-producer-dossier.md，仅1–58行卷责任。旧本片作者、卷合成者及局部C/A的实际身份按原记录保留；合成不转移文学作者。未读整卷后续待办，未给旧责任另造canonical身份。

下表文件均相对于上文定义的“旧局部目录”；每一列所有原件均完整读过，而不是只看accept/rework字样。P2、C2、最终组合A和旧异议都保留，不将后继误写为原来就已批准。旧文中引用的更早临时路径不是递归重读任务。

| 主题 | 完整P及后继 | 完整C及后继 | 完整A |
|---|---|---|---|
| 1469 urgency | producer/1469-urgency-P.json | counter-review/1469-urgency-C.md | adjudication/1469-urgency-A.md |
| 1470两源面、spiritual qi | producer/1470-two-surfaces-P.json；producer/1470-spiritual-qi-P2.json | counter-review/1470-two-surfaces-C.md；counter-review/1470-spiritual-qi-C2.md | adjudication/1470-two-surfaces-P2-A.md |
| 1470题署 | producer/1470-heading-P.json | counter-review/1470-heading-C.md | adjudication/1470-heading-A.md |
| 1473两源面、Thunder Immortal | producer/1473-two-surfaces-P.json；producer/1473-thunder-immortal-P2.json | counter-review/1473-two-surfaces-C.md；counter-review/1473-thunder-immortal-C2.md | adjudication/1473-thunder-immortal-P2-A.md |
| 1474 crater | producer/1474-crater-P.json | counter-review/1474-crater-C.md | adjudication/1474-crater-A.md |
| 1475 right hand | producer/1475-right-hand-P.json | counter-review/1475-right-hand-C.md | adjudication/1475-right-hand-A.md |

对应既存输入表 /inputs/26–47。另 /inputs/48–49 的 producer/1470-note-identity-clarification.json 与 producer/1471-glimpsing-successor.json 均全文实读，并核当前人名归属和Nirvana Glimpsing实际用法。/inputs/16 的 data/research/m5/local-20261031/1470-heading-sources.md 全文实读；继承其来源URL、原访问日期和证据上限，没有新访问宣称，没有外部英文版本或平台材料。

七个强制联合载体的本C显式读取位置为：

| 目标段 | 旧局部目录内准确原件与JSON pointer |
|---|---|
| 1469T56 | producer/1469-urgency-P.json#/carrier |
| 1470T15 | producer/1470-two-surfaces-P.json#/carriers/0 |
| 1470T46 | producer/1470-spiritual-qi-P2.json#/carrier |
| 1473T5 | producer/1473-thunder-immortal-P2.json#/carrier |
| 1473T47 | producer/1473-two-surfaces-P.json#/carriers/1 |
| 1474T58 | producer/1474-crater-P.json#/carrier |
| 1475T39 | producer/1475-right-hand-P.json#/carrier |

每个位置的 english_carrier 与 reader_note 都和候选 en／notes准确相等，源 paragraph_id、source_line、zh_critical、critical_sha256、patch_ids 同时核对。全文旧意见的 disposition 已在 counter-review.md 作出，当前差分没有暗删或替换其中一半。1470题署另按完整标题链保本题无新题注条件。

## MEASURES适用原件的有界阅读

以下全位于 data/nomenclature/batches/attempts/，准确字节身份引用输入表 /inputs/17–21，不重新展开别的全部用途。

- M3-N2N4-20261011-MEASURES.cultural-20261022.producer.json：/item_records/2（NOM-000034丈）完整实质选择、候选、design／投影、有效继承和条件／资产引用；未展开大批actual_uses机械索引。/item_records/3（NOM-000038时辰）完整对象，包括实际用途绑定。最初合并展示被截断的时辰对象已单独补读完整。
- M3-N2N4-20261011-MEASURES.cultural-20261022-counter/counter-review.json：完整 /item_reviews/2、/item_reviews/3 及适用继承说明。
- M3-N2N4-20261011-MEASURES.cultural-20261022-adjudication/adjudication.json：完整 /item_adjudications/2、/item_adjudications/3 及适用继承说明。
- M3-measures-20261007-complete/adjudication.md：完整5712 bytes。保其历史 rework-required；不把它单独当现行全包批准，也不重开已由后继处理的全包。
- M3-N2N4-20261011-MEASURES.final-m2-20261015/complete-package-condition-carriers.jsonl：一基record5 /content_utf8_exact 的7、13–14、54–63、87–91行；一基record3 /current_content_utf8 解析后，完整representation_contract和shared_rules，NOM34／NOM38相关对象及inherited_maps定位信息；对本片锚的override定点查询。record8–10只作所选锚对象查询，未发现直接命中，不报完整文学阅读。没有把P记录中其余record的读取归于本人。

丈不自动换米、时辰不自动换hours；明确高／长／粗细的构式与未给轴的大小分开。近百、小半、十余、距离与光辉夸饰均回到本次场景逐项判断。共享条件不使某一缺失用例行自动已准。

没有读取或恢复 P 的 bounded_git_navigation 指向的旧 actual-use-current 原件，也没有访问缺失的 k3 逐用例地址、全局hash搜寻、旧树checkout或拷贝整包。P /inputs/24 的1598后继、/inputs/25的脚本导航不是本C选入的必要输入。读取P关于其导航结果的说明，不等于本人亲自读到该行。1473P24的新实质意见由眼前完整源场景给出，不因旧行缺口成立一个无名hold。

## 本次窄核与限度

实际完成：48个所选原件准确字节身份核对；P四件锁核对；十三处before／指针／target-source ID／source_binding核对；八候选整对象canonical内容身份核对；八单元记录、488个zh_critical段、稳定段序核对；八题及unit notes字符串身份、七个完整联合载体及其源绑定核对；候选与Git基底除十三个声明en外无其他字段差异。

文学结论为十三改支持、未改472段支持／3段局部返修，以及全部标题注释的明确有条件保留。mechanical等值并不使这三处文学问题消失。

没有运行全库QA、pipeline重建、源校改或stage freeze；这里的内存读取／比对不是另造正式变换流水线。没有写正式译文、源、代码、表、收据、宿主文件或Git。新结论只在本job三个领域原件保存，由本C回读后交输出锁冻结。完成此份即停止，不自行派后继、不兼A、不要求用户参与编辑。
