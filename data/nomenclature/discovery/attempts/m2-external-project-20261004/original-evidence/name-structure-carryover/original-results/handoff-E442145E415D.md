# 中文姓名结构承接：交接

## 投影范围

- 按完整当前候选 items.tsv 与完整 name-analysis.tsv 盘点：3,338个对象中，772个属于活动姓名类别；449个已有且仅有一条非superseded结构，原样保持；323个缺项全部写入本提案，没有活动重复项。首轮负向诊断不是全池分母；本范围由全量字段盘点确定。
- 新增ID按NOM数值顺序一一分配 `NAME-000974`—`NAME-001296`。预留区间剩余 `NAME-001297`—`NAME-001600` 未使用。类别分布：alias=13, epithet=21, nickname=4, person-name=188, title=97。
- 323项里322项有382条superseded旧前身（262项各一条、60项各两条）；重复对的中文结构字段完全一致。NOM-000929无旧NAME前身。两版锁定姓名表中的382条前身字段逐条相同，底表与候选表均未改。

## 中文依据与范围限制

- 323项均有锁定的final producer/counter文学ledger条目，也均落在一条历史M2 N1 P/C/A accepted批次链中；共72个批次。逐项JSON含原行号、记录哈希、准确JSON指针、收据与状态。旧NAME行的review指针中，60条历史记录属M2且当前为superseded，322条指向M3且当前为stale；这些旧指针只保存在映射中，不被带入新行。历史task_id原样引用，未据此签本任务。
- 叶无忧NOM-000514新提案只据2026-10-04身份P/C/A及其所承接中文N1结构证据；活动称形锚是 `SU-000409-P0044`，`SU-000425-P0025`仅作“一代朱雀叶无忧”身份佐证。`NAME-000081`继续superseded，不复活；NOM-000813已deprecated，不建活动结构或“夜无忧”别名。
- 蚊兽王NOM-000929据当前other-kind-form P/C/A提出 `title` 结构：既有蚊兽物种中的王者称号／位阶，不新增物种名或个人owner。没有旧姓名行可复活。
- 全部新行的 `pinyin_form`、`recommended_strategy`、`review_receipt_id` 留空，`status=proposed`。本提案没有英文候选、外部检索或新收据；文学接受仍须根任务沿当前PROJECT链作真实C/A。

## 文件

- [name-analysis.append.tsv](payload/name-analysis.append.tsv)：323条新提案行。
- [carryover.json](carryover.json)：323项完整前身→新ID映射、中文字段差分、输入与P/C/A链锁、旧指针状态和特例界限。

机械字段核验确认ID唯一连续、项目覆盖精确、提案控制字段留空、旧稿未改。此处核验不等于文学接受。
