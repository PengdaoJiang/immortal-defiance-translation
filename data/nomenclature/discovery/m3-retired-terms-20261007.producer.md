# 退役术语衔接候选（producer）

## 身份与状态

- 角色：本 job 的 producer 输出，待独立 counter-review 与裁定；不代表正式接受、安装或 M2/M3 接受。
- task_id：01a1145d-055d-71e2-bfb5-33af5200e46f（取自本 job stdout.jsonl 第1行真实 thread.started.thread_id；不使用 owner_task_id 或继承环境 ID）。
- 范围：分配的14条退役术语及其直接表单/termbase关联。沿用 items.tsv 已有中文裁定，不作新英语选择、新关系结论或 M2 重研。

## 总体差分

14条正式 terms.tsv 行当前均为 status=approved，items.tsv 对应条目均为 research_status=deprecated，canonical_owner_id 为空。按 termbase-policy 已有状态语义，候选把每条旧 TERM 行从 approved 改为 deprecated：保留其行、编号、旧英文字段和其余原字段，只停止新用并留下追溯记录。terms-status-candidate.tsv 是原 terms.tsv 列头下的14条完整候选行；除 status 外逐字段保留原值。

实体、别名、关系、术语变体四张表中没有这14个 TERM ID 的外键引用；term-variants.tsv 当前仅有一条无关记录。故不新增、不删除这些表的行，也不碰表外历史锁稿。NOM-001004 的正确活动类别由既有 NOM-001005 / ENT-0463 clan 承接；其它已裁定归并使用下表所列现有 forms 行。NOM-000277 与 NOM-000289 是误拆，不创建归并别名。

## 逐项去向与有效消费

| 退役条目 / TERM | 候选与既有依据 | 保留的实际消费边界 |
| --- | --- | --- |
| NOM-000147 / TERM-0110 | status approved → deprecated。items.tsv 把旧独立概念并入 NOM-001758；FORM-000178 已把“诡功”记在该目标条目下，SU-000073-P0003。 | 只保留现有特定功诀别称的受限表层；不把普通“诡异之功”等相似字面并入，也不转移旧 TERM 英文。 |
| NOM-000222 / TERM-0158 | approved → deprecated。FORM-000062 已把长表层挂到 NOM-000235，SU-000114-P0065。 | 同句裁定的 exact-anchor alias；无语境自由替换。 |
| NOM-000223 / TERM-0159 | approved → deprecated。FORM-000063 已把短表层挂到 NOM-000215，SU-000114-P0068。 | 仅回指战神殿该术；不扩展到神道上位概念或别派术法。 |
| NOM-000227 / TERM-0160 | approved → deprecated。FORM-000060 已把长表层挂到 NOM-000233，SU-000117-P0001。 | 只承接该土遁术的受限长式，不扩展为一般地下逃走或其它五行遁术。 |
| NOM-000277 / TERM-0188 | approved → deprecated。items.tsv 判为从“器胚石壁”截出的误拆；完整器胚石壁由 NOM-002868 承载。 | 不创建材料“器胚石”或其别名；NOM-002868 的 artifact 词界保持独立。 |
| NOM-000289 / TERM-0195 | approved → deprecated。items.tsv 的全文核对将单字命中归于“禅悟”“禅让”和人名“武东禅”等完整词形。 | 不保留单字概念，不从长词/姓名截字生成新消费。 |
| NOM-000560 / TERM-0345 | approved → deprecated。FORM-000145 已把“炼魂术”挂到 NOM-000188，SU-000518-P0042；FORM-000144 的“炼魂之术”也继续属于该项。 | 两个既有表层及炼魂技术边界保持；不扩成一般锤炼神魂或其它魂术。 |
| NOM-000746 / TERM-0431 | approved → deprecated，承接其 items.tsv 现有归并说明。 | 需按下方 FORM-000416 精确候选清除一条与现行裁定冲突的旧注记；不由本稿另判人物/本源关系。 |
| NOM-000968 / TERM-0516 | approved → deprecated。items.tsv 归入 NOM-000952；该项现有 FORM-000522、FORM-000523 收录的是完整称形。 | 不把“二劫”作为自由替换或独立层级；保留一损两劫的上下位边界。 |
| NOM-001004 / TERM-0531 | approved → deprecated。items.tsv 撤回独立 species 判断；NOM-001005 为 organization，正式 ENT-0463 为 clan；FORM-000534 已登记其受限简称。 | 仅在族称、成员、属地等既有范围使用“火雀”；不立独立 species owner，不泛化到雀鸟/其它鸟类。 |
| NOM-001084 / TERM-0569 | approved → deprecated。FORM-000190 已将该总称表层挂到 NOM-001051，SU-001305-P0037。 | 四境成员与层级门槛照旧保留；不把四境体系并入第四步或一般空境。 |
| NOM-001189 / TERM-0621 | approved → deprecated。FORM-000028 已将早期长表层挂到 NOM-001289，SU-001450-P0039。 | 保留既有术法长称及其受限叙事关系；不扩并其它保命手段。 |
| NOM-001199 / TERM-0628 | approved → deprecated。FORM-000029 已将后续表层挂到 NOM-001289，SU-001487-P0055。 | “神通”不另立术项，也不扩张三命状态、分身或其它复生法。 |
| NOM-001240 / TERM-0647 | approved → deprecated。items.tsv 将短称归于 NOM-001062。旧 FORM-000064 留在历史 NOM-001240 下；相同“雷之本源”与锚已由活动条目 FORM-000245 承接，短形另由 FORM-000246 承接。 | 不删除或重挂 FORM-000064；活动表层已有副本，不因旧 TERM 退役而失去。 |

## 唯一附带表候选：FORM-000416 注记

当前 FORM-000416.notes 为：

> 作为NOM-001062雷霆本源在语义首见处的完整长形，不另立第二种雷本源；NOM-000746雷之本源属于雷仙殿使者的另一表述与持有链，需按人物分开。

建议只将该 notes 值改为：

> 作为NOM-001062雷霆本源在语义首见处的完整长形，不另立第二种雷本源。

forms-candidate.tsv 载有此单行候选，其余 FORM-000416 字段逐字段保持原值。理由是当前 NOM-001062 条目明确标记旧冲突句不再作为现行结论；其所引 2026-10-04 adjudication 说明当前限义为属性本源类、实例与阶段分开。现有 M3-N2N4-0054 producer/counter-review/adjudication 对 NOM-001062 锁定了独立 item subject 与 TERM-0557 owner，且逐处要求先解析到该 owner 才消费，不授权从同形字推断人物关系。此候选只删除 FORM-000416 内被当前记录标为陈旧的分句，不重指 FORM-000746、不增加“雷之本源”的新别名/归属结论。FORM-000416 及 M3-N2N4-0054 的锁稿都保持原样；此表单注记改动须由后续独立 C/A 核对，并由主任务在正式投影时按普通 staleness/QA 流程确认其影响。

## 核查边界

- 当前五张 termbase 表中，14个旧 TERM ID 各只有自己的 terms.tsv 行；entities.tsv、aliases.tsv、relations.tsv、term-variants.tsv 的精确外键扫描为零。不得把“零引用”当作删除旧行的理由。
- M3-N2N4-0054 是 NOM-001062 的具体消费包；其 locked producer、counter-review、adjudication 文件未改。退役 NOM 项在其中的 N4 家族数组只作为锁定上下文保留，不是旧 TERM owner 引用。
- 对 M3-N2N4-0074 只核过实际命中：相关 NOM 项出现在家族成员上下文，未见分配的 TERM ID 作为当前 owner；不改锁定包。
- 未读或重开整库旧批次、未检查英文版/平台目录，未写正式表、门禁、收据或 subject。M2 当前接受状态不因本稿改变。
