# EN03 四包部分交付：独立机械核验

**结果：本派单范围内机械核验通过；候选仍未接受。** 本核验只复现并检查冻结交付，不作文学 C/A，不分配标准编号，也不代替后续最终确认或项目验收。

## 锁定基底与复现

直读的冻结交付为 `build/cli-construction/m3-four-unfinished-english-streams-20261011-en/job-03/build/candidate-delivery/`：

- `handoff.md`：`555E5B6731CBCE1968E17A7905063D305C3786D6B5462F3B18BD5A0D7855683A`
- `input-output-locks.json`：`416DF05EE5EE61DF32916971C751DA69FACC57033339FA829C8092D9D1E43B4D`
- `build/prepare_delivery.py`：`2606D4D4984975713CA446F7BFC5D537356ADF3AADB7888B2FA17E1D3DE99FF2`

将原脚本逐字复制到本 job 的 `build/prepare_delivery.py` 后，只从本 job 执行。原目录脚本未运行，冻结输入未改：

```powershell
py -3 build/prepare_delivery.py
py -3 build/verify_partial.py
```

复现脚本只在本 job 的 `build/candidate-delivery/` 写输出。独立检查重算完整受影响行及局部片段，并复核锁定输入、候选消费、锚点和指定差分。完整输入、输出与检查锁见 [verification-locks.json](build/verification-locks.json)；检查程序见 [verify_partial.py](build/verify_partial.py)。

## 核验结果

独立检查 **22 项全部通过**：冻结锁记录的 60 个输入当前哈希及字节数一致，其中 20 个明确任务哈希锁逐项相符；16 个交付输出与本 job 隔离重放逐字节一致。重放锁中的计数也与冻结锁相同。

四包对象数为 techniques 445、culture 206、allusions 174、other 129，共 954。它们由 898 个局部渲染候选（414/196/161/127）和 56 个继承链接（31/10/13/2）无重叠覆盖。954 条逐对象 P/A 用法载荷和 954 个当前 D9A4 锚均在位；锚类型为正文段落 777、附文段落 14、来源单元标题 152、卷标题 11。

954 是对象载荷数，不是实际用法实例总数。按载荷中的结构核数，allusions 的 174 个对象包含 371 条 A 范围/用法处分、197 个 U 单元引用、151 个不同 U 单元；这些 U 单元也不等于逐处正文命中总数。其他包保留各自 P/A 原有的用法结构，没有硬凑成一个全书用法数。

关键消费与差分核验如下：

- `NOM-002009` 的输出载荷含有效 A 的 G22、选择行 U084/U085，以及两条完整有效条款。U084 保留 1344P8 的局部用法、声源和“魂散而怨仍留”的限定；U085 保留只适用于已读 129 段及明确例外的边界。这里没有将对象行或索引当作完整用法审查。
- 晚到主选在三处当前消费者一致：`NOM-003033` D001 从 “the Ancient Clans' universal kill order” 更新为 “the Primordial Starfield's universal kill order”；`NOM-003042` D004 从 “oath of the Ancient Clan Alliance” 更新为 “oath of clan allegiance in the Primordial Starfield”；`NOM-000936` D022 从 “Ancient Devil star marks” 更新为 “Ancient Demon star marks”。用法载荷、渲染候选及 owner 投影的主选后值相同；旧值仍只保留在其冻结来源行中。
- 功法的前置 overlay 顺序为 D044、D045、D051、D052，逐条按锁定片段应用；D045 先于 SR-05。随后六个 adopted span 在五条完整行上精确重放，四个必要用法构式和八个组合预览均保留。差分没有扩成全局“魔”或“元神”替换。
- 文化包四条 A 采用替换均由锁定原行上的唯一片段生成，整行其余文字保持不变。
- other 包准确重放 D001–D056 共 56 项、涉及 45 条完整行；另核 `NOM-001437` 的后继路由五个字段变更与有效 A 差分一致，保留其归属、限定及来源历史。
- 先例文件有 965 行，其中 54 条是已有 verified 字面匹配记录（32 条匹配主选、22 条匹配锁定 P/A 用法文本）；其余 911 行标记为未找到字面匹配。未新增先例，也未把先例链接扩成新的文学适用批准。

## 已知边界与未完成项

冻结材料仍明确保留 85 个未决 owner 表路由、521 个 local term 候选中的 132 个未明词类，以及待后续确认的 rendering strategy、register、各项 review、derivatives 等字段。已带入 176 个既有 FORM、6 个单字段限制；本次没有分配 REND、ENPR、TERM、ENT、FORM、NAME、ALIAS 或 TERMVAR 编号，也没有写接受状态或 receipt。标准全量验证未运行。

冻结的 `scope-discrepancy.json` 仍沿用准备时“root to reconcile”的旧说明。其状态已被根部收件记录明确解决：根记录第 33 行说明 allusions A 的 1344P8 是 `SU-001344-P0008`“魂飞破散”，挂 `NOM-002009`；670P55 是另一单字源修及 `NOM-000091`/`ENT-0006`、`NOM-000676`/`ENT-0267` 回指。`NOM-001344` 仍属 persons 的 Yunkong、锚 `SU-001836-P0026`，不迁入本流、不改值、不增待审。冻结旧说明按原样复现，本核验未改写。

本结果只说明上述机械交付可复现且指定接口一致。它不表示 85/132 项或待补 rendering 字段已完成，也不将部分候选升级为接受。

本 job 的 `request.json` 显示 `task_id` 为 null，且当前 job 未提供 `thread.started` 身份记录；因此本报告不写 task ID 或 receipt，也未使用 owner/继承任务 ID 代签。
