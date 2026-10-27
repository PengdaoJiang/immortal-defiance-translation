# M3 18 组 dossier 与 DOS 预备交接

状态：仅当前 job 的机械候选；未接受、未正式写入。输入为锁定 FB 组合、FD 独立核验报告（复用）和 FJ 中文字段参考。

## 已准备

- 18 个自然分组、3355 个成员。package ID 严格按 M3-N2N4-20261011- 加原 package 大写形式生成；逐组映射见 candidate-root/package-id-map.tsv。
- 冻结 FB 的 DOS 最大值为 DOS-008008；新 ID 按 item ID 字典序唯一连续分配为 DOS-008009 至 DOS-011363，逐项映射见 candidate-root/dossier-id-map.tsv。
- candidate-root/nomenclature/dossiers.tsv 保留原 8008 行（其中 1526 条旧 M3 行均为 superseded），追加 3355 条标准表头 M3 成员行。新行状态 unresolved；dossier_path 及 P/C/A 收据 ID 全空。没有创建文学空模板。
- 每组 members.jsonl 含 FJ 中文字段/相关中文形式、FB 当前主选表原值、选中 REND 的完整行（3348 条有链接；7 条保留原始多构式/hold 且无 REND）、基础与局部 A 路径/哈希、P 定位/哈希、既有 owner 值、M2 历史 dossier 指针和聚合实际用法完整载荷。
- FJ 候选中 3355 项均匹配 FB 成员；其中 550 条中文形式用于这些成员。另有 20 个 FJ item 和 1 条 form 未导入。FJ 未作为正式 M2 snapshot，未填未来 M2 hash 或新治理指针。
- 24 条英语字段 hold、4 条未定 owner 类别、FGS 与其余 owner preparation 源稿均按原字节保存在 candidate-root/preserved-owner-inputs/；没有分配 owner、修改英语字段或应用草案。
- candidate-root/packages 下复存 FB 六组 after-consumer 树的 24 个文件（38617239 bytes），逐文件保留原值并列哈希。FD 独立核验按指定 hash 复用，未重做全树检查。

## 实际用法载荷边界

- FB actual-use-payloads.jsonl 的 43723 条是聚合源记录数，不是唯一用法数。含结构化 item 关联的 37264 条完整载荷按 item_id / associated_item_ids 放入对应成员；跨包关联按各成员复制。
- 另有 6459 条没有 item_id 和 associated_item_ids，完整保存在 candidate-root/unrouted-actual-use-records.jsonl。没有从自由文本推断成员归属。各 route 计数：{"EN01": 1112, "EN02": 5072, "EN03": 45, "EN04": 230}。

## 来源差异与保留规则

- FB membership-after-reservations 的原始 selected_english_main 与当前 english-main-selections.tsv 有 32 项不同。输出保留两份实值：当前主选表提供当前选择/hold/条件式；成员表保留分组及原投影，不作为新选词。
- 27 个唯一 P 文件哈希和 21 个唯一有效 A 文件哈希按定位核对。NOM-001107、NOM-001389、NOM-002309 同时保留基础 package A 与当前局部 A；两层引用不合并。
- NOM-003359–NOM-003395 的 FB membership 原始 effective_package_A_id 值照录（字段字面值 adjudication）；有效 A 使用可验证 path+SHA，逐项 P 定位来自当前 selection 表。原始字段不用于 package ID。旧 A 不代替当前新 package 的 P/C/A 链。

## 根后续待绑定

- 正式接受的当前 M2 successor snapshot、Chinese projection 与真实治理链；本候选两个 M2 hash 位均为 null。
- 每个 package 的真实 producer 锁稿及路径、完整独立 counter-review、明确 adjudication；之后填写真实 receipt IDs 和 dossier_path。旧 A 不代签当前组合包。
- 对未关联的 6,459 条聚合记录，由根按完整载荷决定其对象/实际用法去向；本交付不声称已映射。

## 复现与锁

- 在仓库根执行：python -B build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-01/build/prepare_candidate.py
- 只读核对本 job 输出锁：python -B build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-01/build/prepare_candidate.py --verify
- 输入清单：build/cli-construction/m3-parallel-existing-payload-continuation-20261011-fn/job-01/build/input-locks.json（133 个直接输入/定位文件）；输出锁在同目录。输出锁不将自身纳入哈希。

这些产物是可复现机械准备，不是文学 P/C/A、正式接受或安装许可。
