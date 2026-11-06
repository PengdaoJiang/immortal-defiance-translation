# SU466—473 本次 C 实读范围

C：`01a1af4d-3ea8-7032-ac63-29d95002f0cd`。2026-11-06，Asia/Shanghai。
本文只登记本人实际阅读；继承 P 的身份清单不等于继承其阅读量。

## 版本和读法

P 目录为 `data/editorial/m6/v06/read-466-473-20261106/job-01/`。producer-reading.md、changes.json、input-locks.json、output-locks.json 四件均全文实读，bytes/SHA 均与派工一致；确证 outputs 锁住前面三件。完整16项 before/after 已读。初次较长显示有截断的部分，按文件/选段重新显示后读完；没有把截断显示计成已读。

本 C 的候选按 P 锁定的显式 Git `edb8cca217b424e02b647f79716cbddfaba9e7fc` 八原件及16项 after 在内存中逐项形成，仅用于阅读和比对。每项断言完整 before、pointer、target/source IDs；未存整章或整链镜像，也没有读取当前八章代替指定 base。本人独立检查八个 candidate semantic hash；它们不是安装字节哈希。

中文只读取 P 指定的 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 与 `data/source/history/source-units-8E0A7047DCB2.jsonl` 中相应稳定 ID，读取 zh_critical、patch_ids 及对应标题/单元元数据。按 ID 和 ordinal 取段，未以 source_line 作 JSONL 行号。两个原件整文件哈希只是身份核对，不计作全库文学阅读。corpus identity 为 B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0；未生成或重建源文。分派段内实际 patch_ids 为 PATCH-GLOBAL-0001、PATCH-GLOBAL-0103、PATCH-GLOBAL-0132，不重新裁定补丁。

## 两轮全文和接口

第一轮完整对读下表每一稳定段的中文和准确候选英语；八个源题、八译题及完整 notes 同读。第二轮在第一轮完成后，按八章顺序连续顺读全部候选英语；第二轮并非只串起16处修改。

| 单元 | 双语全部段序 | 段数 | 修改/保留 | 第二轮 |
| --- | --- | ---: | ---: | --- |
| SU-000466 | P0001—P0069 | 69 | 0 / 69 | 完整 |
| SU-000467 | P0001—P0059 | 59 | 0 / 59 | 完整 |
| SU-000468 | P0001—P0060 | 60 | 0 / 60 | 完整 |
| SU-000469 | P0001—P0060 | 60 | 3 / 57 | 完整 |
| SU-000470 | P0001—P0055 | 55 | 7 / 48 | 完整 |
| SU-000471 | P0001—P0062 | 62 | 2 / 60 | 完整 |
| SU-000472 | P0001—P0055 | 55 | 1 / 54 | 完整 |
| SU-000473 | P0001—P0054 | 54 | 3 / 51 | 完整 |

合计474段，16改、458保留。完整中文标题记录保留本地声明章号，不把声明号与 SU 序号混用。全部八个 unit.notes 的值及所指 production-notes.md 全文已读；474个 segment.notes 均不存在，未据此漏掉领域整注。notes01 的历史判断按 notes07/correction 有效后继受限。

另读十三个双语接口段：当前 SU465 P0060—P0069 与 SU474 P0001—P0003。两份当前文件的 bytes/SHA 逐一核对 P 的 boundary_inputs，465严格使用21450B/1F1964B4549B2AD3DF0674548F610FB42CA67836CFD252EBC368A433AF292A0B。邻章元数据只用于锚核和衔接；不声称全文阅读或批准465/474。

## 完整原件

下文 Dn 指锁定 P input-locks.json 的零基 `/domain_inputs/n`；确切领域路径、bytes/SHA 原件身份由该已锁 manifest 给出，本 C input-locks.json 逐项引用。引用用于定位，以下标明的全文或行段均实际显示阅读。

- D0—D3：AGENTS.md、translation-production.md、translation-style-guide.md、taste-profile.md，全文。AGENTS 读到派工所指同版，末次核身份一致，不重复无变化全文。
- D8：v06-466-473/production-notes.md，全文49381B；D9 ancestor-bounded-correction.md，全文。
- D10—D14：three-combat-calls.md、-02.md、-03.md、对应完整 counter-review.md、adjudication.md，全部全文，不只读最后 A。
- D15—D17：two-source-surfaces.md、source-counter-review.md、source-adjudication.md，全部全文。
- D18—D20：gleam-source-surface.md、gleam-counter-review.md、gleam-adjudication.md，全部全文。
- D29、D32、D39：PERSONS、ABILITIES、CULTURE 所指既有 adjudication.md 全文；不等于重新承担这些包的整包审裁。

上述三局部链及本段实际用法的独立处分见 counter-review.md；没有重嵌其全文、另签旧责任或删除旧分歧。

## 按依赖读取的领域选段

以下行号为原文件物理行，含端点；只是本职所需历史和命名边，不把相邻未读部分登记为已读：

| 原件 | 本人实际阅读 |
| --- | --- |
| D7，卷级 producer dossier | L1—37、63—76、103—110、132—144；继承实际生产责任及本范围上下文 |
| D21，458—465 production notes | L74—85、109；试炼称呼和记名身份衔接 |
| D22、D23，PLACES 原始 P/use-review | 分别 L300—306、L416—421 |
| D24，TITLES item-adjudication.tsv | L80、102、280 |
| D25，TITLES adjudication.md | L1—30、47—60，含有关 AH06/AH07 的完整小节，不称全文 |
| D26，TITLES AY producer | L241 |
| D27、D28，PERSONS current-decisions/item-review | 分别 L17、L14 |
| D30，ABILITIES producer-inherited | L391—400、439、618 |
| D31，ABILITIES counter-item-review | L12、53 |
| D33，TECHNIQUES dispositions.tsv | L56、594—595 |
| D34，SPECIES decisions-final | L19 |
| D36，CULTURE P-BZ-producer | L76、96 |
| D37，CULTURE P-BZ-use-decisions | L254—262、425—429 |
| D38，CULTURE C-DD-item-review | L25、30 |
| D43，editorial_delta.py | L7766—7836，现有 evidence reader |
| D44，novel_pipeline.py | L3090—3133，现有 hash/载荷规则 |

代码只读上述定位和使用现有读取/哈希函数，未写代码文件、跑全库 QA/tests 或源重建。

## 准确有效命名选择

以下 Nn 为 P manifest 的零基 `/nomenclature_selected_inputs/n`。P 通过该记录明确的 Git/领域原件读；C/A 通过该记录当前领域原件读，均使用现有 read_evidence_selection 核 whole-original SHA 后选取，不恢复历史树。下表所有 C 的 `/item_reviews/i` 和 A 的 `/item_adjudications/i` 都是完整所选记录。

| 原件组 | 索引 i | P 实际选域 |
| --- | --- | --- |
| N0 PLACES | 56、57 | exact_current_projection 的 item、selection |
| N1 TITLES | 22、139 | exact_current_projection 的 item、selection |
| N1 TITLES | 169 | 完整 /item_records/169，含有效继承链、name_analysis、n2/n3/n4 |
| N2 ABILITIES | 5 | 当前记录非 actual_uses 的顶层说明，以及 exact_current_projection 的 item、selection、name_analysis、promotion；必要完整旧根另按 D30/D31/D32 阅读 |
| N2 ABILITIES | 46 | exact_current_projection 的 item、selection |
| N3 PERSONS | 7 | 当前记录非 actual_uses 的顶层说明，以及 exact_current_projection 的 item、selection、name_analysis、promotion；必要旧根另按 D27/D28/D29 阅读 |
| N4 CULTURE | 14、19 | 当前记录非 actual_uses 的顶层说明，以及 exact_current_projection 的 item、selection、name_analysis、promotion；必要旧根另按 D36—D39 阅读 |
| N6 TECHNIQUES | 54 | exact_current_projection 的 item、selection |
| N8 SPECIES | 15 | exact_current_projection 的 item、selection |

“非 actual_uses 的顶层说明”不包括整个 exact_current_projection：后者只读该格明确列出的字段，不声称阅读其所有旧竞争表。初始大显示截断后，这些所需字段及完整所选 C/A 均重新完整显示。选域不表示阅读整包，也不表示把所有历史 actual_uses 重新审一遍；本次实际用法的完整读域是474段。

另实读 P manifest `/additional_git_inputs/0` 指定的 exact-P-scope-handoffs.jsonl：显式 Git `242df26b1efe6139c420bf3d34b7f1e602ccaccb`，物理行170的 `/effective_sources/strategy_P`，完整 AH261 registered-disciple 原始理由。内嵌旧地址仅为原件中的历史 provenance，没有访问或复建旧 build。

未将 D6、D35、D40—D42 或 N5/N7/N9—N12 原件计为本人实读；它们在 P manifest 中出现只是原 P 的输入/范围，不据其清单虚报本 C 全读。未变责任可继承；本次未发现须扩大历史读取的具体源义/命名冲突。

## 核验、未决与边界

本人独立窄核匹配四件 P 锁、上述40个当前领域原件、21个所选命名角色文件、1个额外显式 Git 原件、8个目标 base 及2个接口当前文件。474个唯一段锚、16个唯一完整替换、源题/译题、全部 notes 和非 en 字段符合。哈希只是身份/版本证据，不是文学评判。

未作新外部研究；继承原件中已有来源 URL、访问日期及其局限，不宣称本次复访。没有已有英译/平台输入，没有新源校、不全局按哈希搜寻、不递归历史树、不读整执行入口或别的角色待办。保留三源疑和所有强制整注；没有新增 hold。交审后等待不同真实 A，不扩到474或全卷，不安装、不写收据/Git，不进入 M7。
