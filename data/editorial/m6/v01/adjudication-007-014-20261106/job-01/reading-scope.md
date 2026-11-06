# TR-V01 第二片：A 的实际读域

实际最终 A：`01a1ae91-4f3d-7740-bf59-fcc4c02fe055`，来自本 job 宿主 `thread.started`。P 为 `01a1ae69-228b-7113-9450-760fd72952f1`，C 为 `/root/m6_v01_counter_astra`。本件记录本人阅读，不借用其二人的第一人称读域。

## 小说正文与两次完整阅读

中文按 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 的稳定 paragraph_id 读取 zh_critical；八个 `source-units-8E0A7047DCB2.jsonl` 对象完整读取，用于题头、源 hash、归属及段数。source_line 没有被当作 JSONL 行号。英文读取当前领域原件前，逐份核 bytes/SHA 与 P 指定 `edb8cca217b424e02b647f79716cbddfaba9e7fc` 的 pinned_git_inputs 一致；只在内存施用七 exact after。未运行 Git 或存候选全文。

| 单元 | 完整逐段中英读域 | 段数 | 实际修改 | 题名及完整 unit notes |
|---|---|---:|---|---|
| SU-000007 | P0001—P0034 / T0001—T0034 | 34 | 无 | Leaving a Letter；已读 |
| SU-000008 | P0001—P0030 / T0001—T0030 | 30 | P4 | The Stone Bead；已读 |
| SU-000009 | P0001—P0028 / T0001—T0028 | 28 | P12 | Down the Cliff；已读 |
| SU-000010 | P0001—P0029 / T0001—T0029 | 29 | 无 | Admission；已读 |
| SU-000011 | P0001—P0030 / T0001—T0030 | 30 | 无 | Zhang Hu；已读 |
| SU-000012 | P0001—P0038 / T0001—T0038 | 38 | P24 | The Immortal Talisman；已读 |
| SU-000013 | P0001—P0034 / T0001—T0034 | 34 | P30 | The Elder；已读 |
| SU-000014 | P0001—P0033 / T0001—T0033 | 33 | P19/P24/P26 | A Strange Change；已读 |

合计256/256段：七改、249未改。第一次逐段对读分 SU7—8、9—10、11—12、13—14 四个连续展示窗；每次均完整输出两章源、候选、元数据及 notes，无截断。第二次只看候选英语，以 SU7—10、SU11—14 两个连续展示窗完整顺读256段及八题，保章内和章间顺序。不是差分抽检。八 unit notes 均完整读，八章 segment notes 总数为0；没有将内部说明的导航指针冒作小说脚注。

## 必要邻接，另计九段

- SU-000006-P0023—P0026／T0023—T0026，四段完整双语。检查护兄、长辈责难接 SU7 附和，以及三祖叔／后文三叔的既存源面差别。
- SU-000015-P0001—P0005／T0001—T0005，五段完整双语。检查喊水、空壶、干被、隐瞒与移藏珠的后接；回应 C 对这个接口的完整具体主张。未读 SU15 后续正文，不重开 drought ghost 命名。

两份邻 unit 原文件 hash/bytes 也核同 C 直接输入锁；只展示上述段，不把邻章题或 notes 纳入本片批准。九段不加入256，不宣称邻章或前片重新接受。

## 当前完整 P/C 与适用旧原件

本次全文实读以下两个目录各自四件：

- `data/editorial/m6/v01/read-007-014-20261106/job-01/`：producer-reading.md、changes.json、input-locks.json、output-locks.json。
- `data/editorial/m6/v01/counter-007-014-20261106/`：counter-review.md、reading-scope.md、input-locks.json、output-locks.json。

最初合并工具返回有总量截断；随后分别取得 P 的完整意见／差分，C 的两份完整锁及两份完整意见，补读 P input-locks 后部的完整 validation、effective_notes_readers 与确认时间。没有将截断的初次返回当全文已读。八件 SHA/bytes 和锁内三输出边均核合。

适用旧原件的阅读范围如下；旧作者所引用的上游完整链继承其有效责任，不宣称本人再次阅读每项历史附件。本文不嵌旧整表。

| 已存领域原件 | 本次实际范围与用途 |
|---|---|
| data/editorial/m5/local-20261028/v01-eight/volume-producer-reference-correction.md | 全文；参考数绑定后继和原文学责任不变 |
| data/editorial/m5/local-20261028/v01-eight/volume-producer-dossier.md | 1—43、68—95、97—111行；本片责任、家内与劳役连续性、命名／源限制、准确原件导航；其中涉及后续场景的概括不算本人阅读后续小说 |
| data/editorial/m5/local-20261025/early-new16-resumption/original-evidence/m3-final-four-repairs-c-20261018/production-notes-SU007.md | 全文；Little Tiger、家内称谓、避虎与自杀误判、伤势和日期的范围 |
| data/editorial/m5/local-20261025/early-new16-next/original-evidence/m3-final-four-repairs-c-20261018/production-notes-SU010.md | 全文；怀璧完整当地指导、fine iron、术法与实名揭示时点 |
| data/editorial/m5/local-20261022/v01/original-evidence/m3-final-four-repairs-c-20261018/production-notes.md | 1—14、37—86行；共享依据、SU8／11—14完整节及夹在其中的旧局部状态；后态按上列准确后继，不重开旧 hold |
| data/editorial/m5/local-20261028/v01-eight/production-notes.md | 1—10、26—36行；共享源和完整 SU9 节，main hall、风眼、Zhao、记名弟子、声源限制 |

所有八份 unit notes 中旧 build 文字原样留存；实际解释通过上述当前领域原件消费。未恢复旧地址、全局按 hash 搜寻、递归全史或另建迁移表；没有新外访、专业对应或文化来源断言。旧中文研究的访问日期与限度继承原记录。

`data/editorial/m6/technical-20261106/next-v01-v03-producer-reception.md` 已读，本次仅消费 V01/256段行、第2节及 V01 四件身份，其他包不作为本 A 判断输入或工作范围。技术通过不是文学通过。

## 规则、有限核验与职责边界

AGENTS.md、docs/workflow/translation-production.md、docs/editorial/translation-style-guide.md、docs/editorial/taste-profile.md 本任务均首次全文读；与 P/C 的锁定版本核同。未打开完整 continuation 页面、其他角色待办或非依赖历史。

直接输入共31件，完整文件 SHA/bytes 只锁内容身份，不宣称全源文件或整个 M5 dossier 全文文学阅读。八个基础单元等于 P 明确锁定的字节；七个 before/after 的目标锚与源数组核合；256个源 ID 按序完整对应，八单元 source_critical_sha256 与源对象相同，英文非空，八题存在，段注为零。除七个 en 外不改字段。P 的 pipeline/schema/status 投影及完整 zh-critical txt 由完整 P 锁保留为原责任证据，本人不另挂成新直接输入，不冒称执行过 validator 或全库 QA。

本 A 对七改、全部未改场景、题与 notes 的独立处分在 adjudication.md，既有源疑和声源／披露条件继续保留。本人确认该实际读域和准确输出。新文件只有本 job 的 adjudication.md、reading-scope.md、input-locks.json、output-locks.json；没有改宿主文件、输入、他人稿或正式译文／源／表／收据，没有派生、安装、Git 或 stage freeze。本片最终 A 完成即止，不声称整卷或 M6 完成。
