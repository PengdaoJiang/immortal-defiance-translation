# TR-V01 / SU29—42：C 实际阅读范围

作者/C task_id：`01a1af43-d71c-7511-ae1f-d3a7144913d1`。这是本人的实际阅读记录，不复制 P 的覆盖声明作为证明。内容判断见同目录 `counter-review.md`，准确对象见 `input-locks.json`。

## 规则及 P 锁

已全文读根 `AGENTS.md`、`docs/workflow/translation-production.md`、`docs/editorial/translation-style-guide.md`、`docs/editorial/taste-profile.md`。没有默认读整份 continuation 页面、其他角色 backlog 或全局历史。

P 领域目录 `data/editorial/m6/v01/read-029-042-20261106/job-01/` 的 producer-reading.md、changes.json、input-locks.json、output-locks.json 四件均完整实读，并核其提供的 bytes/SHA256；output-locks 的实际输出是前三件。完整八项 before/after、理由、指针、角色与限制均读过。

下文 **I** 指该 P `input-locks.json`，SHA256 `16CB894EDB97C6D1AEBB1A87084977B258378A4C9210D25077ADBC8EC95A43C7`。I 的准确表作为现存输入导航/内容身份引用，不另复制整张表；JSON 下标均为零起。它对 P 的阅读声明不代替下面对 C 实际读域的记录。

## 正文与两轮阅读

源文仅用 I /files/4 的 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 和 /files/5 的 `data/source/history/source-units-8E0A7047DCB2.jsonl`。按 paragraph_id 取 zh_critical/patch_ids，按 source_unit_id 取标题及单位 critical/metadata；没有把 source_line 当作 JSONL 行号。传入的 critical corpus 身份 B180D646…93DD8C0 沿用，未重建，也未另读 build 中文文本。

英语基底仅用 I /target_bases/0—13，逐件 `git show edb8cca217b424e02b647f79716cbddfaba9e7fc:path` 取得完整原始字节。根据八项完整 before 断言后在内存组合 after，没有写出整章或整包候选镜像。

| 单位 | 双语完整段范围 | 段数 | 处置范围 |
|---|---|---:|---|
| SU-000029 | P/T0001—0033 | 33 | 全部正文、题、notes |
| SU-000030 | P/T0001—0034 | 34 | 全部正文、题、notes |
| SU-000031 | P/T0001—0034 | 34 | 全部正文、题、notes |
| SU-000032 | P/T0001—0037 | 37 | 全部正文、题、notes |
| SU-000033 | P/T0001—0039 | 39 | 全部正文、题、notes |
| SU-000034 | P/T0001—0036 | 36 | 全部正文、题、notes |
| SU-000035 | P/T0001—0030 | 30 | 全部正文、题、notes |
| SU-000036 | P/T0001—0032 | 32 | 全部正文、题、notes |
| SU-000037 | P/T0001—0032 | 32 | 全部正文、题、notes |
| SU-000038 | P/T0001—0030 | 30 | 全部正文、题、notes |
| SU-000039 | P/T0001—0036 | 36 | 全部正文、题、notes |
| SU-000040 | P/T0001—0032 | 32 | 全部正文、题、notes |
| SU-000041 | P/T0001—0034 | 34 | 全部正文、题、notes |
| SU-000042 | P/T0001—0036 | 36 | 全部正文、题、notes |

逐段双语共 475 段，显示批次 SU29—30、31—32、33—34、35—36、37—38、39—40、41—42；完整十四份源单位记录、英语 header/notes 及十四题一并读取。候选新增八段不是额外的八个源段。十四 unit.notes 均存在；所有 segment.notes 键原本不存在。

另轮连续候选英语顺读在双语读后进行，批次 SU29—31、32—34、35—37、38—40、41—42，全部标题及 475 段按序读完。此轮使用的是同一准确内存候选，不把 P 顺读或八项短语对照算作自己连续读。

边界实际另读：
- I /neighbor_inputs/0：当前 SU28 P/T0030—0033，共 4 段；必要 header/notes。当前整文件 C379CCE48E4024FBC16CB986EA6C781099E163274CA802F52C1D3226FEA98A1D，10526 B。
- I /neighbor_inputs/1：当前 SU43 P/T0001—0004，共 4 段；必要 header/notes。当前整文件 30C042139F847057BA55E1C1FEBDE0ACE6E57520BC4AB9FB03A97A7C5F6A43DC，14493 B。

八个接口段不纳入 475，也不签邻章；整文件哈希不表示整章阅读。没有新增必要性导致的正文扩大。

## 继承生产证据的实际选读

以下均实际显示并阅读；哈希锁见 I 的所指项。

| I 导航 | 领域原件及 C 实读范围 |
|---|---|
| /files/6—8 | local-20261025/early-new16-29-31 下 original-evidence/m3-final-four-repairs-c-20261018/production-notes-SU029.md、SU030.md、SU031.md，分别全文。 |
| /files/9—11 | local-20261025/early-new16-33-37 下同一 original-evidence 子目录的 production-notes-SU033.md、SU035.md、SU037.md，分别全文。 |
| /files/12 | local-20261025/early-su6-38-49 下同一 original-evidence 子目录的 production-notes-SU038.md，全文。 |
| /files/13 | data/editorial/m5/local-20261028/v01-eight/production-notes.md，全文；SU32/34 的有效新增生产与其他继承部分分别理解。 |
| /files/14 | data/editorial/m5/local-20261022/v01/original-evidence/m3-final-four-repairs-c-20261018/production-notes.md，仅 L1—21 共享规则和 L163—207 本片条目。 |
| /files/15 | data/editorial/m5/local-20261028/v01-eight/volume-producer-dossier.md，实际读到 L1—145 全文；初次过长显示中部不完整，另显示 L36—94 补足后才计完成。相关责任、连续性、voice、源张力、输入与绑定均读到；附带其他单位叙述不等于读过那些单位的双语正文。 |
| /files/16 | 同 v01-eight/volume-producer-reference-correction.md，全文；识别 112302→112304 计数/引用修正而非文学新审。 |
| /files/20 | data/nomenclature/batches/attempts/M5-local-naming-20261022/su26-30-english/original-evidence/m3-final-four-repairs-c-20261018/producer.md，全文。其 SU26 材料只是继承命名证据，不计 SU26 正文阅读。 |

七个单章原件没有合并成假想的一个作者输出。未变有效旧审裁在原条件内继承，没有重签或重新映射其旧角色。

## NEW16：完整指定记录与本地实际用法

I /files/17—19 分别是：
- data/nomenclature/batches/attempts/M3-N2N4-M5-NEW16-20261024.producer.json；
- 同基名 .counter-review.json；
- 同基名 .adjudication.json。

分别完整读取 /item_records、/item_reviews、/item_adjudications 的 indices **6、8、9、10、11、12、13**，即 NOM3402、NOM3404—3409。每项保留其完整 P/C/A 论证、采用/限制与责任字段，未只读标题或摘要。旧记录中的实际角色字段按原证据解释，没有拿历史环境式字段给本 C 代签，也没有虚构其 canonical ID 映射。

I /files/21：
`data/nomenclature/batches/attempts/M5-local-naming-20261022/evidence/three-existing/current-use-additions.jsonl`，**物理 L20、L22—43 完整记录**实读；初次长输出在后部截断，重显 L31—43 后读齐。共 23 条本地用途记录：控物 1、小二 2、小三 1、正气 1、雪景 1、两种丹药合计 4、张狂 13。丹药的正确分立为化形化声丹和造化丹。张狂项继承链的完整表有更远用途，读取该整项不冒充 SU49/51 等章的双语实读；本 C 正文用途核验范围仍为 475 段加八接口段。

## PLACES：当前完整链与必要旧条

I /git_originals/0 是唯一指定当前 P 原始字节：
- revision `340d9c4e502b9ae3a60f0f9593f50b4d82941674`；
- path `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.m5-three-existing-20261022.producer.json`；
- 5497456 B，SHA256 D0792B0B36D25608C3D5231BCB552126C6B3408459702C967A22EC16CCF32948。

通过 I /files/22 的 .producer.reading.json 与现有 `scripts/editorial_delta.py:read_evidence_selection` 显式 reader，完整取读 /item_records/2、/item_records/253；第 2 项初次开头截断后重新完整显示该项读齐。不是把阅读视图当成另签的作者。第 253 项完整显示。对应 I /files/23 当前 C 的 /item_reviews/2、253 和 /files/24 当前 A 的 /item_adjudications/2、253 均完整读完。实际当前选择为 Sword Spirit Pavilion（NOM0035 / REND004370）及 dream space（NOM2046 / REND005773），不以旧历史候选 REND000089 恢复机构 sense。

必要旧 P/旧 A 使用 I /git_originals/1：
- revision `242df26b1efe6139c420bf3d34b7f1e602ccaccb`；
- path `data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.cultural-20261022/current-assets/M3-N2N4-20261011-PLACES.final-20261013/exact-P-scope-handoffs.jsonl`；
- 9967595 B，SHA256 EB302A76D017398F74BB5712922645B88B62E22D3746E24EEC624836E20713E4。

仅选物理 L3、L254 的 **full_inherited_P_line 完整值**及 **frozen_FS_selection_payload/record/source_records 中含 record/places_A_item_disposition 的完整 enclosing entry**。这是 C 的实际范围，后者比仅抽单个 disposition 字段稍宽，明确记录于此；没有读整份大 handoff payload，更没有存全链副本。旧 P 原行分别为 W19/W32，存剑/选剑地点和早期可进入修炼的梦境空间的限制均确实读到。

I /files/25：
`data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/adjudication.md`，实读 **L1—90、L129—138**；相关责任、A01—A05、A10 及其适用限制在内。附带 A06 开头不作为本片新命名依据。未变有效旧 A 的真实身份、范围和条件继承；本件没有另裁那些上游全包。

I /files/26 的现有 reader 仅检查 **scripts/editorial_delta.py L7766—7865**，以理解显式选读和解析；不是完整脚本文学阅读，也未改脚本。没有恢复旧 build/current-assets 地址、检出旧树、全局按 hash 搜文件或创建 relocation/链镜像。

## 核验与读域限度

于 2026-11-06T05:15:47Z 完成窄核验：I /files 全部 27 个原件的 bytes/hash、十四 Git 基底及两个当前接口原件匹配；十四单位源 critical 绑定、475 个唯一顺序 source/target ID 和非空英文匹配；八个完整 before/pointer/path/target/source/source critical 匹配；十四 unit.notes 存在、segment.notes 键数为零。对大文件算完整 hash 不等于全文文学阅读；上面的明确选读才是本 C 读域。

P 四原件的完整阅读、本文两轮正文阅读、命名选项完整链及实际用途形成此次 C 意见。未递归读全史、未调用既有英译/平台目录、未做新外部研究、未跑全库 QA/同态测试/重建/安装。M5 接受和源疑、mandatory notes、声源/披露条件只按原限度继承。没有新增正文扩大或追加分片职责。

