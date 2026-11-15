# 中文全文对齐与校勘工作流

“对齐”使每一处本地原文进入可追溯的审查范围，并在全书内部核对字形、专名、语义、叙事连续性和结构边界。本页保存已完成 M1 的合同；当前维护状态见[执行入口](continuation-20260919.md#当前执行入口)。

## 覆盖单位

- `PT-000001`：书名、作者行与内容简介，共 10 个非空段落；
- `V01`–`V13`：全部 13 个卷题；
- `SU-000001`–`SU-002079`：全部物理章节单元；
- 段落 ID 与全文检索用于定位，单元是当前审查与签核的最小覆盖范围。

生产期由当前修订层生成 `build/manifests/zh-review-template.tsv` 的 2,093 个范围，审校状态保存在 `data/alignment/zh-review.tsv`；缺行计为 `unreviewed`。

阅读沿连续场景和叙事弧组织；跨章关系保留稳定源段落引用。M1 对全部范围完成通本核读和独立审裁，风险决定追加核查深度。M2 继承有效的 M1、TP 和中文证据，记录每个输入的去向；拟采用外部结论及实质身份、词形、类别变化接受独立审查，排除项按风险有限查漏并记录范围和盲区。

## 确定性批次

正式终审由管线将相邻范围组织为有界批次：

- `M1-PT` 只含 `PT-000001`；
- 各卷使用 `M1-Vxx-nn`，不跨卷，每批含同卷连续的至多 12 个 SU；卷题只随该卷第一批进入，不占 SU 数量；
- 汉字预算按每个 SU 的 critical 题头与正文合计，单批上限为 60,000；单个 SU 超限时管线报错；
- 所有范围依原书顺序恰好出现一次。

当前 critical 文本确定地产生 **182 批**：前置文本 1 批，V01–V13 分别为 5、6、6、18、6、16、20、21、29、12、16、18、8 批，共 181 个卷内批次。当前最大卷内批次为 12 个 SU、59,498 个汉字；日后若已批准补丁改变字数，必须以管线重算结果为准，旧批次凭据会因输入或 subject 漂移而失效。

现有批次合同的生产输入摘要锁定：批内 scope 顺序和 critical hash、相邻 scope hash、段落级 diplomatic/critical hash、补丁 ID，以及 `patches.json`、`issues.tsv`、`issue-scopes.tsv`、`typo-candidates.tsv` 四份全局台账。生产收据的 `input_sha256` 必须等于这个 canonical manifest 的摘要。因此应先完成发现、补丁和问题路由，再冻结台账并建立正式三任务收据链；冻结后改动任一锁定输入仍按现行合同使相应正式链失效。

实际使用的补丁、问题、相邻连续性与跨章参照决定依赖和复核范围。机器批次承担覆盖与交付，跨批文学关系可连续取证，结论回挂各受影响范围。已锁 manifest 与收据保留原输入、责任和历史状态；依赖实质变化时按受控路线记录映射并验证，未变判断直接继承。

## 三份最小机器合同与可读文学档案

三份 JSON 规定机器追溯所需的最小字段，可读文学档案采用适合实际问题的结构。额外内容作为锁定证据，由独立任务判断其文学充分性。三个 scope 数组按 `scope_id` 集合精确覆盖本批范围，缺失、重复或未知 scope 报错；批次 manifest 与最终 canonical TSV 按原书顺序保存。

示例中的摘要和 ID 是类型占位值，实际文件必须写当前管线计算值。

生产 dossier：

```json
{
  "schema_version": 1,
  "dossier_type": "m1-alignment-batch",
  "stage": "M1",
  "batch_id": "M1-V01-01",
  "input_manifest_sha256": "<64位大写SHA-256>",
  "subject_sha256": "<整批治理载荷SHA-256>",
  "scope_records": [
    {
      "scope_id": "V01",
      "scope_subject_sha256": "<该scope治理载荷SHA-256>",
      "source_critical_sha256": "<当前scope正文SHA-256>",
      "review_status": "approved",
      "issue_ids": []
    }
  ]
}
```

独立反审 artifact：

```json
{
  "schema_version": 1,
  "dossier_type": "m1-alignment-batch-counter-review",
  "stage": "M1",
  "batch_id": "M1-V01-01",
  "producer_receipt_id": "RCP-YYYYMMDD-NNNN",
  "producer_output_sha256": "<生产dossier文件SHA-256>",
  "subject_sha256": "<与生产dossier相同的整批subject>",
  "scope_reviews": [
    {
      "scope_id": "V01",
      "scope_subject_sha256": "<与生产记录相同的scope subject>",
      "recommendation": "approved"
    }
  ]
}
```

裁定 artifact：

```json
{
  "schema_version": 1,
  "dossier_type": "m1-alignment-batch-adjudication",
  "stage": "M1",
  "batch_id": "M1-V01-01",
  "producer_receipt_id": "RCP-YYYYMMDD-NNNN",
  "review_receipt_id": "RCP-YYYYMMDD-NNNN",
  "review_output_sha256": "<反审artifact文件SHA-256>",
  "subject_sha256": "<与上游相同的整批subject>",
  "disposition": "accepted",
  "scope_adjudications": [
    {
      "scope_id": "V01",
      "scope_subject_sha256": "<与上游相同的scope subject>",
      "disposition": "approved"
    }
  ]
}
```

根级 `disposition` 是收据链是否接受；反审的 scope 级 `recommendation` 可以保留独立异议，裁定的 scope 级 `disposition` 必须等于最终账本状态。生产、反审、裁定文件分别由三个不同的 canonical Codex `task_id` 持有；反审收据的输入 hash 必须等于生产文件 hash，裁定收据的输入 hash 必须等于反审文件 hash。

producer 每个 scope 的最小机器字段为 `scope_id`、`scope_subject_sha256`、`source_critical_sha256`、`review_status`、`issue_ids`；反审记录 scope 身份、subject 与 recommendation，裁定记录 scope 身份、subject 与最终 disposition。历史附加字段原样保留。可读档案实质讨论 diplomatic/critical 对读、相邻连续性、全文变体、题头与段落、发现、反例、理由和剩余不确定性，由独立反审和裁定判断。

## 原子组装

所有批次形成 accepted 三任务链后，运行：

```powershell
python scripts/novel_pipeline.py m1-assemble
```

命令从锁定生产 dossier 重建 2,093 行候选账本，执行 M1 校验，并按 canonical 原书顺序写出 TSV。原子替换 `data/alignment/zh-review.tsv` 的条件为：182 批齐全且唯一、三个 scope 集合精确覆盖、subject／输入链有效、问题链接有效、`typo-candidates.tsv` 的 `needs-*` 状态清零，以及全部终态 blocker 闭合。检查失败时保留原账本。

## 六种状态

- `unreviewed`：尚未进入 Codex 逐单元核读；
- `scanned`：已通读并完成初筛，但尚未裁定所有发现；
- `repaired`：已形成可重建补丁，仍待独立终审；
- `needs-review`：上下文、专名或结构仍需进一步内部核查；
- `approved`：当前范围已经过生产任务、独立反审任务和必要的裁定任务确认，可供后续阶段使用；
- `unresolvable`：单一底本无法唯一裁定，已由相互独立的 Codex 任务确认保留来源形态，并绑定问题 ID、论证档案和复核收据。

最后两种是覆盖终态。`unresolvable` 固定单一底本的未决事实，后续翻译继承其来源形态和不确定性。

## 机器与文学判断的边界

程序负责基线身份、精确锚点、稳定 ID、字面召回、覆盖、引用、失效和可重建性。固定模式、异常频次、词形差异和类别提供检索与风险路由；Codex 文学任务判断语义、修辞、人物声音和修复方案。

每个需要判断的异常形成可读 dossier，保存完整语境、全书用例、可行解释与反例、唯一修复的依据及不确定性，随后由独立任务反审。充分检索后仍无唯一内部证据时，以保留来源形态结案。

## 高严重度中文文本异常

仓库采用一个正文见证本。“高严重度中文文本异常”指可能改变意思、人物／术语身份、说话边界、章节边界或成段覆盖的问题，例如：

- 连续题头重号、无题题头和范围题头造成的边界不确定；
- 缺字、错字、专名冲突或引号方向足以改变句义；
- 跨章紧邻重复，但内部证据不足以断定是误植还是有意复沓；
- 全书中同一设定词的极少数异常写法。

只有用户将来明确提供新的本地中文见证本时，两个见证本之间的实质差异才登记为严格意义上的“异文”。

## 单元核读步骤

1. 对照 diplomatic 与 critical，核验该单元全部已应用补丁；
2. 阅读前后相邻单元，检查承接、时间线、人物、指代、数量与场景空间；
3. 检索全书同词、同名、固定搭配与罕见字形，区分作者习惯、人物声音和误写；
4. 检查题头、段落、引号、重复和疑似缺文，按原书用法判断；
5. 唯一可证的修复进入补丁账本；不唯一的保持 diplomatic 字面并登记问题；
6. 写入当前 source hash、问题 ID、生产任务凭据和论证档案哈希，再由独立反审任务质疑；存在分歧时交第三个 Codex 裁定任务结案。

收据绑定三个实际独立的 Codex 任务、所审 artifact 哈希及可读档案路径。新中文补丁改变受影响单元哈希，相关终审记录随之进入待复核；机器报告核对覆盖和追溯链，文学档案承载判断依据。

补丁后比较旧、新原文与旧审读结论，据此选择需要复核的场景、相邻承接、跨章关系、人物身份、说话者及剧情揭示次序。继承判断保留原输入、责任与出处，新任务记录实际变更及继承有效性。全书后段可用于校勘取证，札记标明证据位置；译文措辞遵循当地原文的披露范围。
