# 普通阳光误命中后继：独立双语 C

2026-10-07。counter-reviewer：`01a1169f-0016-74d3-8b5f-d31f1d098d5b`。身份仅取本 job 的 stdout.jsonl 首条 thread.started，见 identity-evidence.json；未借 owner、环境或根任务代签。context_policy：full-context。本文是已完成的 C 意见，不是 A、accepted、正式收据或 M3 通过。

**实际处分：支持 CY 后继的本条修订；CT 的 C01 在这份实际锁定字节上已得到纠正，无新增返修项。** 支持对象限第138条（零基 uses_and_explicit_exclusions[137]）的三个行内字段、两个顶层归属字段及必要继承说明。其它259条、62差分、50预览保原链责任与限制，本 C 没有重审或重新接受它们。

## 受审字节与直接范围

直接 P：`01a1168c-32c8-79c0-ac8c-55f37af3b21d`，目录 `build/cli-construction/m3-three-local-downstream-20261007-cy/job-03`。

- P handoff-locks.json：`7F1EED245258ED2C7279F7CB1F13AFFD84A8735E5A1778057091D4B6DDAAB157`。
- 本次后继 affected-use-routing.successor.json：`1A4127E7D3B843B17181F6CC1991BBC95804CB0A689E55473226DDBDE04CA66A`。
- precise-old-new.json：`B5ADDE3A1C6729666D8E91990210AB0D88793DFFCEB6D111B60F810AA5C34113`。
- 根限定处分 `data/nomenclature/batches/attempts/M3-other-20261007-route-issue/adjudication.md`：`5A77CCF5AE02CB56E483965A7C82B18E98F962A5B1724779A0CDFDA39CD803E0`。
- CL 原 P `01a1164e-53a9-7fe1-99a7-9195b72b8018`，handoff `E12D9AE751AF5FE71C5E9FE3D252E8E5A2AE997B110EE5F3EFBDFE6C39D220E9`；CT 原 C `01a1166d-d72f-70c1-95ce-90e29367d3c6`，handoff `CF79961D994BA9BA8543D8C0853AF37BFBD83A84F9126B3231586C94759AAAFA`。

上述任务身份与本 C、后续根 `01a0b8cd-4168-7bb2-a7fd-afa33b150d85` 互异。input-locks.json 列确切路径、字节数与完整哈希。根旧处分只要求纠正误命中，并非62/50/260整件 A；本 C 同样没有代根完成整件裁定。

## 独立词界及双语适用判断

我通过标准管线只读重建 B571，并连续实读 SU-001847-P0037—P0043 七段，另存 c-source-read.json。P37—39是绿魔洲修士来临、地宫众修警觉；P40写万人飞动遮天，把“原本阳光明媚的晌午”化作阴森；P41—43接着描述来者中六人的速度、身份及修为。这里“原本”限定此前情形，“阳光明媚”描写晌午；字符相邻形成的“本阳”跨越词界，并不构成称名。

这是旁白的日光、时段与气氛变化，没有持有大天尊之阳的主属指向，也没有轮廓初现、燃阳或晋阶条件。旧行的 **sun of a Great Heavenly Venerable** 会将普通场景错误归入特定修炼称名；其后附 his sun/the sun 和 outline 条件也不能修复这个错归。后继明确“不输出NOM-001437专名”正确，不需要给此句另造英语候选或进行试译。删去此处误命名不推翻1437真实称名链的既定英语接口，亦不把该接口所有阶段与声源重新交给本 C 审定。

BP usage.md 第54行和 CL usage-routing.md 的1437行均早已明确“原本／阳光”排除；CT C01和根限定处分也针对同一矛盾。本 C 的结论来自七段独立源读与修后实际行，不以这些旧意见替代新字节审查。S1547 的原文、SU-001847-P0040锚及 NOM-001437候选标签均已直接核对。保留 item_id/surfaces 是保留误命中候选的可追溯入口，不能凭这些标签越过明确排除再次输出专名。

## 五字段的实际处分

完整旧新值锁在 P precise-old-new.json，本 C QA 独立计算同一差分并成功回放；以下逐项给出判断。

| 字段 | C 处分及理由 |
| --- | --- |
| /uses_and_explicit_exclusions/137/disposition | 支持。由大天尊之阳英语去向改为“原本／阳光明媚”普通词界排除；明确不输出1437专名，与原段和旧排除一致。 |
| /uses_and_explicit_exclusions/137/naming_use_in_this_scope | 支持 true→false。把本文字判断落实到这条实际记录，消除旧 JSON 与可读用法说明的冲突。 |
| /uses_and_explicit_exclusions/137/reading | 支持。仅将这七段的本次 P 实读归 CY；CY 源摘录与独立重建逐字相符。旧排除及此前阅读仍归旧链，未把全部路由重署 CY。 |
| /producer_task_id | 支持。更换为 CY 真实首条 thread.started 身份，表示新后继包责任；不授予 CY 对其余259行的重新生产责任。 |
| /route_authority | 支持。新说明明确本条归 CY，其余归 CL 及原 P/C/A，且受 CT counter-review.md 和 route-review.json 限制；禁止把导航当独立发名或新阅读。 |

item_id、group、anchor、surfaces、origin 原值全保留。机器确认整份 JSON 只有上述五处值变化，260行数量不变，259行逐值不变；行序未改。origin 仍精确指 BP short-recall.jsonl S1547，不删来源、不补新的小说身份。reading 字段可以记录生产者阅读责任；本 C 的独立源读另署本 C，二者不混签。

## 必须一并消费的继承边界

CY inherited-constraints.json 的11条摘录已逐字段对回 CT route-review.json 原处分、理由和读域，且新后继对应行与 CL 原行相同。这里支持的是限制传递，不声称新读或重审这些源场景。

- **一基第236条**仅保1103P50“它可吞天地”的能力动宾语境导航；不得再把其中“吞天”发成一个 Heaven-Devouring Art，不计新增独立称名。
- **一基第190、198、204、208、213、246—250条**共10条是长式内部或重叠导航，不重复发名。其原布尔 true 必须与 CT 限制共同解释，不能单独生成独立称名数；第198条原读域本来就是继承，并未被 CY 或本 C 改成新的源文实读。
- 1103P52“没有界限”的普通 boundary 泛论修辞继续按 CT 原意见继承，不强塞全术号。其它声源、阶段、主属、受事、数量及排除规则也仍随完整旧锁。
- 原62差分仍锁 `70C68366828BE9D16607CB499B03B8ED4BA6C3311A07022FE066F2911524DFF0`；原50预览仍锁 `420DA5B137B58CA96B75AF09962D0D1BE5B8E0450344C07758E86260ADC5881A`。本次只核哈希、计数和引用边界，不复制重制，不宣称逐项文学反审。
- 50预览只用于指定 span 组合，不能整行安装而恢复 BL 中已被 BZ 覆盖的古妖 Ancient Demon Devours Heaven 或 Primordial Devil 早案。CY 的单行修订不改变这项限制。
- B1三处1253P16、1265P37、1406P24仍保未裁状态；2146阵既有处分不覆盖这三处。既有外源责任、日期、接触层级和全部其它包边界保原链，本 C 无新外访或外源采用，也没有新英语选名。

CY 后继需与其 producer、precise-old-new、inherited-constraints 及锁定 CL/CT 一起消费；不能摘下 successor JSON 后把其布尔列当成自动发名许可。这项要求来自现有直接 C 和本次顶层 route_authority，非本 C 新加的生产范围。

## 实读、只读 QA 与交付

本 C 全文读根 AGENTS、治理 schema、宿主摘入当前入口和限定根 adjudication；未重读 continuation 页或历史。全文读 CY producer、handoff、precise-old-new、inherited-constraints，读后继顶层及目标行；全文读 CL producer/usage-routing、CT counter-review/handoff，并直接读 CT 第138、236及10条嵌套意见与后继对应行。BP 仅直接读 usage 第54行和 S1547。独立小说实读只有1847P37—43这七段；CL 450段、CT 463段及更早全量读域均保原身份，不移署本 C。

有限 QA 实核58个不同锁定输入文件，包括 CY 10个产物及其47项继承输入（含CL/CT共35产物）；检查身份首事件、五字段精确差分及回放、259行不变、原62/50锁与计数、260条旧 CT 记录所绑定的原行、11条限制完整继承、S1547来源、七段源字与哈希。对其余路由和旧 P/C 载体的全文件哈希或结构校验不构成逐项文学重读。QA 不调用任何 P/C 产物脚本；本 job 的 verify_review.py 默认只读，可复核这些结论，--capture 仅在本 job 未冻结时保存本 C 报告。

源文哈希独立复现为 `B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`；M2快照哈希实核为 `D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA`。锁定快照所载中文projection与宿主声明同为 `F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C`，本 C 未重新计算整个中文projection。未安装局部源字、化灵草或苍龙修订。

本 C 完成后交适格、真实且不同的 A 阅读实际锁定 P/C 并明确裁定。旧 C 不预签 CY，本 C 也不预签将来安装字节；完整包 A、正式收据、正式表示及项目 M3 QA 仍由主任务依原权限处理。所有本 C 产物仅在本 job；没有改源、他人稿、旧锁、正式表或收据，没有派生任务。handoff-locks.json 写成即冻结，止于 M3，不进入 M4/TP5或翻译。
