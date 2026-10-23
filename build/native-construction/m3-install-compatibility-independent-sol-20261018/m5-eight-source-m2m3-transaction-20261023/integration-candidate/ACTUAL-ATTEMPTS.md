# 本次标准 M1 私有实算记录

未运行整库 QA、guard、M2/M3 assembler、run_build；以下为根明确授权的标准 M1 私有物化。

1. `m1-poststate-v2/`：正式552FD代码、真实P1 C70E拟registry及四after账本、显式三源引用。标准 assembler 在完整源前检报 `M1 source successor does not identify its exact real predecessor P/input`。原因是准确旧P已置 `stale`，代码历史查找只允许 completed/superseded；尚未生成新ledger，该目录留存的7A是为保标准notes fallback而置入的旧输出前态，不是成功结果。
2. `m1-poststate-v3/`：私有只补历史 stale；真实源前检通过，标准 assembler 拒 `M1-V01-04/SU-000047: producer status must be final before assembly`。SU48同形。真实P/C/A均签了原值 repaired，标准final集仅approved/unresolvable。没有修改签稿或把status改approved；该目录同样只保旧7A前态。
3. `m1-poststate-v4/`：同一私有整体增量再限于完整源/M1前检路径兼容 repaired，准确subject/原status不变，完整批次仍须真accepted链。标准 assembler 返回 valid/complete_for_translation=true，2093 scopes/182 batches，errors=[]。只此目录是可供P1引用的准确M1拟目标。

初次机械脚本在调用 assembler 前曾因把M1旧布局误当 input_manifest 对象而KeyError；随后改从实际 input_manifest_path 与已有 witness.canonical_input 对位，不改任何输入。空 `m1-poststate/` 不含安装目标。

临时文件只改物理目录到本私有树；五个输入读路径严格只读。无validator callback、结果布尔、真实身份、链或hash替换。正式七个直接受保护目标字节前后相同；整体保护另见冻结检查。
