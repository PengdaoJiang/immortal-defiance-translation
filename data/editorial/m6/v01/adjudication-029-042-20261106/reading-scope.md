# TR-V01 SU29—42：A 实际阅读域

实际 A：`/root/m6_v01_counter_astra`。本件新读与继承分列；下述完整读取指本人实际消费，不是机械加载或借用 P/C 的读数。主结论在 `adjudication.md`，内容身份在 `input-locks.json`。只作本片最终 A，不承担其 P/C。

## 1. 规则与完整本片 P/C

全文新读 `AGENTS.md`、`docs/workflow/translation-production.md`、`docs/editorial/translation-style-guide.md`、`docs/editorial/taste-profile.md`。没有读取整份 continuation 或他职 backlog。继承 M5 已接受和本机 M6 授权边界，不继承旧暂停/旧待办为当前任务。

P 域 `data/editorial/m6/v01/read-029-042-20261106/job-01/` 四件 `producer-reading.md`、`changes.json`、`input-locks.json`、`output-locks.json` 全文实读。C 域 `data/editorial/m6/v01/counter-029-042-20261106/job-01/` 四件 `counter-review.md`、`reading-scope.md`、`input-locks.json`、`output-locks.json` 全文实读。结论、理由、说明误记、真实责任、实际读域、全部适用限制和内容锁均消费；不是只接受“支持八改”的摘要。

P input 锁为 27321 B / `16CB894EDB97C6D1AEBB1A87084977B258378A4C9210D25077ADBC8EC95A43C7`。下文 `/files/n`、`/git_originals/n`、`/target_bases` 均指此准确原件，以其锁定的路径和内容身份作直接导航，不创建另一张全史映射表。

## 2. 新正文覆盖与阅读次序

中文只取 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl` 的稳定 paragraph_id、zh_critical、critical_sha256、patch_ids，配 `source-units-8E0A7047DCB2.jsonl` 的完整单元记录。source_line 是来源元数据，不当 JSONL 物理行号。目标为明确 edb8cca217b424e02b647f79716cbddfaba9e7fc 的十四基底加 P 八 en after，内存精确回放；没有写正文镜像。

| 单元 | 中英实际首末锚 | 段数 | 英文第二轮 |
| --- | --- | ---: | --- |
| SU-000029 | P/T0001—0033 | 33 | 全部 |
| SU-000030 | P/T0001—0034 | 34 | 全部 |
| SU-000031 | P/T0001—0034 | 34 | 全部 |
| SU-000032 | P/T0001—0037 | 37 | 全部 |
| SU-000033 | P/T0001—0039 | 39 | 全部 |
| SU-000034 | P/T0001—0036 | 36 | 全部 |
| SU-000035 | P/T0001—0030 | 30 | 全部 |
| SU-000036 | P/T0001—0032 | 32 | 全部 |
| SU-000037 | P/T0001—0032 | 32 | 全部 |
| SU-000038 | P/T0001—0030 | 30 | 全部 |
| SU-000039 | P/T0001—0036 | 36 | 全部 |
| SU-000040 | P/T0001—0032 | 32 | 全部 |
| SU-000041 | P/T0001—0034 | 34 | 全部 |
| SU-000042 | P/T0001—0036 | 36 | 全部 |
| 合计 | 唯一 ID、完整一对一 | 475 | 475 |

双语轮按29—30、31—32、33—34、35—36、37—38、39—40、41—42完整显示与阅读；每组随读完整源 unit 元数据、目标 header、源题/译题、unit notes 及段落 patch 记录。另轮候选英语按29—31、32—34、35—37、38—40、41—42连续顺读到末段，并非把前轮英句的阅读计为第二遍。第一组英语显示保留全部文本；后组加空行便于连续读，未以格式差异跳过内容。

十四完整 unit notes 是旧生产说明文字/路径，按原字节理解；475 个 segment 的 notes 均缺键，实查后原样保留。notes 旧 build 地址不恢复，本次实际读下列领域原件。内容引用旧未批准标记不推翻当前主任务已明示的有效 M5 后继状态。

实际读到的已生成 patch：29P32 / PATCH-GLOBAL-0056；31P9 / GLOBAL-0111；32P16 / GLOBAL-0001；34P13 与35P1 / GLOBAL-0025；36P10 / GLOBAL-0175；39P10 / PATCH-M1-FOR-F021A；41P18 / PATCH-M1-FOR-F003。没有回用 diplomatic 字面覆盖 critical，也没有发出新中文修补。

## 3. 实际邻读：八段另计

- SU28P30—33 / T30—33，中英四段，当前 raw unit 10526 B / `C379CCE48E4024FBC16CB986EA6C781099E163274CA802F52C1D3226FEA98A1D`。完整该 unit metadata/header、题及 notes 随接口读；只为杂务处报复/被逐动机与 SU29 衔接。
- SU43P1—4 / T1—4，中英四段，当前 raw unit 14493 B / `30C042139F847057BA55E1C1FEBDE0ACE6E57520BC4AB9FB03A97A7C5F6A43DC`。完整该 unit metadata/header、题及 notes 随接口读；只为儿时知识回忆与 SU42 末段连接。

正文合计实际显示并读 483 源段及其目标，其中475为终裁范围、8为接口。载入整单元/整 history 文件以按 ID 取数，不等于新读其余段落。这里不重开 SU28、签 SU43 或自续后片。

## 4. 原生产资料的实际消费

- P input `/files/6`—`/files/12`：七份独立 `production-notes-SU029/030/031/033/035/037/038.md`，全部全文。实际领域分别为 local-20261025/early-new16-29-31、early-new16-33-37、early-su6-38-49 下指定 original-evidence；不从 unit notes 的旧 build 路径恢复。
- `/files/13`：local-20261028/v01-eight/production-notes.md 全文，采用 SU32/34 的实际新作者责任；其中其他篇的旧说明阅读不增加本次正文覆盖。
- `/files/14`：local-20261022/v01 的原 production-notes，L1—21 共享说明及 L163—207 的 SU36、39—42 完整条目。未声称全文读完这份较大旧文件。
- `/files/15`：v01-eight/volume-producer-dossier.md 全文，涉及生产责任、连续性、声调、源张力、输入导航及约束；本 A 自己全文读取，不沿用 P 表内较窄的历史显示说明作为本次上限。
- `/files/16`：volume-producer-reference-correction.md 全文，只采准确引用计数/manifest 后继，不使它成为新文学作者或重签整个卷。

这些旧资料与本片实际场景逐项比较后的采用/限缩写在 adjudication；旧已准原责任仍属于原作者。

## 5. 命名、文化与实际用途的完整有效项

### NEW16

P input `/files/17`、`/files/18`、`/files/19` 三原件，分别完整读取 `/item_records`、`/item_reviews`、`/item_adjudications` 的索引 **6、8、9、10、11、12、13**。每个选中记录的原论证、候选、C 意见、A 条件及用途均读，不仅抽取 chosen_name。对应 NOM3402 和 NOM3404—3409；未新读或重裁其他九项。

P input `/files/20` su26-30-english/producer.md 全文；其 SU26 既有用例是命名论证阅读，不能列为本次 SU26 双语覆盖。

P input `/files/21` current-use-additions.jsonl 的物理 **L20、L22—L43** 各完整记录实际读，共23。其物理行选择与源 history 的 paragraph_id 选择不是一回事。分母及对应实际段如下：

| 载体 | 条数 | 本片 source 锚 |
| --- | ---: | --- |
| Object-Control Art | 1 | 38P27 |
| Zhao Xiao'er | 2 | 29P1、P2 |
| Zhao Xiaosan | 1 | 29P2 |
| putting righteousness before family | 1 | 29P3 |
| 千里/万里雪景 | 1 | 30P14 |
| Form-and-Voice-Altering Pill | 4 | 31P10、33P18、33P39、35P21 |
| Zhangkuang | 13 | 33P15；35P17/18/19/21/23/25/26；37P12/13/15/25；38P11 |

四条药物记录均是化形化声丹；造化丹 / Transformation Pill 在比较上下文中另行分立，不能照 C reading-scope 的“两种丹药合计4”记账。旧完整张狂项中的更远载体可作已准条件，不是本人新读 SU49/51 等章。姓名结构的未知、声源、药效门槛与诗性准用仍按各项完整 A 保留。

### PLACES

- `/files/22` 保留 reading view 与指定 `/git_originals/0` 原字节，通过现有 `scripts/editorial_delta.py --read-evidence ... --judgment-view ... --json-pointer /item_records/2` 及 `/253` 读取当前完整 P 项。
- `/files/23` `/item_reviews/2`、`/253` 完整；`/files/24` `/item_adjudications/2`、`/253` 完整。两项包括当前实际用途和继承原论证的限制，未仅以名称命中判准。
- `/git_originals/1` 精确 Git `242df26b1efe6139c420bf3d34b7f1e602ccaccb` 的 exact-P-scope-handoffs.jsonl：物理 L3、L254 的完整 `/full_inherited_P_line`，以及 `/frozen_FS_selection_payload/record/source_records` 中含 `places_A_item_disposition` 的完整 enclosing entry。读取的是这两个必要选择，不冒称全文阅读两条大型 payload 或整 JSONL。
- `/files/25` delegated-final/adjudication.md 的 L1—90（责任和适用 A01—A05）及 L129—138（A10）完整。偶然显出的 A06 开头不作为本片应用结论；不重做其他地点的最终裁定。
- `/files/26` 现有 reader 代码 L7766—7865，仅为确认读取解析；不是整脚本阅读或文学证据。首次 reader 默认编码显示的中文异常随即用 `python -X utf8 -B` 对同一第2项完整重显并读齐；最终消费的是正确 UTF-8 内容。没有创建一套新 reader、镜像全链或恢复旧树。

Git0 为 `340d9c4e502b9ae3a60f0f9593f50b4d82941674` 下指定现行 PLACES producer 原字节；Git1 为上述242df26b的必要旧 handoff 原件。所有 exact path/bytes/SHA 均由锁定 P input 中两个明示边取得，不全局按 hash 搜寻。Git1 通过只读 git show 取 raw bytes 后在内存选择；不声称它由此次 pipeline reader 显示。

## 6. 窄核与责任边界

本次机械核对仅覆盖：27 个必要 `/files` 输入、2 邻接 raw unit、完整 P/C 八件、十四 pinned 基底、475 个唯一 source ID/critical hash、八精确 before/after/target/source 锚、仅 en 八处变化、其他字段未变。历史源 patch 使用生成结果。未跑全库 QA、源重建、完整测试、重复既有最终 QA、安装或 freeze 命令。

内容选择与接受由本人的文学读判负责，不由这些机械核对替代。三全书源疑、mandatory notes、披露/声源/准用边界继承而不扩张；无新具体源/命名冲突，不为旧路径或物理格式重开上游。P/C 的说明限缩、P 的“化神丹”笔误及 C 的三处摘要/归类误记已在主裁定明确处分，原冻结材料保字节不动。

本次完整新读是475段，原 M5/N2—N4 的远处责任和未变结论是继承，不将其全表称为本人的新正文覆盖。本人完成且回读本件前三文件后锁定，交唯一主任务接收；随后停止。
