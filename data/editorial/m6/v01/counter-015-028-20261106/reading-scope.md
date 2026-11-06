# TR-V01 / SU15—28：本次 C 实际阅读范围

reviewer_task_id: `/root/m6_v01_counter_astra`  
日期: 2026-11-06（Asia/Shanghai）  
用途: 记录本次完整阅读与有限继承；不是正式覆盖表或接受收据。

## 精确分母与题/注

| SU | 完整源段与目标段（均从 0001 起） | 段数 | 中文题 / 当前英文题 |
|---|---|---:|---|
| 000015 | P0001—P0027 / T0001—T0027 | 27 | 怀疑 / Suspicion |
| 000016 | P0001—P0028 / T0001—T0028 | 28 | 弟子 / A Disciple |
| 000017 | P0001—P0032 / T0001—T0032 | 32 | 修仙 / Cultivation toward Immortality |
| 000018 | P0001—P0029 / T0001—T0029 | 29 | 葫芦 / The Gourd |
| 000019 | P0001—P0034 / T0001—T0034 | 34 | 逐门 / Turned Out |
| 000020 | P0001—P0032 / T0001—T0032 | 32 | 九云 / Nine Clouds |
| 000021 | P0001—P0033 / T0001—T0033 | 33 | 夺灵 / Spirit-Seizing |
| 000022 | P0001—P0031 / T0001—T0031 | 31 | 散功 / Dissipation of Cultivation |
| 000023 | P0001—P0035 / T0001—T0035 | 35 | 十云 / Ten Clouds |
| 000024 | P0001—P0039 / T0001—T0039 | 39 | 修炼 / Cultivation |
| 000025 | P0001—P0033 / T0001—T0033 | 33 | 凝气 / Qi Condensation |
| 000026 | P0001—P0033 / T0001—T0033 | 33 | 歹意 / Malice |
| 000027 | P0001—P0033 / T0001—T0033 | 33 | 来访 / A Visitor |
| 000028 | P0001—P0033 / T0001—T0033 | 33 | 杂务 / General Duties |
| 合计 | 14 单元，452 唯一源段/452 目标段 | 452 | 14 对题，全部支持保留 |

每行所有 zh_critical 与 en 已完整双语阅读；所有 14 项完整 unit notes、14 个完整源 unit 元数据记录亦实际读取。目标段无另行 segment notes 字段，不把字段不存在冒称读过额外注。六处源 patch 标识跟随生成 critical 阅读，不新批准或改写 patch。

## 实际阅读过程

双语显示/阅读窗口依次为 SU15—16（55 段，同时前邻）、17—18（61）、19—20（66）、21—22（64）、23—24（74）、25—26（66）、27—28（66，同时后邻），合计 452。每次取完整源段、完整目标段、题和 notes，不只显示搜索关键词片段。没有以英文推回中文，也没有把 source_line 当物理文件行号。

之后独立按 SU 顺序完整顺读纯英语：15—18 共 116 段；19—22 共 130 段；23—25 共 107 段；26—28 共 99 段，共 452。各章题随该遍再读；四个显示窗口不改变段落次序。没有摘要代读或未补的输出截断。SU17P2 的完整源/目标另外准确重读一次以钉住 finding 锚；终稿核述另重看 SU21P20—33 中文与 SU20 后继完整说明，确认托盘数量和术语。上述重复不扩大分母。

额外双语邻读合计 8 段，不计 452：

- SU14P30—33 / T30—33：喊渴、卧房异状及 SU15 遮掩的前提。读取当前已安装目标，SHA `AACD3926356F5AAC5AA5595B7C6980981E0F780FDE07F8B15362A0857B8F4313`；不把旧整件身份套上当前文本，也不重做 SU1—14 A。
- SU29P1—4 / T1—4：乞求与兄弟互相维护、他人的质疑；当前整件 SHA `A14F01EB4F982FB46FD6E03F87927620C99C9D43968BF569EAE64F54EFDC9068`。不声称读过该章其余段或该章已有 M6 C/A。
- 两邻章显示的题、完整 notes 和源 metadata 实际读过；只作接口边界，不计本片 14 题/notes。

## 当前 P、旧必要原件和规则的实际消费

1. 当前 P `data/editorial/m6/v01/read-015-028-20261106/job-01/` 的 producer-reading、changes、input-locks、output-locks 四件全文读完并核准确身份。其首条 stdout thread.started 事件亦实际选取读取，用于 P 真实身份核对，不把运行日志其他内容当文学输入。候选 changes 为空，不镜像 14 章。当前目标全部与 P target_bases SHA/bytes 相等；本 C 没有执行 Git，明确 edb8cca Git 边由 P 原件保留。
2. `data/editorial/m5/local-20261028/v01-eight/volume-producer-reference-correction.md` 全文读；只校参考总数字而非重做旧稿。其保留的 `volume-producer-dossier.md` 本次实际读物理行 1—26、36—44、68—146：责任、II.2、III—IV 和 V—VI 的相关证据/限度；不是整卷 dossier 全部正文的新通读。未据此声称重新读 48 单元/1701 段。
3. `data/editorial/m5/local-20261022/v01/original-evidence/m3-final-four-repairs-c-20261018/production-notes.md` 实读行 1—21、65—69、87—157：通用条件、SU11—20/SU21—30 相关准备、完整 SU15—28 各节。邻近显示的其他章标题不算新读正文。保留历史等待状态原字节，但适用结论由下述准确后继覆盖；不复建其旧 build 位置。
4. `data/editorial/m5/local-20261025/early-new16-next/original-evidence/m3-final-four-repairs-c-20261018/production-notes-SU020.md`、同目录 `production-notes-SU026.md` 均全文实读。Fire Court/明日香及引力/御物、俗语声源等实际用法对本片全文核过。
5. `data/editorial/m5/local-20261022/v01/original-evidence/m3-final-four-repairs-c-20261018/units/SU-000021.author-successor.json` 在保留原件实读 notes 与 T6/T7/T9，整件 SHA/bytes 与当前 SU21 相同；全章则由当前目标完整读。不是只读三处就签全章。
6. 本 C 为后邻追加完整读取 `data/editorial/m5/local-20261025/early-new16-29-31/original-evidence/m3-final-four-repairs-c-20261018/production-notes-SU029.md`，只消费本次 P1—4 所需名字/兄弟自辩条件。读完说明不等于读完该章实际小说。
7. AGENTS、本职 `docs/workflow/translation-production.md`、`docs/editorial/translation-style-guide.md`、`docs/editorial/taste-profile.md` 四件继承本 canonical 身份此前完整阅读；本次核 bytes/SHA 相同并局部复看适用声源/风格原则。不冒称本轮全文新读，不读整执行 entry 或其他角色 backlog。

以上旧原件的实际作者、C/A、准用条件与未决限度保留原处。本轮不是新做中文背景调查、重新接受命名，或以域原件说明替代本轮实际小说阅读。必要直接文件总数 33，逐件 bytes/SHA 和读取边界在 input-locks；当前 P 输出锁也作为直接输入，不只锁三个正文件。另首条身份事件按选择内容锁，不把不必要的整份运行日志加入输入。文件哈希覆盖整件只是内容身份，不声称全读所有大文件或旧整卷。

## 限度、处分与确认

本轮对 452 段负责。唯一新增必修为 SU17P2 句末 Sun Dazhu 的呼语式落点，完整独立理由在 counter-review；451 段无新增必修、14 题/全部 notes 保留。SU16P8 低沉音色的局部缩减记录为可取语气备选，不强制返修；源面时长、云字异常与既有 mandatory notes 不猜修。M5 接受、旧命名/文化实际链沿有效结论继承，不当作 M6 已审；本片未发生需整条上游重开的冲突。

未写正式 unit、中文源、旧锁、status、收据、Git 或远端；未做全库 QA/阶段 freeze。此处只冻结本 C 四件证据。未声称相邻单元、整 TR-V01 或整个 M6 完成。本人确认以上新读、重复读与继承范围准确，冻结后交根并停。
