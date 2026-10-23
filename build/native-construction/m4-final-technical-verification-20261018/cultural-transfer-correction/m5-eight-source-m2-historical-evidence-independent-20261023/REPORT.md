# M2历史critical证据读点：独立有界复核

核验者：`/root/m3_final_delivery_verification_sol`，GPT‑6.1 Sol / xhigh / ordinary。

结论：本单点修复可接入，未发现本范围必修。写前和只读拟写后读域均实际通过；没有把签定旧前态误作永久当前条件。**这不是M2事务成功、整库QA或接受状态证明**；真正标准安装仍由根执行并保留原失败。

## 精确代码与原因

基底raw `1978CAEEBBA6B5BB7CEB6F2AED667886E181906B0B18F24FEA94CAAC7B1BDEF7`（LFB756）；候选LF `D39FC18368DA0449B9113A4461F8FC8AEAC78BD3BF8F96964D5D792877F7728E`。patch `2896A77560A5C3487538A65F9A80E37580BED3E8B086E1A90439F7E56D4B0464`重建逐字节相等，作者11输出核同。

完整读报告、差分、reader、loader、真实局部检查及写后verify相关接口。既有定义只改`validate_m2_external_screening`和其`validate_nomenclature`调用；新增一个lazy reader。全局locked reader、源/M1证明、24前态/候选读取、事务、旧验证和锚循环均未改。

原真实失败的首因独立复现：旧group.evidence仍锁`build/zh-critical.txt@D9`，物理当前路径已为正确B180。原strict reader拒绝；screening提前返回才导致后续21继承项及旧N1收据级联。没有据此重新研究、补收据或改443条旧证据。

## 实际写前窄检查

使用真实7631／7632／7633及签定输入：443个旧引用只触发一次完整`_m2_source_old_read_bindings`证明，返回同一个真实D9不可变见证；B180引用仍走原严格当前路径。21个原继承组直接运行原完整chain/member函数均无错，未作文学再审或整库重算。

八个反例全部拒绝：别的旧hash、别的路径、无corpus、错误当前源、无实际新A、错误P身份、复用后旧见证漂移、错误当前anchor hash。当前锚循环AST不变并实际执行其反例。证明计数“1”指完整旧源绑定函数的调用次数，不改写其内部既有子检查流程。

cache只存于一个screening调用创建的闭包，精确ref相等才复用，结束前复核真实P/input、三源ref和24不可变前态等watched锁。新建无corpus闭包仍拒绝旧D9，未继承前一次权限。reader不修改全局文件读取或当前corpus，异常不能产生complete结果；漂移注入退出后原读者恢复。原29项和前轮整体结论直接继承，本次未重跑。

## 关键写后接口：只读拟后态实证

另建全新reader和收据校验上下文，未复用写前证明。仅用实际新P/C/A和现有纯函数构造内存拟后态：新registry、候选表/manifest、标准NAME splice、B180 M2 snapshot、M3/M4 stale controls和gate（具体改变路径在`review-results.json`）。没有写正式文件、生成第二施工候选或调用assembler／validate_nomenclature。

在该读域内重新执行真实完整旧源/M1证明：443引用仍只触发一次证明，准确D9见证被返回；当前B180引用仍严格直读。24原件来自P签定的不可变ref，C70E／2698／2740用于历史比对，不要求当前registry／snapshot／gate仍等于这些旧值。13个逻辑正式读取路径实际已不同于物理前态，其中包括registry、M2 snapshot、gate及控制后态；验证后物理文件与Path.open均未改变。

这里验证的是**lazy reader的拟写后接口**，不是实际执行事务verify中的整库校验，也不证明该verify的其它部分一定成功。

## 记录与限制

签定`candidate_files`为11；原resolver返回10个安装输入，另一个`input-dispositions.json`经screening_evidence单独锁定。私有检查器最初误断言resolver map也应为11，在已完成写前检查后退出；纠正计数/集合检查后，只续跑拟写后部分并使用fresh证明。原失败记录保留于`checker-first-attempt.json`，未改生产代码或原锁稿，也未重跑已完成写前证明。

复现本目录`review_checks.py`；已有写前结果时`--post-only`仅续本次拟写后检查，不是跨调用权限cache。`results.json`保完整写前8反例/21组结果，`review-results.json`保拟写后实果。当前源与anchor严格性、任意旧hash/无A拒绝均未下降；不宣称所有历史、文学或完整安装均已通过。报告和准确锁冻结后停止。
