# SU-001195-P0003：老者的单处英语返修 P

2026-10-07。本次真实 producer task_id：`01a11600-c1a2-7573-8069-b08c471507ae`，来源为本 job 宿主维护的 `stdout.jsonl` 首条 `thread.started.thread_id`；事件及首记录字节哈希见 `input-locks.json`。只承担本处新措辞的 P 责任，未签 C、A、accepted、正式 subject 或收据。工作止于 M3。

最终提案为 **an elderly man of the Devouring Moon Clan**。唯一变更是受修 P `use-coverage.tsv` 物理第15行（第14条数据），锚 `SU-001195-P0003`，字段 `actual_english_name_or_construction`：

| old | new |
| --- | --- |
| an elder of the Devouring Moon Clan | an elderly man of the Devouring Moon Clan |

本 job 的 `exact-delta.json` 是唯一精确 old/new；含原行、新行、原表哈希及直接源锚。本 job 的 `use-coverage.tsv` 是只替换该格所得的完整40行表，供反审核对；继承的39行不成为本次重新生产或批准的结论。受修 P 根目录没有改写。

## 源文和选择

本次直接回读锁定 B571 读本中 `SU-001195-P0001—P0008` 共8个连续完整段，见 `source-context.md` 与 `source-evidence.jsonl`。P3 的直接原文为：

> 在这绝密的禁地内，有九座巨大的雕像，这雕像，赫然就是九尊古神！每一尊古神之上，都盘膝坐着一个月噬族老者，他们双手掐诀奇异的印决，好似在强行吸收雕像内的古神之力。

P3 段哈希为 `90D1964C92E502421F70874E749C1F7028B1111BB796E85F70544556E5CD3FE5`；生成正文实际物理行为74374，输入段表的 `source_line` 原字段为74373，二者分列，不混充同一行号。

P1 说三人成为掌尊会长老；P2 规定有一定身份者可以进入禁地；P7 说九个老者因天资、修为获准尝试修行。这些话不能给 P3 的九人补出共同长老职衔。当前源位给的是一个年老男性及其族属。已有体系用名词 `elder` 表达明确的长老职位，旧格因此留下了实际的职位读法。本次只消除这处未获当地文本支持的读法，不断言九人一生从未任职。

我比较了 `an old man of the Devouring Moon Clan`、`an elderly man of the Devouring Moon Clan` 和 `an elderly male member of the Devouring Moon Clan`。C 的 old man 例子语义可行；本次选择 elderly man，是以形容词直接说明年貌，以 man 明示男性，保留平直的旁白语气，也与这里容易被当作职衔的名词 elder 分开。male member 同样能交代信息，但在这一外貌观察处多了分类式措辞，不选。elderly 不另推出具体年龄、衰弱或德望；of 保族属关系，未另造族员固称。Devouring Moon Clan 沿已有裁定，不重新设计族名。

新格仍是单数不定名词组，随“每一尊……一个”逐尊分配，不能写成九人同坐一尊或将本格改作全族量化。盘膝坐姿与掐诀动作仍由当地正文承载；“好似在强行吸收”保其观察限度，不能改成吸收成功的确证。P5—6 连读还明确保留方法缺陷及尚未完全成功。原行声源栏与条件栏已能承载这些边界，均逐字保留；这里没有整段英语试译。

## 锁定链与消费边界

已读仓库 `AGENTS.md`；现行入口按宿主提供的原文消费，未重读该页或历史。直接 A 是 `data/nomenclature/batches/attempts/M3-organizations-20261007-local-second/adjudication.md`，全文读。受修 P 为 `01a115cd-de0c-7452-a7ac-7ee26fbe544e`，handoff `018FCE85C20A84A0289116DA01F5C2B6397CA20E4E92724A16D8632FF2FFFAD6`；独立旧 C 为 `01a115e5-73f1-78a1-a863-8cfd7e819df7`，handoff `74A6C16B3D693B43E05C5C61BD4A5A3552C7332402C673FD46D6A92ED54CC101`。已全文读直接 P 的 producer.md、直接 C 的 counter-review.md 和 inherited-context.md，并定位 C-R1-U15 的 use-opinions 行、目标旧格及相关1195／职衔行。

旧 P 的17处差分继续以原 `exact-delta.json` 哈希 `E15766F4BFA91D10B567B91E1C577951B5FEC89D90A51C0D36030ABFA8619B7B` 消费，本次不改。13个锁定 P 产物内对旧实际短语的精确检索只命中 `use-coverage.tsv:15`，没有第二处活跃重复需要覆盖。旧 C/A 对错误实字的引述属于历史证据，原样保存。泛用 elders、1307明文长老、1309同一俘虏复指以及874白雪职衔均不受这处修复影响。

实际新读中文仅上述8段；本次没有重读211项、旧172／202段或13678锚，也未研究九人一生。此前各任务的阅读、判断与外源访问保原身份和范围，机械哈希核对不转成本次文学通读。

B571 全锁：`B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`；D82B 全锁：`D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA`；F0CA 全锁：`F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C`。根读本、快照及指定锁定副本核同；F0CA 仅核其在 D82B 和 P/C 交接中的绑定，未重算全项目 projection，未消费未安装修订。

没有新外访或外源正结论。EN-CLAN、EN-COUNCIL-ELDER 等既有构件记录的原 URL、2026-10-07 实际访问日期、词典层级、阅读范围及原任务责任，沿锁定 C `inherited-context.md` 所指的旧 P 记录继承；本次只读记录，不把继承日期写作自己的访问，也不让构件资料证明九人的职位或为整个虚构名称背书。elderly man 是此次普通英语措辞判断，无需强造外源。未访问既有英文小说或平台目录。

有限只读 QA 由 `python verify_local.py --check-only` 重现：核真实身份事件、指定输入锁、单格精确替换、其余39行与目标其他字段字节不变、旧17差分文件哈希、直接8段及源锚、受保护职衔行和冻结产物锁。它不改输入，也不运行全项目验收或替代标准流水线。结果见 `mechanical-qa.json`。

以本 job `handoff-locks.json` 所列字节冻结。此 P 完成后交不同真实任务独立双语 C，再交适格且互异的真实 A 明确裁定；原 C 例及原 A 派单均没有预接受本次新字节。冻结即停。
