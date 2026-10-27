# 中文后继候选交付

状态：job-local 机械准备稿，冻结供真实 M2 P 确认；未安装、未接受，无 P/C/A 收据。执行身份仅取本 job 宿主 `stdout.jsonl` 首个 `thread.started`，见 `handoff-locks.json`。

## 基底与范围

- 唯一合并基底为 DV `candidate-delivery-v7`，交接锁 `27DDCEE58CCDD93AC6FD94D23611F4D8132A7CEEB9467ACA0C1685403480AAE6`；候选 nomenclature 表逐字复制当前正式表后做受裁中文差分，不使用 DV 的 DM 表冒充 M2 历史。
- 正式版本仍为 B571 `B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0`、M2 快照 D82B `D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA`、中文 projection F0CA `F0CA8E51F2D4C877E663BE95729C1FAABC2C7797195E3CF19C00D0C62ACC434C`。D9A4 在 `candidate/source-version-successor/` 单独保留为待 DR／有效 M1 链的源版本层，不绑定、不安装；保留物理行 126983 与生成行 126984 的区别。
- `candidate/nomenclature/` 覆盖现有 3338 个正式对象行。已裁出的 37 个组织中文对象采用 reservation 中 NOM-003359—003395 的稳定 local_key 映射，完整载荷在 `organizations-37-reserved-map.jsonl`；canonical form、正式 NOM 行、owner 和 M2 subject 仍待真实有限 M2 P 确认，因此没有把 slash 标签或七项 held issue 伪装成表层裁定或额外对象。

## 已投影与候选后继

- items.notes 精确旧值守卫后投影 26 个采用后继；两项 artifacts DS 只取其完整新值。forms.tsv 追加 FORM-000553；name-analysis.tsv 追加 NAME-001297—001299，旧 NAME 实字和历史收据保留。ZHOR-020255—020262 是八条稳定预留的 append-only `proposed` 空收据后继；七条写入候选 TSV，一条因原载荷含 TSV 控制字符而只保存在精确 JSONL sidecar，旧 claim、日期及收据不覆盖。逐字段旧／新值、SHA、P/A 路径见 `candidate/chinese-successors/field-diff.jsonl`。
- TSV 控制字符受限的来源后继为 ZHOR-020256；原载荷留在 `origin-successors-sidecar-only.jsonl`，不压平内容、不写入损坏的 TSV 行，其 ID 映射仍稳定保留。
- DOS-008004 等有锁定本书义后继的 dossier 字段另置 `dossier-successors.jsonl`，未借旧 dossier receipt 背书新值，也未虚构 DOS 文书或编号。
- 七个器物局部用法附件及两项 ZHOR 本地 source-support 按真实 A 原 payload 单独挂接；不改写既有支持行，不将 `speaker-and-referent-context` 填成 FORM enum。37 组织外源去向保留已裁 69 行 source dispositions 与两项 R040 use addenda；不新增文化正面 claims。
- 1498 水道子条件位与 851 回指已核对标题 A；仅有英语载体札记而无正式中文表字段者不造中文 origin／FORM。X1/X2 排他读法、未裁 DN/DU/EA 均不消费。

## M2 筛查与版本绑定

- 继承的 input-dispositions 原件 SHA `83ACC5C2193ED3A6F25DF305BA013CA8EBEB9FEBE67AAF61BA3EF12B07CC53D4` 保持 **2118 组／3765 个唯一输入**；27 项有限负查与茶境责任沿旧锁不重开。37 个真实新增 input 以独立 `m2-screening-additions-37.jsonl` 提供其 A 载荷、source dispositions 与保留证据，状态全为待 M2 P/C/A，不伪造完成组或收据。
- Hualing 的旧消费摘要和乾风 N02 组变化以 `m2-existing-input-successors.jsonl` 记录精确后继映射；旧组原文不改。无关 N0 历史范围不重新打开。
- 英语先例表、rendering 表及 `data/research/sources.tsv` 候选副本字节保持一致，详见 `byte-preservation.json`。source registry 不追加、改写或伪造来源记录。

## 标准预检

本脚本生成 M2 表／subject 预检报告；结果和具体批链／PROJECT 继承分类见 `precheck/`。D82B 仍是当前已接受快照；本候选并未绑定新的 M1 critical、M2 PROJECT subject 或正式 receipt。预检只用于定位待后继范围，不是验收或文学判断。

主任务仍须审核范围、版本和接口并受控正式合并。本文及所有候选输出均不构成 M3 接受；止于 M3。

## 标准预检结果


- 当前正式基底的 standard validator 与 D82B snapshot check 均通过；候选的现有 2118 组／3765 输入筛查记录与当前完全相同，screening SHA 未变。
- 29 个现有对象的 M2 subject 改变；当前 route-relevant N1 batch 为 0 个，其中 0 个需要 N1 successor。其余 167 条 legacy N1 batch metadata 均由标准报告列为当前 M2 v2 未采用的历史 dossier；不重开。变更对象由后续 M2 PROJECT successor 绑定。
- 当前 PROJECT subject 有效；候选 projection 已变化，故旧 PROJECT chain 不覆盖新字节。候选 snapshot precheck 标记中文研究不完整、projection drift；候选 validator 只因尚未由 M2 P/C/A 确认的三条姓名结构与 PROJECT subject linkage 报错，不改状态求绿。
- 37 项组织输入独立列为待有限 M2 P/C/A 的 additions，不计入旧 3765 输入或其完整状态。
