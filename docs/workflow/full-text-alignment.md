# 中文全文对齐与校勘工作流

这里的“对齐”首先是让每一处本地原文都进入可追溯的审查范围，并在全书内部对齐字形、专名、语义、叙事连续性和结构边界；它不是与任何网站或既有译本同步。

## 覆盖单位

- `PT-000001`：书名、作者行与内容简介，共 10 个非空段落；
- `V01`–`V13`：全部 13 个卷题；
- `SU-000001`–`SU-002079`：全部物理章节单元；
- 段落 ID 与全文检索用于定位，单元是当前审查与签核的最小覆盖范围。

`build/manifests/zh-review-template.tsv` 每次从当前修订层生成 2,093 个全量范围；Codex 审校任务的状态写入 `data/alignment/zh-review.tsv`。缺行等同 `unreviewed`，不会被当作已经检查。

## 确定性批次

正式终审不以 2,093 个互不相干的小任务推进，而由管线把相邻范围重算成有界批次：

- `M1-PT` 只含 `PT-000001`；
- 各卷使用 `M1-Vxx-nn`，不跨卷，每批含同卷连续的至多 12 个 SU；卷题只随该卷第一批进入，不占 SU 数量；
- 汉字预算按每个 SU 的 critical 题头与正文合计，单批不得超过 60,000；单个 SU 若已超过上限，管线直接报错，不暗中生成无界任务；
- 所有范围依原书顺序恰好出现一次，既不遗漏，也不重排或重叠。

当前 critical 文本确定地产生 **182 批**：前置文本 1 批，V01–V13 分别为 5、6、6、18、6、16、20、21、29、12、16、18、8 批，共 181 个卷内批次。当前最大卷内批次为 12 个 SU、59,498 个汉字；日后若已批准补丁改变字数，必须以管线重算结果为准，旧批次凭据会因输入或 subject 漂移而失效。

每批的生产输入摘要锁定：批内 scope 顺序和 critical hash、相邻 scope hash、段落级 diplomatic/critical hash、补丁 ID，以及 `patches.json`、`issues.tsv`、`issue-scopes.tsv`、`typo-candidates.tsv` 四份全局台账。生产收据的 `input_sha256` 必须等于这个 canonical manifest 的摘要。因此应先完成发现、补丁和问题路由，再冻结台账并建立正式三任务收据链；冻结后改动任一锁定输入都必须重新生产受影响的正式链。

## 三份 exact JSON 契约

以下对象是 exact-key 契约：不得缺字段，也不得加入未声明字段；数组必须逐项、按批次顺序精确覆盖全部 scope。示例中的摘要和 ID 是类型占位值，实际文件必须写当前管线计算值。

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
      "issue_ids": [],
      "paragraph_count": 1,
      "source_line_start": 8,
      "source_line_end": 8,
      "patch_ids": [],
      "checks": {
        "diplomatic_critical_checked": true,
        "adjacent_continuity_checked": true,
        "full_text_variants_checked": true,
        "heading_paragraph_quote_checked": true
      },
      "findings": "<完整、可读的scope发现>",
      "disposition_rationale": "<为何裁为该终态>",
      "notes": "<写入最终TSV的说明；可为空字符串>"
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
      "recommendation": "approved",
      "findings": "<独立复核发现>",
      "rationale": "<复核建议理由>"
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
      "disposition": "approved",
      "rationale": "<结合生产与反审证据的最终理由>"
    }
  ]
}
```

根级 `disposition` 是收据链是否接受；scope 级 `recommendation`／`disposition` 只能是该行最终的 `approved` 或 `unresolvable`。生产、反审、裁定文件分别由三个不同的 canonical Codex `task_id` 持有；反审收据的输入 hash 必须等于生产文件 hash，裁定收据的输入 hash 必须等于反审文件 hash。机器只核验这些身份、覆盖和摘要契约，不把四个 `checks: true` 当作文学判断本身。

## 原子组装

所有批次形成 accepted 三任务链后，运行：

```powershell
python scripts/novel_pipeline.py m1-assemble
```

命令从 hash-locked 生产 dossier 重建 2,093 行候选账本，并再次执行通常的 M1 校验。只有 182 批全部存在、三份 JSON 精确覆盖、subject／输入链未漂移、问题链接有效且 `typo-candidates.tsv` 不再含任何 `needs-*` 状态时，才原子替换 `data/alignment/zh-review.tsv`。缺批、重复的当前 accepted 批、链断裂、JSON 漂移或任何终态 blocker 都会在正式账本写入前失败；已有账本字节保持不变。

## 六种状态

- `unreviewed`：尚未进入 Codex 逐单元核读；
- `scanned`：已通读并完成初筛，但尚未裁定所有发现；
- `repaired`：已形成可重建补丁，仍待独立终审；
- `needs-review`：上下文、专名或结构仍需进一步内部核查；
- `approved`：当前范围已经过生产任务、独立反审任务和必要的裁定任务确认，可供后续阶段使用；
- `unresolvable`：单一底本无法唯一裁定，已由相互独立的 Codex 任务确认保留来源形态，并绑定问题 ID、论证档案和复核收据。

只有最后两种是覆盖终态。`unresolvable` 不是“猜一个答案”，而是把不能唯一修复的事实稳定下来，避免后续翻译任务在正文中私自补写。

## 机器与文学判断的边界

程序只负责基线哈希、精确锚点、稳定 ID、字面召回、覆盖、引用、失效和可重建性。固定模式、异常频次、词形差异和封闭类别都只是检索或风险路由信号：它们不能证明某处必为错字，也不能裁定语义、修辞功能、人物声音或修复方案。

文学判断由 Codex 任务完成。每个需要判断的异常必须形成可读 dossier，至少保存完整语境、全书用例、可行解释与反例、是否存在唯一修复及不确定性；随后由未参与初判的 Codex 任务反审。仍不能唯一裁定时，允许以“充分检索后无唯一内部证据”结案并保留来源形态，不以完成率压力强行改字。

## “高严重度异文”改称什么

此前的措辞不准确：仓库目前只有一个正文见证本，没有可供比较的另一本，所以不能笼统称为“异文”。现在统一称为“高严重度中文文本异常”，即可能改变意思、人物／术语身份、说话边界、章节边界或成段覆盖的问题，例如：

- 连续题头重号、无题题头和范围题头造成的边界不确定；
- 缺字、错字、专名冲突或引号方向足以改变句义；
- 跨章紧邻重复，但内部证据不足以断定是误植还是有意复沓；
- 全书中同一设定词的极少数异常写法。

只有用户将来明确提供新的本地中文见证本时，两个见证本之间的实质差异才登记为严格意义上的“异文”。

## 单元核读步骤

1. 对照 diplomatic 与 critical，核验该单元全部已应用补丁；
2. 阅读前后相邻单元，检查承接、时间线、人物、指代、数量与场景空间；
3. 检索全书同词、同名、固定搭配与罕见字形，区分作者习惯、人物声音和误写；
4. 检查题头、段落、引号、重复和疑似缺文，不机械按现代规范润色；
5. 唯一可证的修复进入补丁账本；不唯一的保持 diplomatic 字面并登记问题；
6. 写入当前 source hash、问题 ID、生产任务凭据和论证档案哈希，再由独立反审任务质疑；存在分歧时交第三个 Codex 裁定任务结案。

生产、反审与裁定任务不得以不同署名模拟独立性；收据必须绑定实际 Codex 任务、所审 artifact 哈希及 findings 路径。任何新中文补丁都会改变受影响单元哈希，使既有终审记录失效。机器报告只验证覆盖和追溯链，不替代 Codex 的文学推理。
