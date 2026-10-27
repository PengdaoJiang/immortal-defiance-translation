# 91来源行字段投影独立C

本C已完成字段审查，建议**采用P的89行，纠正1行，拒绝1行的P标签并明确保留映射未定**；不整体无条件采用P。根须以本C的差分及逐行判断作第三裁。本稿不签任何新增文学结论、PROJECT或M2整体接受，也不处置另一路v2安装负责的unused来源留存。

真实C任务为 `01a10586-4a0e-7623-a4b7-2aa97b56a726`，取本job `stdout.jsonl` 首个 `thread.started`；本次request为GPT-6 Astra/xhigh。生产者是 `01a10560-0714-7593-9b54-2d55bbd23c96`，P的request为completed/exit_code=0，task_id与其首个thread.started一致。没有用owner或继承环境ID代签。

受审P位于 `build/cli-construction/resume-m2-fullpool-finite-repairs-20261004-j/job-01`。全文读其producer说明及脚本，完整解析补丁并逐字节比较完整候选源表，没有执行P写文件脚本。四锁均匹配：

| P交稿 | SHA-256 |
|---|---|
| source-fields-projection.producer.md | 799244A583E868A42451B7AB020C3B3ECA6F451A8FF105E72F856FBACAC14DE0 |
| source-fields.patch.json | 097826E9ECADDC92135BF32B84F27016D1B93C5F517B8681A0F0EBD3B22268F2 |
| sources.candidate.tsv | 386AFD366DF6FDB747A9A1C35EEFDB29ED8EAAA0E598E9AA839F0CAD3292DF19 |
| materialize_source_fields_patch.py | F61D0CB5712D6F33062D76FB2B58C21F400729D230374D3F9FE20555089F92B0 |

`root-m2-combined-20261004-l` 与当前 `-m` 的完整来源表字节相同，均为 `6943478E313B4CEC86BE935A4B80342D28CDB595FFDC8145233D805F6C8EAFA0`；这91源的当前required_claim_ids及成员external_claims链接在两包也一致。逐一独立核得89条被选来源、160条当前required claims，另有F198-0008对应的TP-only external_claim。该机械索引不代表本C重新审核160条文学命题。旧未选claim仅扫描身份列，不读取其正文作本次研究依据；未外查，未引入英语候选，没有递归展开旧研究链或重做TP/N0。

73条教育部来源逐行确认其确切标题、发布者与官方辞书URL，采用共同的辞书性质判断：`institutional-terminology / dictionary / institutional` 改为 `authoritative-reference / dictionary / institutional`。这修正辞书被误放入机构术语库组合的问题，未提高authority。原版次、访问日、引文层次和用法限界全留。每行的采用判断、精确before/P-after/C-after、行锁及当前选用关系在 [row-decisions.tsv](row-decisions.tsv)；可读字段对照在 [row-decisions.md](row-decisions.md)。

18条异质载体分别作判断，全文理由见 [editorial-decisions.json](editorial-decisions.json)，亦逐行收录于 [source-fields.counter.patch.json](source-fields.counter.patch.json)。其中16行采用P，2行处理如下：

| 来源 | 原值 → P值 | C建议与依据 |
|---|---|---|
| SRC-M2-L499B-028，第418行 | kind：classical-text-transcription → classical-text | 改用现有 `scripture-edition`。当前religious-remaining C第68行明确为《妙法莲华经》化城喻品固定版2407344；现行schema第51行要求具体汉译佛典使用此kind。tier仍primary-source、authority仍primary，不把网页固定版称校勘定本。 |
| SRC-M2-L499B-029，第419行 | kind：personal-classical-text-transcription → institutional-reference | 拒绝P改动；完整C表暂保原kind，明确未定而非修复。当前religious-remaining C第69行、A第36行及late219载荷A第28行都保个人整理转录、科判／讲记资格。大学个人空间不能被机构域名包装为机构编发参考资料。 |

029的缺口很具体：保持原 `authoritative-reference / scholarly` 时，冻结代码只允许dictionary、critical-edition、institutional-reference三个kind。当前个人混合页面不能据既有证据如实套入其中任何一种；改primary-source/primary会擅改authority及证据层级，改critical-edition会虚称校勘本。本C不新增enum、不改契约、不升资格、不删来源或claim，因而保留该行的2条结构错误交根裁定。这不是判其已有有限论域失去价值，也不重开3053的佛学研究。

本C对本批 `institutional-reference` 的解释限于机构实际发布、编目或正式资料库托管的参考载体：允许在现有authoritative-reference组合下保留scholarly或institutional，不意味着作者每句话获机构背书、同行评议成立、全文已读或原典已校。中国作家网当代研究、中国佛学院作者文章、政府民俗页、数字科技馆科普和馆藏目录都有对应的实际机构提供关系；个人空间029没有。各项仍分别保持现代回顾、作者解释、地方风俗、现代科普或一件馆藏的原限制，不能只靠含糊notes越过来源事实。

F198-0006所消费的是机构学术检索平台中的林富士论文中文摘要／元数据记录，F198-0008是中科院机构资料路径托管的中文论文PDF。采用广义参考载体kind后，题名、作者／期刊、实际所读摘要或页码仍在事实字段完整保留；不因它们具有文章文体便冒升peer-reviewed-research。F198-0008在 `M2-SCREEN-F198-0179`、member[0].external_claims[2] 的TP-only用途也参与精确source projection，未漏掉或重建。

第三方汉典041按明确所引《国语辞典》栏目使用dictionary，不能把其平台认证为官方；原institutional只沿已登记的辞书内容资格，本C不新认证原辞书版本，更不把百科及其他栏目包入。deerpark011归具体经论电子转录的scripture-edition，仍是第三方、自标版本且未核官方全卷同字。CTP及维基文库古籍来源的classical-text只表文本类型，未被升为原刻、影印或校勘定本。

**SRC-M2-L115-003单独采用P的保守载体投影**：`primary-source / classical-text / institutional` → `authoritative-reference / institutional-reference / institutional`。依据literary-motifs C第35行与A第19行、当前literary-remaining C第76行，实际是台大正式资料库托管的CBETA 2023.Q4重排电子书，604页，卷七故事定位PDF第110页／印页109，文件锁 `0F279600CE6EB479014FC928F2B0A59787A51B604F9818DB9EE4BC08F1EF067F`。本投影保留既有institutional，登记其机构提供的确切电子文件；title与allowed_use仍明示重排本、非大正藏原页影印及284a未对校。不是因为电子重排就否定经文的一手文本性质，也不据此给其他经本统一降tier；本批不新授primary authority、不改经文或故事应用。

两条unused辞书来源确为 **SRC-M2-L499B-008（玄天，ID112094）** 与 **SRC-M2-L499B-009（玄天上帝，ID112095）**：当前required_claim_ids和所有成员external_claims中均无所选引用。只确认P对此两登记行的辞书分类可用；不恢复已撤正挂，不新建claim，不以注册认证小说适用性。最终是否保留这两追加行由另一路v2安装有限C处理。

字段边界已全量核实：完整表840行；P只动91行、74个tier及18个kind；原authority、source_id、language、title、publisher_or_owner、locator、accessed_at、allowed_use和notes均逐字节不变，未动行序或换行。C相对原来源表实际改90行、74个tier及17个kind；相对P仅有028与029的两处kind差分，详 [p-to-c.minimal.patch.json](p-to-c.minimal.patch.json)。C完整候选 [sources.counter-proposed.tsv](sources.counter-proposed.tsv) 锁为 `AA17F7070E76F09DC7E9304832DA6319D0D8CC5B36EFC62510381C1F64B5EC3B`，明确含029未定，不能当无错安装包。

冻结31DF管线的 `validate_nomenclature(..., _chinese_only=True)` 独立实测原-l为388条错误、P直接换表为609条错误；P的来源契约错误为106→0，C直接换表为611条错误／2条来源错误。准确的差额是：**388 −106来源错误 ＋141成员projection漂移 ＋76旧包receipt错误 ＋171claim receipt错误 −61不再触发的姓名继承错误 ＝609**。不能称新增327条全是直接projection漂移，更不能把消失的61条姓名检查叫作修复。

机制与冻结代码相符：`_m2_external_inherited_member_projection`纳入完整source metadata；`_validate_m2_inherited_chain`遇哈希错误返回空membership，导致对应包和claim回落到非继承receipt检查，姓名的继承一致性分支反而不再触发。这141处逐一命中89条已选变更来源；140个NOM成员及1个TP-only成员，均为141个组。每处原hash与原来源实际重算一致，仅source字段导致新hash；两条unused不引起成员漂移。C改动涉及88条已选源，仍影响同样141成员，因为029所在成员还引用已改kind的030。

为隔离这个连锁影响，本job另生成两份**仅替换上述141个projection_sha256**的screening及对应manifest，分别对P的-l和C的-m作受控对照；逐字段还原这些hash即可恢复原JSON对象。未动claim、name、P/C/A引用、审裁文本或其锁，没有倒署旧C读过新字节。这些文件只是验证用的机械衍生材料，待根第三裁后统一装配，不是原screening后继已接受版本。重算后P为282条错误、C为284条错误；两者的非来源错误多重集合均与各自原包的282条**完全相同**，141条漂移及247条回退错误消失、原61条姓名检查重新出现。这证实本字段变动的连锁原因，不表示姓名、TP或历史附件问题被修复。

| 31DF实际调用 | 来源契约错误 | 直接projection漂移 | 全部错误 | valid |
|---|---:|---:|---:|---|
| 原-l来源＋原screening | 106 | 0 | 388 | false |
| P来源直接换入-l | 0 | 141 | 609 | false |
| C来源直接换入-m | 2 | 141 | 611 | false |
| P来源＋仅重算141处的-l派生screening | 0 | 0 | 282 | false |
| C来源＋仅重算141处的-m派生screening | 2 | 0 | 284 | false |

实测报告和错误集相等断言见 [verification.json](verification.json)、[error-delta.json](error-delta.json)；所有变化的精确成员及before/after哈希见 [affected-projections.json](affected-projections.json)。对应screening文件名明确含mechanical，不能据此转写旧C、PROJECT或正式阶段接受。

保护核验覆盖1928个输入／正式／M1文件：正式来源74行前缀逐字节相同（`E546C05DE99EA08F48C4BF4BAA974474D565754E0E9A4E2A577AF5DCAB41CE66`）；管线仍 `31DF739E561D6E9020823F5BB3420B4BC43AA6475F787B2FB797CB5015480294`；底本仍 `0C71420FC041FAF60FF23CC4A1C10AB98A862BE243BC27D5F9CAB802F92012D3`，patch仍 `CCF4550029DC1DA158FC13C296035D728D94B4C7A119D321596EF99F6D19B5ED`，由标准管线重建的定本仍 `D7587CC49EF6DF29944F00F8FA821E2333D02A842CB28B13CF98A38037958D00`。正式receipts仍2283行，alignment文件及gate未改；full_text_alignment_completed仍true、chinese_nomenclature_research_completed仍false。没有改主线、输入、P原稿、正式来源、receipt或gate。

复现实现为 [reproduce_review.py](reproduce_review.py) 与 [materialize_review_payload.py](materialize_review_payload.py)，均由apply_patch创建／修订，只向本job写派生产物。实际已完成输入快照、原始三次验证及补充重算对照；`verify`可从受锁输入重建同一证据，`finish`只复用已落地的三份错误报告补齐对照，`seal`最终核保护文件并锁交稿。交审后不在本job重跑任何写产物命令。最终所有产物锁在 [artifact-locks.json](artifact-locks.json)，它不含宿主管理的prompt/request/stdout/stderr/result文件。

完成边界：根可明确裁定89条采用、028纠正及029这一具体未定映射；最终PROJECT核真正包装和实际审查范围。当前C不修121谱系、106姓名、13TP或0046，不解除任何阶段门禁，不授文学或M2整体accepted。
