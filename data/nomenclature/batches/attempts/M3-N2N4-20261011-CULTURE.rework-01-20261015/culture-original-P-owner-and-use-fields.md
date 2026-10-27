# CULTURE：真 A 后的局部返修，安全停机稿

实际 P：`/root/m3_p_culture_techniques`。2026-10-13。本稿只保存停机前已经形成的判断，不是完整 CULTURE 返修交付，不是标准 producer.json，不签未来 subject 或接受。

输入为 `data/nomenclature/batches/attempts/M3-N2N4-20261011-CULTURE.final-20261013.producer.json`，SHA256 `123F900C4AFB6DCA6D6B8DCD6C7C907D00C590BD8C64A37463A3452A6B2EB84C`；真 A 为同名 `-adjudication/` 内的 adjudication.md、reading-scope.md、findings-dispositions.json。A 身份 `01a13477-c493-79e3-831f-ff05471fbc8c`；adjudication.md SHA256 `BD21999545B5AA44A73FC67EBCF32D281894E4568C830FE332AB771E42C20799`。以上 A 正文、读域与精确处分已全文读。A 采用的未变部分按该完整 A 及原 P/C/A 身份、访问层级和条件继承，不重写为本次新选择。

## 已形成的 owner 字段返修

以下均为原 P 的 `item_records/<index>/exact_current_projection/promotion/owner_rows/0/en_forbidden`。仅改当前有效字段，不更改历史 rejected REND 或旧 P/C/A。

| item / index / owner | before | after |
|---|---|---|
| NOM-000015 / 4 / TERM-0020 | `one's Way; Dao` | `one's Way` |
| NOM-000020 / 5 / TERM-0024 | `cultivation of the heart; Xiu Xin` | `Xiu Xin` |
| NOM-000093 / 9 / TERM-0067 | `Rebirth; the cycle of rebirth; Lun Hui` | `Rebirth; Lun Hui` |
| NOM-000333 / 30 / TERM-0217 | `the Buddha; Fu` | `Fu` |
| NOM-000410 / 44 / TERM-0253 | `Reincarnation; rebirth; Zhuan Shi` | `rebirth; Zhuan Shi` |
| NOM-000428 / 48 / TERM-0264 | `Transformative Opportunity; good fortune; Zao Hua` | `Transformative Opportunity; Zao Hua` |
| NOM-000511 / 59 / TERM-0313 | `sacrificial rites; Ji Si` | `Ji Si` |
| NOM-000590 / 71 / TERM-0363 | `Dao-intent; Dao Nian` | `Dao Nian` |
| NOM-000595 / 74 / TERM-0368 | `original qi; Yuan Qi` | `Yuan Qi` |
| NOM-000309 / 28 / TERM-0206 | `the cosmos; Qian Kun` | `Qian Kun` |
| NOM-000465 / 53 / TERM-0280 | `Heaven's mandate; Tian Ming` | `Tian Ming` |

前九项落实 A C01，撤的是与主选或有效构式冲突的当前禁项，不是大小写全局豁免。333 的 `the Buddha` 在既裁 198P106 构式中合法，不能被无范围禁项阻断；其主名仍 Buddha。另依 A C07，`/item_records/30/exact_current_projection/promotion/owner_rows/0/pinyin` 的 `fu` → `fo`，只改本 M3 TERM 无调拼音，不改 M2/NAME。

309、465 落实 A08。其 owner `notes` 当前均为空，精确 after 分别为：

- TERM-0206：`heaven and earth remains the main rendering. Do not use the cosmos as a universal replacement head; cosmos / a world within remains permitted in the accepted context-specific constructions, including the cosmos has no soul of its own. Preserve the local distinction between a collective cosmos and an enclosed world.`
- TERM-0280：`Heaven-ordained fate remains the main rendering. Do not generalize Heaven's mandate into a political mandate or use it as the universal head; retain the accepted age-allusion construction the age of knowing Heaven's mandate at SU-000836 and SU-001738.`

依据为完整有效 BL producer 第335、341行（309）及第243行（465）、DD 对应项与本次 A08，均已直达阅读。309 的主头与标题 Heaven and Earth、465 的主头及已正确用法不改。NOM-000485 的数量不明 `incense offerings` 禁用独立保留，不能因本组删禁项而类推删除；1442 的未知数量不得译成十万份 offerings。

## 已形成的 NOM-000420 继承修复

落实 A C02 和有效 `P-CU-producer.md:38`、DD item420。CU 已撤 BL 旧根，当前遗漏不能继续由旧索引摘要决定。主名 `the opening of Heaven's Way` → `the opening of the Heavenly Dao`，标题 `Heaven's Way Opens` → `The Heavenly Dao Opens`，必要当地解释 `when Heaven's Way opens and the immortal gates become accessible` → `when the Heavenly Dao opens and the immortal gates become accessible`。

原 P item_records/46 中下列四个准确字段均作主名的上述 before→after：

- `/exact_current_projection/selection/english_main`
- `/n4_system_review/canonical_rendering`
- `/exact_current_projection/promotion/owner_rows/0/en_preferred`（TERM-0259）
- `/exact_current_projection/rendering_candidates/2/english_form`（REND-004620）

同版 v12 installation-root 内 CULTURE `actual-use-current.jsonl` 的第54与260条已经实读，分别以 source_key `5014037F85D6ACA9895858C7C6D07D344AC8778772AA00EDD46A1B4752E64BAC`、`F9FE172C763CAFE435B0C3BF0E4056C058A916CB4B5D68C9F930659F4A23D0A0` 定位。两条 `/current_projection/selected_english_main` 与 `/current_projection/associated_english_mains/0` 作相同主名修复；第260条另按 A 明列处分修复 `/current_projection/payload/english_main_after_exact_A_operations` 和 `/current_projection/payload/selected_english_before_local_A_operations`。此处按当前载体的明确 A 指针处理，不推广为修改所有 before 字段的规则。

旧 `selection.raw_selected_expression`、`effective_inherited_literary_chain.selected_english_main`、BL choice_text、P_source_row、原索引 line_text 和 raw 全部留作历史；后继当前主头及 CU 构式优先。不能把旧引文内部的 Heaven's Way 当待全局替换池。标题和当地解释须在可消费的当前构式载体明确保留，而不是只改外层主头。本稿尚未编定它们在后继标准稿中的最终载体位置；唯一出口不得自行丢弃这两种构式。

保253老头不知鼎数、254问日期、273/277估期与278实开各自声源和进度。四门说明只在当地需要时使用，不每次增注，不译成悟道或天道苏醒。REND-004620 的既有 `semantic-calque` 在本稿不改；这项返修是接回既裁事件称名及构式，不按 Dao 字母外观机械重分策略。

## 尚未完成的 CULTURE 返修边界

HAU 五消费者及共享书目已在同目录 `hau-nine-consumers.md` 成稿；本稿不另写一套相冲突处分。

ENPR-000287（221/SEP）、ENPR-000454（369/SEP 与实际 IEP 比较）、ENPR-001218（1073/Toh19）及 ENPR-000158（112/失效 Toh263 比较）的 A 处分与直接有效依据已读，但其精确后继字段尚未完整成稿，不得将本文件视为这四行已交付。当前明确边界是：221 不能继续把旧 primordial spirit 记录作 SEP 已核逐词正证，original spirit 与 Golden Elixir 保留；369 的 flood-like qi 比较不认证 vast righteous qi 字面，更不认证小说主选 vast upright qi 为现成译例。Toh19 是 CU 2026-10-07 实读 ap1.22/p17（零基16）行340–350及 note54/p26（零基25）行646–647的后继，DD 2026-10-11仍只有壳页；旧 Toh263 题名/URL失配留失败历史，不能把其2026-08-26访问改署为Toh19访问。112不得因彼岸来源后继得到 Yellow Springs 的逐词认证。来源标准编号与准确标准展开留唯一出口，不在本稿分配。

因人类明确要求自然停机，此处结束；尚未读取或确认任何依本返修新生成的标准 P 字节，也未完成 CULTURE 整份返修。
