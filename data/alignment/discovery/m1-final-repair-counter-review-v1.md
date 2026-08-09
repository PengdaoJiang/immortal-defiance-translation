# M1 最终修复落账：独立反审 v1

- task_id: `/root/m1_repair_verify`
- role: `counter-reviewer`
- stage: `M1`
- review boundary: 只读核验 `仙逆.txt`、`data/editorial/patches.json`、`data/editorial/issues.tsv`、`data/editorial/issue-scopes.tsv`、`data/editorial/typo-candidates.tsv`、当前 `build/` 语料及 `data/alignment/discovery/` 中既有生产／反审／裁定档案；未使用外部中文见证、平台目录或任何英文版本。
- literary-ledger disposition: `accepted`
- repository-verification disposition: `changes-required`
- changes-required boundary: 修复账本本身通过；唯一错误是新增未决 scope 使一个既有单元测试夹具过时，详见第 8 节。本文未修改任何共享账本、脚本、测试、gate、receipts 或 build。

## 1. 锁定快照

| artifact | SHA-256 |
|---|---|
| immutable baseline `仙逆.txt` | `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3` |
| critical text `build/zh-critical.txt` | `852BFEA85BF31A74B95AC0E07D4322770B6046363FD6AB59607ADCBC2A60B835` |
| `data/editorial/patches.json` | `B8EFBD0437C6BB1FCF9E53DD82ABF07E2F2479FE5AC19DECB9E037CB068CA26B` |
| `data/editorial/issues.tsv` | `0F1F5ABC3A0F067D70F35E7A40B5F2A15C8FBAE0E61CF9F8F4968CEF90C643DF` |
| `data/editorial/issue-scopes.tsv` | `1B996DD8F5496DD5E8C267C2A8C9AA46238C695DE78DCE639468F6AE13415C8D` |
| `data/editorial/typo-candidates.tsv` | `F141003D6ED2999CB58BA0DE817C4EAF4BC471F2E6C5D33F21391E5EA4E87FA3` |
| source-unit manifest | `15C0B1856FA398E0294F5A9E220B0794741C2F5A3B8340598E890BE35C9E8AEC` |
| paragraph manifest | `0407B7A3180E5CE392898020A9EB3FBD63D6FDF6B132EC5575AAEA628C8E556E` |
| generated patch log | `A5945836EE495560CFEB384890B0C7DDDA7726D74E1CC13D4BAE12D13F3D69A6` |

基线仍为 126,983 个物理行，哈希与锁定基线一致；未发现底本被改写、改名或重排。

## 2. 净统计与可复现性

- 补丁账本共 298 条：`approved` 286 条，`withdrawn` 12 条；patch ID 无重复。
- 286 条批准补丁在内存中按正式顺序重放成功，共应用 1,043 个 occurrence，生成 126,984 个 critical record。
- 内存重放所得 critical SHA-256 为 `852BFE...B835`，与当前 `build/zh-critical.txt` 逐字节哈希一致；内存 patch log 与 `build/manifests/patch-log.jsonl` 的 286 条记录逐项一致。
- 本轮 forensics／structure 落账新增 94 条批准补丁记录、106 个 occurrence；行锚互斥约束、全局规则计数断言和依赖顺序均通过正式 ledger validator。
- issue 账本 55 条：`approved` 22、`accepted` 6、`detected` 27；issue ID 无重复。
- issue-scope 账本 152 条：`repair-applied` 101、`review-context` 3、`unresolved-source-condition` 48；三元组无重复。48 条未决链接覆盖 46 个唯一 scope。
- 候选账本 54 条：`patched` 5、`preserve` 45、`unresolvable` 4；`needs-*` 为 0。

## 3. 十二条撤回与既有结构补丁

指定的十二条旧补丁全部且仅以 `withdrawn` 保留 provenance：

`PATCH-GLOBAL-0043`、`PATCH-GLOBAL-0069`、`PATCH-GLOBAL-0105`、`PATCH-GLOBAL-0115`、`PATCH-GLOBAL-0116`、`PATCH-GLOBAL-0121`、`PATCH-GLOBAL-0157`、`PATCH-GLOBAL-0159`、`PATCH-GLOBAL-0171`、`PATCH-GLOBAL-0176`、`PATCH-GLOBAL-0185`、`PATCH-M1-CAND-0030`。

它们各自的 baseline expected 字面在重建 critical 中恢复到裁定计数：依次为 1、1、5、2、1、4、1、1、1、2、1、1；没有以“反向补丁”掩盖撤回。

`PATCH-STRUCT-0003` 仍为 `approved`，并由 `ISSUE-STRUCT-0002` 完成三层追溯：`V07 / repair-applied`、`SU-000644 / review-context`、`SU-000645 / review-context`。删除 L41655 重复卷题的动作没有移动或重写正文。

## 4. Forensics accepted 项逐项闭合

按 `m1-forensics-adjudication-v1.md` 的最终覆盖裁定核对，以下集合均已准确落补丁：

`F003–F008`、`F010–F012`、`F015–F019`、`F021–F026`、`F029`、`F032–F035`、`F038–F039`、`F041–F049`、`F051`、`F053–F058`、`F060–F065`、`F067–F081`、`F083–F092`；另有分锚批准的 `F013-a/b`、`F031-a/b/c/d`，全局十二处 `凝行→凝形`，`P001–P003`、`W001`、`U014-a`，以及结构 `S001–S004`。

特殊限制全部满足：

- `F074`、`F078`、`F092` 只复用既有 `PATCH-M1-CAND-0034`、`PATCH-M1-CAND-0026`、`PATCH-M1-CAND-0007`；没有重复建立相同修复。
- `F088` 唯一 replacement 为 `整个原始山上所有`，没有采用已被裁定排除的“原始阵上”。
- `F031` 只命中 L7846、L13328、L14651、L36860 四个精确行锚；没有全局改写 `似得`。
- 同行双修复已合并为单一 immutable anchor：`F032/F033`、`F038/F039`、`F054/F055`、`F076-b/F091`；没有重复行锚或越界替换。
- `S001` 为 L36781 `（1）→（2）`；`S002` 为 L41442 `第657章 老怪降临（1）`；`S003` 为 L41525 `第658章 老怪降临（2）（此卷终）`。S002 与 S003 同时存在并同时生效，没有半应用状态。
- `S004` 与 `F071` 合并为受 occurrence=2 保护的 `朱雀幕→朱雀墓` 全局规则，恰好覆盖 L29242 题头与 L102224 正文。

## 5. Rejected-preserve 未被误改

裁定要求保留的关键字面在重建 critical 中仍以精确计数存在：`未冕之王` 1、`徒然增加` 3、`准备第三关的人选后` 1、`韬光隐晦` 2、四处合法动词 `似得到／似得到了`、`濡慕` 2、`内杠` 1、`一副奇异的景象` 1、`不再此地打扰` 1、`不再此界` 1、`近一步说话` 1、`再再后面` 1、`传飘而出` 1、`被其撕杀` 1、L6164 单破折号表达 1。未发现 approved 补丁越权命中这些形态。

候选表还把撤回的十个作者性／有效形态分别登记为 `TYPO-CAND-0036–0044` 及 `TYPO-CAND-0030`，状态均为 `preserve`，与裁定一致。

## 6. Unresolvable 闭合

最终裁定的新增／复用未决项均满足“保留 diplomatic 字面 + active issue + exact `unresolved-source-condition` scope link”：

- `F001` → `ISSUE-M1-FOR-F001 / SU-000005`
- `F002` → `ISSUE-M1-FOR-F002 / SU-000009`
- `F013-c` → `ISSUE-M1-FOR-F013C / SU-000112`
- `F014` → `ISSUE-M1-FOR-F014 / SU-001458`
- `F027` → `ISSUE-M1-FOR-F027 / SU-000170`
- `F036` → `ISSUE-M1-FOR-F036 / SU-000435`
- `F037-c` → `ISSUE-M1-FOR-F037C / SU-000709`
- `F050` → `ISSUE-M1-FOR-F050 / SU-000917`
- `F052` → `ISSUE-M1-FOR-F052 / SU-000960`
- `F059` → `ISSUE-M1-FOR-F059 / SU-001075, SU-001416`
- `F066` → `ISSUE-M1-FOR-F066 / SU-001307`
- `F082` → `ISSUE-M1-FOR-F082 / SU-001882, SU-001975`
- `U001` → `ISSUE-M1-FOR-U001 / SU-000018`
- `U002` → `ISSUE-M1-FOR-U002 / SU-000144`
- `U006/U007/U009/U010` → 既有 `ISSUE-M1-CAND-0021/0022/0024/0031` 及各自唯一 scope
- `U013` → `ISSUE-M1-FOR-U013 / SU-000937`
- `U014-b` → `ISSUE-M1-FOR-U014B / SU-001473`
- L121700 → `ISSUE-M1-FOR-PABAI / SU-001994`
- 撤回 0043 → `ISSUE-M1-FOR-W0043 / SU-001876`
- 撤回 0069 → `ISSUE-M1-FOR-W0069 / SU-000688`

旧 `ISSUE-MISSING-0001` 已改为 `accepted / superseded-repair`，明确指向新的 active `ISSUE-M1-FOR-W0043`，因此旧“补他并删逗号”方案不再作为批准修复生效。所有新增 active 项状态均为 `detected`；既有范围、重号、缺题与跨章重复则继续以 validator 接受的 `accepted` 未决状态锁定。

## 7. 候选裁定

`typo-candidates.tsv` 中没有任何 `needs-*`：

- `patched`：`TYPO-CAND-0007`、`TYPO-CAND-0026`、`TYPO-CAND-0034`、`KNOWN-SENTENCE-GO`、`KNOWN-SENTENCE-PINGTIAN`；
- `unresolvable`：`TYPO-CAND-0021`、`TYPO-CAND-0022`、`TYPO-CAND-0024`、`TYPO-CAND-0031`；
- `TYPO-CAND-0030` 已从旧 patched 结论回到 `preserve`，相应补丁为 `withdrawn`；
- 其余候选为 `preserve`，包括最终裁定新增的作者性字形／构词记录。

状态、理由、next action 与最终裁定一致。

## 8. 唯一精确错误：单元测试夹具过时

命令 `python -m unittest tests.test_chinese_alignment` 的 21 项中 20 项通过、1 项失败：

`tests.test_chinese_alignment.ChineseAlignmentTests.test_exact_batch_contract_is_accepted`

失败不是补丁／issue 落账错误，而是测试夹具仍把 `SU-000005` 与 `SU-000009` 构造为 `approved`。本轮裁定已分别给这两个 scope 增加 active unresolved links：

- `SU-000005: cannot be approved while active unresolved issue ISSUE-M1-FOR-F001 is linked`
- `SU-000009: cannot be approved while active unresolved issue ISSUE-M1-FOR-F002 is linked`

修复方式必须是更新测试夹具：改用无 active unresolved link 的 clean scope，或把这两个 scope 按正式契约构造为 `unresolvable` 并引用对应 issue；不得删除真实 issue link 或把确定未决项伪装成 approved。

补充验证：`doctor` 全部通过；`chinese-qa` 仅报告正式 M1 ledger 尚为 0/2,093（这是批次组装前的预期 incomplete 状态），没有账本 schema 错误。

## 9. 反审结论

最终修复落账在文学裁定、精确锚点、撤回恢复、未决约束、候选状态和可复现性六个方面全部成立，可以作为 M1 批次生产的锁定文本输入。进入批次生产前应先修复第 8 节的测试夹具并重跑相关测试；除此之外，本反审未发现共享账本需要返工的项目。
