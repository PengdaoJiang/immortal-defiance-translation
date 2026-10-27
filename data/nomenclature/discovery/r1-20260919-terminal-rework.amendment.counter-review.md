# R1 terminal24 最小增补独立复核

日期：2026-09-19。

- counter-reviewer task_id：`/root/r1_n0_530_541_counter`；producer：`/root/r1_n1_seven_counter`；后续 adjudicator：`/root`。三者互异。
- context_policy：`full-context`。沿用本任务此前 terminal24 反审与其他范围历史，未继承本 producer 会话，不称新建盲审。收到两份 amendment 最终锁后才读取其完整 MD／JSON；不修改任何已锁工件。
- 结论：五个字段变更均为 `ready-for-adjudication`；原反审 R-01、R-02、R-03 在“原生产提案＋本次五项增补”的限定组合上均已解决。本轮没有新返工项。只有不同任务的裁定才能形成接受；此处不是正式 accepted、正式装配或 gate 放行。

## 受审链与来源锁

下列字节锁均由本轮直接重算核对。前三项保留历史原文，其旧错误不能单独拿来执行；后两项才规定本轮五个覆盖值。

| 工件（均在 `data/nomenclature/discovery/`） | SHA-256 |
|---|---|
| `r1-20260919-terminal-rework.producer.md` | `743347B3F467C359AA284E4DFA72926C6111CBF9DC02226C2E66E236FE601166` |
| `r1-20260919-terminal-rework.producer.json` | `DDF65867B7A608219265E41F43388FB59B4ABDCC6E30B627A0D1F1DF1B6AF08B` |
| `r1-20260919-terminal-rework.counter-review.md` | `42A233DED4A181896DE6884116496289A41AE2CE2722C3CA7C36642DA7CE4DE5` |
| `r1-20260919-terminal-rework.amendment.producer.md` | `326202843990A10B04CBFB34183F54D2140FA038269C1B17A6F532C6630286F2` |
| `r1-20260919-terminal-rework.amendment.producer.json` | `9204A02B330BFF0B4237523A654980A861FE7A6BB06C8A2525224300B2092574` |

amendment 的 `payload` canonical SHA-256 实核为 `089C1928E458CA3CD47407D81C329999BDE17DD9FAF192D9FA76657669B99239`。其六项 input_locks 全部相符，除上表前三项外还包括：

| 当前中文来源 | SHA-256 |
|---|---|
| `build/manifests/paragraphs.jsonl` | `11C2D4AC49306A2A6BD43838D88DB741D9DFB4E6C5B6F540377870FC3090E75C` |
| `build/zh-critical.txt` | `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46` |
| `data/editorial/patches.json` | `D12ACAF61DE97180FD5F20DA21E71BAD45176F95C025B7D6D05B23EE68312FBE` |

同时重读 AGENTS.md、`docs/editorial/codex-governance.md` 和 `docs/workflow/route-revision-20260919.md`，各自锁仍为 `1C8D9751F271246599209BAAAA296D7B91587C703DC548882500949A85947DA4`、`6C95D5EFD5368E1D7A50548F227FA3E40F84B26B9975CACFACD7565CB44D9242`、`3F74A9FA42EA9517182B0B7467465B0404CBCF0E9C08AA5A73F1F07C732139F5`。按其增量复核规则，继承未变的旧判断，不把相同源文再次计为新通读。

## 本轮实际实读与继承边界

本轮从当前 manifest 的 `zh_critical` 独立重读：

- SU-001763-P0032—P0042，连续 11 段：三次退步、玄罗转身、停印、缩印与物化。
- SU-001771-P0018—P0032，连续 15 段：口诀评试、原苏道表现与失选、王林考虑顺应记忆、第三魂融合的代价。

合计 26 段，不是 amendment producer 所读的 36 段，也不是本轮再次通读 1274 段。其余 24 范围全读、远锚及逐项判断，沿用上表锁定的本任务原反审，其 1274 段覆盖不改署、不重计。新稿十个嵌入证据段的来源 ID、全文与文本 SHA 均核对相符；十段都落在本轮实读范围内。字段核验与哈希一致只是身份依据，以下语义反证才支持闭合判断。

## 五个字段逐项结论

| change_key／精确对象与字段 | 判定 | 对原异议的实际复核 |
|---|---|---|
| `terminal-amend-1763-spatial`：SU-001763 的 `replacement.findings` | ready-for-adjudication | “之前”改“身后”。P0034用“并非…身前”明确排除相反位置，P0035玄罗转身与王林望向自己身前相互印证；P0038停印、P0039—P0041缩成实物。新句没有改三道支序或把金印当先已存在的实体。R-01闭合。 |
| `terminal-amend-1771-fusion`：SU-001771 的 `replacement.exclusions` | ready-for-adjudication | 新句明确王林与第三魂完全融合，代价为谢青消散、王林成为新的七彩，同时保留王林不愿如此。P0027的深融记忆／寻真门设想与P0028的拒绝构成条件性取舍，不是三魂已经齐聚或已经融合。新句恢复当场主体、对象与未实施状态。 |
| `terminal-amend-1771-derived-question`：SU-001771 顶层 `remaining_questions` | ready-for-adjudication | 单独核了此复制字段的完整旧／新值；与exclusions同改第三魂融合句，其前部周立跨词、七彩仙术等级、口诀阶段及外源未判边界不动。没有只改可读MD而让复制错误留在JSON。与上一行共同闭合R-02。 |
| `terminal-amend-1307-notes`：NOM-001307 的 `item_field_updates.notes` | ready-for-adjudication | 新值以冷目→胆怯犹豫→不由得放慢、心神纷乱→云雾少→失选代替“故意放慢”。P0021的“不由得”、P0023的无法集中、P0024的次等传法足以支持因果；未附会原苏道主动让赛。其余义界、余疑与旧锚列表原样保留，新增P0023在本增补独立证据中可追索。 |
| `terminal-amend-1307-sense`：NOM-001307 的 `n1_field_updates.novel_sense` | ready-for-adjudication | 与notes中的本书义逐字一致地纠正同一因果，保留“此段先授入门口诀”，未把评试当成熟术法全貌，也未把王林改写记忆的主动选择投射给原苏道。与上一行共同闭合R-03。 |

两处第三魂字段的新文案不再含“三魂全合”；两处苏道字段均不再含“故意放慢”。这不是用删除关键词代替判断：决定性区别是融合关系的参与者、故事当时的条件状态，以及“不由得”所写的非自愿失常。

## 载荷差异核验

使用标准 `scripts/novel_pipeline.py::canonical_payload_sha256` 校验三个完整原记录，均匹配 amendment 的断言；以深拷贝在内存应用五个带旧值断言的替换，并递归比较整个原 JSON。未写出新整包，未覆盖旧文件。结果仅以下五处不同，数组成员、顺序、其他字段和结构均未变：

```text
scope_replacements[3].replacement.findings
scope_replacements[11].replacement.exclusions
scope_replacements[11].remaining_questions
item_corrections[6].item_field_updates.notes
item_corrections[6].n1_field_updates.novel_sense
```

数组下标是本次核验定位，实际应用仍以 scope_id／item_id／batch_id 唯一 selector 和旧值断言为准，不能只按数字位置覆写。五个 old_value 全部与锁定原记录相等；五个 new_value 与新MD的对应完整值／共同句及其保留说明一致。

| 完整记录 | 原 canonical SHA-256 | 五项增补后的内存记录 canonical SHA-256 |
|---|---|---|
| SU-001763 | `6664B18357A4F56D0CD2E550F3FD47E4A3BF19FAF234617BA7ECF7FA4CCA6A04` | `1F72A361B9631F8ECB964A9DBFC5CA285DD340DA140385148271FA53B4C5D622` |
| SU-001771 | `CD8B5774C05FE70E7E86E485845F3849946D96880613952F110F0A651D5B0618` | `15F4F231DBAF054699F5199B0ADFA4E0CF3AFA16363B4A7FBC4A7C4D4F0B5EBD` |
| NOM-001307 | `979AA9D9669A99DBD1221D5B188ED98D32014FFA4151112E07A77D3E395D65C3` | `76B3AD49B4A20B90FFB1AA257983CE008DD3851B0F434010283E927724967C48` |

整个原 JSON 对象 canonical 为 `A60E7D96F5F0099585659F09C1C2D0B420ABB3CC9CB409268B8E4EFBECAFA574`；仅应用五项后的整个内存对象 canonical 为 `9DEDF7E7A475F7AF46F86C57233DE5D0AD575B97A2C3C1A4808F62CE3158AD77`。两者均不是正式 scope/item subject，不用于冒填装配后的 subject 或批准收据。

未变的30候选、23形式、9外范围影响和2源文问题数组还与原反审分别锁定的 canonical 值一致；其他22 scope及15项条目delta亦无内容变更。原反审对这些内容的ready仅原样继承，不因本轮成功成为“全部重新研究”。

## 可送裁范围与未解决边界

原反审22/24 scope及15/16条目delta的ready，加上本轮两scope和一条目内五个字段修复，足以将限定组合中的24/24 scope、16/16条目delta送裁；30候选、23形式、9外范围局部影响继续沿用原ready。此比例是锁定提案的可送裁范围，不是正式M2接受覆盖率。

两项M1疑问继续存在：1887“二十个九洲”与1888“二十九洲”的刀魂数量；1891火土水连续动作与雷火土列举的元素冲突。本次没有修中文、解除留疑或断言唯一答案。候选仍用局部proposal_key；NOM／FORM／M1稳定ID、旧subject、正式装配及QA均不在本增补的执行范围。

本轮只新增本反审文件。原producer两文件、原counter、amendment producer两文件、正式表、收据、gate、中文补丁与底本均不修改。下一步由 `/root` 对完整原链及本增补链作明确裁定；不得脱离五项增补单独将旧producer中的错误字段视为已接受。
