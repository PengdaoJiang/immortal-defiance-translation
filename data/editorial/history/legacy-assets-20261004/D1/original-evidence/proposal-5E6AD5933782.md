# D组旧资产去冗余P提案

状态：仅为生产者提案，尚未独立反审或接受。输入数据未改写；拟议差分仅定义当前消费视图。

## 锁稿与范围

从scope snapshot_root读取了本批声明的四个正式路径，并逐一核对正式文件与快照SHA-256相同。哈希、行数和本批分母如下：

| 路径 | 数据行 | SHA-256 |
|---|---:|---|
| data/nomenclature/chinese-origins.tsv | 3762 | 1C91EB38DD0B87D1913ADAC2D7B5EE3579BF0D680CCC1EF7390D361C188676A2 |
| data/research/sources.tsv | 74 | E546C05DE99EA08F48C4BF4BAA974474D565754E0E9A4E2A577AF5DCAB41CE66 |
| data/research/claims.tsv | 5 | F8D6F336729CF4A002EA7EC2070D0237AFC9D8197A98528F87DB023A5FA48F47 |
| data/research/decisions.tsv | 9 | 26E58DDE3C0367FD69EA2665D3205814E481EFD6E5C86B28DED163CC99D2C6C1 |

未读取候选 origins、TP材料、新近M2研究或原著；未访问外部来源。候选origins按分派另行处理。

## 完整去向

### chinese-origins.tsv

全表3762行均做机械字段、状态、来源、文本重复和notes精确值扫描。无完全重复记录；claim_text有2253个不同值，重复文本不视为可删，因为条目、来源、证据或状态可能不同。3435条novel-sense均链接本地critical；其余327条是外源claim，按原source_id、locator、证据、访问日、收据和限制保留。全表状态是2133 supported、1629 superseded；旧supported状态不是本提案的正式接受。当前消费时，supported只作为可按现行P/C/A路线承接的既有证据，superseded只作历史链，不成为现行证据或未完成研究义务。二者原字段都不修改。

3762条有372种notes值。逐一审阅全部372种不同文本：其中133个完全重复的notes值覆盖3523行。edits.json逐组提供原文全文、精确claim_id范围和频数。建议在消费视图每个完全相同的notes值只显示一次，并链接全组行ID；原TSV每格原文保留。其余239种单行notes原样显示。所有claim_text、source_id、locator、evidence_excerpt_or_fact、accessed_at、evidence_receipt_id、status和item关联均保留。有限未见、来源范围、人物/声源/条件、歧义和本书改写边界不作压缩或重判。

### sources.tsv

74个source_id均唯一，74行无空字段或完全重复行。逐行保留source类型与资格、语言、标题、所有者、定位、访问日、允许用途。61条SRC-M3英语/多语来源供M3阶段按需使用；它们不启动M2重研或自动形成英语命名。其notes都以完全相同的流程前缀“Formal M3 normalization of discovery source vocabulary. ”开头；建议只在消费视图去掉这个前缀，逐行保留其后的原分类记录、精确证据定位及枚举补充。edits.json逐行列全这61项old/new。其余本地与中文来源的notes及全部字段原样保留；存在登记不等于每项必须复用。没有评价或改变任何来源的真伪、资格或supported状态。

### claims.tsv

五条记录均为不同的verified事实，分别保留作者措辞、朱雀代际、拓森星级、两项称谓修正、武封与东临闯层记录及其本地定位和防止全局替换的限制。无流程副本或失效研究义务，建议原样保留。

### decisions.tsv

九条均为不同的历史决策，不删行。建议仅对当前消费视图作三项局部适配，精确old/new见edits.json：

1. DEC-SOURCE-0001：收窄“删除既有外部来源记录”的指向，明确排除范围是既有《仙逆》英译与平台目录；不把M2合格中文外源或阶段通过后的M3专业英语材料误排除。
2. DEC-WORKFLOW-0001：旧N0/N1定义不再支配现行路线；以2026-10-03/04授权的全输入筛查、有限中文外研、独立审裁及M3次序为当前消费表达，不重做2093范围N0。
3. DEC-STRUCT-0004：保留裸1389题头的来源事实和未决歧义，只撤掉与现行M1 accepted冲突的旧闸门阻断效果。

其余六项保持原记载：DEC-STRUCT-0001/0002/0003、DEC-TEXT-0001、DEC-PROJECT-0001、DEC-NAMING-0001。

## 最小兼容性与审阅边界

标准管线会校验sources的身份、资格、locator、访问日与用途；supported origins需要完整claim、来源、定位、证据、访问日和receipt。decisions.tsv还参与已接受门禁锁定。因此本提案不编辑四份输入文件，也不要求格式或管线改造。只需由正式写入者在现行入口/读视图落实以上消费解释；若必须改变锁稿文本，应另走受控迁移，不能在本P稿中回写。

本轮机械扫描遍历了四个完整文件；origins的372种不同notes文本均已读，语义复核只判断是否为可合并的重复说明或仍有证据边界，不评判外部文化结论真伪。edits.json的133组完整列出重复notes原文和行ID范围，61条M3 source edit逐行列全notes old/new和source_id；无需按代表样本批准。建议内容仍须Astra独立反审和正式裁定后才可采用。
