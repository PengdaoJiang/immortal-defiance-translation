# 五包现成完整理由入口

机械定位者 `/root/m3_final_delivery_verification_sol`，GPT-6.1 Sol/xhigh。只沿已冻 package-map、reading-view-index、item-locations 和当前 P 显式继承指针定位；没有文化筛查、文学分类、理由改写、新读稿或 P 产物修改。完整文件 hash 见同目录 `five-package-reasons-input-locks.json`，本件不复制理由来代替原文。

以下路径均相对唯一根 **`./`**，不是其他同名文件。当前规则优先于旧理由中已被本轮授权纠正的原则；发现旧排除理由不等于认定其仍合理，也不等于本通道已裁它失效。

## 共用准确读法

- 当前链原件为 `package-map.json#/packages/{index}/current_chain`，含准确 P/C/A 三条路径、完整 hash、真实身份和 receipt。五个 index：TECHNIQUES **15**，ARTIFACTS **5**，ALLUSIONS **4**，ORGANIZATIONS **10**，TITLES **16**。
- 当前 P 均为 `data/nomenclature/batches/attempts/M3-N2N4-20261011-{包名}.final-m2-20261015.producer.json`。任一项的准确 `/item_records/{i}` 与读稿起止行已在 **`reading-view-index.json/items`**；`reading-views/{包名}.md` 完整保留本包现行 N2/N3、ENPR/REND 字段，不是完整文学理由的替代品。
- 现成 **`item-locations.jsonl`** 的 `complete_N2_N3_reason_references` 给出 `selection_original_locator`、原件 hash、`full_inherited_chain`、`current_item_successors`。先取目标项整条对象，再按其**精确原行/JSON pointer**读原 P 完整段落、共享组及明确后继，不能只抽英语列或命中句。旧归档别名的 `exists:false` 不代表原 build 文稿不存在；本件所列原件均实际存在且已核 hash。
- 当前 N2 为 null 或 N3 只有 candidate IDs 时，不能推断没有完整依据。以下均给出这类字段之外、被有效链明确消费的原 P 正文。原文中的过程状态、旧未决和作者第一人称仍属其历史；最终采用以当前 P/C/A 及精确覆盖为准。

## TECHNIQUES：445

当前 P SHA `10A946DB255A489BAC8334CB99CDCFDED80B7C737D4F2E47302E163C3757CA54`。

完整原 P 与接续原件：

- `build/cli-construction/m3-techniques-cultural-producers-20261007-bl/job-01/producer.md`，635行，SHA `81529D7AA4A5B6E9F7928485E5697B39F1DAE17F2A0788B5AA1EE4BA5E921685`。完整逐批语境、构词与排除判断；第11行起连续阅读记录，第621行起补读收束。它不是按每项都标 NOM-ID 的机器表，不能因搜不到某 ID 判无理由。
- 同目录 `n2-sources.md`，57行；原专业对应理由与来源边界。
- `build/cli-construction/m3-local-final-and-long-resume-20261007-bz/job-03/producer.md`，51行，SHA `E48DB7434C5AF790B5633EC12181F5E586BDFA4D5EECBD8E66AC49C627EF6276`。第5行“有效稿与署属”、17行“六测与N4”、33行“接口”；明确继承 BL，而不是用51行取代 BL。
- BZ同目录 `selections.tsv`（445数据行）、`use-rules.md`、`n2-sources.md`。`selections` 的 `source_entry_anchor/n2_basis/choice_and_use` 须连同 BL 全段及 BZ 共享规则读。
- `data/nomenclature/batches/attempts/M3-techniques-20261011-delegated-final/dispositions.tsv`：按 `kind=item,key=NOM-…` 取 `source_path,line_1based,reason_sections,inherited_parts,effective_local_limit`；这些精确定位 BZ 原行与 A 组。示例 NOM-000016 在第2行，指 BZ `selections.tsv:2`，不是指 BL 的不存在编号段。配套 `adjudication.md` 第17行“有效组合及继承优先级”、第38行起“余项明确采用处分”，以及 `composition-map.tsv` 指定局部覆盖。

当前覆盖：当前 P 的 `final_binding_and_inheritance.actual_prior_P` 为 `M3-N2N4-20261011-TECHNIQUES.rework-01-20261015.producer.json`，SHA `D0F9BE8D682558627731516CE31539F284DDFF9D0417C8A5206E0B5F4E293A13`。其 `/current_original_P_rework_materialization/changed_item_records` 精确列 NOM-000785、001361、001557、001667；原445项理由其余部分直接继承，不能从旧排除栏恢复被覆盖字段。613/653的内层用法后继与旧误署责任沿当前确认保留。当前最终绑定没有新增文学选择，完整现行责任以 index15 的 current_chain 为准。

## ARTIFACTS：316

当前 P SHA `0C9194CF957487F24C84B2248A481E1568044B101E0FF32A9D5358A9FAD2931F`。

- `build/cli-construction/m3-three-natural-packages-producer-20261007-w/job-03/artifact-naming.md`，672行，SHA `E2F8873E0B71A12959B5545343580273CFA3BAEEFF70793A8539AD7958EEA8E7`。
- `build/cli-construction/m3-resume-natural-producers-20261007-ay/job-03/artifact-naming.md`，541行，SHA `5340299ABAFFC96D408DBE7A81149DBD263840F7388CC7208210BC7E0FEC53F6`。

两件都是完整原 P，不可只读其一。当前精确 selection 指针按项落在这两件原行（例 NOM-000039 → W:186）；W第22行起 N2、逐批共享段及逐项六试，AY第7行“唯一消费关系”、各批新增判断/选择及结尾覆盖共同构成有效稿。行是表格行时，要连同表头、整行及本批共享段读；不是仅保留一个选词。

当前 `/final_binding_and_inheritance/actual_prior_P` 为 `M3-N2N4-20261011-ARTIFACTS.rework-01-20261015.producer.json`，SHA `DFD4EB6732552067D299C6ABC3D6A18029B825FD667C6AEE81DE9C981A5E8B1F`。其 `/current_original_P_rework_materialization/operation_asset` 明确指向同名 `.rework-01-20261015/exact-field-operations.jsonl`；NOM-000068、000753、002290 的六位置十三字段按该后继及对应真实 A 处分消费，313项其他判断继承。当前 P 确认明确保全部实际用途与四完整特殊条件。两个原选择被 local-final A 覆盖的项，既有逐项 `effective_package_A_path` 已区别 complete 与 local-final，不能以共同原 P 路径消去这个差别。

## ALLUSIONS：174

当前 P SHA `E06A33B244A545BE46BC13007EAF07D1733F070F9535E879AEEAE972BF932B1B`。

现成完整有效 P 组合原件（旧 A 明确逐件采用，不是本次新造视图）：

- `build/cli-construction/m3-allusions-local-rework-20261007-cn/job-01/effective/literary-production.md`，235行，SHA `E412F96BD3B1F08317BBF39830E2C0840EAA0876FFAFD8A2D2F8ECCD3532C23D`。
- 同目录 `n2-evidence.md`，118行，SHA `632B20694CBF16CA23277DC8F5B1571BB23DD3BC78D31607ACF90B10C797D5CA`。
- 同目录 `usage-decisions.md`，198行，SHA `7186BE8C90455279E107BB9A839AF8E182C534EDAA91AEFCF1464186D83DCA87`。

第一件第9/33/55/88/124/157/178/205行为八批，225行起N4整合；完整选词/排除句不只在 item 表摘要。`data/nomenclature/batches/attempts/M3-allusions-20261011-delegated-final/item-adjudication.md` 每项“有效N3行”准确指第一件原行；例 NOM-000001 本表第7行 → 有效 N3:15。配套 `group-adjudication.md` G01–G29 是完整 A 组理由；N2采用/撤用与CN原局部关系在该目录 `adjudication.md`，不能丢掉后当成全部外源直接许可。

当前 prior P 为 `M3-N2N4-20261011-ALLUSIONS.rework-01-20261015.producer.json`，SHA `482A9CAC6B1166026A53A5EDE4AC86322C34EBA795E4EA8E682E8CAD6E56403C`。其 `/current_original_P_rework_materialization/changed_item_records` 是准确32项覆盖清单（包括消费者外源资格与源接口，不把32都称新主名）；142项继承。当前确认明确继承 A `7815EA91…D608AEE` 的完整判断，并保17 ENPR、三策略、HAU消费者和八源元数据的实际边界。早CN合成文本之后还有这些已裁后继，不可单独把CN当最新全部字段。

## ORGANIZATIONS：248

当前 P SHA `F1391AB1A5F4B16A18F0916BC59A68FEEBBA3AB989F8BCDF0A39BEB0DD3815BE`。

- `data/nomenclature/batches/attempts/M3-organizations-20261007-complete/producer-inherited.md`，404行，SHA `9B3C3579AD8AE3705EFC3557B4469D5EFD66ABB9398F3FEAD26BDBAE4A239E23`。
- 同目录 `producer.md`，88行，SHA `81072DA9948F150FD00C39D6E11B6745AB5DFF88DFE95E61FFE2C9573A01A372`。第15行起新增逐项选择、46行共享构式、54行整体消费、72行具体限制。两件合读，不把 inherited 当全部211项最终稿。
- 原 `item-opinions.tsv/P_literary_ref` 的 **`build/inherited/producer.md:N`** 是归档的原逻辑位置，对应现成 `producer-inherited.md:N`；同目录 `group-opinions.md` 提供 C 组。例 NOM-000024 的原 P 为 inherited:139，当前项链明确复写该准确 P 路径/hash/行，不靠同名猜配。
- `data/nomenclature/batches/attempts/M3-organizations-additions-20261011-english-final/P-producer.md`，80行，SHA `8B993CFA449DB08D30B51377B721692DBF111D9CBBC29B9DF6E0DC576979B299`。11行N2、15行组织/联合体/族群、42行姓族、60行四兽；配套 `P-choices.tsv` 与 `P-use-review.md` 保完整逐项关系及用途。37个新增活动项的 selection 精确指 `P-choices.tsv`，不是从老211项中漏出的无依据条目。

当前 prior P 是 `M3-N2N4-20261011-ORGANIZATIONS.rework-01-20261015.producer.json`，SHA `073401080EF3F9E929A6AE61F49D5B80A454B0E2D106604C3E9C138823CC24A3`；其 `/R038_current_consumption_successor` 指明一单位接续及原37去向，不是重写248主名。

当前项 `/effective_inherited_literary_chain/current_original_P_operations` 和 `current_effective_priority` 优先于其中 `historical_predecessor`。明确例：NOM-001011 在当前 P **`/item_records/77`**，原 `item-opinions.tsv:79` 是 targeted-rework 的旧状态；current operations 给出 BU/BW/local-second A 对 `Devouring Moon Clan` 的精确继承，另有 BZ/CC/old-man A 的局部句。该完整对象内已有原 P/C/A 路径、hash、d01/d03和原理由，不能仅凭旧行存在恢复旧主名。其他策略、共享构式也按本项实际 operations/priority 读，不全局替换。

## TITLES：343

当前 P SHA `0EF6E6F9B6A1DC2E612D0E69FB486548686D7C3C159993AC1E2CC9CA5226FD5D`。

- `build/cli-construction/m3-persons-titles-complete-producer-20261007-ah/job-02/producer.md`，442行，SHA `4511FF606C1F70447404C362745BE24123BAC49F63520D3991898E769EA39134`。
- `build/cli-construction/m3-resume-natural-producers-20261007-ay/job-07/producer.md`，376行，SHA `A41EF6D7F488A4DDC883A6AE8C4C5193604C4DA62756666D61FA647CFD7AB405`。

AH原172与AY续171是完整理由的两段。`data/nomenclature/batches/attempts/M3-titles-20261011-delegated-final/item-adjudication.tsv` 343项的 **`A_covered_P_line_path/producer_line`** 精确指这两件正文；`A_group_ref/A_effective_BX_operations/A_interface_ref` 指明确覆盖，不能把旧 `reviewed_effective_rendering` 当无条件最终输出。例首数据项 NOM-000161 → AH:49，须连同其所在国家级别共享段（第37行起）读；不是在正式表中另找一句排除说明。

AH关键段15/37/63/98/142/167/209/236/347/399；AY关键段17/41/69/92/127/168/221/268，第355行“最终消费覆盖”、367行签认。它们含完整词族和逐项判断，不应只抽个别竞争词。配套 A `adjudication.md` 的AH/AY组与 `interface-dispositions.md`、`delta-adjudication.json` 确定54差分和14接口的精确适用范围。

当前 prior P 为 `M3-N2N4-20261011-TITLES.final-20261013.producer.json`，SHA `EA11D49C3AF4732309F9CA08A7BF593F8EEBC8542FA8E52E09C437D4B5752C0C`。其 `/exact_current_successor/changed_items` 列1360/2765/3127；当前 P `/final_binding_and_inheritance/M3_subject_changed_item_ids` 另精确列0927/3161。对应 `/current_asset_exact_path_resolution`、`prepared_current_scope` 和逐项 `current_original_P_operations/current_effective_priority` 已接真正后继，不能拿早 A 接口待决措辞覆盖当前采用字段。两项 bull 的 selection 指针原样指 `current-constructions.json#/items/item_id=…`；准确路径/hash已在对应 item-locations 项中，无需新造映射。

## 范围声明

本件核对五包当前链/显式 prior 指针、原理由文件可达性与 hash、既有逐项/组/章节定位及上列明确后继入口；没有重读1526项全部文学理由、重筛3355项、重查源文或归档树。原文应由实际筛查 P 阅读；本件不填筛查分类，不代替其采用判断。没有给其他助手发消息，只有主任务接此入口。
