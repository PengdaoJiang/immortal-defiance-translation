# SU165–172 独立最终 A：本人实际阅读范围

实际 A：`/root/integrate_optimized_mainline/adjudicate_v03_165_172`。固定输入 Git：`46a33d67b2a2444e7cebed175353771aea69dccd`。本记录只证明本人在本任务内实际完成的阅读，不把 P/C 的阅读转署为自己的阅读，不把取到的整个文件等同于全文文学认可。

## 实际输入与唯一候选

先核准并完整阅读实际 P 的四件：producer-reading.md、changes.json、input-locks.json、output-locks.json；实际 C 的四件：counter-review.md、reading-scope.md、input-locks.json、output-locks.json。P 根为 4099 bytes / 45895d10364d586081e0979b4e1a7c36624916f2624e5cfda8f68577ff3d93bd；C 根为 4309 bytes / 63fbb11b975e22c1e4107cfed9a7a6b667dbd20c771a214ff1c6cc7798340bea。23 个 changes 的整段 before、after、中文、来源锚点、理由与文化代价均实际读过。完整判断文件分段输出，最初被截断的部分另行补足；没有把截断输出记作全文。

本人审的是固定快照八个完整 target base 与 P changes.json 中 `/changes/0` 至 `/changes/22` 的 exact after 叠合而成的一个候选。保留段仍为该固定 base 的 en，没有第二个全文候选、隐含修辞润色或新增第24处改文。C 的替代句只用于比较，没有写入候选。

## 第一轮：完整双语

通过 `mainline_bridge.Snapshot(R, fixed_commit, index, index_SHA)` 与 `scoped_source.read` 取得有界、已认证的 critical source。外部 index 为 R 父目录的 pinned-source-index-v2.json，539241 bytes，SHA256 9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca。source_line 是原始基线文本行号，不能当 JSONL 行号。

本人逐段实际阅读全部中文 critical 与完整候选英语，分批如下：

- SU165：P1–40、P41–90、P91–142，共142段。
- SU166：P1–48、P49–96、P97–143，共143段。
- SU167：P1–51、P52–102，共102段。
- SU168：P1–46、P47–92，共92段。
- SU169：P1–52、P53–104，共104段。
- SU170：P1–50、P51–99，共99段。
- SU171：P1–50，共50段。
- SU172：P1–37、P38–73，共73段。

合计805段，无抽样、无跳过保留段。每段全部非 en 字段同时显示；八个文件的全部上层字段、source unit 标题/摘要字段与完整 notes 值亦已查看。没有凭字符串命中数、P/C 同意数或机械校验代替这些阅读。

## 第二轮：另一次完整连续英语

双语轮完成后，重新只输出候选英语，按 SU165 P1–142、SU166 P1–143、SU167 P1–102、SU168 P1–92、SU169 P1–104、SU170 P1–99、SU171 P1–50、SU172 P1–73 的顺序，实际完整读了另一次805段。不是第一轮中文旁英语的重复计数。最后 SU171、172 在同一输出连续呈现，完整无截断。

此后另读 SU170 P36–40 两个完整上下文版本：一版原候选 P38，一版只为阅读比较将 C 提出的第二句放回。原句的 they／past perfect 能回接同次碰撞，C 句更直白但不能因此自动成为新文本。最终保留原 P38，具体取舍见 adjudication.md。

## 八题、完整 notes 状态与两侧实际接口

八题全部实际读过并保留：The Ancient Emperor's Misfortune；The Restrictions Erupt；Ancient God Tusi；The Strange Turn Begins；The Yao-God Blood Sea；The Master of the Blood Sea；Outside the Sea of Qi；Ancient God Inheritance (I)。

八个顶层 notes 均存在且是非空字符串。SU165–171 完整值指向 data/editorial/m5/local-20261028/v03-164-171/production-notes.md；SU172 完整值指向 data/editorial/m5/local-20261028/v03-172-179/production-notes.md。805个 segment 全部没有 notes 字段，null／空值／非空值均为0。本 A 不增加、删除或改写任何 notes。

左侧实际双语接口为 SU164 P90–99，共10段；右侧为 SU173 P1–12，共12段。两侧上层元数据、标题、notes 值亦实际查看。源码按所选 unit 的有界块获取，因此取到邻章其余源码不等于实际阅读或认可邻章其余段。没有把接口升级成 SU164/SU173 全章认可。

## 必要原准件与所继承的责任边界

本人全文阅读 AGENTS.md、optimized-translation.md、taste-profile.md、translation-style-guide.md、data/governance/schema.md、combined-adjudication.md，以及两个 combined-A 示例。示例仅说明格式，不提供文学结论。scoped_source.py 全文及 mainline_bridge.py 的 Snapshot、相关读取/prepare 接口已读；没有声称读完所有 installer。combined_adjudication.py 仅阅读角色/direct-input 行身份检查及候选选择的相关段，不运行安装或 QA。

以下原准件实际范围明确如下，精确路径/字节/SHA 见 input-locks.json：

1. M5 v03-164-171 production-notes.md：完整累计文件，包括八章记录、local-issues 收口；最初 SU171 尾部截断，已补读至文件结尾。172–179 production-notes.md：头部及 SU172、SU173 两节全文；后续章不作为本片判断依据。
2. local-issues-01 和 local-issues-02 两份实际 adjudication.md：全文。前者保留称号、塔的两种词序、Yi'er、执念、Primordial-Infant Transformation Stage、香时与非字面地狱等实际限界；后者保留171P16/27/29及章题的明确 owner、旧 AP02/CV6 不可移植和具有正当文学依据的 Ocean of Breath 等竞争。
3. 已装157–164的 installation 文、实际 A 的 adjudication、reading-scope、output-lock：四件全文。原162P57当前保留已闭合，杜甫《蜀相》的文化出处、损失与 Alas 等合法竞争继续存在；没有重新阅读/签认前片全部624段，也未展开前片旧 P/C 链。
4. 当前0079 producer.reading 的 document/item_records 0、4、5、25及其有效记录、selection、promotion、设计、链与 use-asset 指向；当前 A 对应 item_adjudications 0、4、5、25及责任字段。SPECIES 对应 item9，OTHER 对应 item1，范围同理。纯 aggregate hash 数组不是文学文字，未逐条重读；所有 A 的 input_lock、actual_reading_scope、effective_family_chain_index 未作递归重审。曾截断的0079 item0 promotion 已另行完整补读。
5. M3-N2N4-0079-20261011-remaining/adjudication.md、0079.rework-01-20261013/original-P-producer-rework.md：全文。保留境阶 Elixir Formation、具身实体 Primordial Infant 及169P97现行修订来源的具体边界，不继承无关未来 carrier 的全部判断。
6. M3-species-20261007-complete/adjudication.md：全文；producer-inherited.md 实际读第9、91、93、95、97、99–111行；decisions-inherited.md 实际读第15–23行，尤其 NOM-000203 完整行。没有借“魔”字通杀 demon：servant fiend、夸称/辱称、神话/专名、假设性成长和尚未完成的吞噬条件分别处理。没有声称读 P 的所有更晚导航段。
7. M3-other-20261007-complete/adjudication.md：全文；实体 golden core 与有文化价值的 Golden Elixir 竞争及非全局禁令一并保留。
8. 当前 PLACES.m5-three-existing producer.reading 的相关元数据、作者确认/限制及 item14/15 明确历史原件指向；当前 PLACES A 的 item_adjudications14/15及相关 A 责任字段；M3-places-20261011-delegated-final/adjudication.md 全文。旧审批时间、当时待办不是本片的自动新 hold，也不是未分星国的理由。
9. M5-local-naming-20261024/tianmo-sanren/english/adjudication/adjudication.md：全文。继承 Heavenly Demon Recluse 的实际完整载体和限界，保留 Mara／Deva-Mara／Heavenly Devil／Tianmo 等合法文化竞争，不推断一般 demon/fiend 神学禁令。

只有两个明确历史 Git/path 范围，均在 Git 340d9c4e502b9ae3a60f0f9593f50b4d82941674：PLACES producer-C7CB673C39D4.json 的 item_records14/15，完整意义、候选、选择、层级关系、promotion、projection、有效链与 use-asset 指向，除聚合哈希数组；初次 item14 截断，已将该记录完整另行读完。SPECIES actual-use-current.jsonl 只读完整物理行1189，即 current_projection record665／SU167P60。本人没有读 P 所列其他六个历史实际用例，也不作相应冒领。历史整件字节身份经验证，不等于历史全文文学阅读；没有递归展开所指的所有旧资产。

## 有界核对与退出范围

本人核对 P/C 四件各自精确输出锁，23条 unique path/pointer、逐条 base/before、source ID、TID、critical hash、source_line、patch IDs、before/after UTF-8 SHA；另核对全部805个 paragraph-ID/TID绑定、八个 source unit critical hash、段落数、notes缺席状态、完整上层/非 en 字段不变，以及23改/782保留。辅助校验中一次把不存在的 segment hash 字段当字段名，立即改为实际 schema 的 unit hash 与 source ID 绑定后重做，未改任何输入或文学结论。

固定输入未变。写作期 HEAD 已前移到 8dbefc73279dad813d6bf464df72ac9d39f8a68d；仅作差异路径导航，变化在其他片 P/C 域，不阅读其正文。50个本片选择的当前非 source 路径逐一与固定快照、当前 HEAD 和工作树核同；两个 admitted source 与 source guards 只核 exact Git blob，不重新全源读取/哈希。没有 cold、全库、全源 QA，也没有重建 source index。

完成本域 adjudication.md、reading-scope.md、input-locks.json 后，本人将三件从头至尾完整回读，核定身份/范围/判断后才首次生成 output-locks.json。首次冻结后的三件内容由根锁绑定，不修改既有冻结 P/C。只写本 A 域；父线程负责正式接收、安装和 ID，本人不宣布 V03 或 M6 通过，不进入 M7。
