# 本人阅读范围与原件定位

实际 C `/root/continue_m6_correction/review_v10_1556_1579`。固定正文 commit `ad1377d32209f11860aaa0ae2886b201eafec597`。本文件仅记录实际读责；具体支持、拒绝扩张及留文判断见 counter-review.md。

## 双语与另轮英语

先逐段读完整 critical 中文和固定英语；另轮在内存中应用锁定 P 的29个整段 after，完整顺读最终候选英语。两个完整1371段轮次分开完成；候选轮包括未改1342段，不止29差分。24个中英题及全部完整 unit.notes 均读，全部保留。下表现存 notes 是完整内容已读，不只是检出键；其余该单元段号均逐一看过缺键状态，非用 null 代替。整注共27，缺键共1344。

|SU|完整段范围／两轮段数|现存完整段注|
|---|---|---|
|SU-001556|P1–P59／59|P12|
|SU-001557|P1–P62／62|P12, P40, P59|
|SU-001558|P1–P48／48|P23, P25, P28|
|SU-001559|P1–P56／56|无；全部实际缺键|
|SU-001560|P1–P58／58|无；全部实际缺键|
|SU-001561|P1–P67／67|P19, P32, P33, P47, P53, P65|
|SU-001562|P1–P67／67|无；全部实际缺键|
|SU-001563|P1–P60／60|P2, P48|
|SU-001564|P1–P58／58|无；全部实际缺键|
|SU-001565|P1–P53／53|P13|
|SU-001566|P1–P57／57|P10, P13, P23|
|SU-001567|P1–P55／55|无；全部实际缺键|
|SU-001568|P1–P57／57|无；全部实际缺键|
|SU-001569|P1–P66／66|无；全部实际缺键|
|SU-001570|P1–P57／57|P3, P39|
|SU-001571|P1–P55／55|P49|
|SU-001572|P1–P59／59|P35|
|SU-001573|P1–P59／59|无；全部实际缺键|
|SU-001574|P1–P53／53|无；全部实际缺键|
|SU-001575|P1–P55／55|P10|
|SU-001576|P1–P57／57|P30|
|SU-001577|P1–P52／52|无；全部实际缺键|
|SU-001578|P1–P56／56|无；全部实际缺键|
|SU-001579|P1–P45／45|P11, P42|

首次显示的1556末段／1557前段曾截断，1556 P55–59与1557 P1–9已明确补读，未把截断算完成。候选英语轮1556–1579按单元连续阅读，末10单元为1570/71、1572/73、1574/75、1576/77、1578/79分组完整显示，无差分替代。

接口另计25段：1555 P1–3、P12–13、P54–61，共13段，含中英题、完整 unit.notes、P56整注；1580 P1–12，共12段，含中英题、完整 unit.notes、P3整注。均实际双语读，不声明1555或1580整单元读完，不并入1371段。1555师徒许诺及1580客栈醒转用于跨片接口。

## 当前 P 四件

`data/editorial/m6/v10/read-1556-1579-continued-20261111/` 的 output-locks.json、changes.json、input-locks.json、producer-reading.md 均本人全文读，身份由本 C input-locks.json 锁定。P 原根实际4908 bytes，SHA6f46ef2b8db8f5107591fde69879658789440fae45aa3e84d735ac8efaea086e。P 全29项论证逐条与源、当前正文及必要旧件对照，不把 P 自述冒认为 C 的阅读。

## 旧件与有效命名的实际选读范围

D编号是锁定 P input-locks.json 的 dependencies 数组零基索引；准确路径、commit、bytes、SHA取该不可变目录项，避免在 C 再镜像整链。行号从1起，含端点。下列“全文”确指本人实际全文；“正文”或行范围不包含未列历史表。D0、D4、D5另与本片固定commit及当前本地字节核同；没有读全 workflow。D16与D42/46/50/54/71/75/79 wrapper未读、不算读责。

- D0 AGENTS全文，含此前显示缺口的66–90行；交接前又完整读当前本地全文。D1 taste-profile全文；D2 translation-style-guide全文；D3 volume-plan全文。
- D4 scoped_source.py全文；D5 mainline_bridge.py第1–150行。只用于当前Snapshot／scoped reader，未遍读所有技术流程。
- D6前片1532–1555实际A根全文，仅证明前片状态与接口，不冒领该片A文学读责。
- D7 production1556全文；D8 current-forms全文；D9 1556 P12/P33 A全文205行。
- D10 production1557全文83行；D11 production1558全文99行；D12 production1559全文75行。D12错误摘要已在counter-review明确拒绝传播。
- D13四名A第1–23、66–247、294–304行，完整相关论证；不另读24–65身份表、248–293继承表。D14 P12/P40 A第1–21、40–225行；D15 P23 A第1–82、110–194、241–257行。
- D17 production1560全文72行；D18 production1561第1–28行；D19 production1562第1–26行；D20 production1563第1–30行。
- D21 Zeng Niu A第1–20、45–157行；D22三处源面A第1–106、142–148行；D23墓／魂A第1–20、45–181、200–209行（45–53补读覆盖此前截断）；D24红颜魂A第1–24、50–203、237–252行。
- D25 production1564–1571第1–45、66–82、94–183、222–254、303–332、413–449、550–584、675–726行；134–177、421–449、550–553的缺口另补读。
- D26 finger-endpoint A全文119行；D27 arrow-surfaces旧A第1–136、184–192行；D28实际后继A2全文170行。不能把旧A所否掉的旧after当有效现状。
- D29 Xuan paper A全文113行；D30 Zero Burial A第1–54、93–158行；D31 two-source-surfaces A第1–93、137–239行；D32 two-invocations A第1–126、162–293、342–362行。
- D33 production1572–1579第1–40、157–181、236–239、284–320、444–449、511–516、602–607、689–696、815–868行。
- D34 moon-sky-song A第1–240、330–345行；D35 last-two-calls A第1–182、215–230行；D36 heavenly-sovereign A第1–90行；D37 force-stone-graveyard A第1–154、184–190行；D38 dao-immortal A第1–174、240–254行；D39 vow-and-inn A全文153行。
- D40 spelling-successors JSON全文293行；D41 1569 planet-name-successor全文42行。当前有效局部后继作为实际用例读取，不回旧Suzaku。
- D43 PERSONS原P item_records[61]的完整实质字段；D44、D45相应 item61 的C/A完整记录。P actual_uses内的大型标识符数组未重读全文，不宣称所有跨书用例已读。D58 decisions第1–13及43行，D59 A全文33行，D60 item-review第68行整项，D61 use-review第39行整项：Lanmeng整名及1305 P8局部限制。
- D47 0079原P item_records[47]、[87]实质字段，D48、D49对应C/A整项。D83原A全文77行；其中旧Void家族形受有效Emptiness后继取代，不复活。D68 emptiness-family P全文69行、D69 C全文88行、D70 A全文98行。
- D89 dao-void-six P第1–3、19–25行；D90 v2 revision全文11行（仅镜像纠正，不新文学变化）；D91 C第1–48行；D92 v2 C全文29行；D93 v2 A第1–25行。Third-Step实际人物构式及普通第三步排除均读。
- D51 SPECIES原P item_records[29]实质字段，D52、D53相应C/A完整记录；D62 inherited-decisions第40行；D63 inherited-producer第269、271、273、275行完整段落；D64 item-review第38行；D65 A全文29行。冥兽分写限实际物种。
- D55 PLACES原P item_records[15]实质字段，D56、D57相应C/A整项；D66 original producer第1–35、71行；D67 final A第1–115行，覆盖适用A01–04及下一组边界。D55的大型actual_uses标识符数组不算全文文学审读。
- D72 TECHNIQUES原P item_records[95]实质字段，D73、D74相应C/A整项：Flowing Years与实际流淌岁月，不旁及全法术库。
- D76 FORMATIONS原P item_records[27]实质字段，D77、D78对应C/A整项；D84 formations A全文25行；D85 renderings第29行；D86 forms第2行；D87 item-review第29行；D88 form-review第2行。全形大阵与短形区别具实际用例，不泛泛按词表替换。
- D80 ALLUSIONS原P item_records[61]实质字段，D81、D82对应C/A整项；D94 A第1–24行范围说明；D95 group G11第65–69行；D96 usage第340–365行含U044第349–355行；D97 item第68行整项。1572 P55是明确可用诗句，不能套无差别字串禁令。

以上原P selected item 的“实质字段”包括论证、候选、源意义、限制及实际用例说明；actual_uses中的机械source_key数组未全列阅读，绝不按数组数量自称全文跨书审读。原C/A只读上述完整选项，不读整批所有无关item。也没有把旧A中转引的每个P/C摘录都算作直接读过那份P/C全文件。

## 追加直接原 P/C 与研究原件

以下13件在本 C固定commit按原域路径直接读，其完整身份逐件见input的additional_personally_read_domain_originals，序号从0起：

0. `.../v10-1556-1563/local-issues-01/producer/1556-P12-P33-P.md` 全文48行。
1. 同producer的 `carriers.jsonl` 全部2记录。
2. 同local-issues-01的 `producer-successor/P12-P2.md` 全文31行。
3. `producer-successor/P12-P2-carrier.jsonl` 全部1记录。
4. `counter-review/1556-P12-C2.md` 全文82行。
5. `counter-review/1556-P12-P33-C.md` 第1–164、198–203行，完整必要文学判断；165–197旧根身份表未直接全文读。
6. `.../v10-1564-1571/local-issues/producer/1566-arrow-surfaces-P2.md` 全文60行。
7. 同local-issues的 `counter-review/1566-arrow-surfaces-C2.md` 全文123行。
8. `data/research/m5/local-20261031/1568-xuan-paper-P-sources.md` 全文9行。
9. `data/research/m5/local-20261031/1568-xuan-paper-C-sources.md` 全文18行。
10. `data/research/m5/local-20261031/1570-zero-burial-P-sources.md` 全文14行。
11. `data/research/m5/local-20261031/1571-five-viscera-P-sources.md` 全文35行。
12. `data/research/m5/local-20261031/1579-vow-and-inn-C-sources.md` 全文32行。

研究记录本次直接全文读，不等于重新访问外站。宣纸的HKU／Getty资料支持局部对应而非小说配方；Zero Burial的其他词义不能抹消零葬；五脏的WHO索引及403／超时记录保留失败范围，不声称全文PDF读取；客栈词典的打样／打烊分界不能授权中文校勘或补夜晚。没有使用现成英文版。

## 输入、限制与读回

26个小目标文件（24本片、2接口）在C固定commit与P锁定身份相同，故P的before可用于本片最终候选阅读。只核这些小文件、P四件、来源索引及所需小原件；全文源blob身份继承固定索引，不全源重hash，不cold、不历史回放、不QA。源reader检索单元范围是读取方法，不是文学结论。source_line、source IDs及source patches等精确锚由锁定P changes每条保留，本C引用不另复制一套。

输入一次写入。首冻前本人将完整读回本input、counter-review、reading-scope三子件，并据最终字节生成outputs。根首冻后不改；根本人全文读回再报告四件bytes/SHA。只四件授权记录，不动formal units、control、receipts、IDs、core，不prepare/native/commit/upload，不派生或互投。实际独立A仍待父调度，本C不代签。
