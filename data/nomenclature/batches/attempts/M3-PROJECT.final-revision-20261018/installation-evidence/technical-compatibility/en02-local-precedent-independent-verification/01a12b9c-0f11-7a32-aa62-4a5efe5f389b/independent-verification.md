# EN02 局部先例载荷：独立机械核验

## 身份与结论

本次真实 task ID：`01a12b9c-0f11-7a32-aa62-4a5efe5f389b`，取自本 job `stdout.jsonl` 首事件 `thread.started.thread_id`；该事件没有独立的 `task_id` 字段。

核验结论：在本份限定范围内，未发现机械物化错误。报告只确认锁定输入与局部载荷的映射、列值、来源绑定、适用限制和当前状态；不构成文学接受、正式表安装或 M3 通过。

## 锁与核验范围

- `reconciliation.md` SHA-256：`1E1943C22EAB5FD70655DD8E537F8F34125364ED725ACB43F88A26EC10AF3AB2`；`enpr-local-payload.tsv` SHA-256：`49DA7D99B7ACC55E07023A4AD28AD748AD3C61769B4CC8327A492B8E62BBD1A2`，均与派单相符。
- 输入锁 `input-locks.json`：`42A3451A4E9453C1E5D9EA674F0D394F00449B7080E302739D1B90498169579D`；输出锁 `output-locks.json`：`C3655145C01BA2041E0659FA8989AC99D00C98AE899491CC2265E40277AA0CC3`，均相符。根 `AGENTS.md` 当前哈希也与输入锁相符。
- 直接核对锁列出的 0079 P 条目、P source mapping、P 理由/用法、C 来源边界、A 来源裁定，以及 C-S01/02/03/04/07/10 的原始访问事实和 `source-limits.md`。相关文件哈希与输入锁相符。只核读本任务涉及的 12 个对象及其来源用途，不重审整批文学裁定。
- 对照 FB 当前 `english-precedents.tsv`、EN02 的 687 项选值、precedent index、298 条冻结 ENPR 记录、显式 N2 绑定和 sources 登记；未重哈希全树其余输入，也未访问或重开外部网页/PDF。

## 核验结果

- EN02 集合为 687 个唯一 item；冻结目标记录为 298 行、覆盖 272 项；FB 当前 ENPR 表有 2,170 行，目标中 415 项无现行 ENPR 行。
- 在这 415 项中，21 条显式英语来源绑定涉及 12 项；另有 3 项仅有中文 N2 来源，400 项没有显式 N2 绑定。因此余下 403 项不因缺少 ENPR 行而需要补造英语来源或启动新研究。
- 载荷 21 行、13 列；列序与当前标准 ENPR 表一致，所有字段非空，precedent_id 与 item/source 对均无重复。载荷的 21 个 item/source 对与上述 21 条英语来源绑定逐项完全相同；21 个 source_id 均已登记，均不存在于载荷所针对的既有 item/source 对中。与当前 2,170 行比较，没有 ID 碰撞或完全重复行。
- 12 项的锁定英文主选与当前 0079 after-combination 值一致。载荷 `notes` 中指向 `P-n-item-choices.jsonl` 的 21 个行号均能回到对应 item_id。
- 状态分布为 16 条 `analytical-equivalent / verified` 构件或母名支持、5 条 `attested / excluded` 的 kalpa 负控；domain、evidence_type、status 均在 schema 允许值内。没有把虚构整名标成外部 `attested` 正例，也没有未排除的 kalpa 正向记录。
- 来源边界与锁定 P/C/A 相符：DILA 只支持时间单位义的负控；IEP/SEP 仅支持阴阳或 qi 构件；Pregadio 仅用样页 Q/qi 部分且保留未做视觉校页及不支持完整阶名的限度；九州来源仅为记录/摘要，支持朱雀母名，不延伸到觉醒机制。旧来源 ID、登记访问日、版本/段落定位及未重访限制均沿用登记记录。
- `verified` / `excluded` 是 ENPR 行内证据处置，不是本地候选载荷已接受。21 个键仍为 `EN02-LOCAL-...`；未分配正式 ENPR ID，未改正式表或接受状态。无需新增选义即可完成本次机械映射核验。

## 未核边界

本报告不重审 687 项完整文学历史、不逐项复核其余 415 个对象的文学处置、不重访任何外部来源、不验证整棵 30 输入/3 输出锁树，也不判断 M2 后继接受、M3 接受或载荷安装资格。若后续要求把构件证据扩成整名直证，或改变上述适用范围，须交回文学生产者作新的明确判断；本报告不代选、不代签。
