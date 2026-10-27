# R1 终末两处 M1 中文校勘裁定

2026-09-19。adjudicator：`/root/r1_n0_530_541_counter`；context_policy：`full-context`。

**两项精确修法均 accepted，2/2；尚未实施。** `terminal-source-knife-count` 限 SU-001887-P0022 删一“个”；`terminal-source-element-list` 限 SU-001891-P0027 的指定列举槽“雷→水”。接受的是下列完整旧行到完整新行的有据最小变化，不是 M1-V12-09 全批重新 approved，不是补丁已经生效，更不放行 M2／PROJECT gate。

## 1. 责任链和输入身份

本新稿 producer 为 `/root/r1_n1_seven_counter`，counter-reviewer 为 `/root`，本任务为第三个不同 canonical task_id。我此前曾反审 terminal24 的 M2 提案，保有其发现两处源文问题的上下文；本次不假称隔离，也不把旧 M2 反审或其裁定换署成这次新 M1 校字生产。此处直接评估新 producer 的精确修法和 root 的新 counter，旧“交 M1”结论只作为来源历史。

完整阅读本次 producer MD、完整 JSON（分段读取全部字段）、counter MD、root 的 terminal 组合裁定；另读旧 M1 三份工件内 SU-001887、SU-001888、SU-001891 的九条完整记录。AGENTS、治理和修订路线沿用本会话刚完成的完整阅读，本轮另完整读 `docs/workflow/full-text-alignment.md` 与 `docs/editorial/source-policy.md`。

以下新工件均位于 `data/nomenclature/discovery/`：

| 对象 | SHA-256 |
| --- | --- |
| `r1-20260919-terminal-two-m1.producer.md` 文件 | `8950A4E1109501F012757AE14970AE43E479F636A788EA2077D1695AA8ED8DC8` |
| 同前缀 `.producer.json` 文件 | `D84F7D29986420DDCB706D8F44173B203587E3E65432D00A965F375E62824A28` |
| `r1-20260919-terminal-two-m1.counter-review.md` 文件 | `6CA5EDD6C9346F5F89CDEC117E81C39F7F10991DC6695EF3A59D8B406F9CC65B` |
| 新 `{proposals,evidence}` canonical | `CC6045507508B7B86E62B19377B463A830B5FC2DE9AB303045120B29E6C503D0` |
| 新 `{input_locks,upstream_source_issue_proposals_sha256}` canonical | `5ABC4544A3BD842CA68E99327B5394A8EB41FC8785BCAAF3F6E0CBD062E58B49` |
| `terminal-source-knife-count` 整条新 proposal canonical | `05647FCB15265FD9219E60B004982C9155A340781C0725C05CD18A3B3C8A4C34` |
| `terminal-source-element-list` 整条新 proposal canonical | `EBF9C8430D7223D40E1738AE149A152A82861423D718CB640B54E67C3B59FD80` |

旧 terminal producer JSON 文件锁仍是 `DDF65867B7A608219265E41F43388FB59B4ABDCC6E30B627A0D1F1DF1B6AF08B`，两条 `source_issue_proposals` 数组 canonical 为 `C1F46C01E8EBC0E29ABC0836EFE940120A6688B22345845F1489156D10D13CBB`。root 的旧 `r1-20260919-terminal-rework.adjudication.md` 文件锁为 `93897E6C943309FA904ED6F0475B66F2CF716BD6D227507B3B475DC632799CDD`，其中明确“采纳登记方向，未裁字”。本次新裁字没有回写该历史。

新 JSON 仍为 `m1-bounded-research-proposal`，不是正式批包 `m1-alignment-batch`；上述提案摘要也不是正式 M1 subject。稳定 issue/patch ID 仍未分配，`apply_now=false` 仍有效。

## 2. 本次实读和源锁

本轮实际展示并读完 **244 个不重复正文段，另 6 个题名**。不是 producer 的 391 段、counter 的 187 段或我旧 terminal 反审的 1274 段的重复署名。

- 完整正文：SU-001887 的 28 段、SU-001888 的 53 段、SU-001891 的 43 段、SU-001892 的 58 段，共 182 段。
- 连续补窗：SU-001787-P0007–P0011 的 5 段、SU-001890-P0035–P0050 的 16 段。
- 全文检索后逐段读完“阴刀”“镇压之魂”“九洲”的全部正文命中；在前两项以外增加 41 段。阴刀 44 命中、镇压之魂 2 命中、九洲 3 命中有交叠，不能直接相加。
- 题名：SU-001787、001887、001888、001890、001891、001892 的当前 heading。没有声称 SU-001890 全章或 M1-V12-09 全 12 范围重读。

本次实读投影按 manifest 原顺序去重为 `[{paragraph_id,critical_sha256}]`，canonical SHA `45CF906DF20D40CAA9A1107126F0DD46928400F429EAE6C2FBF06765EED11C17`。这只界定阅读范围，不证明文学正确。源为当前本地受控中文 `SRC-LOCAL-CRITICAL`，访问日期 2026-09-19；没有外部见证本、英译或平台目录。

| 中文输入 | 文件 SHA-256 |
| --- | --- |
| 不可变 `仙逆.txt` | `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3` |
| `build/zh-critical.txt` | `AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46` |
| `build/manifests/paragraphs.jsonl` | `11C2D4AC49306A2A6BD43838D88DB741D9DFB4E6C5B6F540377870FC3090E75C` |
| `build/manifests/source-units.jsonl` | `49FD153FA8C0647812DC5FE9B2306990DAD344F9F32B5DA8DAD8A2C6831455AE` |
| 当前 `data/editorial/patches.json` | `D12ACAF61DE97180FD5F20DA21E71BAD45176F95C025B7D6D05B23EE68312FBE` |

## 3. 刀数：接受删“个”，不把潜能写成已施展

### 3.1 对异议的裁断

采纳 producer 与 counter 的同刀链判断。1887:P21–23 从需内神之宝转入已经搜集并炼成的阴刀，P24–28 取出、种入、从手掌长出；1888:P1 以“此刀出现”接续，P4 再用“这把阴刀”，P7 收回同一右手。章界没有换物或添加魂材的作用。一个来源数字异常，不能通过想象两刀或中途加料消解。

我特别区分 P4–6 的条件范围：王林留意念、借魂铠后出刀惊天，以及二十九洲镇压之魂齐出，都是威力推演，不是此刻发生的战斗。但 P5 的宾语是“其内蕴含的二十九洲镇压之魂”，语法把魂的所含来源当作发动能力的既有依凭；它没有说将来再收集到二十九洲。若把条件连“刀内已经有什么”也一并虚化，就会无据添加材料增长的前提。因此后句可以校当前刀内来源洲数，同时不得被登记为二十九魂已经实战齐出。

替代读法不能只因抽象可想就与明文等重。删“九”成“二十个洲”虽通语法，却留下紧接后句的二十九洲，尚须另改后文或编造变化；“二十组九洲”既无本书单位定义，也不能解释同刀后句。1787:P9、P11 的九洲是天牛洲和其余八洲形成的具体地理集合，不是可重复计量为二十组的“九洲”单位。将“个”移到“九”之后虽也能表二十九个洲，却不是消除此处冲突所必需的更改；原文后句已经提供了“二十九洲”的直接形式。

绿袍老者的狂热是明文，但狂热不等于本段材料数字被表现为谎话或故意失言。叙述者接着确认刀的出现及威力，没有纠正或讽刺这项数字的信号。我不以“人物可能说谎”追加一个文本未写的叙事。后续阴刀全部命中没有提供竞争的刀材洲数；1892 以后出现的三影、九十七残影、三丈刀长等，也不占这个材料来源数值槽。

故在现有单底本内部证据下，**删“个”是唯一有直接照应支持且不需追加假设的最小修复**。这不是证明作者敲字过程，也不是多见证本异文裁判。校的是“二十九洲”的来源范围，保留“一丝魂”原貌；不额外换算成二十九具完整魂、改动九万多种材料，或规定每魂形态。

### 3.2 accepted 的精确整行

局部 key：`terminal-source-knife-count`。锚：`SU-001887-P0022`；不可变基线 L115220；`expected_occurrences_in_line=1`。只作 `二十个九洲→二十九洲`，不改 SU-001888-P0005／L115234。以下行首两全角空格属于文本，摘要按整行 UTF-8、不含行结束符计算。

旧整行：

```text
　　我族无数万年，不断地收集准备，至今已然找到了这天地间，九万多种至阴至柔的材料，更不希代价，以各种方式弄来了仙罡二十个九洲镇压之灵一丝魂，将其炼化在一起，炼成了一柄阴刀！
```

accepted 新整行（尚未实施）：

```text
　　我族无数万年，不断地收集准备，至今已然找到了这天地间，九万多种至阴至柔的材料，更不希代价，以各种方式弄来了仙罡二十九洲镇压之灵一丝魂，将其炼化在一起，炼成了一柄阴刀！
```

旧行／当前 critical SHA `355D5012AC626376A5470E3D552D43D5BD3DE4AB42ACA2D7A3F8067BB21D6061`；新行 SHA `1C4AA0B755832992B24F38D8D75982A77A558356BF78653CDBE52BDDBC8850D6`。照应 1888:P5 当前文本 SHA `3F74D924A1623BAAA33563DCC0A28D3CB21316F2BAEB2113508CC0E281B5F27B`。其他可疑措辞包括本行“不希”均不在此裁定的修改范围，不借校数润色。

## 4. 本源列举：接受雷改水，保留两轮融合的分界

### 4.1 对异议的裁断

采纳 producer 与 counter 对连续动作的判断，但接受依据不是外部五行表。1888:P10–31 已具体叙述水本源从不足到第四具真身形成；1891:P1、P4 给四具真身与九道本源的起点。P17 点出火、土、水三具，P18–19 各自有火焰、土芒、水汽；P20 首次碰撞失败，P21–22 元神血与土作媒介使水火相融；P23–26 再经数月尝试，从洪水、火海、沙土的气息图景到三个身体真正凝为一体。这不是只凭一处“三源”名单校另一处名单。

P27 的“这是”“这重新出现的真身”紧指上一段形成的一体。接受“雷”字便须解释水何时退出、雷何时替入，文本没有任何这样的动作。随后 P32–35 另以雷连接杀戮和禁制，其中 P34 明说雷身在“旁边”；P36–38 初法失败后才改以雷作主体；P43 记数月后成功。若说雷先参加前体、再自行分出或另复制一具，同样要补作者未叙的过渡。

1892:P17、P27–32 分别展开杀戮带来的危险及禁制稳定其规则，P42–44 才转向剩下生死、因果、真假；P50 明说“三三归一之二”。这进一步确认两轮参与者没有将雷重复投入而漏水，同时提醒下游不可把 P44 的未来计划写成九源已经全数归一。

替代读法均弱于单点更正：把前文各处水改雷会连改洪水画面、相克说明和独立雷身；补金木会违反当场只有三种；改成“火、土、水”虽表达相同组成，却无必要重排列举。“雷→水”在原位置一字恢复连续性即可。**本项唯一有据的最小修复成立，accepted。** 此判定不处理全部后期分身变化或其他句法问题。

### 4.2 accepted 的精确整行

局部 key：`terminal-source-element-list`。锚：`SU-001891-P0027`；不可变基线 L115435；`expected_occurrences_in_line=1`。只作指定槽 `蕴含了雷、火、土三大本源→蕴含了水、火、土三大本源`。

旧整行：

```text
　　这是三大本源真身的凝聚，这重新出现的真身，蕴含了雷、火、土三大本源，在这具新的本源真身，已然类似于独立一般，已经不称之为真身，更类似于一具天地五行分身！
```

accepted 新整行（尚未实施）：

```text
　　这是三大本源真身的凝聚，这重新出现的真身，蕴含了水、火、土三大本源，在这具新的本源真身，已然类似于独立一般，已经不称之为真身，更类似于一具天地五行分身！
```

旧行／当前 critical SHA `ECB935B9FFC8A5552BD6AD31F121F4451BF36AF99A73D38DD71386EDD4B9DAA2`；新行 SHA `E90CBA202F854EFF20326ECBED22FAEFA01E4579663F5F626227ABC4D22672DC`。除该一字外，语法、标点、称谓及其他行均原样保留。

## 5. 旧 M1 批准与本次新发现的边界

旧 M1-V12-09 的责任不改署：producer `/root/m1_prod_c`（RCP-20260810-1164），counter `/root/m1_review_c`（RCP-20260810-2164），adjudicator `/root/m1_adjud_c`（RCP-20260810-3164）。三个完整文件字节锁分别为：

- `data/alignment/batches/M1-V12-09.production.json`：`D1BE995156F15C59F5D4D533D8FB58D7F51D5D4ABAFF18FA024B09EA09747C4B`。
- 同批 `.counter-review.json`：`C8C851BACFDFFCFAB47F2C43725FF5A8DF1625CF2F640F66B65D35EA216BE7F1`。
- 同批 `.adjudication.json`：`CE3AC87701B47BF7BDB3B973EEFFCC47425B6B36FEB0AB1263306CF6F5A231BA`。

亲读的九条旧记录保留 approved 与原 subject，但其论证围绕首尾范围、引号计数、无段落移转及既有正字补丁，没有解释“二十个九洲／二十九洲”或三源名单冲突。旧“无新异常”不能挡住具体新证据；反之，发现这两处也不能推断旧批其余全部结论均已被否定。本次有限重开的是这两个争点，不是删除旧审链或给全批重署新作者。

已核旧新问题未混淆：1888:P7 的 PATCH-GLOBAL-0132／ISSUE-TYPO-0005 只把“不由的”改“不由得”；三个关键原锚 1887:P22、1888:P5、1891:P27 均与基线逐行相同、无 patch_ids。显示章号“1891”的 ISSUE-M1-FOR-F082 实属 SU-001882 的“走出中”，不是本次显示章号1900的 SU-001891。TYPO-CAND-0029 在 SU-001892-P0036 保留修辞性重复，也不处理本源列举。对正式 issues／issue-scopes／typo-candidates 的目标 ID、行号与字串检索没有发现本次两处专项登记；旧 M2 局部 key 应接入同一发现，不另造重复问题。

## 6. 核验结果及后继锁迁移责任

独立复算本次 **26/26 输入文件**的 bytes／SHA、**27/27 evidence** 在当前 paragraph manifest 的各字段、两份精确基线行、两处唯一片段命中及仅该替换产生的新整行，均匹配。九条旧 scope 记录 canonical、三条 zh-review 历史行、三条旧 receipt 均与当前锁定输入相符。新提案 payload、input manifest、两单项 proposal、旧 terminal source_issue 数组及生产阅读投影也复算一致；验证生产阅读投影的身份不等于将其 391 段计入我的实读。

后续受控实施任务应承担以下责任；本轮不执行：

1. 保留这两条局部 key 与原发现链，分配真实稳定 issue／patch ID，按精确基线 SHA、源行、完整旧值和唯一命中断言建立补丁。现有 `issue_id=null`、detected、review-context 是提案状态，不能直接当正式已修行导入。
2. 只通过标准修订层生成 critical，绝不编辑 `仙逆.txt`。比较生成结果与本裁定两个新整行摘要；若输入漂移或输出多出任何改动，停止晋升并另审，不扩大本裁定的授权。
3. 重算受影响 paragraph／scope、相邻引用与正式 M1 subject，并对新旧内容差异和旧判断可继承部分作明确映射。M1-V12-09 的两处源行改变和相关新问题台账不能由旧 approved 状态或旧收据自动覆盖；SU1888、SU1892 虽不拟改字，也承担照应依赖核验。
4. 当前合同锁定 patches、issues、issue-scopes、typo-candidates 的全局字节。新增记录会触及这些现有锁，必须按现合同处理失效，或在经审查的受控依赖迁移中保存旧 manifest／receipt、验证新旧映射。不得仅因“只有两字”删全局锁、忽略其他受影响批或以局部实读豁免全量 gate；也不虚称所有全局受影响范围都已在本次重读。
5. 对真正生成的新 critical 再更新 M2 下游：NOM-001376 的来源洲数及保留的能力条件、`terminal-tdwx` 的源文冲突提示、NOM-001310 相关本源发展说明，以及 terminal 的两条 source-question。旧 M2 提案仍锁旧中文，不能只换 hash 便当作新研究；未变语义可依原归属继承，涉及数量或不确定性实质变化的字段须显式新审链。没有实施与验证前，正式表中的旧未决标记不得被本文件悄然清空。

最终口径：两项精确校勘方案 **accepted 2/2**；正式实施 **0/2**；未分配稳定 issue／patch、未生成新 critical、未办理新 receipt／registry、未重算或开放 gate。本次仅新增此裁定，未修改旧 producer／counter／adjudication、中文、正式账或补丁。单一底本的来源限制继续如实保留，但本轮两处已有足够内部证据，不再以“尚无异本”为由把有唯一有据最小修法的异常强留未决。
