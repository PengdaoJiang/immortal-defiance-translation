# 本次独立 C 实读范围

实际任务：`/root/integrate_optimized_mainline/review_v05_state_articles`。固定输入 `1d559a460421635bf8939136952bd6a92555b42b`。直接新 P为`/root/integrate_optimized_mainline/repair_v05_state_articles`，其写作基线511907f仅作出处保留；C没有重签P原件。

## 目标与场景

- 两个准确修改对象：SU-000428-P0001／T0001／segments[0].en；SU-000427-P0051／T0051／segments[50].en。均只在原介词后加the及空格。逐项支持见counter-review.md及input-locks.json的exact_new_after_dispositions。
- 完整双语场景：427P44–58共15段，428P1–17共17段，去重32段。其中新after2段，必要上下文30段。两个完整标题及相应源标题作为场景边界实读。
- 双语读完后，另轮以两个最终after代入原场景，按427P44–58接428P1–17读32段连续英语。不是把同一次双语显示重复计为英语轮。
- 未读427P1–43、428P18–57及其他章节中文。本C不主张整427、整428、428–435整片或整卷覆盖。
- unit notes均指向同一production-notes.md；32个segment均缺notes键，不把缺键改成null、空串或“无适用注”。完整notes144行已分两段显示并读毕，所有源注和旧载体条件保留；其范围外中文未新读。

## 准源与输入锁

通过Snapshot和scoped_source.read仅按427、428两个unit读取既准入源范围。外部索引539241 B / SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`。本次API物化115个源段、78093 B，包含两单位记录；只有上述32段展示并文学阅读。115不冒成覆盖量，source_line不是JSONL物理行。源basis与外部索引身份均核验，没有重建索引、全源扫描、cold或全库QA。

新P四件完整原文均已实际读：producer-reading.md、changes.json、input-locks.json、output-locks.json。根3878 B / SHA256 `0177254969bef3880f8187b46c586a1e3a85366123705d0f5a3ffebbfcb2f090`；changes6639 B / SHA256 `e5f4fc09892658ccaa13430648ac3aef98d56d6076ebbd80b723acf3a7439245`。固定C快照的两target文件、源锚和P原始before逐字一致，所有直接P输出核锁。没有把P声称的阅读作为C实际阅读。

## 名物与既有责任

PLACES的完整原item14、现C/A该项与作用范围已读。原P完整记录由descriptor指向的精确340d9c4 Git原件供应；不是仅复制reading缩略项或词头。原W producer1–30及use-review所列实际国家/星球/墓关系、原C index1–28与counter1–21/79–101、原A1–75/127–151及item195完整行均读。每个有界选择器和整体文件identity见input-locks；其他名物条目或历史用法未新审，不递归复活旧build目录，不作新外源研究。

原428–435两个P/C根完整读，全部直接输出身份核验；旧C完整报告读毕，旧P仅读准确列出的相关行，其他直接文件只核身份。旧五after不是本C的两个新after；新P的完整四件虽记录其旧链阅读，不能据此把旧八章覆盖算给我。

427前次安装说明及A根完整读，A正文仅读1–17与88–97的责任/427处置。原整片A对其准确对象继续有效；本次不是第二次整片裁定，只有P51新完整字段待独立A。旧原件不改，父是唯一正式出口。

## 交付限度

结论：支持两处新P完整after，必修0，新hold0；C未另写英文候选。只是反审建议，未形成最终A或安装。无helpers、无兄弟互联、无正式文本/台账/Git/Drive写入。本人完整回读三件自写正文后首次锁定，再完整读根；仅本counter目录有写入，M7不开始。
