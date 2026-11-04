# SU-002062 已裁姓名及南尼洲：有限命名回流

2026-11-04 UTC；提取者 `/root/adjudicate_unit_2062`。本件仅提取本A已经完成的局部裁定与既存地名链，未重新作文学选择、未校中文、未分配ID、未改正式仓或判accepted。拟进入既有命名领域 `data/nomenclature/batches/attempts/m5-local-SU2062-names-20261104/`；该地址是交唯一正式写入者采用的建议，当前尚未安装。

## 结论与精确载荷

- 马涛两处用 **Matao**，申豹四处用 **Shenbao**。这是保未定姓界的完整音写，不证明无姓、非汉族、道号或两字不可分；Ma Tao / Shen Bao继续保为强竞争，未被当作荒谬方案排除。只限以下六处，不建立全书人名连写规则。
- 南尼洲在P0031沿现存 **Nanni Province** 有效链，不重造新译名。已找到当前正式领域内保留该结论的受控条件载体；未找到独立NOM/ENT/TERM根。两件事不得混写。
- 配套 `naming-return.json` 保七个准确源段、源行与critical hash、逐次中英code-point半开区间、当前完整英文segment、声源限制及全部直接引用实测hash。JSON是提取载荷，不是假造已有正式schema或收据。

当前唯一整稿为原P的P3 `recovery-incoming/SU-002062-P3/SU-002062.json`，SHA256 `2f6fa2cebb62271c08ae9950314f2762c94963fbae47b4b78c01f044e685f829`。六处姓名与P1相同；P0031沿已裁P2回指修改，P3只另改P46。此回流不改该稿任何字节。

## 六处人名：源锚与披露边界

源原件为 `data/source/history/paragraphs-BFB1F7BD9B4C.jsonl`。本章SU-002062显示章2071《雨中青虹》，unit critical SHA256 `B63D69796825EEA5A79EDBF7787DE1437F46C56C2DC15DE2223D246B0E2E3CBD`。以下均无patch，姓名区间以完整zh_critical含起首空格为0基code-point索引。

- SU-002062-P0019，源行125846，马涛 `[3,5)`；段hash `00217EDCF5E3AC710F883DE0F0C4BEBAC7E4764760FC2A069DE7F5917A483080`。大头误认来者所喊的敌名，用“Matao, ...”；非马涛已在场或本次发动追杀的叙述认证。
- SU-002062-P0020，源行125847，马涛 `[3,5)`；段hash `0638B19E378F04BCE4E6628E8AD78655DE7CDADE989DAC3D5A283C8B6A69522D`。王林惊讶重复“Matao?”；不是自报或承认自己的名字，也不是大头本名。
- SU-002062-P0034，源行125861，申豹 `[2,4)`；段hash `00559CC9FF8DA1D903A320279B0C965E6C51C4191F9C289DF37C1CE340F84E27`。当前小宗宗主，保数百年后大战及焦虑，未揭前世对应人。
- SU-002062-P0037，源行125864，申豹 `[4,6)`；段hash `0B2259DC914909E78AACA17A515A920561DCC41FFECAEDAC7018FBFE09658ACC`。延续此人焦虑；登山白衣白发青年才是王林。
- SU-002062-P0038，源行125865，申豹 `[7,9)`；段hash `87F033F54CF8B4F63FBA98DCABCA080AE95293A3BDB58FE228993585D83BFEDB`。王林找到此人，数小时后离去；不补交谈内容或前世实名。
- SU-002062-P0039，源行125866，申豹 `[8,10)`；段hash `38374628376311328DC7B8923991A558B5FEFF38B225B4DB828EC099963B973A`。王林离去时宗主从迷茫变坚定；不指定他选择哪一联盟或已作何未来行动。

最低中文对象是两个独立人物称名，不能按动物/涛浪拆译、擅并历史神话人物或混同大头。现有证据没有确定姓氏、家族简称、亲属或独立名段。若正式入口需结构化投影，`person-name`及`non-han-or-uncertain`只能表达其中“uncertain”分支；surname_zh / given_name_zh应留空、不得从Matao或Shenbao倒推已定分界。留空表示未建立，不是无姓断言。该字段对应是已裁语义的等值提取，不是新增文学判断或已签账本行。

## 真实本章P/C/A

P `/root/draft_unit_2075` → C `/root/review_unit_2075` → A `/root/adjudicate_unit_2062`，三者不同。责任与原字节不因本回流更名。

- P `recovery-incoming/SU-002062-P/producer.md`：`c75c39c2ea9f2aa86321e04bfe43088300580fe2ec65dc64855e6757adc17d70`，尤其第29行名字提案和边界。
- C `review-unit-2062-recovery-C/review.md`：`0607bcfd47fa9f14e2386d86208637d26dd00993aceed8ad94bf939ed7f325fa`，第63–69行明确两词形、强竞争及未定姓界。
- P2 `recovery-incoming/SU-002062-P2/producer-response.md`：`9753e2e9e702cd6b13620f329d396c61aba89def4be315c060c71b6c67c39115`，保本地候选并拒绝自授A权限。
- A `adjudicate-unit-2062-A/adjudication.md`：`18ee55746d42dfb6939f5e601fae3a52a4c8d0f3dc9224ea3de8db6c300bc32e`，A05完成局部取舍；A02裁P31；相关上游段保Nanni继承。
- A后继 `adjudicate-unit-2062-A/successor-closure.md`：`7693d8daf0afa7105402da4455bc2fce06650e683d40ae7782a1e43387178dae`，明确姓名文学判断已闭合，不等第二位A；P46返修已闭合。

这些当前仍在临时工作区的地址只作准确来源。正式接收需把必要原件放入既定领域、保原字节和真实角色，并由相应责任者确认准确正式去向；不复制整旧工作树或重签旧判断。

## Nanni：已有链与可用正式受控去向

本章使用锚：SU-002062-P0031，源行125858，南尼洲 `[15,18)`；段hash `EE306BC1FFB5D6504ADEB7F74090865F85F4FC5AFBD8D4B340258944ECB03866`。P3句为“A very small school stood in the Eastern Region's Nanni Province, through which Wang Lin had once briefly passed.” 经过对象是province；并不宣布王林以前进过这所宗门。Region在上、Province在下，不移到洞府界；不把南尼解释成尼姑国或现实地理。

已存局部链：

1. 原P AY `01a1154b-0615-7310-a33f-60e1ccc150a7` 的 `data/nomenclature/batches/attempts/M3-places-20261007-local-issues/original-evidence/01a1154b-0615-7310-a33f-60e1ccc150a7/producer.md` 第523行明定“新实际南尼洲2062 Nanni Province”；SHA256 `0b7b4b91b6dcfdefa6101f369b640bc3f27fb629ccc9a7051ea9ce80c83bf78a`。
2. 实际组合P BS `01a115c3-0f75-7fb3-a57e-05db8cc4f29f` 继承该判断；其同原证据目录 `use-review.md` 第246行记南尼实际命中已在原导航内，不虚增本人新读量。SHA256 `f1cf89a7daee1ba4afafe4f8dd6fac85bedd55c0fcfaf1cd9c4fa46ce681be32`。
3. C `01a11617-3144-7942-ac64-85f15ffa55a8` 的同原证据目录 `additional-uses.md` 第61行支持Nanni Province；SHA256 `d7271e09d4d3dfcd939ce9e08c1ca209ffc4525fc5e10c39714daf8a8ffe013c`。
4. A `01a12964-d550-7660-88e7-66f7479b1ea4` 的 `data/nomenclature/batches/attempts/M3-places-20261011-delegated-final/additional-adjudication.tsv` 第54行（所指C原行61）采用并保“新增称名需合法装配去向，不造正式ID”；SHA256 `3ba6abeda0319a256052a28fbc5a8fddde133103ef1bcd20093585580f0e41b7`。对应adjudication.md开头保真实BS→CC→A链和W/AY原责任，不把本A署为旧地名A。

**可直接继承的现存正式领域载体：**

`data/nomenclature/batches/attempts/M3-N2N4-20261011-PLACES.cultural-20261022/current-assets/M3-N2N4-20261011-PLACES.final-20261013/complete-package-condition-carriers.jsonl`

SHA256 `c1b65d4fc657bf0799266f382e9904a01e7d5dcd895f0c6c0b79172b457bae1c`；JSONL第4行的`/current_content_utf8`，内容第523行保完整Nanni判断及限制，与原AY对应行相同。此是受控包条件载体，不是新的独立owner；记录自身明确`no_record_association_inferred=true`。

该文件与当前 `M3-N2N4-20261011-PLACES.cultural-20261022.producer.reading.json` 的`/document/attachments/40`精确目标及SHA一致。前版条件载体在 `M3-N2N4-20261011-PLACES.final-20261013-adjudication/adjudication.reading.json` 的`/document/actual_use_adjudication/decisions/9`明确接收；10/22 current A `M3-N2N4-20261011-PLACES.cultural-20261022-adjudication/adjudication.json` 的`/adjudication_scope/unchanged_inheritance`保所有未变完整用法、条件及原署属。这里只核这些准确接口，不冒称本次重读369项或全部旧包；原A的合法装配限制继续有效。

当前items、forms、name-analysis、entities、terms五张表全部字段的这六个字面串检索无匹配，逐表实测hash留JSON。因此：

- 已有合法保留的文学判断与受控条件去向，可以用它和本回流七源锚作为本章的明确依赖；不需新作Nanni文学裁定。
- 尚无本次能确认的独立南尼NOM/ENT/TERM登记。不得因同一AY段被周临国NOM-001482／武轩国NOM-001484的retained-controls引述，就借它们当南尼owner；也不得认空字段已approved。
- 唯一正式写入者若采用本章局部受控投影，应保该精确位置和原C/A条件；若所用标准正式入口确需独立账本/owner，则沿现有登记程序完成等值载荷与真实责任接合，不因此重开文学选择。本文不分配ID，也不宣称仅存一份摘要便已完成M2/M3正式promotion。
- 同一旧行的林化洲属于SU2063，不进入此次回流范围；不将南尼与天方或其他洲合并。

## 接收边界

本件只把已裁内容放到可接收的有界记录中。六个人名的中文最低义、未定姓界、英文选择、准确源锚及原P/C/A同时保留；南尼继承原地名链与现存受控资产。正式地址落实、适用字段等值核对及准确P3 QA由唯一正式接收者处理，不能以机械投影改变判断，也不需要第二遍整章/全人物/全地名审理。源或该七处正文发生实质改变时，仅交实际变更及依赖复核。

本次新增工作只是定点提取、七源锚核验和Nanni正式去向查询。没有新增外源访问、上传、仓库修改或M6/M7工作；不把目录存在当作全单元或M5 accepted。
