# 单格返修交接

P：`01a11600-c1a2-7573-8069-b08c471507ae`，取本 job 首条 `thread.started`；M3 单处英语生产完成，待不同真实 C 与适格真实 A，不是 accepted。

唯一修改：受修 `m3-organizations-local-producer-20261007-bu/job-01/use-coverage.tsv` 物理第15行，`SU-001195-P0003` 的 `actual_english_name_or_construction`：

`an elder of the Devouring Moon Clan` → **`an elderly man of the Devouring Moon Clan`**。

先读 `producer.md` 的选择及限制，再读 `exact-delta.json` 的唯一 old/new 和本 job `use-coverage.tsv` 实际新格。后者是保留所有原字节、只改这一格的40行衍生表；其余39行与旧17差分不重签。无第二处活跃重复需要修改，历史 C/A 引述保留。

直接源证为 `source-context.md`／`source-evidence.jsonl` 中1195P1—P8八个连续完整段。老者明确呈为年老男性与该族成员；每尊一人、盘膝及“好似强行吸收”限度保留。P1会中三长老和P7修行许可均未借给九人补职衔，不作九人一生无职结论。

输入、真实身份与完整B571／D82B／F0CA锁见 `input-locks.json`；F0CA沿D82B绑定，未重算全项目。有限QA见 `mechanical-qa.json`，复核命令 `python verify_local.py --check-only` 全程只读。`--prepare` 只用于冻结前生成本job衍生材料，`--freeze` 锁定已有稿件；冻结后写入会拒绝。

受修P handoff：`018FCE85C20A84A0289116DA01F5C2B6397CA20E4E92724A16D8632FF2FFFAD6`。旧C handoff：`74A6C16B3D693B43E05C5C61BD4A5A3552C7332402C673FD46D6A92ED54CC101`。直接A为 `M3-organizations-20261007-local-second/adjudication.md`，完整路径与文件哈希在输入锁中。

原访问、阅读、17差分及39其余用法均按旧锁继承，不冒签本次新做。没有新外访、源字／FORM／正式表／收据写入，也没有整段试译。全部产物仅在本job；最终字节见 `handoff-locks.json`，其外层SHA256由冻结命令输出。冻结即停。
