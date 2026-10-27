# FN01 候选包与 DOS 输出独立机械核验

状态：对已有候选进行只读完整性及边界核验；未运行 writer/verify runner，未写正式表、正式代码或其他 job。候选仍是未接受的机械准备，不是 M3 文学制品或正式安装。

## 锁与核验范围

- `handoff.md`、`input-locks.json`、`output-locks.json` 的给定 SHA-256 均匹配。
- 输入锁列出的 133 个文件（140,569,337 bytes）逐一通过字节数与 SHA-256；输出锁列出的 115 个文件（165,881,184 bytes）逐一通过。依 writer 中的锁格式重算，candidate tree SHA-256 为 `A15018C90C2563A4969428686D638CAC597905CCCAE543B896555E3C225D291A`，与锁一致。仓库 `AGENTS.md` 也与输入锁记录同哈希。
- 锁定输入的关系重算未重放 FD 的 676 输入、549 外层、544 候选核验；复用原 FD 报告。没有运行 prep 或 verify 脚本。

## 成员、ID 与来源映射

- 18 个 package map 与 3,355 条成员载荷逐项相符：原 package、item ID、成员范围和当前 FB membership 均精确对应；各包 18 个成员文件按 item ID 排列，合计 3,355，无重复或遗漏。
- `dossier-id-map.tsv` 为 3,355 个按 item ID 排序的唯一连续 ID：DOS-008009 至 DOS-011363。`dossiers.tsv` 的旧 8,008 行与冻结 FB 基底逐字节前缀相同，最后一条旧 ID 为 DOS-008008；只追加 3,355 条 M3 unresolved 行。新行的 `dossier_path`、producer/review/adjudication receipt ID 均为空。
- 3,348 个当前非空 REND 链接逐项回到同 item、同英文形式的候选；7 个未链接 hold 保持无 REND、空主字段及原始多构式，不造新 rendering。
- 32 项 `membership-after-reservations.selected_english_main` 与当前主选表不同的对象，在候选中两份值均保持原样；`fb_current_main_selection_surface` 保存当前主选/hold/条件，membership 值留作原分组投影。没有把旧投影当成新选词。
- 27 个唯一 P 文件哈希对、21 个有效 A 文件哈希对均能由成员引用回锁定输入。24 个下层 after-consumer 文件（38,617,239 bytes）与 FB 源文件逐字节相同；45 个 preserved-owner-inputs 文件也逐字节保留。
- NOM-001107、NOM-001389、NOM-002309 均保留基础 package A 与当前局部 A 两层引用。NOM-003359–NOM-003395 的 37 个 membership 原始 `effective_package_A_id` 值均为字面 `adjudication`，候选原样保留，并以可验证 path+SHA 指向有效 A；M3 package ID 仍按原 package 映射生成，没有从该字面值推导。

## FJ 字段投影与实际用法载荷

- FJ 参考候选含 3,375 个 item；FN01 的 3,355 个活动成员都能一一映射。逐字段比较确认仅复制允许的中文字段及其相关 form：活动成员 550 个 forms 完整对应；另有 20 个 FJ item（状态均为 deprecated）和 1 个 form 位于该候选范围之外，未被导入。
- 这 20 个 item 与 1 个 form 的排除只是本候选的局部输入边界。该文件不是完整替代表或新的 M2 snapshot；owner/研究字段没有从 FJ 导入。
- FB 聚合实际用法源有 43,723 条记录：37,264 条带结构化 item 关联的源记录保留完整，映射成 39,019 个成员关联（含 1,392 条多成员关联、78 条跨包关联）；这些数是聚合记录/关联数，不是唯一用法数。
- 6,459 条没有 `item_id` 和 `associated_item_ids` 的记录，在 `unrouted-actual-use-records.jsonl` 中与输入逐条、逐序、完整载荷相符；route 计数为 EN01 1,112、EN02 5,072、EN03 45、EN04 230。没有从自由文本推断归属、没有把它们改写成新研究或分配给其他成员。

## 未完边界

所有新 DOS 行仍为 unresolved，真实 dossier 路径和三类 receipt ID 为空；候选 manifest 的 accepted M2 snapshot 与 Chinese-projection hash 均为 null。按当前入口，M1/M2 已正式通过；本项只记录旧候选自身尚未绑定的字段，不据此改写正式接受状态，也不替其补填当前接受哈希。

本核验不组合最终出口、不处理 6,459 条的对象解释、不裁定 FJ 未导入项的后续去向，也不将此局部候选当作正式 M3 接受。宿主应从 `thread.started` 维护真实 task_id/stdout；本报告不代签或编造身份。
