# C 实际阅读范围与候选契约

身份：`/root/integrate_optimized_mainline/review_v04_201_208`。日期：2026-11-09。
固定工作快照：`2dc14fd65a4ffaef07b53bbef02ccd6a115ec058`。本文记录实际阅读，不把哈希检查、P声明或继承项计为我本轮全文重读。

## 准确候选

P 原件根为 `data/editorial/m6/v04/read-201-208-20261106/job-01/`。完整读其 producer-reading.md、changes.json、input-locks.json、output-locks.json。候选为 input-locks 的八份准确正文基线加 changes 的16个完整 after；其余508段 en、8题、8个unit notes与其他字段不变。没有把 P 理由当作我读过正文的证据，也没有落地候选整章副本。

八正文均实际逐字节哈希匹配 P 锁。P记录其旧布局 revision `edb8cca217b424e02b647f79716cbddfaba9e7fc`；我直接 git show 旧提交旧路径时路径不存在，不记为成功，不沿此重建树。当前准确基线与 P 锁同一性已独立核实，足以界定本轮受审候选；不新证明该历史 Git 断言。`676cd0d2361d45efea7d6967ba5e46fd247fc569`仅为P所载已接受M5历史身份。

## 两轮完整正文阅读

| 单元 | 第一轮中文critical＋完整候选英语 | 第二轮仅完整候选英语 | 章题、unit notes、segment.notes |
|---|---|---|---|
| SU201 | P1—52全部，52段 | P1—52全部 | 八题之一；unit notes完整；52个缺键 |
| SU202 | P1—31全部，31段 | P1—31全部 | 题、unit notes完整；31个缺键 |
| SU203 | P1—69全部，69段 | P1—69全部 | 题、unit notes完整；69个缺键 |
| SU204 | P1—67全部，67段 | P1—67全部 | 题、unit notes完整；67个缺键 |
| SU205 | P1—47全部，47段 | P1—47全部 | 题、unit notes完整；47个缺键 |
| SU206 | P1—51全部，51段 | P1—51全部 | 题、unit notes完整；51个缺键 |
| SU207 | P1—100全部，100段 | P1—100全部 | 题、unit notes完整；100个缺键 |
| SU208 | P1—107全部，107段 | P1—107全部 | 题、unit notes完整；107个缺键 |

合计524段，16新改＋508未改。第一轮同时检查意义、施受、声源、条件、披露与名字文化；第二轮只输出完整候选英语，按201—202／203—204／205—206／207／208连续读完，不靠跳读改句代替。每个单元其他元数据与一对一源段关联均核对。最终C支持16条新改及507未改；仅未改202P11局部返P。章题与notes键处理均支持不变。

第一轮组合输出曾截断，明确补读了205P44—47、206P1—5；P报告与若干领域说明的被截尾部分也另行打印补全，尤其207P35—94的P范围记述、196—204适用说明、206P35原A和species语义字段。没有将截断不可见内容登记为已读。第二轮英语的五个输出块均完整显示到其终点。

## 源定位

只从现有 critical JSONL 按稳定ID取源：
- `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`：524个受审段及下述8个接口段。
- `data/source/history/source-units-8E0A7047DCB2.jsonl`：SU201—208完整unit记录；200与209定位元数据。

使用现有 `scripts/optimized_translation/scoped_source.read` 与显式提交 Snapshot，认证 index SHA256为 `9F66429F65707362A264A8958255D9AB15A64EE0939BA8EFC5A4701690B2A0CA`。持久锁指向领域source原件，不依赖运行机器绝对路径。一次仅201—208的末轮定位核验读取376756字节源范围及539241字节现有index。该数字是该次调用的有界读量，不是全部阅读轮次总I/O，也不是全源读量。

完整critical身份 `B180D64612979A7DFBAD0572F4C7BBE7FDA3C52F931AC77435A56DABF93DD8C0`只继承标识，未重建或完整阅读大源。source_line不作为物理行号。16新改的段hash、source_line和patch_ids逐条对照实际bounded记录。C返修202P11的准确源锚写在counter-review与input-locks中。

## 本职规则与必要说明

完整读现行AGENTS及P指定的translation-production、translation-style-guide、taste-profile。AGENTS现行21510字节／`E78235DC258605D853C6C0E6C9FA4F289B791F0875D4FDDF561693028A2826F9`与P历史版本不同，使用父任务已明确的11-09边界；其他所依赖非源输入字节均与P锁相同。

为避免重存领域表，准确path、bytes、SHA和选择器由input-locks逐项指回**已冻结P input-locks的相应输入项**；这只是定位引用。我实际消费的说明如下，未声明整文件阅读的就仅限写明范围：

1. 201的独立production-notes完整；196—204 production-notes L1—100、246—306、329—387，及voice-gaze-repair完整。读完整准元婴英文提案与原A。
2. 公孙彤／吕松／双猿P、P2、P3、C、A五件完整；程灵／云铃P、P2、C、A四件完整。按有效后继保留P2/P3和r2，不复活旧pending。
3. 205与206本职production-notes完整。206P35的producer-en、英文提案、原adjudication完整；只继承A记录的旧C结论，未读缺失临时地址，未搜镜像。无ACL失败、无全章hold。
4. 207—211 production-notes L1—54、134—136及导航标题；207—208对应的producer-v002-three-groups、C、A完整。209—211并非本轮完整阅读。
5. NOM-000203和REND-004471准确表行；SPECIES reading的original、source_git_commit、current_producer_confirmation与item9完整语义、当前选择、继承定位、N2/N3/N4和实际用法范围。大source_key_sha256s与additional_source_key_sha256s索引不展开；对应A范围、准确producer身份、item9读到。species旧领域说明decisions L20、producer L91/L93/L98—120、item-review L18、adjudication完整。关键202P11“此兽／魂能”在producer L115，未由条目名称臆推。
6. artifact-naming L228—233、240、264、274—277、287，artifacts原A L1—23。ARTIFACTS reading original/source_git_commit/current confirmation及item35/37/38/180全部语义、当前projection、selected rendering、N4、继承链/用法范围定位；排除大源键数组。对应A作用域、准确P与四个item也读到。实际reader原件身份为875C17D1…，不是production-notes提及的另一个历史组合。
7. persons inherited-producer L61，文化P-BL-producer L123及use-decisions L128—136。只为当地人名共指及吸收障碍用法，不复核整套名称或宗教文化体系。

以上通过明确path/hash/bytes/pointer读取既有原件。reader中的原original地址属于溯源标识，不冒称我打开了所有历史原地址；其有效旧判断与归属直接继承，不递归展开全部依赖。没有复制整章、整表、全历史链，也没有全局hash搜件。

## 分列的接口阅读

- SU200P99—101：完整中文critical与当前英语，另读题与unit元数据定位。仅核13粒、入空间和猿的出入，不含200其余正文新接受。
- SU209P1—5：完整中文critical与当前英语，另读题与unit元数据定位。仅核208惊呼与209后续品阶纠正的披露顺序；不读209剩余章，也不开始后续工作。

这8段不计入524，不与相邻C重复声明完整章覆盖。锁为当前同路径bytes，接口用途与受审范围分开。

## 输出及限制

只产出本目录counter-review.md、reading-scope.md、input-locks.json、output-locks.json四件。先从准确输出路径完整回读前三件，再写首次output-locks；锁只列前三件而不自哈希，四件bytes/SHA在交接另报。任何后继须新文件/新锁，不能改这次冻结内容。

没有正文或源写入、P/他人冻结件改写、正式安装、收据/卷状态/continuation更新、Git index/ref/commit/push、全库测试、cold/freeze-stage、旧树恢复、外部英译、平台目录、A接受或M7。形式检查不替代文学判断；唯一待办是C明确指出的一段局部修订及后续独立裁决。
