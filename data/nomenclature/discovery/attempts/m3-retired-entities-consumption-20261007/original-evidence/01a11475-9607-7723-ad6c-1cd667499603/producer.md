# 六项退役实体消费返修：producer

状态：有界返修候选，待真实独立 C 审修后载荷及适格 A 裁定；本 job 未写正式表、receipt、subject 或安装。真实 producer task ID：`01a11475-9607-7723-ad6c-1cd667499603`，仅取自本 job 宿主 `stdout.jsonl` 首条 `thread.started.thread_id`。

## 输入边界与继承

完整阅读并核对 A：`data/nomenclature/discovery/m3-retired-entities-20261007.adjudication.md`，SHA-256 `F0BE58BF69AA278FA3E5FBAAC7C82CD9E9C21CC4084428E3DE541313C8F901C8`。其裁定为 `rework-required`：继承六项去向、五行实体候选的文学判断和五条保史界限；只返修历史首锚消费及三条 ENPR 生命周期。未扩展其它退役 owner，不重做身份／英语研究。

已核实际受审 P `build/cli-construction/m3-retired-owner-closure-20261007-t/job-01` 和独立 C `build/cli-construction/m3-retired-entities-closure-counter-20261007-u/job-01`。P 原候选 `candidate-entities.tsv` 字节锁与本稿相同（`4DE21D7192E517FD3C8AEEC767EDEFE0C8EE08D23796FF699801A6C05893FC1F`）；仅按原五行承接，没有改其字节或英文。C 的裁定复现了 B571 下唯一错误，并确认七条相关 forms 和六个目标不应随退役操作改动。

本次源版本是根当前 pipeline B614（`scripts/novel_pipeline.py` SHA-256 `B614575A80AB01119019D0C228A26513F5DC1909D8489F4886DADA2D937E761A`）、正式中文定本 B571（`B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`），以及宿主确认已接受的 M2 snapshot D82（`D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA`）。底本、中文 projection、M2 snapshot 均未改。

## 候选差分

- `candidate.patch` 只拟改原 `scripts/novel_pipeline.py` 的标准 termbase 校验和报告：deprecated 的 entity 仍须满足原 ID、必填字段、类别／状态枚举、首见单元存在性及其余外键完整性；保留在实体映射中供历史 FK 解析；仅略过其中文主形必须命中当前关键文本的命名首锚检查。所有非 deprecated entity 仍严格核当前首锚。活动 owner 晋升仍受现有 approved 状态规则约束。
- 报告新增 current 与 deprecated-history 分计数；原总记录数键保留作兼容。未扩充 TSV/schema，也未动 termbase 解析映射或 `m3_item_promotion_projection` 算法。
- `candidate-english-precedents.tsv` 是三行差分：ENPR-000752、000948、001229 各只将 `verified` 改为现有 `deprecated`。item、英文、source_id、locator、证据及风险文字均与正式输入逐字段相同。三个 item 不重挂；SRC-M3-LOC-PINYIN 保留；ENPR-000815、001196 不在候选内，仍为 excluded。
- 不改 `items.tsv`、forms、五表其他行、中文表、FORM-000416、M2 解释或任何受审稿；NOM-001729 仍无第六条 ENT。

## 实际定向验证

检查与机器结果见 `targeted-validation.json`。只在本 job 临时目录应用候选 patch，并用标准 B571 输入及隔离 termbase 候选运行 `validate_termbase`；未修改根 pipeline 或正式表。

- 未改 B614 原 validator 的对照结果 `valid=false`，唯一错误精确复现为 `entities.tsv:349: '夜无忧' does not occur in recorded first unit SU-000899`。候选 validator 在覆盖五行后 `valid=true`、`foundation_valid=true`、无 current-anchor errors；报告当前 canonical records 1498、deprecated historical records 5。
- 对活动实体“王林”首锚制造定向错配后，严格验证仍失败。故意破坏退役 ENT-0348 的 ID、状态枚举、schema、first_source_unit，或把 alias 外键改成不存在的 ENT-9999，均分别失败；将测试 alias 外键指向保留的 deprecated ENT-0348 则没有 unknown-FK 错误。
- 六个退役 NOM 的标准 owner projection 均为空；无 active item 指向五个退役 ENT。六个活动目标的 `m3_item_promotion_projection` 前后相同。FORM-000409、000423、000533、000535、000536、000546、000547 均存在；六个目标的 M2 与 M3 subject hashes 均不变。
- M2 subject hashes 在这 12 个相关 item 上全部不变。M3 subject hashes 仅在 NOM-000620、000813、001082 改变，原因是其对应 ENPR 的 `status` 本身属于 M3 subject 输入；这是本次要求的生命周期差分，须由本候选的新 C/A 链审实际修后绑定。没有回写已有锁稿。
- 三行候选通过标准 `english-precedents.tsv` schema loader，状态枚举含 `deprecated`，三行非 verified，其他字段逐项相同。B614 英文 precedent 的语义验证位于 `status == "verified"` 分支。读取／探测 B614 的 `_m2_external_english_permission` 返回 false；依派工范围未诊断该状态、未重跑 M2，也未运行全量 `validate_nomenclature` 或全量 M3 QA。该 helper 结果不改变宿主已确认的 D82 接受状态，也不被冒称为全量英语验证通过。

## 投影与后续边界

本差分**不改变正式 M2 projection 的输入或算法**；M2 subject hash 实测不变，D82 与中文 projection F0CA 均不写回。它**改变 M3 的 termbase validator 算法**（将当前首锚适用范围限定到未退役实体，并显式报告 current/history 计数）；三条 ENPR 的 `status` 是本次明确改变的 M3 subject 输入。旧实体仍在历史 FK 映射中，当前 owner projection 算法与六个目标投影没有变化。

产物只供后继真实独立 C 读取本锁定载荷、再由适格 A 裁定；之后才由主任务考虑受控合并。本稿不签 receipt/subject、不宣布 accepted，也不覆盖任何历史锁。没有全量 M3 通过声明。任务止于 M3；无 M4、TP5、试译、全文翻译、安装或发布。
