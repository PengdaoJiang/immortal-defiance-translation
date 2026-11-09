# SU51—56 最终 A：本人阅读范围与方法

实际阅读及裁决者：`/root/integrate_optimized_mainline/adjudicate_v01_051_056`。固定 Git 为 `0d8f3c18f0a7d1a8ac55f49b6068dbf4be07b74a`。本件只登记本人的实际阅读，不将 P/C 的 read claim、工具取到整单元或哈希核对计作本人全文文学阅读。

## 1. 角色链与固定输入

首先读完 repo AGENTS.md。随后全文读完 P 的 producer-reading.md、changes.json、input-locks.json、output-locks.json，及 C 的 counter-review.md、reading-scope.md、input-locks.json、output-locks.json。P 的 inputs 以 1—240、241—520、521—810、811—末分段阅读；C 的 inputs 以 1—270、271—540、541—810、811—末分段阅读。C review 一次显示中约 SU55P41—50 处截断，已另读 185—235、236—270 行补足，不将截断输出算完整阅读。

八件实际身份：

- P report：17682 B，SHA256 `976B7294000C8FDA81F3602CEF2C7DE2C0368E875777815E29140932380F711E`。
- P changes：4562 B，`C34F9D01798A083B50FFA7C2E99EFB4CDB516A33C30C3298C67025FA9F9D9BBE`。
- P inputs：49209 B，`4413F940D08219E9BA23C542C50BF27CDC8B5C357BC2C7EC2316A1448D900BC1`。
- P output root：4016 B，`99EF247365F24A1CF6538860B5EA381D3DC8BDEBB49305EE81B8B7A3D7435864`。
- C review：27657 B，`88ACCB4E5462FC23D2EA9D0172163879F740F8B85C80E3AD2632DE9AB0F093F4`。
- C reading：7765 B，`11C2914E9F5C61B00D924A19F9E4FC2744CEDCD9436ED36AA41EE15A18980ED0`。
- C inputs：51080 B，`13754204E0FE775877091FD14DB23225DF596F562BDC2135538913D7A8E9AFBF`。
- C output root：4655 B，`C2B3C7E6A500D43C932FA58DE39E3659503079559FE54F70A02F84967E72B31D`。

路径和 Git blob 见 input-locks.json 的 complete_locked_P_C_chain。逐根核其三个输出哈希并比对真实 P/C 身份。六个 target base、50/57 两个 interface 的工作树字节与本次固定 Git、P/C 所锁载体相同。reader 三件当前执行文件也与固定版本相同。固定基线后的工作进度变化不作为重读全库或推翻这些具体文学字节的理由。

## 2. 源入口与独立候选

使用真实 `Snapshot` 与 `scoped_source.read`，先验证父目录 `pinned-source-index-v2.json` 的 539241 B 及 SHA256 `9f66429f65707362a264a8958255d9ab15a64ee0939ba8efc5a4701690b2a0ca`，再读显式 SU50—57 的 admitted ranges。仙逆.txt 与 patches.json 的 Git guards、源文件身份和 corpus critical SHA 同时核对。没有用 source_line 当物理 JSONL 行号。

本片源范围唯一字节为 155704 B；两个接口 unit 的 reader 取数为 52099 B，合计 207803 B。这个数是范围取数，不是累计工具 IO，更不意味着文学上读了两邻单元全部正文。全源 JSONL 的大小／SHA 由认证索引的 admission 提供，未扫描全源来重新计算。没有 build、cold admission、全库 QA、现成英译或平台目录。

唯一候选由当前六个 base 加 P 两个准确 after 构成。读程序只在内存中按两个 replace 操作构造候选。第一次将含源锚的整条 delta 直接传给纯 content helper，字段检查拒绝，未有任何文件写入；核读 helper 后转换为它需要的 before/after 操作字段，随后才完整读 54/55 的准确候选。没有因这个技术探测更换文学候选，没有修正式 unit。

每段双语显示包含完整 zh_critical、source_line、critical SHA、patch_ids、target ID／source binding、segment notes 状态和完整候选 en。六个单元首次显示另读完整 source unit 与 target metadata，包括 title 和 unit notes 的完整值。

## 3. 双语完整覆盖与另轮英语

独立双语实际顺序：

1. 50P35—39 接口、51P1—21；再 51P22—41、52P1—22。
2. 52P23—43、53P1—14；再 53P15—26。
3. 54P1—33 全部；55P1—30。
4. 55P31—60、56P1—12；再 56P13—25、57P1—5 接口。

回读自写报告时另核 51P1、52P12—16、53P7—16、55P56—60、56P1—8，校正报告中的场景概括，不改变任何候选正文或扩大本片范围。

覆盖计数为 51：41；52：43；53：26；54：33；55：60；56：25，总计 228，无抽样、无漏段。所有 title 和六个完整 unit notes 读完。228 个 segment notes 的缺键状态逐段核读；没有把 missing、null、空字符串视作同一种状态。

核读实际用途准件后，另作不显示中文的连续候选英语阅读，按 51+52 的 84 段、53+54 的 59 段、55+56 的 85 段顺序完成。全部 228 段均读，不仅复读两个改句。检查场景转换、施受、人物知识、语气、动作时序、重复的作用、家常对白与卷尾承接，不以字节相同代替连续性判断。

两端接口只实读 50P35—39 和 57P1—5 共十段双语，以及两单元题和完整 unit notes、这十段的 notes 状态。50 末身份揭示至 51P1、56 末灵气异状问答至 57 开头及猎兽开端已有充分范围，本人未扩大到邻单元全读，也没有批准 SU50 或 SU57／V02。

## 4. 实际用途准件的选择

下列每项的完整选中 pointers 均经真实 `editorial_delta.read_evidence_selection` 读取，以 original path+SHA 和 judgment reading view 验证。阅读的是选中的原准件内容，reading view 不自成新的文学权威。

- MATERIALS 的 item_records 2/4/5：完整 N2/N3/N4、exact item/selection、actual_uses。三药的作用与条件分别判，不从名称相近合并药物。
- FORMATIONS 1/2：上述字段与 actual_uses 全部；另读原 renderings 第 1—5 行、decisions 第 1—15 及 46—55 行，尤其第 52 行。
- TECHNIQUES 226：上述字段与 actual_uses 全部，核黄泉窍法与方法条件。
- ALLUSIONS 141/170：上述字段与 actual_uses 全部；再核原 U101/U129、G25/G29。
- SPECIES 2/60：上述字段与 actual_uses 全部。actual_uses 中的远处哈希记录是用途证据，不等于本人将远处每个正文载体重读一遍。
- PLACES 321：上述字段与 actual_uses 全部，处理 Rear Mountain 的短称及前述话语归属。
- PERSONS 127：N2/N3/N4、exact item/selection/name_analysis；未声称读取一个不存在于本次选择的 actual_uses 指针。
- 0080 的 3/141/166：N2/N3/N4、exact item/selection/name_analysis；未读邻项 167，也不以该项冒认 Zhou Peng。

对这八组均读 current A 的真实身份、状态、receipt 字段及对应完整 item_adjudications。七个通常组的 A 为 `/root/m3_final_places_wanglin_a_20261018`；0080 A 为 `/root/adjudicate_next_locals_0080`。PLACES 原 P 为 `/root/m3_final_four_repairs_c_20261018`；其余所选原 P 为 `/root/m3_final_combination_astra`。没有以 pending、UNKNOWN、N2 null 或词头缺命中宣布新 hold；具体用途、原文化分析、current A 的限制才是判据。

另外完整读取 style guide、taste profile、style-freeze、gate、full-draft approval；读取完整 TR-V01 package 记录、真实 M5 三条 receipt、patches/436 和 NOM-000116／NOM-002039 完整行。旧 v01 production notes 只读第 1—24、248—290 行，v01-eight 只读 106—128 行；SU051/054/055 三份指定旧 production notes 各自全文。所选材料、技巧、典故、物种原准件的具体行段均列入 input-locks，未声称全包阅读。

NEW16 只读实际身份／状态／收据、完整 literary_inheritance 和 authority_limit，及完整 item_adjudications/13、/14、/15。由此确认旧 55P50 歧义不是遗留必修；本次 after 是主动改善，非完成旧未完成 A。

前片安装说明、实际 A 的 adjudication.md 与 output-locks.json 全文已读，根所列三件输出的身份已机械核验；未因此声称前片 inputs 或 reading-scope 文学全文重读，更未递归前片旧 P/C。继承前片有效排除与已安装措辞，不复活旧误判。未读整篇 continuation、他人 backlog 或跨领域历史链。

## 5. 处分与记录边界

本片实际裁决已完成，详见 adjudication.md：准确两项 after 全接受；226 段、六题、六完整 unit notes 和全部缺省 segment notes 原样保留；新必修／新 hold／额外编辑均为零。源修为、复合章区间、月份、两虹三人等张力明确保留，不构成新待办；合法竞争和旧文化条件没有被清空。

格式参考全文读 `docs/workflow/combined-adjudication.md` 及当前 helper examples，两例只用于结构，未套用其文学结论。还核读 combined_adjudication.py 第 1—240 行；mainline_bridge.py 的 Snapshot 第 38—105 行及 content operation 第 200—226 行；scoped_source.py 全文；editorial_delta.py 第 7766—7840 行的实际 reader 实现。

本次只写本目录四件。本人的三件正文／清单将在首次 output-lock 冻结前逐字全文回读，冻结根记录本人完成确认和准确 bytes/SHA；不预先把未完成回读记为事实。后续父线程独占正式接收、安装和收据权限。本记录不宣布整卷或 M6 已接受，不授权 M7。
