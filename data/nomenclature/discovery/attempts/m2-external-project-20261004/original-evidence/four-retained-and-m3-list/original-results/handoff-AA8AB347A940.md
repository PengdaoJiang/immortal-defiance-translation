# F198 四项原限保挂接恢复｜job-01 交接

## 处理结果

仅恢复 NOM-000459、NOM-000640、NOM-003191、NOM-001309 的现有 A/C 正向限保结论。四项由 `no-additional-external` 改为 `reuse`，补四条中文外部 claim，并在原继承链成员中补对应 claim/source ID。没有重访来源，没有扩查其他77项，也没有改 items/forms。

| 输入 | 复用来源 | 新 claim | 保留边界 |
| --- | --- | --- | --- |
| NOM-000459 大罗星 | EXT-01 / `SRC-M2-F198-0044` | `ZHOR-016892` | 仅“大罗”构件的仙道高天／仪礼语域；星体身份、命名先后、所有权仍由小说及旧裁决定。 |
| NOM-000640 名震罗天 | EXT-01 / `SRC-M2-F198-0044` | `ZHOR-016893` | 仅“罗天”构件语域；题中所指仍为小说星域，不补登天或醮仪叙事。 |
| NOM-003191 蓬莱乱法 | EXT-06 / `SRC-M2-F198-0047` | `ZHOR-016894` | 仅蓬莱神山名形；赛事及“乱法”机制不由辞书转引解释。 |
| NOM-001309 昆鹏 | DP / `SRC-MOE-REVISED` | `ZHOR-016895` | 仅“鹏”这一传说巨鸟构件；不判得名原因、鲲化鹏、神禽身份或作者取名动机。 |

SRC-MOE-REVISED 是项目现有教育部辞典源 ID；前三项复用已在本F198载荷登记的源 ID。没有新建 source row。昆鹏所用条目 URL、原访问日2026-10-03及辞书转引资格保存在新增 claim 行。所有源事实沿原锁定C/A，不是本任务重访。

## 锁、产物与校验

- 受审F198 C全文锁：`955427B1FFDEE46C10F9B34410C59429ECE6D98DE9168005FD1C09E80392F3DD`。恢复依据为该C末两节和四条明定输入。
- 原 geographic C/A：`614D4034A3C12E0E8807EC463A2D5E3D65FB61B75894C262836EFB7A5B493BC8` / `8C8CDD3749B28F062F0180D11BB8C6515F2192BFDA7A39D1A51EE2B02C360504`；mythic C/A：`E079EB91F40A08DD10995AA3C2651FFA634B80BD25294283EDD4D36EB57AB4E8` / `D3FE1BF55E4318E75AA1402FC3E906F3DF4B96B6F9180B32117A2B710762B438`。
- 四项结构化P/C/A映射锁：`BE53592BB30930196CC6F097ECD683484485B057A2371384AB028876B6E1EE1D`；昆鹏的来源资格另由原 `A-MOE-DAPENG` 裁文锁定：`FB3F9453BAAFF77717C25D5D2B5F40C07D8F00BF21A3288B16413F3F2D99B054`。
- 新载荷SHA256：origins `961F6FF6DAB15F7C3D2D5191E257858E377342EC4BB41F853BF7BFC70755904C`；sources `0995B31B2499BA22446B79EE8A0287A584F38A2DFF0FD4F9306B7D6A01AF191A`；fragment `96359817EEDE422FA99076265CB09E04EA5DCC837EEECBEAE71139F9B2C62D04`。
- 精确差分SHA256：`EF45C1C7A6F6F678ADBD57C59986E6ADD81D89C3A81AC6DF83BCCCFB58A6BCEF`。复现校验SHA256：`C2A8F98F52179B239FEE4B18C7C37354780E343464C86DC492A2E274223A1E27`。完整清单见 `artifact-hashes.json`。
- 已调用锁定pipeline的 `validate_m2_external_screening`，将输入限定为此F198确切198条。标准校验 valid=false、complete=true、disposed=198/198。原C before与本稿错误集完全相同：原有10个其他组的 name-analysis membership 错误仍在，新增错误0、撤销错误0；四目标组无pipeline错误。因此全198局部标准结果仍为valid=false，本job不报标准校验通过，也不触碰这10组。详见 `validation.json` 的 `baseline_comparison`；这不是阶段接受。

## 接续边界

本稿仅供下一真实独立C审当前四项及新增挂接，再由独立A明确裁定。M2当前整池仍是3027/3765，缺738项；本提案未进入根装配、未创建PROJECT或receipt、未改变M2状态。77项负向仍保持原有限查漏边界。M3仍 blocked；不进入M3、M4、TP5或翻译。

本稿不自填本任务task_id或receipt。宿主按本job的 `thread.started` 记录绑定真实生产者身份；不使用owner或继承环境ID代签。
