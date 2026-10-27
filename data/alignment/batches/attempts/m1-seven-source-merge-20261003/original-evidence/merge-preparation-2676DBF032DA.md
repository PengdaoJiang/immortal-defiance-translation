# 七组已裁 M1：受控合并准备

本份仅准备，不实施、不再裁文学。七组锁定 P/C/A 的有限修复方向均已接受；按实际载荷核得 **25 改行、32 替字、1 删字，18 改文 scope、9 改文批**。两项 preserve-unresolvable 继续有效，不能被改字或合并统计消去。本份及机器 proposal 均不是 accepted，也不是 M1/M2 放行。

本次执行身份由宿主从本次 `thread.started.thread_id` 附入；没有使用 owner、环境 ID 或历史 /root 身份代签。本稿没有收据。机器 proposal 的 prepared_by_task_id=null 是身份待宿主绑定，不是生产责任豁免；所有旧 task_id 只引用原链。

## 前态与可复验输入

2026-10-03 对实际文件复验。根为 .。以下摘要均为文件原始字节；整行摘要另为 UTF-8、不含行结束符。

| 文件 | 前态 SHA-256 |
| --- | --- |
| 仙逆.txt | 0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3 |
| build/zh-critical.txt | AF04770D092587E455FE8B4D0A1D286EBC73A8B9312AC3E03337B3EB11FA9A46 |
| build/manifests/paragraphs.jsonl | 11C2D4AC49306A2A6BD43838D88DB741D9DFB4E6C5B6F540377870FC3090E75C |
| build/manifests/source-units.jsonl | 49FD153FA8C0647812DC5FE9B2306990DAD344F9F32B5DA8DAD8A2C6831455AE |
| data/alignment/zh-review.tsv | 3BE1B8C7D8D9FA4BEF887D89329E237493EA2B9470DD6F156CDC60E9EECC6582 |
| data/editorial/patches.json | D12ACAF61DE97180FD5F20DA21E71BAD45176F95C025B7D6D05B23EE68312FBE |
| data/editorial/issues.tsv | 534A7677D37F1C25AABA7D58D1C07B260E02EEFA68482FA5B52BCA29E076B56B |
| data/editorial/issue-scopes.tsv | CC00DB4D12F9995660B2F2D3118E6DB2BEA35D0DB3985A242A6E789782D5A6F5 |
| data/editorial/typo-candidates.tsv | F141003D6ED2999CB58BA0DE817C4EAF4BC471F2E6C5D33F21391E5EA4E87FA3 |
| data/governance/task-receipts.tsv | 6F45242A8EF62D30E163EB40056C0359103D5650511616FD9F3E69E371858CEB |
| data/editorial/gate.json | F1E9741F42C929CB6DE4810E6C4C81184F2F95AA8AB3D61414EF63E7A53E8CBD |
| scripts/novel_pipeline.py | 1D2987A0578453B521A06812525E2A1A542F268A9EE82D823197FA08864000C6 |

全部具体锁、bytes、七组载荷 C、每条 JSON Pointer、旧/新完整行、行摘要、精确 Unicode 差异及 182 批前态见 [merge-proposal.json](merge-proposal.json)。它从已锁输入提取，不是直接可导入正式 patch/receipt 的文件：formal ID 仍空，建议 ID 明写 not_assigned，patch_template.status 仍 proposed。主任务须再核无重号后分配实际 ID；准备时建议 ID 均未占用。

七组 adjudication 文件锁：

| 前缀（均在 data/nomenclature/discovery/，后缀 .adjudication.md） | 实际 SHA-256 |
| --- | --- |
| r1-20260919-terminal-two-m1 | D2C7ADAB40BE87A761A5C7B6815E51490DC4BFDF478B80A8F569904B9DA939EC |
| r1-20260919-yewuyou-m1-repair | 3C1C4EF176F6CE28B328835498BE4F08D12949A5D3E56164613BA1B580C5A1CD |
| r1-20260919-zhan-kong-xing-m1 | A4C7158C47D93DF586F5C7FFF12D3A12A2D56E9673903B19408657CDC9E58100 |
| r1-20260919-ghost-three-m1 | 5C29949CE8F4995E201D47779CD9320F7B36866E6167D1052DAE3791836C5678 |
| r1-20260919-azure-dragon-dream-two-m1 | 88AC4C5F5092C7151807847BE3938A815259CE64F1C8C96AB95BC621251E12F2 |
| r1-20260919-naming-three-m1 | 6D143D58BA3F282D33D8C647C0169E3C5DBE1B283168EEF138B6352BF0249B95 |
| r1-20260920-lianhun-one-m1 | 17C8295C702410735D630E444611C9923DFCBCB94392F2DC4F9876797DD7C059 |

已逐组核实际 P MD/P JSON/C MD 字节锁与 A 内明示锁相符；P 文件锁亦与 C 所锁相符，七个接受载荷 canonical 摘要相符。只检查实际受裁载荷，不回用夜/叶旧 alternative，也不执行被否决的反改、别名或全局替换。

六组历史 input_locks 有政策/工具文件漂移，精确路径和双摘要在 proposal 的 authorities[*].input_lock_drifts。涉及 AGENTS、README、route-revision、schema、pipeline；连魂组的 12 锁没有漂移。本次基线、critical、四台账、关键原锚及有效 P/C/A 未漂移。不得声称历史所有输入仍同版，也不得回写旧锁；本次授权、当前 receipt UUID 规则和当前技术实现另明示承接。文学校字载荷没有因这些差异变化。

## 精确接受范围

以下位置包括原行首两全角空格，零基 Unicode 码点。每个目标原行等于指定 immutable baseline 行、manifest diplomatic 和当前 critical，现行该行 patch_ids=[]；目标行无已批准行锚冲突。所有新行全文只从对应锁定 P JSON 提取。

| 段落 ID | baseline 一基行 | 唯一字位变化 | 原 M1 批 |
| --- | ---: | --- | --- |
| SU-000899-P0039 | 56849 | 35：夜→叶；40：夜→叶 | M1-V08-03 |
| SU-000899-P0040 | 56850 | 33：夜→叶 | M1-V08-03 |
| SU-000899-P0041 | 56851 | 27：夜→叶；42：夜→叶；52：夜→叶 | M1-V08-03 |
| SU-000899-P0043 | 56853 | 37：夜→叶 | M1-V08-03 |
| SU-000949-P0031 | 59863 | 18–19：欧阳→一尘 | M1-V08-07 |
| SU-000961-P0031 | 60528 | 11：云→运 | M1-V08-08 |
| SU-000962-P0065 | 60623 | 31：云→运 | M1-V08-08 |
| SU-000971-P0010 | 61129 | 7–8：王林→灵儿 | M1-V08-09 |
| SU-000974-P0001 | 61295 | 45：沉→风 | M1-V08-09 |
| SU-000976-P0040 | 61454 | 112：云→运；126：云→运 | M1-V08-09 |
| SU-000979-P0038 | 61622 | 61–62：风乱→凤栾 | M1-V08-09 |
| SU-000981-P0002 | 61695 | 13：云→运 | M1-V08-09 |
| SU-000981-P0027 | 61720 | 53：云→运 | M1-V08-09 |
| SU-000982-P0056 | 61817 | 62：夜→衣 | M1-V08-09 |
| SU-000988-P0010 | 62137 | 17：连→炼 | M1-V08-10 |
| SU-001055-P0029 | 66117 | 81：沉→风 | M1-V08-16 |
| SU-001055-P0030 | 66118 | 33：沉→风 | M1-V08-16 |
| SU-001055-P0041 | 66129 | 27：沉→风 | M1-V08-16 |
| SU-001056-P0033 | 66174 | 18：沉→风 | M1-V08-16 |
| SU-001056-P0040 | 66181 | 5：沉→风 | M1-V08-16 |
| SU-001061-P0015 | 66426 | 31：沉→风 | M1-V08-16 |
| SU-001190-P0029 | 74107 | 51：空→星；62：空→星 | M1-V09-06 |
| SU-001198-P0002 | 74532 | 13：空→星 | M1-V09-07 |
| SU-001887-P0022 | 115220 | 59：个→删除 | M1-V12-09 |
| SU-001891-P0027 | 115435 | 26：雷→水 | M1-V12-09 |

上述行锚不能换成生成 txt 的物理行号。例如 SU988-P10：baseline L62137；当前 critical 物理 L62138，L62137 实际是 P9。所有 25 条都建议完整 expected + 单元素 replacement 的 replace_line，ledger 根断言 baseline SHA；不使用 replace_global。

13 个已裁问题须沿局部发现键与原链各有去向：11 个修复问题、2 个具体留疑。问题/patch 建议名在 proposal；同一问题的多行共享其 issue，不按 25 行另造 25 个问题。最小新正式表动作是登记问题、必要 scope 链接和 25 个精确 patch；不扩 typo-candidates，不顺改邻字，不重裁现存 typo/repeat 处理。

须组合的约束：

- **949 同行**：只改欧阳→一尘；该行两初一中原样。GM3-M1-THREE-REALMS 继续关联 949P31、951P42；新 949 critical 锚用新行摘要 B51A004E1823E19613C873EB22E93C4F35E33D1AADCBF44EEC5F37833B35C42F，旧证据与原锚保留。不得宣布神识/修为层次解释已经成立。
- **1056 同 scope**：AZ2 的 P33/P40 沉→风，与 GM3-M1-BROTHERS 的 P29/P38 留疑组合；1086P2 原样，二三师弟最终皆亡的既有判断保留，具体死伤路径不补写。不能为两组分别生成互相覆盖的 scope 状态。
- **V08-09 共享批**：971/974 青龙两问和 976/979/981/982 naming 同一次组合重算；V08-08 的 961/962 不漏。无重行，不代表无批级依赖。
- **988 既有修订**：P13/P37 PATCH-GLOBAL-0001、P16 PATCH-GLOBAL-0111 全保留；连→炼不影响句内“就连他”、人口、年数及记忆层次。
- **所有现存 patch 保留**：370 条完整记录、原顺序、状态、expected_occurrences、depends_on 不变；新增行锚追加后仍由管线先行锚、后 ordered global。169 个已批准 global 在这 25 条旧/新行上的目标串总命中量均不变，不能据此跳过实际生成时全账验证。974P36 的0100、1056P31 的0186、962题号 NUM-0005、979P28/43/49 的0131/0103/0072、982P55 的0100另列保全锚。source-unit.patch_ids=[] 只描述题头层，不抵消正文补丁。
- 夜/叶修复不消除 409 知名范围张力；战星野修复保留王林思绪引语、疑似和“尽管没有融合”；终末数字保留能力条件，不把二十九魂齐出写为已发生；黑衣修复不定全书人物身份。各案成因不明也继续按裁定限定。

GM3 两项正式 unresolved-source-condition 应覆盖 SU949/SU951 与 SU1056/SU1086。这四行 M1 最终状态应为 unresolvable，具体问题 status 可记 accepted（接受保留未决），不能标成已修。当前四 scope 前态都是 approved；本份未改变它们。注意现有 validator：unresolvable 行所列每个 issue 都必须以 unresolved-source-condition 关联且为 detected/accepted/open，因此不要把 approved 的校名/道号 repair issue 混入该行 issue_ids；修复通过 repair-applied 关系、patch 证据和 readable dossier 同时保留。其余既有未决也保持。

## 将改哪些正式文件/对象

以下是主任务未来受控合并范围，辅助本次零写入：

| 文件/对象 | 精确动作 |
| --- | --- |
| data/editorial/patches.json | 保全370原记录，仅新增25精确行 patch；正式批准沿七链依据及实施记录，不复制 proposed/null 行为完成态。 |
| data/editorial/issues.tsv | 沿13个局部问题键登记真实稳定问题；11项实施后的修复状态与2项 accepted 留疑分别记录。现存83条不得覆盖。 |
| data/editorial/issue-scopes.tsv | 保全现存关系；改文目标执行后用 repair-applied，必要证据 scope 用 review-context，GM3 四 scope 明示 unresolved-source-condition。 |
| data/editorial/typo-candidates.tsv | **本轮无内容差分**，仍纳入全局输入/门锁，54条旧处置保留。 |
| data/alignment/batches/<182个batch_id>.r1-source-merge-20261003.{production,counter-review,adjudication}.json | 新路径建议逐项列于 proposal；内容锁与文学继承分开，如路径已存在须选新后缀，禁止覆盖历史。 |
| data/governance/task-receipts.tsv | 182 活跃批的546原行只能改 status/notes 为 stale；其他原行保留；追加实际182批新P/C/A，不能改旧 task/input/output/日期。无并发增量且只追加这些链时1737→2283。 |
| data/alignment/zh-review.tsv | 在 accepted 批包/合法迁移后由 m1-assemble 重建2093行，含20个改文或新留疑 scope；未改 scope 继承明确归属和范围，不冒称重新通读。 |
| data/governance/incidents/M1-R1-CONTROLLED-MERGE-SUCCESSOR-20261003.json（建议新名）及其引用的非覆盖历史快照 | 记录完整 registry 生命周期/追加、critical、五项 M1 门锁三态、182批新旧对应和下游差异；保全旧 incident/continuation/successor 字节。 |
| data/editorial/gate.json | 仅在 M1独立QA/后继链有效后受控办理 full_text_alignment_completed 的当前五项锁；M2/M3决策不得由本轮置真，当前其他决策不被本准备改写。 |
| build/zh-critical.txt、build/manifests/、build/reports/、build/search.sqlite3 等 | 未来仅 standard pipeline 从 baseline+patches 生成；不直接编辑。实际生成输出名以 run_build 为准。 |
| M2当前资料 | 此次准备不提出盲改正式表；实际更源后沿现有档案办理必要锚/源状态/语义差异，范围见下文。 |

**182 活跃批逐项迁移，不能只办理九个改文字批。** 当前旧输入与实际前态匹配的只有 M1-V06-07；其余181批已不匹配四台账字节。当前 validate_m1_alignment_batch_artifacts 仍计算 input manifest，却无条件容许它与旧producer不一致；最小字段比较没有承接全局、相邻与段级 manifest 差异证明，不能作为隐式豁免。

推荐保持现行文档的全局合同，用新批包记录本次输入及可信旧判断的继承，并对全部182对应作独立核验和裁定。这里审的是实施、依赖与继承有效性，**不再审批七组已裁校字方向，不新增“汇总文学批准”，不要求第二次通本阅读**。新任务只承担实际迁移/复核，正文、旧理由及原责任仍归旧链。九个改文字批之外，SU1086 的 V08-18 有状态变动；相邻、review-context 与实际跨章依赖也逐项检查，不能把20个scope当全部依赖。

保存旧P/C/A、收据、已存在历史manifest及本次合并前的实际manifest全文。检索 data/alignment 未找到独立保存的旧 input manifest 文件，旧 producer 多为仅锁摘要；不得拿当前重算manifest冒充原历史输入。原摘要及原工件仍保留，缺失的旧manifest正文如实标记，后继对当下输入和继承范围负责。proposal 的 legacy_locked_input 与 actual_premerge_input 是两个不同字段。

## 现成入口与最小兼容差分

patch ledger 不需要新转换器：validate_patch_ledger/apply_patches 已支持上述 replace_line，segment_corpus/run_build 负责生成。chinese_alignment_scope_evidence、chinese_alignment_batch_input_manifest、governed_subject_sha256 和 chinese_alignment_batch_subject_sha256 负责当前锚/subject；m1-assemble 负责2093行原子组装。不得手写另一份“同义”critical。

[minimum-technical-diff.patch](minimum-technical-diff.patch) 是 **供主任务审的未实施建议**：恢复 current input manifest 必须相符的失败保护，保留全部现有 scope/链检查。建议代码已仅在内存 AST 解析；没有修改脚本或运行它的新版。它会暴露当前181批差异，必须与明确182批继承迁移一起安排，不应单独应用后虚称 M1恢复。若主任务选择经过真实独立审查的局部依赖合同，应另有完整旧/新manifest映射和经过验证的入口；本份不假定这种入口已经存在。

receipts-assemble 是 append-only，不支持旧546行 lifecycle，也不保证每批唯一当前 accepted；因此不能仅运行它接新收据。m1-assemble 又要求每批恰一 accepted，不能在旧新两链同时活跃时直接运行。主任务应在候选镜像中形成完整 registry 候选、用既有验证函数检验，再以既有 _atomic_replace_file_set 进行受控单写入及失败恢复；不改通用 receipt 命令来覆盖既有 ID。当前没有 m1-repair-assemble CLI，不虚构命令。

旧 M2 恢复继任也不能直接续跑：除 registry/critical 更源会破坏固定前态，**其 M0 文件锁中的 schema 与 route-revision 在本次准备之前已漂移**（双摘要见 proposal）。旧函数锁1737行/固定bytes，reverse只允许指定3 lifecycle+3 append；继承器还固定原AF critical、14个活跃M1后继/42 stale、五项锁差异及2190错误摘要。仅刷新这些hash或改旧json会毁掉历史边界。原14链在182新迁移后转为历史，不得为兼容旧检查恢复成活跃。

[recovery-successor.proposal.json](recovery-successor.proposal.json) 给出必要最小路由建议及 exact transition 合同，**不是已有可执行恢复器**：在原 helper 旁加受固定新manifest路径/摘要约束的后继适配，旧分支不变；先可逆恢复并验证原继任及原M0证据，再核当前新链、新源、五门锁与实际M2差异。历史2190/error digest、泄露 bundle、139 N0/167 N1等只作原恢复边界，不改成新全范围计数。schema/route 的现行变化须有独立可追踪后继依据，不能伪挂旧M0作者，也不把该技术处理当七组校字再裁。

最小代码缺口未办理、受控新manifest尚无实测新hash之前，不列“调用旧 successor 的 M2 repair 命令”为成功路径。该缺口是主任务可继续施工的具体输入，不是要求用户劳动或另设批准层。

## 主任务实施顺序与可逆恢复

1. **再核前态、保全历史**：比较 proposal 中原始字节锁及七链，确认无在途正式单写入。按实际前态完整保存四台账、zh-review、registry、gate、当前 critical/manifests、182原批包、所有被继承 input 锁；原M2事故三件原字节不动。若正式输入或源变，先有界重定位，不能按本稿旧锚强合。
2. **建立候选镜像**：由主任务在新独占 build staging 下准备实际文件镜像和恢复档。此仓库已有大量未提交工作，不能以 HEAD/worktree 默认内容代替当前前态；脚本的 ROOT 来自 __file__，仅换 cwd 不会隔离生产根。基线复制件仍须原SHA，只读使用，绝不碰桌面来源。
3. **准备受控输入**：先登记/去重13问题及必要scope关系，再将25行patch实际ID绑定并批准到候选账；370旧patch保持字节对应。保全54 typo 处置。生成候选中文只运行 standard build，核旧/新差分恰等本proposal、无额外行/结构/段ID变化、全部旧patch及global次数保持。
4. **182批继承/执行后继**：冻结候选四台账再生成各批新manifest，保存三态（历史锁、本次合并前、候选后）。对已裁更字/未决作组合映射，未变部分引用原链；新P/C/A分别由真实不同task承担，整批scope集合完整，scope主体及issue关系合法，review/裁定直接核冻结版本。无文件数或抽样批准，亦不虚签全书新阅读。
5. **恢复兼容先就绪**：对比候选registry全行和五锁，形成新的 exact successor。旧M0 policy文件漂移、老M2 diagnostics及实际新源影响分开记录。实现/审查该必要技术差分和新route后再办理正式恢复；不要把新manifest孤立写到正式目录而其实际文件仍旧版。
6. **候选最终QA与原子晋升**：候选registry生命周期关闭原182批，追加真实新链；m1-assemble产生2093行，chinese-qa独立通过后，将候选正式payload用已有文件集事务晋升，核前态hash避免覆盖别人的新append，事后复验。M1门锁同时指向实际新五文件及合法后继，其他门不能从此自动变真。M2另按实际上游差异与其独立接受链续作。
7. **失败恢复**：正式晋升前失败只丢弃本轮候选，不碰生产。_atomic_replace_file_set有写前字节备份与失败回滚；本次新的继任必须可以逆向删除**精确追加尾段**、复原**明示status/notes**，还原原1737行 registry 的length/SHA及全部正式前态。若晋升后出现新并发写入，不把整份旧registry覆盖回去；先按实际新边界有界重建。不要恢复旧状态行来抹掉已经发生的收据历史；已正式成立的后继若后来失效，应按schema追加/生命周期处置。build从相应受控输入重新生成即可，原baseline不变。

## 验证命令（主任务以后执行，本份没有运行生成/组装）

下列 pipeline 命令须在 **候选镜像自己的脚本路径** 执行；build、chinese-qa、gate、nomenclature-qa 会生成/刷新build报告，不能误称只读，不在当前job执行。

```powershell
python -B scripts/novel_pipeline.py doctor
python -B scripts/novel_pipeline.py build
python -B scripts/novel_pipeline.py m1-assemble
python -B scripts/novel_pipeline.py chinese-qa
python -B scripts/novel_pipeline.py gate
```

候选 registry 及标准 M1 QA 的 Python函数是 validate_task_receipts、validate_chinese_alignment、validate_m1_alignment_batch_artifacts；全部182批必须恰一 accepted，新producer.input等于实际canonicalmanifest，P/C/A与JSON scope集合/新subject一致。额外比较 paragraphs.jsonl：差异ID集合恰为25目标；scope集、卷/题头/paragraph ID/结构签名不变；每条 after hash等于proposal；未改paragraph的文字/hash/patch_ids不变。不只检查“总差字数33”。

恢复完成后，M2依赖检查才可运行：
```powershell
python -B scripts/novel_pipeline.py nomenclature-qa
```
修复装配的 m2-repair-assemble --dry-run 也会生成候选临时工件且需要真实已完成M2链；新兼容route尚未实现/冻结，故本份不提供填有假后继路径/hash的执行命令，不运行原m2_recovery_successor.py冒充新验证。

本次只读验证：25精确锚/新行hash/Unicode差分均通过；七P/C锁、全部182现行M1输出raw hash、三角色互异及链input/output边均核过。全 registry与validate_chinese_alignment的验证遇到 PermissionError：data/nomenclature/batches/M2-N0-PT.counter-review.json 本机拒绝读取；未绕过权限，也未把部分M1核验标成全面QA通过。机器report valid/complete=null，现行2093个终态行只是账本读数，不是重新验收。正式晋升需要主任务在可读取这些锁稿的执行环境复验，不能忽略它。

## M2与TP固定快照的局部后继

源更后，最低明示依赖：terminal NOM-001376来源洲数与能力条件、terminal-tdwx源疑、NOM-001310；夜/叶 NOM-000813/000514及姓名/源状态；战星野 NOM-000841/NAME-000166；鬼眼 NOM-000847/850/854及具体留疑；浮风子 NOM-000865；naming/988 对应现有发现与N0/N1/forms/claims的相关锚。用现有档案连续承接，不建新backlog、不自动合owner、不把异常形升为可靠异名。先定位整个实际依赖字段，数量/确定程度等真正语义变化须有界新链；源字变但论证有效者明确继承，不能仅换hash。

source_read.py 的 SNAPSHOT 是 [historical staging]/data/source/zh-critical.snapshot.txt，DB 为其 registry.sqlite3；本次实际snapshot SHA等于AF critical，sample-design锁也是该版。正式中文更源后，这两个研究输入仍旧版；不要更换外部固定快照/DB，也不要重跑TP3/TP4。该脚本的 --prepare 明确要求snapshot==正式critical==design，届时会不相等，不能为通过断言改旧设计hash。

在427条TP材料中，11条出现改文scope的显式ID；只有 TP-191 与 TP-228直接写到本轮改文paragraph（988P10、1190P29、1198P2）。完整定位清单与旧entry C在proposal。这是字面召回，不是排除范围简写/跨章/语义依赖的证明；终末两处和949留疑等还须在已有交接去向/相关正文中按必要范围补核。保留原冻结材料、535映射判断及33普通处置；在现有施工档案记录源版桥接和必要语义差异，不把旧快照冒充新critical、不追加TP研究审批层或全文二筛。

完成边界：本份仅交上述四个当前job新文件。正式源、台账、收据、registry、gate、代码、锁稿均未改；没有写入/装配/重生成，没有翻译，也没有启动新辅助。

