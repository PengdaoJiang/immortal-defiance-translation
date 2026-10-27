# v3 预留验证：独立中文初选记录

执行线程：01a0fd51-f8a9-7980-af03-83f2537a031b（取自环境变量 CODEX_THREAD_ID）
开始时间：2026-10-02 23:53:48 +08:00
记录生成时间：2026-10-03 00:10:17 +08:00（亚洲/上海，跨越午夜）

## 输入及身份

本次严格读取根 AGENTS.md、指定的 v3 准则、唯一方法修正说明及共同资料入口；完整读取四个提供原文包。查看 source_read.py 仅为了解其只读查询用法，原文查询使用的注册库哈希一并记录。未读取其他 TP 准则、旧卡、答案、报告、主案统合或正式名称表；未作英文生成或外部查询。现有中文文化考据未补做，也不宣称已完成。

当前执行环境没有向本次记录提供可独立核验的模型标识；不自报模型，按主任务要求留待主任务核对实际运行。线程身份是以上环境变量实值。

### 输入 SHA-256

- AGENTS.md：A0572B083678F1C6AAC4CD91DFA5AE564B344F63469783BD3688D1661ADB7737
- docs/research/translation-preparation/criteria-v3.md：631FF3020206B12E64B72322E4DEC09ED5858326FA5D98298C77C770D75DFD20
- docs/research/translation-preparation/v3-reserved-method-note.md：4527D4075E6F344415CF1D80111E96A5B7BA9861C65F181A4E986F8B8B68F318
- docs/research/translation-preparation/v3-normal-resource-entrypoints.md：BE78B1458E071E46F5EFC3FA7E6901D3FED836ED40E4AE9C616111C10B4AB8DB
- scripts/research/translation-preparation/source_read.py：FD3B69A07BE0A9B2921ADD89B84B8D378E6FF9248671C943111DCE3986E6CA88
- build/translation-preparation/paired-v3/source/E07-phase1.txt：514F74EEF61910E28A37674F04DCDCC929E2EBDDED44483F9E04BAF9E5BF012C
- build/translation-preparation/paired-v3/source/E07-phase2.txt：8104A514D2A0255AB5A1AA88966146641BE881CCD4CEB36D813FCBFC16F016D2
- build/translation-preparation/paired-v3/source/E08-phase1.txt：9A4C04B7C2E883885CC175867108F25B8E73C68C5A1AD858C372B26A66D308C8
- build/translation-preparation/paired-v3/source/E08-phase2.txt：AF1D26313A31C5D35598590AE34E20321907363441F1569D0015567C525626D1
- [historical staging]/data/book-registry-v1/registry.sqlite3：605F95BF81EF5FB531E8EA6DCC35F7A125821937FE625A132F780568A6075889

## 原文读取范围

四包均按完整文件读取；包读取不计入每窗额外原文调用预算。

| 包 | 原文单元与章节 | 完整读取量 | SHA-256 |
|---|---|---:|---|
| E07 phase1 | SU-001181；第1195章 | 59段，3334字 | 514F74EEF61910E28A37674F04DCDCC929E2EBDDED44483F9E04BAF9E5BF012C |
| E07 phase2 | SU-001182；第1196章 | 51段，3186字 | 8104A514D2A0255AB5A1AA88966146641BE881CCD4CEB36D813FCBFC16F016D2 |
| E08 phase1 | SU-001911；第1920章 | 56段，3130字 | 9A4C04B7C2E883885CC175867108F25B8E73C68C5A1AD858C372B26A66D308C8 |
| E08 phase2 | SU-001912；第1921章 | 57段，3171字 | AF1D26313A31C5D35598590AE34E20321907363441F1569D0015567C525626D1 |

E07 phase2 的预算内额外读取共2次。其一以 source_read.py 的“司马墨”词面查询读取完整显示的58条命中，覆盖分散于 SU-001146 至 SU-001420 的单元；重点锚点为 SU-001182-P0037—P0038、SU-001183-P0035、SU-001183-P0038。其二完整读取 --window 1183 1183：SU-001183，第1197章，46段、3089字；全文可见并已读，重点核对 P0001—P0038。没有调用准备、重测或审计模式。E07 phase1 与 E08 两窗未作额外原文调用。

## 初选判断

| 窗口 | 去向 | 中文判断 |
|---|---|---|
| E07 phase1／1181 | 零卡 | 七彩钉的伤害、逼出及次章收取过程可沿相邻正文直接跟读；没有形成需预先整理的额外选择。 |
| E07 phase2／1182 | 一张候选卡 | 记录玉简第一人称声口及身份揭示顺序。1182 未署明记述者；1183-P0035 明确称骸骨为司马墨。1183-P0038 中的“他”仍无身份依据，卡片要求不补名。 |
| E08 phase1／1911 | 零卡 | 正文直接区分神通数量与种类，并说明九十八次施展的是同一“天牛撞”；正常阅读足够。 |
| E08 phase2／1912 | 一张候选卡 | 记录对王林的无期限措辞与老祖回忆的十万年期限措辞，供两处招揽话语保持句式回环及差异。 |

候选卡提出的是准备价值假设，不是收益事实。已测收益均为无；没有消费对照，也没有测量查询负担、质量变化或返工。卡片正文长度分别为 E07 290 个字符（汉字 190 个）、E08 264 个字符（汉字 195 个），均低于450字符上限。两张卡都仍是候选。

## 未决证据与边界

SU-001183-P0038 明确保留了记述中“他”的身份疑问；本轮不继续扩展人物关系。当前材料不能证明“我不朽，你不朽”的承诺最终如何兑现。上述问题不被改写成准备收益。E07 骸骨身份在 SU-001183-P0035 已由原文确认，不再列为未知。

## 三稿冻结哈希

| 稿件 | SHA-256 |
|---|---|
| v3-E07-cards-draft.md | 02C70991EEA29B2BDD01BDF450371FAD9BE0B90251F5331DDC4D99447FD154EA |
| v3-E08-cards-draft.md | 9B236C899302821443FB208B765DDAE759C9B90E3E62668F963A0488A8C37718 |