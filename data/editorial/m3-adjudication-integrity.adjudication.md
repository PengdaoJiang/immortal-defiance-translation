# M3 自动合成裁定完整性复核：adjudication

## 锁定输入与 disposition

- producer：`RCP-20260827-1500`，输出 SHA-256 `B4E875D6B31F9A1F154F8B452881EC5E033470D738A30D6EB28B95065460F1A2`
- counter-reviewer：`RCP-20260827-1501`，输出 SHA-256 `D30A0F0126ACB5A3EAA65D4AAEF2C6A91050DAC423C13A9507071C3C15AA1261`
- governed subject：`B568D8CEEC4358C4A02E1746A7C72DA32AF2A831D69A42F7BEF853F2A96BBC83`
- disposition：`rework-required`

我接受 counter 对 producer 核心结论的确认，并采纳 counter 的三项收窄：25-item recall 只是摘录截断造成的字面假阳性；42/39 override 分组只是人工复核优先级；NOM-000248 是新增高优先 owner challenge，而不是已经裁定的第六个错误。

## 裁定事实

现有 M3 的 hash、receipt edge、item coverage 和 subject 没有机械漂移，但这些事实不能证明文学反审发生过。1,526 个 counter recommendation 和 1,526 个 adjudication disposition 全部同向接受；361 个 producer 明写中晚复现仍待 owner revalidation，counter 却统一声称已经证明同一 owner；自动合成脚本又禁止非 accepted counter，并由 accepted counter 直接生成 accepted adjudication。这个过程把“文件接上了”误作“意义已经裁定”。

因此，当前 77 个 M3 batch adjudication 不再承担现行文学权威。它们的原字节、候选、来源边界、item subject、owner 提案和真实 item-specific rationale 保留为历史与重审输入；append-only receipt registry 不原地改写历史事实。新的 M3 PROJECT 接受链完成前，`english_naming_system_approved` 必须关闭。

下列五类错锚已经由 M2 明示义界、完整 critical paragraph 与 M3 backcheck 三方互证，必须优先修复：

1. NOM-000188「炼魂」把“炼魂宗”和“修炼／魂衍道”当作 technique recurrence；
2. NOM-000540 把可吞食、可消化的实体“道果”回灌给抽象修证成果 owner，须与 NOM-001494 分开复核；
3. NOM-001464 把地名“罗睺郡”子串当作凶兽 recurrence；
4. NOM-000059 把“所化／神通”跨词界误作 realm“化神”，且 TERM-0009 首见仍漂移在 SU-000046；
5. NOM-000877 把按摩语境的普通成语“欲仙欲死”当作具名毒物 recurrence。

土遁簇必须先回开 M2 概念／表层关系。`SU-000159-P0026` 在同一句以“土遁之术／土遁术”共指同一施术，`SU-000125-P0079` 又以“这土遁术”回指“伪土遁术”。正式重审必须同时处理 NOM-000227/TERM-0160、NOM-000233/TERM-0165、NOM-000231/TERM-0163「伪土遁术」和 NOM-000232/TERM-0164「五行遁术」，决定 canonical owner、variant、简称及上下位关系；不能由当前相同英文或既有 TERM 行反推概念分立。

NOM-000248「杀气」进入同一高优先队列：新 reviewer 必须区分修炼形成、可运使的力量 owner 与普通杀意／气势，不在本裁定中预判结果。

## 治理处置

1. 关闭 M2 中文名词 gate，先完成土遁簇的 producer → distinct counter-reviewer → adjudicator 修复链；其余已正确的 M2 分义不因 M3 错锚被无差别推倒。
2. 关闭 M3 gate；对 888 个 focus/depth/override/collision 并集做高强度复核，对其余 638 项做简洁但真实的逐项覆盖。新 adjudicator 必须能与 counter 作不同 disposition。
3. M3 未重新接受前，M4 pilot 与 style evidence 视作下游 stale；M5 保持关闭，不得以保住 M4 为理由倒逼旧定名继续 accepted。
4. 把一次性 Python 中的定名、理由、语法和 cross-family resolution 迁回可读数据／档案；完成取证后删除自动接受生成器和 staging 副本。代码只保留 identity、hash、anchor、coverage、linkage、staleness 与可重放性检查。
5. 25-item lexical recall 不作驳回证据；42/39 分组不作预设接受；任何字符串扫描和优先级标签都不得替代 owner／声音／连续英语判断。

本 disposition 不选择新的英文定名，也不把 integrity dossier 自身当作 M3 replacement。它正式撤回对自动合成 acceptance 的现行信赖，并授权按上述顺序重建 M2 owner 关系、M3 文学反审和下游证据链。
