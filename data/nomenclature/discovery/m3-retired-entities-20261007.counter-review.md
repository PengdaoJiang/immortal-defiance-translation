# 退役实体衔接独立反审

C 已完成；建议保留六项归宿与五行历史说明，但本候选**尚不能作为交付闭合稿合入 M3**：原标准 validator 仍因 ENT-0348 校前首锚报错，另有三条范围内旧英语附件未退出英语校验。以下是反审意见，非主任务裁定、正式接受或阶段批准。

真实 C task_id：`01a11466-01c7-7df3-a1b7-388a4177071c`，取自本 job `stdout.jsonl` 第一条 `thread.started.thread_id`。受审 P：`01a1145d-0557-7501-8841-39fe91c70315`。完整读取 P 短任务、共同短任务、`producer.md`、五行 `candidate-entities.tsv` 和锁单；P 三文件 SHA 分别为 handoff `8A117945…5395B`、producer `9F6502BD…4E008`、candidate `4DE21D71…3FC1F`，与派工一致，完整值见本 job 锁单。

## 逐项意见

五条实际差分均只有 `status: approved → deprecated` 与 `description`，其余七列、原中文与旧英语均保持。下表的“同意”只指历史处置内容；共同消费阻塞见下节。

| 项／旧实体 | C 意见与明确界限 | 实际消费结论 |
| --- | --- | --- |
| 620／ENT-0237 孙云 | 同意保留历史，归 530／ENT-0206。原 M2 P/C ledger、PROJECT A `/group_adjudications/7` 及对应 C 均以紫系、师弟、天运七子经历链支持同指；杜建转述的山精记忆不前移。旧 M3 0031 的“530、620为不同人”只证明当时 owner 登记，已不能推翻后出中文裁定。孙芸 951／ENT-0432 等仍分开；无需再造同形 form。旧 `Sun Yun` 不新增 alias。 | 退役 item owner 投影为空；目标投影不变。另见 ENPR-000752 的退出问题。 |
| 683／ENT-0272 祁连山 | 同意归 682／ENT-0271；FORM-000533 已保同一落月村山体的“祁连山”。PROJECT A/C 第8项仅认村河、仙雾及登顶连续链，不及现实同名山脉、别处山体，也不是全书取消山／峰差异。旧 `Mount Qilian` 只存历史，不自动变目标英语 alias。 | 退役投影为空；目标与 FORM533 保留。无本项独有新增校验错误。 |
| 813／ENT-0348 夜无忧 | 同意历史行保原字、原 `Ye Wuyou`；归 514／ENT-0199。已完整读 `r1-20261004-yewuyou-identity.adjudication.md` 及 PROJECT A/C 第10项。899是雷吉回忆，409P44为借王林身体发声，活动首锚仍409P44；不造第二人或双名制度。夜字及姓夜分析只留校前历史，不能登记当前 form、alias、variant。另完整显示核对 B571 的899 P39/P40/P41/P43，均为叶字。 | 历史说明正确，但标准 validator 仍要求该 deprecated 行在899命中“夜无忧”，实测失败。另见 ENPR-000948。 |
| 1052／ENT-0491 多宝上人 | 同意归 431／ENT-0166；FORM-000535 保竞争称形，FORM-000409 保受限“疯仙”。PROJECT A/C 第13项接受罕见造车经历互证；没有明文“又名”，不授权天／多校字，不并其他多宝尊号、一般炼器者或疯癫仙人。旧 `Venerable Duobao` 不晋升目标英语 alias。 | 退役投影为空；目标及两 forms 不变。无本项独有新增校验错误。 |
| 1082／ENT-0501 蓝月 | 同意归 969／ENT-0442；FORM-000536 蓝月、FORM-000423 月儿均保受限称形。PROJECT A/C 第14项依1303同场连续主语闭合身份；失忆自报名、父女亲称保时点，不用后名替写早见，不及其他月儿、蓝姓者或月亮意象。旧 `Lan Yue` 只留历史。 | 退役投影为空；目标及 forms 不变。另见 ENPR-001229。 |
| 1729 炼魂部落／无第六旧 ENT | 同意不造或删除第六 owner。完整读 dawn-return-five-rework A，继承其真实 `/root/r1_v06_rework_producer` → `/root` → `/root/r1_n0_530_541_counter` 链的有限同指裁定；PROJECT A/C 第1263项沿此采用。当前归 878／ENT-0391，FORM-000546 保524P7长式，FORM-000547 保986后改制称名。不是任意时点自由替换；不并毗卢旧宗189／ENT-0058或术法188／TERM-0138。 | item 无 owner，五表无“炼魂部落”独立实体或 NOM1729 owner 描述；标准投影为空。878目标投影不变，旧 `Soul-Refining Order` 及 ENT0391 的981旧描述未获本轮当前英语／首见再批准。 |

## 实际消费与阻塞

**已实测的直接阻塞。** `verify-consumption.py` 在本 job 的 `isolated-termbase/` 按原字节覆盖 P 五行，另四表原字节复制；调用未经修改的 `scripts/novel_pipeline.py::validate_termbase`。按标准补丁与分段函数在内存生成定本，SHA 为 `B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`，与正式 `build/zh-critical.txt` 相同。before／after 均 `valid=false`，唯一 error 相同：

```text
data/termbase/entities.tsv:349: '夜无忧' does not occur in recorded first unit SU-000899
```

原因是代码1737–1776行把全实体放入映射，并不按状态排除当前首锚检查；description 没有执行语义。两次 `canonical_owners` 均为1503，五个 retired 行仍在该映射和报告计数内。这个计数本身不证明它们已获当前英语使用权。`foundation_valid=true` 也不能替代严格 `valid`；M3装配17300–17312行明确因 `valid=false` 拒绝候选。五行差分没有造成新的首锚错误，却也没有解除已有阻塞。

**规范选择与历史读取须区分。** 实际调用 `m3_item_promotion_projection`：六个退休 item 均无 owner／alias／variant／relation 投影；六个活动目标的完整投影 before／after 相同。代码8986–9052行只为非 deprecated item 计算 canonical promotion，实体还须 `approved` 且英语吻合。因此没有发现五旧 owner 被当前 item 路由重新晋升为有效英语；也不能说只改 status 已让所有消费接口退出。

**三条表外英语附件需有限后继。** 当前 `english-precedents.tsv` 中 ENPR-000752→620、ENPR-000948→813、ENPR-001229→1082 仍为 `verified`；其原英语／来源只是历史输入。代码7833–7837行在中文历史视图中暂不验证英语表；一旦正式M2许可使英语视图启用，8861–8878行将遍历这三条并因所属 item 为 deprecated 报 `verified English precedent requires completed Chinese research`。这是实际表行加准确代码条件的静态结论，未伪报已完成全量 M3／nomenclature QA。五行 ENT 候选不处置这三条，故不得宣称退出完整。后继只需针对其历史生命周期提出受审差分；表已支持 `deprecated`，无须新框架或新英语研究。共享 SRC-M3-LOC-PINYIN 及目标项可用证据不得连带撤销。

其余四表针对五个旧 ID 的外键检查为零；精确表层检查亦未发现五旧名或“炼魂部落”的 alias／term／variant 行。22 aliases、5 relations、1 term-variant 全行已显示核对，隔离副本字节均未改；不存在需要误删的共享关系。顶层 nomenclature TSV 的旧 ENT 精确字段指针检查为零，813 notes 的 ENT0348 是禁止第二身份的历史说明。五旧项渲染候选仅 `shortlisted/rejected`，相关 NAME 已 superseded；DOS 的旧链不是当前 canonical 输入。1729 的 DOS-007753 为旧 M2 accepted 档案，保留旧研究与源链本身不等于第六 M3 owner，不因标签删除。旧 M3 P/C/A、历史 input、派工文字中的引用也不当作活动指针。

生成／检索代码另核 `create_sqlite_index`（3062–3306）及 `command_search`（18934–19009）：索引装入定本段落和题头，不装入 termbase 实体或英语；正文中继续检出孙云、祁连山等不表示旧 owner 复活。现有根 `corpus.sqlite3` 元数据仍为 D758，本次仅只读检查其表结构与五个首单元定向命中，未拿它冒充 B571 查询结果；也未调用会自动触发根 run_build 的 search。B571 现行首锚结果来自上述原标准 validator 与四个完整段落。

## 最小后继与版本边界

建议根保留本 P 的五行候选与文学边界，安排一个限于既有退役历史语义的技术后继：让原 validator／报告区分历史行与当前 owner，保留 schema、ID、枚举、外键及历史证据追溯，活动行继续严格核当前首锚；不得删 ENT0348、伪造现行夜字锚、改叶字制造第二 owner，或拿 foundation_valid／跳过QA代替修复。再由有权 P 提出上述三条 ENPR 生命周期差分，经真实独立审查、第三裁及原标准 M3 受控投影核验。C 本次不生产修稿或代码补丁；不扩展到其他 retired owner，不重开中文研究，不阻塞无依赖文学包。

审查开始时 P 的35输入及2输出均匹配。末次核验遇到授权的 M2 安装：仅 P 输入中的 forms 漂移，当前已是 `6BE89A7A945582D473DE83CB9AD2C20D8635F38B2AA625EADBC357097390283D`；其余34输入、2输出仍符。以指定 prestate 的 `02088EB4…AEC65D4` 比较，全文件差分恰为 FORM-000201、FORM-000552。本六项及六目标关联的全部七 forms（409、423、533、535、536、546、547）逐行含换行字节相同，退役六项仍无自己的 forms。此有限迁移不构成文学返工。锁单记录实际新版与旧副本，不回写 P 的旧锁。

真实检查范围：六项及其目标的完整相关表行、五条全部字段差分、四项退役 P/C ledger、上述六条 PROJECT C/A、813和1729专案裁定、五个旧 M3 item A 完整行及六目标的旧 owner 字段定位；P其余历史工件只复算锁，不冒称重读其整包。完整显示的四段仅为813当前拼写检查；未重读全书、访外源或选择新英语。标准五表验证是机械完整性复现，不是全库文学再审。未执行正式 build／安装、完整 nomenclature 或 M3 QA，未检查其他14旧 owner及未指定的在途包。全部实际输入、复现输出与范围记于 `verification.json` 和 `handoff-locks.json`。
