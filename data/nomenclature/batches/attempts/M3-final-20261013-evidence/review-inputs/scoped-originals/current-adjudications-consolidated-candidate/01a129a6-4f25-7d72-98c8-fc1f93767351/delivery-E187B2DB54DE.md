# M3 候选整理交付

冻结时间：2026-10-11 06:54:14 UTC。本目录只含 job-local 候选，不是正式安装、receipt、PROJECT 接受或 M3 通过。

## 候选内容

- `candidate/nomenclature/`、`candidate/termbase/`、`candidate/research/`：从当前正式表逐行重放锁定的 0078 BK 96 项差分、0080 v 859 项差分，以及 A 已批准的单行 `REND-004264`。ENPR-001725—001729 由 BK 锁定差分随 0078 责任链带入；未把它们错归 0080。未把 0079 表差分当成采用；v 的 0079 预检仍显示 85 个 selected REND 缺口。
- `candidate/packages/0078/`：BK 独立复现的 18 项候选、2041 条用法及 6 行用法差分，候选字节 SHA-256 `3B9B9304BF8DB2E126177CC4710D208BD3159C9AE9494BA22B15FBB760BEA4E8`。不声称旧未恢复源码已恢复。
- `candidate/packages/0080/`：锁定 280 项、487 selected uses、553 coverage observations。已附 161 项 owner 指针及 ENT-0851—1011；0078 十项旧指针只核等并复用。精确用法适用范围分别由 P/C/A 与 selector 锁约束。
- `candidate/termbase/`、`candidate/nomenclature/english-precedents.tsv`：包含 20 个退役对象的已裁生命周期差分；实体 5 行字段、TERM 14 行状态、ENPR 6 行状态均只改已裁字段，历史行与其它字段保留。
- `candidate/use-overlays/0079-three-route/`：保存已裁 3 条路由替换和 3 项说明覆盖的原始精确差分；此局部接口不表示 0079 全包闭合，也不并入正式表候选。
- `candidate/use-overlays/approved-local-20261011/`：按各自终裁 P/C/A 及原字节锁保存 counterwalker、cultural、other、techniques 四项局部后继；manifest 逐项列出真实任务 ID、有效范围与边界，作为侧车差分保留。东海链及载荷亦归档，唯一投影仍只有 `NOM-000544.notes`。
- `NOM-000544.notes` 仅按 2026-10-11 东海局部终裁精确替换，范围是首锚会合承诺及 SU-000500 的说明互证。

## 差分责任和源版本

`candidate-row-changes.jsonl` 为每个表行/字段变化记录 P、C、A 真实任务 ID、源锁、字段和用法范围；`owner-application.jsonl` 保留 171 行身份指针的逐项理由/锚点，`retired-application.jsonl` 保留每个退役字段的 old/new。来源具体责任稿列于 `source-locks.json`，CW 原预检的 120 个冻结输入均逐哈希复核。

候选绑定当前 B571 / patches 7A44 / M2 D82B / Chinese projection F0CA。D758 与 B571 保持为不同源版本；现有 v source-impact 中三个 D758→B571 段落重绑一并保存。0080 F01—F05 的旧局部 P/C 基于 D758；当前中文裁定与未安装源修不被误写为已进入 B571。本候选没有应用任何待安装中文 patch，后续源修安装后需按确切段落重绑并重算依赖 subject。

## 有限机械核验

- CW handoff 的 120 项输入已逐项核验，其中 119 项与 CW 锁定哈希相同；唯一例外是用户明确说明已更新分工的 `AGENTS.md`（旧锁 `6BC8D9B1797D3D1E103A7297526D8BE58E6FA67D3B415C62B67251969B72985F`，本次冻结 `BEEA3016B68396553EC7D3CEB39D5FDA505FA161B55B8870304EDF337D9D2D80`）。这只是工作指令更新，不是源文版本变化。24 项旧 v 输出及三个指定正式版本哈希均核符；适配脚本重产出的 0080 `row-diff.jsonl` 与旧 v 锁定 SHA 逐字节相同。
- 0078 行差分 96 项、0080 行差分 859 项、owner 171 项、retired 字段 30 项和本地 notes/REND 两行均按 `before` 精确断言后写入；最终候选唯一 ID 校验通过。
- owner 投影是 161 个新 0080 指针/实体加 10 个 0078 已存在指针等值断言；没有新增 alias、TERM、relation 或英语选择。
- 未运行 `m3-assemble`、覆盖 3318 个 active 对象、全体真实用法与 20 个退役对象的完整 M3 QA、正式合并或收据写入。此结果只供独立机械核验与主任务后续受控合并使用；未锁定或在途整包A不消费。

## 复现

从本 job 根目录依次运行：

```powershell
python .\assemble_v_projection.py --output-root .\v-base-reproduced
python .\candidate-delivery-v2\reproduction\prepare_candidate.py --v-base-root .\v-base-reproduced --output-root .\candidate-delivery-reproduced
```

执行前确认 `v-base-reproduced` 与本地锁定的 0080 `row-diff.jsonl` SHA 一致；两个命令的目标目录必须为空。完整输出哈希见 `handoff-locks.json`；该锁不代表自动 accepted。
