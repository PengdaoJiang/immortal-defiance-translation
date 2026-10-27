# 3355 活动命名对象：文化转用纠偏机械读稿入口

准备者 `/root/m3_final_delivery_verification_sol`，GPT‑6.1 Sol／xhigh。本产物没有作文化初筛、文学筛除、改名或新接受。主任务统一传递的“本轮统一纠偏”优先于旧取舍中不再适用的排除原则；三涅的 Nirvana 构词方向及计都／罗睺的文化对应方向已由用户给出，具体词形仍待真实独立文学链。

## P 可以怎样立即使用

先看 `safe-package-entry.md` 和 `package-map.json`，取本包准确当前 P/C/A；五个 promotion 包不能退回旧 P。需要逐项浏览时打开 `reading-views/{包名}.md`：它覆盖全部3355项，逐字呈现273个非空当前 N2 结构、3355个当前 N3 结构，以及2170条 ENPR／6308条 REND 的完整字段，不截断排除理由，不夹41836条源键数组或整套 history 包装。

`reading-view-index.json/items` 给出每项准确文件与起止行。可用普通 PowerShell 只读命令取一个完整项窗口，例如：

```powershell
$readIndex = Get-Content -Raw build/native-construction/m4-final-technical-verification-20261018/cultural-transfer-correction/reading-view-index.json | ConvertFrom-Json
$itemWindow = $readIndex.items | Where-Object item_id -eq 'NOM-000031'
Get-Content -LiteralPath $itemWindow.view_path | Select-Object -Skip ($itemWindow.start_line_1_based - 1) -First ($itemWindow.end_line_1_based - $itemWindow.start_line_1_based + 1)
```

视图**不是有效文学理由的摘要替代品**。每项同时给出当前 P 精确 JSON pointer、完整继承链、原选择源位置、可用的同 hash 归档别名及当前项后继位置。旧 rejected／shortlisted 行保留原状态，不自动代表当前终裁；必须沿当前 P/C/A 核其实际继承、覆盖和完整原 P/A 段落。N2 字段 null 或正式 ENPR 无行不能被读成“无文化对应／已穷尽排除”。读原件须至完整段落／下一同级标题，不只停于命中行。

## 实际用法与共享条件

`item-locations.jsonl` 每项一行，列正式 item、owner、当前 approved REND／英文主形、54行当前链的精确引用、全部候选／对应原行、N4 和完整 actual_uses 对象；只在需要用法时提取目标项，不打印整份约39MB文件。

133份被当前项显式引用的用法／条件资产已核原字节及已声明 hash；路径、hash、行数见 `use-assets.jsonl`。41836个声明源键引用均已落到准确 JSONL 行或 JSON pointer。typed path 对象、JSON source-key 数组和组织共享组件的原 source tuple 也保留，未按英文字符串猜配。此数量包含跨项／跨版本共享引用，**不是41836处独立原文用法**，也不是全书文学用法再审。

空 direct-key 数组不是无用法。shared、完整包级条件、原 P/A 的声源／披露／例外和明确后继均须接入实际阅读；dependency 不是 owner 或直接称名。`cross-package-interfaces.json` 保留3组跨包同 owner、5条正式身份关系、8个显式 dependency 出现位置及376个原结构化 family_id 载体位置；关系和族标签不自动表示同义、同一命名许可或已穷尽词族。

## 并行初读建议，不是新派工或最终词族切分

`reading-partitions.json` 提议四块完整初读：0079／SPECIES／ARTIFACTS／ABILITIES共687；CULTURE／TECHNIQUES／ALLUSIONS／OTHER共954；0080／PERSONS／TITLES／ORGANIZATIONS／WANGLIN共1085；PLACES／FORMATIONS／MATERIALS／MEASURES／0078共629。全部3355项恰好覆盖。

将 WANGLIN 与姓名／称号组同读，避免切开 ENT-0014 等已结构化接口；3组跨包同 owner 和5条正式身份关系均未被分开。已定位9个 N2 family_id 仍在同一0079阅读块内。更广的文学词族不能凭表结构或英文字面自动恢复：若初读发现跨块共根，由主任务合并／安排共同核读后再定名，不能让四块各自批准互不相接的词，不要求助手互发消息。无关键词命中、低频或某 kind 不豁免任何项。

## 实际已做与未做

机械检查覆盖3355个活动项、18个当前 P 的精确 item 集／selected REND、54个当前 P/C/A 输出 hash、8478条 N2/N3 表行在3355个读稿窗口中的完整原字段、133份当前用法资产与声明键位置。61项安全输入及201项完整定位输入另锁；没有阅读安装结果巨件，也没有重新遍历原文做 TP/N0。

完整旧文学档案索引仅作为精确版本别名定位使用；未重新实读索引中的7353份原件、未核完每段旧文学理由。阅读视图和 JSON 是从正式 TSV／锁定 P 的纯机械副本／定位，源文件未改。完整文学依据和实际用法仍由真正 P/C/A 负责。

`migration-notes.md` 已另安全冻结最小 M3/M4 后继接口建议（调查的是主任务 before 代码）；新施工补丁尚未独立核验，不在本次机械准备中提前批准。AGENTS、命名政策、研究指南、guide／taste、试译及三控制的必要衔接有明确位置；没有新增迁移框架、正式表、门禁、收据或脚本平台。M1/M2及 TP5 原始对照均保持原字节。
