# ET02组合候选独立机械核验

## 结论

ET02候选可由其锁定生成器在隔离目录完整重放：目标与重放的500个锁定输出逐字节匹配，输出锁同为`5E757C0464B0E950708E9815C4D67BB44B9205312E689283145B3557ED6D25E1`。本报告核查的组合回指、主选/REND/TERM/成员表对账及所列after消费者均未发现错接；所检ID无重号，四路显式owner值均已消费。机械核验状态为**重放通过，附两项有界源记录说明**。

**候选未获接受。** 本任务没有做文学P/C/A、没有分配新ID、没有正式写入，也没有把机械重放当作M3接受。待中文判断的字段、源元数据不相容和待绑定的正式M2版本仍须由后续授权环节处理。

## 范围与复现

- 输入候选：`build/cli-construction/m3-final-combination-and-en04-verification-20261011-et/job-02/build/`。交接、manifest、输出锁分别为SHA-256 `9A9639B2BE7C9A6161737C48C5448212C7F58C99324EDA2BD8D49AC6E53ABD0E`、`36375F75EA45D20D2F8339541837820B0D0CF1BA8236AD12F635E7600FF08C38`、`5E757C0464B0E950708E9815C4D67BB44B9205312E689283145B3557ED6D25E1`。
- 锁定生成器`combine_candidate.py` SHA-256：`E61CA8D64C9C7265363C0934DEEF0539AE8A1C73C28320289E6725D9E114089A`。按原文件在本job的`build/`隔离副本运行，未改其逻辑，也未在原冻结位置重跑。
- 比对确认500/500目标文件及500/500重放文件通过各自锁，无未列文件；目标与重放的`handoff.md`、`manifest.json`均字节相同。四路EN01—EN04锁和目标输出锁均与候选记录相符。重放与机器比对摘要在`build/replay-comparison.json`。
- 既有EP/EN03、EQ/EN02、ER/EN01及ET/EN04独立报告只作本组合的有效上游证据和定位入口；未重做四路文学裁定。ET/EN04报告现已存在（SHA-256 `4B32E8E0DF8EC8909758471ADEE89C1AC082CB15FA1421FC525E299C20BD712D`）；ET02冻结交接中“未收到”描述其当时交接状态，不代表本次核验缺少该报告，也不由该报告替代组合核验。

## 组合覆盖和实际值

### 主选、名称与词条

- 3,355条主选由3,318条ED03既有成员及37个保留NOM成员组成。候选`nomenclature/items.tsv`为3,338行：没有写入37个新中文NOM行；成员表中比items表多出的正是37个保留ID，items表中多出的20个正是退休ID。此处没有把候选说成已安装完整中文M2后继。
- 主选中3,348条有REND链接，7条明确保留为无REND的单字段表达待P确认。REND共6,331行：3,710条旧记录逐行未变，新增2,621条为REND-004349至REND-006969；主选与REND的ID、条目和英语值均对上，无重复或缺链。
- 7条无REND保留表达为：EN01 NOM-000030“sect entrance / sect grounds”、NOM-000322“one's school / one's lineage”、NOM-001996“master / Master”；EN04 NOM-000175“a sea of blood / the sea of blood”、NOM-001327“Flamevein Peak / Mount Flamevein”、NOM-003296及NOM-003297“Wu / the state of Wu”。候选保留选择条件，核验没有代替P选择。
- TERM共1,309行（788条旧记录及521条新增TERM-0789至TERM-1309），ID唯一。新增521条拼音为空，其中132条类别为空；这些空类别属于已有TERM候选，不与下述1,236条空`standard_owner_id`主选重叠。28条旧TERM只有状态由源值`proposed`改为候选值`provisional`；这是待确认的候选表示，不是批准。未发现其他旧TERM字段差异。

### owner字段空值及实际消费

主选表的`standard_owner_id`确有1,236个空值，并非仅85个。按锁定路由精确拆分如下：

| 路由 | 空值数 | 表内分布或具体状态 |
|---|---:|---|
| ED03-base | 13 | materials 11、measures 1、places 1 |
| EN01 | 426 | 本地投影377（titles 208、persons 97、organizations 72）；主选覆盖title 11；单字段hold title 1；37个组织主选 |
| EN02 | 399 | artifacts 198、abilities 136、species 65 |
| EN03 | 85 | other；owner-table/category路由仍未决，逐项见`materialization/item-owner-projection-after.tsv`及`local-to-standard-id-map.tsv` |
| EN04 | 313 | 新增投影311（places 172、materials 99、formations 36、measures 4）；另有2个places单字段hold |

四路显式owner投影均已按实际值与主选核对，EN01 673行、EN02 687行、EN03 954行、EN04 644行，各自值不匹配均为0。EN03的521条明确候选TERM映射已消费；剩余85条准确保留为owner表/类别待确认，没有补造owner ID。其余1,151个空值在相应锁定投影中没有可供机械消费的owner值；本核验不据英语串推断其是否应有owner或替其作文学身份判断。类别空的132条TERM及521条拼音空值另列于`materialization/standard-field-confirmations.tsv`与`pending-term-fields.tsv`，不能和1,236个空owner数相加混算。

### 聚合记录与after消费者

- `actual-use-payloads.jsonl`有43,723条异质聚合记录：36,009条带单一主项，7,714条没有单一主项；完整盘点有39,019个关联项槽位。所有主项和关联项均能回指当前主选，显式英语值及REND值无错配、无缺ID。43,723是聚合记录数，39,019是关联项槽位数；两者都不是去重后的原文用法数。
- EN02的`local-A-after-values.jsonl` 222条源记录逐条与聚合载荷精确相等；其中9条明确标为`exact-A-after-carrier-span-applied`，分属既有报告确认的7条spirit与2条consciousness跨载体span。P/C/A裁定行、镜像行与after操作行是不同证据记录；重复出现的措辞没有据此计作多个实际用法。
- 0079的`actual-use-after-combination.jsonl` 9,666条均与主选英语值和REND匹配；94条effective item/AP投影也实际匹配。`realm-operations-after.jsonl`为138条，衍生use路由为1,638条。
- 七个BX after字段已写入实际after值。NOM-001389为“Heavenly Venerable’s Nie Trials”（REND-005235），NOM-001390为“the grounds of the Heavenly Venerable’s Nie Trials”（REND-005236），短称“the grounds of the Nie Trials”仅按锁定条件使用。对应175条trial-place用法实际载有英语和REND：001389为98条，001390为77条。
- 0080的after消费者分别有name analysis 252条、当前use delta 487条、coverage 553条；其另有487条明确标作inherited history的旧文件，不并入当前after用法数。组织after实际use为1,239条；五span采用文件为1行，但载明`A_use_rows=5`、`A_operations=12`，四个use units中`F01-401P25`把两个span合并消费一次。标题继承after 425条、DaoMo 260条、title-interface use 287条；species context 501条、linked records 16,231条、supplement 2,810条。以上为不同消费者文件的行数，不作跨表去重用法总数。
- 关键实值包括：NOM-003126“the Temple of the Green Demon Scorpion”，REND-006730；条件短称“the Green Demon Temple”仅用于已识别该地点的局部语境。NOM-001452复用既有REND-004264；NOM-001107为“Mirror of Deadly Thunder”。EN03晚到主选也已消费：NOM-003033“the Primordial Starfield's universal kill order”、NOM-003042“oath of clan allegiance in the Primordial Starfield”、NOM-000936“Ancient Demon star marks”。这些值均在组合及相关after消费者中实存；本核验未重新判定其文学优劣。

## 待处理事项与有界说明

1. **字段需P按锁定证据确认。** 2,621条新增REND的结构化N3字段在锁定P/A未明确标准字段值时保持空白，逐条载荷与定位在ID映射中；这不是2,621个必填ENPR或prose模板槽。ENPR保持与ED03相同的2,170行；EN01另有65条组织本地N2 source keys、124个URL及19条注册来源匹配，且随源记录保留，故ENPR未增行不等于没有该项来源研究。按schema的比例原则处理，不凭英语形式补填字段。
2. **M2版本绑定待正式接受。** 当前M1 D9A4摘要为`D9A4BA1E983D8203C10B68246C46C6D9B4AC57178AB8D226A1EAE6D2E31F005A`；候选记载的M2 producer subject SHA为`2562A365325361EADD250003841B7C8A78A83B87C54F43CD86EA5F7C64AD25AC`，仍待独立审查及正式接受。英语行仍保留原critical-text/M2见证`B57118A8A95AFE2F88562F6E3FE820AC99895927B1752D27B19FEE21139F1EB0` / `D82BBFAF5F9B75215B8B14554910505DEE2CC6DA500A3E3E5DF60ED7833245FA`；当前候选没有未来接受M2快照摘要，也未合并中文投影、NAME中文字段、FORM-000554或N0。正式绑定由根任务在接受版本确定后处理，不把待审producer当作完整EO后继。
3. **FGS来源元数据不相容，保持原状。** `SRC-M3-0079-FGS-GLOSSARY-2015`记录的tier为`institutional-terminology`、kind为`dictionary`，与管道schema允许的该tier来源kind组合不相容。未改来源权威或元数据。实际锁定源记录明确写明PDF文本已读，印刷页56–58（零起始PDF页73–75；PDF显示页74–76）；未成功取得截图/视觉页面核验，也未取得原在线词条。EN02有7条源绑定保留其用途限度：只支持五衰相现的传统衰相背景，不证明小说编号化的Celestial Declines或其症状。候选中“actual page evidence / verification was not received”一类说明应按上述实际访问边界理解，不能扩大成“没有读过PDF”。本核验不补截图或作新研究。
4. **派单摘要存在复制长度笔误。** 两份冻结prompt和EN04实际`handoff-locks.json`摘要一致，为64位`BCF9E968BA72FB041C25BE7A23AC4A51EC238F19AFD861C0129DCD9591A3A89C`。生成器校验常量也正确；生成器写入manifest/handoff的`dispatch_digest`却少一位，记录成63位`BCF9E968BA72FB041C25BE7A23AC4A51EC238F19AFD861C0129CD9591A3A89C`。因此这是生成器写出的说明字段笔误，不是输入锁漂移或候选文件哈希失败。

本报告和重放摘要是独立机械核验产物，不修改受审目录、不修正候选源数据，不构成P/C/A链或正式验收。逐项文件及摘要锁见`build/verification-locks.json`。
