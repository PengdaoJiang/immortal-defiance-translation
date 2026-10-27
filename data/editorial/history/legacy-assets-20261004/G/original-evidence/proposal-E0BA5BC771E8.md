# G组旧术语/实体表去冗余提案

状态：P草稿，待独立反审与正式裁定；不代表accepted。未填写owner或task UUID，由宿主依据本thread.started记录绑定身份。

## 范围与完整性

按scope冻结快照读取G组七表。七份输入的SHA-256均与scope匹配；共1,731条数据行。精确hash、路径、行数和字段头列于同目录的edits.json。输入文件未改写。

本轮对所有行和字段做了全量机械扫描，包括空值、字段唯一数、重复文本、ID范围、候选状态/链接结构。语义阅读覆盖所有notes/evidence文本模板、22条aliases、5条relations、唯一term-variant，以及100条candidate风险文本和100条candidate-link说明。760条term定义均互不重复；entity的741行非重复description原样保留，仅两个完全相同的泛描述建议清空。没有重抄表格或重读原著。

旧en_preferred、en_forbidden、en_alias、en_working及pinyin值未作语义阅读或查验；只做字段存在/空值/重复度的机械统计。这些值不产生新英文名，也不恢复旧accepted。没有查询外部来源、既有英译或平台目录；因此本稿不声称这些旧字段不存在被禁来源。

## 全表去向与拟改项

- **terms.tsv（760行）**：保留全部zh、category、首锚、definition_or_scope与原evidence类别。清除TERM-0012至TERM-0760完全重复的“M3 candidate”notes；另按edits.json清除8条旧冻结义务、旧英语默认/变体指令或与term-variants重复的notes。保留TERM-0003的语料计数限制，以及TERM-0006/0007的中文意义区分。定义不改写。
- **entities.tsv（743行）**：保留owner、中文形式、类别、锚点和所有独特身份/时间/披露说明。清除ENT-0016至ENT-0743重复producer-dossier尾注及ENT-0002/0005/0006的旧空格/标题校验、英语形式规则和冻结工作指令。ENT-0002与ENT-0003两条完全相同的“Major character”泛描述建议置空；其他描述原样保留。未改任何owner/canonical值，也不重裁已裁的83项差分。
- **aliases.tsv（22行）**：所有别名中文形式、关系类别、owner和时间有效字段原样保留；只把ALIAS-0001/0005/0006中等待旧pilot或英语命名的尾句缩成昵称/道号/尊号类别。相同姓名异人、假名、亲昵称谓、授予称号、披露与连续性说明不删。
- **relations.tsv（5行）**：完整保留。五条关系说明含假身份、第二真身、化身/本体及非同一关系的真实边界，不能因其短或重复relation_type而删。
- **term-variants.tsv（1行）**：保留TERMVAR-0001的TERM owner、凝气期词形、explicit-realm-form关系和首锚；清除重复归属及“继承canonical English”的旧notes。
- **candidates.tsv（100行）**：全表留作旧召回/频数/候选映射历史；行内NOM编号与N2-N4风险提示保留。en_working、promoted和旧count不作为当前命名输入或接受依据。
- **candidate-links.tsv（100行）**：映射历史保留；CLINK-0001至0020的notes由显式candidate/owner字段或term-variant关系重复表达，建议置空。其余80条带具体NOM/N4指针的notes保留。表内status=active只是旧表状态，不等于当前M3接受，必须解除当前标准管线的默认读取与硬约束。

拟改行/字段总量：1,514个单元格，涉及1,513个不重复row_id；精确old/new和所有row_id在edits.json。现阶段未直接改正式表或管线。

## 必须解除的实际消费入口

仅把两张候选表标为“历史”不够。当前scripts/novel_pipeline.py的实际入口仍会读取并强制消费：

1. TERMBASE_TABLE_SCHEMAS（523–598）把七表作为必需term-base输入；build_input_fingerprint及english_naming_system_approved（1095–1110、1439–1442）纳入旧表。
2. validate_termbase（1690–1705、1881–2200）由标准run_build（12756–12763）和doctor（18297–18312）调用。它要求promoted候选有active链接，并比较旧en_working与canonical en_preferred；因此当前旧表会变成实际命名约束。
3. validate_nomenclature在7902–7918载入全部七表；m3_item_promotion_projection（5991–6058）又把旧candidate/link行带入N2-N4 subject。m3-assemble（16797–16820、16850–16852）要求并输出旧整套候选表。
4. corpus-manifest.json的candidate_count_rules仍被validate_termbase用来审旧频数；该manifest不在本job输入内，本稿不改它。

正式裁定落实时，须从标准活动schema、预M3验证、M2 seed加载、M3新候选投影及M3包必需文件中解除candidates.tsv/candidate-links.tsv及旧count规则；保留物理文件作为历史材料。M2仍可从entities/terms读取必要的中文owner ID/category，且沿用既有已裁owner链；不得借这项清理更改owner。

旧en_preferred/en_alias/en_working和旧pinyin/status不得预填新M3判断。M3须在M1与M2分别accepted后，由新N2-N4 producer从当前输入形成目标项并经独立review/adjudication；新输出仍须完整进入锁稿、QA和receipt hash。即使新结论与旧字符串相同，也须由新链独立支持。这样解除旧候选的自动继承，同时保留M3正式输出的完整校验。

## 边界

这份P只提议精简上述单元格与准确消费入口；没有改正式表、管线、收据、阶段状态或83项owner裁差，没有重新研究外部来源。英语候选字段未作语义或来源核验；独特中文定义、关系和现有N4支持链不因本提案自动失效。
