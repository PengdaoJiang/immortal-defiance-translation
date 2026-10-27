# M3 / PROJECT 独立反审：一处项目转述需窄修

task_id: /root/m3_final_four_repairs_c_20261018

role: counter-reviewer

stage: M3

scope_id: PROJECT

context_policy: isolated-context

status: completed

created_at_utc: 2026-10-18T02:46:09Z

recommendation: rework-required

producer_task_id: 01a0b8cd-4168-7bb2-a7fd-afa33b150d85

producer_path: data/nomenclature/batches/attempts/M3-PROJECT.final-20261018/producer.md

producer_output_sha256: 34DCEF3934BFDD7120BA39B2D68F976970F0B12C3243927527B50C812A65C5CF

subject_sha256: 63141DB674DE4B0B2588E9CE2ED0FBEFA65989E4F018B4B8C68C5A524B760BFC

input_manifest_sha256: 4055963BA022EF5C9DA4BD30F16596834FEBAB64094BFCDC4174B2AB0D9A5F1D

## 结论

当前正式十八包组合、真实责任链和交付证据在本次受派范围内得到支持；未发现需要重开已裁命名、改正式表、重跑安装或全量QA的问题。但准确受审 PROJECT P 第23行把691的施事/受事转述倒置，须在保留本稿历史的准确P后继中窄修，随后只核该文字与必要绑定，不重审3355项或再开五包文学。本人不接受这个反向摘要作为最终项目论证，也不以底层正确载荷替它自动纠错。

这是 C 的必要修订意见，不是A终裁或收据。预留7202尚不由本人登记；真正PROJECT A应审准确锁定的最终P/C链。本人只在授权build目录交稿，未修改正式数据、P或既冻记录。

## 唯一必要修订

位置：producer.md第23行“帝山国取代旧国再扩张的先后”。语法上把帝山国放在“取代”的施事位置；有效691条件实际相反。当前已正式P `M3-N2N4-20261011-PLACES.final-m2-promotion-20261018.producer.json`（BC6B04EF…）的 `/item_records/86/n4_system_review/promotion_representation/conditions_and_limits` 明确：天行派先夺帝山国兵权，建立疆域与政权直接取代原帝山国的新帝国；初受辖仅原帝山国，先与大秦/尘云互不侵犯，后来吞并才成全星唯一国。当前真实A的places/report.md也写“帝山国先被取代”。

因此应把项目摘要准确写成“天行派夺帝山国兵权建新帝国、取代原帝山国后再扩张的先后”，或等义的明确被动表述。不是新文学选择、不是改691载荷、更不是另改帝山地名。第23行其余五修与1430过程说明可继承；原P对本包完整论证的引用不能使反向的项目层句子成立。

## 一项非阻断澄清建议

第29行“材料558仅以 Yaolijiejing 的现行处分为准”没有直称Yaolijiejing为主名，故不把它判作第二个已证事实错误；按完整链只能读作其禁用处分。但这句独立摘要没有说清最关键的区分。建议与必要修订一并明示：主名仍为yao-power crystal；TERM-0343禁栏保Yaolijiejing，已撤禁栏yao-power crystal；旧REND-001329仍rejected，而同串当前REND-004705为approved，不能凭旧拒绝重新禁止现主名。本人已直接读当前terms.tsv精确TERM-0343与两个REND状态，且当前A材料报告明确保此边界。这项建议不要求改任何表或重开材料558。

## 供准确窄修的当前权威文本与指针

691准确正式P：`data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.final-m2-promotion-20261018.producer.json`，SHA256 `BC6B04EF378E4FF609C8C443B0A172EE354D09CFD641767C251DF6CE9EBB4D53`。item_id=NOM-000691，完整字段指针 `/item_records/86/n4_system_review/promotion_representation/conditions_and_limits`；实际字段全文如下，不能把首句的施事/受事从完整继承尾句中省错：

> 天行国的具体用法可按既裁 the state of Tianxing，清楚时短称；宗门与国家不混。天行派先夺取帝山国兵权，建立疆域与政权直接取代原帝山国的新帝国；初受辖仅原帝山国，与大秦、尘云先有互不侵犯盟约，后来吞并大秦、尘云才扩成全星唯一国。不得把后来的整星疆域倒灌建国初期，也不将帝山国误写为地山。 本声明只解释当前 owner 与 selected 的关系，不替换或缩减现行 P 的全部 actual_uses、完整构式、声源、披露、排除、未决及有效后继条件。证据所绑 current P 的整条 item_record/effective_inherited_literary_chain 和随后 current A 仍为实际消费依据；后继有效裁定优先于旧原稿。索引显示不是任意正文替换表，表值、别名、形式、当前用途及其他消费者均不因此改变。

558准确正式P：`data/nomenclature/batches/attempts/M3-N2N4-20261011-MATERIALS.final-m2-promotion-20261018.producer.json`，SHA256 `AC6960BA57585AAB5D0CE72E08A0FD1521B67F4260B126E7A665B2DB9EBF6B51`。item_id=NOM-000558，`/item_records/38/selected_rendering_id`为REND-004705；`/item_records/38/exact_current_projection/selection/english_main`为yao-power crystal；`/item_records/38/exact_current_projection/promotion/owner_rows/0/en_preferred`为yao-power crystal、同对象`en_forbidden`为Yaolijiejing。当前正式 `data/termbase/terms.tsv` 的term_id=TERM-0343行准确对应这些值，status=approved；definition_or_scope全文为：`NOM-000558 only: accepted M2 material owner at SU-000511-P0003; homographs, substrings, and later family members remain separately owned.`

`data/nomenclature/rendering-candidates.tsv` 的item_id=NOM-000558中，rendering_id=REND-001329的english_form=yao-power crystal、status=rejected；rendering_id=REND-004705的english_form同为yao-power crystal、status=approved。必须用精确记录身份与有效后继区分，不能把同串旧候选拒绝提升成现主名禁用。`data/nomenclature/forms.tsv` 的FORM-000288/item_id=NOM-000558仍为妖晶，notes全文：`妖晶是NOM-000558的稳定短称；妖灵玉是当地人对同类结晶的另一称法。真正仙力结晶NOM-000556属于另一物质，不能混并。`

当前真实A的材料报告 `data/nomenclature/batches/attempts/M3-places-materials-promotion-residual-53-20261018/adjudication-authored/materials/report.md` 明示：“558只撤禁栏yao-power crystal并保Yaolijiejing，旧REND1329拒绝历史不是重新禁当前主名；557/1502不连坐。”这些权威字段和完整原条件已受原有效P/C/A裁定；本PROJECT窄修只使项目摘要准确接续它们。

## 支持的组合与实际交付判断

1. 已完整读PROJECT P，读取并核29个直接输入hash，全部与准确input-manifest一致。十八包绑定的item_count合计3355；54条P/C/A元数据与锁定54及现行registry逐字段相等，实际54输出hash准确，18组身份互异、C→P/A→C边和当前A accepted成立。此为有界链路检查，不是本轮把18包重新文学终裁。其余13包及五包未变573项和53项原部分继续由完整原有效责任承担。

2. 实际安装记录7119A4A8…在2026-10-18T02:37:44Z记录valid=true、errors=[]，18/18 accepted batches，3355 approved_renderings、3355 canonical_promotions，3375总/3355活动，完整晋升为真。M2中文projection仍4A03BAC55B9A15BEF702AAFE49FC6C35BE1CE98300937D24DC2FFAB03E81BC48，PROJECT subject及critical摘要与manifest相接。本次读既有结果，未再调用guard/QA/assemble。记录尚有2588条warnings，且明确“Package installation only”；零error不是零研究风险，更不是PROJECT已接受。P没有把warnings说成零，也没有把采用计数说成整句翻译许可。

3. 已读独立最终交付报告：53新C/A本人字段、573完整继承、626完整旧载荷/真实指针、80归档映射及54当前/15历史净差的实际核验范围清楚；它没有冒称完整QA。其后真正标准安装才提供全候选及写后结果。旧known-deltas、稳定v32和兼容报告各自的历史缺件/在途/未安装状态不因今天成功被改写；以当前准确链和安装后事实消解，不把旧报告当对新字节的接受。

4. 真实五P/C/A本人确认对应当前最终hash，C仍isolated-context，A为full-context；机械准备的pending由本人外置确认消解。本人此前即这五包C，53实审、六修与1430复核责任直接沿用，不再次计作新读。新A五份完整可读报告、共同真实读域和最终确认在本次已读；它们明确采用53当前意见、继承573及53原部分，而非旧A预签新关系。材料旧A的不同真实身份保持。1430由A预读发现、本C前轮漏检及后续一字实核的历史原样保留。

## 文学接口与过度概括的反证检查

索引/正文不是全局替换：109的breath/a breath由词头和一个单位的句法分工成立，不能向数词复数强加a；1430描述性selected经ALIAS-0013接标题/索引，ENT-0001主名仍Wang Lin，ENT-0014与Lumo披露不并。P这些表述与有效链相合。其余大小写、连字符、冠词和词序关系依本项真实功能与完整条件，不依字符串自动放宽。

0078的Sect Leader Sima处于完整到达宣告frame，继承完整复姓、报称声源而非本人自报，不补名字；主名Sima Yunnan不变。FORM2296完整Hall of the Thunder Immortals根、七处用法和852女子回忆保持；当地接引/比试设施不按章一刀排。ORG1195的a clan that called itself the Vermilion Bird保自称，不增祖系、不自动定1391同指。这里继承准确known-deltas及当前有效链的实际核验范围，不声称这几个例子穷尽全书声源接口。

1810与1969并非同一未决，也不被item accepted消除。本轮直接读取当前MEASURES P中NOM-000090的1810P37 current_projection/current_conditions，比较量及“多”附着未决、english/full_phrase=null、clean_sentence_use=false、禁擅定恰半上下界仍在。再读NOM-000034的1969P3当前source binding与slot：english/full_phrase=null、clean_sentence_use=false、partial_english=a hundred-zhang form，尽的修饰与精度未定，未复活roughly/near/exactly。当前1166P29的projection/conditions只批准in one brief incense-span香时片段，明确不含仙玉整名和数十万资源数量，whole_paragraph_translation_approved=false。P对此没有过度批准。其他六图目标/多个用例完整继承，未以三例充当全量证明。

1525依当前A报告及既有本C责任保HAU访问/来源适用限度、树本体与死魂资源界线；项目P没有追加世界树文化同一。拼音结构依据和历史作者兼容的窄接口在独立技术报告中受完整P/C/A、锁定N2/来源/使用范围约束，不是白名单或非空数组放行；P没有以该代码代替53关系文学判断。未决、排除与风险提示仍是交付的一部分，不是项目失败的同义词。

## 真实读域与未做之事

本次新读：PROJECT producer.md全文；input-manifest完整结构/条目；独立最终交付报告全文；manifest列出的known-deltas、稳定v32、兼容三份报告全文；五包当前A的final-standard-confirmation、五份report.md及共同reading-scope全文。读取十八包绑定的身份/上下文/状态/计数/subject/input和准确路径/hash字段，54行作完整元数据比对；不宣称96KB绑定内全部嵌入文学载荷重新读完。P/C本人确认与本C已完成53实读过程、六修/一字检查、旧0078/FORM/MAT/MEAS责任直接继承并核当前准确hash，不转署原作者。

针对发现读取691完整新条件与当前A明确处分、TERM-0343及两个精确REND；针对项目关键边界读取上节所列1166/1810 projection和conditions、1969 decision/slot/source完整字段。既有历史接口报告支持其他指定例子，其原读域/限制仍由原作者承担，不把有限示例当全池重新阅读。

安装结果很大，首次输出及后来accepted_promotion_representations展开均发生工具显示截断；本人没有把截断内容算全文已读，随后只抽取实际必要完整状态/计数/hash/errors及warnings数量。未重读全部3355记录、全书、18包整套历史或全部2588警告文本。初次JSON比较因PowerShell把created_at自动解析DateTime造成仅类型差异；改用DateKind String保留原RFC3339字符串后54行逐字段零差，没有改输入或“规范化”源时间。

所有read-only检查只用于范围、身份、字节、继承和实际交付的反证，不创设新gate。未新外访、使用现成英文小说/平台目录、生成候选设计、运行全量QA/安装、编辑正式文件、发行收据、派生或互投；M1/M2有效结论和immutable中文基线不变，止M3。真正PROJECT A须处理本C唯一必要修订及准确后继；本人不预签其未来hash或接受。
