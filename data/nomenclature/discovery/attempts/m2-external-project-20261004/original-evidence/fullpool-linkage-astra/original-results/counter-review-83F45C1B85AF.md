# 有限审查衔接：独立技术反审

2026-10-04。状态：交审候选，未安装、未接受，不构成中文姓名审查或M2接受。

本C真实任务为 `01a10583-3695-79f0-ab78-32f481afadbd`，取自本job `stdout.jsonl` 首条 `thread.started.thread_id`；宿主请求模型为gpt-6-astra。原诊断P为 `01a10560-0714-7b90-8869-510895ab6685`，其首条运行身份相符，request状态completed。已全文读取其diagnosis及result；diagnosis为10303字节，SHA-256 `C9FF260A508FFD589BCE14122886BCB3AC8AE4654EEF1B28E5D9EDCE8F3AA2A3`。未倾倒stdout、未外查、未派辅助。

基线pipeline锁 `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`。实际数据为 `root-m2-combined-20261004-m`，dispositions锁 `DBD3C9196E24CCA300E6EF8EEA66BA952FF180D166C5390858C7AE59A7F319BE`，D758定本不变。与P使用的-l比较，name-analysis、dossiers原字节相同，13条TP claim涉及的8组及M391-0341完整记录相同。完整数据锁及逐行核查见[dependency-audit.json](dependency-audit.json)。

## 1. 106条姓名：采用问题定位，收缩后续路径

106条报错确由文化继承C被要求等于姓名C引起。逐行核对了name ID、item、旧DOS、旧receipt、实际P/C路径、C→P字节锁及item覆盖，不凭DOS的accepted字样承认姓名通过。106行对应106个item、58批；58个C均锁实际P，P/C subject相等，106个item记录subject也相等。这些是结构证据，不证明旧链已经审裁接受，亦不证明当前中文字段正确。

P关于14个同stem A错锁、44个缺同stem A的实测成立。但“没有同名A文件”不足以证明没有其他A，本C另做两层定位：按C实际哈希、C/A receipt在data/docs/build的裁稿中找依赖，并查询正式registry中所有相关M2 A路径；再不限制裁稿文件名，检索58个实际C哈希在这些目录全部json/md中的引用。后者命中23个文件，属于索引、合并锁、筛选P/C及其副本，未检出锁定这些当前C与subject的A。相关registry中P/C/A均未登记。检索实况及文件锁见[exact-hash-search.json](exact-hash-search.json)，未读取被撤研究正文作为当前文学依据。此处结论是现有可核材料不足以合法继承，不是证明任意未登记载体都绝无历史线索。

最小后续范围是[106行当前中文字段表](name-review-scope.tsv)，不是58份旧N1大包。它逐行列实际TSV行号、NAME/item、称形、structure_type、surname_zh、given_name_zh、literal_elements、allusion_or_resonance、relationship_scope、disclosure_constraint、notes、锚点、旧receipt及当前group。结构分布为title 78、daoist-name 17、meaning-name 4、han-surname-given 3、nickname 2、non-han-or-uncertain 2。三条姓氏结构为NAME-000689、000862、000886（行690、863、887）；这里仅列现状，未认可“幻／无相”“杨／森”“李／广”的文学结论。

[name-local-windows.json](name-local-windows.json)机械抽取D758各首锚前后各一段；题锚附标题及开头两段，每段有ID、原行号和字节哈希。它是阅读起点，不是已审内证。当前真实PROJECT生产者应明确提出采用或修订这106行；其独立中文C必须实际核称名结构、必要共指、声源和披露限制，A再明确裁定。具体字段若依赖局部窗外断言，只补该断言必要的既有TP/中文内证，不恢复全人物史、全旧批文化研究或外源负向穷查。现有正向文化claim仍沿原已审C/A。

代码不新建独立旧N1收据注册层。本批没有可用的旧N1完整链，故仅给不同于文化C的姓名收据增加**当前真实PROJECT C**路径；保留原文化继承投影核对，当前旧收据仍报“缺少／未知独立中文姓名审查”，空收据也拒绝。只有现存当前PROJECT的完整P/C/A、subject及既有group_reviews/group_adjudications全部成立才允许衔接。既有其他成立路径不重签。此技术C没有把106行转proposed、清receipt或改填文化C。

## 2. TP96的13条NOM claim：采用PROJECT表达，纠正顺序与指纹

逐条核ZHOR-019252—019263及019266：当前均supported，receipt空，分别唯一落于8组；item与组匹配，输入为TP-196、223、271、274、275、282、305、409。TP-196包含两个实际NOM，共9对象。实际行、来源及组锁见dependency-audit的tp_claims，不引入其他historical/superseded claim。

已核TP96真实C `01a1052a-3773-7242-a88d-0f82ff575e72` 的thread.started、对应反审段及根A `data/governance/incidents/m2-tp96-payload-20261004.adjudication.md`。C锁 `1093548CB7B79ABEECD2B1F8F08A11FB1DD8B9FA88A5720C2A90740C81B58F14`；A锁 `D999D56F9E5D4F7E8DEECA9413BFD5375520C37C38AAF30AA75E4925196979B0`。A明定采用C完整替换载荷及019266，保原包装P超时failed史。本C只核挂接，不重新宣称外查。

**TP-274的李白证据继续挂NOM-001154：019266与辞书019256并存。** 不倒署原文学C或旧item文化链审过新增字节。当前完整PROJECT应核这8组的实际C/A承接与全部输入，13格最终用该PROJECT真实producer receipt。候选只允许selected claim、唯一required_claim组、正向mode、非空input且item在该组，已经属于原inherited成员的claim仍走原继承路径。旧stale/superseded PROJECT、别的completed PROJECT、错role、缺A、缺正向组或输入覆盖不符均不构成放行。

P只提到snapshot排除治理元数据，漏了两层间接依赖：

1. `chinese_projection.chinese_origins`原来把evidence_receipt_id写入内层哈希，故赋收据会改变snapshot中的投影值。候选仅在v2剔除此治理字段，正文、来源、状态、适用限界仍参与指纹。
2. 姓名review_receipt_id原来进入`_m2_external_inherited_member_projection`，继而进入dispositions及PROJECT subject。候选在这一既有函数剔除该字段；实测只需重算上述106成员的当前projection_sha256。精确before/after见[projection-deltas.json](projection-deltas.json)，不修改任何旧P/C/A。姓名其他全部原字段仍在该成员指纹内。

这两处排除使实际新P/C收据生成后可挂接而不改变文学subject。必须在当前PROJECT P锁稿**之前**完成106个机械指纹、dispositions字节锁、manifest最终布尔状态及其余已裁数据的定稿；不能用旧subject签收新投影。已有`m2_nomenclature_snapshot_subject_sha256`可从尚未valid的候选报告计算subject，不需伪造收据或先捕获snapshot。真实P输出后填13格，真实C输出后才更新其实际审过的106姓名receipt；真实第三任务A接受后校验器解析现有PROJECT完整链，最后才走现有装配／snapshot／gate。若C实质改中文字段，须先形成并审过新的实际subject，不能沿用原P的旧subject。

## 3. 0046附件：采用窄修正并增加真实内层成功条件

M2-SCREEN-M391-0341（NOM-001165）的当前buddhist-stages P/C/A及三件0046原链附件经真实`_validate_m2_external_inherited_chain`核验；附件仍在evidence中，字节锁、父件锁、父文含子SHA和接链均保留。原正式0046链为RCP-20260811-0228→0527→0827；同batch的40条后继superseded DOS不等于当前附件所指原件。

P的按attachment名义剔除尚不充分。候选只对已进入`inherited_group_ids`的组做每组路径差集，这个集合来自内层无错误的真实验证。随后强制保留当前P/C/A三个role路径，再对全部组求并集。另一组对同一路径的直接引用仍保留，内层失败的组完全不获附件排除。没有删除证据，未重新审核0046整批。

## 候选与测试边界

[candidate.patch](candidate.patch)为冻结pipeline的精确未安装补丁，净增65行（69增、4删），复用现有函数与PROJECT合同，没有新schema、门禁或多链层。[candidate_edits.py](candidate_edits.py)以冻结SHA及唯一替换断言在内存复现补丁；`git apply --check`通过，不执行安装。

测试入口为 `python -B test_linkage.py`。它调用真实validate_nomenclature、继承内层验证、receipt role／chain resolver、PROJECT artifact校验、snapshot subject及成员投影函数；源表、正式registry、底本和主线均只读。当前数据的完整基线实跑复现388项错误；候选配套106个治理指纹差分的完整验证使用精确字节哈希的内存文件，真实校验函数照常检查全部输入。后续负例缓存已验证依赖以避免反复读取全池。

PROJECT正例仅是内存TEST-*收据及JSON输入替身，用于证明控制流和哈希稳定性，绝非新收据或文学接受；真实registry路径另已按现有函数校验。实际106姓名仍未作中文文学判断，13claim亦尚无当前PROJECT收据。最终实测计数、测试项目和结论见[test-results.json](test-results.json)。91来源行及121谱系问题未改，整体PROJECT要求未跳过。可由根读取原P及本C后裁技术候选；当前PROJECT的新文学判断仍须真正独立P/C/A。

最终31项测试通过（213.182秒，exit 0），git apply --check为exit 0。真实基线388错误；候选及106个机械指纹差分后347错误，仍非valid：106条姓名缺真实审查、13条TP claim缺当前receipt、91个来源问题行产生106条来源错误、121条谱系资格错误及1条整体外源未完整错误。0046的40条DOS及1条unknown receipt误报消除。仅在测试替身补足PROJECT链时剩228条其他错误；这个数字不是任何真实审裁完成数。最终内存dispositions字节锁为CAA2DADE59994599CA8A6A736E56D0740426445506A1F3D711E699E462A0B459；真实交付只给精确差分，主任务须按自己的实际序列化字节重新锁定。
