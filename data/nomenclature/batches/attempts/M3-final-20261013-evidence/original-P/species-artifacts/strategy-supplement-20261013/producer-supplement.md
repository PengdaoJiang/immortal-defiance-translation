# Species / abilities / artifacts / 0079：策略及限定接口补充

2026-10-13。实际生产者 `/root/m3_p_species_artifacts`。本件是同一 P 的冻结局部补充，既不签尚未看到的最终共同稿，也不声明本轮新选择已通过独立 C/A。此前 68 输入、9 输出及原输出锁完全不改；原 687 成员责任范围不变，本轮策略缺项严格为 548 项。

## 准确输入与消费

输入是冻结 `strategy-gap-ledger.tsv` 的 species-artifacts 548 行（F8F2DCE5D680020262DBC2F2C8410ED5142D72F49561091CD95B87A40966F323），与 FS 候选输出锁 A51D3C849C3670B37E3AB725FCA1532E5BE13B086E76AB5B9D0E74FCB2182911 配对。每项已有唯一 selected REND、当前 strategy 为空。检索当前 NAME 及 270 提案 overlay 的这些准确 item 键，两个匹配数均为 0；没有同值 NAME 策略可直接复用，也没有 NAME、M2 中文字段或 notes 差分。

`strategy-delta.jsonl` 逐条给 item、原 REND、中文头词、FS 英文 before、本次实际采用英文、strategy before/after、原 P/C 及有效 A 定位/哈希、词族理由和必要例外。548 个标签是本 P 逐项文学分类，代码只保存明确的选择，不从拉丁字符、大小写或英文长度猜策略，也没有默认 fallback。未变英文与其原用法、声源、条件、歧义继承有效锁链；不因 typed 栏空而声称原文学研究缺失。

`english-field-delta.jsonl` 是 7 项、28 个准确现值字段操作；其中六项是本轮新 P 主名判断，3125 是本任务上一份冻结 P 的继承，并非七项均已裁定。只作用于准确 item/REND/TERM/ENT 的当前载体，不改历史 P/C/A。候选中由这四类字段生成的当前投影应在唯一出口同步重建，历史 source_records 仍保原字节与来源。

`local-construction-delta.jsonl` 明确新增 1655、2980、2982、822 四个当前缺失的条件形式记录，另给八个选择表条件栏差分。每条有表路径、唯一 item 键、before=null 或空栏及完整 after；不得把 before 缺失误当“形式未有文学判断”。822 内层用唯一 FORM-000359 + SU-000914#heading 键，标题大小写列在同一形式中，不另分 ID。表字段和条件载体均只在 C/A 后正式落入。

## 548 个策略决定

| 策略 | 数量 | 本次设计含义 |
|---|---:|---|
| semantic-calque | 261 | 按中文名面、意象、动作或平行关系造英语对应；语序可以调整。 |
| descriptive-compound | 176 | 把器形、属性、用途、所属或当地动作表达为透明描述，不额外专名化。 |
| hybrid | 84 | 已定音写／借词／人地专根与翻译外层组合；包括适用 Dao、qi、yin/yang、yao 等。 |
| literary-neologism | 11 | 英语合词、意象重构或刻意节奏是该主选的主要文学设计。 |
| established-term | 9 | 采用既有普通／专业英语词义，并非声称整件虚构实体有传统外证。 |
| pinyin | 7 | 全名继承既裁音写路线，不拆字另添意译。 |

六套共享理由在 `strategy-design-families.json`；每条准确归属在差分内。这是选择主策略，不是否认一名还可有描述或语义对应的性质。例如已有词根与音写根结合归 hybrid，整名皆以音写保留才归 pinyin；器属描写可为介词短语，不硬要求英语正字法上的单一复合词。

9 个 established-term 是 14、25、36、203、360、1158、2152、2586、2842；逐项限度已入载荷，特别是 supernatural power(s) 的括号只记单复数，immortal 不许不死保证，karmic fire 不将小说整套效果冒作佛教固定机制。11 个文学造名为 125、641、673、1102、1129、1781、1785、1983、2882、2892、3058，均附个别理由：Core-Forged Treasure 指结丹者制宝而非金丹作材，Blue-Tress Wine 的 tress 不变蓝丝织物，长夸号的滑稽节奏不强压成术语。7 个整名音写为 736、1792、1894、1975、2132、2314、3300，保原连写、大小写及称指边界。

register 和五种 review prose 栏非本轮必填，不复制模板充数。英文主名中的合法单复数记法、标点、长并列名及当地派生式不因单字段而强拆或重选；主名与条件形式的关系依准确既有载荷保留。2131、3310 检索读音、2021/2578/3004 较新主选、七条旧说明处置及 21 ENPR 等均继承原冻结准备，不因本轮策略补齐退回旧 hold。

## 已定位的局部接口，不作全局替换

六项本轮新主名为：

- 1655：Ancient Demon Star-Shattering；
- 1880：Four Spirits of the Five Elements；
- 2475：the Giant Demon Clan's innate power；
- 2539：a roar of an Ancient Demon；
- 2980：Reversal of the Five Elements，喝令 Reverse the Five Elements!；
- 2982：Dragon Sovereign's Five-Element Crown，当地短称 Five-Element Crown。

`interface-decisions.json` 分别保存旧有效本包 P/C/A、最终共享根链、当地原文、取舍及保留条件。Ancient Demon 的两项确与塔珈同指，Giant Demon Clan 的一项确为既裁该族血液入阵的天赋来源；不能借此替换全书 Devil。五行三项确属文化 BZ→CU→DD→A 所裁同一五属性根，Five Phases 的专业对译并非错误，更不能说 phases 必为前后阶段。本 P 采用 Five Elements／Five-Element 作这些已定位名面的共享根协调；不添化学、克制循环、第五当场灵或额外冠数。

3125 保留上一轮 P 的 the Green Demon's roar，仍是听者旧闻比较当场天牛吼声，不提前加 Scorpion，不把 Roar 强立为正式术号。

822：当前 FS 主选是 **refined corpse**，不是 golden corpse；REND-001901 的现有 semantic-calque 和主名原样保留。AY artifact-naming:377、BR forms-review:57（167D80F90772C809BD899BAC4F72F4D1DC2ECE3C50DC6A076F60A2763AF9C0EA）、BR 第十六组及完整器物 A 第14条合成该形式有效旧链。本轮新 P 将 FORM-000359 的 Five-Phase golden corpse 局部改为 **Five-Element golden corpse**，该章题大小写为 **Five-Element Golden Corpse**。SU914P39–44 连续落实最后金色龙袍炼尸、五符、五行之力及王林惊呼；不是所有炼尸的改名，也不是全体金尸必具五行。保 FORM360 silver corpse、FORM361 golden corpse，金银不证金属含量、不并另一仙卫路线；想到红蝶不并人物。此项虽在原 687 范围内，但不在 548 空策略项内，故只新增准确条件载体而不加第 549 条。

3193 元兽继续 **essence beast**：SU1155P40–44 的化雾放养、十二阶与体内元晶资源关系不是技术“本源”，不改 Origin，更不恢复精华凝兽形。1299 **Dual-Phase Armor** 是既裁木土两相专称，不因五行共享根波及；720 source implement 的“源器”、3252 Vermilion Bird source spirit 的“源灵”也不由单字源机械改 Origin。真正本源名称当前已有 Origin 的各项继续原词，不重开一般规则。

## 实际阅读与检查限度

本轮已读全部 548 项的准确中文／英文 compact projection 并逐项指定策略；不是重新审读 687 项全书用例。新接口完整读取适用 P/C 段落与有效 A：文化完整 A、other 局部完整 A、能力完整 A、器物完整 A；族类完整 A 继承原冻结实读，本轮核其适用 P/C 行。旧名未变部分沿原有效裁定，并非将每一旧选重新写成新 P 研究。

新核原文共 69 个不同 critical 段落及 SU914 标题：261P50–56、404P47–55、914P36–45、923P36–45、926P32–45、1050P37–44、1104P1–6、1155P40–44。具体文件实读／继承区别列在 45 输入锁的 read_scope。无新外部访问；既有专业来源访问日期、版本、页面接触和小说适用限制照有效链，不改署本 P 已访问。无平台目录或既有英译版使用。

局部自检：548 唯一 item、548 唯一 REND，策略全为许可枚举且 before 与冻结 FS 一致；7 主名 28 操作的 before 均准确；4 条条件载体确无现记录，8 个选择表条件栏 before 为空；NAME/overlay 本范围均 0；45 输入锁一致；原九件输出未变。机械自检不替代独立双语 C/A。没有正式表、M2 中文 FORM、收据、接受状态或原准备锁的写入。至此可安全交给唯一组合出口；最终准确共同稿须再由同一真实 P 确认后进入独立 C/A。

