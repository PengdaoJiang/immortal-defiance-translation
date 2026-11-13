# 最后三卷 whole 最小接收扩展：独立技术复核

Reviewer `/root/resume_translation_work/review_m6_final_reuse_design`，2026-11-13 UTC。

**结论：接受此精确技术候选。** 接受范围仅为固定三卷范围准入及两处既有完整segment-note替换；不是文学批准、实际prepare/QA/apply通过，也不是13卷或PROJECT完成。正式出口仍须使用真实最终P/C/A与准确合同，通过原所有接收检查。

## 精确身份

- 基底 `H/volume-scope-candidate-20261110/receive_volume.py`：SHA256 `4f276cf979094115e3c34038cf680c772d46a446d805f9cbc631b41045ebd94a`。
- 候选 `producer/receive_volume.py`：147073B，SHA256 `35765c26bb80b5574fdb87d9f2cd95fb5cba02939654742d291b1b62e169accc`。
- `producer/FROZEN.json`：763B，SHA256 `19f19c4d45293882a0deeab30ded249d8f608f49bf113ced26d96b82fde4fbdf`。全部成员长度/hash核实，复核结束再次核实未变化。

## 独立读差异和适用范围

只有 configure 与 census 改动；新增 census_existing_note 及两个固定映射。其他全部原函数AST一致，原有常量/导入/顶层语句一致。旧census移除新dispatch即与旧函数一致，因此V09仍走EN-only，既有范围不获新notes权限。

- V09只能SU001123–001467，345单元/19134段，EN-only。
- V11只能SU001604–001784，181单元/9999段；唯一notes地址为SU001768 `/segments/7/notes`，T0008/P0008。
- V12只能SU001785–001991，207单元/11717段；唯一notes地址为SU001787 `/segments/11/notes`，T0012/P0012。

configure比较完整有序ID集合而非仅端点；notes计数必须是整数1，不能bool/缺省/零/多条。EN计数独立，changed files按两类改动的并集计算，允许真实note-only而不强造EN变化。

新helper只允许replace/before_present=True/after_present=True；指定note实际前后字段均存在、均为str，完整UTF8 hash与真实source/TID准确对应。缺键、增加/删除字段、null转换、额外notes载体均不被允许。逐字段还原后整个document必须等于baseline，保证其他notes（含缺键/空串区别）、unit.notes、标题、状态、presentation、source/TID/顺序及额外字段不可偷改。完整hash证明的是准确批准字节，不替代对注释内容的文学判断。

## 原接受/保留/QA/安装保证

定向读prepare/apply和verify_joint_retention；并对所有未改变函数作AST相等检查：
- 真实P/C/A输出与输入锁、独立角色、精确scope/subject、combined实际接受计划仍先验证；新helper不授签、不直接构造角色证据。
- 源range与原卷计划检查仍在；旧retained installed-afters、显式supersession、joint-note guards在census之后、QA之前执行，未被新dispatch跳过。
- 正常whole prepare中唯一一次 `p.validate_translation_units` 调用仍为approved准确选择范围；apply不重复QA，检查准确准备manifest、payload、subject、真实链与guards。
- 原安装handoff/verify callback、失败后恢复核验、源index/code/HEAD/控制边界与原rollback调用均未改。此为继承已审实现，不宣称本次重新进行真实安装或断电故障试验。
- 新notes census只决定允许差分；实际combined reader既有typed-note能力、真实计划和完整批准仍是前提。未知角色/保留/更改方言应拒绝，不可因本报告覆盖固定note地址就豁免。

## 测试证据

原16项隔离测试独立复跑通过。新增 `review/independent_tests.py` 的7项合成/AST测试通过，结果为 `TEST_RESULTS.txt`：
1. 两卷note-only整串替换成功；追加未批准尾部字节拒绝。
2. EN与note分属两文件，changed-file并集正确；错误文件计数拒绝。
3. 把note伪装成EN、前导零pointer、错误path、修改source/TID/presentation或重排段落均拒绝。
4. 三卷内部ID交换、重复、缺口及bool计数拒绝。
5. 所有既有非函数定义保持；所有非configure/census原函数AST保持。
6. 真实PCA计划→census→retained checks→唯一QA的控制顺序保持；apply不增加QA，原handoff/rollback调用保持。
7. AST抽取原verify_joint_retention：完整旧joint对象原样保留通过；同一地址虽然获新note差分准入，但若仍声明该旧joint对象必须保留，新note替换仍明确拒绝。此为关键不放宽证明。

测试使用虚构小文档/字符串和合同，未读小说源/目标正文；没有import或调用真实whole wrapper prepare/apply/QA。完整语义接收仍留待正式出口对真实最终证据进行。

## 结果与边界

未发现此最小扩展新增实质保证缺口。批准的是上述准确候选字节，不是一般note编辑器或任意卷扩展。若真实最终A要求别的note位置、add/delete、不同保留规则或角色方言，应停止并另作窄审，不可自动扩大本许可。

本次只写同级review目录；作者候选、基底及生产wrapper只读，无提交/上传、全源扫描或全库QA，无文学批准与PROJECT/M7动作。由review/FROZEN.json固定本独立审查产物。
