# H组阶段声明去冗余独立反审

日期：2026-10-04。总意见：**modify，按本C的纠正差分交第三任务裁定；不是已实施或accepted。** 四项中H-01、H-02为accept，H-03、H-04为modify；H-04原先直接改写历史候选manifest的操作明确reject。另修正P保留清单中的一处无效哈希。

P真实task_id：`01a1042b-a404-7fe0-9cde-e681b8ef9d9d`。本C真实task_id：`01a10436-4ea0-7441-9808-f0842db17292`，取自本job的`stdout.jsonl`首条`thread.started.thread_id`，未取owner或继承环境ID。宿主仍以自身记录确定身份；本稿不签receipt、不代第三任务裁定。

## 确切输入、锁与阅读范围

已完整读根`AGENTS.md`、固定说明`data/cli-construction/legacy-assets-20261004.instructions.md`及完整`.scope.json`；现行执行入口仅消费宿主摘入原文，未重读continuation页及其历史。固定说明SHA-256为`D0560FFA23ED2B5532AEA0A94A528431B9996464983C0F9D70982019DAB8EBDB`，scope为`32D3E138B7D3A62F6B4E610C6F57B26C7EF7D34341C5724794252F14866B26B0`。

冻结根为`build/cli-construction/legacy-assets-20261004-inputs`，捕获时间`2026-10-04T07:17:48+08:00`。以下均为相对冻结根的路径，四份完整JSON共25,746字节全部读完，不是只读notes或P摘要。

| 文件 | 字节 | SHA-256，实算吻合scope |
|---|---:|---|
| `data/editorial/gate.json` | 7,988 | `2220EE96D7A8264ACD22E02751E6D805179774E2F73974A7A1A2EE08A9EA86EF` |
| `data/editorial/milestones.json` | 16,377 | `03DDB6FC687453802C1C2180253EAE58F3D26EB42C10B9DAA2B5B9CC2DC32E56` |
| `data/nomenclature/manifest.json` | 762 | `681EC28D97B5B29183D6716CB7EC818AF0E5121AED55ACE5BA053FB984053BC0` |
| `build/staging/m2-repair-20260828-candidate/nomenclature/manifest.json` | 619 | `966F68446D988E10446DFDF1B7842AE50CB3A77C30F9175D7E4707B2D27533D2` |

gate的全部阶段布尔值、八组artifact locks及notes均读；milestones顶层定义和M0—M7的依赖、profile、交付与退出条件均读；两manifest全部字段均读。当前同路径四文件亦只读核哈希，检查时仍等于冻结输入；这不授权把整份快照覆盖回现行文件。

完整读取并复算P的两份锁稿：

- `build/cli-construction/legacy-assets-H-screen-20261004-a/job-01/proposal.md`：`3B9DCB86D368CB864E559205E9471E136E46A5ED466AE7C9C637E609512C4759`。
- 同目录`edits.json`：`0D469F0C4A14CF8466C5034BF4FBDA9FD189C8F776B6DD0D33945C7BDAE99883`。

确切可实施old/new、JSON路径、冻结输入前置哈希及保留字段在本job的[corrected-edits.json](corrected-edits.json)。其SHA-256为`A339B783E17C859DE313454449C483208677C21716B928CF1456A371C88E8EA1`。它替代P的应用差分，不改P原稿。

## 四项逐项判断

### H-01：accept，清空现行gate的notes

路径`data/editorial/gate.json`，键`$.notes`，准确old沿用P已核匹配的整串，new为`""`，不是删除字段。准许清退其中旧M1恢复要求、旧M2全范围反审义务与当前状态混杂的长注。

逐项核其有用信息：M0旧接受链与2026-10-03的M1组合史仍保存在冻结原文及原收据/锁链，不由本次删除宣布重签；M1现在完成与M2/M3未完成分别仍由阶段布尔值和锁表达；既有英译/平台目录禁用仍由根规则、M0退出准则及manifest排除字段表达；本地用途仍有`intended_use_confirmed`及use-scope锁。没有一项需要靠这段反复混写的notes才能维持。旧土遁事项的实质未决不因删除概括句而关闭。

保留整个`$.editorial_decisions`和`$.artifact_locks`，包括M1=true、M2/M3=false、M2现存与prior snapshot锁、M0原milestone锁、M1五锁；不刷新其中任何哈希。`scripts/novel_pipeline.py:11093`起的校验要求notes是字符串，不要求非空。故字段清空在此点合法，但不能把它解释为整个gate已重新通过。

### H-02：accept，移除M2交付清单中的旧N0槽

路径`data/editorial/milestones.json`，键`$.milestones[2].deliverables[5]`；删除唯一元素`data/nomenclature/n0-inventory-coverage.tsv`，不是删除表，也不是把数组元素置为null。应用时必须断言第2索引的`milestone_id`为M2；余下11项保持原顺序。

该表作为历史证据继续保留，旧2093/3298义务不改报完成。M1的`$.milestones[1]`全对象不动，其中自身2,093中文审校范围、有效三任务链、问题及patch、独立QA与接受要求全部保留。M1覆盖与旧N0覆盖不可因为数值同为2093而混为一谈。

P关于deliverables格式校验的描述属实，但不足以证明可单独合并。实际只读确认：`novel_pipeline.py:10254`校验非空字符串数组；`:8683`仍生成旧N0诊断，而`:8689`只在非v2路线把其错误/警告计入当前错误；`:8832`也限定旧覆盖冻结阻断只用于非v2；`:8982`把旧N0覆盖哈希从v2中文接受投影移除。`:7454`保留历史N0表字节相同的事务约束，这是保全历史，不是要求完成旧研究。均不应为去冗余而删除。

因此本项有效撤销新的交付槽，未清空旧表、未取消M1覆盖、未放松正向研究。正式写入须同时满足下述M0兼容条件；只通过deliverables结构校验不够。

### H-03：modify，明确PROJECT的真实审核范围

路径同上，键`$.milestones[2].exit_criteria[3]`。old：

> 全部处置由新PROJECT三任务链反审与裁定；漏输入、结构伪造、自审、文本或来源漂移、未齐必要外源与英语候选不得通过。

采用new：

> 新PROJECT由生产、独立反审和裁定三项互不相同的真实任务身份组成，并如实绑定全输入及实际检查范围；首筛覆盖全部输入，反审覆盖所有拟采用外源结论和实质身份／词形／类别变化，对排除项按风险有限抽查，记录实际查核范围及剩余不确定性，仅在发现具体系统性问题时扩查受影响类别。漏输入、结构伪造、自审、文本或来源漂移、缺少必要外源证据及引入英语候选不得通过。

认可P的主要收窄方向。C补明“互不相同”、实际范围与剩余不确定性、系统性问题才扩查受影响类别，防止“三项身份”被读作同任务兼任，也防止有限查漏再次膨胀成全排除池逐项反审。没有把正向联系或实质合并藏入排除池；复用和新增拟采用结论都必须检查来源支持、小说适用、翻译价值和限制，并沿既有可信链消费，不要求重新制作同一份结论或让旧任务签未来包装。

其余四条M2退出准则原样：全部正式/候选/真实新增与427 TP输入处置，来源及访问日期、采用义和限制，真实历史退出，v2投影正式锁定及M1独立通过后M3消费。无需外源仍为有限判断，不宣称绝无上游来源。M2仍in_progress，文本修改和机械测试均不接收M2。

### H-04：modify，否决改历史manifest，改现行消费入口

**reject原操作**：不得改`build/staging/m2-repair-20260828-candidate/nomenclature/manifest.json`的`$.notes`。P虽保留schema与布尔值，仍会改变该619字节历史见证的整文件哈希，并在20260828候选内倒写20261004/D758新规范。冻结scope本身已锁其原字节，不能以notes不参与语义投影为由豁免历史保全。未在本次局部查看的候选/正式batches中检出这个整文件哈希，不等于证明仓库全域无引用；无需扩大搜索也足以拒绝改写。

**采用替代**：保持旧manifest全部字节；改`data/nomenclature/manifest.json`的`$.notes`。old准确为现行冻结稿中以`2026-10-04 active external-screening v2 route.`开头、以`no M3 release.`结尾的一串，完整old/new已写入纠正JSON。new明确四件事：旧AF047/schema-v1候选的标志和旧N0/M2-N1-0012/候选接受链只属于当时准备，不是现行额外前置；当前读取锁定的实际输入；不得用旧候选目录或旧manifest运行当前装配或重建旧配额；现行装配用新的D758/schema-v2候选及真实PROJECT链，实际正向与身份独立审裁仍须完成。

这不是在无关文档贴一句而让旧路线照跑。只读核到的实际入口如下：

- `data/nomenclature/input-dispositions.json`，哈希`76E55E993BD738B6B6E6D27EA8D05618A869E8CC9A5D03BC326E66F28D553548`，`$.input_locks[1]`锁的是旧候选`items.tsv`的`A47C164C…B7048`，不含旧manifest。`novel_pipeline.py:7032`及`:7114`按这些确切输入构造池，而非读取旧候选notes来复活义务。
- `novel_pipeline.py:7068`仅在schema_version=2且acceptance_profile=`zh-external-screening-v2`时判v2；`:15914`在`m2-repair-assemble`入口提前分流至`_assemble_m2_external_repair`，不进入后面的v1恢复分支。改notes不能把旧schema-v1候选改成v2，故新说明必须同时限定实际候选目录选择；这一步属于现有装配，不新建架构。
- `novel_pipeline.py:8883`的manifest中文语义投影不含notes；保留当前manifest其余字段，特别是D758、三项false、profile、完整screening_evidence路径/哈希。不借notes改布尔值，也不更新旧M3 manifest锁。
- 历史`prepare_candidate.py:3835`还会生成原候选notes。本C不改或运行这个历史重建脚本，现行消费说明明确不调用它补旧配额；不能靠改一次旧产物声称清退已生效。

如果根任务的其他兼容工作发现或正在解除旧档案阻断v2问题，按其实际受审差分处理；本C未读取其未交稿、未复制实现，也不预先宣称已解决。这里已核的manifest路由不需要额外开发。

## 保留M3范围与实际疑点

`$.milestones[3]`全对象原样：依赖M1/M2分别通过；覆盖全部active对象及实际称名用法的N2—N4、词族/别名和前后用法、跨族一致性、专业英语对应与拼音结构、canonical promotion、独立接受及QA。根规则要求的生产→独立双语反审→裁定三项互异真实任务仍适用，不可把现有文字中“accepted dossier”降为机器生成即批准。本次不研究或批准任何英语名称。

局部回查`data/editorial/m3-english-naming-snapshot.json`仍为stale，明确77次自动合成接受已判rework-required；本C不恢复其接受，也不规定必须照旧重跑77批。五项challenge中真实未解错锚及土遁owner问题继续按其对当前含义/称名的影响处置，不变成“再完成五份”的机械配额。本任务未展开五项底层档案，未声称逐项已复核或解决。

另核当前input-dispositions所引用的历史`m2-chinese-nomenclature-snapshot-E32D51DD6AABAD758811C1184CD7CFA0253AC7C8406CC56917D1B3D4AF4F7504.json`，仍为stale，记录土遁owner/variant重新打开的事实；保持该历史原字节。P把该问题概称M3下游事项不应被解释为一律延后：若仍有具体中文含义/owner冲突影响本次M2采用，只作必要局部修复；若已由后出有效链处置，按该链消费，不重复回开。清理本身既不关闭问题，也不恢复旧全池义务。

## 必要的具体兼容条件

这是P漏报的合并依赖，不改变上述文字判断，也不是另开文学阶段：当前M0依赖精确的milestones兼容见证。

只读代码版本`scripts/novel_pipeline.py` SHA-256=`3DB91D5A904DC1CF00655EF8EC4A12D74A75C9B1FDF2D529A1626EB6DC8B0E71`；`scripts/m2_recovery_successor.py`=`3D7CDFCCB8725CE4AB3C9D24EAE6BAC7D4B679BD6513005C2B963B596C1CC136`。前者`:11215`的M0历史milestone锁兼容与`:7468`的v2正式装配都调用后者`m0_external_route_compatibility`。

该函数`:223`起的现有policy_predecessor分支仅允许AGENTS差分，`:231`保护current_payload，`:238`要求非AGENTS transition完全等于旧值；`:270`校验文件实际哈希。当前`data/governance/incidents/M0-M2-EXTERNAL-COMPATIBILITY-20261003.json`（本次只读SHA-256=`6625A7810B50E6BB4AA2FECB789DC8826AA6B67D27A65BBBF30C8E6B9CA846A1`）中`$.file_transitions[1].after_sha256`和`$.current_payload.milestone_contract_sha256`仍锁`03DDB6FC…32E56`。

所以：只应用H-02/H-03会漂移；只刷新这两个哈希又会撞上“仅AGENTS”限定。最小兼容必须保留当前证明及旧P/C原锁，承接本次已审的两个milestone字段变化，使用确切前后版本及真实新技术审查证据，限定只消费最终裁定的差分，并保持其他阶段、DAG、M1、旧receipt身份及`new_literary_acceptance:false`。不可删除哈希/前驱校验、让旧任务给新结果签字，或把M0 gate原历史锁改成新哈希了事。

根任务已有v2兼容P；本C仅交出上述具体依赖，是否由该P包含须看其最终锁稿和独立审核，不预判其已支持H。合并时若另有A/B组必要差分，应在同一受控兼容结果中准确列明实际范围；不得拿本H反审泛授权其他字段。未完成必要兼容及标准验证前，不能报告H-02/H-03已正式实施。本任务不写兼容代码、gate、manifest、正式表或receipt。

## 机械可应用性、自查与冻结

P四个proposal的old与冻结文件均精确匹配；但是P的`$.explicit_no_change[1].input_sha256`为59字符错误值`03DDB6FC687453802C1C2180253EAE58F3D26FCB9DAA2B5B9CC2DC32E56`，不是有效SHA-256。本C纠正清单将其恢复为上述64字符实测值；P的H-02/H-03本体input_sha256原本正确。未改P。

完成只在内存中的字节片段试应用：四操作均唯一匹配old，四份结果均能解析为JSON，37处明确保留选择器逐一一致，语义变化仅限声明的四处；三个现行文件会变，历史候选manifest完全不变。M2交付从12项变11项，退出准则仍5项；M1及M3、所有阶段布尔值、gate锁、screening_evidence均保持。未创建正式候选、未运行写入型管线或全仓重建；此检查只证明可应用性，不证明文学通过或M0兼容完成。

按冻结文件原换行及非目标字节保留的内存结果哈希，仅供机械复核，不作为正式新锁：gate=`78E7A3D7A047C2770A98DCD5D1FC01A6EAFF9392F002E78F786061E23931E097`；milestones=`02FB84EECA8E66A5D1DF557BFDB89D310086F77E5E2379C27BDA66E79CD54B1E`；现行manifest=`4D4A877748DA406671A389526323F7A65CA1806E477EC6A0C96029C6197E7D39`。有后来并行差分时，按确切键与old值重新核对并保留后来实况，禁止覆盖整文件。

本C全部拟采改动均已逐项独立判断，四文件粗筛及全部保留字段审核完成。未外查、未读小说、未重做TP/N0、未派辅助、未改输入/他人稿/宿主管理文件。本稿及纠正JSON经自查后作为同次交稿冻结，不在冻结后续写。最终处置与正式接收由第三真实任务完成。
